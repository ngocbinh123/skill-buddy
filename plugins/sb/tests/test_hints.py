"""After the name of a skill, Claude Code shows what the user can type next."""
import unittest
from pathlib import Path

SKILLS = Path(__file__).resolve().parent.parent / "skills"
HINTS = {
    "skill-cook": "[auto] <idea or #ticket>",
    "skill-brainstorm": "<idea or #ticket>",
    "skill-validate": "[spec or plan] [#ticket]",
    "skill-plan": "[#ticket]",
    "skill-verify": "[#ticket]",
    "create-ticket": "[auto] <request or problem>",
    "estimate-story-point": "[auto] <#ticket>",
}


class HintTest(unittest.TestCase):
    def test_each_skill_has_its_hint(self):
        self.assertEqual({path.parent.name for path in SKILLS.glob("*/SKILL.md")}, set(HINTS))
        for name, hint in HINTS.items():
            front_matter = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8").split("---\n")[1]
            # Without the quotes, YAML cuts the text at the first " #".
            self.assertIn(f"argument-hint: '{hint}'\n", front_matter, name)


if __name__ == "__main__":
    unittest.main()
