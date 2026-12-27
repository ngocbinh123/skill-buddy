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
import urllib.parse
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import documents
import run_log

REPO_PATH = "repos/{owner}/{repo}"
AI_SIGNATURE = re.compile(r"^\s*(co-authored-by:.*(claude|cursor|copilot|\bai\b)|.*generated (by|with)\b.*(claude|cursor|copilot|\bai\b))",
                          re.IGNORECASE | re.MULTILINE)


class RepositoryError(documents.DocumentError):
    """Git or GitHub did not do what was asked."""


def run_program(repo: Path, command: List[str]) -> str:
    program = shutil.which(command[0])
    if program is None:
        raise RepositoryError(f"{command[0]} not found. Run the health check.")
    done = subprocess.run([program] + command[1:], cwd=str(repo), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          stdin=subprocess.DEVNULL)
    if done.returncode != 0:
        name = " ".join(item for item in command[:3] if not item.startswith("-"))
        raise RepositoryError(f"{name} failed: {done.stderr.decode('utf-8', 'replace').strip()}")
    return done.stdout.decode("utf-8", "replace")


def git(repo: Path, *arguments: str) -> str:
    return run_program(repo, ["git", "--literal-pathspecs"] + list(arguments))


def github(repo: Path, path: str, fields: Optional[Dict[str, str]] = None) -> Any:
    command = ["gh", "api", path]
    for name, value in (fields or {}).items():
        command += ["-f", f"{name}={value}"]
    return json.loads(run_program(repo, command))


def current_branch(repo: Path) -> str:
    """Return the name of the branch, or nothing if no branch is checked out."""
    return git(repo, "branch", "--show-current").strip()


def find_root(folder: Path) -> str:
    return git(folder, "rev-parse", "--show-toplevel").strip()


def reference_exists(repo: Path, name: str) -> bool:
    return bool(git(repo, "for-each-ref", "--format=%(refname)", name).strip())


def base_reference(repo: Path) -> Optional[str]:
    """Return the default branch, the one of the remote first. None only if there is no remote and no main."""
    has_remote = "origin" in git(repo, "remote").split()
    remote = git(repo, "for-each-ref", "--format=%(symref)", "refs/remotes/origin/HEAD").strip()
    names = [remote] + [f"refs/{place}/{name}" for place in ("remotes/origin", "heads") for name in ("main", "master")]
    found = next((name for name in names if name and reference_exists(repo, name)), None)
    if found is None and has_remote:
        raise RepositoryError("The default branch of the repo is not known. Ask the user to run: git remote set-head origin --auto")
    return found


def commits_ahead(repo: Path, branch: str = "HEAD", base: Optional[str] = None) -> List[str]:
    """Return the commits of the branch that are not on the default branch."""
    base = base or base_reference(repo)
    return git(repo, "rev-list", f"{base}..{branch}").split() if base else []


def is_changed(repo: Path, path: str) -> bool:
    return bool(git(repo, "status", "--porcelain", "--ignored", "--", path).strip())


def is_pushed(repo: Path) -> bool:
    """True if the remote had this state of the branch at the last contact."""
    name = f"refs/remotes/origin/{current_branch(repo)}"
    return reference_exists(repo, name) and git(repo, "rev-parse", name) == git(repo, "rev-parse", "HEAD")


def check_branch(run: "run_log.Run", base: Optional[str] = None) -> None:
    """Refuse the default branch, and a branch that holds commits with other files than those of the run."""
    branch, base = current_branch(run.repo), base or base_reference(run.repo)
    if not branch or branch in ("main", "master") or (base and re.sub(r"^refs/(heads|remotes/origin)/", "", base) == branch):
        raise RepositoryError("Do not commit to the default branch. Create the branch of the ticket first.")
    for commit in commits_ahead(run.repo, base=base):
        names = git(run.repo, "show", "-z", "--name-only", "--format=", commit).split("\0")
        others = [name for name in names if name.strip() and name.strip() not in run.log["files_written"]]
        if others:
            raise RepositoryError(f"The branch holds a commit that is not from this run: {commit[:9]}, {others[0]}. "
                                  "Ask the user.")


