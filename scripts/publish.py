"""Check the plugin, and publish it as a beta or as a release. A beta also updates the skill catalog.

Usage: publish.py check | beta | release <patch|minor|major> --started <time>

The workflows in .github/workflows/ run it. See docs/rules/releases.rule.md.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Dict, List, NamedTuple, Optional, Set, Tuple

import skill_catalog

PLUGIN = "sb"
PLUGIN_FOLDER = f"plugins/{PLUGIN}"
MANIFEST_FOLDERS = (".claude-plugin", ".cursor-plugin")
TAG = re.compile(rf"^{PLUGIN}-v(\d+)\.(\d+)\.(\d+)(?:-beta\.(\d+))?$")
SOURCE_LINE = "Source: "
PARTS = ("patch", "minor", "major")

Check = Callable[[Path], None]
AddPage = Callable[[str, str, bool], None]


class PublishError(Exception):
    """Says what is wrong and what to do."""


class Version(NamedTuple):
    numbers: Tuple[int, int, int]
    beta: Optional[int] = None

    def __str__(self) -> str:
        text = ".".join(str(number) for number in self.numbers)
        return text if self.beta is None else f"{text}-beta.{self.beta}"

    @property
    def tag(self) -> str:
        return f"{PLUGIN}-v{self}"

    @property
    def order(self) -> Tuple[Tuple[int, int, int], bool, int]:
        """A release comes after its betas."""
        return self.numbers, self.beta is None, self.beta or 0


def run(command: List[str], folder: Path, environment: Optional[Dict[str, str]] = None) -> str:
    done = subprocess.run(command, cwd=str(folder), env={**os.environ, **(environment or {})},
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if done.returncode != 0:
        output = (done.stdout + done.stderr).decode("utf-8", "replace").strip()
        raise PublishError(f"'{' '.join(command)}' failed:\n{output}")
    return done.stdout.decode("utf-8").strip()


def git(repo: Path, *arguments: str) -> str:
    return run(["git", *arguments], repo)


def read_versions(repo: Path) -> List[Version]:
    """Return all published versions, the oldest first."""
    found = []
    for match in filter(None, map(TAG.match, git(repo, "tag").splitlines())):
        major, minor, patch, beta = match.groups()
        found.append(Version((int(major), int(minor), int(patch)), None if beta is None else int(beta)))
    return sorted(found, key=lambda version: version.order)


def read_last_release(versions: List[Version]) -> Version:
    releases = [version for version in versions if version.beta is None]
    if not releases:
        raise PublishError(f"No tag {PLUGIN}-v<version> found. Fetch the tags first.")
    return releases[-1]


def raise_version(version: Version, part: str) -> Version:
    major, minor, patch = version.numbers
    return Version({"patch": (major, minor, patch + 1), "minor": (major, minor + 1, 0), "major": (major + 1, 0, 0)}[part])


def find_source(repo: Path, version: Version) -> str:
    """Return the commit of the default branch that a version was made from."""
    for line in git(repo, "log", "-1", "--format=%B", version.tag).splitlines():
        if line.startswith(SOURCE_LINE):
            return line[len(SOURCE_LINE):]
    return git(repo, "rev-parse", f"{version.tag}^{{commit}}")


def write_version(folder: Path, version: Version) -> None:
    for name in MANIFEST_FOLDERS:
        manifest_path = folder / PLUGIN_FOLDER / name / "plugin.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest["version"] = str(version)
        write_json(manifest_path, manifest)
        list_path = folder / name / "marketplace.json"
        marketplace = json.loads(list_path.read_text(encoding="utf-8"))
        for entry in marketplace["plugins"]:
            if entry["name"] == PLUGIN:
                entry["source"]["ref"] = version.tag
        write_json(list_path, marketplace)


def write_catalog(repo: Path, folder: Path, version: Version) -> None:
    """Take the catalog of the last published version and change only the rows of skills that changed."""
    versions = read_versions(repo)
    try:
        skills = skill_catalog.read_skills(folder)
        last = versions[-1].tag if versions else ""
        if last and git(repo, "ls-tree", last, "--", skill_catalog.CATALOG):
            text = skill_catalog.update(git(repo, "show", f"{last}:{skill_catalog.CATALOG}"), skills, str(version))
        else:
            text = skill_catalog.create(skills, find_first_versions(repo, versions, list(skills), version))
    except skill_catalog.CatalogError as error:
        raise PublishError(str(error)) from error
    path = folder / skill_catalog.CATALOG
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))


def find_first_versions(repo: Path, versions: List[Version], names: List[str], version: Version) -> Dict[str, str]:
    """Return the first published version of each skill. A skill that was never published gets the given one."""
    first = {name: str(version) for name in names}
    for other in reversed(versions):
        published = read_skill_names(repo, other)
        first.update({name: str(other) for name in names if name in published})
    return first


def read_skill_names(repo: Path, version: Version) -> Set[str]:
    """Return the names of the skills in a published version."""
    # With -z, Git gives each path as it is. Without it, a path with an accent comes in quotes.
    files = git(repo, "ls-tree", "-r", "-z", "--name-only", version.tag, "--", skill_catalog.SKILLS_FOLDER).split("\0")
    paths = [Path(file).relative_to(skill_catalog.SKILLS_FOLDER) for file in files if file]
    return {path.parts[0] for path in paths if path.parts[1:] == ("SKILL.md",)}


def write_json(path: Path, content: Dict[str, object]) -> None:
    path.write_bytes((json.dumps(content, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))


def write_tree(repo: Path, start: str, version: Version, check: Check) -> str:
    """Copy the files of a commit, set the version, check the copy and store it in Git."""
    with tempfile.TemporaryDirectory() as temporary:
        folder = Path(temporary) / "files"
        folder.mkdir()
        environment = {"GIT_INDEX_FILE": str(Path(temporary) / "index")}

        def git_copy(*arguments: str) -> str:
            return run(["git", f"--work-tree={folder}", *arguments], repo, environment)

        git_copy("read-tree", start)
        git_copy("checkout-index", "--all")
        # The token of a workflow may not push workflow files, and users do not need them.
        shutil.rmtree(folder / ".github", ignore_errors=True)
        write_version(folder, version)
        # A release has the files of the last beta, so it has the catalog already.
        if version.beta is not None:
            write_catalog(repo, folder, version)
        git_copy("add", "--all", str(folder))
        tree = git_copy("write-tree")
        check(folder)
        return tree


def find_parent(repo: Path, branch: str, versions: List[Version]) -> str:
    """Return the tip of the branch. A new branch starts at the last release."""
    if git(repo, "for-each-ref", f"refs/remotes/origin/{branch}"):
        return git(repo, "rev-parse", f"origin/{branch}")
    return git(repo, "rev-parse", f"{read_last_release(versions).tag}^{{commit}}")


def publish(repo: Path, start: str, source: str, version: Version, branch: str, check: Check) -> None:
    parent = find_parent(repo, branch, read_versions(repo))
    tree = write_tree(repo, start, version, check)
    commit = git(repo, "commit-tree", tree, "-p", parent, "-m", f"Publish {PLUGIN} {version}", "-m", SOURCE_LINE + source)
    # One step: the branch and the tag both arrive, or neither.
    git(repo, "push", "--atomic", "origin", f"{commit}:refs/heads/{branch}", f"{commit}:refs/tags/{version.tag}")
    git(repo, "fetch", "--tags", "origin", f"+refs/heads/{branch}:refs/remotes/origin/{branch}")


def write_notes(repo: Path, version: Version) -> str:
    """List the commits that changed the plugin, and name the new and the removed skills, since the version before.

    A release looks back to the last release.
    """
    before = [other for other in read_versions(repo)
              if other.order < version.order and (version.beta is not None or other.beta is None)]
    if not before:
        return ""
    changes = f"{find_source(repo, before[-1])}..{find_source(repo, version)}"
    old, new = read_skill_names(repo, before[-1]), read_skill_names(repo, version)
    parts = [git(repo, "log", "--format=- %s", changes, "--", PLUGIN_FOLDER)]
    for title, names in (("New skills", new - old), ("Removed skills", old - new)):
        if names:
            parts.append(f"## {title}\n\n" + "\n".join(f"- {PLUGIN}:{name}" for name in sorted(names)))
    return "\n\n".join(parts)


def add_missing_pages(repo: Path, add_page: AddPage) -> None:
    """Look at every version, because an earlier run can have stopped before its page was made."""
    for version in read_versions(repo):
        add_page(version.tag, write_notes(repo, version), version.beta is not None)


def read_time(text: str) -> int:
    """Turn a time of GitHub, for example 2026-01-31T10:00:00Z, into seconds."""
    return int(datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp())


def publish_beta(repo: Path, check: Check, add_page: AddPage) -> Optional[str]:
    """Publish the current commit as the next beta. Return its tag, or None if the plugin did not change."""
    versions = read_versions(repo)
    last = versions[-1] if versions else read_last_release(versions)
    source = git(repo, "rev-parse", "HEAD")
    if git(repo, "rev-parse", f"{source}:{PLUGIN_FOLDER}") == git(repo, "rev-parse", f"{find_source(repo, last)}:{PLUGIN_FOLDER}"):
        add_missing_pages(repo, add_page)
        return None
    numbers = raise_version(read_last_release(versions), "patch").numbers
    betas = [version.beta or 0 for version in versions if version.numbers == numbers]
    version = Version(numbers, max(betas, default=0) + 1)
    publish(repo, source, source, version, "beta", check)
    add_missing_pages(repo, add_page)
    return version.tag


def publish_release(repo: Path, part: str, check: Check, add_page: AddPage, started: Optional[int] = None) -> str:
    """Publish the last beta as a release. Return its tag. The beta must be older than the start of the workflow."""
    versions = read_versions(repo)
    last = versions[-1] if versions else read_last_release(versions)
    if last.beta is None:
        add_missing_pages(repo, add_page)
        raise PublishError(f"There is no new beta since {last.tag}. Merge a change of the plugin first.")
    if started is not None and int(git(repo, "log", "-1", "--format=%ct", last.tag)) > started:
        add_missing_pages(repo, add_page)
        raise PublishError(f"{last.tag} was published after this release was started. Try it, then start a new release.")
    version = raise_version(read_last_release(versions), part)
    publish(repo, last.tag, find_source(repo, last), version, "stable", check)
    add_missing_pages(repo, add_page)
    return version.tag


def check_files(folder: Path) -> None:
    """Run all tests, and check the manifests and what the skill catalog needs."""
    problems = skill_catalog.find_problems(folder)
    if problems:
        raise PublishError("The skill catalog needs more:\n" + "\n".join(problems))
    claude = shutil.which("claude")
    if claude is None:
        raise PublishError("Claude Code not found. Install it: npm install -g @anthropic-ai/claude-code")
    for tests in ("tests", f"{PLUGIN_FOLDER}/tests"):
        run([sys.executable, "-m", "unittest", "discover", "-s", tests], folder)
    for path in (".", PLUGIN_FOLDER):
        run([claude, "plugin", "validate", path, "--strict"], folder)


def add_github_page(repo: Path) -> AddPage:
    pages = run(["gh", "release", "list", "--limit", "1000", "--json", "tagName", "--jq", ".[].tagName"], repo).splitlines()

    def add_page(tag: str, notes: str, beta: bool) -> None:
        if tag in pages:
            return
        kind = ["--prerelease"] if beta else []
        run(["gh", "release", "create", tag, "--verify-tag", "--title", tag, "--notes", notes, *kind], repo)

    return add_page


def main() -> int:
    parser = argparse.ArgumentParser(description="Check the plugin, and publish it as a beta or as a release.")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("check", help="run all tests, and check the manifests and what the skill catalog needs")
    commands.add_parser("beta", help="publish the current commit as the next beta, if the plugin changed")
    release = commands.add_parser("release", help="publish the last beta as a release")
    release.add_argument("part", choices=PARTS)
    release.add_argument("--started", type=read_time, required=True, help="when the owner started it, for example 2026-01-31T10:00:00Z")
    arguments = parser.parse_args()
    repo = Path(__file__).resolve().parents[1]
    try:
        if arguments.command == "check":
            check_files(repo)
            print("All checks passed.")
        elif arguments.command == "beta":
            tag = publish_beta(repo, check_files, add_github_page(repo))
            print(f"Published {tag}." if tag else "The plugin did not change. Nothing to publish.")
        else:
            tag = publish_release(repo, arguments.part, check_files, add_github_page(repo), arguments.started)
            print(f"Published {tag}.")
    except PublishError as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
