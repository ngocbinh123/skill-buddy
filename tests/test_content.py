"""Tests for content.py. All names, numbers and addresses are made up. Nothing is loaded from the internet."""
import contextlib
import io
import json
import re
import struct
import subprocess
import sys
import tempfile
import time
import unicodedata
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))

import content  # noqa: E402
import security  # noqa: E402

ORIGIN = "- **Origin:** Written for this project. Copy check: nothing found."
MODULES = frozenset({"json", "os", "sys"})
OUR_LICENSE = "MIT License\n\nCopyright (c) 2026 example\n"  # content: ignore[COPY-1] a made-up license

LONG_CARD = next(text for text in (f"9704 1234 5678 9012 34{digit}" for digit in range(10)) if content.fits_card(text.replace(" ", "")))
# Rule, and a line that breaks it. Each line is made up.
FOUND = [
    ("PRIV-1", "Ask hoa@cong-ty-abc.vn"),  # content: ignore[PRIV-1] made up
    ("PRIV-1", "https://example.com/?mail=hoa@cong-ty-abc.vn"),  # content: ignore[PRIV-1] made up
    ("PRIV-2", "Call 0912 345 678"),  # content: ignore[PRIV-2] made up
    ("PRIV-2", "Call 0912345678 now"),  # content: ignore[PRIV-2] made up
    ("PRIV-2", "Call +84 (0)28 3812 3456"),  # content: ignore[PRIV-2] made up
    ("PRIV-2", "Hotline 1900 1234"),  # content: ignore[PRIV-2] made up
    ("PRIV-2", "Call +1 415 555 2671"),  # content: ignore[PRIV-2] made up
    ("PRIV-3", "id: 001200000123"),  # content: ignore[PRIV-3] made up
    ("PRIV-3", "CMND 012345678"),  # content: ignore[PRIV-3] made up
    ("PRIV-3", "Hộ chiếu C1234567"),  # content: ignore[PRIV-3] made up
    ("PRIV-4", "MST 9900000129"),  # content: ignore[PRIV-4] made up
    ("PRIV-4", "MST 9900000129-001"),  # content: ignore[PRIV-4] made up
    ("PRIV-5", "4111 1111 1111 1111"),  # content: ignore[PRIV-5] a number for tests
    ("PRIV-5", "STK 0123456789012"),  # content: ignore[PRIV-5] made up
    ("PRIV-5", "GB82 WEST 1234 5698 7654 32"),  # content: ignore[PRIV-5] a number for tests
    ("PRIV-6", "ngày sinh: 01/02/1990"),  # content: ignore[PRIV-6] made up
    ("PRIV-6", "Date of birth 1990-02-01"),  # content: ignore[PRIV-6] made up
    ("PRIV-7", "Số 12 đường Hoa Hồng, phường 3"),  # content: ignore[PRIV-7] made up
    ("PRIV-7", "12 Rose Street, Ward 3, District 5"),  # content: ignore[PRIV-7] made up
    ("PRIV-8", "Nguyễn Thị Hoa agrees"),  # content: ignore[PRIV-8] made up
    ("PRIV-8", "Tran Van Binh agrees"),  # content: ignore[PRIV-8] made up
    ("PRIV-9", "Car 51A-123.45"),  # content: ignore[PRIV-9] made up
    ("HOST-1", "/Users/hoa/shop"),  # content: ignore[HOST-1] made up
    ("HOST-1", r"C:\Users\hoa\shop"),  # content: ignore[HOST-1] made up
    ("HOST-2", "on Hoas-MacBook-Pro"),  # content: ignore[HOST-2] made up
    ("HOST-2", "on DESKTOP-A1B2C3D"),  # content: ignore[HOST-2] made up
    ("HOST-3", "ssh 10.20.30.40"),  # content: ignore[HOST-3] made up
    ("HOST-4", "http://wiki.shop.internal/x"),  # content: ignore[HOST-4] made up
    ("HOST-5", "https://team-a.atlassian.net/browse/X"),  # content: ignore[HOST-5] made up
    ("HOST-5", "https://docs.google.com/document/d/abc"),  # content: ignore[HOST-5] made up
    ("HOST-6", "Fix SHOP-1234"),  # content: ignore[HOST-6] made up
    ("COPY-1", "# Copyright (c) 2021 Example Person"),  # content: ignore[COPY-1] made up
    ("COPY-1", "SPDX-License-Identifier: GPL-3.0-only"),  # content: ignore[COPY-1] made up
    ("COPY-1", "Licensed under the Apache License"),  # content: ignore[COPY-1] made up
    ("COPY-2", "# Adapted from their helper"),  # content: ignore[COPY-2] made up
    ("COPY-2", "This was copied from a blog"),  # content: ignore[COPY-2] made up
    ("PRIV-2", "Call (028) 3812 3456"),  # content: ignore[PRIV-2] made up
    ("PRIV-3", "001 200 000 123"),  # content: ignore[PRIV-3] made up
    ("PRIV-5", "4111 1111 1111 1111 12/28"),  # content: ignore[PRIV-5] a number for tests
    ("PRIV-5", "1 4111-1111-1111-1111 123"),  # content: ignore[PRIV-5] a number for tests
    ("PRIV-5", "GB82 WEST 1234 5698 7654 32 BIC X"),  # content: ignore[PRIV-5] a number for tests
    ("PRIV-2", "Call (0912) 345 678"),  # content: ignore[PRIV-2] made up
    ("PRIV-5", "2026 4111 1111-1111 1111"),  # content: ignore[PRIV-5] a number for tests
    ("PRIV-5", LONG_CARD),
    ("PRIV-8", "NGUYỄN Thị Hoa"),  # content: ignore[PRIV-8] made up
    ("HOST-6", "feature/1-SHOP-1234"),  # content: ignore[HOST-6] made up
    ("HOST-6", "fix_SHOP-1234"),  # content: ignore[HOST-6] made up
    ("PRIV-8", "NGUYỄN THỊ HOA"),  # content: ignore[PRIV-8] made up
    ("PRIV-8", unicodedata.normalize("NFD", "Nguyễn Thị Hoa")),  # content: ignore[PRIV-8] made up
    ("HOST-1", r"c:\users\hoa\shop"),  # content: ignore[HOST-1] made up
    ("HOST-3", "Use ssh 10.20.30.40."),  # content: ignore[HOST-3] made up
    ("HOST-6", "feature/SHOP-1234-fix-login"),  # content: ignore[HOST-6] made up
    ("HOST-6", "https://example.com/browse/SHOP-1234"),  # content: ignore[HOST-6] made up
    ("COPY-1", "Copyright Example Person 2021"),  # content: ignore[COPY-1] made up
    ("COPY-1", "Licensed under MIT"),  # content: ignore[COPY-1] made up
    ("COPY-3", "a\u200bb"),
    ("COPY-3", "a\u202eb"),
]
NOT_FOUND = [
    "a@example.com, b@shop.example, 1+owner@users.noreply.github.com", "Order 1234567890", "at 1735300000", "2026-12-27T10:00:00Z",
    "192.0.2.10 and 127.0.0.1", "version 1.2.3", "sha256:0123456789012345678901234567890", "4cbc7dc1234567890", "Nguyễn Văn A and Project A", "NGUYỄN VĂN A", "CC-BY-SA-4.0",
    "The district of a city", "UTF-8, SHA-256, ISO-8601, CODE-1, PRIV-1, AB-1", "/home/user/repo and /Users/alex/project",
    "The tokens are taken from the output", "This project uses the MIT license", "a class derived from the base",
    "Claude Code (https://code.claude.com/docs)", "npm install --global @anthropic-ai/claude-code@2.1.358",
]


