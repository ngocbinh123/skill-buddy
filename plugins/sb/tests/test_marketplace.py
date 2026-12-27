"""On master, the list of every tool points to the last release. The lists of a published version point to its own tag."""
import json
import unittest

from support import SKILL_FOLDER

PLUGIN = SKILL_FOLDER.parents[1]
REPO = SKILL_FOLDER.parents[3]
LISTS = (".claude-plugin", ".cursor-plugin")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def find_entry(folder):
    plugins = read_json(REPO / folder / "marketplace.json")["plugins"]
    return next(item for item in plugins if item["name"] == PLUGIN.name)


class MarketplaceTest(unittest.TestCase):
    def test_lists_point_to_a_published_version(self):
        # Published versions do not hold .github.
        on_master = (REPO / ".github").is_dir()
        for folder in LISTS:
            version = read_json(PLUGIN / folder / "plugin.json")["version"]
            self.assertEqual(find_entry(folder)["source"]["ref"], "stable" if on_master else f"{PLUGIN.name}-v{version}", folder)

    def test_every_tool_gets_the_same_version(self):
        for folder in LISTS[1:]:
            self.assertEqual(find_entry(folder)["source"], find_entry(LISTS[0])["source"], folder)

    def test_logo_is_in_the_plugin(self):
        logo = read_json(PLUGIN / ".cursor-plugin" / "plugin.json")["logo"]
        self.assertTrue((PLUGIN / logo).is_file())

    def test_users_of_the_old_name_are_led_to_the_new_one(self):
        self.assertEqual(read_json(REPO / ".claude-plugin" / "marketplace.json")["renames"], {"skill-builder": PLUGIN.name})

    def test_all_lists_point_to_the_plugin(self):
        for folder in LISTS:
            self.assertEqual(REPO / find_entry(folder)["source"]["path"], PLUGIN, folder)


if __name__ == "__main__":
    unittest.main()
