#!/usr/bin/env python3
"""Check tickets, specs, plans, reports and evals. Compute fingerprints and verdicts.

Usage: python3 documents.py <command> --help
"""
import argparse
import hashlib
import re
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional

TEMPLATE_FOLDER = Path(__file__).resolve().parent.parent / "templates"
STATUS_LINE = re.compile(r"^- \*\*Status:\*\*.*\n?", re.MULTILINE)
COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
FENCE = re.compile(r"^```.*?^```[^\n]*$", re.MULTILINE | re.DOTALL)
CODE_SPAN = re.compile(r"`[^`\n]*`")
PLACEHOLDER = re.compile(r"<[^<>\n]+>")
HARNESS_LAYERS = ["Goal", "Constraints", "Feedback", "Verify", "Railguard", "Loop engineering"]
TICKET_PARTS = ["Goal", "Scope", "Acceptance criteria"]
TOOLS = ["Claude", "Cursor"]
SEVERITIES = ["Critical", "High", "Medium", "Low"]
BLOCKING_SEVERITIES = ["Critical", "High"]
RESULT_FILES_IGNORED = {"__pycache__", ".DS_Store", ".git"}


class DocumentError(Exception):
    """A document is absent or cannot be read as expected."""


def use_utf8() -> None:
    """Ticket text can hold any letter. The default on Windows cannot."""
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")


def read_text(path: Path) -> str:
    if not path.is_file():
        raise DocumentError(f"{path} not found.")
    return path.read_text(encoding="utf-8")


def text_fingerprint(text: str) -> str:
    normal = text.replace("\r\n", "\n")
    return hashlib.sha256(STATUS_LINE.sub("", normal, count=1).encode("utf-8")).hexdigest()


def file_fingerprint(path: Path) -> str:
    return text_fingerprint(read_text(path))


def read_field(text: str, name: str) -> Optional[str]:
    match = re.search(rf"^- \*\*{re.escape(name)}:\*\*[ \t]*(.*)$", COMMENT.sub("", text), re.MULTILINE)
    return match.group(1).strip() if match else None


def read_status(text: str) -> str:
    return read_field(text, "Status") or ""


def read_fingerprint_field(text: str, name: str) -> str:
    return (read_field(text, name) or "").strip("` ")


def read_sections(text: str) -> Dict[str, str]:
    """Return the text under each heading. A section holds its subsections too."""
    clean = COMMENT.sub("", text)
    masked = FENCE.sub(lambda match: " " * len(match.group(0)), clean)
    headings = [(m.start(), m.end(), len(m.group(1)), m.group(2).strip())
                for m in re.finditer(r"^(#{1,6})\s+(.+)$", masked, re.MULTILINE)]
    sections: Dict[str, str] = {}
    for index, (_, end, level, title) in enumerate(headings):
        following = [start for start, _, other, _ in headings[index + 1:] if other <= level]
        stop = following[0] if following else len(clean)
        sections.setdefault(title, clean[end:stop].strip())
    return sections


def read_table(text: str) -> List[Dict[str, str]]:
    """Return the rows of every table in the text, keyed by column name."""
    rows: List[Dict[str, str]] = []
    header: Optional[List[str]] = None
    for line in FENCE.sub("", text).splitlines():
        if not line.strip().startswith("|"):
            header = None
            continue
        cells = [cell.strip().replace("\\|", "|") for cell in re.split(r"(?<!\\)\|", line.strip().strip("|"))]
        if header is None:
            header = cells
        elif not all(re.fullmatch(r":?-+:?", cell) for cell in cells):
            rows.append(dict(zip(header, cells)))
    return rows


def find_ids(text: str, letter: str) -> List[str]:
    return re.findall(rf"\b{letter}\d+\b", text)


def template_headings(kind: str) -> List[str]:
    template = COMMENT.sub("", read_text(TEMPLATE_FOLDER / f"{kind}.template.md"))
    return [title for title in re.findall(r"^## (.+)$", template, re.MULTILINE) if "<" not in title and not re.match(r"P\d+:", title)]