def rules(text, names=()):
    return {rule for rule in content.read_line(text, content.read_names("\n".join(names)))}


class PatternTest(unittest.TestCase):
    def test_found(self):
        for rule, text in FOUND:
            self.assertIn(rule, rules(text), text)

    def test_not_found(self):
        for text in NOT_FOUND:
            self.assertEqual(rules(text), set(), text)

    def test_a_very_long_line(self):
        start = time.monotonic()
        self.assertEqual(rules("a" * 200000), set())
        self.assertEqual(rules("-a" * 100000 + " 0912 345 678"), {"PRIV-2"})  # content: ignore[PRIV-2] made up
        self.assertLess(time.monotonic() - start, 20)

    def test_every_rule_of_a_line_says_what_to_do(self):
        for rule in {rule for rule, _ in FOUND} | {"NAME-1", "FILE-1", "FILE-2", "LIB-1", "LIB-2", "LIB-3", "LIB-4", "COPY-4", "COPY-5"}:
            self.assertIn(rule, content.RULES)


class NamesTest(unittest.TestCase):
    def test_every_spelling_of_a_name(self):
        for text in ("the Purple Otter app", "purple-otter", "purple_otter", "PurpleOtterClient", "purpleotter", "PURPLE OTTER", "Purple%20Otter", "Purple&nbsp;Otter",
                     "XPurpleOtter"):
            self.assertEqual(rules(text, ["Purple Otter"]), {"NAME-1"}, text)
        for text in ("a purple boat, an otter", "purple", "otters purple"):
            self.assertEqual(rules(text, ["Purple Otter"]), set(), text)

    def test_only_whole_words(self):
        self.assertEqual(rules("honeymoon and moonlight", ["Moon"]), set())
        self.assertEqual(rules("the moon", ["Moon"]), {"NAME-1"})

    def test_other_ways_to_write_an_accent(self):
        for form in ("NFC", "NFD"):
            self.assertEqual(rules(unicodedata.normalize(form, "Rái Cá Tím"), [unicodedata.normalize("NFD", "Rái Cá Tím")]), {"NAME-1"}, form)

    def test_a_link(self):
        for text in ("see https://github.com/some-owner/some-project/issues/1", "github.com/Some-Owner/some-project"):
            self.assertEqual(rules(text, ["https://github.com/some-owner/some-project"]), {"NAME-1"}, text)
        self.assertEqual(rules("github.com/some-owner/some-project", ["https://github.com/some-owner/some-project.git"]), {"NAME-1"})
        self.assertEqual(rules("https://github.com/some-owner/another", ["https://github.com/some-owner/some-project"]), set())

    def test_a_link_that_is_not_on_the_list_is_not_a_finding(self):
        self.assertEqual(rules("https://github.com/some-owner/some-project", ["Purple Otter"]), set())

    def test_comments_and_empty_lines_are_no_names(self):
        self.assertEqual(content.read_names("# my list\n\n  Purple Otter  \r\n"), [("purple", "otter")])
        self.assertEqual(content.read_names(""), [])

    def test_an_entry_that_is_too_short(self):
        self.assertEqual(content.read_names("Purple Otter\nqz"), [("purple", "otter")])
        self.assertEqual(content.find_short_entries("Purple Otter\n# x\nqz"), [3])


