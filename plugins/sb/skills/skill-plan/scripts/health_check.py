#!/usr/bin/env python3
"""Report READY, MISSING or BLOCKED for the skill that holds this file. Then print the rules of the skill.

The tool of the user may ask before it reads a file of the skill. It asks only once for this script.

Exit code: 0 for READY, 1 for MISSING, 2 for BLOCKED.
"""
import json
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

SKILL_FOLDER = Path(__file__).resolve().parent.parent
MINIMUM_PYTHON = (3, 9)
SYSTEM_NAMES = {"Darwin": "macos", "Linux": "linux", "Windows": "windows"}
LAYERS = ["goal", "constraints", "feedback", "verify", "railguard", "loop-engineering"]
STATES = ["READY", "MISSING", "BLOCKED"]
CHECK_SECONDS = 30


def run_command(command: List[str]) -> Optional[str]:
    """Return the output of the command, or None if it cannot run or fails."""
    program = shutil.which(command[0])
    if program is None:
        return None
    try:
        done = subprocess.run([program] + command[1:], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              stdin=subprocess.DEVNULL, timeout=CHECK_SECONDS)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return done.stdout.decode("utf-8", "replace") if done.returncode == 0 else None


def find_version(output: str) -> Optional[str]:
    match = re.search(r"\d+(?:\.\d+)+", output)
    return match.group(0) if match else None


def version_numbers(version: str) -> Tuple[int, ...]:
    return tuple(int(part) for part in version.split("."))


def check_with_script(dependency: Dict[str, Any]) -> Tuple[str, str]:
    """Run a script of this skill. It says itself what is wrong and what to do."""
    script = SKILL_FOLDER / "scripts" / dependency["script"]
    done = subprocess.run([sys.executable, str(script)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
    answer = done.stdout.decode("utf-8", "replace").strip()
    return ("READY" if done.returncode == 0 else "BLOCKED"), f"{dependency['name']}: {answer}"


def check_dependency(dependency: Dict[str, Any]) -> Tuple[str, str]:
    if "script" in dependency:
        return check_with_script(dependency)
    name = dependency["name"]
    state = "MISSING" if "install" in dependency else "BLOCKED"
    advice = f"The installer can add version {dependency['version']}." if "install" in dependency else dependency["help"]
    output = run_command(dependency["check"])
    if output is None:
        return state, f"{name}: not found or not ready. {advice}"
    found = find_version(output)
    if "version" in dependency and found != dependency["version"]:
        return state, f"{name}: found {found}, needs {dependency['version']}. {advice}"
    minimum = dependency.get("min_version")
    if minimum and (found is None or version_numbers(found) < version_numbers(minimum)):
        return state, f"{name}: found {found}, needs {minimum} or later. {advice}"
    return "READY", f"{name}: ready"


def check_skill(settings: Dict[str, Any], system: str, python: Tuple[int, ...]) -> Tuple[str, List[str]]:
    if python < MINIMUM_PYTHON:
        return "BLOCKED", ["Python 3.9 or later is needed. Install it from python.org."]
    if system not in settings["supported_os"]:
        return "BLOCKED", [f"This operating system is not supported: {system}."]
    results = [check_dependency(dependency) for dependency in settings["dependencies"]]
    worst = max([STATES.index(state) for state, _ in results], default=0)
    return STATES[worst], [reason for _, reason in results]


def load_settings() -> Dict[str, Any]:
    return json.loads((SKILL_FOLDER / "dependencies.json").read_text(encoding="utf-8"))


def read_rules(folder: Path) -> str:
    return "\n".join((folder / "harness" / f"{layer}.md").read_text(encoding="utf-8") for layer in LAYERS)


def main() -> int:
    system = SYSTEM_NAMES.get(platform.system(), platform.system())
    state, reasons = check_skill(load_settings(), system, tuple(sys.version_info[:2]))
    print(state)
    for reason in reasons:
        print(f"- {reason}")
    print(f"\nRules of {SKILL_FOLDER.name}. They hold for the whole task.\n\n{read_rules(SKILL_FOLDER)}")
    return STATES.index(state)


if __name__ == "__main__":
    sys.exit(main())