def find_placeholders(text: str, kind: str) -> List[str]:
    template = set(PLACEHOLDER.findall(COMMENT.sub("", read_text(TEMPLATE_FOLDER / f"{kind}.template.md"))))
    body = FENCE.sub("", COMMENT.sub("", text))
    outside = PLACEHOLDER.findall(CODE_SPAN.sub("", body))
    inside = [item for span in CODE_SPAN.findall(body) for item in PLACEHOLDER.findall(span) if " " in item]
    return sorted({item for item in outside + inside if item in template})


def check_form(text: str, kind: str) -> List[str]:
    sections = read_sections(text)
    problems = [f'Section "{title}" is absent or empty.'
                for title in template_headings(kind) if not sections.get(title)]
    problems += [f"Placeholder not filled in: {item}" for item in find_placeholders(text, kind)]
    if "<!--" in FENCE.sub("", text):
        problems.append("A template comment is left.")
    return problems


def check_ticket(text: str) -> List[str]:
    sections = {title.lower(): body for title, body in read_sections(text).items()}
    return [f'The ticket has no "{part}".' for part in TICKET_PARTS if not sections.get(part.lower())]


def scope_ids(spec: str) -> List[str]:
    return re.findall(r"^\s*- \*\*(S\d+):\*\*", COMMENT.sub("", spec), re.MULTILINE)


def spec_evals(spec: str) -> List[Dict[str, str]]:
    return [row for row in read_table(read_sections(spec).get("Evals", "")) if re.fullmatch(r"E\d+", row.get("ID", ""))]


def result_paths(spec: str) -> List[str]:
    """Return the paths of the result named in the spec. They must stay in the repo."""
    field = read_field(spec, "Paths")
    if not field:
        raise DocumentError('The spec has no "Paths" line, so the place of the result is unknown.')
    paths = [item.strip().strip("`").rstrip("/") for item in field.split(",") if item.strip()]
    for item in paths:
        parts = item.replace("\\", "/").split("/")
        if item.startswith(("/", "~")) or ":" in item or ".." in parts or item in ("", "."):
            raise DocumentError(f"Path not allowed in the spec: {item}. Use a path inside the repo.")
    return paths


def find_duplicates(items: List[str]) -> List[str]:
    return sorted({item for item in items if items.count(item) > 1})


def check_use_cases(text: str) -> List[str]:
    rows = [row for row in read_table(read_sections(text).get("Use cases", "")) if re.fullmatch(r"U\d+", row.get("ID", ""))]
    known = [row["ID"] for row in spec_evals(text)]
    problems = [] if rows else ["There is no use case with an ID such as U1."]
    problems += [f"{item} is used twice." for item in find_duplicates([row["ID"] for row in rows])]
    for row in rows:
        cases = find_ids(row.get("Evals", ""), "E")
        if not cases:
            problems.append(f"The use case {row['ID']} has no eval.")
        problems += [f"The use case {row['ID']} names {item}, which is not in the evals." for item in cases if item not in known]
    return problems


def check_spec(text: str) -> List[str]:
    problems = check_form(text, "spec") + check_use_cases(text)
    scope, evals = scope_ids(text), spec_evals(text)
    covered = {item for row in evals for item in find_ids(row.get("Covers", ""), "S")}
    problems += [f"{item} is used twice." for item in find_duplicates(scope + [row["ID"] for row in evals])]
    problems += [f"{item} has no eval." for item in scope if item not in covered]
    problems += [f"An eval covers {item}, which is not in the scope." for item in sorted(covered - set(scope))]
    if not scope:
        problems.append("The scope has no item with an ID such as S1.")
    harness = read_sections(text).get("Harness", "")
    layers = {row.get("Layer"): row.get("Content", "") for row in read_table(harness)}
    titles = read_sections(harness)
    problems += [f'The harness layer "{layer}" is empty.'
                 for layer in HARNESS_LAYERS if not (layers.get(layer) or titles.get(layer))]
    try:
        result_paths(text)
    except DocumentError as error:
        problems.append(str(error))
    return problems


def plan_phases(plan: str) -> List[Dict[str, str]]:
    return [row for row in read_table(read_sections(plan).get("Phases", "")) if re.fullmatch(r"P\d+", row.get("ID", ""))]


