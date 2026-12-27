"""The Markdown files that become tickets: their form, how they are read, and what makes them complete."""
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Tuple

REQUEST_PARTS = {
    "Overview": "<a short introduction: what it is about, and for whom>",
    "Goal": "- <an important item to reach>",
    "Scope": "- <what is included>",
    "Out of scope": "- <optional: what is not included>",
    "Affect": "- <who or what changes because of it: users, screens, documents>",
    "User journey": "1. <what the user does and sees, step by step>",
    "Acceptance criteria": "- [ ] <can be answered with yes or no>",
}
BUG_PARTS = {
    "Context": "<what the user wanted to do>",
    "Environment": "<where it happens, and which version>",
    "Reproduce steps": "1. <step>",
    "Expectation": "<what should happen>",
    "Actual result": "<what happens>",
    "Evidence": "<a message, a log, or the path or address of a picture>",
    "Proposed solution": "<optional>",
}
PARTS = {"feature": REQUEST_PARTS, "task": REQUEST_PARTS, "bug": BUG_PARTS}
NEEDED = {"feature": ["Goal", "Scope", "Acceptance criteria"], "task": ["Goal", "Scope", "Acceptance criteria"], "bug": []}
LAST_PART = "Spec"  # only if the repo asks for a line about a spec
KIND_LABELS = {"feature": "enhancement", "task": "enhancement", "bug": "bug"}
PRIORITIES = ["high", "medium", "low"]
FIELDS = ["title", "title_rule", "type", "priority", "assignee", "parent", "started", "number"]
PREFIX = re.compile(r"\[(Skill|Agent)\] \S")
TITLE_LENGTH = 100
AI_SIGNATURE = re.compile(r"^\W*(co-authored-by:.*(claude|cursor|copilot|\bai\b)|generated (by|with)\b.*(claude|cursor|copilot|\bai\b))",
                          re.IGNORECASE | re.MULTILINE)


class DraftError(Exception):
    """A draft cannot be read."""


@dataclass
class Draft:
    path: Path
    fields: Dict[str, str]
    body: str

    def __getattr__(self, name: str) -> str:
        if name in FIELDS:
            return self.fields.get(name, "")
        raise AttributeError(name)


def form(kind: str) -> str:
    top = f"---\ntitle: [Skill] <short and clear>\ntype: {kind}\npriority: medium\nassignee:\nparent:\n---\n"
    return top + "".join(f"\n## {name}\n\n{text}\n" for name, text in PARTS[kind].items())


def read(path: Path) -> Draft:
    if not path.is_file():
        raise DraftError(f"{path} not found.")
    match = re.fullmatch(r"---\n(.*?)\n---\n(.*)", path.read_text(encoding="utf-8").replace("\r\n", "\n"), re.DOTALL)
    if not match:
        raise DraftError(f"{path.name}: the fields between two lines with --- are absent at the top.")
    fields = {}
    for line in match.group(1).splitlines():
        name, _, value = line.partition(":")
        fields[name.strip()] = value.strip()
    return Draft(path, fields, match.group(2).strip())


def write_field(path: Path, name: str, value: str) -> None:
    """Set one field at the top. Everything else stays as it is."""
    text = path.read_text(encoding="utf-8")
    start, end = text.index("---\n") + 4, text.index("\n---\n") + 1
    kept = [line for line in text[start:end].splitlines(True) if line.partition(":")[0].strip() != name]
    path.write_text(text[:start] + "".join(kept) + f"{name}: {value}\n" + text[end:], encoding="utf-8")


def priority(draft: Draft) -> str:
    return draft.priority or "medium"


def labels(draft: Draft) -> List[str]:
    return [KIND_LABELS[draft.type], f"priority:{priority(draft)}"]


def read_parts(body: str) -> List[Tuple[str, str]]:
    """Return the name and the text of each part. A heading in a code block is no heading."""
    parts: List[Tuple[str, List[str]]] = []
    in_code = False
    for line in body.splitlines():
        if line.lstrip().startswith("```"):
            in_code = not in_code
        if line.startswith("## ") and not in_code:
            parts.append((line[3:].strip(), []))
        elif parts:
            parts[-1][1].append(line)
        elif line.strip():
            parts.append(("", [line]))
    return [(name, "\n".join(lines).strip()) for name, lines in parts]


def check_title(draft: Draft) -> List[str]:
    if not draft.title:
        return ["The title is absent."]
    problems = []
    if len(draft.title) > TITLE_LENGTH:
        problems.append(f"The title is longer than {TITLE_LENGTH} characters.")
    if draft.title_rule != "repo" and not PREFIX.match(draft.title):
        problems.append("The title needs the prefix [Skill] or [Agent]. If it is about neither, follow the rule of the repo and "
                        "add the field title_rule: repo.")
    return problems


def check_parts(draft: Draft) -> List[str]:
    known = PARTS[draft.type]
    found = read_parts(draft.body)
    names = [name for name, _ in found]
    problems = []
    for name, text in found:
        if name not in known and name != LAST_PART:
            problems.append(f'"{name}" is no part of the form for a {draft.type}.' if name else "There is text before the first part.")
        elif not text:
            problems.append(f'"{name}" is empty. Leave the part out if nothing is known.')
        elif known.get(name) and known[name] in text:
            problems.append(f'"{name}" still holds the text of the form.')
    problems += [f'"{name}" is there twice.' for name in sorted(set(names)) if names.count(name) > 1]
    order = [name for name in list(known) + [LAST_PART] if name in names]
    if not problems and names != order:
        problems.append("The parts are not in the order of the form: " + ", ".join(order) + ".")
    problems += [f'"{name}" is absent. Every {draft.type} needs it.' for name in NEEDED[draft.type] if name not in names]
    if not found:
        problems.append("The draft has no text.")
    return problems


def check(draft: Draft) -> List[str]:
    """Return what is wrong with the draft. Nothing means that it can become a ticket."""
    problems = [f'"{name}" is no field.' for name in draft.fields if name not in FIELDS] + check_title(draft)
    if priority(draft) not in PRIORITIES:
        problems.append(f"The priority must be one of: {', '.join(PRIORITIES)}.")
    if draft.type not in PARTS:
        return problems + [f"The type must be one of: {', '.join(PARTS)}."]
    if AI_SIGNATURE.search(draft.body):
        problems.append("The text holds the signature of an AI tool. Remove it.")
    return problems + check_parts(draft)
