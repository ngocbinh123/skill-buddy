"""Block the merge or approve, after a code review.

Usage: review_result.py <owner/repo> <number> <commit> <link to the run> <result of pending> <result of review> <result of comments>
                        [--blocking=<number>] [--base=<reviewed base branch>]

The workflow code-review.yml runs it. The number is the one that review_comments.py prints: the open Important findings.
It prints a problem in the form of GITHUB_OUTPUT if this review does not decide.
The result is a commit status, because it must belong to the commit: a new commit has none, so it is blocked.
Without a clear result it is an error, which blocks too.
Exit code: 0 if the result is on GitHub, 1 if not.
"""
import argparse
import sys
from typing import Any, Dict, Tuple

from review_comments import SIGNATURE, ReviewError, ask_github

# The ruleset of the default branch requires this name. No job may have it, or GitHub sees two checks in one.
STATUS = "code-review result"
WAITING = "The review of this commit has no result yet."
APPROVED = "✅ **Approve**: no open Important finding in {commit}. Only the project owner merges."
OTHER_BRANCH = "✅ No open Important finding in {commit}. A pull request into another branch than the default one gets no approval."
NOT_COMPLETE = ("⚠️ The result of {commit} is set, but GitHub refused to change the approval. If it says that GitHub Actions may not approve, "
                "the project owner turns on \"Allow GitHub Actions to create and approve pull requests\" in the settings for Actions, and writes `/review`."
                "\n\n```text\n{reason}\n```")


def set_status(repo: str, commit: str, state: str, text: str, link: str) -> None:
    ask_github(f"repos/{repo}/statuses/{commit}", {"state": state, "context": STATUS, "description": text, "target_url": link})


def find_other_run(repo: str, commit: str, link: str, before: int = 0) -> Tuple[str, str]:
    """Every review first sets the status to pending with its own link. If the newest status has the link of another run, say if that run
    is "working" or "done". It is neither if it is over and still pending: this run stopped it, so nobody else gives a result.
    With before=1, look at the one before the newest. Also return the link of that run."""
    runs, own = link.rsplit("/", 1)
    statuses = ask_github(f"repos/{repo}/commits/{commit}/statuses?per_page=100")  # the newest one first
    for status in [status for status in statuses if status["context"] == STATUS][before:before + 1]:
        if status["target_url"]:
            start, _, other = status["target_url"].rpartition("/")
            if start != runs or other == own:
                return "", ""
            if status["state"] != "pending":
                return "done", status["target_url"]
            works = ask_github(f"repos/{repo}/actions/runs/{other}")["status"] != "completed"
            return "working" if works else "", status["target_url"]
    return "", ""


def dismiss_approvals(repo: str, number: int, but: int = 0) -> None:
    """GitHub keeps an approval after a new push. So take back the older ones of the reviewer, never one of a person."""
    for review in ask_github(f"repos/{repo}/pulls/{number}/reviews?per_page=100"):
        if (review["state"] == "APPROVED" and review["id"] != but and (review["user"] or {}).get("type") == "Bot"
                and review["body"].endswith(SIGNATURE)):
            ask_github(f"repos/{repo}/pulls/{number}/reviews/{review['id']}/dismissals",
                       {"message": "There is a newer review.", "event": "DISMISS"}, method="PUT")


def is_into_default_branch(pull_request: Dict[str, Any]) -> bool:
    """A status belongs to the commit, so all pull requests with this commit share it. Only one into the default branch may set it:
    another one can show a smaller change of the same commit."""
    return pull_request["base"]["ref"] == pull_request["base"]["repo"]["default_branch"]


def set_pending(repo: str, number: int, commit: str, link: str) -> None:
    """Take back an older result of this commit, because the newest review counts."""
    if is_into_default_branch(ask_github(f"repos/{repo}/pulls/{number}")):
        set_status(repo, commit, "pending", WAITING, link)


def update_approval(repo: str, number: int, commit: str, approve: bool) -> None:
    new = 0
    if approve:
        body = APPROVED.format(commit=commit[:7]) + SIGNATURE
        new = ask_github(f"repos/{repo}/pulls/{number}/reviews", {"commit_id": commit, "event": "APPROVE", "body": body})["id"]
    dismiss_approvals(repo, number, but=new)


def write_verdict(repo: str, number: int, commit: str, link: str, pending: str, review: str, comments: str, blocking: str, base: str) -> None:
    pull_request = ask_github(f"repos/{repo}/pulls/{number}")
    if not is_into_default_branch(pull_request):
        # Else nobody sees that the review ran.
        if review == comments == "success" and blocking == "0":
            ask_github(f"repos/{repo}/issues/{number}/comments", {"body": OTHER_BRANCH.format(commit=commit[:7]) + SIGNATURE})
        return
    if not review == comments == "success" or not blocking.isdecimal():
        state, text = "error", "The review gave no clear result. Read the log, then the project owner writes /review."
    elif int(blocking):
        state, text = "failure", f"Open Important findings: {int(blocking)}. Fix them, or the project owner decides."
    else:
        state, text = "success", "No open Important finding."
    if state == "success" and base != pull_request["base"]["ref"]:
        # The review saw the change against another branch, which can be a smaller one.
        state, text = "error", "The base branch changed during the review. The project owner writes /review again."
    other, _ = find_other_run(repo, commit, link)
    if other == "done" and pending != "success":
        # Then this review never took back the older result, so nobody can tell which one is newer.
        state, text, other = "error", "The review did not start as it should. The project owner writes /review again.", ""
        print(f"problem={text}")
    # A result that blocks replaces the one of a run that is done, because it can only be too strict. While a run works, the commit is blocked.
    if other == "working" or (other == "done" and state == "success"):
        print("problem=Another review of this commit gives the result.")
        return
    set_status(repo, commit, state, text, link)
    other, other_link = find_other_run(repo, commit, link, before=1)
    if other == "working":
        # Another review started between the look at the statuses and the new one, so its commit is blocked again.
        set_status(repo, commit, "pending", WAITING, other_link)
        print("problem=Another review of this commit gives the result.")
        return
    if pull_request["head"]["sha"] != commit:
        print("problem=There is a newer commit. Its own review decides about the merge.")
        return
    try:
        update_approval(repo, number, commit, approve=state == "success")
    except ReviewError as error:
        reason = " ".join(str(error).split()).replace("```", "'''")
        ask_github(f"repos/{repo}/issues/{number}/comments", {"body": NOT_COMPLETE.format(commit=commit[:7], reason=reason) + SIGNATURE})
        raise


def main() -> int:
    parser = argparse.ArgumentParser(description="Block the merge or approve, after a code review.")
    parser.add_argument("repo")
    parser.add_argument("number", type=int)
    for name in ("commit", "link", "pending", "review", "comments"):
        parser.add_argument(name)
    parser.add_argument("--blocking", default="")
    parser.add_argument("--base", default="")
    try:
        write_verdict(**vars(parser.parse_args()))
    except ReviewError as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
