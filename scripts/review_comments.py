"""Write the findings of a code review as comments on a pull request, and count the ones that block the merge.

Usage: review_comments.py <answer file> <owner/repo> <number> <commit>

The answer file is the output of: claude -p "/code-review <number>" --output-format json
If the pull request has findings of earlier reviews, check.json next to it is a list of two answers to the question of review_check.py.

The workflow code-review.yml runs it. It prints the number of open Important findings, in the form of GITHUB_OUTPUT.
review_result.py then blocks or approves.
Exit code: 0 if every finding is on the pull request, 1 if not.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

NAME = "🌸 Aurora"
# Each comment ends with it, so that the script finds its own ones, whatever account writes them.
SIGNATURE = f"\n\n— {NAME}, the reviewer <!-- code-review -->"
LABELS = {"important": "🔴 **Important**", "nit": "🟡 **Nit** (optional)", "pre_existing": "🟣 **Pre-existing**"}
OTHER_CHANGE = "Could not read GitHub pull request"
MENTION = re.compile(r"(```.*?```|`[^`\n]*`)|@(?=\w)", re.DOTALL)
SEPARATOR = "\n\n---\n\n"
LIKELIHOODS = ("always", "sometimes", "rarely")
DECIDED = "Decided by the project owner"
# The end of a summary, which later reviews read: the ids of the older findings that are still open in this commit, and of the fixed ones.
STILL_OPEN = "\n\n<!-- still open in {commit}: {ids} -->"
FIXED = "\n\n<!-- fixed: {ids} -->"
MARK = re.compile(r"(?:\n\n<!-- still open in ([0-9a-f]{7}): ((?:[CF]\d+ ?)+) -->)?(?:\n\n<!-- fixed: ((?:[CF]\d+ ?)+) -->)?$")
NEXT_NUMBER = re.compile(re.escape(SEPARATOR) + r"(?=\*\*F\d+\*\* `)")
NOT_SAID = "The review did not say."
# The project owner writes one of the two at the start of a line. A phone writes another apostrophe.
# Only the form counts: nobody judges the reason, and nobody looks up the ticket.
# The number behind F is for a finding in a normal comment, because that has no conversation.
DECISION = re.compile(r"^[ \t]*(?:won['\u2019]t fix(?: F(\d+))?[ \t]*:[^\S\n]*\S|ticket(?: F(\d+))?[ \t]*:[^\S\n]*#\d+\b)",
                      re.IGNORECASE | re.MULTILINE)
NUMBERED = re.compile(r"\*\*F(\d+)\*\* `(.+?)`, line (.+?)(?: in ([0-9a-f]{7}))?: ")
THREADS = """query($owner: String!, $name: String!, $number: Int!, $after: String) {
  repository(owner: $owner, name: $name) { pullRequest(number: $number) { reviewThreads(first: 100, after: $after) {
    pageInfo { hasNextPage endCursor }
    nodes { isResolved path line originalLine comments(first: 100) { nodes { fullDatabaseId url body originalCommit { oid } author { __typename login } } } } } } } }"""
NEXT_STEP = "Read the log of the job code-review, then re-run all jobs, not only the failed one."
LIST = re.compile(r"```json\s*\n(.*?)\n\s*```", re.DOTALL)
Finding = Dict[str, Any]


class ReviewError(Exception):
    """Says what is wrong and what to do."""


class NotInChangeError(ReviewError):
    """GitHub takes a comment only on a line that the change shows."""


def ask_github(path: str, fields: Optional[Dict[str, Any]] = None, method: str = "POST") -> Any:
    """Read from GitHub, or write if there are fields."""
    program = shutil.which("gh")
    if program is None:
        raise ReviewError("The GitHub CLI is absent. Install it first.")
    command = [program, "api", path] + (["--method", method, "--input", "-"] if fields else ["--paginate"])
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
    """Priority, title, description with an example, expectation and actual result, how likely it is."""
    title = " ".join(str(finding.get("title") or "Finding without a title").split())
    likelihood = str(finding.get("likelihood")).strip().lower()
    return quiet("\n\n".join((
        f"{LABELS[finding['severity']]}: {title}",
        str(finding.get("summary") or NOT_SAID),
        f"**Example:** {finding.get('failure_scenario') or NOT_SAID}",
        f"**Expected:** {finding.get('expected') or NOT_SAID}",
        f"**Actual:** {finding.get('actual') or NOT_SAID}",
        f"**How likely:** {likelihood if likelihood in LIKELIHOODS else NOT_SAID}"))) + SIGNATURE


def read_title(text: str) -> str:
    """Return the first paragraph without the priority. In older comments this is the whole problem."""
    first = text.split("\n\n")[0]
    return next((first[len(label) + 2:] for label in LABELS.values() if first.startswith(label)), first)


def list_known(title: str, findings: List[Finding]) -> str:
    """Name each finding that is not written again, so that nothing is left out in silence."""
    if not findings:
        return ""
    lines = [f"- {LABELS[item['severity']]} `{item.get('file')}`, line {item.get('line')}, {item['place']}: {' '.join(str(item.get('summary')).split())}"
             for item in findings]
    return quiet(f"\n\n{title}: {len(findings)}\n\n" + "\n".join(lines))


def read_severity(text: str) -> str:
    return next((severity for severity, label in LABELS.items() if text.startswith(label)), "important")


def read_threads(repo: str, number: int) -> List[Finding]:
    """Return the findings of earlier reviews that have a conversation."""
    owner, name = repo.split("/")
    variables: Dict[str, Any] = {"owner": owner, "name": name, "number": number}
    threads: List[Dict[str, Any]] = []
    more = True
    while more:
        answer = ask_github("graphql", {"query": THREADS, "variables": variables})
        page = answer["data"]["repository"]["pullRequest"]["reviewThreads"]
        threads += page["nodes"]
        more, variables["after"] = page["pageInfo"]["hasNextPage"], page["pageInfo"]["endCursor"]
    first = [(thread, with_plain_line_breaks(thread["comments"]["nodes"][0])) for thread in threads]

    def is_from_owner(comment: Dict[str, Any]) -> bool:
        return (comment["author"] or {}).get("login") == owner

    # A person can copy the signature, but cannot write as a bot. The author is empty if the account is gone.
    return [{"id": f"C{comment['fullDatabaseId']}", "file": thread["path"], "line": thread["line"] or thread["originalLine"],
             "place": f"[conversation]({comment['url']})", "details": comment["body"][:-len(SIGNATURE)],
             "summary": read_title(comment["body"]), "severity": read_severity(comment["body"]),
             "commit": (comment["originalCommit"] or {}).get("oid", "")[:7],
             "decided": any(is_from_owner(reply) and DECISION.search(reply["body"]) for reply in thread["comments"]["nodes"])}
            for thread, comment in first
            if (comment["author"] or {}).get("__typename") == "Bot" and comment["body"].endswith(SIGNATURE)]


def with_plain_line_breaks(comment: Dict[str, Any]) -> Dict[str, Any]:
    """Who edits a comment on the web page of GitHub changes its line breaks."""
    return dict(comment, body=comment["body"].replace("\r\n", "\n"))


def read_old(repo: str, number: int, commit: str) -> Tuple[List[Finding], int]:
    """Return the findings of earlier reviews without the ones that were fixed, and the next free number for one without a conversation."""
    comments = [with_plain_line_breaks(comment) for comment in ask_github(f"repos/{repo}/issues/{number}/comments?per_page=100")]
    numbered, following = read_numbered(repo, comments)
    marks = [MARK.search(comment["body"][:-len(SIGNATURE)]) for comment in comments
             if (comment["user"] or {}).get("type") == "Bot" and comment["body"].endswith(SIGNATURE)]
    seen = {place for mark in marks if mark and mark.group(1) == commit[:7] for place in mark.group(2).split()}
    # Else the check of a long pull request gets longer each time. If the problem comes back, it is a new finding.
    fixed = {place for mark in marks if mark for place in (mark.group(3) or "").split()}
    # What was open in this commit once stays open in it, as if it was written here.
    old = [dict(finding, commit=commit[:7]) if finding["id"] in seen else finding
           for finding in read_threads(repo, number) + numbered]
    # The comment with a number can be gone, but the number stays in the marks. It must not get another finding.
    marked = [int(place[1:]) for mark in marks if mark for places in mark.group(2, 3) for place in (places or "").split() if place[0] == "F"]
    following = max([following] + [number + 1 for number in marked])
    # A push can go back to the commit in which it was open.
    return [finding for finding in old if finding["id"] not in fixed or finding["commit"] == commit[:7]], following


def read_numbered(repo: str, comments: List[Dict[str, Any]]) -> Tuple[List[Finding], int]:
    """Return the findings of earlier reviews in normal comments, and the next free number."""
    owner = repo.split("/")[0]
    decided = {int(found) for comment in comments if (comment["user"] or {}).get("login") == owner
               for groups in DECISION.findall(comment["body"]) for found in groups if found}
    parts = [(part, comment["html_url"]) for comment in comments
             if (comment["user"] or {}).get("type") == "Bot" and comment["body"].endswith(SIGNATURE) for part in NEXT_NUMBER.split(comment["body"])]
    matches = [(match, url) for match, url in ((NUMBERED.match(part), url) for part, url in parts) if match]
    # A number that the owner has decided already must not get another finding, also if the comment with it is gone.
    following = 1 + max(decided | {int(match.group(1)) for match, _ in matches}, default=0)
    return [{"id": f"F{match.group(1)}", "file": match.group(2), "line": match.group(3), "place": f"[F{match.group(1)}]({url})",
             "details": match.string[match.end():].replace(SIGNATURE, ""), "summary": read_title(match.string[match.end():]), "severity": read_severity(match.string[match.end():]),
             "commit": match.group(4) or "", "decided": int(match.group(1)) in decided} for match, url in matches], following


def is_open(finding: Finding) -> bool:
    """An earlier Important finding without an answer of the project owner blocks until it is fixed."""
    return finding["severity"] == "important" and not finding["decided"]


def needs_check(old: List[Finding], new: List[Finding]) -> bool:
    return any(map(is_open, old)) or bool(old and new)


def read_check(path: Path, old: List[Finding], new: List[Finding], commit: str) -> Dict[str, Any]:
    """Return which open Important findings are still there, which are fixed, and which new finding is an old one.
    The model was asked twice, because it can be wrong. Only what both answers say counts."""
    try:
        first, second = json.loads(path.read_text(encoding="utf-8")) if path.exists() else ()
        if first["is_error"] or second["is_error"]:
            raise ValueError
        reasons, others = ({item["id"]: str(item["reason"]) for item in answer["structured_output"]["old"] if item["fixed"] is True} for answer in (first, second))
        same, again = ({item["number"]: item["same_as"] for item in answer["structured_output"]["new"]} for answer in (first, second))
    except (ValueError, KeyError, TypeError):
        raise ReviewError(f"The check of the earlier findings gave no clear answer. {NEXT_STEP}")
    by_id = {finding["id"]: finding for finding in old}

    def find_match(number: int) -> Optional[Finding]:
        """For a small finding one answer is enough, because a match only saves a comment. An Important one would not be checked again
        if the match is wrong, so there both must agree."""
        places = [answer.get(number) for answer in (same, again)]
        if new[number]["severity"] == "important" and places[0] != places[1]:
            return None
        return next((by_id[place] for place in places if place in by_id), None)

    # In the same commit nothing can be fixed, whatever the check says.
    fixed = [dict(finding, summary=finding["summary"].rstrip(".") + ". " + reasons[finding["id"]]) for finding in old
             if is_open(finding) and finding["id"] in reasons and finding["id"] in others and finding["commit"] != commit[:7]]
    fixed_ids = {finding["id"] for finding in fixed}
    return {"still_there": [finding for finding in old if is_open(finding) and finding["id"] not in fixed_ids], "fixed": fixed,
            "same": {number: match for number, match in ((number, find_match(number)) for number in range(len(new))) if match}}


def write_findings(repo: str, number: int, commit: str, findings: List[Finding], following: int) -> None:
    elsewhere = []
    for finding in findings:
        try:
            if not finding.get("file") or not isinstance(finding.get("line"), int):
                raise NotInChangeError
            ask_github(f"repos/{repo}/pulls/{number}/comments", {
                "commit_id": commit, "path": finding["file"], "line": finding["line"], "side": "RIGHT", "body": describe(finding)})
        except NotInChangeError:
            elsewhere.append(finding)
        except ReviewError as error:
            # Then it goes into the normal comment, where it has a number and can be answered.
            print(error, file=sys.stderr)
            elsewhere.append(finding)
    if not elsewhere:
        return
    hint = ("These findings have no conversation, because they are not on a line of the change or GitHub did not take the comment. "
            f"To decide one, the project owner writes a normal comment with its number: `Won't fix F{following}: <reason>` or `Ticket F{following}: #<number>`")
    parts = [f"**F{place}** `{finding.get('file')}`, line {finding.get('line')} in {commit[:7]}: {describe(finding)}"
             for place, finding in enumerate(elsewhere, following)]
    ask_github(f"repos/{repo}/issues/{number}/comments", {"body": SEPARATOR.join([hint] + parts)})


def write_result(repo: str, number: int, commit: str, findings: List[Finding], check: Path) -> int:
    """Write the new findings, and name the older ones. Return how many Important ones block the merge."""
    old, following = read_old(repo, number, commit)
    try:
        checked = read_check(check, old, findings, commit) if needs_check(old, findings) else {"still_there": [], "fixed": [], "same": {}}
    except ReviewError:
        # The next review may miss one of them. So each is written, although it can be there already.
        write_findings(repo, number, commit, findings, following)
        raise
    new, open_ids = [], {finding["id"] for finding in checked["still_there"]}
    again: Dict[str, List[str]] = {}
    for place, finding in enumerate(findings):
        same = checked["same"].get(place)
        important = finding["severity"] == "important"
        # An older small finding, or the answer to one, never covers an important problem. And what is fixed covers nothing.
        if same is None or (important and same["severity"] != "important") or (not important and is_open(same) and same["id"] not in open_ids):
            new.append(finding)
            continue
        again.setdefault(same["id"], []).append(str(finding.get("title") or finding.get("summary")))
        if important and not same["decided"]:
            open_ids.add(same["id"])  # the review found it again, so it is not fixed
    write_findings(repo, number, commit, new, following)
    # With the new words, so that everyone sees a wrong match.
    old = [dict(finding, summary=f"{finding['summary']} (now: {'; '.join(again[finding['id']])})") if finding["id"] in again else finding for finding in old]
    still_there = [finding for finding in old if finding["id"] in open_ids]
    named = [finding for finding in old if finding["id"] in again and finding["id"] not in open_ids]
    blocking = sum(finding["severity"] == "important" for finding in new) + len(still_there)
    text = f"New findings in {commit[:7]}: {len(new)}. Open Important findings: {blocking}."
    if blocking:
        text += (" They block the merge into the default branch. Fix them, or the project owner answers each one in its conversation with "
                 "`Won't fix: <reason>` or `Ticket: #<number>`, and then writes `/review`. "
                 "A finding without a conversation has a number: `Won't fix F<its number>: <reason>` or `Ticket F<its number>: #<number>`, as a normal comment.")
    fixed = [finding for finding in checked["fixed"] if finding["id"] not in open_ids]
    lists = (list_known("Found earlier and not fixed", still_there)
             + list_known("Found again, does not block", [finding for finding in named if not finding["decided"]])
             + list_known(DECIDED, [finding for finding in named if finding["decided"]])
             + list_known("Fixed since an earlier review, says the check. Look at them before the merge", fixed))
    mark = STILL_OPEN.format(commit=commit[:7], ids=" ".join(finding["id"] for finding in still_there)) if still_there else ""
    mark += FIXED.format(ids=" ".join(finding["id"] for finding in fixed)) if fixed else ""
    if blocking or lists:
        ask_github(f"repos/{repo}/issues/{number}/comments", {"body": text + lists + mark + SIGNATURE})
    return blocking


def main() -> int:
    parser = argparse.ArgumentParser(description="Write the findings of a code review on a pull request.")
    parser.add_argument("answer", type=Path)
    parser.add_argument("repo")
    parser.add_argument("number", type=int)
    parser.add_argument("commit")
    arguments = parser.parse_args()
    try:
        findings = read_findings(arguments.answer.read_text(encoding="utf-8"))
        blocking = write_result(arguments.repo, arguments.number, arguments.commit, findings, arguments.answer.with_name("check.json"))
    except ReviewError as error:
        print(error, file=sys.stderr)
        return 1
    print(f"blocking={blocking}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
