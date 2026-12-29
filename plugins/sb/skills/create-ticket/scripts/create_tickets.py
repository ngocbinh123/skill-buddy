#!/usr/bin/env python3
"""Turn drafts into tickets on GitHub, once each.

Usage: python3 create_tickets.py prepare --type feature --count 1
       python3 create_tickets.py create <draft> [<draft> ...] [--board first|<number>]

Exit code: 0 if all is done, 2 if not. A second run with the same drafts goes on where the first one stopped.
"""
import argparse
import json
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

import drafts
import github_cli
from drafts import Draft, DraftError

REPO = "repos/{owner}/{repo}"
DRAFTS_FOLDER = Path(tempfile.gettempdir()) / "create-ticket"
ESTIMATE_SKILL = Path(__file__).resolve().parents[2] / "estimate-story-point"
LABEL_COLORS = {"enhancement": "a2eeef", "bug": "d73a4a", "priority:high": "b60205", "priority:medium": "fbca04", "priority:low": "0e8a16"}
FIRST_STATUS = "todo"
REPO_QUERY = """query($owner: String!, $repo: String!) { repository(owner: $owner, name: $repo) { nameWithOwner
  issueTypes(first: 50) { nodes { name } }
  projectsV2(first: 50) { nodes { id number title closed
    field(name: "Status") { ... on ProjectV2SingleSelectField { id options { id name } } } } } } }"""
TYPES_QUERY = """query($owner: String!, $repo: String!) { repository(owner: $owner, name: $repo) { nameWithOwner
  issueTypes(first: 50) { nodes { name } } } }"""
ADD_QUERY = """mutation($board: ID!, $content: ID!) { addProjectV2ItemById(input: {projectId: $board, contentId: $content}) {
  item { id fieldValueByName(name: "Status") { ... on ProjectV2ItemFieldSingleSelectValue { name } } } } }"""
STATUS_QUERY = """mutation($board: ID!, $item: ID!, $field: ID!, $option: String!) { updateProjectV2ItemFieldValue(input: {
  projectId: $board, itemId: $item, fieldId: $field, value: {singleSelectOptionId: $option}}) { projectV2Item { id } } }"""


class GitHubError(Exception):
    """GitHub did not do what was asked."""


def send(arguments: List[str], text: Optional[str] = None) -> Any:
    program = github_cli.find_program()
    if program is None:
        raise GitHubError("The GitHub CLI is not installed.")
    try:
        done = github_cli.run(program, ["api"] + arguments, text)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise GitHubError(f"GitHub does not answer: {error}")
    if done.returncode != 0:
        raise GitHubError((done.stderr or done.stdout).decode("utf-8", "replace").strip())
    answer = done.stdout.decode("utf-8", "replace").strip()
    return json.loads(answer) if answer else {}


def rest(path: str, fields: Optional[Dict[str, Any]] = None) -> Any:
    return send([path]) if fields is None else send([path, "--method", "POST", "--input", "-"], json.dumps(fields))


def graphql(query: str, **values: str) -> Any:
    answer = send(["graphql", "--input", "-"], json.dumps({"query": query, "variables": values}))
    if answer.get("errors"):
        raise GitHubError("; ".join(item.get("message", "") for item in answer["errors"]))
    return answer["data"]


