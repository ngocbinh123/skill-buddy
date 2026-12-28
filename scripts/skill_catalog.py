"""Keep the table of all published skills: one row for each skill, the newest first.

publish.py uses it for each beta. See docs/rules/releases.rule.md.
"""
import re
from pathlib import Path
from typing import Dict, List, NamedTuple, Optional, Tuple

PLUGIN = "sb"
CATALOG = "docs/skill-catalog.md"
SKILLS_FOLDER = f"plugins/{PLUGIN}/skills"
# The skills that build a skill together have one spec, the one of the plugin.
SHARED_SPEC_PREFIX = "skill-"
USE_CASES = re.compile(r"^## Use cases\s*$", re.MULTILINE)
SENTENCE_END = re.compile(r"[:.](?=\s|$)")
ROW = re.compile(rf"^\| \[`{PLUGIN}:(?P<name>[^`]+)`\]\(.*\| (?P<since>\d+\.\d+\.\d+(?:-beta\.\d+)?) \|$")
HEADER = f"""# Skill catalog

The skills of `{PLUGIN}` in this version, the newest first. The name of a skill leads to its use cases.

- **Example:** replace what is in `<...>`. What is in `[...]` can be left out.
- **Since:** the first version with the skill. Every later version has it too.

<!-- The workflow Beta updates this file. Do not change it by hand. -->

| Skill | Introduction | Example | Since |
| --- | --- | --- | --- |
"""


class CatalogError(Exception):
    """Says what is wrong and what to do."""


class Skill(NamedTuple):
    name: str
    spec: str
    introduction: str
    example: str

    def row(self, since: str) -> str:
        link = f"[`{PLUGIN}:{self.name}`]({self.spec}#use-cases)"
        return f"| {link} | {self.introduction} | `{self.example}` | {since} |"


def read_field(text: str, name: str) -> str:
    """Return a field of the front matter that is on one line, or an empty text."""
    parts = text.split("---\n")
    match = re.search(rf"^{re.escape(name)}:[ \t]*(.*)$(?!\n[ \t])", parts[1], re.MULTILINE) if len(parts) > 2 else None
    value = match.group(1).strip() if match else ""
    if len(value) > 1 and value[0] == value[-1] == "'":
        return value[1:-1].replace("''", "'").strip()
    if len(value) > 1 and value[0] == value[-1] == '"':
        return value[1:-1].replace('\\"', '"').strip()
    return value


def find_spec(root: Path, name: str) -> Optional[str]:
    """Return the path of the spec, seen from the folder of the catalog."""
    names = [name, PLUGIN] if name.startswith(SHARED_SPEC_PREFIX) else [name]
    specs = [f"specs/{folder}/spec.md" for folder in names]
    return next((spec for spec in specs if (root / "docs" / spec).is_file()), None)


def list_skill_files(root: Path) -> List[Path]:
    return sorted((root / SKILLS_FOLDER).glob("*/SKILL.md"))


def find_problems(root: Path) -> List[str]:
    """Name each skill that lacks a part of its row, and the part."""
    problems = []
    for path in list_skill_files(root):
        name, text = path.parent.name, path.read_text(encoding="utf-8")
        for field in ("description", "argument-hint"):
            if not read_field(text, field):
                problems.append(f"{name}: no {field} in one line in {path.relative_to(root).as_posix()}. Add it.")
        spec = find_spec(root, name)
        if spec is None:
            problems.append(f"{name}: no spec. Add docs/specs/{name}/spec.md.")
        elif not USE_CASES.search((root / "docs" / spec).read_text(encoding="utf-8")):
            problems.append(f'{name}: no part "## Use cases" in docs/{spec}. Add it.')
    return problems


def read_skills(root: Path) -> Dict[str, Skill]:
    problems = find_problems(root)
    if problems:
        raise CatalogError("The skill catalog cannot be made:\n" + "\n".join(problems))
    skills = {}
    for path in list_skill_files(root):
        name, text = path.parent.name, path.read_text(encoding="utf-8")
        introduction = SENTENCE_END.split(read_field(text, "description"))[0]
        skills[name] = Skill(name, find_spec(root, name) or "", escape(introduction).replace("<", "&lt;"),
                             escape(f"/{PLUGIN}:{name} {read_field(text, 'argument-hint')}"))
    return skills


def escape(text: str) -> str:
    """Keep a text in its cell of the table."""
    return text.replace("|", "\\|")


def read_rows(catalog: str) -> List[Tuple[str, str]]:
    """Return the name and the first version of each skill, in the order of the table."""
    rows = []
    for line in catalog.splitlines():
        if line.startswith("| ["):
            match = ROW.match(line)
            if match is None:
                raise CatalogError(f"This row of the last {CATALOG} cannot be read: {line}")
            rows.append((match.group("name"), match.group("since")))
    return rows


def read_names(catalog: str) -> List[str]:
    return [name for name, _ in read_rows(catalog)]


def write(skills: Dict[str, Skill], rows: List[Tuple[str, str]]) -> str:
    return HEADER + "".join(skills[name].row(since) + "\n" for name, since in rows)


def update(catalog: str, skills: Dict[str, Skill], version: str) -> str:
    """Add new skills on top, drop deleted ones, and keep the place and the first version of all others."""
    old = read_rows(catalog)
    known = {name for name, _ in old}
    new = [(name, version) for name in sorted(skills) if name not in known]
    return write(skills, new + [(name, since) for name, since in old if name in skills])


def create(skills: Dict[str, Skill], since: Dict[str, str]) -> str:
    """Make the first catalog. After that, only update() is used."""
    rows = sorted((name, since[name]) for name in skills)
    return write(skills, sorted(rows, key=lambda row: read_order(row[1]), reverse=True))


def read_order(version: str) -> Tuple[List[int], bool, int]:
    """A release comes after its betas."""
    numbers, _, beta = version.partition("-beta.")
    return [int(number) for number in numbers.split(".")], not beta, int(beta or 0)
