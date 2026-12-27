"""Tests for github_cli.py. Nothing is loaded from the internet and nothing is installed on this computer."""
import contextlib
import hashlib
import io
import os
import sys
import tarfile
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

import support

sys.path.insert(0, str(support.SKILL_FOLDER.parent / "create-ticket" / "scripts"))

import github_cli  # noqa: E402

PROGRAM = b"#!/bin/sh\necho 'To get started with GitHub CLI, please run:  gh auth login' >&2\n[ \"$1\" = --version ] || exit 4\n"


def make_zip(name, content=PROGRAM):
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w") as archive:
        archive.writestr("../outside.txt", "bad")
        archive.writestr(name, content)
    return data.getvalue()


def make_tar(name, content=PROGRAM):
    data = io.BytesIO()
    with tarfile.open(fileobj=data, mode="w:gz") as archive:
        for path, text in (("../outside.txt", b"bad"), (name, content)):
            item = tarfile.TarInfo(path)
            item.size = len(text)
            archive.addfile(item, io.BytesIO(text))
    return data.getvalue()


class GitHubCliTest(unittest.TestCase):
    def setUp(self):
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.folder = Path(holder.name).resolve() / "own"
        for patch in (mock.patch.object(github_cli, "install_folder", lambda: self.folder),
                      mock.patch.dict(os.environ, {"PATH": ""})):
            patch.start()
            self.addCleanup(patch.stop)

    def prepare(self, archive, system="Linux", machine="x86_64", checksum=None):
        name = github_cli.ARCHIVES[github_cli.system_key(system, machine)][0]
        table = {github_cli.system_key(system, machine): (name, checksum or hashlib.sha256(archive).hexdigest())}
        self.download = mock.Mock(return_value=archive)
        for patch in (mock.patch.object(github_cli, "ARCHIVES", table), mock.patch.object(github_cli, "download", self.download),
                      mock.patch("platform.system", return_value=system), mock.patch("platform.machine", return_value=machine)):
            patch.start()
            self.addCleanup(patch.stop)

    def run_script(self, *arguments):
        output = io.StringIO()
        with mock.patch("sys.argv", ["github_cli.py"] + list(arguments)), contextlib.redirect_stdout(output), \
                contextlib.redirect_stderr(output):
            return github_cli.main(), output.getvalue()

    def answer(self, code, error=""):
        done = mock.Mock(returncode=code, stdout=b"{}", stderr=error.encode())
        with mock.patch.object(github_cli, "find_program", return_value="/x/gh"), mock.patch("subprocess.run", return_value=done):
            return github_cli.read_state()[0]

    def test_five_states(self):
        self.assertEqual(github_cli.read_state()[0], "absent")
        self.assertEqual(self.answer(0), "ready")
        self.assertEqual(self.answer(4), "not signed in")
        self.assertEqual(self.answer(1, "HTTP 401: Bad credentials"), "not signed in")
        self.assertEqual(self.answer(1, "none of the git remotes configured for this repository point to a known GitHub host"), "no repo")
        self.assertEqual(self.answer(1, "gh: Not Found (HTTP 404)"), "no repo")
        self.assertEqual(self.answer(1, "error connecting to api.github.com"), "no answer")

    def test_every_state_says_what_to_do(self):
        for system in ("Darwin", "Linux", "Windows"):
            with mock.patch("platform.system", return_value=system):
                self.assertIn(github_cli.HOW_TO_INSTALL[system], github_cli.read_state()[1])

    @unittest.skipIf(os.name == "nt", "The prepared program is a shell script")
    def test_install_then_sign_in_with_the_full_path_then_nothing_to_do(self):
        self.prepare(make_tar("gh_2.108.0_linux_amd64/bin/gh"))
        code, output = self.run_script("install", "--user-agreed")
        self.assertEqual(code, 0, output)
        program = self.folder / "gh"
        self.assertTrue(os.access(program, os.X_OK))
        code, output = self.run_script("state")
        self.assertEqual(code, 2)
        self.assertIn("not signed in", output)
        self.assertIn(f'"{program}" auth login', output)
        before = program.stat().st_mtime_ns
        self.assertEqual(self.run_script("install", "--user-agreed")[0], 0)
        self.assertEqual((program.stat().st_mtime_ns, self.download.call_count), (before, 1))

    def test_only_the_program_is_taken_from_the_archive(self):
        self.prepare(make_zip("gh_2.108.0_macOS_arm64/bin/gh"), "Darwin", "arm64")
        with mock.patch.object(github_cli, "runs", return_value=True):
            self.assertEqual(self.run_script("install", "--user-agreed")[0], 0)
        self.assertEqual([path.name for path in self.folder.iterdir()], ["gh"])
        self.assertFalse((self.folder.parent / "outside.txt").exists())

    def test_windows_gets_its_own_name(self):
        self.prepare(make_zip("bin/gh.exe"), "Windows", "AMD64")
        with mock.patch.object(github_cli, "runs", return_value=True):
            self.assertEqual(self.run_script("install", "--user-agreed")[0], 0)
        self.assertEqual([path.name for path in self.folder.iterdir()], ["gh.exe"])

    def test_nothing_is_installed_without_a_yes(self):
        self.prepare(make_tar("gh_2.108.0_linux_amd64/bin/gh"))
        code, output = self.run_script("install")
        self.assertEqual(code, 2)
        self.assertIn("--user-agreed", output)
        self.assertEqual((self.folder.exists(), self.download.call_count), (False, 0))

    def test_wrong_checksum_installs_nothing(self):
        self.prepare(make_tar("gh_2.108.0_linux_amd64/bin/gh"), checksum="0" * 64)
        code, output = self.run_script("install", "--user-agreed")
        self.assertEqual((code, self.folder.exists()), (2, False))
        self.assertIn("checksum", output)

    def test_program_that_does_not_run_is_removed(self):
        self.prepare(make_tar("gh_2.108.0_linux_amd64/bin/gh"))
        with mock.patch.object(github_cli, "runs", return_value=False):
            self.assertEqual(self.run_script("install", "--user-agreed")[0], 2)
        self.assertEqual(list(self.folder.iterdir()), [])

    def test_failed_download_and_unknown_computer_are_reported(self):
        self.prepare(b"")
        self.download.side_effect = OSError("no route")
        code, output = self.run_script("install", "--user-agreed")
        self.assertEqual(code, 2)
        self.assertIn("no route", output)
        with mock.patch("platform.machine", return_value="sparc"):
            self.assertIn("by hand", self.run_script("install", "--user-agreed")[1])

    def test_table_holds_six_pinned_archives(self):
        self.assertEqual(len(github_cli.ARCHIVES), 6)
        for name, checksum in github_cli.ARCHIVES.values():
            self.assertIn(github_cli.VERSION, name)
            self.assertRegex(checksum, r"^[0-9a-f]{64}$")


if __name__ == "__main__":
    unittest.main()