def build_phases(plan: str) -> List[Dict[str, str]]:
    return [row for row in plan_phases(plan) if row.get("Phase", "").lower() != "verify"]


def check_phase_order(phases: List[Dict[str, str]]) -> List[str]:
    problems: List[str] = []
    seen: List[str] = []
    for row in phases:
        problems += [f"{row['ID']} depends on {item}, which is not above it."
                     for item in find_ids(row.get("Depends on", ""), "P") if item not in seen]
        seen.append(row["ID"])
    if not phases or phases[-1].get("Phase", "").lower() != "verify":
        problems.append("The last phase is not Verify.")
    return problems


def check_plan(plan: str, spec: str) -> List[str]:
    problems = check_form(plan, "plan")
    phases, building = plan_phases(plan), build_phases(plan)
    scope, evals = scope_ids(spec), [row["ID"] for row in spec_evals(spec)]
    problems += [f"{item} is used twice." for item in find_duplicates([row["ID"] for row in phases])]
    covered = [item for row in building for item in find_ids(row.get("Covers", ""), "S")]
    problems += [f"No phase builds {item}." for item in scope if item not in covered]
    for row in building:
        items = find_ids(row.get("Covers", ""), "S")
        if not items:
            problems.append(f"{row['ID']} covers no item of the spec.")
        problems += [f"{row['ID']} covers {item}, which is not in the spec." for item in items if item not in scope]
        cases = find_ids(row.get("Evals", ""), "E")
        if not cases and row.get("Evals") != "None":
            problems.append(f"{row['ID']} has no eval. Write None if a unit test is enough.")
        problems += [f"{row['ID']} names {item}, which is not in the spec." for item in cases if item not in evals]
    problems += check_phase_order(phases)
    titles = read_sections(plan)
    problems += [f"{row['ID']} has no section of its own." for row in phases
                 if not any(title.startswith(row["ID"] + ":") for title in titles)]
    if read_fingerprint_field(plan, "Spec fingerprint") != text_fingerprint(spec):
        problems.append("The plan was made for another version of the spec.")
    return problems


def report_checks(report: str, kind: str) -> Dict[str, str]:
    """Return each check of the template with its result. An absent row counts as not done."""
    wanted = [row["ID"] for row in read_table(COMMENT.sub("", read_text(TEMPLATE_FOLDER / f"{kind}.template.md")))
              if "Check" in row]
    found = {row["ID"]: row.get("Result", "") for row in read_table(read_sections(report).get("Checks", "")) if "ID" in row}
    return {item: found.get(item, "") or "Not done" for item in wanted}


def report_findings(report: str) -> List[Dict[str, str]]:
    return [row for row in read_table(read_sections(report).get("Findings", "")) if row]


def check_report(report: str, kind: str) -> List[str]:
    problems = []
    findings = report_findings(report)
    for number, row in enumerate(findings, 1):
        if not re.fullmatch(r"F\d+", row.get("ID", "")):
            problems.append(f"Finding {number} needs an ID such as F{number}.")
        empty = [name for name in ("Severity", "Location", "Problem", "Proposed fix") if not row.get(name)]
        problems += [f"{row.get('ID', '')} has no {name.lower()}." for name in empty]
        if row.get("Severity") and row["Severity"] not in SEVERITIES:
            problems.append(f"{row.get('ID', '')} has an unknown severity: {row['Severity']}.")
    known = {row.get("ID") for row in findings}
    for check, result in report_checks(report, kind).items():
        if result.startswith("<"):
            problems.append(f"{check} has no result.")
        problems += [f"{check} points to {item}, which is not in the findings."
                     for item in find_ids(result, "F") if item not in known]
        if not re.match(r"OK\b|F\d|N/A\b.*\w|Not done", result) and not result.startswith("<"):
            problems.append(f"{check} has an unknown result: {result}.")
        if result.strip() == "N/A":
            problems.append(f"{check} is N/A without a reason.")
    return problems


def compute_verdict(report: str, kind: str) -> str:
    severities = [row.get("Severity") for row in report_findings(report)]
    results = report_checks(report, kind).values()
    undone = any(result.lower().startswith("not done") for result in results)
    blocked = any(severity in BLOCKING_SEVERITIES for severity in severities)
    return "NO-GO" if undone or blocked or check_report(report, kind) else "GO"


