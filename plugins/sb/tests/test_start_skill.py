"""Tests for start_skill.py."""
import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import support  # noqa: F401
import documents
import start_skill


class StartSkillTest(unittest.TestCase):
    def run_script(self, name, folder=None):
        output = io.StringIO()
        with mock.patch("sys.argv", ["start_skill.py", name]), contextlib.redirect_stdout(output), \
                contextlib.redirect_stderr(output), mock.patch.object(start_skill, "SKILLS_FOLDER", folder or start_skill.SKILLS_FOLDER):
            return start_skill.main(), output.getvalue()

    def test_every_other_skill_can_be_started(self):
        for name in start_skill.OTHER_SKILLS:
            code, output = self.run_script(name)
            self.assertEqual(code, 0, name)
            self.assertIn(f"# {name}\n", output)
            self.assertIn(str(start_skill.SKILLS_FOLDER / name), output)

    def test_list_is_complete(self):
        found = {path.name for path in start_skill.SKILLS_FOLDER.iterdir() if path.is_dir()}
        self.assertEqual(found, set(start_skill.OTHER_SKILLS) | {"skill-cook"})

    def test_other_names_and_paths_are_refused(self):
        for name in ("skill-cook", "../skill-plan", "/tmp/skill-plan", ""):
            with self.assertRaises(SystemExit):
                self.run_script(name)

    def test_skill_that_is_not_installed_is_named(self):
        with tempfile.TemporaryDirectory() as folder:
            code, output = self.run_script("skill-plan", Path(folder))
        self.assertEqual(code, 2)
        self.assertIn("skill-plan is not installed", output)


if __name__ == "__main__":
    unittest.main()
