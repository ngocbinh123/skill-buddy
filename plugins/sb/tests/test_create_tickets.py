"""Tests for create_tickets.py. GitHub is replaced, so nothing leaves the computer."""
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import support
from test_drafts import BUG, FEATURE

import create_tickets
import drafts

PARENT_FILE = "parent: 1.md"


class FakeGitHub:
    """Answers like GitHub and keeps what was sent."""

    def __init__(self, boards=1, types=("Task", "Bug", "Feature"), labels=("bug", "enhancement"), fail_at=None, lose_at=None):
        self.issues = {12: {"number": 12, "id": 1200, "title": "parent", "body": "", "labels": [], "assignees": [], "type": None}}
        self.boards, self.types, self.labels = boards, list(types), list(labels)
        self.fail_at, self.lose_at, self.fail_board = fail_at, lose_at, False
        self.links, self.status, self.sent = [], {}, 0

    def rest(self, path, fields=None):
        path = path.replace("repos/{owner}/{repo}", "")
        if not path:
            return {"full_name": "example/notes"}
        if path == "user":
            return {"login": "me"}
        if path.startswith("/assignees/"):
            if path.split("/")[-1] not in ("me", "kim"):
                raise create_tickets.GitHubError("HTTP 404")
            return {}
        if path == "/labels" and fields:
            self.labels.append(fields["name"])
            return fields
        if path.startswith("/labels?"):
            return [{"name": name} for name in self.labels]
        if path == "/issues" and fields:
            self.sent += 1
            if self.sent == self.fail_at:
                raise create_tickets.GitHubError("HTTP 502")
            number = max(self.issues) + 1
            self.issues[number] = {"number": number, "id": number * 100, "title": fields["title"], "body": fields["body"],
                                   "html_url": f"https://example.com/{number}", "node_id": f"N{number}",
                                   "labels": [{"name": name} for name in fields["labels"]],
                                   "assignees": [{"login": name} for name in fields["assignees"]],
                                   "type": {"name": fields["type"]} if "type" in fields else None}
            if self.sent == self.lose_at:
                raise create_tickets.GitHubError("timeout")
            return self.issues[number]
        if path.startswith("/issues?"):
            return [item for item in self.issues.values() if item["number"] != 12]
        if path.split("?")[0].endswith("/sub_issues"):
            if fields:
                self.links.append((int(path.split("/")[2]), fields["sub_issue_id"] // 100))
                return {}
            return [{"number": child} for parent, child in self.links if parent == int(path.split("/")[2])]
        number = int(path.split("/")[2])
        if number not in self.issues:
            raise create_tickets.GitHubError("HTTP 404")
        return self.issues[number]

    def graphql(self, query, **values):
        if "projectsV2" in query:
            boards = [{"id": f"B{i}", "number": i, "title": f"board {i}", "closed": False,
                       "field": {"id": "F", "options": [{"id": "T", "name": "Todo"}, {"id": "D", "name": "Done"}]}}
                      for i in range(1, self.boards + 1)]
            return {"repository": {"nameWithOwner": "example/notes", "projectsV2": {"nodes": boards},
                                   "issueTypes": {"nodes": [{"name": name} for name in self.types]} if self.types else None}}
        if "addProjectV2ItemById" in query:
            if self.fail_board:
                raise create_tickets.GitHubError("HTTP 502")
            value = self.status.get(values["content"])
            return {"addProjectV2ItemById": {"item": {"id": values["content"], "fieldValueByName": value and {"name": value}}}}
        self.status[values["item"]] = "Todo"
        return {}


class CreateTicketsTest(unittest.TestCase):
    def setUp(self):
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.folder = Path(holder.name)
        self.github = FakeGitHub()

    def write(self, *texts):
        return [self.write_one(f"{index}.md", text) for index, text in enumerate(texts, 1)]

    def write_one(self, name, text):
        path = self.folder / name
        path.write_text(text, encoding="utf-8")
        return str(path)

    def run_script(self, *arguments, state="ready"):
        output, errors = io.StringIO(), io.StringIO()
        with mock.patch("sys.argv", ["create_tickets.py"] + list(arguments)), contextlib.redirect_stdout(output), \
                contextlib.redirect_stderr(errors), mock.patch.object(create_tickets, "rest", self.github.rest), \
                mock.patch.object(create_tickets, "graphql", self.github.graphql), \
                mock.patch.object(create_tickets.github_cli, "read_state", return_value=(state, "advice")):
            code = create_tickets.main()
        return code, (json.loads(output.getvalue()) if output.getvalue() else errors.getvalue())

    def made(self):
        return [item for number, item in self.github.issues.items() if number > 12]

    def test_one_ticket_has_everything(self):
        code, answer = self.run_script("create", *self.write(FEATURE))
        self.assertEqual(code, 0, answer)
        ticket = answer["tickets"][0]
        self.assertEqual((ticket["address"], ticket["labels"], ticket["assignees"], ticket["type"], ticket["status"]),
                         ("https://example.com/13", ["enhancement", "priority:medium"], ["me"], "Feature", "Todo"))
        self.assertIn("priority:medium", self.github.labels)
        self.assertNotIn("title:", self.made()[0]["body"])

    def test_named_assignee_and_existing_parent(self):
        code, answer = self.run_script("create", *self.write(BUG))
        self.assertEqual(code, 0, answer)
        self.assertEqual((answer["tickets"][0]["assignees"], answer["tickets"][0]["type"]), (["kim"], "Bug"))
        self.assertEqual(self.github.links, [(12, 13)])

    def test_parent_of_the_same_run_comes_first(self):
        child = FEATURE.replace("type:", "parent: 3.md\ntype:")
        code, answer = self.run_script("create", *self.write(child, child.replace("subfolders\n", "archives\n", 1), FEATURE))
        self.assertEqual(code, 0, answer)
        self.assertEqual(self.github.links, [(13, 14), (13, 15)])

    def test_nothing_is_created_if_one_draft_or_person_or_parent_is_wrong(self):
        for wrong, words in ((FEATURE.replace("## Goal", "## Aim"), "Aim"), (BUG.replace("kim", "nobody"), "nobody"),
                             (BUG.replace("#12", "#99"), "99"), (BUG.replace("#12", "9.md"), "9.md"),
                             (FEATURE.replace("type:", "parent: 2.md\ntype:"), "2.md")):
            code, answer = self.run_script("create", *self.write(FEATURE, wrong))
            self.assertEqual((code, self.made()), (2, []), words)
            self.assertIn(words, str(answer))

    def test_nothing_is_created_if_github_is_not_ready(self):
        code, answer = self.run_script("create", *self.write(FEATURE), state="not signed in")
        self.assertEqual((code, self.made()), (2, []))
        self.assertIn("not signed in", str(answer))

    def three(self):
        return self.write(FEATURE, FEATURE.replace("subfolders\n", "b\n", 1), FEATURE.replace("subfolders\n", "c\n", 1))

    def test_second_run_goes_on_after_a_stop(self):
        self.github.fail_at = 2
        files = self.three()
        code, answer = self.run_script("create", *files)
        self.assertEqual((code, len(answer["tickets"]), len(answer["absent"])), (2, 1, 2))
        self.github.fail_at = None
        code, answer = self.run_script("create", *files)
        self.assertEqual((code, len(self.made()), len(answer["tickets"])), (0, 3, 3))

    def test_lost_answer_makes_no_second_ticket(self):
        self.github.lose_at = 1
        files = self.write(FEATURE)
        self.assertEqual(self.run_script("create", *files)[0], 0)
        self.assertEqual(len(self.made()), 1)

    def test_older_ticket_with_the_same_text_is_not_taken(self):
        self.assertEqual(self.run_script("create", *self.write(FEATURE))[0], 0)
        self.assertEqual(self.run_script("create", self.write_one("new.md", FEATURE))[0], 0)
        self.assertEqual(len(self.made()), 2)

    def test_ticket_without_status_and_link_is_completed(self):
        self.github.fail_board = True
        files = self.write(BUG)
        code, answer = self.run_script("create", *files)
        self.assertEqual((code, len(self.made()), self.github.links), (2, 1, []))
        self.assertIn("13", str(answer))
        self.github.fail_board = False
        self.assertEqual(self.run_script("create", *files)[0], 0)
        self.assertEqual((len(self.made()), self.github.links, self.github.status), (1, [(12, 13)], {"N13": "Todo"}))
        self.assertEqual(self.run_script("create", *files)[0], 0)
        self.assertEqual(self.github.links, [(12, 13)])

    def test_status_that_someone_changed_stays(self):
        files = self.write(FEATURE)
        self.run_script("create", *files)
        self.github.status["N13"] = "Done"
        self.run_script("create", *files)
        self.assertEqual(self.github.status, {"N13": "Done"})

    def test_repo_without_board_and_types(self):
        self.github = FakeGitHub(boards=0, types=())
        code, answer = self.run_script("create", *self.write(FEATURE))
        self.assertEqual((code, answer["tickets"][0]["type"], answer["tickets"][0]["status"]), (0, None, None))
        self.assertIn("board", " ".join(answer["notes"]))

    def test_tickets_are_created_if_graphql_is_blocked(self):
        self.github.graphql = mock.Mock(side_effect=create_tickets.GitHubError("GraphQL is not available; use REST. (HTTP 403)"))
        files = self.write(FEATURE, FEATURE.replace("type:", "parent: 1.md\ntype:").replace("subfolders\n", "archives\n", 1))
        for _ in range(2):  # the second run creates nothing twice
            code, answer = self.run_script("create", "--board", "first", *files)
            self.assertEqual(code, 0, answer)
            self.assertEqual(len(self.made()), 2)
            self.assertEqual(self.github.links, [(13, 14)])
            notes = " ".join(answer["notes"])
            self.assertIn("board, status and type are not set. The user can set them on GitHub. For the next tickets, the skill can set "
                          "them if it runs on the user's own computer. (GraphQL is not available)", notes)
            self.assertNotIn("gh auth refresh", notes)
        ticket = answer["tickets"][0]
        self.assertEqual((answer["repo"], ticket["labels"], ticket["assignees"], ticket["type"], ticket["board"], ticket["status"]),
                         ("example/notes", ["enhancement", "priority:medium"], ["me"], None, None, None))

    def test_nothing_is_created_if_graphql_fails_for_a_short_time(self):
        for error in ("HTTP 502", "GitHub does not answer: timeout", "API rate limit exceeded (HTTP 403)",
                      "Please wait a few minutes before you try again. (HTTP 403)"):
            self.github.graphql = mock.Mock(side_effect=create_tickets.GitHubError(error))
            code, answer = self.run_script("create", *self.write(FEATURE))
            self.assertEqual((code, self.made()), (2, []), error)
            self.assertIn(error, answer)
            self.assertIn("This run created nothing. Run the same command again.", answer)

    def test_board_is_set_if_the_second_try_can_read_it(self):
        self.fail_boards("error connecting to api.github.com", times=1)
        code, answer = self.run_script("create", *self.write(FEATURE))
        self.assertEqual((code, answer["tickets"][0]["board"], answer["tickets"][0]["status"]), (0, "board 1", "Todo"))

    def test_ticket_is_created_if_the_boards_can_never_be_read(self):
        for error in ("Your token has not been granted the required scopes: ['read:project'].", "Field 'projectsV2' doesn't exist"):
            self.github = FakeGitHub()
            self.fail_boards(error, times=2)
            code, answer = self.run_script("create", *self.write(FEATURE))
            self.assertEqual((code, answer["tickets"][0]["type"], answer["tickets"][0]["status"]), (0, "Feature", None))
            self.assertIn("gh auth refresh -s project", " ".join(answer["notes"]))
            self.assertIn(error, " ".join(answer["notes"]))

    def fail_boards(self, error, times):
        """Only the boards fail. The types can be read."""
        answer_all, failures = self.github.graphql, [error] * times

        def graphql(query, **values):
            if query == create_tickets.REPO_QUERY and failures:
                raise create_tickets.GitHubError(failures.pop())
            if query != create_tickets.TYPES_QUERY:
                return answer_all(query, **values)
            found = answer_all("projectsV2", **values)["repository"]
            return {"repository": {name: value for name, value in found.items() if name != "projectsV2"}}
        self.github.graphql = graphql

    def test_several_boards(self):
        self.github = FakeGitHub(boards=2)
        files = self.write(FEATURE)
        code, answer = self.run_script("create", *files)
        self.assertEqual((code, self.made()), (2, []))
        self.assertIn("board 2", str(answer))
        code, answer = self.run_script("create", *files, "--board", "first")
        self.assertEqual((code, answer["tickets"][0]["board"]), (0, "board 1"))
        self.assertEqual(self.run_script("create", self.write_one("x.md", FEATURE), "--board", "2")[1]["tickets"][0]["board"], "board 2")
        self.assertEqual(self.run_script("create", self.write_one("y.md", FEATURE), "--board", "7")[0], 2)

    def test_prepare_gives_all_that_a_draft_needs(self):
        with mock.patch.object(create_tickets, "DRAFTS_FOLDER", self.folder / "drafts"):
            code, answer = self.run_script("prepare", "--type", "bug", "--count", "2")
            self.assertEqual((code, answer["github"], len(answer["files"])), (0, "ready", 2))
            self.assertEqual(answer["form"], drafts.form("bug"))
            self.assertTrue(Path(answer["files"][0]).parent.is_dir())
            self.assertFalse(Path(answer["files"][0]).exists())
            code, answer = self.run_script("prepare", "--type", "bug", state="absent")
            self.assertEqual((code, answer["github"], answer["advice"]), (0, "absent", "advice"))


if __name__ == "__main__":
    unittest.main()
