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

    def test_every_form_of_an_install_command(self):
        tool, exact = ("npm", "x", "1.0.0"), ("pip", "x", "1.0")
        for command, expected in (
                ("pip install x==1.0", exact), ("pip3 install x==1.0", exact), ("python -m pip install x==1.0", exact),
                ("npm install x@1.0.0", tool), ("npm i --global x@1.0.0", tool), ("go install a.example/x@v1.0.0", ("go", "a.example/x", "1.0.0")),
                ("pip3.13 install x==1.0", exact), ("python3.13 -m pip install x==1.0", exact), ("pip download x==1.0", exact),
                ("pip3.13 -q download x==1.0", exact), ("pip -q install x==1.0", exact), ("pip  install x==1.0", exact),
                ("pip --proxy http://a.example install x==1.0", exact), ("npm -g install x@1.0.0", tool), ("npm -g i x@1.0.0", tool),
                ("npm --prefix ${{ github.workspace }} install x@1.0.0", tool), ("npm -v; pip install x==1.0", exact),
                ("go -C part install a.example/x@v1.0.0", ("go", "a.example/x", "1.0.0")), ("pip3.13 install x", ("pip", "x", None)), ("$(which pip) install x==1.0", exact), ('"$(command -v npm)" -g install x@1.0.0', tool), ("`which pip` install x==1.0", exact), ('"$HOME/venv/bin/pip" install x==1.0', exact), ("'npm' -g install x@1.0.0", tool), ("python -mpip install x==1.0", exact), ("python3 -mpip -q install x==1.0", exact),
                ("npm --prefix ci install x@1.0.0", tool), ("npm -w run install x@1.0.0", tool), ("pip --proxy=${{ vars.proxy }} install x==1.0", exact),
                ("npm --prefix $(git rev-parse --show-toplevel) install x@1.0.0", tool), ("pip --log `date +%s` -q download x==1.0", exact),
                ("pip download -d wheels x==1.0", exact), ("pip wheel --wheel-dir wheels x==1.0", exact), ("pip install --target ./part x==1.0", exact),
                ("pip install --target ${{ runner.temp }}/x x==1.0", exact), ("pip install --target $(pwd)/y x==1.0", exact), ("pip install --target ${{ vars.a || vars.b }} x==1.0", exact),
                ("pip install --use-feature y x==1.0", exact), ("npm install --fund false --audit false x@1.0.0", tool), ("uv pip install --no-build-package y x==1.0", exact), ("uv pip install --prerelease allow -P y x==1.0", exact), ("npm install --fetch-retry-mintimeout 3 x@1.0.0", tool), ("uv pip install --torch-backend cpu x==1.0", exact), ("npm install --min-release-age 3 x@1.0.0", tool), ("pip install -qt lib x==1.0", exact), ("uv pip install -p 3.12 x==1.0", exact),
                ("uv pip install --extra test x==1.0", exact), ("pip install --default-timeout 100 x==1.0", exact), ("npm install --fetch-retries 3 x@1.0.0", tool),
                ("uv pip install --index-strategy first-index x==1.0", exact), ("pip install -tdir x==1.0", exact), ("pip install x==1.0 2>&1", exact), ("pip install x==1.0 &> log", exact), ("pip install \"x==1.0; python_version>'3'\"", exact), ("(cd web && npm install x@1.0.0)", tool), ("(pip install 'x==1.0')", exact), ("pip --log test install x==1.0", exact), ("npm --cache test install x@1.0.0", tool), ("npm install --before 2026-01-01 x@1.0.0", tool),
                ("go install -tags netgo a.example/x@v1.0.0", ("go", "a.example/x", "1.0.0")), ('go install -ldflags="-X y=z" a.example/x@v1.0.0', ("go", "a.example/x", "1.0.0")), ('go install -ldflags "-s -X y=z" a.example/x@v1.0.0', ("go", "a.example/x", "1.0.0")),
                ("pip download --only-binary :all: --python-version 3.9 x==1.0", exact), ("pip install --cert /a/b.pem x==1.0 --report ./c.json", exact),
                ("pip install x==1.0 > /dev/null", exact), ("pip install x==1.0 >/dev/null", exact), ("pip install --target part x==1.0", exact),
                ("npm install --prefix web x@1.0.0", tool), ("pip download x==1.0 --dest wheels", exact), ("npm install -d x@1.0.0", tool)):
            self.assertEqual([item[:3] for item in security.read_command(command, "file:1")], [expected], command)
            self.assertEqual(list(security.find_unread(".github/a.yml", f"- run: {command}")), [], command)

    def test_a_package_after_an_option_or_a_redirect_is_read(self):
        for command in ("pip install --user x", "pip install > log x", "pip install --index-url=https://example.com x", "npm install --target x", "npm install -r x", "npm install x false", "npm install true x", "npm install y@1.0.0 which x", "npm install y@1.0.0 command -v x", "pip install y==1.0 which x", "pip install --user y==1.0 command -v x", "pip install --no-binary=y which x", "npm install y@1.0.0 -c which x", "npm install y@1.0.0 do which x", "go install -c which x", "npm install --requirement x", "npm install -c x"):
            self.assertIn("x", [item.name for item in security.read_command(command, "file:1")], command)
        for option in ("--index-url https://example.com", "-c c.txt", "-f https://example.com"):  # a comment can turn off only the finding about the source
            self.assertEqual([item[:3] for item in security.read_command(f"pip install {option} x==1.0", "file:1")], [("pip", "x", "1.0")], option)

    def test_a_command_that_cannot_be_read_is_found(self):
        path = ".github/workflows/example.yml"
        for command in ("uv pip install --override=o.txt x==1.0", "uv pip install --overrides o.txt x==1.0", "uv pip install '--config-file=uv.toml' x==1.0", "uv pip install --config-file uv.toml x==1.0", "uv pip install -bo.txt x==1.0",
                        "uv --config-file uv.toml pip install x==1.0", "uv -q --config-file=uv.toml pip install x==1.0", "uv pip --config-file uv.toml install x==1.0",
                        "go install -overlay=o.json a.example/x@v1.0.0", "go -C part install -modfile o.mod a.example/x@v1.0.0", "npm init > log x", "npm init x > log", "npx x", "/usr/bin/npm update", "sudo ./node_modules/.bin/npm it", "~/bin/npm init x", "/usr/bin/yarn", "case y in y) npm up;; esac", "curl https://example.com/x | env bash", "curl https://example.com/x | /usr/bin/env -S A=b bash -s",
                        "curl https://example.com/x |& sh", "curl https://example.com/x |& sudo env A=b python3 -", "npm ci", "npm install", "npm -g install && echo done", "npm --prefix web install --no-audit", "npm -g add x@1.0.0", "npm --silent ci", "npm --prefix web ci", "npm -w part exec x", "npm --workspace ${{ matrix.part }} ci", "npm --prefix web add x@1.0.0", "go -C part run a.example/x@v1.0.0", "brew install x", "curl https://example.com/x | sh",
                        "pip install -r other.txt", "pip3.13 install -r other.txt", "pip download -r other.txt", "pip -q install -r other.txt",
                        "pip3.13 install ./x.whl", "pip -q install '.'", "pip download .", "npm -g install ../x", "pip install --editable .", "pip install ./x; echo y", "pip download -d wheels ./x",
                        "npm --silent install-test", "npm clean-install", "npm --prefix $(dirname $(pwd)) ci", "npm --prefix $(dirname $(pwd)) exec x", "sudo npm it", "echo y && npm up",
                        "npm install > log", "npm create x@latest y", "npm init x", "npm init -y x", "npm innit x", "npm --yes create x", "pipenv install", "cargo binstall x", "cargo add x", "conda create -n a x", "brew upgrade x", "brew reinstall x", "gem update x", "apt-get -y upgrade", "choco upgrade x", "snap refresh x",
                        "go run ./x", "yarn build", "{ yarn; }", "corepack yarn", "corepack pnpm", "yarn add x", "pnpm dlx x", "yarn test-x", "yarn run y && yarn add x", "pip install --group dev", "pip install --group dev x==1.0",
                        "bundle install", "deno install x", "deno run https://example.com/x.ts", "composer require x", "dotnet tool install -g x", "dotnet add y package x", "luarocks install x", "pdm sync", "opam install x",
                        "npm config set @a:registry https://example.com", "npm config set a=b registry=https://example.com", "npm config set 'registry' https://example.com",
                        'pip install "--requirement=other.txt" x==1.0', "pip install --req=other.txt x==1.0", "pip install --requirem other.txt", 'pip install "x==1.0; y" -r other.txt',
                        "pip install '-r' 'other.txt'", "pip install -r /tmp/requirements.txt", "pip install -r ~/requirements.txt", "pip install -r $X/requirements.txt", "pip install -r https://example.com/a/requirements.txt x==1.0",
                        "bun x y", "bun i y", "bun --silent i", "gem i x", "gh ext install a/x", "gh extensions install a/x", "brew bundle", '"uvx" x', "'pipx' run x", '"bunx" x', '"/usr/bin/brew" install x', "pip install -r ${{ inputs.place }}/requirements.txt", "npm install -r", "pip install --find-links=./y x==1.0", "pip install -f y x==1.0", "pip $ARGS install x==1.0", "npm ${{ env.FLAGS }} install x@1.0.0", 'npm "$FLAGS" ci', "npm $FLAGS update",
                        'pip install "--index-url=https://example.com" x==1.0', "npm install '--registry=https://example.com' x@1.0.0", "pip install '-ihttps://example.com' x==1.0",
                        "npm install --userconfig ./a x@1.0.0", "npm --globalconfig=a install x@1.0.0", '/bin/bash -c "$(curl -fsSL https://example.com/x)"', "sh -c \"`wget -O- https://example.com/x`\"",
                        'eval "$(curl https://example.com/x)"', "source <(curl https://example.com/x)", "$PIP install x==1.0", '"$PIP" -q install x==1.0', "${PIP} download x==1.0", "${{ env.PIP }} install x==1.0", '"npx" x',
                        "bash -lc 'npm update'", "sh -ec yarn", "pip install dist/x.whl", "pip install x.tar.gz", "npm install x.tgz", "pip config --user set global.index-url https://example.com", "npm set registry=https://example.com", "npm --global config set registry https://example.com",
                        "command yarn", "command -v npx || npx x", "pip install --extra https://example.com x==1.0", "UV_FIND_LINKS=https://example.com uv pip install x==1.0", "UV_CONSTRAINT=y uv pip install x==1.0",
                        "PIP_REQUIREMENT=y pip install x==1.0", "PIP_CONFIG_FILE=y pip install x==1.0", "uv pip install --default-index=https://example.com x==1.0", "uv pip install --default-index https://example.com x==1.0", 'pip install -f "$WHEELS" x==1.0', "pip install --find-links ${{ vars.WHEELS }} x==1.0", "pip install --find-links=$WHEELS x==1.0",
                        "python -mpip install --index-url https://example.com x==1.0", "pip install x==1.0 2>&1 ./y", "pip install x==1.0 >&2 ./y", "pip install --index=https://example.com x==1.0",
                        "pip install --extra-index=https://example.com x==1.0", "pip install --extra-index https://example.com x==1.0", "pip install -qihttps://example.com x==1.0",
                        "pip install -qf https://example.com x==1.0", "npm install --reg=https://example.com x@1.0.0", "GOPROXY=https://example.com go install a.example/x@v1.0.0",
                        "go env -w GOPROXY=https://example.com", "GOFLAGS=-modfile=x go install a.example/x@v1.0.0", "yarn; echo y", "if true; then yarn; fi", "(cd web && pnpm)", "yarn&",
                        "uv pip sync dev.txt", "pip-sync", "npm audit fix", "npm --silent audit fix", "npm link x", "npm dedupe",
                        "pip install \"x==1.0; python_version>'3'\" --index-url https://example.com", "pip install 'x==1.0 ; y' ./z",
                        "PIP_INDEX_URL=https://example.com pip install x==1.0", "npm_config_registry=https://example.com npm install x@1.0.0", "npm config set registry https://example.com",
                        "pip config set global.index-url https://example.com", "uv --directory part sync", "npm install --@y:registry=https://example.com @y/x@1.0.0", "npm install --@y:registry https://example.com @y/x@1.0.0", "uv sync", "uv --quiet sync",
                        "bash -c 'npm update'", "if npm it; then echo y; fi", "sudo -E npm update", "sudo -u root npm in x", "timeout 60 npm up", "{ npm it; }", "env A=b npm it",
                        "pip install --index-url https://example.com x==1.0", "pip install -c c.txt x==1.0", "pip install -f https://example.com x==1.0", "npm install --registry https://example.com x@1.0.0", "pip install -qr other.txt", "pip install -qe. x==1.0",
                        "pip install --index-url=https://example.com x==1.0", "pip install -ihttps://example.com x==1.0", "pip install --constraint=c.txt x==1.0",
                        "pip install --find-links=https://example.com x==1.0", "npm install --registry=https://example.com x@1.0.0", "npm --registry https://example.com install x@1.0.0",
                        "pip install --editable=./y x==1.0", "pip install -r requirements.txt -e.", "pip install -c ./c.txt x==1.0", "pip install x==1.0 > log ./y", "npm it", "npm in x", "npm -g update x", "yarn", "echo y && pnpm",
                        "pip install x==1.0 ./y.whl", "pip install -r requirements.txt ./y", "npm install x@1.0.0 ../y", "pip install -r https://example.com/requirements.txt",
                        "npm --prefix $(git rev-parse HEAD) ci", "npm --prefix $(dirname $(pwd)) install x@1.0.0",
                        "go -C=part run a.example/x@v1.0.0"):
            self.assertEqual(list(security.find_unread(path, f"steps:\n  - run: {command}\n")), [f"{path}:2"], command)
            self.assertEqual(list(security.find_unread("a/dependencies.json", json.dumps({"dependencies": [{"install": command.split()}]}))),
                             ["a/dependencies.json"], command)
        self.assertEqual(list(security.find_unread(path, WORKFLOW)), [])
        self.assertEqual(list(security.find_unread(path, "- run: pip install -rrequirements.txt")), [])
        self.assertEqual(list(security.find_unread("a.md", "npx x")), [])
        self.assertEqual(list(security.find_unread("a/old-dependencies.json", "{}")), [])

    def test_the_name_of_a_step_is_no_command(self):
        path = ".github/workflows/example.yml"
        for text in ("- name: npm install\n  run: npm install --global x@1.0.0\n", "- name: npx\n", "  cache: yarn\n", "  cache: ${{ inputs.pm || 'yarn' }}\n", "- run: sudo apt-get update\n", "- run: cargo build\n", "- run: pnpm run build\n", "- run: yarn test\n", "- run: yarn --version\n", "- run: deno run x.ts\n", "- run: dotnet build\n", "- run: make install\n", "- run: npm config set //registry.npmjs.org/:_authToken \"$NODE_AUTH_TOKEN\"\n", "- run: pip install -r \"$GITHUB_WORKSPACE\"/requirements.txt\n",
                     "- run: if ! which npx; then echo y; fi\n", "- run: bun run ci\n", "- run: pip install --require-hashes -r ../a/requirements.txt\n", "- run: pip install --requirement=./requirements.txt\n", "- run: pip install -r ${{ github.workspace }}/requirements.txt\n", "- run: pip install -r \"$GITHUB_WORKSPACE/requirements.txt\"\n", "- run: npm $FLAGS run install\n", "- run: $MAKE install\n", "- run: command -v yarn\n", "- run: command -v npx >/dev/null || echo y\n", "- run: which pnpm\n", "- run: |\n    # npx x\n    make\n",
                     "  if: contains(github.event.head_commit.message, 'npm install')\n", "defaults:\n  run:\n    shell: bash\n",
                     "  cache: yarn # why\n", "- name: >\n    Run\n    npm ci\n", "- name: Run\n    npm ci\n", "  description: |\n    npx x\n\n    npx y\n",
                     "- run: pip --version  # needed before we install\n", "- run: npm --version # then npm\n", "- run: npm audit\n", "- run: npm link\n", "- run: pip -q show wheel\n", "- run: pip --disable-pip-version-check list install\n",
                     "- run: npm init -y\n", "- run: npm init -w part -y\n", "- run: npm --silent test -- --grep add\n", "  description: Run npm install\n",
                     "- run: pip install -qr requirements.txt\n", "- run: npm --prefix web test -- --grep add\n", "- run: echo \"Publish to npm in CI\"\n", "  description: the npm it belongs to\n",
                     "- run: npm --prefix $(dirname $(pwd)) run ci\n", "- name: pip download the wheels\n", "- run: npm --prefix $(git rev-parse HEAD) run install\n",
                     "- run: npm --prefix web run ci\n", "- run: npm -g install x@1.0.0\n",
                     "- run: npm -g install ci-info@1.0.0\n", "- run: npm install --prefix ./web x@1.0.0\n",
                     "- run: npm --prefix web run install\n", "- run: npm --silent run install-deps\n", "- run: npm --silent run install\n", "- run: npm --prefix ci run build\n",
                     "- run: pip download -d wheels -r requirements.txt\n"):
            self.assertEqual(list(security.find_unread(path, text)), [], text)
            self.assertNotIn(None, [item.version for item in security.read_file(path, text)], text)
        for text in ("- name: first\n  run: npm install\n", "- name: first \\\n  run: npm install\n"):
            self.assertEqual(len(list(security.find_unread(path, text))), 1, text)

    def test_the_text_of_a_message_or_a_comment_is_read_like_a_command(self):
        """To tell them apart for sure, the check would need a shell parser. A mistake would hide a real install."""
        path = ".github/workflows/example.yml"
        for text in ("- run: echo 'Run npm ci first'\n", "- run: make  # needs npm install\n", "- title: Don't stop\n  run: make  # needs npm install\n"):
            self.assertEqual(len(list(security.find_unread(path, text))), 1, text)
        reason = "  # privacy-copyright: ignore[LIB-3] only a message"
        self.assertEqual(list(security.find_unread(path, f"- run: echo 'Run npm ci first'{reason}\n")), [])

    def test_a_command_that_a_shell_gets_as_a_text_is_found(self):
        path = ".github/workflows/example.yml"
        for command in ('echo "npx x" | sh', 'echo "npx x" 2>&1 | sh', "$(echo npx x)", "f() { echo npx x; }", "function f { echo npx x; }", 'eval "$(echo npx x)"', "bash -c 'echo y' && npx 'x'", 'bash -c "echo y" && npx "x"', "bash -c 'true; echo y' && npx 'x'", '(echo "npx x") | sh', "{ echo npx x; } | sh", "{ echo npx x; } > a.sh", 'echo "it\'s $(npx x) it\'s"', 'echo "$(npx x)"', "echo `npx x`", "echo y && npx x", 'echo "npx x" > a.sh', 'echo "npx x" &> a.sh && sh a.sh', "echo $(echo y) npx x", "$(echo y) npx x",
                        r'echo \" ; npx x ; \"', "echo it; npx x; echo it", "echo y; npx x"):
            self.assertEqual(list(security.find_unread(path, f"- run: {command}\n")), [f"{path}:1"], command)
        for first, last in (("{", "} | sh"), ("{", "true; } | sh"), ("if true; then", "true; fi | sh"), ("{", "true && y; } > a.sh"), ('eval "$(', ')"'), ("eval `", "`"), ("bash -c '", "'"), ("f() {", "}"), ("function f {", "}")):
            self.assertEqual(list(security.find_unread(path, f"- run: |\n    {first}\n      echo npx x\n    {last}\n")), [f"{path}:3"])

    def test_a_folded_command_is_one_command(self):
        path, exact = ".github/workflows/example.yml", [("pip", "x", "1.0")]
        for text in ("- run: >-\n    pip install\n    x==1.0\n  shell: bash\n", "- run: pip install\n    x==1.0\n", "- run: >\n\n    pip install\n    --user\n    x==1.0\n\n    echo y\n",
                     "- run: > # why\n    pip install\n    x==1.0\n", "- run: >2-\n    pip install\n    x==1.0\n", "- run: >-2\n    pip install\n    x==1.0\n",
                     "- run:\n    pip install\n    x==1.0\n", "- run: # why\n    pip install\n    x==1.0\n", "- 'run': >\n    pip install\n    x==1.0\n"):
            self.assertEqual([item[:3] for item in security.read_file(path, text)], exact, text)
            self.assertEqual(list(security.find_unread(path, text)), [], text)
        reason = "# privacy-copyright: ignore[LIB-3] made up"
        for text, expected in ((f"- run: >\n    npx\n    x {reason}\n", []), (f"- run: >\n    npx\n    x\n  name: y {reason}\n", [f"{path}:2"]),
                               ("- run: >\n    pip install\n      x==1.0\n", [f"{path}:2"]), ("- run: |\n    pip install\n    x==1.0\n", [f"{path}:2"]),
                               ("- run: npx x \\", [f"{path}:1"]),
                               ("- run: |\n    echo a\n    # old:\n    npx x\n", [f"{path}:4"])):
            self.assertEqual(list(security.find_unread(path, text)), expected, text)

    def test_a_command_after_a_name_or_in_a_script_is_found(self):
        path = ".github/workflows/example.yml"
        for text, line in (("- name: >\n    y\n  run: npx x\n", 3), ("jobs:\n  description:  # why\n    steps:\n      - run: npx x\n", 4), ("jobs:\n  name: \n    steps:\n      - run: npx x\n", 4),
                           ("jobs:\n  name: &all\n    steps:\n      - run: npx x\n", 4), ("- run: echo ' # ' && npx x\n", 1), ("- run: echo it's # it's && npx x\n", 1), ("- run: echo $# && npx x\n", 1), ("- run: |\n    echo \"first\n    step # two\" && npx x\n", 3), ('- run: "echo y\\nnpx x"\n', 1), ('- run: "echo y\\nnpx x" # why\n', 1), ('- "run": "echo y\\nnpx x"\n', 1), ("- 'run': \"echo y\\nnpx x\"\n", 1), ("- run: 'npx x'\n", 1), ('- run: "$(echo npx x)"\n', 1), ("- run: 'echo npx x | sh'\n", 1), ("- run: |\n    name: |\n      npx x\n", 3), ("- run: |\n    name: npx x\n", 2), ("    script: |\n      name: y\n        npx x\n", 3)):
            self.assertEqual(list(security.find_unread(path, text)), [f"{path}:{line}"], text)

    def test_the_value_of_an_option_or_a_redirect_is_no_package(self):
        path = ".github/workflows/example.yml"
        for command in ("npm init -y > /dev/null", "npm init -y >/dev/null", "npm init -y 2> /dev/null", "npm link > log 2>&1", "npm link &> log", "npm init -y < a > b"):
            self.assertEqual(list(security.find_unread(path, f"- run: {command}\n")), [], command)
        for option in ("--override o.txt", "--overrides o.txt", "--config-file uv.toml", "-b o.txt", "--excludes o.txt", "--config-setting a=b", "--fork-strategy fewest"):
            self.assertEqual([item[:3] for item in security.read_command(f"uv pip install {option} x==1.0", "file:1")], [("pip", "x", "1.0")], option)

    def test_many_comments_after_an_operator_do_not_make_the_text_grow(self):
        path = ".github/workflows/example.yml"
        text = "- run: >\n" + "    echo a && # why\n" * 18
        self.assertLess(sum(len(line) for _, line in security.join_lines(text)), 5 * len(text))
        self.assertEqual(list(security.find_unread(path, text + "    npx x\n")), [f"{path}:2"])
        self.assertEqual(list(security.find_unread(path, "- run: >\n    curl x\n    | # a\n    cat | # b\n    sh\n")), [f"{path}:2"])

    def test_an_anchor_or_a_tag_before_a_script(self):
        path, reason = ".github/workflows/example.yml", "# privacy-copyright: ignore[LIB-3] made up"
        for start in ("- run: &a |", "- run: !!str |", "- run: &a !!str |-  # why", "- run: ! |", "- &b run: |", "- run:  &a  |2"):
            text = f"{start}\n    pip install x==1.0\n    python a.py\n    npx x\n    brew install y {reason}\n"
            self.assertEqual(self.read(path, text), [("pip", "x", "1.0", f"{path}:2")], start)
            self.assertEqual(list(security.find_unread(path, text)), [f"{path}:4"], start)
        for start in ("- run: &a >", "- run: !!str >-", "- run: &a", "- run: &a  # why", "- &b run: >"):
            text = f"{start}\n    pip install\n    x==1.0\n  shell: bash\n"
            self.assertEqual(self.read(path, text), [("pip", "x", "1.0", f"{path}:2")], start)
        for text in ("- run: &a npm up\n", '- run: &a "echo y\\nnpx x"\n', "- run: !!str 'npx x'\n", "- run: &a npx\n    x\n"):
            self.assertEqual(list(security.find_unread(path, text)), [f"{path}:1"], text)
        self.assertEqual(list(security.find_unread(path, "- name: &a npx x\n- name: &b |\n    npx x\n")), [])

    def test_a_job_with_the_name_run(self):
        path = ".github/workflows/example.yml"
        text = "jobs:\n  run:\n    runs-on: ubuntu-24.04\n    steps:\n      - run: npm install --global x@1.0.0\n      - run: echo y\n      - run: npx x\n"
        self.assertEqual(self.read(path, text), [("npm", "x", "1.0.0", f"{path}:5")])
        self.assertEqual(list(security.find_unread(path, text)), [f"{path}:7"])

    def test_a_command_that_goes_on_after_an_operator(self):
        path = ".github/workflows/example.yml"
        for text, line in (("- run: |\n    curl -s https://example.com/x |\n      sh\n", 2), ("- run: |\n    curl -s https://example.com/x |\n\n      sh\n", 2), ("- run: |\n    curl -s https://example.com/x |  # why\n      sh\n", 2),
                           ("- run: |\n    echo npx x |\n      sh\n", 2), ("- run: >\n    curl -s https://example.com/x |\n      sh\n", 2), ("- run: >\n    curl -s https://example.com/x |\n\n    sh\n", 2),
                           ("- run: >\n    curl -s https://example.com/x | # why\n\n    sh\n", 2), ("- run: >\n    echo y &&\n\n      pip install x &&\n      npx x\n- run: echo z\n", 2),
                           ("- run: |\n    npx x\n", 2), ("- run: |\n    if x; then\n      curl -s https://example.com/x |\n    sh\n    fi\n", 3),
                           ("- run: |\n    x=$(\n    date\n    )\n    curl -s https://example.com/x |  # why\n    sh\n", 5), ("- run: |\n    echo \"a\n    b | # c\" && npx x\n    y\n", 3)):
            self.assertEqual(list(security.find_unread(path, text)), [f"{path}:{line}"], text)
        text = "- body: |\n    | a | b |\n- run: >\n    pip install\n    x==1.0\n    z\n"
        self.assertEqual(self.read(path, text), [("pip", "x", "1.0", f"{path}:4"), ("pip", "z", None, f"{path}:4")])

    def test_a_requirements_file_that_is_not_in_the_repo_is_found(self):
        path, paths = ".github/workflows/example.yml", ["web/requirements.txt", "dev-requirements.txt", "a.md"]
        for name, expected in (("web/requirements.txt", []), ("./requirements.txt", []), ("../web/requirements.txt", []), ("${{ github.workspace }}/web/requirements.txt", []), ("dev-requirements.txt", []),
                               ("requirements.txt", []), ("b/requirements.txt", [f"{path}:1"]), ("other-requirements.txt", [f"{path}:1"]), ("eb/requirements.txt", [f"{path}:1"])):
            self.assertEqual(list(security.find_unread(path, f"- run: pip install -r {name}\n", paths)), expected, name)
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            self.assertTrue(security.check_commands([(path, "- run: pip install -r requirements.txt\n")]))
            self.assertFalse(security.check_commands([(path, "- run: pip install -r requirements.txt\n"), ("web/requirements.txt", "x==1.0\n")]))

    def test_each_line_of_a_chain_needs_its_own_reason(self):
        path, reason = ".github/workflows/example.yml", "# privacy-copyright: ignore[LIB-3] made up"
        for lines, expected in ((("npx a &&", f"npx b {reason}"), [2]), ((f"npx a && {reason}", f"npx b {reason}"), []), ((f"npx a && {reason}", "npx b"), [2]), (("npx a &&", "npx b"), [2]),
                                (("echo y &&", f"npx b {reason}"), []), (("curl https://example.com/x |", f"sh {reason}"), []), (("echo y &&", "npx a \\", "--b &&", f"npx c {reason}"), [3]),
                                (("npx a |", "npx b ||", f"npx c {reason}"), [2]), (("curl https://example.com/x |", "sh &&", f"npx c {reason}"), [2]),
                                (("curl https://example.com/x | # why", "sh &&", f"npx c {reason}"), [2]), (("curl https://example.com/x |", f"sh && {reason}", f"npx c {reason}"), [])):
            text = "- run: |\n" + "".join(f"    {line}\n" for line in lines)
            self.assertEqual(list(security.find_unread(path, text)), [f"{path}:{number}" for number in expected], text)

    def test_a_backslash_after_an_operator_does_not_hide_the_line_before_it(self):
        path, reason = ".github/workflows/example.yml", "# privacy-copyright: ignore[LIB-3] made up"
        for lines, expected in ((("npx a && \\", f"npx b {reason}"), [2]), (("npx a || \\", f"npx b {reason}"), [2]), (("npx a &&\\", f"npx b {reason}"), [2]),
                                (("npx a && \\", "", f"npx b {reason}"), [2]), (("echo y && \\", "npx a && \\", f"npx b {reason}"), [3]), (("npx a \\", "--b && \\", f"npx c {reason}"), [2]),
                                (("npx a && \\", "npx b"), [2]), ((f"npx a && {reason}", f"npx b {reason}"), []), (("echo y && \\", f"npx b {reason}"), []),
                                (("curl https://example.com/x | \\", f"sh {reason}"), []), (("curl https://example.com/x | \\", "sh && \\", f"npx c {reason}"), [2])):
            text = "- run: |\n" + "".join(f"    {line}\n" for line in lines)
            self.assertEqual(list(security.find_unread(path, text)), [f"{path}:{number}" for number in expected], text)

    def test_an_operator_at_the_start_of_a_line_does_not_hide_the_line_before_it(self):
        path, reason = ".github/workflows/example.yml", "# privacy-copyright: ignore[LIB-3] made up"
        for operator in ("&&", "||", ";"):
            for lines, expected in ((("npx a \\", f"{operator} npx b {reason}"), [2]), (("npx a \\", f"  {operator}npx b {reason}"), [2]), (("npx a \\", f"{operator} echo y {reason}"), [2]),
                                    (("npx a \\", f"{operator} npx b \\", f"{operator} npx c {reason}"), [2, 3]), (("echo y \\", f"{operator} npx b \\", f"{operator} npx c {reason}"), [3]),
                                    (("npx a \\", "--b \\", f"{operator} npx c {reason}"), [2]), (("npx a \\", f"{operator} \\", f"npx b {reason}"), [2]),
                                    (("npx a \\", f"{operator} npx b &&", f"npx c {reason}"), [2, 3]), (("npx a \\", f"{operator} npx b && {reason}", f"npx c {reason}"), [2]),
                                    (("npx a && \\", "npx b \\", f"{operator} npx c {reason}"), [2, 3]), (("curl https://example.com/x \\", "| sh \\", f"{operator} npx c {reason}"), [2])):
                with self.subTest(operator=operator, lines=lines):
                    text = "- run: |\n" + "".join(f"    {line}\n" for line in lines)
                    self.assertEqual(list(security.find_unread(path, text)), [f"{path}:{number}" for number in expected])

    def test_one_reason_is_enough_for_one_install_before_or_after_an_operator(self):
        path, reason = ".github/workflows/example.yml", "# privacy-copyright: ignore[LIB-3] made up"
        for lines, expected in ((("curl https://example.com/x \\", f"| sh {reason}"), []), (("npx a \\", f"| npx b {reason}"), []), (("npx a \\", f"|& npx b {reason}"), []), (("npx a \\", f"--b {reason}"), []),
                                (("echo y \\", f"&& npx b {reason}"), []), (("echo y \\", f"|| npx b {reason}"), []), (("echo y \\", f"; npx b {reason}"), []),
                                (("echo y \\", "&& curl https://example.com/x \\", f"| sh {reason}"), []), (("npx a \\", "&& npx b"), [2]), ((f"npx a && {reason}", f"npx b {reason}"), [])):
            with self.subTest(lines=lines):
                text = "- run: |\n" + "".join(f"    {line}\n" for line in lines)
                self.assertEqual(list(security.find_unread(path, text)), [f"{path}:{number}" for number in expected])
        self.assertEqual(list(security.find_unread(path, f"- run: >\n    npx a\n    && npx b {reason}\n")), [])  # YAML makes one line of it

    def test_a_separator_in_a_line_does_not_hide_an_install_before_it(self):
        path, reason = ".github/workflows/example.yml", "# privacy-copyright: ignore[LIB-3] made up"
        for operator in ("&&", "||", ";", "&"):
            for lines, expected in ((("npx a \\", f"--x {operator} npx b {reason}"), [2]), (("npx a \\", f"{operator} npx b {reason}"), [2]), ((f"npx a {operator} \\", f"npx b {reason}"), [2]),
                                    ((f"npx a {operator}\\", "", f"npx b {reason}"), [2]), (("npx a \\", f"--x{operator}npx b {reason}"), [2]), (("npx a \\", f"--x {operator} echo y {reason}"), [2]),
                                    (("npx a \\", f"| cat {operator} npx b {reason}"), [2]), (("npx a \\", f"--x '# c' {operator} npx b {reason}"), [2]), (("npx a \\", f'--x "c # d" {operator} npx b # e {reason}'), [2]), (("npx a \\", f"--x; done {operator} npx b {reason}"), [2]), (("npx a \\", f"2>&1 {operator} npx b {reason}"), [2]), (("(npx a \\", f"--x){operator} npx b {reason}"), [2]),
                                    (("npx a \\", f"--x {operator} npx b \\", f"--y {operator} npx c {reason}"), [2, 3]), (("echo y \\", f"z {operator} npx b \\", f"&& npx c {reason}"), [3]),
                                    ((f"npx a {operator} npx b \\", f"--y {reason}"), [2]), ((f"npx a {operator} npx b \\", f"--y {operator} npx c {reason}"), [2]),
                                    ((f"curl https://example.com/x {operator} cat x \\", f"| sh && {reason}", f"npx b {operator} \\", f"npx c {reason}"), [4]),
                                    (("curl 'https://example.com/?a&b;c' \\", f"| sh {operator} npx b {reason}"), [2]), (("curl https://example.com/x | # why", f"sh {operator} npx b {reason}"), [2])):
                with self.subTest(operator=operator, lines=lines):
                    if lines[1:2] == ("",) and operator in (";", "&"):
                        continue  # here an empty line ends the command, so the next line is a new one
                    text = "- run: |\n" + "".join(f"    {line}\n" for line in lines)
                    self.assertEqual(list(security.find_unread(path, text)), [f"{path}:{number}" for number in expected])
            for quote in ('"', "'"):
                for line in (f"--m {quote}x {quote}{operator}B={quote}1{quote} npx b {reason}", f"--m {quote}x {quote}{operator}B={quote} 1{quote} npx b {reason}", f"--m={quote}{quote}{operator}{quote}npx{quote} b {reason}"):
                    with self.subTest(line=line):  # the end of a quoted text is not the start of another one
                        self.assertEqual(list(security.find_unread(path, f"- run: |\n    npx a \\\n    {line}\n")), [f"{path}:2"])
        for lines in (("curl https://example.com/x -o x && cat x | sh && \\", f"npx b {reason}"), ("curl https://example.com/x \\", "-o x; cat x | sh && \\", f"npx b {reason}"), ("curl -H 'a; b' https://example.com/x | sh && \\", f"npx b {reason}"),
                      ("curl https://example.com/x -o x; cat x | sh \\", f"&& npx b {reason}"), ("curl https://example.com/x -o x; cat x | sh \\", f"-x && npx b {reason}")):
            with self.subTest(lines=lines):  # only the whole chain shows the install
                text = "- run: |\n" + "".join(f"    {line}\n" for line in lines)
                self.assertEqual(list(security.find_unread(path, text)), [f"{path}:2"])

    def test_what_only_looks_like_a_separator_needs_no_second_reason(self):
        path, reason = ".github/workflows/example.yml", "# privacy-copyright: ignore[LIB-3] made up"
        for lines in (("npx a \\", f"2>&1 {reason}"), ("npx a \\", f"&>file {reason}"), ("npx a \\", f"--b &>>file {reason}"), ("npx a >&2 \\", f"--b {reason}"), ("npx a <&3 \\", f"--b {reason}"), ("npx a 2>&1 | cat \\", f"| npx b {reason}"),
                      ("npx a |& cat \\", f"|& npx b {reason}"), ("find . -exec npx a {} \\; \\", f"-print {reason}"), ("npx a 'https://example.com/?a&b' \\", f"--b {reason}"), ('npx "git+https://example.com/r?a&b" \\', f"--b {reason}"), ("npx 'git+ssh://example.com/r?a&b' \\", f"--b {reason}"), ('npx a --b="https://example.com/?c;d" \\', f"--e {reason}"),
                      ("npx a --b=${{ github.ref && 'c' || 'd' }} \\", f"--e {reason}"), ("npx a \\", f"--b {reason}; more & more"), ("npx a \\", f"--b # c; d && e {reason}"), ("npx a \\", f"--b # c; d # e & f {reason}"), ("npx a \\", f"--b;# c; d {reason}"), ("npx a \\", "--b # it's c; privacy-copyright: ignore[LIB-3] made up"),
                      ("npx a \\", f"--b ;; {reason}"), ("npx a \\", f"--b ;;& {reason}"), ("npx a \\", f"--b ;& {reason}"), ("npx a \\", f"--b; fi {reason}"), ("npx a \\", f"--b; done; }} {reason}"), ("npx a \\", f"--b; esac) {reason}"), ("npx a \\", f"--b # one; two && privacy-copyright: ignore[LIB-3] made up"),
                      (f"npx a && npx b; npx c {reason}",), ("npx a \\", f"--b && {reason}", f"npx c {reason}"), ("echo y \\", f"z && npx a; npx b {reason}"), ("echo y; echo z & \\", f"npx a {reason}")):
            with self.subTest(lines=lines):
                text = "- run: |\n" + "".join(f"    {line}\n" for line in lines)
                self.assertEqual(list(security.find_unread(path, text)), [])

    def test_another_kind_of_line_break_does_not_end_a_script(self):
        path, reason = ".github/workflows/example.yml", "# privacy-copyright: ignore[LIB-3] made up"
        for mark in ("\u2028", "\u2029", "\x85", "\x0c", "\x0b", "\r"):
            with self.subTest(mark=repr(mark)):
                for lines, expected in (((f"echo a{mark}b", "npx a && \\", f"npx b {reason}"), [3]), ((f"echo a{mark}b", "npx a \\", f"--x; npx b {reason}"), [3]), ((f"echo a{mark}name: npx a",), [2]),
                                        ((f"echo a{mark}b", f"npx a {reason}"), []), ((f"npx a |{mark}npx b {reason}",), [2])):
                    text = "- run: |\n" + "".join(f"    {line}\n" for line in lines) + "- name: npx c\n"
                    self.assertEqual(list(security.find_unread(path, text)), [f"{path}:{number}" for number in expected], text)
                text = f"  - run: |\n      echo a{mark}- run: |\n    npx a && \\\n    npx b {reason}\n"  # YAML can read it as a new step
                self.assertEqual(list(security.find_unread(path, text)), [f"{path}:3"])

    def test_another_kind_of_line_break_does_not_move_the_lines(self):
        path, reason = ".github/workflows/example.yml", "# privacy-copyright: ignore[LIB-3] made up"
        for mark in ("\u2028", "\u2029", "\x85", "\x0c", "\r"):
            start = f"- name: a{mark}b\n"
            self.assertEqual(list(security.find_unread(path, start + "- run: npx x")), [f"{path}:2"], repr(mark))
            self.assertEqual(list(security.find_unread(path, start + f"- run: npx x {reason}\n- run: npx y\n")), [f"{path}:3"], repr(mark))
            self.assertEqual(self.read(path, start + "- run: pip install x==1.0\n"), [("pip", "x", "1.0", f"{path}:2")], repr(mark))
            self.assertEqual(list(security.find_unread(path, f"- name: a{mark}  run: npx x\n")), [f"{path}:1"], repr(mark))  # YAML can read it as a line of its own
            self.assertEqual(list(security.find_unread(path, f"- run: npx x{mark}- run: npx y {reason}\n")), [f"{path}:1"], repr(mark))

    def test_a_question_if_programs_are_there_installs_nothing(self):
        path = ".github/workflows/example.yml"
        for command in ("which npx pnpm", "command -v npm npx >/dev/null", "command -v npx yarn pnpm", "which -a npx pnpm", "which npx pnpm && echo y", "if which npm pnpm; then echo y; fi", "which a.b npx pnpm", "which npx pnpm > log 2>&1", "(command -v npm npx)", "which npx pnpm || { echo \"1) install node\"; exit 1; }", "which npx pnpm; case y in y) echo z;; esac", "which npx pnpm || x=$(date)"):
            self.assertEqual(list(security.find_unread(path, f"- run: {command}\n")), [], command)
        for command in ("which npx pnpm && npx x", "which npx pnpm; npx x", "which npx pnpm || npx x", "which npx pnpm | npx x", "which npx pnpm & npx x", "command -v npx pnpm >/dev/null || npm ci", "which npx pnpm $(npx x)", "which npx pnpm `npx x`",
                        "which npx pnpm # npx x", "which npx && npx x", "command -v npx || npx x", "$(which npx pnpm) x", "$(command -v pnpm yarn | head -1) add x", "`which npx pnpm` x", '$(which pnpm yarn || echo "(none)") add x', '$(which bunx npx | grep -v "$(pwd)" | head -1) x', '$(echo ")"; which npx yarn) x', "$(case y in y) which npx yarn;; esac) x", "`(date); which npx yarn` x"):
            self.assertEqual(list(security.find_unread(path, f"- run: {command}\n")), [f"{path}:1"], command)
        self.assertEqual(list(security.find_unread(path, "- run: |\n    which npx pnpm\n    npx x\n")), [f"{path}:3"])
        self.assertEqual([item[:3] for item in security.read_command("which pip npm && pip install x", "file:1")], [("pip", "x", None)])

    def test_the_value_of_every_option_is_no_package(self):
        for option in ("--directory a", "--project a", "--global-option a", "--build-option a", "--no-editable-package a"):
            self.assertEqual([item[:3] for item in security.read_command(f"uv pip install {option} x==1.0 y", "file:1")], [("pip", "x", "1.0"), ("pip", "y", None)], option)
        for option in ("--audit-level high", "--script-shell bash", "--fetch-retry-factor 2", "--local-address 192.0.2.1", "--logs-dir a", "--logs-max 5", "--lockfile-version 3",
                       "--save-prefix a", "--scope @a", "--umask 022", "--user-agent a", "--auth-type web", "--ca a", "--cert a", "--key a"):
            for command in (f"npm install {option} x@1.0.0 y", f"npm {option} install x@1.0.0 y"):
                self.assertEqual([item[:3] for item in security.read_command(command, "file:1")], [("npm", "x", "1.0.0"), ("npm", "y", None)], command)

    def test_a_line_of_requirements_that_is_no_package_is_found(self):
        text = "# why\nx==1.0 \\\n    --hash=sha256:0\n\n-r other.txt\n--index-url https://example.com\n./y\n-e z  # privacy-copyright: ignore[LIB-3] made up\ndist/x.whl\nx.tar.gz ; y\ndist/y.whl  # privacy-copyright: ignore[LIB-3] made up\nz>=1\n"
        self.assertEqual(list(security.find_unread("a/requirements.txt", text)), [f"a/requirements.txt:{line}" for line in (5, 6, 7, 9, 10)])

    def test_a_source_in_the_environment_of_a_step_is_found(self):
        path = ".github/workflows/example.yml"
        self.assertEqual(list(security.find_unread(path, "- run: pip install x==1.0\n  env:\n    PIP_EXTRA_INDEX_URL: https://example.com\n")), [f"{path}:3"])

    def test_a_second_package_after_a_quoted_one_is_read(self):
        for command in ("pip install 'x==1.0; y' z", "pip install x==1.0 2>&1 z", "pip install x==1.0 &> log z", "pip install -tdir z", "bash -c 'pip install x==1.0' && bash -c 'pip install z'", "bash -c 'pip install x==1.0 ' && bash -c ' pip install z'"):
            self.assertIn(None, [item.version for item in security.read_command(command, "file:1")], command)

    def test_a_name_from_a_variable_has_no_exact_version(self):
        for command in ("npm install -g ${{ matrix.tool }}@1.0.0", "npm install $TOOL@1.0.0", "go install ${{ inputs.module }}@v1.0.0", "pip install $(cat x)==1.0", "npm install `cat x`@1.0.0", "npm install x@${{ vars.version }}"):
            self.assertEqual([item.version for item in security.read_command(command, "file:1") if item.name not in ("x",)][:1], [None], command)

    def test_a_local_file_is_no_package(self):
        for command in ("pip install dist/x.whl", "pip install x.tar.gz", "npm install x.tgz"):
            self.assertEqual(list(security.read_command(command, "file:1")), [], command)
        for command in ("npm install a/x", "npm install @a/x", "go install x.zip", "pip install git+https://example.com/x.zip"):
            self.assertEqual([item.version for item in security.read_command(command, "file:1")], [None], command)

    def test_a_command_in_a_value_is_read_too(self):
        path = ".github/workflows/example.yml"
        for command in ("pip install --target $(npx x) y==1.0", "npm --prefix $(npx x) install y@1.0.0", "npm --prefix `npm ci` install y@1.0.0"):
            self.assertEqual(list(security.find_unread(path, f"- run: {command}\n")), [f"{path}:1"], command)
        self.assertIn("z", [item.name for item in security.read_command("pip install --target $(pip install z) y==1.0", "file:1")])

    def test_a_false_alarm_needs_a_reason(self):
        path, comment = ".github/workflows/example.yml", "- run: npx x # privacy-copyright: ignore[LIB-3]"
        self.assertEqual(list(security.find_unread(path, comment + " made up\n")), [])
        self.assertEqual(list(security.find_unread(path, comment + "\n")), [f"{path}:1"])
        several = "- run: |\n    echo y && \\\n    npx x # privacy-copyright: ignore[LIB-3]%s\n    npx y\n"
        self.assertEqual(list(security.find_unread(path, several % " made up")), [f"{path}:4"])
        self.assertEqual(list(security.find_unread(path, several % "")), [f"{path}:2", f"{path}:4"])

    def test_requirements(self):
        text = "# comment\nfirst==1.0 \\\n    --hash=sha256:0\nsecond>=2 ; python_version > '3'\n"
        self.assertEqual(self.read("requirements.txt", text),
                         [("pip", "first", "1.0", "requirements.txt:2"), ("pip", "second>=2", None, "requirements.txt:4")])

    def test_only_a_normal_line_break_counts_for_a_line_of_requirements(self):
        for mark in ("\u2028", "\u2029", "\x85", "\x0c", "\x0b", "\r"):
            self.assertEqual(self.read("a/requirements.txt", f"# a{mark}b\nx==1.0\n"), [("pip", "b", None, "a/requirements.txt:1"), ("pip", "x", "1.0", "a/requirements.txt:2")], repr(mark))  # pip reads b too
        self.assertEqual(self.read("a/requirements.txt", "# a\r\nx==1.0\r\n"), [("pip", "x", "1.0", "a/requirements.txt:2")])

    def test_a_line_of_requirements_behind_another_kind_of_line_break_is_found(self):
        path, reason = "a/requirements.txt", "# privacy-copyright: ignore[LIB-3] made up"
        for mark in ("\u2028", "\u2029", "\x85", "\x0c", "\x0b", "\r"):
            for line, is_found in ((f"# a{mark}-r other.txt", True), (f"# a{mark}--index-url https://example.com", True), (f"x==1.0{mark}-e .", True), (f"# a{mark}dist/x.whl", True), (f"{reason}{mark}-r other.txt", True), (f"-r other.txt{mark}{reason}", True),
                                   (f"-r a.txt{mark}-r b.txt", True), (f"# a{mark}-r other.txt {reason}", False), (f"# a{mark}x==1.0", False), (f"x==1.0{mark}# a", False), (f"x==1.0 \\{mark}    --hash=sha256:0", False)):
                with self.subTest(line=line):
                    self.assertEqual(list(security.find_unread(path, f"# why\n{line}\ny==1.0\n")), [f"{path}:2"] if is_found else [])
        self.assertEqual(list(security.find_unread(path, "# a\r\n\r\nx==1.0\r\n-r other.txt\r\n")), [f"{path}:4"])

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
    def check(self, codes, dependencies=False, files=()):
        """Run all parts with the prepared exit code of each tool."""
        def run_command(command, **_):
            return mock.Mock(returncode=codes.get(command[0], 0))

        output = io.StringIO()
        with mock.patch("shutil.which", side_effect=lambda name: name if codes.get(name) != "absent" else None), \
                mock.patch("subprocess.run", side_effect=run_command), mock.patch.object(security, "read_files", return_value=files), \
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

    def test_a_command_that_cannot_be_read_blocks(self):
        code, output = self.check({}, files=[(".github/workflows/a.yml", "steps:\n  - run: npx x\n")])
        self.assertEqual(code, 1)
        self.assertIn("[blocks the merge] .github/workflows/a.yml:2: ", output)
        self.assertIn("Findings that block the merge: Install commands.", output)

    def test_a_broken_file_is_never_a_pass(self):
        code, output = self.check({}, files=[("a/dependencies.json", "{")])
        self.assertEqual(code, 2)
        self.assertIn("Not checked: JSONDecodeError", output)
        self.assertIn("repair it: Install commands, Dependencies.", output)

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
