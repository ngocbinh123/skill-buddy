"""Tests for security.py. The tools and the answers of GitHub are prepared, so nothing is loaded from the internet."""
import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import security  # noqa: E402

WORKFLOW = """on: pull_request
jobs:
  example:
    steps:
      # npm install left-out@1.0.0
      - run: npm install --global @example/tool@1.2.3 && echo done
      - run: pip install --require-hashes -r some-requirements.txt
      - run: |
          pip install \\
            "first==1.0" \\
            second
          go install example.com/tool/v2@v2.0.3
          npm install tool@latest
"""


def advisory(severity, **changes):
    item = {"type": "reviewed", "severity": severity, "html_url": "https://example.com/1", "summary": "A problem", "withdrawn_at": None,
            "vulnerabilities": [{"package": {"name": "other"}, "first_patched_version": "9.9.9"},
                                {"package": {"name": "tool"}, "first_patched_version": "1.2.4"}]}
    return dict(item, **changes)


def dependency(name="tool", version="1.0.0"):
    return security.Dependency("npm", name, version, "file:1")


class ReadTest(unittest.TestCase):
    def read(self, path, text):
        return [(item.ecosystem, item.name, item.version, item.place) for item in security.read_file(path, text)]

    def test_workflow(self):
        path = ".github/workflows/example.yml"
        self.assertEqual(self.read(path, WORKFLOW), [
            ("npm", "@example/tool", "1.2.3", f"{path}:6"), ("pip", "first", "1.0", f"{path}:9"), ("pip", "second", None, f"{path}:9"),
            ("go", "example.com/tool/v2", "2.0.3", f"{path}:12"), ("npm", "tool@latest", None, f"{path}:13")])

    def test_requirements(self):
        text = "# comment\nfirst==1.0 \\\n    --hash=sha256:0\nsecond>=2 ; python_version > '3'\n"
        self.assertEqual(self.read("requirements.txt", text),
                         [("pip", "first", "1.0", "requirements.txt:2"), ("pip", "second>=2", None, "requirements.txt:4")])

    def test_tools_that_the_skills_install(self):
        text = json.dumps({"dependencies": [{"name": "Git"}, {"install": ["npm", "install", "--global", "tool@1.2.3"]}]})
        self.assertEqual(self.read("a/dependencies.json", text), [("npm", "tool", "1.2.3", "a/dependencies.json")])
        self.assertEqual(self.read("a/github_cli.py", 'VERSION = "2.1.0"\n'), [("go", "github.com/cli/cli/v2", "2.1.0", "a/github_cli.py")])
        self.assertEqual(self.read("a/github_cli.py", ""), [("go", "github.com/cli/cli/v2", None, "a/github_cli.py")])

    def test_this_repo(self):
        repo = Path(__file__).resolve().parents[1]
        found = [item for path in repo.glob("plugins/**/github_cli.py")
                 for item in security.read_file(path.name, path.read_text(encoding="utf-8"))]
        found += security.read_file("requirements.txt", (repo / "scripts" / "security-requirements.txt").read_text(encoding="utf-8"))
        self.assertLessEqual({"github.com/cli/cli/v2", "bandit", "zizmor"}, {item.name for item in found})
        self.assertNotIn(None, [item.version for item in found])

    def test_commits(self):
        with tempfile.TemporaryDirectory() as folder:
            repo = Path(folder)

            def commit(version):
                (repo / "requirements.txt").write_text(f"tool=={version}\n", encoding="utf-8")
                for arguments in (["add", "."], ["-c", "user.name=example", "-c", "user.email=example@example.com",
                                                 "-c", "commit.gpgsign=false", "commit", "-qm", version]):
                    subprocess.run(["git", *arguments], cwd=folder, check=True)

            subprocess.run(["git", "init", "-q", folder], check=True)
            commit("1.0")
            commit("2.0")
            self.assertEqual([[item.version for item in security.read_dependencies(repo, name)] for name in ("HEAD^1", "HEAD")], [["1.0"], ["2.0"]])
            with self.assertRaises(security.SecurityError):
                security.read_dependencies(repo, "no-such-commit")


