"""On master, the list for Claude Code points to the last release, and the list for Cursor to a tag. The lists of a published version point to its own tag."""
import json
import unittest

from support import SKILL_FOLDER

PLUGIN = SKILL_FOLDER.parents[1]
REPO = SKILL_FOLDER.parents[3]


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def find_entry(folder):
    plugins = read_json(REPO / folder / "marketplace.json")["plugins"]
    return next(item for item in plugins if item["name"] == PLUGIN.name)


class MarketplaceTest(unittest.TestCase):
    def test_lists_point_to_a_published_version(self):
        version = read_json(PLUGIN / ".claude-plugin" / "plugin.json")["version"]
        self.assertEqual(read_json(PLUGIN / ".cursor-plugin" / "plugin.json")["version"], version)
        # Published versions do not hold .github.
        on_master = (REPO / ".github").is_dir()
        claude, cursor = (find_entry(folder)["source"] for folder in (".claude-plugin", ".cursor-plugin"))
        self.assertEqual(claude["ref"], "stable" if on_master else f"{PLUGIN.name}-v{version}")
        if on_master:
            # A branch was not tried in Cursor yet.
            self.assertRegex(cursor["ref"], rf"^{PLUGIN.name}-v\d+\.\d+\.\d+$")
        else:
            self.assertEqual(cursor, claude)

    def test_logo_is_in_the_plugin(self):
        logo = read_json(PLUGIN / ".cursor-plugin" / "plugin.json")["logo"]
        self.assertTrue((PLUGIN / logo).is_file())

    def test_users_of_the_old_name_are_led_to_the_new_one(self):
        self.assertEqual(read_json(REPO / ".claude-plugin" / "marketplace.json")["renames"], {"skill-builder": PLUGIN.name})

    def test_both_lists_point_to_the_plugin(self):
        for folder in (".claude-plugin", ".cursor-plugin"):
            self.assertEqual(REPO / find_entry(folder)["source"]["path"], PLUGIN, folder)


if __name__ == "__main__":
    unittest.main()