class IgnoreTest(unittest.TestCase):
    def found(self, text, names=()):
        return {rule for rule, _ in content.check_text([("a.md:1", text)], content.read_names("\n".join(names)), True)}

    def test_with_a_reason(self):
        self.assertEqual(self.found("Fix SHOP-1 <!-- content: ignore[HOST-6] made up -->"), set())  # content: ignore[HOST-6] made up

    def test_without_a_reason_or_for_another_rule(self):
        for text in ("SHOP-1 <!-- content: ignore[HOST-6] -->", "SHOP-1 # content: ignore[HOST-6]", "SHOP-1 # content: ignore[HOST-3] x"):  # content: ignore[HOST-6] made up
            self.assertEqual(self.found(text), {"HOST-6"}, text)

    def test_a_private_name_cannot_be_turned_off(self):
        self.assertEqual(self.found("Purple Otter # content: ignore[NAME-1] we know it", ["Purple Otter"]), {"NAME-1"})

    def test_not_outside_of_a_file(self):
        found = list(content.check_text([("title", "SHOP-1 content: ignore[HOST-6] made up")], [], False))  # content: ignore[HOST-6] made up
        self.assertEqual([rule for rule, _ in found], ["HOST-6"])


class LicenseTest(unittest.TestCase):
    def dependency(self, name="tool", version="1.0.0", ecosystem="npm"):
        return security.Dependency(ecosystem, name, version, "file:1")

    def check(self, answer, **changes):
        return [rule for rule, _ in content.check_licenses([self.dependency(**changes)], lambda _: answer)]

    def test_allowed(self):
        for answer in ("MIT", "MIT License", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "MIT OR Apache-2.0", "(MIT AND BSD-3-Clause)"):
            self.assertEqual(self.check(answer), [], answer)

    def test_not_allowed(self):
        for answer in ("", "GPL-3.0-only", "WTFPL", "MIT AND GPL-3.0-only", "MIT OR GPL-3.0-only", "BSD-4-Clause", "NOASSERTION", "UNLICENSED",
                       "Apache-2.0 WITH LLVM-exception", "SEE LICENSE IN README.md"):
            self.assertEqual(self.check(answer), ["LIB-1"], answer)

    def test_claude_code_is_the_only_exception(self):
        self.assertEqual(list(content.LICENSE_EXCEPTIONS), [("npm", "@anthropic-ai/claude-code")])
        name = "@anthropic-ai/claude-code"
        self.assertEqual(self.check("SEE LICENSE IN README.md", name=name), [])
        self.assertEqual(self.check("Another license", name=name), ["LIB-1"])
        self.assertEqual(self.check("SEE LICENSE IN README.md", name=name, ecosystem="pip"), ["LIB-1"])

    def test_no_exact_version(self):
        self.assertEqual(self.check("MIT", version=None), ["LIB-1"])

    def ask(self, answer, **changes):
        with mock.patch.object(security, "run", return_value=json.dumps(answer)) as run:
            return content.ask_license(REPO)(self.dependency(**changes)), run.call_args[0][0]

    def test_npm(self):
        found, command = self.ask({"license": "MIT"}, name="@example/tool")
        self.assertEqual((found, command[-1]), ("MIT", "https://registry.npmjs.org/@example%2Ftool/1.0.0"))
        self.assertEqual(self.ask({"license": {"type": "MIT"}})[0], "MIT")
        self.assertEqual(self.ask({})[0], "")

    def test_pypi_has_three_places(self):
        classifier = ["License :: OSI Approved :: MIT License", "Topic :: Example"]
        for info, expected in (({"license_expression": "Apache-2.0", "license": "x"}, "Apache-2.0"), ({"license": "MIT", "classifiers": []}, "MIT"),
                               ({"license": "", "classifiers": classifier}, "MIT License"), ({}, "")):
            found, command = self.ask({"info": info}, ecosystem="pip")
            self.assertEqual(found, expected)
        self.assertEqual(command[-1], "https://pypi.org/pypi/tool/1.0.0/json")

    def test_github(self):
        answer = {"license": {"spdx_id": "MIT"}}
        found, command = self.ask(answer, ecosystem="go", name="github.com/example/tool/v2")
        self.assertEqual((found, command[-1]), ("MIT", "repos/example/tool/license?ref=v1.0.0"))
        self.assertEqual(self.ask(answer, ecosystem="action", name="example/tool", version="abc")[1][-1], "repos/example/tool/license?ref=abc")
        self.assertEqual(content.ask_license(REPO)(self.dependency(ecosystem="go", name="example.com/tool")), "")

    def test_actions(self):
        text = "steps:\n  # uses: example/no@1\n  - uses: example/tool/part@abc # v1\n  - uses: ./own\n  - uses: 'example/other@def'\n"
        self.assertEqual([(item.ecosystem, item.name, item.version, item.place) for item in content.read_actions("w.yml", text)],
                         [("action", "example/tool", "abc", "w.yml:3"), ("action", "example/other", "def", "w.yml:5")])


