"""Tests for repository.py. GitHub is replaced, so nothing leaves the computer."""
import os
import subprocess
import sys
import unittest
from unittest import mock

import support
import documents
import repository
import run_log
from support import RepoTest
from test_run_log import FOLDER, RunLogTest

BENCHMARK = "# Benchmark\n\n## Runs\n\nOne.\n\n## Comparison\n\nFirst run.\n\n## Notes\n\nNone.\n"


class FakeGitHub:
    """Answers like GitHub and keeps what was sent."""

    def __init__(self, pulls=None):
        self.pulls = pulls or []
        self.sent = []

    def __call__(self, repo, path, fields=None):
        if fields is not None:
            self.sent.append(fields)
            self.pulls.append({"body": fields["body"], "state": "open", "html_url": "https://example.com/pull/1", "head": {}})
            return {"html_url": "https://example.com/pull/1"}
        if "/pulls?" in path:
            for item in [pull for pull in self.pulls if not pull["head"].get("fixed")]:
                item["head"]["sha"] = repository.git(repo, "rev-parse", "@{upstream}").strip()
            return self.pulls
        return {"default_branch": "main", "owner": {"login": "example"}, "full_name": "example/notes"}


class TicketGitHub:
    """Keeps issues. It can refuse to create one, or create it and lose the answer."""

    def __init__(self, fails="", issues=()):
        self.fails = fails
        self.issues = list(issues)

    def __call__(self, repo, path, fields=None):
        if fields is None:
            return self.issues if "/issues?" in path else {"full_name": "Example/Notes"}
        if self.fails == "refused":
            raise repository.RepositoryError("HTTP 403")
        item = {"number": len(self.issues) + 1, "html_url": "https://example.com/issues/1", **fields}
        self.issues.append(item)
        if self.fails == "lost":
            raise repository.RepositoryError("timeout")
        return item


TICKET = "## Goal\n\nCount.\n\n## Scope\n\n- Notes\n\n## Acceptance criteria\n\n- [ ] 3\n"


