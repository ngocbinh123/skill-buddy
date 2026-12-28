"""Find the tokens and the time of one estimate in the log that Claude Code keeps of this chat.

Only token counts, times and the two commands of story_points.py are used. Nothing of the log is printed, stored or sent.
If anything is not certain, there is no result, because a wrong number is worse than none.
"""
import json
import os
import re
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

CHAT_ID = re.compile(r"[A-Za-z0-9-]+")
COMMAND = re.compile(r"""story_points\.py["']?\s+(read|set)\s+["']?(?:https://\S+/issues/|#)?(\d+)""")
TOKENS_IN = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")


class Request:
    """All that follows one message of the user, up to the next one."""

    def __init__(self, start: datetime) -> None:
        self.start = self.end = start
        self.usage: Dict[str, Dict[str, int]] = {}  # by the ID of the answer, because the log repeats an answer in several lines
        self.commands: List[Any] = []

    def add(self, entry: Dict[str, Any]) -> None:
        message = entry["message"]
        self.end = read_time(entry)
        self.usage[message["id"]] = message["usage"]
        for part in message["content"]:
            if part["type"] == "tool_use":
                self.commands += COMMAND.findall(str(part["input"].get("command", "")))


def read_time(entry: Dict[str, Any]) -> datetime:
    return datetime.fromisoformat(entry["timestamp"].replace("Z", "+00:00"))  # Python 3.9 does not know the Z


def find_log() -> Optional[Path]:
    chat = os.environ.get("CLAUDE_CODE_SESSION_ID", "")
    if not CHAT_ID.fullmatch(chat):
        return None
    folder = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
    found = list(folder.glob(f"projects/*/{chat}.jsonl"))
    return found[0] if len(found) == 1 else None


def starts_request(entry: Dict[str, Any]) -> bool:
    """Results of tools, and texts that Claude Code adds itself, such as a skill or a summary of the chat, are entries of the user too."""
    if entry["type"] != "user" or entry.get("isMeta") or entry.get("isCompactSummary"):
        return False
    content = entry["message"]["content"]
    return isinstance(content, str) or all(part["type"] != "tool_result" for part in content)


def read_requests(log: Path) -> List[Request]:
    requests: List[Request] = []
    with log.open(encoding="utf-8") as lines:
        for line in lines:
            entry = json.loads(line)
            if entry.get("isSidechain"):  # another agent
                continue
            if starts_request(entry):
                requests.append(Request(read_time(entry)))
            elif entry["type"] == "assistant" and requests:
                requests[-1].add(entry)
    return requests


def find_reading(requests: List[Request], ticket: str) -> Optional[Request]:
    """Find the request with the estimate. If its cost was reported with an earlier label, only the last request counts."""
    last = requests[-1]
    for request in reversed(requests):
        if request is not last and ("set", ticket) in request.commands:
            return last
        if ("read", ticket) in request.commands:
            return request
    return None


def add_up(requests: List[Request], ticket: int, now: datetime) -> Optional[Dict[str, int]]:
    if not requests or ("set", str(ticket)) not in requests[-1].commands:
        return None
    first, last = find_reading(requests, str(ticket)), requests[-1]
    if first is None:
        return None
    last.end = now
    parts = [last] if first is last else [first, last]
    times = [(part.end - part.start).total_seconds() for part in parts]
    if min(times) < 0:
        return None
    usage = [item for part in parts for item in part.usage.values()]
    return {"tokens_in": sum(item[kind] for item in usage for kind in TOKENS_IN),
            "tokens_out": sum(item["output_tokens"] for item in usage), "seconds": round(sum(times))}


def read_cost(ticket: int, now: datetime) -> Optional[Dict[str, int]]:
    """Return None if the cost is not known. The label is set already, so a problem here is no error."""
    try:
        log = find_log()
        return add_up(read_requests(log), ticket, now) if log else None
    except (OSError, ValueError, KeyError, TypeError, AttributeError, RuntimeError):
        return None