class FileTest(unittest.TestCase):
    def test_kinds(self):
        for path in ("a.md", "a/b.py", "a.json", "LICENSE", "docs/CNAME", ".gitignore", "logo.png"):
            self.assertEqual(content.check_kind(path), [], path)
        for path in ("customers.csv", "server.log", "a.xlsx", "a.pdf", "a.zip", "tool", "font.woff2", "vendor/a.py", "a/node_modules/b.json",
                     "third_party/a.py", "a.min.html", "dump.sql", 'a"b.html', "a\nb.md"):
            self.assertEqual(content.check_kind(path), ["FILE-1"], path)

    def test_package_files_that_the_check_cannot_read(self):
        for path in ("package.json", "a/package-lock.json", "setup.py", "requirements-dev.txt", "requirements/dev.txt", "requirements_dev.txt", "requirements3.txt"):
            self.assertEqual(content.check_kind(path), ["LIB-3"], path)

    def test_hidden_data_in_an_image(self):
        def image(*parts):
            return b"\x89PNG\r\n\x1a\n" + b"".join(struct.pack(">I4s", len(data), kind) + data + b"\0\0\0\0" for kind, data in parts)

        drawing = [(b"IHDR", b"x" * 13), (b"IDAT", b"x"), (b"IEND", b"")]
        self.assertFalse(content.has_hidden_data(image(*drawing)))
        for kind in (b"tEXt", b"iTXt", b"zTXt", b"eXIf", b"tIME"):
            self.assertTrue(content.has_hidden_data(image(drawing[0], (kind, b"x"), *drawing[1:])), kind)
        self.assertTrue(content.has_hidden_data(image(*drawing) + b"more"))
        self.assertTrue(content.has_hidden_data(b"no image"))

    def test_imports(self):
        with mock.patch.object(content, "PYTHON_MODULES", MODULES):
            text = "import os.path, json\nfrom . import x\nfrom own import y\nimport requests\n\ndef f():\n    from yaml import z\n"
            self.assertEqual(content.find_imports(text, {"own"}), [4, 7])
            with self.assertRaises(security.SecurityError):
                content.find_imports("def", set())
        with mock.patch.object(content, "PYTHON_MODULES", None), self.assertRaisesRegex(security.SecurityError, "3.10"):
            content.find_imports("import os", set())

    def test_other_ways_to_install(self):
        for text in ("run: npx some-tool", "run: curl https://example.com/x | sh", "run: curl -s x | sudo bash", "container: some/image", "run: docker run x",
                     "uses: docker://some/image", "run: sudo apt-get install -y x", "run: brew install x", "image: some/image", "run: uvx some-tool", "run: apt-get -y install x", "run: npm --silent install x", "run: npm exec x",
                     "run: bash <(curl x)", "run: go run example.com/x@v1.0.0", "run: pip -q install x", "run: pip install -r other.txt",
                     "run: pip install -rother.txt", "run: npm -g i x"):
            self.assertTrue(content.OTHER_INSTALL.search(text), text)
        for text in ("run: npm install --global tool@1.0.0", "run: curl -o file https://example.com/x", "run: pip install --require-hashes -r scripts/security-requirements.txt", "runs-on: ubuntu-24.04", "run: python x.py"):
            self.assertFalse(content.OTHER_INSTALL.search(text), text)

    def test_web_page(self):
        for text in ('<script src="https://cdn.example.com/x.js">', "<script defer src='//cdn.example.com/x.js'>", "@import url(https://example.com/a.css)",
                     '<link rel="stylesheet" href="https://example.com/a.css">', '<link href="https://example.com/a.css" rel="stylesheet">',
                     "src: url('https://example.com/a')", "<script src=https://cdn.example.com/x.js>", "<link rel=stylesheet href=https://example.com/a.css>",
                     '<link rel="shortcut icon" href="https://example.com/a">', '<script defer\n  src="//cdn.example.com/x.js">', '<iframe src="https://example.com">'):
            self.assertTrue(content.LOADED.search(text), text)
        for text in ('<a href="https://example.com">', '<script src="own.js">', '<link rel="canonical" href="https://example.com">', "url(#shape)"):
            self.assertFalse(content.LOADED.search(text), text)


