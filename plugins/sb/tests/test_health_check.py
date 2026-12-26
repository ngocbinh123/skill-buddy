"""Tests for health_check.py and install.py."""
import contextlib
import io
import sys
import unittest
from unittest import mock

import support
import github_access
import health_check
import install

PYTHON = {"name": "tool", "check": [sys.executable, "-c", "print('tool 2.10.1')"]}


def settings(*dependencies, supported=("linux",)):
    return {"supported_os": list(supported), "dependencies": list(dependencies)}


class HealthCheckTest(unittest.TestCase):
    def state(self, *dependencies, system="linux", python=(3, 9)):
        return health_check.check_skill(settings(*dependencies), system, python)[0]

    def test_ready_when_everything_is_there(self):
        self.assertEqual(self.state(dict(PYTHON, min_version="2.9", help="x")), "READY")

    def test_blocked_when_version_is_too_old(self):
        self.assertEqual(self.state(dict(PYTHON, min_version="2.11", help="x")), "BLOCKED")

    def test_missing_when_pinned_version_differs(self):
        self.assertEqual(self.state(dict(PYTHON, version="3.0.0", install=["x"])), "MISSING")

    def test_blocked_when_user_must_act(self):
        absent = {"name": "tool", "check": ["no-such-program-here"], "help": "Get it"}
        state, reasons = health_check.check_skill(settings(absent), "linux", (3, 9))
        self.assertEqual(state, "BLOCKED")
        self.assertIn("Get it", reasons[0])

    def test_blocked_wins_over_missing(self):
        missing = {"name": "a", "check": ["no-such-program-here"], "version": "1.0", "install": ["x"]}
        blocked = {"name": "b", "check": ["no-such-program-here"], "help": "x"}
        self.assertEqual(self.state(missing, blocked), "BLOCKED")

    def test_blocked_on_unsupported_system_or_old_python(self):
        self.assertEqual(self.state(system="windows"), "BLOCKED")
        self.assertEqual(self.state(python=(3, 8)), "BLOCKED")

    def test_shipped_settings_are_complete(self):
        for item in health_check.load_settings()["dependencies"]:
            self.assertTrue(item["name"])
            self.assertTrue("script" in item or (item["check"] and ("help" in item) != ("install" in item)))


class GitHubAccessTest(unittest.TestCase):
    def test_each_problem_has_its_own_answer(self):
        cases = [(4, "To get started with GitHub CLI, please run:  gh auth login", github_access.NOT_LOGGED_IN),
                 (1, "gh: Bad credentials (HTTP 401)", github_access.NOT_LOGGED_IN),
                 (1, "unable to expand placeholder in path: no git remotes found", github_access.NO_REPO),
                 (1, "failed to run git: fatal: not a git repository", github_access.NO_REPO),
                 (1, "gh: Not Found (HTTP 404)", github_access.NO_REPO),
                 (1, "dial tcp: connect: connection refused", github_access.NO_ANSWER),
                 (1, "gh: Service Unavailable (HTTP 503)", github_access.NO_ANSWER)]
        for code, error, answer in cases:
            self.assertEqual(github_access.explain_failure(code, error), answer, error)

    def test_absent_program_is_named(self):
        with mock.patch.object(github_access.shutil, "which", return_value=None):
            self.assertEqual(github_access.find_problem(), github_access.NOT_INSTALLED)

    def test_health_check_shows_the_reason(self):
        item = {"name": "GitHub access", "script": "github_access.py"}
        with mock.patch.dict("os.environ", {"PATH": ""}):
            state, reasons = health_check.check_skill(settings(item), "linux", (3, 9))
        self.assertEqual(state, "BLOCKED")
        self.assertIn(github_access.NOT_INSTALLED, reasons[0])


class RulesTest(unittest.TestCase):
    def test_rules_of_every_skill_can_be_printed_everywhere(self):
        for skill in support.SKILL_FOLDER.parent.iterdir():
            rules = health_check.read_rules(skill)
            self.assertIn("# Constraints", rules, skill.name)
            self.assertTrue(rules.isascii(), skill.name)


class InstallTest(unittest.TestCase):
    def run_install(self, *dependencies):
        output = io.StringIO()
        with mock.patch.object(install, "load_settings", lambda: settings(*dependencies)), \
                contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            return install.main(), output.getvalue()

    def test_changes_nothing_when_version_is_there(self):
        item = dict(PYTHON, version="2.10.1", install=["no-such-program-here"])
        self.assertEqual(self.run_install(item), (0, "Nothing to install.\n"))

    def test_says_when_installer_program_is_absent(self):
        item = {"name": "a", "check": ["no-such-program-here"], "version": "1.0", "install": ["no-such-program-here"]}
        code, output = self.run_install(item)
        self.assertEqual(code, 1)
        self.assertIn("not found", output)


if __name__ == "__main__":
    unittest.main()
