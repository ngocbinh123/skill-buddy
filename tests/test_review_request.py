"""Tests for review_request.py. GitHub is replaced, so nothing leaves the computer."""
import contextlib
import io
import json
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import review_request  # noqa: E402

COMMIT = "4b1c26463a6641c82549cc514a2982d298d9eb02"
LINK = "https://github.com/example/notes/actions/runs/7"


class ReviewRequestTest(unittest.TestCase):
    def run_script(self, *arguments, source="example/notes", base="main", fail=False):
        """Return the exit code, what was written, the output and the errors."""
        written, self.states = [], []

        def run(command, input=None, **_):
            if fail:
                return subprocess.CompletedProcess(command, 1, b"", b"gh: rate limit (HTTP 403)")
            if input is None:
                repo = {"full_name": source} if source else None
                found = {"head": {"sha": COMMIT, "repo": repo}, "base": {"ref": base, "repo": {"default_branch": "main"}}}
                return subprocess.CompletedProcess(command, 0, json.dumps(found).encode("utf-8"), b"")
            if "/statuses/" in command[2]:
                self.states.append((command[2], json.loads(input)))
                return subprocess.CompletedProcess(command, 0, b"{}", b"")
            written.append(([part for part in command[2:-2] if part not in ("--method", "POST")], json.loads(input)["body"]))
            return subprocess.CompletedProcess(command, 0, b'{"id": 55}', b"")

        output, errors = io.StringIO(), io.StringIO()
        with mock.patch("sys.argv", ["review_request.py", *arguments]), \
                mock.patch("review_comments.shutil.which", return_value="gh"), \
                mock.patch("review_comments.subprocess.run", side_effect=run), \
                contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
            return review_request.main(), written, output.getvalue(), errors.getvalue()

    def end(self, review, comments, problem="", verdict="success"):
        code, written, _, _ = self.run_script("end", "example/notes", "55", COMMIT, LINK, review, comments, verdict, f"--problem={problem}")
        self.assertEqual((code, len(written)), (0, 1))
        self.assertEqual(written[0][0], ["repos/example/notes/issues/comments/55", "PATCH"])
        self.assertIn("4b1c264", written[0][1])
        self.assertIn(LINK, written[0][1])
        self.assertTrue(written[0][1].endswith(review_request.SIGNATURE))
        return written[0][1]

    def test_start_says_that_the_review_is_running(self):
        code, written, output, _ = self.run_script("start", "example/notes", "12", LINK)
        self.assertEqual((code, written[0][0]), (0, ["repos/example/notes/issues/12/comments"]))
        self.assertIn("is running", written[0][1])
        self.assertIn("4b1c264", written[0][1])
        self.assertIn(LINK, written[0][1])
        self.assertEqual(output.splitlines(), [f"commit={COMMIT}", "number=12", "comment=55"])

    def test_pending_takes_back_an_older_result_of_the_commit(self):
        self.run_script("pending", "example/notes", "12", COMMIT, LINK)
        self.assertEqual([(path, fields["state"], fields["context"]) for path, fields in self.states],
                         [(f"repos/example/notes/statuses/{COMMIT}", "pending", "code-review result")])
        self.run_script("pending", "example/notes", "12", COMMIT, LINK, base="feature/1")
        self.assertEqual(self.states, [])

    def test_a_fork_is_not_reviewed_and_the_answer_says_why(self):
        for source in ("stranger/notes", None):
            with self.subTest(source=source):
                code, written, output, errors = self.run_script("start", "example/notes", "12", LINK, source=source)
                self.assertEqual((code, output, len(written)), (1, "", 1))
                self.assertRegex(written[0][1], "failed(.|\n)*another repo")
                self.assertIn("another repo", errors)
                self.assertEqual(self.states, [])

    def test_end_says_done_only_if_every_job_is_done(self):
        self.assertIn("is done", self.end("success", "success"))
        self.assertIn("approval of this commit is not complete", self.end("success", "success", verdict="failure"))
        for review, comments in (("failure", "skipped"), ("cancelled", "skipped"), ("success", "failure"), ("success", "cancelled"), ("success", "skipped"), ("success", "")):
            with self.subTest(review=review, comments=comments):
                body = self.end(review, comments)
                self.assertIn("failed", body)
                self.assertNotIn("is done", body)
                self.assertEqual("newer" in body, "cancelled" in (review, comments))

    def test_end_says_if_another_review_decides(self):
        body = self.end("success", "success", "Another review of this commit gives the result.")
        self.assertIn("Another review", body)
        self.assertIn("is done. Another", body)

    def test_end_shows_the_reason_and_nothing_can_leave_its_block(self):
        body = self.end("success", "failure", "-The review did not end well:\n```\n@alice <!-- limit")
        self.assertIn("```text\n-The review did not end well: ''' @alice <!-- limit\n```\n", body)
        self.assertLess(len(self.end("success", "failure", "x" * 9000)), 1500)

    def test_an_error_of_github_is_not_hidden(self):
        for arguments in (("start", "example/notes", "12", LINK), ("end", "example/notes", "55", COMMIT, LINK, "success", "success", "success")):
            code, _, output, errors = self.run_script(*arguments, fail=True)
            self.assertEqual((code, output), (1, ""))
            self.assertIn("rate limit", errors)


if __name__ == "__main__":
    unittest.main()
