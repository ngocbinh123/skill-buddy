#!/usr/bin/env python3
"""Print the instructions of another skill of this plugin, so that the agent can follow them.

For a tool that has no way to start a skill from a skill. Usage: python3 start_skill.py skill-plan
"""
import argparse
import sys
from pathlib import Path

import documents

SKILLS_FOLDER = Path(__file__).resolve().parent.parent.parent
OTHER_SKILLS = ["skill-brainstorm", "skill-validate", "skill-plan", "skill-verify"]


def read_skill(skills_folder: Path, name: str) -> str:
    """The five skills are installed side by side. No other place is looked at."""
    folder = skills_folder / name
    if not (folder / "SKILL.md").is_file():
        raise documents.DocumentError(f"{name} is not installed next to skill-cook. Stop and tell the user to install the plugin again.")
    text = documents.read_text(folder / "SKILL.md")
    return (f"You have started {name}. Follow its instructions now. In them, <skill> is this folder: {folder}\n"
            f"When it is done, go back to the loop of skill-cook.\n\n{text}")


def main() -> int:
    documents.use_utf8()
    parser = argparse.ArgumentParser(description="Print the instructions of another skill of this plugin.")
    parser.add_argument("name", choices=OTHER_SKILLS)
    arguments = parser.parse_args()
    try:
        print(read_skill(SKILLS_FOLDER, arguments.name))
        return 0
    except (documents.DocumentError, OSError, UnicodeDecodeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