class Repo:
    """What the repo offers: its boards and types."""

    def __init__(self) -> None:
        self.notes: List[str] = []
        owner, name = self.read_name()
        found = self.read_all(owner, name)
        self.name = found["nameWithOwner"]
        self.types = [item["name"] for item in (found.get("issueTypes") or {}).get("nodes", [])]
        self.boards = [item for item in (found.get("projectsV2") or {}).get("nodes", []) if item and not item["closed"]]

    def read_all(self, owner: str, name: str) -> Dict[str, Any]:
        """The boards and types. A ticket needs neither, so it is also created if they can never be read."""
        try:
            return graphql(REPO_QUERY, owner=owner, repo=name)["repository"]
        except GitHubError:
            pass  # the types show if only the boards cannot be read
        try:
            types = graphql(TYPES_QUERY, owner=owner, repo=name)["repository"]
        except GitHubError as error:
            if "graphql is not available" not in str(error).lower():
                raise GitHubError(f"{error}. This run created nothing. Run the same command again.")
            self.notes.append("The boards and types of the repo cannot be read here, so board, status and type are not set. "
                              "The user can set them on GitHub. For the next tickets, the skill can set them if it runs on the "
                              f"user's own computer. ({str(error).split(';')[0]})")
            return {"nameWithOwner": f"{owner}/{name}"}
        try:  # GitHub answers, so a short failure is over now
            return graphql(REPO_QUERY, owner=owner, repo=name)["repository"]
        except GitHubError as error:
            self.notes.append("The boards cannot be read, so no status is set. If the right to see them is absent, the user can give it "
                              f"with: gh auth refresh -s project. ({error})")
            return types

    @staticmethod
    def read_name() -> List[str]:
        return rest(REPO)["full_name"].split("/")

    def choose_board(self, wanted: Optional[str]) -> Optional[Dict[str, Any]]:
        if not self.boards:
            if not self.notes:
                self.notes.append("The repo has no open board, so no status is set.")
            return None
        if wanted == "first" or (wanted is None and len(self.boards) == 1):
            if len(self.boards) > 1:
                self.notes.append(f"The repo has {len(self.boards)} boards. The first one was taken: {self.boards[0]['title']}.")
            return self.boards[0]
        names = ", ".join(f"{item['number']} ({item['title']})" for item in self.boards)
        for item in self.boards:
            if str(item["number"]) == wanted:
                return item
        raise GitHubError(f"Say which board with --board: {names}.")

    def find_type(self, kind: str) -> Optional[str]:
        return next((name for name in self.types if name.lower() == kind), None)


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sort_parents_first(items: List[Draft]) -> List[Draft]:
    """A parent of the same run is named by its file. It has no parent of its own in this run."""
    names = {item.path.name for item in items}
    children = [item for item in items if item.parent in names]
    parents = [item for item in items if item.parent not in names]
    for child in children:
        if child.parent not in {item.path.name for item in parents}:
            raise DraftError(f"{child.path.name}: its parent {child.parent} is itself a sub-issue of this run, or the file itself.")
    return parents + children


def check_people_and_parents(items: List[Draft], me: str) -> List[str]:
    problems = []
    names = {item.path.name for item in items}
    for login in sorted({item.assignee.lstrip("@") or me for item in items}):
        try:
            rest(f"{REPO}/assignees/{login}")
        except GitHubError:
            problems.append(f"{login} cannot be assigned in this repo.")
    for parent in sorted({item.parent for item in items if item.parent and item.parent not in names}):
        try:
            rest(f"{REPO}/issues/{int(parent.lstrip('#'))}")
        except (GitHubError, ValueError):
            problems.append(f"The parent {parent} is neither an issue of this repo nor a draft of this run.")
    return problems


def add_labels(items: List[Draft], notes: List[str]) -> None:
    there = {item["name"].lower() for item in rest(f"{REPO}/labels?per_page=100")}
    for name in sorted({label for item in items for label in drafts.labels(item)}):
        if name not in there:
            rest(f"{REPO}/labels", {"name": name, "color": LABEL_COLORS[name]})
            notes.append(f"The label {name} was absent in the repo, so it was created.")


def normal(text: Optional[str]) -> str:
    return " ".join((text or "").split())


def find_lost_ticket(draft: Draft, me: str, used: List[int]) -> Optional[Dict[str, Any]]:
    """GitHub may have created the ticket although its answer got lost."""
    for item in rest(f"{REPO}/issues?state=all&per_page=100&creator={me}&since={draft.started}"):
        if (item["number"] not in used and item.get("created_at", draft.started) >= draft.started
                and normal(item["title"]) == normal(draft.title) and normal(item["body"]) == normal(draft.body)):
            return item
    return None


def create_ticket(draft: Draft, me: str, repo: Repo, used: List[int]) -> Dict[str, Any]:
    if draft.number:
        return rest(f"{REPO}/issues/{draft.number}")
    found = find_lost_ticket(draft, me, used) if draft.started else None
    if found is None:
        if not draft.started:
            draft.fields["started"] = now()
            drafts.write_field(draft.path, "started", draft.started)
        fields = {"title": draft.title, "body": draft.body, "labels": drafts.labels(draft),
                  "assignees": [draft.assignee.lstrip("@") or me]}
        kind = repo.find_type(draft.type)
        if kind:
            fields["type"] = kind
        try:
            found = rest(f"{REPO}/issues", fields)
        except GitHubError:
            found = find_lost_ticket(draft, me, used)
            if found is None:
                raise
    draft.fields["number"] = str(found["number"])
    drafts.write_field(draft.path, "number", draft.number)
    return found


def set_status(ticket: Dict[str, Any], board: Optional[Dict[str, Any]], notes: List[str]) -> Optional[str]:
    """Put the ticket on the board. A status that it has already stays."""
    if board is None:
        return None
    item = graphql(ADD_QUERY, board=board["id"], content=ticket["node_id"])["addProjectV2ItemById"]["item"]
    if item.get("fieldValueByName"):
        return item["fieldValueByName"]["name"]
    field = board.get("field") or {}
    option = next((entry for entry in field.get("options", []) if entry["name"].lower() == FIRST_STATUS), None)
    if option is None:
        note = f"The board {board['title']} has no status Todo, so no status is set."
        notes.extend([] if note in notes else [note])
        return None
    graphql(STATUS_QUERY, board=board["id"], item=item["id"], field=field["id"], option=option["id"])
    return option["name"]


