#!/usr/bin/env python3
"""Say if this folder can work with its repo on GitHub. If not, say why and what to do.

Exit code: 0 if it works, 2 if not.
"""
import shutil
import subprocess
import sys
from typing import Optional

CHECK_SECONDS = 30
NOT_LOGGED_IN = "You are not logged in to GitHub. Run: gh auth login"
NO_REPO = ("This folder has no repo on GitHub, or you have no access to it. Open the folder of a repo that is on GitHub, "
           "or put this one there.")
NO_ANSWER = "GitHub does not answer. Check the connection and try again."
NOT_INSTALLED = "The GitHub CLI is not installed. Install it from https://cli.github.com, then run: gh auth login"


def explain_failure(code: int, error: str) -> str:
    """Find the reason in what the GitHub CLI says."""
    text = error.lower()
    if code == 4 or "gh auth login" in text or "http 401" in text:
        return NOT_LOGGED_IN
    if any(sign in text for sign in ("not a git repository", "no git remotes", "none of the git remotes", "http 404", "http 403")):
        return NO_REPO
    return NO_ANSWER


def find_problem() -> Optional[str]:
    program = shutil.which("gh")
    if program is None:
        return NOT_INSTALLED
    try:
        done = subprocess.run([program, "api", "repos/{owner}/{repo}"], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              stdin=subprocess.DEVNULL, timeout=CHECK_SECONDS)
    except (OSError, subprocess.TimeoutExpired):
        return NO_ANSWER
    return None if done.returncode == 0 else explain_failure(done.returncode, done.stderr.decode("utf-8", "replace"))


def main() -> int:
    problem = find_problem()
    print(problem or "ready")
    return 2 if problem else 0


if __name__ == "__main__":
    sys.exit(main())
