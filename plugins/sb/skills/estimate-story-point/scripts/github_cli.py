#!/usr/bin/env python3
"""Say if the GitHub CLI can work with this repo, and install it for the user after a yes.

Usage: python3 github_cli.py state
       python3 github_cli.py install --user-agreed

Exit code: 0 if it is ready or installed, 2 if not. Every skill that needs it has an identical copy of this file.
"""
import argparse
import hashlib
import io
import os
import platform
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
import zipfile
from pathlib import Path
from typing import List, Optional, Tuple

VERSION = "2.108.0"
RELEASE = f"https://github.com/cli/cli/releases/download/v{VERSION}/"
ARCHIVES = {  # from gh_2.108.0_checksums.txt of the release
    "macos-arm64": (f"gh_{VERSION}_macOS_arm64.zip", "1d64e18a3b08c9c22109179b4c7e71efee59851afdcf36a67f0dbedbb77dc509"),
    "macos-amd64": (f"gh_{VERSION}_macOS_amd64.zip", "6cbee34b495083414c5d24539741b1cd0628ac96f8ee1007ca205f1a4a3f50c4"),
    "linux-arm64": (f"gh_{VERSION}_linux_arm64.tar.gz", "46bb1b078dc84ce817b6a14dc1eeb3e1d7c7e6c16f61a84b73ed8a2f4466df02"),
    "linux-amd64": (f"gh_{VERSION}_linux_amd64.tar.gz", "09e70fd99387e52be0194131aafbac111d3404970ccc0a936f77654bba5f691e"),
    "windows-arm64": (f"gh_{VERSION}_windows_arm64.zip", "b5c83ab9c836e89ebbe779902495565903b9eddf98688c7bf4af8898693c087e"),
    "windows-amd64": (f"gh_{VERSION}_windows_amd64.zip", "fbf16c540c4c167fd0b55da15e52cd62ee47a36bdb54e3092583699eff301ef7"),
}
SYSTEMS = {"Darwin": "macos", "Linux": "linux", "Windows": "windows"}
MACHINES = {"arm64": "arm64", "aarch64": "arm64", "x86_64": "amd64", "amd64": "amd64"}
HOW_TO_INSTALL = {
    "Darwin": "1. Open Terminal. 2. With Homebrew, run: brew install gh. Without it, load the installer from https://cli.github.com.",
    "Linux": "1. Open a terminal. 2. Follow the steps for your system: https://github.com/cli/cli/blob/trunk/docs/install_linux.md",
    "Windows": "1. Open PowerShell. 2. Run: winget install --id GitHub.cli --source winget. 3. Open a new window.",
}
CHECK_SECONDS = 30
DOWNLOAD_SECONDS = 120


class InstallError(Exception):
    """The GitHub CLI was not installed."""


def install_folder() -> Path:
    if platform.system() == "Windows":
        return Path(os.environ.get("LOCALAPPDATA", str(Path.home() / "AppData" / "Local"))) / "Programs" / "gh"
    return Path.home() / ".local" / "bin"


def program_name() -> str:
    return "gh.exe" if platform.system() == "Windows" else "gh"


def find_program() -> Optional[str]:
    """The own install folder is often not in the search path, so look there too."""
    own = install_folder() / program_name()
    return shutil.which("gh") or (str(own) if own.is_file() else None)


def run(program: str, arguments: List[str], text: Optional[str] = None) -> "subprocess.CompletedProcess[bytes]":
    given = {"input": text.encode("utf-8")} if text is not None else {"stdin": subprocess.DEVNULL}
    return subprocess.run([program] + arguments, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=CHECK_SECONDS, **given)


def sign_in_command(program: str) -> str:
    return "gh auth login" if shutil.which("gh") else f'"{program}" auth login'


def explain_failure(program: str, code: int, error: str) -> Tuple[str, str]:
    """Find the reason in what the GitHub CLI says."""
    text = error.lower()
    if code == 4 or "gh auth login" in text or "http 401" in text:
        return "not signed in", f"1. Open a terminal. 2. Run: {sign_in_command(program)}. 3. Choose GitHub.com and sign in in the browser."
    if any(sign in text for sign in ("not a git repository", "no git remotes", "none of the git remotes", "http 404", "http 403")):
        return "no repo", ("This folder has no repo on GitHub, or you have no access to it. Open the folder of a repo that is on GitHub, "
                           "or put this one there.")
    return "no answer", "GitHub does not answer. Check the connection and try again."