def missing_findings(report: str, spec: str) -> List[str]:
    """A use case without an eval must be in the report as a finding that blocks."""
    if "Use cases" not in read_sections(spec):
        return []
    blocking = " ".join(" ".join(row.values()) for row in report_findings(report) if row.get("Severity") in BLOCKING_SEVERITIES)
    return [f"Add a finding with the severity High that names {item[0]}: {problem}" for problem in check_use_cases(spec)
            for item in [find_ids(problem, "U") or ["the use cases"]] if item[0] not in blocking]


def finish_report(path: Path, subject: Path, kind: str, field: str) -> str:
    """Write the verdict and the fingerprint into the report. Return the verdict."""
    report = read_text(path)
    problems = check_report(report, kind)
    if kind == "validation":
        problems += missing_findings(report, read_text(subject))
    if problems:
        raise DocumentError("The report is not complete:\n- " + "\n- ".join(problems))
    verdict = compute_verdict(report, kind)
    for name, value in (("Verdict", verdict), (field, f"`{file_fingerprint(subject)}`")):
        line = re.compile(rf"^- \*\*{name}:\*\*.*$", re.MULTILINE)
        if not line.search(report):
            raise DocumentError(f'The report has no "{name}" line.')
        report = line.sub(lambda _: f"- **{name}:** {value}", report, count=1)
    problems = check_form(report, kind)
    if problems:
        raise DocumentError("The report is not complete:\n- " + "\n- ".join(problems))
    path.write_text(report, encoding="utf-8")
    return verdict


