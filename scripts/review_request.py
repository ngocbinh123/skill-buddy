"""Answer the comment /review of the project owner, and say in the same comment how the review ended.

Usage: review_request.py start <owner/repo> <number> <link to the run>
       review_request.py pending <owner/repo> <number> <commit> <link to the run>
       review_request.py end <owner/repo> <comment> <commit> <link to the run> <result of review> <result of comments> <result of verdict> [--problem=<text>]

The workflow code-review.yml runs it. "pending" is for every review, also after a push. "start" prints the commit, the number and the comment, in the form of GITHUB_OUTPUT.
Exit code: 0 if the comment is written and the review can go on, 1 if not.
"""
import argparse
import sys

from review_comments import SIGNATURE, ReviewError, ask_github
from review_result import set_pending

LONGEST = 1000  # characters of a reason
FORK = ("The branch is in another repo. A review of it would read the text of a stranger next to the secret of the owner. "
        "So the merge stays blocked. Read the change first, then bring it into a branch of this repo.")


def write_failed(commit: str, link: str, reason: str) -> str:
    # One line without the end of a block, so that the reason cannot change the rest of the comment.
    line = " ".join(reason.split()).replace("```", "'''")[:LONGEST]
    return f"❌ The review of {commit[:7]} failed. [Open the run]({link}).\n\n```text\n{line}\n```{SIGNATURE}"


def start(repo: str, number: int, link: str) -> None:
    pull_request = ask_github(f"repos/{repo}/pulls/{number}")
    commit = pull_request["head"]["sha"]
    comments = f"repos/{repo}/issues/{number}/comments"
    # The repo is empty if a fork was deleted.
    if (pull_request["head"]["repo"] or {}).get("full_name") != repo:
        ask_github(comments, {"body": write_failed(commit, link, FORK)})
        raise ReviewError(FORK)
    comment = ask_github(comments, {"body": f"⏳ The review of {commit[:7]} is running. [Open the run]({link}).{SIGNATURE}"})
    print(f"commit={commit}\nnumber={number}\ncomment={comment['id']}")


def explain(review: str, comments: str, verdict: str) -> str:
    """Say what is known if the jobs gave no reason."""
    if "cancelled" in (review, comments, verdict):
        return "It was stopped before its end: by a newer commit, a newer request, the time limit or by hand."
    if review == comments == "success":
        return "The findings are written, but the status or the approval of this commit is not complete. The log of the run says why."
    return "A step of the workflow failed. The log of the run says why."


def end(repo: str, comment: int, commit: str, link: str, review: str, comments: str, verdict: str, problem: str) -> None:
    if review == comments == verdict == "success":
        body = f"✅ The review of {commit[:7]} is done.{f' {problem}' if problem else ''} [Open the run]({link}).{SIGNATURE}"
    else:
        body = write_failed(commit, link, problem or explain(review, comments, verdict))
    ask_github(f"repos/{repo}/issues/comments/{comment}", {"body": body}, method="PATCH")


def main() -> int:
    parser = argparse.ArgumentParser(description="Answer the request for a code review on the pull request.")
    commands = parser.add_subparsers(dest="command", required=True)
    first = commands.add_parser("start", help="say that the review is running")
    first.add_argument("repo")
    first.add_argument("number", type=int)
    first.add_argument("link")
    wait = commands.add_parser("pending", help="block the commit until the review has a result")
    wait.add_argument("repo")
    wait.add_argument("number", type=int)
    wait.add_argument("commit")
    wait.add_argument("link")
    last = commands.add_parser("end", help="say in the same comment how it ended")
    last.add_argument("repo")
    last.add_argument("comment", type=int)
    for name in ("commit", "link", "review", "comments", "verdict"):
        last.add_argument(name)
    last.add_argument("--problem", default="")
    arguments = vars(parser.parse_args())
    command = {"start": start, "pending": set_pending, "end": end}[arguments.pop("command")]
    try:
        command(**arguments)
    except ReviewError as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
