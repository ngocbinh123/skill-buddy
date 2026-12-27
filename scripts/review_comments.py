"""Write the findings of a code review as comments on a pull request, or "Approve" if there is none.

Usage: review_comments.py <answer file> <owner/repo> <number> <commit>

The answer file is the output of: claude -p "/code-review <number>" --output-format json

The workflow code-review.yml runs it. "Approve" is only a comment: the project owner approves on GitHub.
Exit code: 0 if every finding is on the pull request, 1 if not.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

NAME = "🌸 Aurora"
# Each comment ends with it, so that the script finds its own ones, whatever account writes them.
SIGNATURE = f"\n\n— {NAME}, the reviewer <!-- code-review -->"
LABELS = {"important": "🔴 **Important**", "nit": "🟡 **Nit** (optional)", "pre_existing": "🟣 **Pre-existing**"}
OTHER_CHANGE = "Could not read GitHub pull request"
MENTION = re.compile(r"(```.*?```|`[^`\n]*`)|@(?=\w)", re.DOTALL)
WORD = re.compile(r"[a-z_]{4,}")
# Measured with 175 pairs of findings of the trial: 38 of 39 equal ones share more words, all different ones share fewer.
SAME_FROM = 0.42
NEAR = 25  # lines
SEPARATOR = "\n\n---\n\n"
THREADS = """query($owner: String!, $name: String!, $number: Int!, $after: String) {
  repository(owner: $owner, name: $name) { pullRequest(number: $number) { reviewThreads(first: 100, after: $after) {
    pageInfo { hasNextPage endCursor }
    nodes { isResolved path line comments(first: 1) { nodes { body author { __typename } } } } } } } }"""
NEXT_STEP = "Read the log of the job code-review, then re-run all jobs, not only the failed one."
LIST = re.compile(r"```json\s*\n(.*?)\n\s*```", re.DOTALL)
Finding = Dict[str, Any]


class ReviewError(Exception):
    """Says what is wrong and what to do."""


class NotInChangeError(ReviewError):
    """GitHub takes a comment only on a line that the change shows."""


def ask_github(path: str, fields: Optional[Dict[str, Any]] = None) -> Any:
    """Read from GitHub, or write if there are fields."""
    program = shutil.which("gh")
    if program is None:
        raise ReviewError("The GitHub CLI is absent. Install it first.")
    command = [program, "api", path] + (["--input", "-"] if fields else ["--paginate"])
    done = subprocess.run(command, input=json.dumps(fields).encode("utf-8") if fields else None,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    error = done.stderr.decode("utf-8", "replace").strip()
    if done.returncode != 0:
        raise (NotInChangeError if "HTTP 422" in error else ReviewError)(f"GitHub refused: {error}")
    return json.loads(done.stdout)


def read_findings(text: str) -> List[Finding]:
    """Return the one list of findings in the answer. Everything else is unclear, and never an approve."""
    try:
        answer = json.loads(text)
        if answer["is_error"] or answer["subtype"] != "success":
            raise ReviewError(f"The review did not end well: {json.dumps(answer.get('result'))} {NEXT_STEP}")
        before, text_of_list, _ = LIST.split(answer["result"])
        findings = json.loads(text_of_list)
        if not isinstance(findings, list) or not all(isinstance(finding, dict) for finding in findings):
            raise ValueError
    except (ValueError, KeyError, TypeError):
        # One line with escaped line breaks, so that GitHub does not read a part of it as a command.
        raise ReviewError(f"The answer has no clear list of findings. {NEXT_STEP} The answer: {json.dumps(text)[:3000]}")
    for finding in findings:
        if finding.get("severity") not in LABELS:
            finding["severity"] = "important"  # never too low
    if OTHER_CHANGE in before:
        raise ReviewError(f"The review could not read the pull request and looked at something else. {NEXT_STEP}")
    return findings


def quiet(text: str) -> str:
    """A name with an @ from the code must not call a stranger."""
    return MENTION.sub(lambda match: match.group(1) or "@\u200b", text)


def describe(finding: Finding) -> str:
    return quiet(f"{LABELS[finding['severity']]}: {finding.get('summary')}\n\n**Example:** {finding.get('failure_scenario')}") + SIGNATURE


def list_known(findings: List[Finding]) -> str:
    """Name each finding that is not written again, so that a wrong match never hides one."""
    if not findings:
        return ""
    lines = [f"- {LABELS[item['severity']]} `{item.get('file')}`, line {item.get('line')}: {' '.join(str(item.get('summary')).split())}"
             for item in findings]
    return quiet(f"\n\nTaken as known already: {len(findings)}\n\n" + "\n".join(lines))


def is_same(finding: Finding, text: str) -> bool:
    """The review words the same problem differently each time. So compare the words."""
    new, old = (set(WORD.findall(part.lower())) for part in (str(finding.get("summary")), text))
    return len(new & old) >= SAME_FROM * max(1, min(len(new), len(old)))


def read_threads(repo: str, number: int) -> List[Dict[str, Any]]:
    """Return the conversations of earlier reviews, with the summary of the finding."""
    owner, name = repo.split("/")
    variables: Dict[str, Any] = {"owner": owner, "name": name, "number": number}
    threads: List[Dict[str, Any]] = []
    more = True
    while more:
        answer = ask_github("graphql", {"query": THREADS, "variables": variables})
        page = answer["data"]["repository"]["pullRequest"]["reviewThreads"]
        threads += page["nodes"]
        more, variables["after"] = page["pageInfo"]["hasNextPage"], page["pageInfo"]["endCursor"]
    first = [(thread, thread["comments"]["nodes"][0]) for thread in threads]
    # A person can copy the signature, but cannot write as a bot. The author is empty if the account is gone.
    return [{"path": thread["path"], "line": thread["line"], "open": not thread["isResolved"], "text": comment["body"].split("**Example:**")[0],
             "important": comment["body"].startswith(LABELS["important"])}
            for thread, comment in first
            if (comment["author"] or {}).get("__typename") == "Bot" and comment["body"].endswith(SIGNATURE)]


def find_same(finding: Finding, threads: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """GitHub moves the line of a conversation with each push. It is empty if the line has changed since."""
    def is_near(line: Optional[int]) -> bool:
        return line is None or not isinstance(finding.get("line"), int) or abs(line - finding["line"]) <= NEAR

    return [thread for thread in threads if thread["path"] == finding.get("file") and is_near(thread["line"]) and is_same(finding, thread["text"])]


def is_handled(finding: Finding, threads: List[Dict[str, Any]]) -> bool:
    """A closed conversation is a decision. But only an open and important one is enough for an important problem."""
    same = find_same(finding, threads)
    if finding["severity"] == "important":
        return any(thread["open"] and thread["important"] for thread in same)
    return bool(same)


def is_decided(finding: Finding, threads: List[Dict[str, Any]]) -> bool:
    """A small finding is decided if someone closed its conversation. An important one is decided only when it is gone."""
    same = find_same(finding, threads)
    return finding["severity"] != "important" and bool(same) and not any(thread["open"] for thread in same)


def write_findings(repo: str, number: int, commit: str, findings: List[Finding], threads: List[Dict[str, Any]]) -> List[Finding]:
    """Return the findings that are on the pull request already."""
    elsewhere, problems = [], []
    new = [finding for finding in findings if not is_handled(finding, threads)]
    for finding in new:
        try:
            if not finding.get("file") or not isinstance(finding.get("line"), int):
                raise NotInChangeError
            ask_github(f"repos/{repo}/pulls/{number}/comments", {
                "commit_id": commit, "path": finding["file"], "line": finding["line"], "side": "RIGHT", "body": describe(finding)})
        except NotInChangeError:
            elsewhere.append(finding)
        except ReviewError as error:
            problems.append(str(error))
    known = [finding for finding in findings if finding not in new]
    try:
        known += write_elsewhere(repo, number, elsewhere) if elsewhere else []
    except ReviewError as error:
        problems.append(str(error))
    if problems:
        raise ReviewError(f"Not every finding is written. Problems: {len(problems)}. {NEXT_STEP} The first one: {problems[0]}")
    return known


def write_elsewhere(repo: str, number: int, findings: List[Finding]) -> List[Finding]:
    """Findings without a line in the change go into one normal comment. Return those that are in one already."""
    path = f"repos/{repo}/issues/{number}/comments"
    earlier = [part.split("**Example:**")[0] for comment in ask_github(f"{path}?per_page=100")
               if comment["user"]["type"] == "Bot" and comment["body"].endswith(SIGNATURE) for part in comment["body"].split(SEPARATOR)]
    new = [finding for finding in findings
           if not any(part.startswith(f"`{finding.get('file')}`") and is_same(finding, part)
                      and (finding["severity"] != "important" or LABELS["important"] in part) for part in earlier)]
    if new:
        ask_github(path, {"body": SEPARATOR.join(f"`{finding.get('file')}`, line {finding.get('line')}: {describe(finding)}" for finding in new)})
    return [finding for finding in findings if finding not in new]


def write_result(repo: str, number: int, commit: str, findings: List[Finding]) -> None:
    """Say what is not written again, and if there is nothing new, so that everyone sees that the review ran."""
    threads = read_threads(repo, number)
    decided = all(is_decided(finding, threads) for finding in findings)
    known = findings if decided else write_findings(repo, number, commit, findings, threads)
    still_open = sum(thread["open"] for thread in threads)
    important = sum(finding["severity"] == "important" for finding in known)
    if decided and not still_open:
        text = f"✅ **Approve**: the code review found no open problem in {commit[:7]}."
    elif len(known) == len(findings):
        text = f"No new finding in {commit[:7]}. Open conversations: {still_open}. Important findings that are still there: {important}."
    elif known:
        text = f"New findings in {commit[:7]}: {len(findings) - len(known)}."
    else:
        return
    ask_github(f"repos/{repo}/issues/{number}/comments", {"body": text + list_known(known) + SIGNATURE})


def main() -> int:
    parser = argparse.ArgumentParser(description="Write the findings of a code review on a pull request.")
    parser.add_argument("answer", type=Path)
    parser.add_argument("repo")
    parser.add_argument("number", type=int)
    parser.add_argument("commit")
    arguments = parser.parse_args()
    try:
        findings = read_findings(arguments.answer.read_text(encoding="utf-8"))
        write_result(arguments.repo, arguments.number, arguments.commit, findings)
    except ReviewError as error:
        print(error, file=sys.stderr)
        return 1
    print(f"Findings: {len(findings)}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