def default_branch(repo: Path) -> str:
    return github(repo, REPO_PATH)["default_branch"]


def read_ticket(repo: Path, number: int) -> Dict[str, Any]:
    ticket = github(repo, f"{REPO_PATH}/issues/{number}")
    if "pull_request" in ticket:
        raise RepositoryError(f"{number} is a pull request, not a ticket.")
    return {"number": number, "title": ticket["title"], "state": ticket["state"], "body": ticket["body"] or ""}


def read_reference(repo: Path, text: str) -> int:
    """Return the number of an issue in this repo, from a number or an address."""
    words = text.strip()
    number = re.fullmatch(r"#?(\d+)", words)
    if number:
        return int(number.group(1))
    address = re.fullmatch(r"https?://[^/]+/([^/]+/[^/]+)/issues/(\d+)(?:[?#].*)?", words)
    advice = "Offer the user to start from the text of that ticket, as an idea."
    if not address:
        raise RepositoryError(f"{words} is not an issue on GitHub. {advice}")
    if address.group(1).lower() != github(repo, REPO_PATH)["full_name"].lower():
        raise RepositoryError(f"{words} belongs to another repo. {advice}")
    return int(address.group(2))


def list_issues(repo: Path) -> List[Dict[str, Any]]:
    found: List[Dict[str, Any]] = []
    page = 1
    while True:
        items = github(repo, f"{REPO_PATH}/issues?state=open&per_page=100&page={page}")
        found += [item for item in items if "pull_request" not in item]
        if len(items) < 100:
            return found
        page += 1


def own_login(repo: Path) -> str:
    """The user of the GitHub CLI, or nothing if GitHub does not say it."""
    try:
        return github(repo, "user")["login"].lower()
    except (RepositoryError, ValueError, KeyError):
        return ""


def find_same_ticket(repo: Path, title: str, body: str) -> Optional[Dict[str, Any]]:
    def normal(text: Optional[str]) -> str:
        return " ".join((text or "").split())
    return next((item for item in list_issues(repo)
                 if normal(item["title"]) == normal(title) and normal(item["body"]) == normal(body)), None)


def create_ticket(repo: Path, title: str, body: str) -> Dict[str, Any]:
    """Create the issue once, also if the answer of GitHub got lost before. Only after the yes of the user."""
    problems = documents.check_ticket(body) + ([] if title.strip() else ["The ticket has no title."])
    if AI_SIGNATURE.search(title + "\n" + body):
        problems.append("The text holds the signature of an AI tool.")
    if problems:
        raise RepositoryError("The issue was not created:\n- " + "\n- ".join(problems))
    existing = find_same_ticket(repo, title, body)
    if existing:
        return {"number": existing["number"], "address": existing["html_url"], "created": False}
    try:
        item = github(repo, f"{REPO_PATH}/issues", {"title": title, "body": body})
    except (RepositoryError, ValueError) as error:
        found = find_same_ticket(repo, title, body)
        if found is None:
            raise RepositoryError(f"The issue was not created. Show its text to the user. {error}")
        item = found
    return {"number": item["number"], "address": item["html_url"], "created": True}


def closes_ticket(body: Optional[str], ticket: int) -> bool:
    return bool(re.search(rf"\b(close[sd]?|fix(e[sd])?|resolve[sd]?) #{ticket}\b", body or "", re.IGNORECASE))


def list_pull_requests(run: run_log.Run, branch: str) -> List[Dict[str, Any]]:
    """Return the open and merged pull requests of this branch and ticket."""
    owner = github(run.repo, REPO_PATH)["owner"]["login"]
    head = urllib.parse.quote(f"{owner}:{branch}", safe=":/")
    items = github(run.repo, f"{REPO_PATH}/pulls?state=all&per_page=100&head={head}")
    return [item for item in items if closes_ticket(item["body"], run.log["ticket"])
            and (item["state"] == "open" or item.get("merged_at"))]


