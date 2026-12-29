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
OLD = "0a1b2c3d4e5f60718293a4b5c6d7e8f901234567"
LINES, NORMAL = "repos/example/notes/pulls/12/comments", "repos/example/notes/issues/12/comments"


def finding(line=3, severity="important"):
    return {"file": "a.py", "line": line, "severity": severity, "summary": "It hides the error. Fix: raise it.", "failure_scenario": "No network.",
            "title": "A hidden error", "expected": "It stops.", "actual": "It goes on.", "likelihood": "rarely"}


def answer(text, **more):
    return json.dumps(dict({"type": "result", "subtype": "success", "is_error": False, "result": text}, **more))


def thread(summary, resolved=False, path="a.py", severity="important", author="Bot", line=None, replies=(), first_line=None, commit=OLD, number=1):
    """Each reply is a login and a text. The first comment has the older form, without a title."""
    body = f"{review_comments.LABELS[severity]}: {summary}\n\n**Example:** Something else.{review_comments.SIGNATURE}"
    nodes = [{"fullDatabaseId": str(number), "url": f"https://example.com/{number}", "body": body, "author": {"__typename": author, "login": "reviewer"}, "originalCommit": {"oid": commit} if commit else None}]
    nodes += [{"body": text, "author": {"__typename": "User", "login": login} if login else None} for login, text in replies]
    return {"path": path, "line": line, "originalLine": first_line, "isResolved": resolved, "comments": {"nodes": nodes}}


def checked(fixed=(), same=None, open_ones=(), **more):
    """Two equal answers to the question of review_check.py: which ids are fixed or not, and which old id a new finding is."""
    old = [{"id": place, "reason": "Seen.", "fixed": place in fixed} for place in (*fixed, *open_ones)]
    new = [{"number": number, "same_as": place} for number, place in (same or {}).items()]
    return json.dumps([dict({"is_error": False, "structured_output": {"old": old, "new": new}}, **more)] * 2)


def disagree(first, second):
    return json.dumps([json.loads(first)[0], json.loads(second)[0]])