def list_files(repo: Path, target: Path) -> List[Path]:
    """Return the files in a folder. In a Git repo, files that Git ignores do not count."""
    command = ["git", "--literal-pathspecs", "ls-files", "-z", "--cached", "--others", "--exclude-standard", "--",
               target.relative_to(repo).as_posix()]
    done = subprocess.run(command, cwd=str(repo), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if done.returncode != 0:
        raise DocumentError(f"Git cannot list the files: {done.stderr.decode('utf-8', 'replace').strip()}")
    return [repo / name for name in done.stdout.decode("utf-8").split("\0") if name]


def list_result_files(repo: Path, paths: List[str]) -> List[Path]:
    files: List[Path] = []
    for item in paths:
        files += [path for path in list_files(repo, repo / item)
                  if path.is_file() and not RESULT_FILES_IGNORED.intersection(path.relative_to(repo).parts)
                  and path.suffix != ".pyc"]
    return sorted(set(files), key=lambda path: path.relative_to(repo).as_posix())


def result_fingerprint(repo: Path, paths: List[str]) -> str:
    """Fingerprint of the built files. The result tables of evals do not count."""
    digest = hashlib.sha256()
    files = list_result_files(repo, paths)
    if not files:
        return ""
    for path in files:
        content = path.read_bytes().replace(b"\r\n", b"\n")
        if path.parent.name == "evals" and re.match(r"E\d+-.*\.md$", path.name):
            content = re.split(rb"^## Results", content, maxsplit=1, flags=re.MULTILINE)[0]
        name = path.relative_to(repo).as_posix().encode("utf-8")
        digest.update(name + b"\0" + str(len(content)).encode() + b"\0" + content)
    return digest.hexdigest()


def find_eval_files(repo: Path, paths: List[str]) -> Dict[str, Path]:
    return {path.name.split("-")[0]: path for path in list_result_files(repo, paths)
            if path.parent.name == "evals" and re.match(r"E\d+-.*\.md$", path.name)}


def check_evals(files: Dict[str, Path], wanted: List[str], stage: str, tool: str) -> List[str]:
    """Before the build, new cases fail and guard cases pass. After it, all pass."""
    problems = []
    for item in wanted:
        if item not in files:
            problems.append(f"{item} has no file in evals/.")
            continue
        text = read_text(files[item])
        kind = (read_field(text, "Kind") or "").split(" ")[0]
        if kind not in ("New", "Guard"):
            problems.append(f"{item} is neither New nor Guard.")
            continue
        rows = [row for row in read_table(read_sections(text).get("Results", ""))
                if row.get("When") == f"{stage.capitalize()} build" and row.get("Tool") == tool]
        result = rows[0].get("Result", "") if rows else ""
        expected = "Fail" if stage == "before" and kind == "New" else "Pass"
        if result != expected:
            problems.append(f"{item} ({kind}) {stage} the build: expected {expected}, found {result or 'no result'}.")
    return problems


def print_problems(problems: List[str]) -> int:
    if problems:
        print("\n".join(f"- {problem}" for problem in problems))
        return 1
    print("OK")
    return 0


def run_check(arguments: argparse.Namespace) -> int:
    text = sys.stdin.read() if arguments.file == "-" else read_text(Path(arguments.file))
    if arguments.kind == "ticket":
        return print_problems(check_ticket(text))
    if arguments.kind == "spec":
        return print_problems(check_spec(text))
    if arguments.kind == "plan":
        return print_problems(check_plan(text, read_text(Path(arguments.file).parent / "spec.md")))
    return print_problems(check_form(text, arguments.kind))


def run_report(arguments: argparse.Namespace) -> int:
    folder = Path(arguments.folder)
    if arguments.subject == "spec":
        print(finish_report(folder / "validation.md", folder / "spec.md", "validation", "Spec fingerprint"))
    else:
        print(finish_report(folder / "plan-validation.md", folder / "plan.md", "plan-validation", "Plan fingerprint"))
    return 0


def run_evals(arguments: argparse.Namespace) -> int:
    folder = Path(arguments.folder)
    spec = read_text(folder / "spec.md")
    wanted = [row["ID"] for row in spec_evals(spec)]
    if arguments.phase:
        rows = [row for row in build_phases(read_text(folder / "plan.md")) if row["ID"] == arguments.phase]
        if not rows:
            raise DocumentError(f"{arguments.phase} is not a phase to build in the plan.")
        wanted = find_ids(rows[0].get("Evals", ""), "E")
    files = find_eval_files(Path(arguments.repo), result_paths(spec))
    return print_problems(check_evals(files, wanted, arguments.stage, arguments.tool))


def run_fingerprint(arguments: argparse.Namespace) -> int:
    print(file_fingerprint(Path(arguments.file)))
    return 0


def run_size(arguments: argparse.Namespace) -> int:
    print(f"{len(read_text(Path(arguments.file)).encode('utf-8')) // 4} tokens (estimate: bytes / 4)")
    return 0


def run_template(arguments: argparse.Namespace) -> int:
    print(read_text(TEMPLATE_FOLDER / f"{arguments.kind}.template.md"))
    return 0


def create_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Check the documents of a run.")
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("check", help="check that a document is complete")
    check.add_argument("kind", choices=["ticket", "spec", "plan", "benchmark"])
    check.add_argument("file", help="path, or - to read the text from the input")
    check.set_defaults(run=run_check)
    report = commands.add_parser("report", help="write the verdict and the fingerprint into a report")
    report.add_argument("subject", choices=["spec", "plan"])
    report.add_argument("folder", help="docs/specs/<name>")
    report.set_defaults(run=run_report)
    template = commands.add_parser("template", help="print an empty form")
    template.add_argument("kind", choices=sorted(path.name.split(".")[0] for path in TEMPLATE_FOLDER.glob("*.template.md")))
    template.set_defaults(run=run_template)
    evals = commands.add_parser("evals", help="check the recorded results of the evals")
    evals.add_argument("stage", choices=["before", "after"])
    evals.add_argument("folder", help="docs/specs/<name>")
    evals.add_argument("--phase", help="only the evals of this phase, for example P1")
    evals.add_argument("--tool", choices=TOOLS, required=True)
    evals.add_argument("--repo", default=".")
    evals.set_defaults(run=run_evals)
    for name, function, text in (("fingerprint", run_fingerprint, "print the fingerprint of a spec or a plan"),
                                 ("size", run_size, "estimate the tokens of a file")):
        command = commands.add_parser(name, help=text)
        command.add_argument("file")
        command.set_defaults(run=function)
    return parser


def main() -> int:
    use_utf8()
    arguments = create_parser().parse_args()
    try:
        return arguments.run(arguments)
    except (DocumentError, OSError, UnicodeDecodeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