def holds_commit(repo: Path, newer: str, older: str) -> bool:
    try:
        git(repo, "merge-base", "--is-ancestor", older, newer)
        return True
    except RepositoryError:
        return False


def fetch_branch(repo: Path, branch: str) -> None:
    """Get the last state of a branch. It can be absent on the remote, so a failure is no error here."""
    try:
        git(repo, "fetch", "--quiet", "origin", branch)
    except RepositoryError:
        return


def find_pull_request(run: run_log.Run) -> Optional[str]:
    """Return the address of the pull request that holds all work of this run."""
    if any(is_changed(run.repo, path) for path in run.log["files_written"]):
        return None
    for branch in find_ticket_branches(run.repo, run.log["ticket"]):
        name = branch if reference_exists(run.repo, f"refs/heads/{branch}") else f"origin/{branch}"
        for item in list_pull_requests(run, branch):
            if not holds_commit(run.repo, item["head"]["sha"], name):
                fetch_branch(run.repo, branch)
            if holds_commit(run.repo, item["head"]["sha"], name):
                return item["html_url"]
    return None


def read_logs(repo: Path, reference: str) -> List[Dict[str, Any]]:
    """Return the run logs that are committed there. A file that is no run log is left out."""
    logs = []
    for path in git(repo, "ls-tree", "-r", "-z", "--name-only", reference, "docs/specs").split("\0"):
        if path.endswith("/run.json"):
            try:
                log = json.loads(git(repo, "show", f"{reference}:{path}"))
            except ValueError:
                continue
            if isinstance(log, dict) and isinstance(log.get("ticket"), int) and isinstance(log.get("name"), str):
                logs.append(log)
    return logs


def branch_runs(repo: Path) -> List[Tuple[str, Dict[str, Any]]]:
    """Return each branch with the run logs that it holds."""
    names = git(repo, "for-each-ref", "--format=%(refname)", "refs/heads", "refs/remotes").split()
    return [(re.sub(r"^refs/(heads|remotes/[^/]+)/", "", name), log) for name in names for log in read_logs(repo, name)]


def merged_runs(repo: Path) -> List[int]:
    """Return the tickets whose run is on the default branch, after a yes to the pull request."""
    base = base_reference(repo)
    logs = read_logs(repo, base) if base else []
    return [log["ticket"] for log in logs if "pull-request" in log.get("approvals", {})]


def find_ticket_branches(repo: Path, ticket: int) -> List[str]:
    """Return the branches that hold a run of this ticket."""
    return sorted({branch for branch, log in branch_runs(repo) if log["ticket"] == ticket})


def create_branch(repo: Path, name: str, ticket: int) -> str:
    git(repo, "check-ref-format", "--branch", name)
    exists = any(reference_exists(repo, f"refs/{place}/{name}") for place in ("heads", "remotes/origin"))
    local = f"refs/heads/{name}" if reference_exists(repo, f"refs/heads/{name}") else f"refs/remotes/origin/{name}"
    if exists and name not in find_ticket_branches(repo, ticket) and commits_ahead(repo, local):
        raise RepositoryError(f"The branch {name} exists and holds other work. Ask the user.")
    if exists:
        if current_branch(repo) != name:
            git(repo, "checkout", name)
        return f"On the existing branch {name}"
    if commits_ahead(repo):
        raise RepositoryError("The current branch holds commits that are not on the default branch. They would end up in the "
                              "pull request. Ask the user to switch to the default branch, or to push these commits first.")
    git(repo, "checkout", "-b", name)
    return f"Created the branch {name}"


def relative_path(repo: Path, path: str) -> str:
    target = (repo / path).resolve()
    try:
        return target.relative_to(repo.resolve()).as_posix()
    except ValueError:
        raise RepositoryError(f"{path} is outside the repo.")


def git_ignores(repo: Path, path: str) -> bool:
    """True for a path that Git leaves out and does not track yet."""
    try:
        return bool(run_program(repo, ["git", "check-ignore", "--", path]).strip())
    except RepositoryError:
        return False


