"""Look for secrets in the changes since a commit, and for unsafe code, workflows and dependencies in the repo.

Usage: security.py [--base <commit>]

Exit code: 0 if nothing blocks the merge, 1 if a finding does, 2 if the check itself failed.
The workflow .github/workflows/security.yml runs it. See docs/rules/releases.rule.md.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Callable, Dict, FrozenSet, Iterator, List, NamedTuple, Optional, Tuple

# The lowest severity that blocks the merge. A secret always blocks it.
BLOCKS_FROM = "medium"
LEVELS = ("low", "medium", "high", "critical")


class SecurityError(Exception):
    """The check could not be done. Says what is wrong and what to do."""


class Tool(NamedTuple):
    title: str
    command: List[str]
    found: FrozenSet[int]  # the exit codes that mean "a finding", any other one except 0 is a failure
    advice: str


class Dependency(NamedTuple):
    ecosystem: str
    name: str
    version: Optional[str]  # None: it is not pinned to one exact version
    place: str

    @property
    def key(self) -> Tuple[str, str, Optional[str]]:
        return self.ecosystem, self.name, self.version


class Advisory(NamedTuple):
    severity: str
    address: str
    summary: str
    repaired_in: Optional[str]
    malware: bool

    @property
    def blocks(self) -> bool:
        return self.malware or self.severity not in LEVELS or LEVELS.index(self.severity) >= LEVELS.index(BLOCKS_FROM)


Ask = Callable[[Dependency], List[Advisory]]

# An old version with known problems, and malware. If the database does not report both, no other answer can be trusted.
KNOWN_UNSAFE = Dependency("npm", "@anthropic-ai/claude-code", "1.0.0", "self-test")
# Every version is malware: https://github.com/advisories/GHSA-5qp4-hqhx-c3q8. Only ask about it, never install it.
KNOWN_MALWARE = Dependency("npm", "opsie", "1.0.0", "self-test")

INSTALL = re.compile(r"\b(npm (?:install|i)|pip3? install|go install)\s+([^&|;#]+)")
PACKAGES = {  # ecosystem, and how one exact version is written
    "npm": ("npm", re.compile(r"(@?[^@]+)@(\d+\.\d+\.\d+[\w.+-]*)")),
    "pip": ("pip", re.compile(r"([\w.-]+)(?:\[.*\])?==(\d+(?:\.\w+)*)")),
    "go": ("go", re.compile(r"([^@]+)@v(\d+\.\d+\.\d+[\w.+-]*)")),
}
GITHUB_CLI = re.compile(r'^VERSION = "([^"]+)"', re.MULTILINE)


def list_tools(base: str) -> List[Tool]:
    return [
        Tool("Secrets", ["betterleaks", "git", ".", f"--revision={base}..HEAD", "--include=merges,commit-messages",
                         "--redact", "--no-banner", "--no-color"], frozenset({1}),
             "Treat the secret as public: revoke it first. Then remove it from every commit of the branch, not only from the last one. "
             "If it is only an example, use a value that does not look real, such as 'example-token'."),
        Tool("Python code", ["bandit", "--recursive", ".", "--quiet", "--severity-level", BLOCKS_FROM], frozenset({1}),
             "Change the code. 'More Info' explains the problem. If the code is safe, write the reason next to it "
             "and add '# nosec <ID>' to the line."),
        Tool("Workflows", ["zizmor", ".", "--no-progress", "--min-severity", BLOCKS_FROM], frozenset({11, 12, 13, 14}),
             "Change the workflow. The link of the finding shows how. If it is safe, write the reason next to it "
             "and add '# zizmor: ignore[<name>]' to the line."),
    ]


def run_tool(tool: Tool, repo: Path) -> bool:
    """Show what the tool says. Return True if it found something."""
    program = shutil.which(tool.command[0])
    if program is None:
        raise SecurityError(f"{tool.command[0]} not found. The workflow security.yml shows how to install it.")
    code = subprocess.run([program, *tool.command[1:]], cwd=str(repo)).returncode
    if code != 0 and code not in tool.found:
        raise SecurityError(f"{tool.command[0]} failed with exit code {code}. This is not a finding: the check was not done.")
    return code != 0


def run(command: List[str], repo: Path) -> str:
    program = shutil.which(command[0])
    if program is None:
        raise SecurityError(f"{command[0]} not found. Install it first.")
    done = subprocess.run([program, *command[1:]], cwd=str(repo), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if done.returncode != 0:
        raise SecurityError(f"'{' '.join(command)}' failed:\n{done.stderr.decode('utf-8', 'replace').strip()}")
    return done.stdout.decode("utf-8", "replace")


def read_command(text: str, place: str) -> Iterator[Dependency]:
    """Find the packages that a shell command installs."""
    for command, rest in INSTALL.findall(text):
        ecosystem, exact = PACKAGES[command.split()[0].rstrip("3")]
        words = iter(rest.split())
        for word in words:
            word = word.strip("'\"")
            if word in ("-r", "--requirement"):
                next(words, None)  # the file is read by itself
            elif word and not word.startswith(("-", ".", "/")):
                match = exact.fullmatch(word)
                yield Dependency(ecosystem, *(match.groups() if match else (word, None)), place)


def join_lines(text: str) -> Iterator[Tuple[int, str]]:
    """Leave out comments, and join a command that goes on in the next line. Number it by its first line."""
    start, held = 0, ""
    for number, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith("#"):
            continue
        start, held = start or number, held + " " + line.rstrip("\\")
        if not line.endswith("\\"):
            yield start, held
            start, held = 0, ""


def read_file(path: str, text: str) -> Iterator[Dependency]:
    name = path.rsplit("/", 1)[-1]
    if path.startswith(".github/") and name.endswith((".yml", ".yaml")):
        for number, line in join_lines(text):
            yield from read_command(line, f"{path}:{number}")
    elif name == "dependencies.json":
        for item in json.loads(text)["dependencies"]:
            yield from read_command(" ".join(item.get("install", [])), path)
    elif name.endswith("requirements.txt"):
        for number, line in enumerate(text.splitlines(), 1):
            if line[:1].isalnum():
                yield from read_command(f"pip install {re.split('[ ;]', line)[0]}", f"{path}:{number}")
    elif name == "github_cli.py":
        version = GITHUB_CLI.search(text)
        yield Dependency("go", "github.com/cli/cli/v2", version.group(1) if version else None, path)


def read_dependencies(repo: Path, commit: str) -> List[Dependency]:
    """Read what the repo and the skills use from outside. zizmor looks at the actions, so they are not here."""
    found: Dict[Tuple[str, str, Optional[str]], Dependency] = {}
    for path in run(["git", "ls-tree", "-r", "-z", "--name-only", commit], repo).split("\0"):
        if path.startswith(".github/") or path.endswith(("dependencies.json", "requirements.txt", "github_cli.py")):
            for dependency in read_file(path, run(["git", "show", f"{commit}:{path}"], repo)):
                found.setdefault(dependency.key, dependency)
    return list(found.values())


def ask_github(repo: Path) -> Ask:
    """The GitHub Advisory Database knows the packages of all ecosystems that we use. It reports malware only if asked for that type."""
    def ask(dependency: Dependency) -> List[Advisory]:
        found: List[Advisory] = []
        for kind in ("reviewed", "malware"):
            answer = json.loads(run(["gh", "api", "--method", "GET", "advisories", "-f", f"type={kind}", "-f", f"ecosystem={dependency.ecosystem}",
                                     "-f", f"affects={dependency.name}@{dependency.version}", "-F", "per_page=100"], repo))
            found += [read_advisory(item, dependency.name) for item in answer if not item.get("withdrawn_at")]
        return found

    return ask


def read_advisory(item: Dict[str, object], name: str) -> Advisory:
    versions = [part.get("first_patched_version") for part in item.get("vulnerabilities") or []
                if (part.get("package") or {}).get("name") == name]
    return Advisory(str(item["severity"]), str(item["html_url"]), str(item["summary"]), next(filter(None, versions), None),
                    item["type"] == "malware")


def check_dependencies(dependencies: List[Dependency], ask: Ask) -> bool:
    """Show every unsafe dependency, also one that was there before the change. Return True if one blocks the merge."""
    for known, malware in ((KNOWN_UNSAFE, False), (KNOWN_MALWARE, True)):
        if not any(advisory.malware == malware for advisory in ask(known)):
            raise SecurityError(f"The GitHub Advisory Database does not report {known.name} {known.version}, which "
                                f"{'is malware' if malware else 'has known problems'}. So its other answers cannot be trusted.")
    blocked = False
    for dependency in dependencies:
        if dependency.version is None:
            blocked = True
            print(f"{describe(True)} {dependency.place}: {dependency.name} has no exact version, so it cannot be checked. Pin one.")
            continue
        for advisory in ask(dependency):
            blocked = blocked or advisory.blocks
            print(f"{describe(advisory.blocks)} {dependency.place}: {dependency.name} {dependency.version}, "
                  f"{'malware, ' if advisory.malware else ''}severity {advisory.severity}: {advisory.summary}\n"
                  f"  {describe_repair(advisory)} {advisory.address}")
    print(f"{len(dependencies)} dependencies checked for known problems and for malware.")
    return blocked


def describe_repair(advisory: Advisory) -> str:
    if advisory.malware:
        return "Remove the package, do not only change the version."
    return f"Use {advisory.repaired_in} or newer." if advisory.repaired_in else "There is no repaired version: use something else."


def describe(blocks: bool) -> str:
    return "[blocks the merge]" if blocks else "[does not block: low severity]"


def check(repo: Path, base: str, ask: Ask) -> int:
    """Run every part, also after a finding, so one run shows them all."""
    found, failed = [], []

    def run_part(title: str, part: Callable[[], bool], advice: str) -> None:
        print(f"\n== {title} ==", flush=True)
        try:
            if part():
                found.append(title)
                print(f"What to do: {advice}", flush=True)
            else:
                print("Nothing that blocks the merge.", flush=True)
        except SecurityError as error:
            failed.append(title)
            print(f"Not checked: {error}", flush=True)

    for tool in list_tools(base):
        run_part(tool.title, lambda tool=tool: run_tool(tool, repo), tool.advice)
    run_part("Dependencies", lambda: check_dependencies(read_dependencies(repo, "HEAD"), ask),
        "Remove malware. For any other problem, use a version without it, or do without the dependency.")
    print()
    if found:
        print(f"Findings that block the merge: {', '.join(found)}.")
    if failed:
        print(f"Not checked, start the check again or repair it: {', '.join(failed)}.")
    if not found and not failed:
        print("No finding blocks the merge.")
    return 1 if found else 2 if failed else 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Look for secrets in the changes since a commit, and for unsafe code, workflows and dependencies in the repo.")
    parser.add_argument("--base", default="origin/master", help="the commit that the change starts from, origin/master by default")
    repo = Path(__file__).resolve().parents[1]
    return check(repo, parser.parse_args().base, ask_github(repo))


if __name__ == "__main__":
    sys.exit(main())
