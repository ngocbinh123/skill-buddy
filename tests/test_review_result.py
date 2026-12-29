"""Tests for review_result.py. GitHub is replaced, so nothing leaves the computer."""
import contextlib
import io
import json
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import review_result  # noqa: E402

COMMIT = "4b1c26463a6641c82549cc514a2982d298d9eb02"
LINK = "https://github.com/example/notes/actions/runs/7"
STATUS, REVIEWS, NORMAL = f"repos/example/notes/statuses/{COMMIT}", "repos/example/notes/pulls/12/reviews", "repos/example/notes/issues/12/comments"
WORKFLOW = Path(__file__).resolve().parents[1] / ".github" / "workflows" / "code-review.yml"


def approval(number, kind="Bot", state="APPROVED", signature=review_result.SIGNATURE):
    return {"id": number, "state": state, "user": {"type": kind} if kind else None, "body": f"Approve{signature}"}


class ReviewResultTest(unittest.TestCase):
    def run_script(self, review="success", comments="success", blocking="0", reviews=(), newest=COMMIT, statuses=(), pending="success", running="completed", base="main", refused="", meanwhile=None, reviewed="main"):
        """Return the exit code, what was written as method, path and fields, and the errors."""
        written, statuses = [], list(statuses)

        def run(command, input=None, **_):
            path = command[2]
            if input is None:
                found = {"status": running} if "/actions/runs/" in path else list(statuses) if "/statuses" in path else list(reviews) if "/reviews" in path else {"head": {"sha": newest}, "base": {"ref": base, "repo": {"default_branch": "main"}}}
                return subprocess.CompletedProcess(command, 0, json.dumps(found).encode("utf-8"), b"")
            if refused and path.endswith(refused):
                return subprocess.CompletedProcess(command, 1, b"", b"gh: GitHub Actions is not permitted to approve pull requests. (HTTP 422)")
            if "/statuses/" in path:
                statuses[:0] = [json.loads(input)] + ([meanwhile] if meanwhile else [])
            written.append((command[command.index("--method") + 1], path, json.loads(input)))
            return subprocess.CompletedProcess(command, 0, b'{"id": 90}', b"")

        output, errors = io.StringIO(), io.StringIO()
        with mock.patch("sys.argv", ["review_result.py", "example/notes", "12", COMMIT, LINK, pending, review, comments, f"--blocking={blocking}", f"--base={reviewed}"]), \
                mock.patch("review_comments.shutil.which", return_value="gh"), \
                mock.patch("review_comments.subprocess.run", side_effect=run), \
                contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
            code = review_result.main()
        self.output = output.getvalue()
        return code, written, errors.getvalue()

    def test_without_an_important_finding_it_passes_and_approves_exactly_this_commit(self):
        code, written, _ = self.run_script()
        self.assertEqual((code, [(method, path) for method, path, _ in written]), (0, [("POST", STATUS), ("POST", REVIEWS)]))
        self.assertEqual((written[0][2]["state"], written[0][2]["context"], written[0][2]["target_url"]), ("success", "code-review result", LINK))
        self.assertEqual((written[1][2]["event"], written[1][2]["commit_id"]), ("APPROVE", COMMIT))

    def test_an_open_important_finding_blocks_and_does_not_approve(self):
        code, written, _ = self.run_script(blocking="2")
        self.assertEqual((code, len(written), written[0][1], written[0][2]["state"]), (0, 1, STATUS, "failure"))
        self.assertIn("2", written[0][2]["description"])

    def test_a_failed_or_unclear_review_blocks_and_does_not_approve(self):
        for review, comments, blocking in (("failure", "skipped", ""), ("success", "failure", ""), ("success", "failure", "0"), ("failure", "success", "0"),
                                           ("success", "cancelled", "0"), ("success", "success", ""), ("success", "success", "none"), ("success", "success", "-1")):
            with self.subTest(review=review, comments=comments, blocking=blocking):
                code, written, _ = self.run_script(review, comments, blocking)
                self.assertEqual((code, len(written), written[0][1], written[0][2]["state"]), (0, 1, STATUS, "error"))

    def test_only_older_approvals_of_the_reviewer_are_taken_back(self):
        reviews = [approval(1), approval(2, kind="User"), approval(3, signature=""), approval(4, state="DISMISSED"), approval(5, kind=None), approval(90)]
        for blocking, dismissed in (("1", [1, 90]), ("0", [1])):
            with self.subTest(blocking=blocking):
                written = self.run_script(blocking=blocking, reviews=reviews)[1]
                self.assertEqual([path for method, path, _ in written if method == "PUT"], [f"{REVIEWS}/{number}/dismissals" for number in dismissed])

    def test_an_older_commit_changes_no_approval(self):
        code, written, _ = self.run_script(reviews=[approval(1)], newest="0a1b2c3d4e5f60718293a4b5c6d7e8f901234567")
        self.assertEqual((code, [path for _, path, _ in written]), (0, [STATUS]))

    def test_only_the_run_of_the_newest_status_can_approve(self):
        def status(state, link, context="code-review result"):
            return {"state": state, "context": context, "target_url": link}

        other = LINK + "9"
        for statuses, running, writes in (
                ([status("pending", other)], "in_progress", False), ([status("pending", other)], "completed", True),
                ([status("error", other)], "completed", False), ([status("failure", other), status("pending", LINK)], "completed", False),
                ([status("pending", LINK), status("failure", other)], "completed", True), ([status("error", None)], "completed", True),
                ([status("pending", "x", "another"), status("pending", other)], "in_progress", False)):
            with self.subTest(statuses=statuses, running=running):
                code, written, _ = self.run_script(statuses=statuses, running=running)
                self.assertEqual((code, bool(written)), (0, writes))
                self.assertEqual("problem=" in self.output, not writes)
                written = self.run_script(blocking="1", statuses=statuses, running=running)[1]
                self.assertEqual([fields["state"] for _, _, fields in written], [] if running == "in_progress" else ["failure"])

    def test_a_review_that_starts_in_the_same_moment_blocks_again(self):
        other = {"state": "pending", "context": "code-review result", "target_url": LINK + "9"}
        for blocking, state in (("0", "success"), ("1", "failure"), ("", "error")):
            written = self.run_script(blocking=blocking, meanwhile=other, running="in_progress")[1]
            self.assertEqual([(path, fields["state"]) for _, path, fields in written], [(STATUS, state), (STATUS, "pending")])
            self.assertEqual(written[1][2]["target_url"], LINK + "9")
            self.assertIn("problem=", self.output)

    def test_a_review_that_did_not_take_back_the_older_result_never_approves(self):
        done = [{"state": "failure", "context": "code-review result", "target_url": LINK + "9"}]
        written = self.run_script(statuses=done, pending="failure")[1]
        self.assertEqual([(path, fields["state"]) for _, path, fields in written], [(STATUS, "error")])
        self.assertIn("/review again", written[0][2]["description"])
        self.assertIn("problem=", self.output)

    def test_a_review_against_another_base_never_approves(self):
        for reviewed in ("feature/1", ""):
            written = self.run_script(reviewed=reviewed)[1]
            self.assertEqual([(path, fields["state"]) for _, path, fields in written], [(STATUS, "error")])

    def test_only_a_pull_request_into_the_default_branch_sets_the_status(self):
        for blocking, paths in (("0", [NORMAL]), ("1", []), ("", [])):
            code, written, _ = self.run_script(base="feature/1", blocking=blocking)
            self.assertEqual((code, [path for _, path, _ in written]), (0, paths))

    def test_a_refused_approval_is_said_on_the_pull_request(self):
        code, written, errors = self.run_script(refused="/reviews")
        self.assertEqual((code, [path for _, path, _ in written]), (1, [STATUS, NORMAL]))
        self.assertEqual(written[0][2]["state"], "success")
        self.assertIn("Allow GitHub Actions to create and approve pull requests", written[1][2]["body"])
        self.assertIn("not permitted", written[1][2]["body"])
        self.assertIn("not permitted", errors)

    def test_a_refused_status_stops_before_the_approval(self):
        self.assertEqual(self.run_script(refused=COMMIT)[:2], (1, []))

    def test_every_text_is_short_enough_for_a_status(self):
        for arguments in ({}, {"blocking": "12345"}, {"review": "failure"}):
            self.assertLessEqual(len(self.run_script(**arguments)[1][0][2]["description"]), 140)

    def test_no_job_has_the_name_of_the_status(self):
        lines = [line.strip() for line in WORKFLOW.read_text(encoding="utf-8").splitlines()]
        self.assertNotIn(f"name: {review_result.STATUS}", lines)


if __name__ == "__main__":
    unittest.main()
