"""Publish betas and releases into a throwaway repo and look at what users would get."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import publish  # noqa: E402

LISTS = (".claude-plugin", ".cursor-plugin")


class PublishTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.origin = Path(folder.name) / "origin.git"
        self.repo = Path(folder.name) / "repo"
        subprocess.run(["git", "init", "-q", "--bare", str(self.origin)], check=True)
        subprocess.run(["git", "init", "-q", "-b", "master", str(self.repo)], check=True)
        for name, value in (("user.name", "example"), ("user.email", "example@example.com"),
                            ("commit.gpgsign", "false"), ("tag.gpgsign", "false"), ("core.autocrlf", "false")):
            self.git("config", name, value)
        self.git("remote", "add", "origin", str(self.origin))
        for name in LISTS:
            self.write(f"{name}/marketplace.json", json.dumps(
                {"plugins": [{"name": "sb", "source": {"path": "plugins/sb", "ref": "stable"}}]}))
            self.write(f"plugins/sb/{name}/plugin.json", json.dumps({"name": "sb", "version": "0.2.2"}))
        self.write("plugins/sb/code.txt", "old")
        self.commit("[#1] add sb")
        self.git("tag", "sb-v0.2.2")
        self.git("tag", "other-v9.9.9")
        self.git("push", "-q", "origin", "master", "master:stable", "--tags")
        self.checked = []
        self.pages = {"sb-v0.2.2": ("", False)}

    def git(self, *arguments):
        done = subprocess.run(["git", *arguments], cwd=str(self.repo), stdout=subprocess.PIPE, check=True)
        return done.stdout.decode("utf-8").strip()

    def write(self, name, text):
        path = self.repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def commit(self, message):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)

    def merge(self, message, name="plugins/sb/code.txt", text=None):
        self.write(name, text or message)
        self.commit(message)
        self.git("push", "-q", "origin", "master")

    def check(self, folder):
        self.checked.append((folder / "plugins/sb/code.txt").read_text(encoding="utf-8"))

    def red_check(self, folder):
        raise publish.PublishError("a test failed")

    def add_page(self, tag, notes, beta):
        self.pages.setdefault(tag, (notes, beta))

    def beta(self, check=None):
        return publish.publish_beta(self.repo, check or self.check, self.add_page)

    def release(self, part, check=None, started=None):
        return publish.publish_release(self.repo, part, check or self.check, self.add_page, started)

    def show(self, reference, name):
        return self.git("show", f"{reference}:{name}")

    def on_origin(self):
        return self.git("ls-remote", "origin")

    def test_only_documents_changed(self):
        self.merge("[#2] explain it", "docs/guide.md")
        before = self.on_origin()
        self.assertIsNone(self.beta())
        self.assertEqual(self.on_origin(), before)
        self.assertEqual(list(self.pages), ["sb-v0.2.2"])

    def test_betas_count_up(self):
        self.merge("[#2] one")
        self.assertEqual(self.beta(), "sb-v0.2.3-beta.1")
        self.assertIsNone(self.beta())
        self.merge("[#3] two")
        self.assertEqual(self.beta(), "sb-v0.2.3-beta.2")
        self.assertEqual(self.git("rev-parse", "origin/beta"), self.git("rev-parse", "sb-v0.2.3-beta.2"))
        self.assertEqual(self.git("rev-parse", "origin/beta^"), self.git("rev-parse", "sb-v0.2.3-beta.1"))

    def test_ten_comes_after_nine(self):
        for number in range(1, 12):
            self.merge(f"[#2] change {number}")
            self.assertEqual(self.beta(), f"sb-v0.2.3-beta.{number}")

    def test_the_number_is_set_everywhere(self):
        self.merge("[#2] one")
        tag = self.beta()
        for name in LISTS:
            self.assertEqual(json.loads(self.show(tag, f"plugins/sb/{name}/plugin.json"))["version"], "0.2.3-beta.1")
            entry = json.loads(self.show(tag, f"{name}/marketplace.json"))["plugins"][0]
            self.assertEqual(entry["source"]["ref"], tag)

    def test_a_beta_changes_neither_stable_nor_master(self):
        self.merge("[#2] one")
        self.git("fetch", "-q", "origin")
        before = self.git("rev-parse", "origin/stable", "origin/master")
        self.beta()
        self.git("fetch", "-q", "origin")
        self.assertEqual(self.git("rev-parse", "origin/stable", "origin/master"), before)

    def test_release_takes_the_last_beta_and_not_newer_code(self):
        self.merge("[#2] tried")
        self.beta()
        self.merge("[#3] not tried")
        self.assertEqual(self.release("patch"), "sb-v0.2.3")
        self.assertEqual(self.show("origin/stable", "plugins/sb/code.txt"), "[#2] tried")
        self.assertEqual(self.git("rev-parse", "origin/stable"), self.git("rev-parse", "sb-v0.2.3"))
        self.assertEqual(self.git("rev-parse", "origin/stable^"), self.git("rev-parse", "sb-v0.2.2"))
        self.assertEqual(self.beta(), "sb-v0.2.4-beta.1")

    def test_patch_minor_and_major(self):
        for part, tag in (("minor", "sb-v0.3.0"), ("patch", "sb-v0.3.1"), ("major", "sb-v1.0.0")):
            self.merge(f"[#2] before {part}")
            self.beta()
            self.assertEqual(self.release(part), tag)

    def test_no_release_without_a_new_beta(self):
        with self.assertRaisesRegex(publish.PublishError, "no new beta"):
            self.release("patch")
        self.merge("[#2] one")
        self.beta()
        self.release("minor")
        with self.assertRaisesRegex(publish.PublishError, "no new beta"):
            self.release("patch")

    def test_a_red_test_publishes_nothing(self):
        self.merge("[#2] one")
        before = self.on_origin()
        with self.assertRaises(publish.PublishError):
            self.beta(self.red_check)
        self.assertEqual(self.on_origin(), before)
        self.beta()
        before, pages = self.on_origin(), dict(self.pages)
        with self.assertRaises(publish.PublishError):
            self.release("patch", self.red_check)
        self.assertEqual(self.on_origin(), before)
        self.assertEqual(self.pages, pages)
        self.assertEqual(self.release("patch"), "sb-v0.2.3")

    def test_the_checked_files_are_the_published_ones(self):
        self.merge("[#2] one")
        self.beta()
        self.merge("[#3] two")
        self.release("patch")
        self.assertEqual(self.checked, ["[#2] one", "[#2] one"])

    def test_no_workflow_is_published(self):
        self.merge("[#2] one", text="new")
        self.merge("[#2] add a workflow", ".github/workflows/beta.yml")
        self.beta()
        self.release("patch")
        for branch in ("origin/beta", "origin/stable"):
            self.assertNotIn(".github", self.git("ls-tree", "--name-only", branch).split())

    def test_notes_list_the_changes_of_the_plugin(self):
        self.merge("[#2] one")
        self.beta()
        self.merge("[#3] only a guide", "docs/guide.md")
        self.merge("[#4] two")
        self.beta()
        self.release("patch")
        self.assertEqual(self.pages["sb-v0.2.3-beta.1"], ("- [#2] one", True))
        self.assertEqual(self.pages["sb-v0.2.3-beta.2"], ("- [#4] two", True))
        self.assertEqual(self.pages["sb-v0.2.3"], ("- [#4] two\n- [#2] one", False))

    def remove_skill(self, name):
        self.git("rm", "-q", "-r", f"plugins/sb/skills/{name}")
        self.merge(f"[#3] remove {name}")

    def test_a_new_skill_is_named_in_its_first_beta_and_in_the_next_release(self):
        self.add_skill("design")
        self.beta()
        self.merge("[#4] two")
        self.beta()
        self.release("patch")
        self.merge("[#5] three")
        self.beta()
        self.assertEqual(self.pages["sb-v0.2.3-beta.1"][0], "- [#2] design\n\n## New skills\n\n- sb:design")
        self.assertEqual(self.pages["sb-v0.2.3-beta.2"][0], "- [#4] two")
        self.assertEqual(self.pages["sb-v0.2.3"][0], "- [#4] two\n- [#2] design\n\n## New skills\n\n- sb:design")
        self.assertEqual(self.pages["sb-v0.2.4-beta.1"][0], "- [#5] three")

    def test_a_removed_skill_is_named_in_the_first_beta_without_it_and_in_the_next_release(self):
        self.add_skill("design")
        self.beta()
        self.release("patch")
        self.remove_skill("design")
        self.beta()
        self.merge("[#4] two")
        self.beta()
        self.release("patch")
        self.assertEqual(self.pages["sb-v0.2.4-beta.1"][0], "- [#3] remove design\n\n## Removed skills\n\n- sb:design")
        self.assertEqual(self.pages["sb-v0.2.4-beta.2"][0], "- [#4] two")
        self.assertEqual(self.pages["sb-v0.2.4"][0], "- [#4] two\n- [#3] remove design\n\n## Removed skills\n\n- sb:design")

    def test_a_skill_that_came_and_went_between_two_releases_is_only_in_the_betas(self):
        self.add_skill("design")
        self.beta()
        self.remove_skill("design")
        self.beta()
        self.release("patch")
        self.assertIn("## New skills\n\n- sb:design", self.pages["sb-v0.2.3-beta.1"][0])
        self.assertIn("## Removed skills\n\n- sb:design", self.pages["sb-v0.2.3-beta.2"][0])
        self.assertEqual(self.pages["sb-v0.2.3"][0], "- [#3] remove design\n- [#2] design")

    def test_a_skill_with_a_new_name_is_one_new_and_one_removed_skill(self):
        self.add_skill("old")
        self.beta()
        self.git("rm", "-q", "-r", "plugins/sb/skills/old")
        self.add_skill("new")
        self.beta()
        self.assertEqual(self.pages["sb-v0.2.3-beta.2"][0],
                         "- [#2] new\n\n## New skills\n\n- sb:new\n\n## Removed skills\n\n- sb:old")

    def test_a_file_name_with_an_accent_does_not_stop_a_beta(self):
        self.write("plugins/sb/skills/design/caf\u00e9.md", "text")
        self.add_skill("design")
        self.beta()
        self.assertEqual(self.pages["sb-v0.2.3-beta.1"][0], "- [#2] design\n\n## New skills\n\n- sb:design")

    def test_a_file_name_that_is_not_utf_8_does_not_stop_the_notes(self):
        self.add_skill("design")
        # Not every computer can store such a file, so it goes directly into Git.
        entry = f"100644 {self.git('rev-parse', 'HEAD:plugins/sb/code.txt')}\tplugins/sb/skills/design/caf".encode() + b"\xe9.md\n"
        subprocess.run(["git", "update-index", "--index-info"], cwd=str(self.repo), input=entry, check=True)
        self.git("commit", "-q", "-m", "[#2] add a file")
        self.git("tag", "sb-v0.2.3-beta.1")
        self.assertEqual(publish.read_skill_names(self.repo, publish.Version((0, 2, 3), 1)), {"design"})

    def test_a_changed_skill_is_not_named(self):
        self.add_skill("design")
        self.beta()
        self.add_skill("design", "Do it better")
        self.beta()
        self.assertEqual(self.pages["sb-v0.2.3-beta.2"][0], "- [#2] design")

    def test_a_missing_page_is_added_by_the_next_run(self):
        self.merge("[#2] one")
        self.beta()
        page = self.pages.pop("sb-v0.2.3-beta.1")
        self.assertIsNone(self.beta())
        self.assertEqual(self.pages["sb-v0.2.3-beta.1"], page)
        self.release("patch")
        page = self.pages.pop("sb-v0.2.3")
        with self.assertRaises(publish.PublishError):
            self.release("patch")
        self.assertEqual(self.pages["sb-v0.2.3"], page)

    def test_a_missing_page_of_an_older_version_is_added(self):
        self.merge("[#2] one")
        self.beta()
        page = self.pages.pop("sb-v0.2.3-beta.1")
        self.merge("[#3] two")
        self.beta()
        self.assertEqual(self.pages["sb-v0.2.3-beta.1"], page)

    def test_a_beta_that_came_after_the_start_is_not_released(self):
        self.merge("[#2] one")
        self.beta()
        published = int(self.git("log", "-1", "--format=%ct", "sb-v0.2.3-beta.1"))
        before = self.on_origin()
        with self.assertRaisesRegex(publish.PublishError, "Try it"):
            self.release("patch", started=published - 1)
        self.assertEqual(self.on_origin(), before)
        self.assertEqual(self.release("patch", started=published), "sb-v0.2.3")

    CATALOG = "docs/skill-catalog.md"

    def add_skill(self, name, introduction="Do one thing"):
        self.write(f"docs/specs/{name}/spec.md", "## Use cases\n")
        self.merge(f"[#2] {name}", f"plugins/sb/skills/{name}/SKILL.md",
                   f"---\nname: {name}\nargument-hint: '<idea>'\ndescription: '{introduction}. More.'\n---\n")

    def row(self, name, since, introduction="Do one thing"):
        return f"| [`sb:{name}`](specs/{name}/spec.md#use-cases) | {introduction} | `/sb:{name} <idea>` | {since} |"

    def rows(self, reference):
        return [line for line in self.show(reference, self.CATALOG).splitlines() if line.startswith("| [")]

    def test_the_first_catalog_reads_since_from_the_tags(self):
        self.add_skill("old")
        self.git("tag", "sb-v0.2.3-beta.1")
        self.git("tag", "sb-v0.2.3")
        self.add_skill("new")
        self.assertEqual(self.beta(), "sb-v0.2.4-beta.1")
        self.assertEqual(self.rows("origin/beta"), [self.row("new", "0.2.4-beta.1"), self.row("old", "0.2.3-beta.1")])

    def test_the_catalog_follows_the_skills_and_reaches_stable_with_the_release(self):
        self.add_skill("one")
        self.beta()
        self.add_skill("two")
        self.beta()
        expected = [self.row("two", "0.2.3-beta.2"), self.row("one", "0.2.3-beta.1")]
        self.assertEqual(self.rows("origin/beta"), expected)
        self.release("patch")
        self.assertEqual(self.show("origin/stable", self.CATALOG), self.show("origin/beta", self.CATALOG))
        self.add_skill("one", "Do it better")
        self.beta()
        self.assertEqual(self.rows("origin/beta"), [expected[0], self.row("one", "0.2.3-beta.1", "Do it better")])
        self.git("rm", "-q", "-r", "plugins/sb/skills/two")
        self.merge("[#3] remove two")
        self.beta()
        self.assertEqual(self.rows("origin/beta"), [self.row("one", "0.2.3-beta.1", "Do it better")])
        self.assertEqual(self.rows("origin/stable"), expected)

    def test_the_catalog_is_not_on_master(self):
        self.add_skill("one")
        self.beta()
        self.assertNotIn(self.CATALOG, self.git("ls-tree", "-r", "--name-only", "origin/master").splitlines())
        self.assertFalse((self.repo / self.CATALOG).exists())

    def test_an_incomplete_skill_is_not_published(self):
        self.merge("[#2] one", "plugins/sb/skills/one/SKILL.md", "# one\n")
        before = self.on_origin()
        with self.assertRaisesRegex(publish.PublishError, "one"):
            self.beta()
        self.assertEqual(self.on_origin(), before)

    def test_the_check_names_an_incomplete_skill(self):
        self.write("plugins/sb/skills/one/SKILL.md", "# one\n")
        with self.assertRaisesRegex(publish.PublishError, "one: .*description"):
            publish.check_files(self.repo)

    def test_the_time_of_github_is_read(self):
        self.assertEqual(publish.read_time("1970-01-02T00:00:01Z"), 86401)

    def test_the_open_files_are_not_touched(self):
        self.merge("[#2] one")
        self.beta()
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.assertEqual(json.loads((self.repo / "plugins/sb/.claude-plugin/plugin.json").read_text())["version"], "0.2.2")


if __name__ == "__main__":
    unittest.main()