def drop_folders(run: run_log.Run) -> List[str]:
    """A name that became a folder is no claim. The files in it must be claimed one by one."""
    run.log["files_written"] = [path for path in run.log["files_written"] if not (run.repo / path).is_dir()]
    return run.log["files_written"]


def claim_files(run: run_log.Run, paths: List[str]) -> List[str]:
    """Note the files that the run will write. Refuse a file with work of the user in it."""
    claimed = drop_folders(run)
    wanted = [relative_path(run.repo, path) for path in paths]
    for path in wanted:
        if (run.repo / path).is_dir():
            raise RepositoryError(f"{path} is a folder. Name each file.")
        if git_ignores(run.repo, path):
            raise RepositoryError(f"Git ignores {path}, so it would not be in the pull request. Ask the user.")
        if path not in claimed and is_changed(run.repo, path):
            raise RepositoryError(f"{path} holds changes that are not committed and not from this run. Ask the user.")
    run.log["files_written"] = sorted(set(claimed) | set(wanted))
    run.save()
    return wanted


def commit_files(run: run_log.Run, message: str) -> str:
    """Commit only files that this run wrote. Other changes stay as they are, also staged ones."""
    if AI_SIGNATURE.search(message):
        raise RepositoryError("The message holds the signature of an AI tool. Remove it.")
    check_branch(run)
    drop_folders(run)
    run.save()
    changed = [path for path in run.log["files_written"] if is_changed(run.repo, path)]
    if not changed:
        return "Nothing to commit."
    present = [path for path in changed if (run.repo / path).exists()]
    if present:
        git(run.repo, "add", "--", *present)
    git(run.repo, "commit", "-m", message, "--only", "--", *changed)
    return git(run.repo, "log", "-1", "--format=%h %s").strip()


def check_all_is_committed(run: run_log.Run) -> None:
    """The user accepted the files on the disk. Exactly these must be in the pull request."""
    paths = documents.result_paths(run.text("spec"))
    files = documents.list_result_files(run.repo, paths)
    files += [run.folder / name for name in ("spec.md", "plan.md", "validation.md", "plan-validation.md", "benchmark.md")]
    names = [path.relative_to(run.repo).as_posix() for path in files]
    names += git(run.repo, "ls-files", "--deleted", "--", *paths).splitlines()
    for name in names:
        if is_changed(run.repo, name):
            raise RepositoryError(f"{name} belongs to the run, but its last state is not committed. Claim it, or ask the user.")


def check_pull_request(run: run_log.Run, session: str, text: str) -> None:
    step = run_log.next_step(run, session)
    if step["next"] != "open-pull-request" or not run.pull_request_agreed(session):
        raise RepositoryError(f"The pull request cannot be opened now. Next step: {step['next']}. {step['reason']}")
    if not closes_ticket(text, run.log["ticket"]):
        raise RepositoryError(f'The text needs the line "Closes #{run.log["ticket"]}".')
    if AI_SIGNATURE.search(text):
        raise RepositoryError("The text holds the signature of an AI tool. Remove it.")
    given = set(text.splitlines())
    absent = [line for line in run_log.decision_lines(run) if line not in given]
    if absent:
        raise RepositoryError("The text lacks decisions of the model. Add these lines to the notes:\n" + "\n".join(absent))
    if run.log["approvals"]["pull-request"].get("files") != run.files_fingerprint():
        raise RepositoryError("A file of the run changed after the user agreed. Show what changed and ask again: run_log.py "
                              "change --subject result, then verify and approve.")
    problems = documents.check_form(documents.read_text(run.folder / "benchmark.md"), "benchmark")
    if problems:
        raise RepositoryError("benchmark.md is not complete:\n- " + "\n- ".join(problems))