class ReviewCommentsTest(unittest.TestCase):
    def run_script(self, findings, threads=(), refused=(), text=None, normal=(), fail=(), people=(), check=None):
        """Return the exit code, what was written, and the output. The bot wrote what is in normal, the logins what is in people."""
        written = []

        def run(command, input=None, **_):
            if input is None:
                comments = [{"body": body, "html_url": "https://example.com/n", "user": {"type": "Bot", "login": "reviewer"}} for body in normal]
                comments += [{"body": body, "html_url": "https://example.com/n", "user": {"type": "User", "login": login}} for login, body in people]
                return subprocess.CompletedProcess(command, 0, json.dumps(comments).encode("utf-8"), b"")
            fields = json.loads(input)
            if command[2] == "graphql":
                start = int(fields["variables"].get("after") or 0)
                page = {"nodes": list(threads)[start:start + 2], "pageInfo": {"hasNextPage": len(threads) > start + 2, "endCursor": str(start + 2)}}
                found = {"data": {"repository": {"pullRequest": {"reviewThreads": page}}}}
                return subprocess.CompletedProcess(command, 0, json.dumps(found).encode("utf-8"), b"")
            if fields.get("line") in fail or command[2] == NORMAL and NORMAL in fail:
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
        if check is not None:
            path.with_name("check.json").write_text(check, encoding="utf-8")
        with mock.patch("sys.argv", ["review_comments.py", str(path), "example/notes", "12", COMMIT]), \
                mock.patch("review_comments.shutil.which", return_value="gh"), \
                mock.patch("review_comments.subprocess.run", side_effect=run), \
                contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            return review_comments.main(), written, output.getvalue()

    def test_no_finding_writes_nothing_and_blocks_nothing(self):
        self.assertEqual(self.run_script([]), (0, [], "blocking=0\n"))

    def test_only_important_findings_block(self):
        for severities, blocking in (((), 0), (("nit", "pre_existing"), 0), (("important",), 1), (("nit", "important", "important"), 2), (("Critical",), 1)):
            with self.subTest(severities=severities):
                found = [finding(3 + place, severity) for place, severity in enumerate(severities)]
                code, written, output = self.run_script(found)
                self.assertEqual((code, output), (0, f"blocking={blocking}\n"))
                self.assertEqual("They block the merge" in written[-1][1]["body"] if written else False, blocking > 0)

    def test_the_layout_of_a_finding(self):
        body = self.run_script([dict(finding(3), title="A  hidden\nerror", likelihood="Rarely")])[1][0][1]["body"]
        self.assertEqual(body, "\n\n".join((
            "\U0001f534 **Important**: A hidden error", "It hides the error. Fix: raise it.", "**Example:** No network.",
            "**Expected:** It stops.", "**Actual:** It goes on.", "**How likely:** rarely")) + review_comments.SIGNATURE)

    def test_a_part_that_is_missing_is_named(self):
        body = self.run_script([{"file": "a.py", "line": 3, "severity": "important", "summary": "It hides the error.", "likelihood": "maybe"}])[1][0][1]["body"]
        self.assertIn("**Important**: Finding without a title\n\nIt hides", body)
        for part in ("Example", "Expected", "Actual", "How likely"):
            self.assertIn(f"**{part}:** The review did not say.", body)

    def test_an_earlier_finding_blocks_until_it_is_fixed_or_answered(self):
        text = "The number of tries is read from the wrong variable."
        for old, check, blocking in (
                (thread(text), checked(open_ones=["C1"]), 1), (thread(text), checked(fixed=["C1"]), 0), (thread(text), checked(), 1),
                (thread(text, resolved=True), checked(open_ones=["C1"]), 1), (thread(text, resolved=True), checked(fixed=["C1"]), 0),
                (thread(text, commit=COMMIT), checked(fixed=["C1"]), 1), (thread(text, commit=None), checked(fixed=["C1"]), 0),
                (thread(text, severity="nit"), None, 0), (thread(text, author="User"), None, 0),
                (thread(text, replies=[("example", "Ticket: #7")]), None, 0), (thread(text, commit=COMMIT, replies=[("example", "Ticket: #7")]), None, 0)):
            with self.subTest(old=old, check=check):
                code, written, output = self.run_script([], [old], check=check)
                self.assertEqual((code, output), (0, f"blocking={blocking}\n"))
                if blocking:
                    self.assertIn("Found earlier and not fixed: 1\n\n- \U0001f534 **Important** `a.py`, line None, [conversation](https://example.com/1): The number",
                                  written[0][1]["body"])

    def test_an_answer_counts_only_for_its_own_finding(self):
        threads = [thread("It hides the error of the push.", line=3, replies=[("example", "Ticket: #7")]),
                   thread("It hides the error of the fetch.", line=20, number=2, resolved=True)]
        self.assertEqual(self.run_script([], threads, check=checked(open_ones=["C2"]))[2], "blocking=1\n")
        self.assertEqual(self.run_script([finding(20)], threads, check=checked(open_ones=["C2"], same={0: "C2"}))[2], "blocking=1\n")
        self.assertEqual(self.run_script([finding(3)], threads, check=checked(fixed=["C2"], same={0: "C1"}))[2], "blocking=0\n")

    def test_only_what_both_answers_say_counts(self):
        old = thread("It is slow.")
        self.assertEqual(self.run_script([], [old], check=disagree(checked(fixed=["C1"]), checked(open_ones=["C1"])))[2], "blocking=1\n")
        self.assertEqual(self.run_script([], [old], check=disagree(checked(), checked(fixed=["C1"])))[2], "blocking=1\n")
        answered = thread("It is slow.", replies=[("example", "Ticket: #7")])
        for other in (None, "C9"):
            code, written, output = self.run_script([finding(3)], [answered], check=disagree(checked(same={0: "C1"}), checked(same={0: other})))
            self.assertEqual((output, written[0][0]), ("blocking=1\n", LINES))

    def test_one_answer_is_enough_for_a_match_of_a_small_finding(self):
        for first, second in ((checked(same={0: "C1"}), checked()), (checked(), checked(same={0: "C1"}))):
            for severity, paths in (("nit", [NORMAL]), ("important", [LINES, NORMAL])):
                written = self.run_script([finding(3, severity)], [thread("It is slow.")], check=disagree(first, second))[1]
                self.assertEqual([path for path, _ in written], paths)

    def test_a_fixed_finding_is_not_checked_again(self):
        old = [thread("It is slow."), thread("It is wrong.", number=2)]
        summary = self.run_script([], old, check=checked(fixed=["C1"], open_ones=["C2"]))[1][0][1]["body"]
        self.assertIn("still open in 4b1c264: C2 -->\n\n<!-- fixed: C1 -->", summary)
        with mock.patch("review_comments.ask_github", side_effect=[[{"body": summary, "html_url": "u", "user": {"type": "Bot", "login": "b"}}]]), \
                mock.patch("review_comments.read_threads", return_value=[{"id": "C1", "commit": ""}, {"id": "C2", "commit": ""}]):
            self.assertEqual(review_comments.read_old("example/notes", 12, COMMIT), ([{"id": "C2", "commit": "4b1c264"}], 1))
        summary = self.run_script([], old[:1], check=checked(fixed=["C1"]))[1][0][1]["body"]
        self.assertEqual(self.run_script([], old[:1], normal=[summary])[1:], ([], "blocking=0\n"))

    def test_a_push_back_to_the_blocked_commit_is_blocked_again(self):
        old = thread("It is slow.")
        fixed = self.run_script([], [old], check=checked(fixed=["C1"]))[1][0][1]["body"]
        written_here, marked = thread("It is slow.", commit=COMMIT), fixed.replace("<!-- fixed", "<!-- still open in 4b1c264: C1 -->\n\n<!-- fixed")
        for threads, normal in (([written_here], [fixed]), ([old], [marked])):
            self.assertEqual(self.run_script([], threads, normal=normal, check=checked(fixed=["C1"]))[2], "blocking=1\n")

    def test_what_was_open_in_a_commit_stays_open_in_it(self):
        old = [thread("It is slow."), thread("It is wrong.", number=2)]
        summary = self.run_script([], old, check=checked(fixed=["C2"], open_ones=["C1"]))[1][0][1]["body"]
        fixed = checked(fixed=["C1", "C2"])
        code, written, output = self.run_script([], old, normal=[summary], check=fixed)
        self.assertEqual(output, "blocking=1\n")
        self.assertIn("still open in 4b1c264: C1 -->", written[0][1]["body"])
        self.assertEqual(self.run_script([], old, normal=[summary, written[0][1]["body"]], check=fixed)[2], "blocking=1\n")
        self.assertEqual(self.run_script([], old, normal=[summary.replace("4b1c264", "0a1b2c3")], check=fixed)[2], "blocking=0\n")
        self.assertEqual(self.run_script([], old, people=[("stranger", summary)], check=fixed)[2], "blocking=0\n")
        answered = [thread("It is slow.", replies=[("example", "Ticket: #7")]), old[1]]
        self.assertEqual(self.run_script([], answered, normal=[summary], check=checked(fixed=["C2"]))[2], "blocking=0\n")

    def test_what_the_check_calls_fixed_is_named_with_the_reason(self):
        body = self.run_script([], [thread("It is slow.")], check=checked(fixed=["C1"]))[1][0][1]["body"]
        self.assertIn("Look at them before the merge: 1", body)
        self.assertIn("It is slow. Seen.", body)

    def test_a_divider_in_a_finding_does_not_cut_it(self):
        text = dict(finding(None), failure_scenario="a: 1\n\n---\n\nb: 2")
        body = self.run_script([text, finding(None)])[1][0][1]["body"]
        with mock.patch("review_comments.ask_github", side_effect=[[{"body": body, "html_url": "u", "user": {"type": "Bot", "login": "b"}}]]), \
                mock.patch("review_comments.read_threads", return_value=[]):
            old, following = review_comments.read_old("example/notes", 12, COMMIT)
        self.assertEqual(([entry["id"] for entry in old], following), (["F1", "F2"], 3))
        self.assertIn("b: 2", old[0]["details"])

    def test_without_a_clear_check_there_is_no_result(self):
        for check in (None, "", "null", "{}", checked(is_error=True), checked(structured_output=None), checked(structured_output={"old": []}),
                      checked(structured_output={"old": [{"id": "C1"}], "new": []})):
            with self.subTest(check=check):
                code, written, output = self.run_script([], [thread("It hides the error.")], check=check)
                self.assertEqual((code, written), (1, []))
                self.assertIn("no clear answer", output)

    def test_without_a_clear_check_no_new_finding_is_lost(self):
        code, written, output = self.run_script([finding(3), finding(9, "nit")], [thread("It is slow.")], check="")
        self.assertEqual((code, [(path, fields["line"]) for path, fields in written]), (1, [(LINES, 3), (LINES, 9)]))
        self.assertNotIn("blocking=", output)

    def test_a_wrong_match_can_be_seen(self):
        old = thread("The timeout is never set.", replies=[("example", "Won't fix: rare")])
        body = self.run_script([finding(3)], [old], check=checked(same={0: "C1"}))[1][0][1]["body"]
        self.assertIn("The timeout is never set. (now: A hidden error)", body)
        two = [finding(3), dict(finding(4, "nit"), title="A slow loop")]
        body = self.run_script(two, [thread("The timeout is never set.")], check=checked(open_ones=["C1"], same={0: "C1", 1: "C1"}))[1][0][1]["body"]
        self.assertIn("not fixed: 1\n\n- \U0001f534 **Important** `a.py`, line None, [conversation](https://example.com/1): The timeout is never set. (now: A hidden error; A slow loop)", body)
        self.assertNotIn("Found again", body)

    def test_a_finding_that_is_fixed_covers_no_new_one(self):
        for check, path in ((checked(fixed=["C1"], same={0: "C1"}), LINES), (checked(open_ones=["C1"], same={0: "C1"}), NORMAL)):
            written = self.run_script([finding(3, "nit")], [thread("It hides it.")], check=check)[1]
            self.assertEqual(written[0][0], path)

    def test_a_small_finding_that_is_found_again_is_named(self):
        code, written, output = self.run_script([finding(3, "nit")], [thread("It is slow.", severity="nit")], check=checked(same={0: "C1"}))
        self.assertEqual((output, [path for path, _ in written]), ("blocking=0\n", [NORMAL]))
        self.assertIn("Found again, does not block: 1", written[0][1]["body"])

    def test_a_known_finding_is_named_and_not_written_again(self):
        code, written, output = self.run_script([finding(3), finding(9)], [thread("It hides it.")], check=checked(fixed=["C1"], same={0: "C1", 1: None}))
        self.assertEqual((code, output, [path for path, _ in written]), (0, "blocking=2\n", [LINES, NORMAL]))
        self.assertEqual(written[0][1]["line"], 9)
        self.assertIn("New findings in 4b1c264: 1. Open Important findings: 2.", written[1][1]["body"])
        self.assertIn("Found earlier and not fixed: 1", written[1][1]["body"])

    def test_a_small_finding_or_its_answer_never_covers_an_important_one(self):
        for replies in ((), [("example", "Won't fix: a trial")]):
            small = thread("It hides the error.", severity="nit", replies=replies)
            code, written, output = self.run_script([finding(3)], [small], check=checked(same={0: "C1"}))
            self.assertEqual((output, written[0][0]), ("blocking=1\n", LINES))
            self.assertEqual(self.run_script([finding(3, "nit")], [small], check=checked(same={0: "C1"}))[2], "blocking=0\n")

    def test_an_id_that_does_not_exist_hides_no_finding(self):
        written = self.run_script([finding(3)], [thread("It hides it.")], check=checked(fixed=["C1"], same={0: "C9", 5: "C1"}))[1]
        self.assertEqual(written[0][0], LINES)

    def test_each_finding_is_a_comment_on_its_line(self):
        code, written, _ = self.run_script([finding(3), finding(9, "nit")])
        self.assertEqual(code, 0)
        self.assertEqual([(path, fields["path"], fields["line"]) for path, fields in written[:-1]],
                         [("repos/example/notes/pulls/12/comments", "a.py", 3), ("repos/example/notes/pulls/12/comments", "a.py", 9)])
        self.assertIn("**Important**: A hidden error\n\nIt hides the error.", written[0][1]["body"])
        self.assertIn("No network.", written[0][1]["body"])
        self.assertIn("**Nit**", written[1][1]["body"])

    def test_every_severity_of_the_review_is_known(self):
        code, written, _ = self.run_script([finding(3, "important"), finding(4, "nit"), finding(5, "pre_existing")])
        self.assertEqual((code, [path for path, _ in written]), (0, [LINES, LINES, LINES, NORMAL]))

    def test_an_unknown_severity_is_important(self):
        for severity in (None, "Critical"):
            self.assertIn("**Important**", self.run_script([dict(finding(3), severity=severity)])[1][0][1]["body"])

    def test_a_finding_without_a_line_in_the_change_goes_into_one_comment(self):
        code, written, _ = self.run_script([finding(3), finding(9), finding(None)], refused=[9])
        self.assertEqual((code, [path for path, _ in written]), (0, [LINES, NORMAL, NORMAL]))
        self.assertIn("**F1** `a.py`, line 9 in 4b1c264: ", written[1][1]["body"])
        self.assertIn("**F2** `a.py`, line None in 4b1c264: ", written[1][1]["body"])
        self.assertIn("`Won't fix F1: <reason>` or `Ticket F1: #<number>`", written[1][1]["body"])

    def test_the_form_of_an_answer(self):
        for login, reply, decided in (("example", "Won't fix: it is only a trial.", True), ("example", "won\u2019t fix : a trial", True),
                                      ("example", "> It hides the error.\n\nWon't fix: a trial\n\n---\n_Sent from a tool_", True),
                                      ("example", "Won't fix", False), ("example", "Won't fix:\n\n---\n_Sent from a tool_", False),
                                      ("example", "Won't fix:\r\n\r\nbye", False), ("example", "> Won't fix: a trial", False),
                                      ("example", "We won't fix: a trial", False), ("example", "Not fixed: a trial", False),
                                      ("example", "Ticket: #7", True), ("example", "ticket : #7 for later", True), ("example", "Ticket: 7", False),
                                      ("example", "Ticket: #", False), ("example", "Ticket:\n#7", False), ("example", "A ticket is proposed.", False), ("example", "See ticket: #7", False),
                                      ("example", "> Ticket: #7", False), ("example", "Ticket F1: 7", False), ("stranger", "Ticket: #7", False),
                                      ("stranger", "Won't fix: a trial", False), (None, "Won't fix: a trial", False)):
            for resolved in (False, True):
                with self.subTest(login=login, reply=reply, resolved=resolved):
                    old = thread("It hides the error.", resolved, replies=[("example", "Why?"), (login, reply)])
                    code, written, output = self.run_script([finding(3)], [old], check=checked(open_ones=["C1"], same={0: "C1"}))
                    self.assertEqual((code, output, len(written)), (0, f"blocking={0 if decided else 1}\n", 1))
                    self.assertEqual("Decided by the project owner: 1" in written[0][1]["body"], decided)

    def test_the_owner_answers_a_finding_without_a_line_by_its_number(self):
        second = dict(finding(9), summary="The number of tries is read from the wrong variable.")
        first = self.run_script([finding(None), second], refused=[9])[1][0][1]["body"].replace("4b1c264", "0a1b2c3")
        for login, text, answered in (("example", "Won't fix F2: a trial", True), ("example", "won\u2019t fix f2: a trial", True), ("example", "Ticket F2: #7", True),
                                      ("example", "Ticket: #7", False), ("example", "Won't fix F1: a trial", False), ("example", "Won't fix F22: a trial", False),
                                      ("example", "Won't fix F2:", False), ("stranger", "Won't fix F2: a trial", False)):
            with self.subTest(login=login, text=text):
                output = self.run_script([], normal=[first], people=[(login, text)], check=checked(fixed=["F1"], open_ones=["F2"]))[2]
                self.assertEqual(output, f"blocking={0 if answered else 1}\n")
        both = [("example", "Won't fix F1: a trial\nTicket F2: #7")]
        self.assertEqual(self.run_script([], normal=[first], people=both)[2], "blocking=0\n")
        code, written, _ = self.run_script([finding(None)], normal=[first], people=both, check=checked(same={0: None}))
        self.assertIn("**F3** `a.py`", written[0][1]["body"])
        body = self.run_script([], normal=[first], check=checked(fixed=["F1"], open_ones=["F2"]))[1][0][1]["body"]
        self.assertIn("`a.py`, line 9, [F2](https://example.com/n): A hidden error", body)

    def test_a_number_that_was_decided_is_not_used_again(self):
        self.assertIn("**F5** `a.py`", self.run_script([finding(None)], people=[("example", "Won't fix F4: a trial")])[1][0][1]["body"])

    def test_an_edit_on_the_web_page_hides_no_finding(self):
        old = thread("It is slow.")
        old["comments"]["nodes"][0]["body"] = old["comments"]["nodes"][0]["body"].replace("\n", "\r\n")
        self.assertEqual(self.run_script([], [old], check=checked(open_ones=["C1"]))[2], "blocking=1\n")
        numbered = self.run_script([finding(None)])[1][0][1]["body"].replace("\n", "\r\n")
        self.assertEqual(self.run_script([], normal=[numbered], check=checked(open_ones=["F1"]))[2], "blocking=1\n")

    def test_a_number_in_a_mark_is_not_used_again(self):
        for mark in ("<!-- fixed: C9 F4 -->", "<!-- still open in 0a1b2c3: F4 C9 -->"):
            summary = f"Text\n\n{mark}{review_comments.SIGNATURE}"
            self.assertIn("**F5** `a.py`", self.run_script([finding(None)], normal=[summary])[1][0][1]["body"])

    def test_a_finding_that_github_does_not_take_gets_a_number(self):
        code, written, output = self.run_script([finding(3), finding(5), finding(9)], refused=[3], fail=[5])
        self.assertEqual((code, [path for path, _ in written]), (0, [LINES, NORMAL, NORMAL]))
        self.assertIn("**F2** `a.py`, line 5", written[1][1]["body"])
        self.assertIn("rate limit", output)

    def test_a_finding_that_cannot_be_written_at_all_gives_no_result(self):
        code, _, output = self.run_script([finding(5)], fail=[5, NORMAL])
        self.assertEqual(code, 1)
        self.assertNotIn("blocking=", output)

    def test_a_name_in_the_code_calls_nobody(self):
        body = self.run_script([dict(finding(3), summary="Pin @types/node, see `@types/node`. One ` alone.\n@alice wrote `x`.\n```\n@property\n```")])[1][0][1]["body"]
        self.assertIn("Pin @\u200btypes/node, see `@types/node`. One ` alone.\n@\u200balice", body)
        self.assertIn("\n@property\n", body)

    def test_a_finding_can_quote_the_sentence_about_another_change(self):
        text = answer(f"Done.\n```json\n{json.dumps([finding(3)])}\n```\nI did not test '{review_comments.OTHER_CHANGE}'.")
        self.assertEqual(self.run_script([], text=text)[0], 0)

    def test_an_unclear_answer_gives_no_result(self):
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
