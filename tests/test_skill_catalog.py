"""Change the skills of a throwaway folder and look at the rows of the catalog."""
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import skill_catalog  # noqa: E402

TEXT = "---\nname: {name}\nargument-hint: '{hint}'\ndescription: '{description}'\n---\n\n# {name}\n"


class CatalogTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.write("docs/specs/sb/spec.md", "# sb\n\n## Use cases\n")
        for name in ("skill-cook", "skill-plan"):
            self.add_skill(name)

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def add_skill(self, name, description="Do one thing. Use for more.", hint="<idea>"):
        self.write(f"plugins/sb/skills/{name}/SKILL.md", TEXT.format(name=name, hint=hint, description=description))
        if not name.startswith("skill-"):
            self.write(f"docs/specs/{name}/spec.md", f"# {name}\n\n## Use cases\n")

    def create(self):
        return skill_catalog.create(skill_catalog.read_skills(self.root), {"skill-cook": "0.2.0", "skill-plan": "0.2.0"})

    def update(self, old, version="0.2.3-beta.1"):
        return skill_catalog.update(old, skill_catalog.read_skills(self.root), version)

    def changes(self, old, new):
        """Return the lines that are gone and the lines that came."""
        before, after = old.splitlines(), new.splitlines()
        return [line for line in before if line not in after], [line for line in after if line not in before]

    def test_a_row_has_the_four_columns(self):
        old = self.create()
        self.add_skill("design", "Draw a screen: one or more. Use for a | b.", "[auto] <idea or #ticket>")
        self.assertIn("| [`sb:design`](specs/design/spec.md#use-cases) | Draw a screen | "
                      "`/sb:design [auto] <idea or #ticket>` | 0.2.3-beta.1 |\n", self.update(old))

    def test_the_first_sentence_is_the_introduction(self):
        for description, introduction in (
                ("Set a label such as sp:3 in v1.2 of a repo. More.", "Set a label such as sp:3 in v1.2 of a repo"),
                ("Say it''s done: now.", "Say it's done"),
                ("Fill in <name> or a | b.", "Fill in &lt;name> or a \\| b")):
            self.add_skill("design", description)
            self.assertEqual(skill_catalog.read_skills(self.root)["design"].introduction, introduction)

    def test_a_new_skill_is_on_top_and_nothing_else_changes(self):
        old = self.create()
        self.add_skill("design")
        new = self.update(old)
        gone, came = self.changes(old, new)
        self.assertEqual((gone, len(came)), ([], 1))
        self.assertEqual(new.replace(came[0] + "\n", ""), old)
        self.assertEqual(skill_catalog.read_names(new), ["design", "skill-cook", "skill-plan"])

    def test_two_new_skills_are_sorted_by_name(self):
        old = self.create()
        self.add_skill("po")
        self.add_skill("design")
        self.assertEqual(skill_catalog.read_names(self.update(old)), ["design", "po", "skill-cook", "skill-plan"])

    def test_a_changed_skill_keeps_its_place_and_since(self):
        first = self.create()
        self.add_skill("design")
        old = self.update(first)
        self.add_skill("skill-plan", "Do another thing. Use for more.")
        new = self.update(old, "0.2.3-beta.2")
        gone, came = self.changes(old, new)
        self.assertEqual((len(gone), len(came)), (1, 1))
        self.assertIn("| Do another thing |", came[0])
        self.assertTrue(came[0].endswith("| 0.2.0 |"))
        self.assertEqual(skill_catalog.read_names(new), skill_catalog.read_names(old))

    def test_a_new_hint_and_a_spec_of_its_own_change_the_row(self):
        old = self.create()
        self.add_skill("skill-plan", hint="[#ticket] a | b")
        self.write("docs/specs/skill-plan/spec.md", "## Use cases\n")
        new = self.update(old)
        self.assertIn("| [`sb:skill-plan`](specs/skill-plan/spec.md#use-cases) | Do one thing | "
                      "`/sb:skill-plan [#ticket] a \\| b` | 0.2.0 |\n", new)
        self.assertEqual(self.update(new, "0.2.3-beta.2"), new)

    def test_a_deleted_skill_is_gone(self):
        old = self.create()
        shutil.rmtree(self.root / "plugins/sb/skills/skill-cook")
        gone, came = self.changes(old, self.update(old))
        self.assertEqual((len(gone), came), (1, []))
        self.assertIn("sb:skill-cook", gone[0])

    def test_other_changes_of_a_skill_change_nothing(self):
        old = self.create()
        path = self.root / "plugins/sb/skills/skill-cook/SKILL.md"
        path.write_text(path.read_text(encoding="utf-8") + "\nOne more step.\n", encoding="utf-8")
        self.assertEqual(self.update(old), old)

    def test_the_first_catalog_has_the_newest_skill_on_top(self):
        for name in ("a", "b", "c", "d"):
            self.add_skill(name)
        since = {"a": "0.2.5-beta.2", "b": "0.2.5-beta.10", "c": "0.2.5", "d": "0.2.10-beta.1",
                 "skill-cook": "0.2.0", "skill-plan": "0.2.0"}
        text = skill_catalog.create(skill_catalog.read_skills(self.root), since)
        self.assertEqual(skill_catalog.read_names(text), ["d", "c", "b", "a", "skill-cook", "skill-plan"])

    def test_a_row_that_cannot_be_read_is_an_error(self):
        with self.assertRaisesRegex(skill_catalog.CatalogError, "sb:skill-cook"):
            self.update(self.create().replace("| 0.2.0 |\n", "|\n", 1).replace("`/sb:skill-cook <idea>`", ""))

    def test_a_complete_skill_has_no_problem(self):
        self.add_skill("design")
        self.assertEqual(skill_catalog.find_problems(self.root), [])

    def test_each_missing_part_is_named(self):
        name = "plugins/sb/skills/design/SKILL.md"
        complete = TEXT.format(name="design", hint="<idea>", description="Do it.")
        for missing, text in (("description", complete.replace("description:", "other:")),
                              ("description", complete.replace("'Do it.'", ">-\n  Do it.")),
                              ("description", complete.replace("'Do it.'", "''")),
                              ("description", complete.replace("'Do it.'", "'Do\n  it.'")),
                              ("description", complete.replace("'Do it.'", "Do\n  it.")),
                              ("argument-hint", complete.replace("argument-hint:", "other:"))):
            self.add_skill("design")
            self.write(name, text)
            problems = skill_catalog.find_problems(self.root)
            self.assertEqual(len(problems), 1, text)
            self.assertIn("design", problems[0])
            self.assertIn(missing, problems[0])

    def test_a_missing_spec_or_use_case_is_named(self):
        self.add_skill("design")
        self.write("docs/specs/design/spec.md", "# design\n\n### Use cases\n")
        self.assertRegex(skill_catalog.find_problems(self.root)[0], "design.*Use cases")
        (self.root / "docs/specs/design/spec.md").unlink()
        self.assertRegex(skill_catalog.find_problems(self.root)[0], "design.*spec")

    def test_a_catalog_is_not_made_from_an_incomplete_skill(self):
        self.write("plugins/sb/skills/design/SKILL.md", "# design\n")
        with self.assertRaisesRegex(skill_catalog.CatalogError, "design"):
            skill_catalog.read_skills(self.root)

    def test_the_web_page_can_read_the_rows(self):
        old = self.create()
        self.add_skill("design", "Draw <b> or a | b. Use for more.", "[auto|manual] <idea>")
        page = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
        pattern = re.search(r"^const ROW=/(.+)/;$", page, re.MULTILINE)
        self.assertIsNotNone(pattern, "docs/index.html has no pattern ROW for the rows of the catalog")
        rows = [line for line in self.update(old).splitlines() if line.startswith("| [")]
        self.assertEqual([re.fullmatch(pattern.group(1), row).groups() for row in rows], [
            ("sb:design", r"Draw &lt;b> or a \| b", r"/sb:design [auto\|manual] <idea>", "0.2.3-beta.1"),
            ("sb:skill-cook", "Do one thing", "/sb:skill-cook <idea>", "0.2.0"),
            ("sb:skill-plan", "Do one thing", "/sb:skill-plan <idea>", "0.2.0")])


class RealSkillsTest(unittest.TestCase):
    def test_every_skill_of_sb_is_complete(self):
        self.assertEqual(skill_catalog.find_problems(ROOT), [])
        self.assertEqual(set(skill_catalog.read_skills(ROOT)),
                         {path.parent.name for path in ROOT.glob("plugins/sb/skills/*/SKILL.md")})


if __name__ == "__main__":
    unittest.main()