class CopiedCodeTest(unittest.TestCase):
    SOURCE = ("def collect(items, limit):\n    result = {}\n    for number, item in enumerate(items):\n        if item is None or number > limit:\n"
              "            continue\n        key = item.name.lower().strip()\n        result[key] = [item.size + number * 2, item.size - 1]\n"
              "    return sorted(result.items(), key=lambda pair: (pair[1], pair[0]), reverse=True)\n")

    def test_a_copy_with_other_names_is_found(self):
        known = set(content.read_code(self.SOURCE))
        copy = self.SOURCE
        for old, new in (("collect", "gather"), ("items", "things"), ("result", "found"), ("item", "thing"), ("number", "index"), ("key", "word")):
            copy = re.sub(rf"\b{old}\b", new, copy)
        code = content.read_code("import os\n\n\n" + copy)
        self.assertEqual(min(code[part] for part in code.keys() & known), 4)

    def test_other_code_is_not(self):
        known = set(content.read_code(self.SOURCE))
        other = Path(security.__file__).read_text(encoding="utf-8")
        self.assertFalse(content.read_code(other).keys() & known)

    def test_a_copy_from_a_part_of_python(self):
        text = (Path(json.__file__).parent / "decoder.py").read_text(encoding="utf-8")
        self.assertTrue(content.read_code(text).keys() & content.read_library())

    def test_a_long_list_is_no_copy(self):
        self.assertFalse(content.read_code("NAMES = [" + '"a", ' * 60 + "]\n"))