def read_state() -> Tuple[str, str]:
    """Return the state and what the user can do."""
    program = find_program()
    if program is None:
        steps = HOW_TO_INSTALL.get(platform.system(), "See https://cli.github.com.")
        return "absent", (f"The GitHub CLI is not installed. After a yes of the user, this script can install version {VERSION} into "
                          f"{install_folder()}. By hand: {steps} Then run: gh auth login")
    try:
        done = run(program, ["api", "repos/{owner}/{repo}"])
    except (OSError, subprocess.TimeoutExpired):
        return explain_failure(program, 1, "")
    if done.returncode == 0:
        return "ready", "Nothing to do."
    return explain_failure(program, done.returncode, done.stderr.decode("utf-8", "replace"))


def system_key(system: str, machine: str) -> str:
    return f"{SYSTEMS.get(system, system)}-{MACHINES.get(machine.lower(), machine)}"


def download(address: str) -> bytes:
    with urllib.request.urlopen(address, timeout=DOWNLOAD_SECONDS) as answer:  # an https address of RELEASE  # nosec B310
        return answer.read()


def read_from_archive(archive: bytes, name: str) -> bytes:
    """Take only the program, so nothing else in the archive can reach the disk."""
    if zipfile.is_zipfile(io.BytesIO(archive)):
        with zipfile.ZipFile(io.BytesIO(archive)) as package:
            names = [item for item in package.namelist() if item.split("/")[-2:] == ["bin", name]]
            if names:
                return package.read(names[0])
    else:
        with tarfile.open(fileobj=io.BytesIO(archive), mode="r:gz") as package:
            for item in package.getmembers():
                content = package.extractfile(item) if item.name.split("/")[-2:] == ["bin", name] else None
                if content is not None:
                    return content.read()
    raise InstallError("The archive does not hold the program.")


def runs(program: Path) -> bool:
    try:
        return run(str(program), ["--version"]).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def install() -> str:
    found = find_program()
    if found:
        return f"The GitHub CLI is there already: {found}"
    key = system_key(platform.system(), platform.machine())
    if key not in ARCHIVES:
        raise InstallError(f"There is no archive for this computer ({key}). Install it by hand: https://cli.github.com")
    name, checksum = ARCHIVES[key]
    archive = download(RELEASE + name)
    if hashlib.sha256(archive).hexdigest() != checksum:
        raise InstallError(f"The checksum of {name} is wrong, so nothing was installed.")
    content = read_from_archive(archive, program_name())
    target = install_folder() / program_name()
    target.parent.mkdir(parents=True, exist_ok=True)
    handle, draft = tempfile.mkstemp(dir=str(target.parent), suffix=target.suffix)
    try:
        with os.fdopen(handle, "wb") as file:
            file.write(content)
        os.chmod(draft, 0o755)  # a program must be executable  # nosec B103
        if not runs(Path(draft)):
            raise InstallError("The program does not run on this computer, so it was removed again.")
        os.replace(draft, target)
    finally:
        Path(draft).unlink(missing_ok=True)
    return f"Installed version {VERSION}: {target}"


def main() -> int:
    parser = argparse.ArgumentParser(description="Find or install the GitHub CLI.")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("state", help="say if the GitHub CLI can work with this repo")
    commands.add_parser("install", help="install it for this user").add_argument(
        "--user-agreed", action="store_true", help="only after the user said yes to this install in the chat")
    arguments = parser.parse_args()
    if arguments.command == "state":
        state, advice = read_state()
        print(f"{state}\n{advice}")
        return 0 if state == "ready" else 2
    if not arguments.user_agreed:
        print("Error: ask the user first. After a yes, use --user-agreed.", file=sys.stderr)
        return 2
    try:
        print(install())
        return 0
    except (InstallError, OSError, subprocess.SubprocessError, tarfile.TarError, zipfile.BadZipFile) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