def open_pull_request(run: run_log.Run, session: str, title: str, body: str) -> str:
    """Commit the last files, push, and open the pull request. Only after the yes of this session."""
    check_pull_request(run, session, title + "\n" + body)
    base, branch = default_branch(run.repo), current_branch(run.repo)
    if branch == base:
        raise RepositoryError("The work is on the default branch. Create the branch of the ticket first.")
    commit_files(run, f"[#{run.log['ticket']}] add benchmark and run log")
    check_all_is_committed(run)
    fetch_branch(run.repo, base)
    remote = f"refs/remotes/origin/{base}"
    check_branch(run, remote if reference_exists(run.repo, remote) else None)
    existing = [item["html_url"] for item in list_pull_requests(run, branch) if item["state"] == "open"]
    git(run.repo, "push", "-u", "origin", branch)
    if existing:
        return existing[0]
    return github(run.repo, f"{REPO_PATH}/pulls", {"title": title, "body": body, "head": branch, "base": base})["html_url"]


def load_run(arguments: argparse.Namespace) -> run_log.Run:
    return run_log.load_run(arguments)


def run_ticket(arguments: argparse.Namespace) -> Any:
    ticket = read_ticket(Path(arguments.repo), arguments.ticket)
    return dict(ticket, problems=documents.check_ticket(ticket["body"]))


def run_open_tickets(arguments: argparse.Namespace) -> Any:
    repo = Path(arguments.repo)
    me = own_login(repo)
    return [{"number": item["number"], "title": item["title"], "own": bool(me) and item["user"]["login"].lower() == me}
            for item in list_issues(repo)]


def run_reference(arguments: argparse.Namespace) -> Any:
    return {"ticket": read_reference(Path(arguments.repo), arguments.text)}


def read_input(name: str) -> str:
    return sys.stdin.read() if name == "-" else documents.read_text(Path(name))


def run_create_ticket(arguments: argparse.Namespace) -> Any:
    return create_ticket(Path(arguments.repo), arguments.title, read_input(arguments.body_file))


def run_branch(arguments: argparse.Namespace) -> Any:
    return create_branch(Path(arguments.repo), arguments.name, arguments.ticket)


def run_claim(arguments: argparse.Namespace) -> Any:
    return claim_files(load_run(arguments), arguments.paths)


def run_commit(arguments: argparse.Namespace) -> Any:
    return commit_files(load_run(arguments), arguments.message)


def run_pull_request(arguments: argparse.Namespace) -> Any:
    body = read_input(arguments.body_file)
    return open_pull_request(load_run(arguments), arguments.session, arguments.title, body)


def create_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Work with Git and GitHub for a run.")
    commands = parser.add_subparsers(dest="command", required=True)
    add = run_log.add_command
    add(commands, "ticket", run_ticket, "read a ticket and check its parts", False)
    listing = commands.add_parser("open-tickets", help="list the open tickets, to find duplicates")
    listing.add_argument("--repo", default=".")
    listing.set_defaults(run=run_open_tickets)
    reference = commands.add_parser("reference", help="read the ticket number from #5 or from an address")
    reference.add_argument("text")
    reference.set_defaults(run=run_reference)
    create = commands.add_parser("create-ticket", help="create an issue from an idea, only after a yes of the user")
    create.add_argument("--title", required=True)
    create.add_argument("--body-file", required=True, help="path, or - to read the text from the input")
    create.set_defaults(run=run_create_ticket)
    for command in (reference, create):
        command.add_argument("--repo", default=".")
    add(commands, "branch", run_branch, "create the branch of the ticket", False).add_argument("--name", required=True)
    add(commands, "claim", run_claim, "note files before the run writes them").add_argument("paths", nargs="+")
    add(commands, "commit", run_commit, "commit the files of the run").add_argument("--message", required=True)
    pull = add(commands, "pull-request", run_pull_request, "push and open the pull request")
    pull.add_argument("--title", required=True)
    pull.add_argument("--body-file", required=True, help="path, or - to read the text from the input")
    return parser


def main() -> int:
    documents.use_utf8()
    arguments = create_parser().parse_args()
    try:
        arguments.repo = find_root(Path(arguments.repo))
        print(json.dumps(arguments.run(arguments), indent=2, ensure_ascii=False))
        return 0
    except (documents.DocumentError, OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