class DescriptionTest(unittest.TestCase):
    def test_origin(self):
        self.assertTrue(content.has_origin(f"## Notes\n\n{ORIGIN}\n"))
        self.assertTrue(content.has_origin("- **Origin:** Written for this project.\r\n  Copy check: two parts written again.\r\n".replace("\r\n  ", " ")))
        for text in ("", None, "- **Origin:**", "- **Origin:** Written for this project.", "- **Origin:** <where from>. Copy check: <result>",
                     "- **Origin:** Copy check:", "Origin is fine"):
            self.assertFalse(content.has_origin(text), text)

    def test_the_line_in_the_rules_passes(self):
        text = (REPO / "docs" / "rules" / "content.rule.md").read_text(encoding="utf-8")
        self.assertIn(ORIGIN, text)


class CheckTest(unittest.TestCase):
    """The whole check, in a throwaway repo."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.repo = Path(folder.name)
        # Reading the code of Python takes some seconds. One test of CopiedCodeTest does it.
        library = mock.patch.object(content, "read_library", return_value=set())
        library.start()
        self.addCleanup(library.stop)
        self.git("init", "-q")
        self.commit({"LICENSE": OUR_LICENSE, "old.md": "Fix SHOP-1\n"}, "start")  # content: ignore[HOST-6] made up
        self.base = self.git("rev-parse", "HEAD")

    def git(self, *arguments):
        done = subprocess.run(["git", "-c", "user.name=example", "-c", "user.email=" + getattr(self, "email", "example@example.com"),
                               "-c", "commit.gpgsign=false", *arguments], cwd=str(self.repo), check=True, stdout=subprocess.PIPE)
        return done.stdout.decode("utf-8").strip()

    def commit(self, files, message="change"):
        for path, text in files.items():
            (self.repo / path).parent.mkdir(parents=True, exist_ok=True)
            (self.repo / path).write_bytes(text.encode("utf-8"))
        self.git("add", ".")
        self.git("commit", "-qm", message, "--allow-empty")

    def check(self, names=None, pull_request=None, answer="MIT"):
        output = io.StringIO()
        with contextlib.redirect_stdout(output), mock.patch.object(content, "ask_license", return_value=lambda _: answer), \
                mock.patch.object(content, "PYTHON_MODULES", MODULES):
            code = content.check(self.repo, self.base, "HEAD", names, pull_request)
        return code, output.getvalue()

    def pull_request(self, body=ORIGIN, title="[#1] change"):
        return {"title": title, "body": body, "head": {"ref": "feature/1-change"}}

    def test_a_clean_change_passes(self):
        self.commit({"a.md": "Fine\n", "part/LICENSE": OUR_LICENSE, "a.py": "import json\n"})
        code, output = self.check("Purple Otter", self.pull_request())
        self.assertEqual(code, 0, output)
        self.assertIn("No finding blocks the merge.", output)

    def test_the_log_says_where_and_never_what(self):
        self.commit({"a.md": "one\ntwo\nAsk hoa@cong-ty-abc.vn about Purple Otter\n"})  # content: ignore[PRIV-1] made up
        code, output = self.check("Purple Otter", self.pull_request())
        self.assertEqual(code, 1)
        self.assertIn("[blocks the merge] a.md:3: PRIV-1", output)
        self.assertIn("[blocks the merge] a.md:3: NAME-1", output)
        for text in ("hoa", "Purple", "otter"):
            self.assertNotIn(text, output)

    def test_the_log_never_shows_a_private_name_in_a_path_or_a_library(self):
        self.commit({"purple_otter.py": "import requests\n" + CopiedCodeTest.SOURCE, "0912345678.csv": "x\n",  # content: ignore[PRIV-2] made up
                     "hoa@cong-ty-abc.vn.md": "Fix SHOP-1\n", ".github/workflows/purple-otter.yml": "steps:\n  - run: npx x\n",  # content: ignore[PRIV-1] made up  # content: ignore[HOST-6] made up
                     "requirements.txt": "purple-otter==1.0\n"})
        with mock.patch.object(content, "read_library", return_value=set(content.read_code(CopiedCodeTest.SOURCE))):
            for names in ("Purple Otter", "Purple Otter\nqz"):
                output = self.check(names, answer="WTFPL")[1]
                for rule in ("LIB-1", "LIB-2", "LIB-3", "COPY-4", "FILE-1", "PRIV-1", "PRIV-2", "NAME-1"):
                    self.assertIn(rule, output)
                for text in ("purple", "otter", "0912", "hoa", "qz"):
                    self.assertNotIn(text, output.lower(), names)

    def test_an_error_does_not_show_the_command(self):
        with self.assertRaises(security.SecurityError) as error:
            content.git(self.repo, "show", "HEAD:purple-otter")
        self.assertNotIn("purple", str(error.exception))

    def test_a_short_entry_is_a_failure(self):
        self.commit({"a.md": "x\n"})
        code, output = self.check("Purple Otter\nqz", self.pull_request())
        self.assertEqual(code, 2)
        self.assertIn("Line 2 of PRIVATE_NAMES", output)

    def test_a_text_file_that_cannot_be_read(self):
        for data in ("0912 345 678".encode("utf-16"), b"0912 345 678\0\n", b"\xff\xfe"):  # content: ignore[PRIV-2] made up
            (self.repo / "a.md").write_bytes(data)
            self.commit({})
            self.assertIn("a.md: FILE-1", self.check()[1])

    def test_a_requirement_that_the_check_cannot_read(self):
        self.commit({"requirements.txt": "# x\ntool==1.0 \\\n    --hash=sha256:0\n\n-e git+https://example.com/x\n-r more.txt\n more==1.0\n--index-url x\n/x\n"})
        output = self.check()[1]
        for text in [f"requirements.txt:{number}: LIB-3" for number in range(5, 10)]:
            self.assertIn(text, output)
        self.assertEqual(output.count(": LIB-3"), 5)

    def test_the_bytes_of_an_image_are_not_read_as_text(self):
        parts = [(b"IHDR", b"x" * 13), (b"IDAT", b"\n0912 345 678\n"), (b"IEND", b"")]  # content: ignore[PRIV-2] made up
        image = b"\x89PNG\r\n\x1a\n" + b"".join(struct.pack(">I4s", len(data), kind) + data + b"\0\0\0\0" for kind, data in parts)
        (self.repo / "a.png").write_bytes(image)
        self.commit({})
        code, output = self.check()
        self.assertEqual(code, 0, output)

    def test_an_unexpected_error_is_not_a_pass_and_the_other_parts_run(self):
        self.commit({"a/dependencies.json": "{", "a.py": "import requests\n"})
        code, output = self.check(None, self.pull_request(body=""))
        self.assertEqual(code, 1)
        for text in ("Not checked: JSONDecodeError", "repair it: Libraries", "description: COPY-5"):
            self.assertIn(text, output)

    def test_a_failure_does_not_hide_a_finding_of_the_same_part(self):
        self.commit({"a.py": "import requests\n", "b.py": "def\n"})
        output = self.check()[1]
        self.assertIn("a.py:1: LIB-2", output)
        self.assertIn("Not checked: A Python file", output)

    def test_old_lines_are_not_reported(self):
        self.commit({"old.md": "Fix SHOP-1\nmore\n"})  # content: ignore[HOST-6] made up
        self.assertEqual(self.check()[0], 0)

    def test_a_line_that_a_later_commit_deletes_is_found(self):
        self.commit({"a.md": "0912 345 678\n"})  # content: ignore[PRIV-2] made up
        self.commit({"a.md": "gone\n"})
        code, output = self.check()
        self.assertEqual(code, 1)
        self.assertIn("a.md:1: PRIV-2", output)

    def test_a_line_that_looks_like_a_header_of_the_diff(self):
        self.commit({"a.md": "++ b/other.md\n0912 345 678\n"})  # content: ignore[PRIV-2] made up
        self.assertIn("a.md:2: PRIV-2", self.check()[1])

    def test_message_author_path_title_branch_and_description(self):
        self.email = "hoa@cong-ty-abc.vn"  # content: ignore[PRIV-1] made up
        self.commit({"purple-otter.md": "x\n"}, "Fix SHOP-2")  # content: ignore[HOST-6] made up
        pull_request = self.pull_request(ORIGIN + "\nSee Purple Otter", "[#1] Purple Otter")
        pull_request["head"]["ref"] = "feature/1-purple-otter"
        output = self.check("Purple Otter", pull_request)[1]
        for text in ("author: PRIV-1", "message:1: HOST-6", "name of a file: NAME-1", "title: NAME-1", "branch: NAME-1", "description:2: NAME-1"):
            self.assertIn(text, output)
        self.assertNotIn("purple", output.lower())
        self.assertNotIn("hoa", output)

    def test_other_license_file(self):
        self.commit({"part/LICENSE": OUR_LICENSE + "Copyright (c) 2020 Another\n"})  # content: ignore[COPY-1] made up
        self.assertIn("part/LICENSE:3: COPY-1", self.check()[1])

    def test_files_and_libraries(self):
        self.commit({"customers.csv": "x\n", "a.py": "import requests\n", ".github/workflows/a.yml": "steps:\n  - run: npx x\n  - run: npm install x@1.0.0\n",
                     "a.html": '<script src="https://cdn.example.com/x.js"></script>\n', "a.png": "x"})
        code, output = self.check(answer="WTFPL")
        self.assertEqual(code, 1)
        for text in ("customers.csv: FILE-1", "a.py:1: LIB-2", "a.yml:2: LIB-3", "a.yml:3: LIB-1", "a.html:1: LIB-4", "a.png: FILE-2"):
            self.assertIn(text, output)

    def test_a_link_to_another_repo_as_a_submodule(self):
        self.git("update-index", "--add", "--cacheinfo", f"160000,{self.base},part.md")
        self.git("commit", "-qm", "change")
        self.assertIn("part.md: LIB-3", self.check()[1])

    def test_copied_code(self):
        source = CopiedCodeTest.SOURCE
        with mock.patch.object(content, "read_library", return_value=set(content.read_code(source))):
            self.commit({"a.py": "import json\n\n\n" + source.replace("collect", "gather")})
            self.assertIn("a.py:4: COPY-4", self.check()[1])

    def test_no_statement_of_origin(self):
        self.commit({"a.md": "x\n"})
        code, output = self.check("Purple Otter", self.pull_request(body=None))
        self.assertEqual(code, 1)
        self.assertIn("description: COPY-5", output)

    def test_without_a_list_of_names_the_check_passes_and_says_so(self):
        self.commit({"a.md": "x\n"})
        for names in (None, "", " \n", "# only a comment"):
            for pull_request in (self.pull_request(), None):
                code, output = self.check(names, pull_request)
                self.assertEqual(code, 0, output)
                self.assertIn("Not checked: private names", output)

    def test_without_a_list_the_other_rules_still_block(self):
        self.commit({"a.md": "0912 345 678\n"})  # content: ignore[PRIV-2] made up
        code, output = self.check("", self.pull_request())
        self.assertEqual(code, 1)
        self.assertIn("a.md:1: PRIV-2", output)

    def test_no_answer_is_never_a_pass(self):
        self.commit({"requirements.txt": "tool==1.0\n"})
        with mock.patch.object(content, "check_licenses", side_effect=security.SecurityError("no answer")):
            code, output = self.check()
        self.assertEqual(code, 2)
        self.assertIn("Not checked: no answer", output)

    def test_an_unknown_commit_is_a_failure(self):
        self.base = "no-such-commit"
        self.assertEqual(self.check()[0], 2)

    def test_event(self):
        path = self.repo / "event.json"
        path.write_text(json.dumps({"pull_request": self.pull_request()}), encoding="utf-8")
        self.assertEqual(content.read_event(path)["title"], "[#1] change")
        path.write_text("{}", encoding="utf-8")
        with self.assertRaises(security.SecurityError):
            content.read_event(path)


class ThisRepoTest(unittest.TestCase):
    def test_every_rule_is_in_the_documents(self):
        text = (REPO / "docs" / "rules" / "content.rule.md").read_text(encoding="utf-8")
        self.assertEqual(set(re.findall(r"^\| ((?:PRIV|HOST|NAME|FILE|LIB|COPY)-\d+) \|", text, re.MULTILINE)), set(content.RULES))

    def test_the_repo_has_no_finding(self):
        paths = subprocess.run(["git", "ls-files", "-z"], cwd=str(REPO), stdout=subprocess.PIPE, check=True).stdout.decode("utf-8").split("\0")
        found = []
        for path in filter(None, paths):
            file = REPO / path
            found += [(path, rule) for rule in content.check_kind(path)]
            if file.is_file() and file.suffix != ".png" and file.name != "LICENSE":
                lines = [(f"{path}:{number}", line) for number, line in enumerate(file.read_text(encoding="utf-8").splitlines(), 1)]
                found += [(place, rule) for rule, place in content.check_text(lines, [], True)]
        self.assertEqual(found, [])


if __name__ == "__main__":
    unittest.main()
