#!/usr/bin/env python3
"""Work with Git and GitHub: read tickets, create the branch, commit, push, open the pull request.

Usage: python3 repository.py <command> --help
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

import documents
import run_log

REPO_PATH = "repos/{owner}/{repo}"
AI_SIGNATURE = re.compile(r"^\s*(co-authored-by:.*(claude|cursor|copilot|\bai\b)|.*generated (by|with)\b.*(claude|cursor|copilot|\bai\b))",
                          re.IGNORECASE | re.MULTILINE)


class RepositoryError(Exception):
    """Git or GitHub did not do what was asked."""


def run_program(repo: Path, command: List[str]) -> str:
    program = shutil.which(command[0])
    if program is None:
        raise RepositoryError(f"{command[0]} not found. Run the health check.")
    done = subprocess.run([program] + command[1:], cwd=str(repo), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          stdin=subprocess.DEVNULL)
    if done.returncode != 0:
        raise RepositoryError(f"{' '.join(command[:2])} failed: {done.stderr.decode('utf-8', 'replace').strip()}")
    return done.stdout.decode("utf-8", "replace")


def git(repo: Path, *arguments: str) -> str:
    return run_program(repo, ["git"] + list(arguments))


def github(repo: Path, path: str, fields: Optional[Dict[str, str]] = None) -> Any:
    command = ["gh", "api", path]
    for name, value in (fields or {}).items():
        command += ["-f", f"{name}={value}"]
    return json.loads(run_program(repo, command))


def current_branch(repo: Path) -> str:
    return git(repo, "symbolic-ref", "--short", "HEAD").strip()


def default_branch(repo: Path) -> str:
    return github(repo, REPO_PATH)["default_branch"]


def read_ticket(repo: Path, number: int) -> Dict[str, Any]:
    ticket = github(repo, f"{REPO_PATH}/issues/{number}")
    if "pull_request" in ticket:
        raise RepositoryError(f"{number} is a pull request, not a ticket.")
    return {"number": number, "title": ticket["title"], "state": ticket["state"], "body": ticket["body"] or ""}


def list_open_tickets(repo: Path) -> List[Dict[str, Any]]:
    found: List[Dict[str, Any]] = []
    page = 1
    while True:
        items = github(repo, f"{REPO_PATH}/issues?state=open&per_page=100&page={page}")
        found += [{"number": item["number"], "title": item["title"]} for item in items if "pull_request" not in item]
        if len(items) < 100:
            return found
        page += 1


def closes_ticket(body: Optional[str], ticket: int) -> bool:
    return bool(re.search(rf"\b(close[sd]?|fix(e[sd])?|resolve[sd]?) #{ticket}\b", body or "", re.IGNORECASE))


def find_pull_request(repo: Path, ticket: int) -> Optional[str]:
    """Return the address of the open or merged pull request of this branch and ticket."""
    try:
        owner = github(repo, REPO_PATH)["owner"]["login"]
        items = github(repo, f"{REPO_PATH}/pulls?state=all&per_page=100&head={owner}:{current_branch(repo)}")
    except RepositoryError:
        return None
    for item in items:
        if closes_ticket(item["body"], ticket) and (item["state"] == "open" or item.get("merged_at")):
            return item["html_url"]
    return None


def find_ticket_branches(repo: Path, ticket: int) -> List[str]:
    """Return the branches that hold a run of this ticket."""
    try:
        names = git(repo, "for-each-ref", "--format=%(refname)", "refs/heads", "refs/remotes").split()
    except RepositoryError:
        return []
    found = []
    for name in names:
        files = git(repo, "ls-tree", "-r", "--name-only", name, "docs/specs").splitlines()
        for path in files:
            if path.endswith("/run.json") and log_ticket(git(repo, "show", f"{name}:{path}")) == ticket:
                found.append(re.sub(r"^refs/(heads|remotes/[^/]+)/", "", name))
    return sorted(set(found))


def log_ticket(text: str) -> Optional[int]:
    try:
        return json.loads(text).get("ticket")
    except (ValueError, AttributeError):
        return None


def branch_exists(repo: Path, name: str) -> bool:
    return bool(git(repo, "for-each-ref", "--format=%(refname)", f"refs/heads/{name}").strip())


def create_branch(repo: Path, name: str, ticket: int) -> str:
    git(repo, "check-ref-format", "--branch", name)
    if name.startswith("-"):
        raise RepositoryError(f"Not a valid branch name: {name}")
    if branch_exists(repo, name):
        if current_branch(repo) != name and name not in find_ticket_branches(repo, ticket):
            raise RepositoryError(f"The branch {name} exists and holds other work. Ask the user.")
        if current_branch(repo) != name:
            git(repo, "checkout", name)
        return f"On the existing branch {name}"
    git(repo, "checkout", "-b", name)
    return f"Created the branch {name}"


def relative_path(repo: Path, path: str) -> str:
    target = (repo / path).resolve()
    try:
        return target.relative_to(repo.resolve()).as_posix()
    except ValueError:
        raise RepositoryError(f"{path} is outside the repo.")


def claim_files(run: run_log.Run, paths: List[str]) -> List[str]:
    """Note the files that the run will write. Refuse a file with work of the user in it."""
    claimed = run.log["files_written"]
    wanted = [relative_path(run.repo, path) for path in paths]
    for path in wanted:
        if (run.repo / path).is_dir():
            raise RepositoryError(f"{path} is a folder. Name each file.")
        if path not in claimed and git(run.repo, "status", "--porcelain", "--ignored", "--", path).strip():
            raise RepositoryError(f"{path} holds changes that are not committed and not from this run. Ask the user.")
    run.log["files_written"] = sorted(set(claimed) | set(wanted))
    run.save()
    return wanted


def commit_files(run: run_log.Run, message: str) -> str:
    """Commit only files that this run wrote. Other changes stay as they are, also staged ones."""
    if AI_SIGNATURE.search(message):
        raise RepositoryError("The message holds the signature of an AI tool. Remove it.")
    if current_branch(run.repo) in ("main", "master"):
        raise RepositoryError("Do not commit to the default branch. Create the branch of the ticket first.")
    changed = [path for path in run.log["files_written"]
               if git(run.repo, "status", "--porcelain", "--", path).strip()]
    if not changed:
        return "Nothing to commit."
    present = [path for path in changed if (run.repo / path).exists()]
    if present:
        git(run.repo, "add", "--", *present)
    git(run.repo, "commit", "-m", message, "--only", "--", *changed)
    return git(run.repo, "log", "-1", "--format=%h %s").strip()


def open_pull_request(run: run_log.Run, session: str, title: str, body: str) -> str:
    """Commit the last files, push, and open the pull request. Only after the yes of this session."""
    if not run.pull_request_agreed(session):
        raise RepositoryError("The user has not agreed to the pull request for this result in this session.")
    if not closes_ticket(body, run.log["ticket"]):
        raise RepositoryError(f'The text needs the line "Closes #{run.log["ticket"]}".')
    if AI_SIGNATURE.search(title + "\n" + body):
        raise RepositoryError("The text holds the signature of an AI tool. Remove it.")
    benchmark = documents.read_text(run.folder / "benchmark.md")
    problems = documents.check_form(benchmark, "benchmark")
    if problems:
        raise RepositoryError("benchmark.md is not complete:\n- " + "\n- ".join(problems))
    base, branch = default_branch(run.repo), current_branch(run.repo)
    if branch == base:
        raise RepositoryError("The work is on the default branch. Create the branch of the ticket first.")
    commit_files(run, f"[#{run.log['ticket']}] add benchmark and run log")
    git(run.repo, "push", "-u", "origin", branch)
    return github(run.repo, f"{REPO_PATH}/pulls", {"title": title, "body": body, "head": branch, "base": base})["html_url"]


def load_run(arguments: argparse.Namespace) -> run_log.Run:
    return run_log.load_run(arguments)


def run_ticket(arguments: argparse.Namespace) -> Any:
    ticket = read_ticket(Path(arguments.repo), arguments.ticket)
    return dict(ticket, problems=documents.check_ticket(ticket["body"]))


def run_open_tickets(arguments: argparse.Namespace) -> Any:
    return list_open_tickets(Path(arguments.repo))


def run_branch(arguments: argparse.Namespace) -> Any:
    return create_branch(Path(arguments.repo), arguments.name, arguments.ticket)


def run_claim(arguments: argparse.Namespace) -> Any:
    return claim_files(load_run(arguments), arguments.paths)


def run_commit(arguments: argparse.Namespace) -> Any:
    return commit_files(load_run(arguments), arguments.message)


def run_pull_request(arguments: argparse.Namespace) -> Any:
    body = documents.read_text(Path(arguments.body_file))
    return open_pull_request(load_run(arguments), arguments.session, arguments.title, body)


def create_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Work with Git and GitHub for a run.")
    commands = parser.add_subparsers(dest="command", required=True)
    add = run_log.add_command
    add(commands, "ticket", run_ticket, "read a ticket and check its parts", False)
    listing = commands.add_parser("open-tickets", help="list the open tickets, to find duplicates")
    listing.add_argument("--repo", default=".")
    listing.set_defaults(run=run_open_tickets)
    add(commands, "branch", run_branch, "create the branch of the ticket", False).add_argument("--name", required=True)
    add(commands, "claim", run_claim, "note files before the run writes them").add_argument("paths", nargs="+")
    add(commands, "commit", run_commit, "commit the files of the run").add_argument("--message", required=True)
    pull = add(commands, "pull-request", run_pull_request, "push and open the pull request")
    pull.add_argument("--title", required=True)
    pull.add_argument("--body-file", required=True)
    return parser


def main() -> int:
    arguments = create_parser().parse_args()
    try:
        print(json.dumps(arguments.run(arguments), indent=2, ensure_ascii=False))
        return 0
    except (RepositoryError, run_log.RunError, documents.DocumentError, OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
