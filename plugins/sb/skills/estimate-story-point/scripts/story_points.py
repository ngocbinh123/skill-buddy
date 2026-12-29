#!/usr/bin/env python3
"""Read a ticket for an estimate, and set its one story point label.

Usage: python3 story_points.py read <ticket>
       python3 story_points.py set <ticket> <points>

`read` prints JSON, `set` the closing message for the user. A ticket is a number, such as 12 or #12, or its address.
Exit code: 0 if all is done, 2 if not.
"""
import argparse
import json
import re
import subprocess
import sys
import urllib.parse
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

import github_cli
import request_cost

REPO = "repos/{owner}/{repo}"
COLORS = {"1": "c2e0c6", "2": "7bc96f", "3": "fef2c0", "5": "f1c40f", "8": "f7941d", "13": "b60205"}  # from green for small to red for too large
SCALE = list(COLORS)
STORY_POINT_LABEL = re.compile(f"sp[-:]({'|'.join(SCALE)})", re.IGNORECASE)  # sp:3 is the older form of SP-3, SP-42 is something else
NUMBER = re.compile(r"#?(\d+)")
ADDRESS = re.compile(r"https://github\.com/[^/\s]+/[^/\s]+/issues/(\d+)", re.IGNORECASE)


class StoryPointError(Exception):
    """The ticket was not read, or the label was not set."""


class NotFoundError(StoryPointError):
    """GitHub does not know what was asked for."""


def explain_failure(error: str) -> StoryPointError:
    """Say if GitHub is not ready at all. If it is, only this one call failed."""
    state, advice = github_cli.read_state()
    if state != "ready":
        return StoryPointError(f"GitHub: {state}. {advice}")
    return NotFoundError(error) if "HTTP 404" in error else StoryPointError(f"GitHub refused: {error}")


def send(path: str, method: str = "GET", fields: Optional[Dict[str, Any]] = None) -> Any:
    program = github_cli.find_program()
    if program is None:
        raise explain_failure("The GitHub CLI is absent.")
    arguments = ["api", f"{REPO}/{path}", "--method", method] + (["--input", "-"] if fields else [])
    try:
        done = github_cli.run(program, arguments, json.dumps(fields) if fields else None)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise explain_failure(str(error))
    if done.returncode != 0:
        raise explain_failure(done.stderr.decode("utf-8", "replace").strip())
    answer = done.stdout.decode("utf-8", "replace").strip()
    return json.loads(answer) if answer else {}


def read_ticket(reference: str) -> Dict[str, Any]:
    address = ADDRESS.match(reference)
    match = address or NUMBER.fullmatch(reference)
    if not match:
        raise StoryPointError(f"{reference} is no ticket. Give its number, such as #12, or its address.")
    number = int(match.group(1))
    try:
        ticket = send(f"issues/{number}")
    except NotFoundError:
        raise StoryPointError(f"The ticket {number} does not exist in this repo.")
    if address and ticket["html_url"].lower() != address.group(0).lower():
        raise StoryPointError(f"{reference} belongs to another repo. Open that repo first.")
    if "pull_request" in ticket:
        raise StoryPointError(f"{number} is a pull request, not a ticket.")
    return ticket


def story_point_labels(ticket: Dict[str, Any]) -> List[str]:
    return [item["name"] for item in ticket["labels"] if STORY_POINT_LABEL.fullmatch(item["name"])]


def label_path(name: str) -> str:
    return "labels/" + urllib.parse.quote(name, safe="")


def find_or_create_label(name: str, color: str) -> Dict[str, Any]:
    try:
        return send(label_path(name))
    except NotFoundError:
        return send("labels", "POST", {"name": name, "color": color})


def replace_labels(number: int, labels: List[str], wanted: str) -> List[str]:
    """Add before removing, so the ticket is never without a label. GitHub ignores capital letters in names."""
    if wanted.lower() not in [name.lower() for name in labels]:
        send(f"issues/{number}/labels", "POST", {"labels": [wanted]})
    older = [name for name in labels if name.lower() != wanted.lower()]
    for name in older:
        send(f"issues/{number}/{label_path(name)}", "DELETE")
    return older


def correct_color(name: str, found: str, color: str) -> bool:
    """Say if the label has its color now. Not everyone who can set a label may change it in the repo."""
    if found.lower() == color:
        return True
    try:
        send(label_path(name), "PATCH", {"color": color})
    except StoryPointError:
        return False
    return True


def write_closing_message(number: int, points: str, label: str, removed: List[str], has_color: bool) -> str:
    replaced = " and replaces " + ", ".join(f"`{name}`" for name in removed) if removed else ""
    lines = [f"#{number}: **{points} story point{'' if points == '1' else 's'}**. The label `{label}` is set{replaced}."]
    if not has_color:
        lines.append(f"The color of `{label}` is wrong in this repo, and could not be corrected.")
    cost = request_cost.read_cost(number, datetime.now(timezone.utc))
    lines.append(f"Cost: about {cost['tokens_in']:,} tokens in, {cost['tokens_out']:,} tokens out, {cost['seconds']} seconds." if cost
                 else "Cost: not measured.")
    return "\n".join(lines)


def run_read(arguments: argparse.Namespace) -> str:
    ticket = read_ticket(arguments.ticket)
    answer = {"number": ticket["number"], "title": ticket["title"], "text": ticket["body"] or "", "story_points": story_point_labels(ticket)}
    return json.dumps(answer, indent=2, ensure_ascii=False)


def run_set(arguments: argparse.Namespace) -> str:
    if arguments.points not in SCALE:
        raise StoryPointError(f"{arguments.points} is not on the scale: {', '.join(SCALE)}. Nothing was changed.")
    ticket = read_ticket(arguments.ticket)
    wanted, color = f"SP-{arguments.points}", COLORS[arguments.points]
    problem, removed, label = "", [], {}
    try:
        label = find_or_create_label(wanted, color)
        removed = replace_labels(ticket["number"], story_point_labels(ticket), wanted)
    except StoryPointError as error:
        problem = f" {error}"
    stored = story_point_labels(read_ticket(str(ticket["number"])))
    if [name.lower() for name in stored] != [wanted.lower()]:
        raise StoryPointError(f"The ticket {ticket['number']} has these story point labels now: {', '.join(stored) or 'none'}. "
                              f"It should have only {wanted}. Run the same command again.{problem}")
    has_color = not label or correct_color(wanted, label["color"], color)
    return write_closing_message(ticket["number"], arguments.points, stored[0], removed, has_color)


def create_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Read a ticket for an estimate, and set its story point label.")
    commands = parser.add_subparsers(dest="command", required=True)
    read = commands.add_parser("read", help="print the title, the text and the story point labels")
    read.add_argument("ticket")
    read.set_defaults(run=run_read)
    change = commands.add_parser("set", help="leave exactly one story point label on the ticket, and print the closing message")
    change.add_argument("ticket")
    change.add_argument("points", help=", ".join(SCALE))
    change.set_defaults(run=run_set)
    return parser


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    arguments = create_parser().parse_args()
    try:
        answer = arguments.run(arguments)
    except StoryPointError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2
    print(answer)
    return 0


if __name__ == "__main__":
    sys.exit(main())