def link_to_parent(draft: Draft, ticket: Dict[str, Any], numbers: Dict[str, int]) -> Optional[int]:
    if not draft.parent:
        return None
    parent = numbers.get(draft.parent) or int(draft.parent.lstrip("#"))
    path = f"{REPO}/issues/{parent}/sub_issues"
    if ticket["number"] not in [item["number"] for item in rest(f"{path}?per_page=100")]:
        rest(path, {"sub_issue_id": ticket["id"]})
    return parent


def describe(ticket: Dict[str, Any], board: Optional[Dict[str, Any]], status: Optional[str], parent: Optional[int]) -> Dict[str, Any]:
    return {"number": ticket["number"], "address": ticket["html_url"], "title": ticket["title"],
            "type": (ticket.get("type") or {}).get("name"), "labels": [item["name"] for item in ticket["labels"]],
            "assignees": [item["login"] for item in ticket["assignees"]], "board": board and board["title"], "status": status,
            "parent": parent}


def create_all(items: List[Draft], board_name: Optional[str]) -> Dict[str, Any]:
    items = sort_parents_first(items)
    me = rest("user")["login"]
    problems = check_people_and_parents(items, me)
    if problems:
        raise DraftError(" ".join(problems))
    repo = Repo()
    board = repo.choose_board(board_name)
    add_labels(items, repo.notes)
    numbers: Dict[str, int] = {}
    result: Dict[str, Any] = {"repo": repo.name, "tickets": [], "absent": [], "notes": repo.notes}
    for index, draft in enumerate(items):
        ticket = None
        try:
            ticket = create_ticket(draft, me, repo, list(numbers.values()))
            numbers[draft.path.name] = ticket["number"]
            status = set_status(ticket, board, repo.notes)
            parent = link_to_parent(draft, ticket, numbers)
        except GitHubError as error:
            if ticket:
                result["incomplete"] = f"{ticket['number']} exists, but its status or the link to its parent is absent."
            result["absent"] = [item.path.name for item in items[index + (1 if ticket else 0):]]
            result["error"] = f"{error}. Run the same command again: it goes on and creates nothing twice."
            return result
        result["tickets"].append(describe(ticket, board, status, parent))
    return result


def run_prepare(arguments: argparse.Namespace) -> Dict[str, Any]:
    state, advice = github_cli.read_state()
    DRAFTS_FOLDER.mkdir(parents=True, exist_ok=True)
    folder = Path(tempfile.mkdtemp(dir=str(DRAFTS_FOLDER), prefix=datetime.now().strftime("%y%m%d-%H%M-")))
    return {"github": state, "advice": advice, "files": [str(folder / f"{index}.md") for index in range(1, arguments.count + 1)],
            "form": drafts.form(arguments.type), "estimate_skill": ESTIMATE_SKILL.is_dir()}


def run_create(arguments: argparse.Namespace) -> Dict[str, Any]:
    items = [drafts.read(Path(name)) for name in arguments.drafts]
    problems = [f"{item.path.name}: {problem}" for item in items for problem in drafts.check(item)]
    if problems:
        raise DraftError("Nothing was created. Repair the drafts:\n- " + "\n- ".join(problems))
    state, advice = github_cli.read_state()
    if state != "ready":
        raise DraftError(f"Nothing was created. GitHub: {state}. {advice}")
    return create_all(items, arguments.board)


def create_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Turn drafts into tickets on GitHub.")
    commands = parser.add_subparsers(dest="command", required=True)
    prepare = commands.add_parser("prepare", help="say if GitHub is ready, and give the paths and the form for the drafts")
    prepare.add_argument("--type", choices=list(drafts.PARTS), required=True)
    prepare.add_argument("--count", type=int, default=1)
    prepare.set_defaults(run=run_prepare)
    create = commands.add_parser("create", help="check the drafts, then create the tickets")
    create.add_argument("drafts", nargs="+")
    create.add_argument("--board", help="the number of the board, or first")
    create.set_defaults(run=run_create)
    return parser


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    arguments = create_parser().parse_args()
    try:
        answer = arguments.run(arguments)
    except (DraftError, GitHubError, OSError, UnicodeDecodeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2
    print(json.dumps(answer, indent=2, ensure_ascii=False))
    return 2 if answer.get("error") else 0


if __name__ == "__main__":
    sys.exit(main())