class RepositoryTest(RunLogTest):
    """Uses the set-up of the run log. The tests of the parent class are not repeated."""

    def setUp(self) -> None:
        super().setUp()
        origin = self.repo.parent / "origin.git"
        subprocess.run(["git", "init", "-q", "--bare", str(origin)], check=True)
        self.git("remote", "add", "origin", str(origin))
        self.origin = origin

    def run_object(self):
        return run_log.find_open_run(self.repo, 5)

    def pushed(self):
        done = subprocess.run(["git", "for-each-ref"], cwd=str(self.origin), stdout=subprocess.PIPE, check=True)
        return done.stdout.decode().strip()

    def test_work_of_the_user_is_in_no_commit(self):
        repository.create_branch(self.repo, "feature/5-note-counter", 5)
        self.write("README.md", "my own change\n")
        self.write("staged.txt", "mine\n")
        self.git("add", "staged.txt")
        run = self.run_object()
        repository.claim_files(run, ["skills/a.md"])
        self.write("skills/a.md", "x")
        repository.commit_files(run, "[#5] add a")
        names = self.git("show", "--name-only", "--format=", "HEAD").split()
        self.assertEqual(sorted(names), [FOLDER + "run.json", "skills/a.md"])
        self.assertIn("A  staged.txt", self.git("status", "--porcelain"))
        self.assertEqual((self.repo / "README.md").read_text(), "my own change\n")

    def test_file_with_work_of_the_user_cannot_be_claimed(self):
        self.write("README.md", "my own change\n")
        for path in ("README.md", "../outside.txt"):
            with self.assertRaises(repository.RepositoryError):
                repository.claim_files(self.run_object(), [path])

    def test_no_commit_on_the_default_branch_and_no_signature(self):
        with self.assertRaises(repository.RepositoryError):
            repository.commit_files(self.run_object(), "x")
        repository.create_branch(self.repo, "feature/5-x", 5)
        with self.assertRaises(repository.RepositoryError):
            repository.commit_files(self.run_object(), "x\n\nCo-Authored-By: Claude <a@example.com>")

    def test_branch_with_other_work_is_refused(self):
        self.git("checkout", "-q", "-b", "feature/5-x")
        self.git("commit", "-q", "--allow-empty", "-m", "mine")
        with self.assertRaises(repository.RepositoryError):
            repository.create_branch(self.repo, "feature/5-x", 5)

    def test_run_is_found_on_its_branch(self):
        repository.create_branch(self.repo, "feature/5-x", 5)
        repository.commit_files(self.run_object(), "[#5] start")
        self.git("checkout", "-q", "main")
        self.assertEqual(self.next(session=""), "switch-branch")
        self.assertEqual(repository.find_ticket_branches(self.repo, 5), ["feature/5-x"])

    def ready_for_pull_request(self, claimed=True):
        repository.create_branch(self.repo, "feature/5-x", 5)
        if claimed:
            names = ["SKILL.md", "evals/E1-three.md", "evals/E2-none.md"]
            files = [FOLDER + name for name in ("spec.md", "plan.md", "validation.md", "plan-validation.md")]
            repository.claim_files(self.run_object(), files + ["skills/note-counter/" + name for name in names])
        self.to_built()
        self.step("skill-verify", "result", "passed")
        repository.claim_files(self.run_object(), [FOLDER + "benchmark.md"])
        self.write(FOLDER + "benchmark.md", BENCHMARK)

    def test_nothing_is_pushed_without_a_yes(self):
        self.ready_for_pull_request()
        github = FakeGitHub()
        with mock.patch.object(repository, "github", github), self.assertRaises(repository.RepositoryError):
            repository.open_pull_request(self.run_object(), self.session, "t", "Closes #5")
        self.assertEqual((self.pushed(), github.sent), ("", []))

    def test_pull_request_after_a_yes(self):
        self.ready_for_pull_request()
        self.approve("result")
        github = FakeGitHub()
        with mock.patch.object(repository, "github", github):
            for body in ("no ticket", "Closes #5\n\nGenerated by Claude"):
                with self.assertRaises(repository.RepositoryError):
                    repository.open_pull_request(self.run_object(), self.session, "t", body)
            self.assertEqual(self.pushed(), "")
            repository.open_pull_request(self.run_object(), self.session, "t", "Closes #5")
        self.assertIn("feature/5-x", self.pushed())
        self.assertEqual(github.sent[0]["base"], "main")
        self.assertIn(FOLDER + "benchmark.md", self.git("ls-files"))

    def test_changed_spec_stops_the_pull_request(self):
        self.ready_for_pull_request()
        self.approve("result")
        path = self.repo / FOLDER / "spec.md"
        path.write_text(documents.read_text(path).replace("Count notes.", "Count more."), encoding="utf-8")
        with mock.patch.object(repository, "github", FakeGitHub()), self.assertRaises(repository.RepositoryError):
            repository.open_pull_request(self.run_object(), self.session, "t", "Closes #5")
        self.assertEqual(self.pushed(), "")

    def test_result_that_is_not_committed_stops_the_push(self):
        self.ready_for_pull_request(claimed=False)
        self.approve("result")
        with mock.patch.object(repository, "github", FakeGitHub()), self.assertRaises(repository.RepositoryError):
            repository.open_pull_request(self.run_object(), self.session, "t", "Closes #5")
        self.assertEqual(self.pushed(), "")

    def test_commits_of_the_user_are_not_taken_along(self):
        self.git("checkout", "-q", "-b", "mywork")
        self.write("draft.txt", "mine")
        self.git("add", "draft.txt")
        self.git("commit", "-q", "-m", "my work")
        with self.assertRaises(repository.RepositoryError):
            repository.create_branch(self.repo, "feature/5-x", 5)
        with self.assertRaises(repository.RepositoryError):
            repository.commit_files(self.run_object(), "[#5] start")

    def test_new_work_after_the_pull_request_is_not_finished(self):
        self.ready_for_pull_request()
        self.approve("result")
        github = FakeGitHub()
        with mock.patch.object(repository, "github", github):
            address = repository.open_pull_request(self.run_object(), self.session, "t", "Closes #5")
            self.assertEqual(repository.find_pull_request(self.run_object()), address)
            run_log.run_change(self.arguments(subject="result"))
            self.write("skills/note-counter/SKILL.md", "better")
            self.step("skill-cook", "result", "passed")
            self.step("skill-verify", "result", "passed")
            self.approve("result")
            self.assertIsNone(repository.find_pull_request(self.run_object()))
            self.assertEqual(repository.open_pull_request(self.run_object(), self.session, "t", "Closes #5"), address)
            self.assertEqual(repository.find_pull_request(self.run_object()), address)
        self.assertEqual(len(github.sent), 1)

    def test_unknown_default_branch_is_refused(self):
        self.git("branch", "-m", "main", "develop")
        for action in (lambda: repository.create_branch(self.repo, "feature/5-x", 5),
                       lambda: repository.commit_files(self.run_object(), "[#5] start")):
            with self.assertRaises(repository.RepositoryError):
                action()
        self.git("push", "-q", "origin", "develop")
        self.git("symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/develop")
        with self.assertRaises(repository.RepositoryError):
            repository.commit_files(self.run_object(), "[#5] start")
        repository.create_branch(self.repo, "feature/5-x", 5)

    def refuse_pull_request(self):
        with mock.patch.object(repository, "github", FakeGitHub()), self.assertRaises(repository.RepositoryError):
            repository.open_pull_request(self.run_object(), self.session, "t", "Closes #5")
        self.assertEqual(self.pushed(), "")

    def test_deleted_file_of_the_result_must_be_committed(self):
        self.write("skills/note-counter/old.py", "x")
        self.git("add", "-A", "skills")
        self.git("commit", "-q", "-m", "old")
        self.ready_for_pull_request()
        (self.repo / "skills/note-counter/old.py").unlink()
        self.step("skill-verify", "result", "passed")
        self.approve("result")
        self.refuse_pull_request()

    def test_edit_after_the_yes_stops_the_pull_request(self):
        self.ready_for_pull_request()
        self.approve("result")
        path = self.repo / FOLDER / "validation.md"
        path.write_text(documents.read_text(path) + "more\n", encoding="utf-8")
        self.refuse_pull_request()

    def test_missing_report_stops_the_pull_request(self):
        self.ready_for_pull_request()
        run = self.run_object()
        run.log["files_written"].remove(FOLDER + "validation.md")
        run.save()
        self.approve("result")
        self.refuse_pull_request()

    def test_ignored_files_do_not_belong_to_the_result(self):
        self.write(".gitignore", ".pytest_cache/\n")
        self.ready_for_pull_request()
        self.write("skills/note-counter/.pytest_cache/v", "x")
        self.approve("result")
        with mock.patch.object(repository, "github", FakeGitHub()):
            repository.open_pull_request(self.run_object(), self.session, "t", "Closes #5")
        self.assertIn("feature/5-x", self.pushed())

    def test_merged_pull_request_is_found_from_the_default_branch(self):
        self.ready_for_pull_request()
        self.approve("result")
        with mock.patch.object(repository, "github", FakeGitHub()) as github:
            address = repository.open_pull_request(self.run_object(), self.session, "t", "Closes #5")
            github.pulls[0]["head"] = {"sha": self.git("rev-parse", "HEAD").strip(), "fixed": True}
            github.pulls[0].update(state="closed", merged_at="2026-01-20")
            self.git("checkout", "-q", "main")
            self.git("merge", "-q", "--no-ff", "-m", "merge", "feature/5-x")
            self.assertEqual(repository.find_pull_request(self.run_object()), address)

    def test_github_out_of_reach_after_the_yes(self):
        self.ready_for_pull_request()
        self.approve("result")
        repository.commit_files(self.run_object(), "[#5] all")
        with mock.patch.object(repository, "github", side_effect=repository.RepositoryError("offline")):
            self.assertEqual(self.next(), "not-checked")

    def test_empty_branch_of_an_interrupted_run_is_used(self):
        repository.create_branch(self.repo, "feature/5-x", 5)
        self.git("checkout", "-q", "main")
        self.assertEqual(repository.create_branch(self.repo, "feature/5-x", 5), "On the existing branch feature/5-x")

    def test_folders_and_patterns_are_no_files(self):
        repository.create_branch(self.repo, "feature/5-x", 5)
        repository.claim_files(self.run_object(), ["skills/new", "docs/*.md"])
        self.write("docs/mine.md", "mine")
        repository.commit_files(self.run_object(), "[#5] start")
        self.assertNotIn("docs/mine.md", self.git("ls-files"))
        self.write("skills/new/mine.md", "mine")
        repository.commit_files(self.run_object(), "[#5] more")
        self.assertNotIn("skills/new/mine.md", self.git("ls-files"))

    def test_ignored_file_cannot_be_claimed(self):
        self.write(".gitignore", "skills/\n")
        with self.assertRaises(repository.RepositoryError):
            repository.claim_files(self.run_object(), ["skills/a.md"])

    def test_branch_that_exists_only_on_the_remote_is_used(self):
        repository.create_branch(self.repo, "feature/5-x", 5)
        repository.commit_files(self.run_object(), "[#5] start")
        self.git("push", "-q", "origin", "feature/5-x")
        self.git("checkout", "-q", "--detach", "main")
        self.git("branch", "-q", "-D", "feature/5-x")
        repository.create_branch(self.repo, "feature/5-x", 5)
        self.assertEqual(self.next(), "write-spec")

    def test_vietnamese_ticket_can_be_printed_on_every_system(self):
        script = str(support.SKILL_FOLDER / "scripts" / "documents.py")
        done = subprocess.run([sys.executable, script, "check", "ticket", "-"], input="## Đếm\n\nÍ\n".encode("utf-8"),
                              env=dict(os.environ, PYTHONIOENCODING="cp1252"), stdout=subprocess.PIPE)
        self.assertEqual(done.returncode, 1)

    def create(self, github, title="Skill: note-counter", body=TICKET):
        with mock.patch.object(repository, "github", github):
            return repository.create_ticket(self.repo, title, body)

    def test_issue_is_created_once(self):
        github = TicketGitHub()
        self.assertTrue(self.create(github)["created"])
        self.assertFalse(self.create(github, body=TICKET.replace("\n", "\r\n"))["created"])
        self.assertEqual(len(github.issues), 1)

    def test_lost_answer_does_not_lead_to_a_second_issue(self):
        github = TicketGitHub(fails="lost")
        self.assertEqual(self.create(github)["number"], 1)
        self.assertEqual(len(github.issues), 1)

    def test_refused_or_incomplete_issue_is_reported(self):
        for github, body, title in ((TicketGitHub(fails="refused"), TICKET, "x"), (TicketGitHub(), "## Goal\n\nx", "x"),
                                    (TicketGitHub(), TICKET, " "), (TicketGitHub(), TICKET + "\nGenerated by Claude", "x")):
            with self.assertRaises(repository.RepositoryError):
                self.create(github, title, body)
            self.assertEqual(github.issues, [])

    def test_ticket_reference(self):
        with mock.patch.object(repository, "github", TicketGitHub()):
            for text in ("5", "#5", "https://github.com/example/notes/issues/5", "https://github.com/example/notes/issues/5#x"):
                self.assertEqual(repository.read_reference(self.repo, text), 5)
            for text in ("AB-123", "https://github.com/example/other/issues/5", "https://example.com/browse/AB-1", ""):
                with self.assertRaises(repository.RepositoryError):
                    repository.read_reference(self.repo, text)

    def test_only_the_pull_request_of_this_ticket_counts(self):
        def pull(body, state, merged=None):
            return {"body": body, "state": state, "merged_at": merged, "html_url": "https://example.com/1",
                    "head": {"sha": self.git("rev-parse", "HEAD").strip(), "fixed": True}}
        repository.create_branch(self.repo, "feature/5-#x", 5)
        repository.commit_files(self.run_object(), "[#5] start")
        for item, found in ((pull("Closes #5", "open"), True), (pull("Closes #55", "open"), False),
                            (pull("Closes #5", "closed"), False), (pull("Closes #5", "closed", "2026-01-15"), True)):
            with mock.patch.object(repository, "github", FakeGitHub([item])):
                self.assertEqual(bool(repository.find_pull_request(self.run_object())), found)

    def test_every_decision_must_be_in_the_pull_request(self):
        self.ready_for_pull_request()
        run_log.run_mode(self.arguments(set="auto"))
        for point in ("Folder", "Solution"):
            run_log.run_decide(self.arguments(point=point, choice="a", reason="b"))
        run_log.run_approve(self.arguments(subject="result", by="model"))
        for mode in ("auto", "manual"):
            run_log.run_mode(self.arguments(set=mode))
            if mode == "manual":
                self.session = run_log.run_continue(self.arguments())["session"]
                run_log.run_approve(self.arguments(subject="result", by="user"))
            with mock.patch.object(repository, "github", FakeGitHub()):
                with self.assertRaisesRegex(repository.RepositoryError, "Solution"):
                    repository.open_pull_request(self.run_object(), self.session, "t", "Closes #5\n\n- **Folder:** a. b.")
        self.assertEqual(self.pushed(), "")
        with mock.patch.object(repository, "github", FakeGitHub()):
            repository.open_pull_request(self.run_object(), self.session, "t",
                                         "Closes #5\r\n\r\n- **Folder:** a. b.\r\n- **Solution:** a. b.")
        self.assertIn("feature/5-x", self.pushed())

    def test_open_tickets_say_who_wrote_them(self):
        issues = [{"number": 1, "title": "a", "user": {"login": "Me"}}, {"number": 2, "title": "b", "user": {"login": "other"}}]

        def github(repo, path, fields=None):
            return {"login": "me"} if path == "user" else issues
        with mock.patch.object(repository, "github", github):
            self.assertEqual([item["own"] for item in repository.run_open_tickets(self.arguments())], [True, False])

        def refused(repo, path, fields=None):
            if path == "user":
                raise repository.RepositoryError("HTTP 403")
            return issues
        with mock.patch.object(repository, "github", refused):
            self.assertEqual([item["own"] for item in repository.run_open_tickets(self.arguments())], [False, False])


def load_tests(loader, tests, pattern):
    suite = unittest.TestSuite()
    for name in loader.getTestCaseNames(RepositoryTest):
        if name in RepositoryTest.__dict__:
            suite.addTest(RepositoryTest(name))
    return suite


if __name__ == "__main__":
    unittest.main()
