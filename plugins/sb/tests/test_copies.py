"""The skills do not share files, so each one has its own copy. The copies must be equal."""
import unittest
from pathlib import Path

from support import FLOW_SKILLS, SKILL_FOLDER

DOCUMENT_TEMPLATES = SKILL_FOLDER.parents[3] / "docs" / "templates"
COPIED_FOLDERS = ["scripts", "templates"]
SIZE_LIMIT = 3500


def read_folder(folder: Path):
    return {path.name: path.read_bytes() for path in folder.iterdir() if path.is_file()}


class CopiesTest(unittest.TestCase):
    def test_copies_are_equal(self):
        for skill in FLOW_SKILLS:
            for folder in COPIED_FOLDERS:
                self.assertEqual(read_folder(SKILL_FOLDER / folder), read_folder(skill / folder), f"{skill.name}/{folder}")

    def test_modes_are_equal_and_read_by_each_skill(self):
        for skill in FLOW_SKILLS:
            self.assertEqual((skill / "modes.md").read_bytes(), (SKILL_FOLDER / "modes.md").read_bytes(), skill.name)
            self.assertIn("<skill>/modes.md", (skill / "SKILL.md").read_text(encoding="utf-8"), skill.name)

    def test_scripts_for_the_github_cli_are_equal(self):
        found = sorted(SKILL_FOLDER.parents[2].glob("*/skills/*/scripts/github_cli.py"))
        self.assertTrue(found)
        for path in found:
            self.assertEqual(path.read_bytes(), found[0].read_bytes(), str(path))

    def test_templates_are_those_of_the_repo(self):
        for name, content in read_folder(SKILL_FOLDER / "templates").items():
            self.assertEqual(content, (DOCUMENT_TEMPLATES / name).read_bytes(), name)

    def test_each_skill_is_complete_and_within_its_budget(self):
        layers = {"goal.md", "constraints.md", "feedback.md", "verify.md", "railguard.md", "loop-engineering.md"}
        for skill in FLOW_SKILLS:
            text = (skill / "SKILL.md").read_bytes()
            self.assertTrue(text.startswith(f"---\nname: {skill.name}\n".encode()), skill.name)
            self.assertLess(len(text) / 4, SIZE_LIMIT, skill.name)
            self.assertEqual({path.name for path in (skill / "harness").iterdir()}, layers, skill.name)
            self.assertTrue((skill / "dependencies.json").is_file(), skill.name)


if __name__ == "__main__":
    unittest.main()
