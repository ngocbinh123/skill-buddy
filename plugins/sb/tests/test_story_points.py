"""Tests for story_points.py. GitHub is replaced, so nothing leaves the computer."""
import contextlib
import io
import json
import subprocess
import sys
import unittest
import urllib.parse
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parent.parent / "skills" / "estimate-story-point" / "scripts"
CREATE_TICKET = SCRIPTS.parents[1] / "create-ticket" / "scripts"
sys.path.append(str(SCRIPTS))

import story_points  # noqa: E402

REPO = "repos/{owner}/{repo}"


class FakeGitHub:
    """Answers like the GitHub CLI. Names of labels ignore capital letters, as on GitHub."""

    def __init__(self, on_ticket=("bug",), in_repo=("bug",)):
        self.on_ticket, self.in_repo = list(on_ticket), list(dict.fromkeys(list(in_repo) + list(on_ticket)))
        self.changes, self.fail_removing = [], False

    def ticket(self):
        return {"number": 12, "title": "A title", "body": "A text", "html_url": "https://github.com/example/notes/issues/12",
                "labels": [{"name": name} for name in self.on_ticket]}

    def answer(self, path, method, fields):
        parts = [urllib.parse.unquote(part) for part in path[len(REPO):].strip("/").split("/")]
        if parts == ["issues", "13"]:
            return dict(self.ticket(), number=13, pull_request={})
        if parts == ["issues", "12"]:
            return self.ticket()
        if parts[0] == "labels" and method == "GET":
            return next(({"name": name} for name in self.in_repo if name.lower() == parts[1].lower()), None)
        if method == "GET" or parts[:2] not in (["labels"], ["issues", "12"]):
            return None
        self.changes.append((method, parts, fields))
        if parts == ["labels"]:
            self.in_repo.append(fields["name"])
        elif method == "POST":
            names = [next(name for name in self.in_repo if name.lower() == wanted.lower()) for wanted in fields["labels"]]
            self.on_ticket += [name for name in names if name not in self.on_ticket]
        elif self.fail_removing:
            return None
        else:
            self.on_ticket.remove(parts[3])
        return {}

    def run(self, program, arguments, text=None):
        method = arguments[arguments.index("--method") + 1] if "--method" in arguments else "GET"
        found = self.answer(arguments[1], method, json.loads(text) if text else None)
        if found is None:
            return subprocess.CompletedProcess(arguments, 1, b"", b"gh: Not Found (HTTP 404)")
        return subprocess.CompletedProcess(arguments, 0, json.dumps(found).encode("utf-8"), b"")


class StoryPointsTest(unittest.TestCase):
    def run_script(self, github, *arguments, state="ready", program="gh"):
        output, errors = io.StringIO(), io.StringIO()
        with mock.patch("sys.argv", ["story_points.py"] + list(arguments)), contextlib.redirect_stdout(output), \
                contextlib.redirect_stderr(errors), mock.patch.object(story_points.github_cli, "run", github.run), \
                mock.patch.object(story_points.github_cli, "find_program", return_value=program), \
                mock.patch.object(story_points.github_cli, "read_state", return_value=(state, "the advice")):
            code = story_points.main()
        return code, (json.loads(output.getvalue()) if output.getvalue() else errors.getvalue())

    def test_read_gives_what_the_estimate_needs(self):
        github = FakeGitHub(on_ticket=("bug", "SP:8"))
        for reference in ("12", "#12", "https://github.com/example/notes/issues/12", "https://github.com/Example/Notes/issues/12#top"):
            code, answer = self.run_script(github, "read", reference)
            self.assertEqual((code, answer), (0, {"number": 12, "title": "A title", "text": "A text", "story_points": ["SP:8"]}))
        self.assertEqual(github.changes, [])

    def test_each_number_of_the_scale_is_set(self):
        for points in ("1", "2", "3", "5", "8", "13"):
            github = FakeGitHub()
            code, answer = self.run_script(github, "set", "12", points)
            self.assertEqual((code, answer["story_points"], github.on_ticket), (0, [f"sp:{points}"], ["bug", f"sp:{points}"]))
            self.assertIn(f"sp:{points}", github.in_repo)

    def test_number_outside_the_scale_is_refused(self):
        for points in ("4", "0", "21", "three", "3.0"):
            github = FakeGitHub(on_ticket=("bug", "sp:8"))
            code, answer = self.run_script(github, "set", "12", points)
            self.assertEqual((code, github.changes), (2, []), points)
            self.assertIn("1, 2, 3, 5, 8, 13", answer)

    def test_older_labels_are_replaced_and_others_stay(self):
        others = ["bug", "sp", "sp:high", "wasp:3", "priority:high"]
        github = FakeGitHub(on_ticket=others + ["sp:5", "SP:8", "sp:21"], in_repo=("sp:3",))
        code, answer = self.run_script(github, "set", "12", "3")
        self.assertEqual((code, answer["story_points"], answer["removed"]), (0, ["sp:3"], ["sp:5", "SP:8", "sp:21"]))
        self.assertEqual(github.on_ticket, others + ["sp:3"])

    def test_same_number_in_capital_letters_counts_as_the_label(self):
        for github in (FakeGitHub(on_ticket=("bug", "SP:3", "sp:8")), FakeGitHub(on_ticket=("bug", "sp:8"), in_repo=("SP:3",))):
            code, answer = self.run_script(github, "set", "12", "3")
            self.assertEqual((code, answer["story_points"], sorted(github.on_ticket)), (0, ["SP:3"], ["SP:3", "bug"]))

    def test_second_run_changes_nothing(self):
        github = FakeGitHub()
        self.run_script(github, "set", "12", "3")
        github.changes.clear()
        code, answer = self.run_script(github, "set", "12", "3")
        self.assertEqual((code, answer["story_points"], answer["removed"], github.changes), (0, ["sp:3"], [], []))

    def test_failure_after_adding_is_reported_and_the_next_run_repairs_it(self):
        github = FakeGitHub(on_ticket=("bug", "SP:8", "sp:5"))
        github.fail_removing = True
        code, answer = self.run_script(github, "set", "12", "3")
        self.assertEqual((code, github.on_ticket), (2, ["bug", "SP:8", "sp:5", "sp:3"]))
        self.assertIn("SP:8, sp:5, sp:3", answer)
        github.fail_removing = False
        self.assertEqual(self.run_script(github, "set", "12", "3")[0], 0)
        self.assertEqual(github.on_ticket, ["bug", "sp:3"])

    def test_wrong_tickets_are_refused(self):
        for reference, words in (("13", "pull request"), ("99", "99"), ("https://github.com/example/other/issues/12", "another repo"),
                                 ("the last one", "number"), ("https://github.com/example/notes/pull/12", "number")):
            for command in (["read", reference], ["set", reference, "3"]):
                github = FakeGitHub()
                code, answer = self.run_script(github, *command)
                self.assertEqual((code, github.changes), (2, []), reference)
                self.assertIn(words, answer)

    def test_github_that_is_not_ready_is_explained(self):
        for state, program in (("absent", None), ("not signed in", "gh")):
            github = FakeGitHub()
            github.answer = lambda *_: None
            for command in (["read", "12"], ["set", "12", "3"]):
                code, answer = self.run_script(github, *command, state=state, program=program)
                self.assertEqual(code, 2)
                self.assertIn(f"GitHub: {state}. the advice", answer)

    def test_the_copy_of_github_cli_is_there(self):
        self.assertEqual((SCRIPTS / "github_cli.py").read_bytes(), (CREATE_TICKET / "github_cli.py").read_bytes())


if __name__ == "__main__":
    unittest.main()
