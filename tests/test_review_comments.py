"""Tests for review_comments.py. GitHub is replaced, so nothing leaves the computer."""
import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import review_comments  # noqa: E402

COMMIT = "4b1c26463a6641c82549cc514a2982d298d9eb02"
LINES, NORMAL = "repos/example/notes/pulls/12/comments", "repos/example/notes/issues/12/comments"


def finding(line=3, severity="important"):
    return {"file": "a.py", "line": line, "severity": severity, "summary": "It hides the error. Fix: raise it.", "failure_scenario": "No network."}


def answer(text, **more):
    return json.dumps(dict({"type": "result", "subtype": "success", "is_error": False, "result": text}, **more))


def thread(summary, resolved=False, path="a.py", severity="important", author="Bot", line=None):
    body = f"{review_comments.LABELS[severity]}: {summary}\n\n**Example:** Something else.{review_comments.SIGNATURE}"
    return {"path": path, "line": line, "isResolved": resolved, "comments": {"nodes": [{"body": body, "author": {"__typename": author}}]}}


class ReviewCommentsTest(unittest.TestCase):
    def run_script(self, findings, threads=(), refused=(), text=None, normal=(), fail=()):
        """Return the exit code, what was written, and the output."""
        written = []

        def run(command, input=None, **_):
            if input is None:
                return subprocess.CompletedProcess(command, 0, json.dumps([{"body": body, "user": {"type": "Bot"}} for body in normal]).encode("utf-8"), b"")
            fields = json.loads(input)
            if command[2] == "graphql":
                start = int(fields["variables"].get("after") or 0)
                page = {"nodes": list(threads)[start:start + 2], "pageInfo": {"hasNextPage": len(threads) > start + 2, "endCursor": str(start + 2)}}
                found = {"data": {"repository": {"pullRequest": {"reviewThreads": page}}}}
                return subprocess.CompletedProcess(command, 0, json.dumps(found).encode("utf-8"), b"")
            if fields.get("line") in fail:
                return subprocess.CompletedProcess(command, 1, b"", b"gh: rate limit (HTTP 403)")
            if fields.get("line") in refused:
                return subprocess.CompletedProcess(command, 1, b"", b"gh: Validation Failed (HTTP 422)")
            written.append((command[2], fields))
            return subprocess.CompletedProcess(command, 0, b"{}", b"")

        output = io.StringIO()
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        path = Path(folder.name) / "answer.json"
        path.write_text(answer(f"Done.\n\n```json\n{json.dumps(findings, indent=2)}\n```\n\nNo test was run.") if text is None else text, encoding="utf-8")
        with mock.patch("sys.argv", ["review_comments.py", str(path), "example/notes", "12", COMMIT]), \
                mock.patch("review_comments.shutil.which", return_value="gh"), \
                mock.patch("review_comments.subprocess.run", side_effect=run), \
                contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            return review_comments.main(), written, output.getvalue()

    def test_no_finding_writes_approve_as_a_normal_comment(self):
        code, written, _ = self.run_script([])
        self.assertEqual(code, 0)
        self.assertEqual([path for path, _ in written], ["repos/example/notes/issues/12/comments"])
        self.assertIn("**Approve**", written[0][1]["body"])
        self.assertIn("4b1c264", written[0][1]["body"])

    def test_each_finding_is_a_comment_on_its_line(self):
        code, written, _ = self.run_script([finding(3), finding(9, "nit")])
        self.assertEqual(code, 0)
        self.assertEqual([(path, fields["path"], fields["line"]) for path, fields in written],
                         [("repos/example/notes/pulls/12/comments", "a.py", 3), ("repos/example/notes/pulls/12/comments", "a.py", 9)])
        self.assertIn("**Important**: It hides the error.", written[0][1]["body"])
        self.assertIn("No network.", written[0][1]["body"])
        self.assertIn("**Nit**", written[1][1]["body"])

    def test_every_severity_of_the_review_is_known(self):
        code, written, _ = self.run_script([finding(3, "important"), finding(4, "nit"), finding(5, "pre_existing")])
        self.assertEqual((code, len(written)), (0, 3))

    def test_the_same_finding_in_other_words_is_not_repeated(self):
        first = "A failed push is hidden: `push` prints the error, and the publish goes on as if it had worked."
        again = dict(finding(8), summary="`push` hides the error of a failed push, so the publish goes on.")
        other = dict(finding(8), summary="The number of tries is read from the wrong variable.")
        for threads, found, count in (([thread(first)], again, 0), ([thread(first)], other, 1), ([thread(first, path="b.py")], again, 1),
                                      ([thread(first, author="User")], again, 1), ([thread(first, severity="nit")], again, 1), ([thread(first, line=20)], again, 0),
                                      ([thread(first, line=90)], again, 1), ([thread("x"), thread("x"), thread(first)], again, 0), ([thread(first, resolved=True)], again, 1),
                                      ([thread(first, resolved=True)], dict(again, severity="nit"), 0),
                                      ([thread(first, resolved=True)], dict(again, severity="pre_existing"), 0)):
            with self.subTest(threads=threads, found=found):
                code, written, _ = self.run_script([found], threads)
                self.assertEqual((code, [path for path, _ in written]), (0, [LINES] if count else [NORMAL]))
                if not count:
                    self.assertRegex(written[0][1]["body"], "No new finding|Approve")
                    self.assertIn("hides the error of a failed push", written[0][1]["body"])

    def test_approve_if_every_small_finding_is_decided_and_never_with_an_open_or_important_one(self):
        first, second = "The number of tries is read from the wrong variable.", "`push` hides the error of a failed push."
        found = [dict(finding(3), summary=first, severity="nit"), dict(finding(8), summary=second, severity="pre_existing")]
        for closed, severity, approve in ((True, "nit", True), (False, "nit", False), (True, "important", False)):
            with self.subTest(closed=closed, severity=severity):
                threads = [thread(first, resolved=True), thread(second, resolved=closed)]
                bodies = [fields["body"] for _, fields in self.run_script([found[0], dict(found[1], severity=severity)], threads)[1]]
                self.assertEqual(any("**Approve**" in body for body in bodies), approve)

    def test_a_known_finding_is_named_next_to_a_new_one(self):
        written = self.run_script([finding(3), dict(finding(9), summary="The number of tries is wrong.")], [thread("It hides the error. Raise it.")])[1]
        self.assertEqual([path for path, _ in written], [LINES, NORMAL])
        self.assertIn("New findings in 4b1c264: 1.", written[1][1]["body"])
        self.assertIn("`a.py`, line 3: It hides the error.", written[1][1]["body"])

    def test_no_approve_while_a_conversation_is_open(self):
        for severity in review_comments.LABELS:
            body = self.run_script([], [thread("It hides the error.", severity=severity)])[1][0][1]["body"]
            self.assertNotIn("Approve", body)
            self.assertIn("Open conversations: 1", body)

    def test_an_unknown_severity_is_important(self):
        for severity in (None, "Critical"):
            self.assertIn("**Important**", self.run_script([dict(finding(3), severity=severity)])[1][0][1]["body"])

    def test_a_finding_without_a_line_in_the_change_is_written_once(self):
        found = [finding(3), finding(9), finding(None), dict(finding(4), severity="new")]
        code, written, _ = self.run_script(found, refused=[9])
        self.assertEqual((code, [path for path, _ in written]), (0, [LINES, LINES, NORMAL]))
        self.assertIn("`a.py`, line 9", written[2][1]["body"])
        self.assertIn("`a.py`, line None", written[2][1]["body"])
        normal = [written[2][1]["body"]]
        self.assertIn("No new finding", self.run_script([finding(9)], refused=[9], normal=normal)[1][0][1]["body"])
        other = dict(finding(9), summary="The number of tries is read from the wrong variable.")
        self.assertIn("wrong variable", self.run_script([other], refused=[9], normal=normal)[1][0][1]["body"])

    def test_one_failed_comment_does_not_stop_the_others(self):
        code, written, output = self.run_script([finding(3), finding(5), finding(9)], refused=[3], fail=[5])
        self.assertEqual((code, [path for path, _ in written]), (1, [LINES, NORMAL]))
        self.assertIn("Problems: 1", output)

    def test_a_name_in_the_code_calls_nobody(self):
        body = self.run_script([dict(finding(3), summary="Pin @types/node, see `@types/node`. One ` alone.\n@alice wrote `x`.\n```\n@property\n```")])[1][0][1]["body"]
        self.assertIn("Pin @\u200btypes/node, see `@types/node`. One ` alone.\n@\u200balice", body)
        self.assertIn("\n@property\n", body)

    def test_a_finding_can_quote_the_sentence_about_another_change(self):
        text = answer(f"Done.\n```json\n{json.dumps([finding(3)])}\n```\nI did not test '{review_comments.OTHER_CHANGE}'.")
        self.assertEqual(self.run_script([], text=text)[0], 0)

    def test_an_unclear_answer_is_never_an_approve(self):
        empty = "```json\n[]\n```"
        for text in ("", "null", "[]", "{}", answer("All fine."), answer("GitHub pull request 12 could not be found."),
                     answer(f"Could not read GitHub pull request 12.\n\n{empty}"), answer("```json\n[\n```"), answer(f"{empty}\n{empty}"),
                     answer('```json\n["a.py"]\n```'), answer('```json\n{"findings": 0}\n```'), answer("```json\n{}\n```"), answer('```json\n""\n```'),
                     answer(empty, is_error=True), answer(empty, subtype="error_max_turns")):
            with self.subTest(text=text):
                code, written, output = self.run_script([], text=text)
                self.assertEqual((code, written), (1, []))
                self.assertRegex(output, "no clear list|did not end well|looked at something else")
                self.assertEqual(len(output.splitlines()), 1)


if __name__ == "__main__":
    unittest.main()