class DependenciesTest(unittest.TestCase):
    def check(self, severity=None, version="1.0.0", silent=None, **changes):
        """Check one dependency. The database does not report the self-test 'silent'."""
        def ask(item):
            for known, kind in ((security.KNOWN_UNSAFE, "reviewed"), (security.KNOWN_MALWARE, "malware")):
                if item is known:
                    return [] if item is silent else [security.read_advisory(advisory("high", type=kind), item.name)]
            return [security.read_advisory(advisory(severity, **changes), item.name)] if severity else []

        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            blocked = security.check_dependencies([dependency(version=version)], ask)
        return blocked, output.getvalue()

    def test_severity(self):
        for severity, expected in ((None, False), ("low", False), ("medium", True), ("high", True), ("critical", True), ("unknown", True)):
            self.assertEqual(self.check(severity)[0], expected, severity)

    def test_the_result_says_what_where_and_what_to_do(self):
        output = self.check("high")[1]
        for text in ("[blocks the merge] file:1: tool 1.0.0, severity high: A problem", "Use 1.2.4 or newer.", "https://example.com/1"):
            self.assertIn(text, output)
        self.assertIn("There is no repaired version", self.check("high", vulnerabilities=[])[1])

    def test_a_problem_that_was_there_before_blocks(self):
        with mock.patch.object(security, "list_tools", return_value=[]), contextlib.redirect_stdout(io.StringIO()), \
                mock.patch.object(security, "read_dependencies", return_value=[dependency()]):
            self.assertEqual(security.check(Path("."), "base", lambda _: [
                    security.read_advisory(advisory("high", type=kind), "tool") for kind in ("reviewed", "malware")]), 1)

    def test_no_exact_version_blocks(self):
        self.assertTrue(self.check(version=None)[0])

    def test_malware_blocks_at_every_severity(self):
        for severity in ("low", "medium", "high", "critical", "unknown"):
            self.assertTrue(self.check(severity, type="malware")[0], severity)

    def test_the_result_says_that_it_is_malware_and_to_remove_it(self):
        output = self.check("low", type="malware")[1]
        for text in ("[blocks the merge] file:1: tool 1.0.0, malware, severity low: A problem",
                     "Remove the package, do not only change the version.", "https://example.com/1"):
            self.assertIn(text, output)
        self.assertNotIn("or newer", output)
        self.assertNotIn("malware,", self.check("high")[1])

    def test_a_silent_database_is_a_failure(self):
        for known in (security.KNOWN_UNSAFE, security.KNOWN_MALWARE):
            with self.assertRaisesRegex(security.SecurityError, known.name):
                self.check(silent=known)

    def test_an_answer_of_the_wrong_type_is_a_failure(self):
        for kind in ("reviewed", "malware"):
            with self.assertRaises(security.SecurityError), contextlib.redirect_stdout(io.StringIO()):
                security.check_dependencies([], lambda item: [security.read_advisory(advisory("high", type=kind), item.name)])

    def test_github_is_asked_for_known_problems_and_for_malware(self):
        def answer(command, _):
            return json.dumps([advisory("low", type=kind) for kind in ("reviewed", "malware") if f"type={kind}" in command])

        with mock.patch.object(security, "run", side_effect=answer) as run:
            found = security.ask_github(Path("."))(dependency())
        self.assertEqual([item.malware for item in found], [False, True])
        for call in run.call_args_list:
            self.assertIn("affects=tool@1.0.0", call[0][0])

    def test_a_question_about_malware_that_fails_is_not_a_pass(self):
        def answer(command, _):
            if "type=malware" in command:
                raise security.SecurityError("no answer")
            return json.dumps([advisory("high")])

        output = io.StringIO()
        with mock.patch.object(security, "list_tools", return_value=[]), mock.patch.object(security, "read_dependencies", return_value=[]), \
                mock.patch.object(security, "run", side_effect=answer), contextlib.redirect_stdout(output):
            self.assertEqual(security.check(Path("."), "base", security.ask_github(Path("."))), 2)
        self.assertIn("Not checked: no answer", output.getvalue())

    def test_withdrawn_advisories_do_not_count(self):
        answer = json.dumps([advisory("high"), advisory("high", withdrawn_at="2026-01-31T10:00:00Z")])
        with mock.patch.object(security, "run", side_effect=[answer, "[]"]):
            self.assertEqual(len(security.ask_github(Path("."))(dependency())), 1)


class CheckTest(unittest.TestCase):
    def check(self, codes, dependencies=False):
        """Run all parts with the prepared exit code of each tool."""
        def run_command(command, **_):
            return mock.Mock(returncode=codes.get(command[0], 0))

        output = io.StringIO()
        with mock.patch("shutil.which", side_effect=lambda name: name if codes.get(name) != "absent" else None), \
                mock.patch("subprocess.run", side_effect=run_command), mock.patch.object(security, "read_dependencies", return_value=[]), \
                mock.patch.object(security, "check_dependencies", return_value=dependencies), contextlib.redirect_stdout(output):
            return security.check(Path("."), "base", mock.Mock()), output.getvalue()

    def test_nothing_found(self):
        code, output = self.check({})
        self.assertEqual(code, 0)
        self.assertIn("No finding blocks the merge.", output)

    def test_each_finding_blocks(self):
        for codes, dependencies, part in (({"betterleaks": 1}, False, "Secrets"), ({"bandit": 1}, False, "Python code"),
                                          ({"zizmor": 13}, False, "Workflows"), ({"zizmor": 14}, False, "Workflows"), ({}, True, "Dependencies")):
            code, output = self.check(codes, dependencies)
            self.assertEqual(code, 1, part)
            self.assertIn(f"Findings that block the merge: {part}.", output)
            self.assertEqual(output.count("What to do:"), 1, part)

    def test_a_tool_that_fails_is_never_a_pass(self):
        for codes, part in (({"betterleaks": 2}, "Secrets"), ({"bandit": 2}, "Python code"), ({"zizmor": 1}, "Workflows"), ({"bandit": "absent"}, "Python code")):
            code, output = self.check(codes)
            self.assertEqual(code, 2, part)
            self.assertIn(f"repair it: {part}.", output)

    def test_all_parts_run_after_a_finding_and_a_failure(self):
        code, output = self.check({"betterleaks": 1, "bandit": 2}, True)
        self.assertEqual(code, 1)
        self.assertIn("merge: Secrets, Dependencies.", output)
        self.assertIn("repair it: Python code.", output)


if __name__ == "__main__":
    unittest.main()
