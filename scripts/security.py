"""Look for secrets in the changes since a commit, and for unsafe code, workflows and dependencies in the repo.

Usage: security.py [--base <commit>]

Exit code: 0 if nothing blocks the merge, 1 if a finding does, 2 if the check itself failed.
The workflow .github/workflows/security.yml runs it. See docs/rules/releases.rule.md.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Callable, Collection, Dict, FrozenSet, Iterable, Iterator, List, NamedTuple, Optional, Tuple

# The lowest severity that blocks the merge. A secret always blocks it.
BLOCKS_FROM = "medium"
LEVELS = ("low", "medium", "high", "critical")


class SecurityError(Exception):
    """The check could not be done. Says what is wrong and what to do."""


class Tool(NamedTuple):
    title: str
    command: List[str]
    found: FrozenSet[int]  # the exit codes that mean "a finding", any other one except 0 is a failure
    advice: str


class Dependency(NamedTuple):
    ecosystem: str
    name: str
    version: Optional[str]  # None: it is not pinned to one exact version
    place: str

    @property
    def key(self) -> Tuple[str, str, Optional[str]]:
        return self.ecosystem, self.name, self.version


class Advisory(NamedTuple):
    severity: str
    address: str
    summary: str
    repaired_in: Optional[str]
    malware: bool

    @property
    def blocks(self) -> bool:
        return self.malware or self.severity not in LEVELS or LEVELS.index(self.severity) >= LEVELS.index(BLOCKS_FROM)


Ask = Callable[[Dependency], List[Advisory]]

# An old version with known problems, and malware. If the database does not report both, no other answer can be trusted.
KNOWN_UNSAFE = Dependency("npm", "@anthropic-ai/claude-code", "1.0.0", "self-test")
# Every version is malware: https://github.com/advisories/GHSA-5qp4-hqhx-c3q8. Only ask about it, never install it.
KNOWN_MALWARE = Dependency("npm", "opsie", "1.0.0", "self-test")

# Options with a value that is no package. An option that names another place to load from, or a file with versions, is not here, see OTHER_SOURCE.
VALUE_OPTIONS = {
    "npm": ("--prefix", "-C", "--workspace", "-w", "--cache", "--tag", "--loglevel", "--omit", "--include", "--before",
            "--fetch-retries", "--min-release-age", "--fetch-timeout", "--fetch-retry-mintimeout", "--fetch-retry-maxtimeout", "--maxsockets", "--cpu", "--os", "--libc", "--cafile", "--proxy", "--https-proxy", "--noproxy",
            "--node-options", "--install-strategy", "--location", "--depth", "--access", "--otp",
            "--audit-level", "--script-shell", "--fetch-retry-factor", "--local-address", "--logs-dir", "--logs-max", "--lockfile-version", "--save-prefix",
            "--scope", "--umask", "--user-agent", "--auth-type", "--ca", "--cert", "--key"),
    "pip": ("-d", "--dest", "-w", "--wheel-dir", "-t", "--target", "--root", "--prefix", "--src", "--report", "--log", "--cache-dir", "--cert", "--client-cert",
            "--platform", "--python-version", "--implementation", "--abi", "--only-binary", "--no-binary", "--python", "--proxy", "--trusted-host",
            "--timeout", "--default-timeout", "--retries", "--resume-retries", "--python-platform", "--torch-backend", "--color", "--prerelease", "--python-preference", "-P", "--upgrade-package", "--reinstall-package", "--refresh-package", "--no-build-package", "--no-binary-package", "--exclude-newer-package",
             "--index-strategy", "--resolution", "--exclude-newer", "--link-mode",
             "--progress-bar", "--upgrade-strategy", "--exists-action", "--root-user-action", "-C", "--config-settings",
            "--use-feature", "--use-deprecated", "--extra", "--keyring-provider", "--excludes", "--config-setting", "--config-settings-package", "--fork-strategy", "--upgrade-group",
            "--no-build-isolation-package", "--no-sources-package", "--allow-insecure-host", "--directory", "--project", "--global-option", "--build-option", "--no-editable-package"),
    "go": ("-C", "-tags", "-ldflags", "-gcflags", "-asmflags", "-mod", "-modfile", "-overlay", "-pkgdir", "-toolexec", "-p"),
}
VALUE = r"\$\{\{(?:(?!\}\}).)*\}\}|\$\([^()]*\)|`[^`]*`"  # what the shell or GitHub fills in
TEXT = rf"""(?:{VALUE}|"[^"]*"|'[^']*'|(?!\$\{{\{{|\$\()[^\s&|;"'`])+"""
QUOTED_WORD = r"""(?<!\S)(?:"[^"]*"|'[^']*')(?!\S)"""  # it can hold a separator, such as in "x==1.0; python_version>'3'"
PIP_OTHER = "show|list|uninstall|freeze|check|config|cache|index|inspect|hash|debug|search|help"
NPM_SCRIPTS = "run|run-script|test|start|stop|restart"  # what follows them installs nothing


def write_options(program: str, commands: str) -> str:
    """Write the pattern for what can be between a program and its command: options, each with or without a value. The value of an unknown option is none of the commands."""
    known = rf"(?:{'|'.join(VALUE_OPTIONS[program])})\s"
    return rf"(?:\s+{known}\s*{TEXT}|\s+(?!{known})-{TEXT}(?:\s+(?!(?:{commands})\s|[-#]){TEXT})?)*?\s+"


NPM = r"\bnpm" + write_options("npm", f"{NPM_SCRIPTS}|install|i")
PIP_NAME = r"(?:\b|(?<=\s-m))pip(?:\d+(?:\.\d+)*)?"  # also the name with a version, such as pip3.13
PIP = PIP_NAME + write_options("pip", f"{PIP_OTHER}|install|download|wheel") + "(?:install|download|wheel)"
GO = r"\bgo" + write_options("go", "install|run|get")
INSTALL = re.compile(rf"({NPM}(?:install|i)|{PIP}|{GO}install)(?![\w-])((?:\s(?:{VALUE}|{QUOTED_WORD}|[^&|;#])*)?)")
# The same with anything in between, such as $(...) inside $(...). What INSTALL does not match of it cannot be read.
LOOSE_INSTALL = re.compile(rf"\bnpm\s+[\"']?[-$](?:(?!\s(?:{NPM_SCRIPTS})\s|\s\#)[^&|;])*?\s(?:install|i|add)(?![\w-])|{PIP_NAME}\s+[\"']?[-$](?:(?!\s(?:{PIP_OTHER})\s|\s\#)[^&|;])*?\s(?:install|download|wheel)(?![\w-])")
NPM_OTHER = (r"exec|x|add|audit\s+fix|dedupe|ddp|find-dupes|ins|inst|insta|instal|isnt|isnta|isntal|isntall|udpate"
             "|ci|ic|clean-install|install-clean|isntall-clean|install-test|install-ci-test|cit|clean-install-test|sit")
NPM_WORDS = "in|it|up|update|upgrade"  # also words of a sentence, so without an option they count only where a command starts
WRAPPER = r"\b(?:sudo|env|time|timeout|nice|nohup|corepack|exec|command(?!\s+-[vV])|xargs)\s+(?:(?:-\S+(?:\s+(?!npm\b|echo\b|printf\b)[\w.]+)?|\d\S*|\w+=\S*)\s+)*"
COMMAND_START = rf"(?:^|[&|;()!`{{]|\brun:|\s-[a-z]*c\s|\b(?:if|elif|while|until|then|do|else)\s|{WRAPPER}|(?<!\S)[A-Za-z_]\w*=(?!=)\S*\s)\s*[\"']?(?:[\w.~$/-]*/)?"
# Other ways to install, which read_command cannot read. The check privacy-copyright reports the same ones as LIB-3.
OTHER_INSTALL = re.compile(
    r"\b(?:npx|bunx|uvx|pipx)\s|\b(?:yarn|pnpm)\s+(?!(?:run|test|start|stop|restart|--version|-v)(?![\w-]))[^\s&|;#)}]|\buv(?:\s+-\S+(?:\s+(?!(?:pip|tool|add|run|sync)\s)[^\s-]\S*)?)*\s+(?:tool|add|run|sync|pip\s+sync)\b|\bpip-sync\b|\bgh ext(?:ensions?)? install\b|\bbun(?:\s+-\S+)*\s+(?:x|i|create|update)\b|\bgem i\b|\bbrew bundle\b|\b(?:apk|bun|poetry) add\b"
    r"|\b(?:brew|apt|apt-get|dnf|yum|snap|conda|bun|poetry|pipenv|cargo|gem|winget|choco|bundle|deno|composer|dotnet|luarocks|pdm|opam|cabal|mise|asdf|nuget)\b[^|;&]*\binstall\b|\bpipenv (?:sync|update|upgrade)\b"
    r"|\b(?:cargo (?:binstall|add|update)|conda (?:create|update|env create)|gem update|snap refresh)\b"
    r"|\b(?:apt|apt-get|apk|brew|dnf|yum|choco|winget|conda)(?:\s+-\S+)*\s+(?:upgrade|dist-upgrade|full-upgrade|reinstall)\b"
    r"|\b(?:bundle|pdm|deno) (?:add|update|sync)\b|\bdeno run\s[^|;&]*(?:https?|npm|jsr):|\bcomposer (?:global )?(?:require|update|create-project)\b|\bdotnet (?:restore\b|tool restore\b|add\s[^|;&]*\bpackage\b)"
    rf"|{GO}(?:run|get)\b|\b(?:ba|z)?sh <\("
    rf"|{NPM}(?:{NPM_OTHER})(?![\w-])|(?:{COMMAND_START}(?=npm)|(?=\bnpm\s+-)){NPM}(?:{NPM_WORDS})(?![\w-])"
    rf"|{COMMAND_START}{NPM}(?:init|innit|create|link|ln){write_options('npm', '')}[^\s&|;#\"'-]"  # with a name they load a package
    rf"|\bnpm\s+[\"']?\$(?:(?!\s(?:{NPM_SCRIPTS})\s)[^&|;])*?\s(?:{NPM_OTHER}|{NPM_WORDS})(?![\w-])"  # options from a variable
    rf"|\bnpm\s+-(?=[^&|;]*\$\([^()]*\()(?:(?!\s(?:{NPM_SCRIPTS})\s)[^&|;])*?\)\s+(?:{NPM_OTHER}|{NPM_WORDS})(?![\w-])"  # a value with $(...) inside $(...)
    rf"|{COMMAND_START}(?:yarn|pnpm)[\"']?\s*(?=[;&|)#]|$)"
    r"|\b(?:PIP_(?:EXTRA_)?INDEX_URL|UV_(?:DEFAULT_|EXTRA_)?INDEX(?:_URL)?|(?:PIP|UV)_(?:FIND_LINKS|(?:BUILD_)?CONSTRAINT|CONFIG_FILE)|PIP_REQUIREMENT|UV_OVERRIDE|npm_config_(?:registry|userconfig|globalconfig)|GOPROXY)[\"']?\s*[=:]"
    r"|\buv[\"']?\s(?:[^&|;]*\s)?[\"']?--config-file\b(?=[^&|;]*\sinstall\b)|\bgo[\"']?\s(?=[^&|;]*\binstall\s)(?:[^&|;]*\s)?[\"']?--?(?:modfile|overlay)\b"  # before the command too
    r"|\bGOFLAGS[\"']?\s*[=:].*-(?:modfile|overlay|insecure)"
    r"|\b(?:npm|pip[\d.]*)\s(?:[^&|;]*\s)?set\s(?:[^&|;]*(?:index-url|find-links)|(?:[^&|;]*\s)?[\"']?(?:@[\w.-]+:)?registry\b)"  # another source
    rf"|{PIP}\b[^|;&]*\s(?:-[qvUIhV]*r\s*|--requirement[ =])(?!\s*[\"']?(?:\$\{{\{{\s*github\.workspace\s*\}}\}})?(?:(?!://)\S)*requirements\.txt\b)"
    r"|\b(?:curl|wget)\b.*\|&?\s*(?:(?:\S*/)?(?:sudo|env)\s[^|]*)?(?:\S*/)?(?:(?:ba|da|z)?sh|python3?|perl|ruby|node)\b(?!\s+-[cm]\b)"
    rf"|{COMMAND_START}\$(?!\{{?\w*make)(?:\w+|\{{\{{[^{{}}]*\}}\}}|\{{\w+\}})[\"']?\s+(?:-\S+\s+)*(?:install|download)\b"  # a program from a variable
    r"|\b(?:(?:ba|da|z)?sh|python3?|perl|ruby|node|eval|source)\s[^|;&]*(?:\$\(|`|<\()\s*(?:curl|wget)\b"
    r"|\bdocker (?:run|pull)\b|\b(?:container|image):\s*\S|docker://", re.I)
FLAGS = "[qvUIhV]*"  # pip reads "-qr" as "-q -r"
# An option that names another place to load from, or a file with versions. npm and pip also read the first letters of a long one.
SOURCE_OPTIONS = {
    "npm": re.compile(r"--(?:(?:@[\w.-]+:)?reg|userc|globalc)[a-z]*"),
    "pip": re.compile(rf"--(?!index-s|extra$)(?:in|ext|default-i|cons|build-c|fi|group|over|config-f)[a-z-]*|-{FLAGS}[bicf]"),
}
OTHER_SOURCE = {
    "npm": re.compile(r"\s--(?:(?:@[\w.-]+:)?reg|userc|globalc)[a-z]*[\s=]"),
    "pip": re.compile(rf"\s--(?!index-s|extra[\s=])(?:in|ext|default-i|cons|build-c|fi|group|over|config-f)[a-z-]*[\s=]|\s-{FLAGS}[bicf]|\s--extra[\s=]*\S*(?:://|[$`])"),
}
SUBSTITUTION = re.compile(r"\$\(([^()]*)\)|`([^`]*)`")
QUESTION = re.compile(r"((?:^|[&|;(!`{]|\brun:)\s*(?:(?:if|elif|while|until|then|do|else|!)\s+)*)(?:command\s+-[vV]|which)\s+[\w-]+([\w.-]*(?:\s+[\w.-]+)*)")
KEY = r"""(\s*(?:-\s+)?)["']?%s["']?:"""
PROPERTY = re.compile(r"""^(\s*(?:-\s+)?)(?:[&!]\S*\s+)*(["']?[\w-]+["']?:)(?:\s+[&!]\S*)*(?=\s|$)""")  # an anchor or a tag of YAML before a key or its value
STEP_NAME = re.compile(KEY % "(?:name|run-name|description|if)" + r"\s+[^\s#&!]")  # without a value, it can be the name of a job
BLOCK = re.compile(KEY % r"[\w-]+" + r"\s*[|>][+\-\d]*\s*(?:#.*)?$")  # the lines below are one text
FOLDED = re.compile(r"""(\s*(?:-\s+)?)["']?run["']?:(?:\s*(>)[+\-\d]*\s*(?:\#.*)?$|(\s*)(?:\#.*)?$|\s+[^\s|>])""")  # YAML makes one line of the lines below
QUOTED_RUN = re.compile(r"""(\s*(?:-\s+)?["']?run["']?:\s*)(?:"((?:[^"\\]|\\.)*)"|'((?:[^']|'')*)')\s*(?:\#.*)?$""")
OPERATOR_AT_END = re.compile(r"(.*(?:\||&&))\s*(#.*)?$")
IGNORE = re.compile(r"privacy-copyright: ignore\[([A-Z]+-\d+)\][ \t]+(?!-->|\*/)\S")
REASON = re.compile(rf"""(?:\s|(?<=[;&|]))#(?:[^"'`]*|[^#]*){IGNORE.pattern}""")  # from the start of the comment. If a quote follows a "#", the "#" can be inside a text, so then only the last one counts
CLOSING = re.compile(r"(?:[\s;&)}]|(?:fi|done|esac)\b)*")  # what ends a block of the shell and is no command
# What stands between two commands, as group 1. Not the "|" of a pipe, not the "&" of a redirect, and not what GitHub fills in, a sign after a backslash or a link in quotes.
# In other quotes a separator counts, because they can hold commands, and to know for sure where they end the check would need a shell parser.
SEPARATOR = re.compile(r"""\\.|\$\{\{(?:(?!\}\}).)*\}\}|(?<![^\s=])(?:"[\w+.-]+://[^"\s]*"|'[\w+.-]+://[^'\s]*')|(&&|\|\||;|(?<![<>|])&(?!>))""")
READ_REQUIREMENT = re.compile(r"\s*(?:#|$)|[A-Za-z0-9]|\s*--hash=")
REDIRECT = re.compile(r"\d*(?:>>?|<)(.*)")
PACKAGES = {  # ecosystem, and how one exact version is written
    "npm": ("npm", re.compile(r"(@?[^@]+)@(\d+\.\d+\.\d+[\w.+-]*)")),
    "pip": ("pip", re.compile(r"([\w.-]+)(?:\[.*\])?==(\d+(?:\.\w+)*)")),
    "go": ("go", re.compile(r"([^@]+)@v(\d+\.\d+\.\d+[\w.+-]*)")),
}
GITHUB_CLI = re.compile(r'^VERSION = "([^"]+)"', re.MULTILINE)


def list_tools(base: str) -> List[Tool]:
    return [
        Tool("Secrets", ["betterleaks", "git", ".", f"--revision={base}..HEAD", "--include=merges,commit-messages",
                         "--redact", "--no-banner", "--no-color"], frozenset({1}),
             "Treat the secret as public: revoke it first. Then remove it from every commit of the branch, not only from the last one. "
             "If it is only an example, use a value that does not look real, such as 'example-token'."),
        Tool("Python code", ["bandit", "--recursive", ".", "--quiet", "--severity-level", BLOCKS_FROM], frozenset({1}),
             "Change the code. 'More Info' explains the problem. If the code is safe, write the reason next to it "
             "and add '# nosec <ID>' to the line."),
        Tool("Workflows", ["zizmor", ".", "--no-progress", "--min-severity", BLOCKS_FROM], frozenset({11, 12, 13, 14}),
             "Change the workflow. The link of the finding shows how. If it is safe, write the reason next to it "
             "and add '# zizmor: ignore[<name>]' to the line."),
    ]


def run_tool(tool: Tool, repo: Path) -> bool:
    """Show what the tool says. Return True if it found something."""
    program = shutil.which(tool.command[0])
    if program is None:
        raise SecurityError(f"{tool.command[0]} not found. The workflow security.yml shows how to install it.")
    code = subprocess.run([program, *tool.command[1:]], cwd=str(repo)).returncode
    if code != 0 and code not in tool.found:
        raise SecurityError(f"{tool.command[0]} failed with exit code {code}. This is not a finding: the check was not done.")
    return code != 0


def run(command: List[str], repo: Path) -> str:
    program = shutil.which(command[0])
    if program is None:
        raise SecurityError(f"{command[0]} not found. Install it first.")
    done = subprocess.run([program, *command[1:]], cwd=str(repo), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if done.returncode != 0:
        raise SecurityError(f"'{' '.join(command)}' failed:\n{done.stderr.decode('utf-8', 'replace').strip()}")
    return done.stdout.decode("utf-8", "replace")


def split_words(rest: str) -> List[str]:
    return re.findall(rf"""-[\w-]+="[^"]*"|-[\w-]+='[^']*'|{QUOTED_WORD}|(?:{VALUE}|\S)+""", rest)


def skip_value(words: List[str], position: int) -> int:
    """Give the position after a value. In quotes, it can have several words."""
    if position < len(words) and words[position][0] in "\"'" and words[position].count(words[position][0]) == 1:
        for end in range(position + 1, len(words)):
            if words[end].endswith(words[position][0]):
                return end + 1
    return position + 1


def read_words(program: str, rest: str) -> Tuple[List[str], List[str], bool]:
    """Give the packages and the requirements files that an install command names, and if it installs from a local path."""
    packages, files, has_path = [], [], False
    words, position = split_words(rest), 0
    while position < len(words):
        redirect = REDIRECT.fullmatch(words[position])
        word = words[position].strip("'\"")
        if word.count(")") > word.count("(") or word.count("`") % 2:
            word = word.rstrip(")`").rstrip("'\"")  # the end of a group around the command
        if program == "pip":
            word = word.split(";")[0].rstrip()  # without the condition
        position += 1
        if redirect:
            position += not redirect.group(1)  # the file
            continue
        if program == "pip" and re.fullmatch(f"-{FLAGS}r|--req[a-z]*", word):
            files.append(words[position].strip("'\"") if position < len(words) else "")
            position += 1
        elif word in VALUE_OPTIONS[program] or program == "pip" and re.fullmatch(f"-{FLAGS}[dwtCp]", word) or program in SOURCE_OPTIONS and SOURCE_OPTIONS[program].fullmatch(word):
            position = skip_value(words, position)
        elif program == "pip" and re.match(f"--ed[a-z]*=|-{FLAGS}e.", word):
            has_path = True
        elif program == "pip" and re.match(f"--req[a-z]*=|-{FLAGS}r", word):
            files.append(re.sub(f"^(?:--req[a-z]*=|-{FLAGS}r)", "", word).strip("'\""))
        elif word.startswith((".", "/")) or not word.startswith("-") and "://" not in word and program != "go" and (program == "pip" and "/" in word or re.search(r"\.(?:whl|zip|tgz|tar\.\w+)$", word)):
            has_path = True
        elif program == "npm" and word in ("true", "false") and position > 1 and words[position - 2].startswith("--"):
            continue  # the value of an option
        elif word and not word.startswith("-"):
            packages.append(word)
    return packages, files, has_path


def is_in_repo(name: str, paths: Optional[Collection[str]]) -> bool:
    """Say if a requirements file is one of the repo, which is read by itself. Without the paths of the repo, only its name counts."""
    name = re.sub("[\"']", "", name)
    name = re.sub(r"^(?:\$\{\{\s*github\.workspace\s*\}\}|\$\{?GITHUB_WORKSPACE\}?)/", "", name).rstrip(")`")
    if not name.endswith("requirements.txt") or re.search(r"^[/~]|://|[$`]", name):
        return False
    name = re.sub(r"^(?:\.{1,2}/)+", "", name)  # it is not known in which folder the command runs
    return paths is None or any(path == name or path.endswith(f"/{name}") for path in paths)


def leave_out_questions(text: str) -> str:
    """Leave out "which" and "command -v" with the names behind them: they only ask if programs are there.

    The answer inside $(...) or `...` can be the program that runs, so there only the first name is left out.
    To know for sure where they end, the check would need a shell parser. So everything behind their start counts as inside."""
    opening = re.search(r"\$\(|`", text)
    inside_from = opening.start() if opening else len(text)
    return QUESTION.sub(lambda found: f"{found.group(1)} " + (found.group(2) if found.end(1) > inside_from else ""), text)


def split_commands(text: str) -> List[str]:
    """Give the text, without a redirect that would look like the end of a command, and each command inside $(...) or `...` by itself too."""
    text = re.sub(r"&>>?|>&(?![\d-])", ">", re.sub(r"\d*[<>]&(?:\d+-?|-)", " ", text))
    text = re.sub(r"""(\bnpm\s[^&|;<>"']*)(?:\s\d*(?:>>?|<)\s*[^\s&|;()<>"']+)+""", r"\1", text)  # the file of a redirect is no package
    text = re.sub(r"""["']?(?:\$\(|`)\s*(?:which|command\s+-[vV])\s+([\w.-]+)\s*[)`]["']?""", r"\1", text)  # the program itself
    text = re.sub(r"""(["'])([^"'\s]*\b(?:npm|npx|yarn|pnpm|go|uv|uvx|bun|bunx|pipx|pipenv|poetry|conda|cargo|gem|brew|snap|apt|apt-get|apk|dnf|yum|gh|docker|pip[\d.]*))\1(?=\s)""", r"\2", text)  # a program in quotes
    text = leave_out_questions(text)
    return [text, *(first or second for first, second in SUBSTITUTION.findall(text))]


def read_installs(text: str, paths: Optional[Collection[str]] = None) -> Iterator[Tuple[str, List[str], bool]]:
    """Give the program and the packages of each install command, and if this is all that it installs."""
    for part in split_commands(text):
        for command, rest in INSTALL.findall(part):
            program = command.split()[0].rstrip("0123456789.")
            packages, files, has_path = read_words(program, rest)
            source = OTHER_SOURCE.get(program)
            has_other = has_path or source and source.search(re.sub("[\"']", "", command + rest)) or not all(is_in_repo(name, paths) for name in files)
            yield program, packages, bool(packages or files) and not has_other


def read_command(text: str, place: str) -> Iterator[Dependency]:
    """Find the packages that a shell command installs."""
    for program, packages, _ in read_installs(text):
        ecosystem, exact = PACKAGES[program]
        for word in packages:
            match = None if re.search("[$`]", word) else exact.fullmatch(word)  # what is in a variable is not known
            yield Dependency(ecosystem, *(match.groups() if match else (word, None)), place)


def is_unread(text: str, paths: Optional[Collection[str]] = None) -> bool:
    """Say if a shell command installs something in another way, without the name of a package, from a local path or from another source."""
    for part in split_commands(text):
        read = {found.start() for found in INSTALL.finditer(part)}
        if OTHER_INSTALL.search(part) or any(found.start() not in read for found in LOOSE_INSTALL.finditer(part)):
            return True
    return any(program != "go" and not is_all for program, _, is_all in read_installs(text, paths))


def count_indent(line: str) -> int:
    return len(line) - len(line.lstrip())


def leave_out_yaml_quotes(line: str) -> str:
    """Give the command of a "run" that is written in quotes, as the shell gets it."""
    found = QUOTED_RUN.match(line)
    if not found:
        return line
    key, double, single = found.groups()
    if double is None:
        return key + single.replace("''", "'")
    return key + re.sub(r"\\(.)", lambda escaped: {"n": " ; ", "t": " "}.get(escaped.group(1), escaped.group(1)), double)


def leave_out_names(text: str) -> Iterator[Tuple[int, str, int]]:
    """Give the number of each line of a workflow, the line, and a number that is the same for all lines of a script, or 0.

    YAML knows more line breaks than Git and GitHub do. Each one starts a new line here, but only a normal one counts for the number.
    What follows another one never ends a script. It only starts a new number for the script.
    Leave out the names, the descriptions and the conditions. In a script, such a line is a command."""
    name, block, script = -1, -1, 0  # the indent of the key, and the number of its script
    following, is_normal = 1, True
    for position, whole in enumerate(text.splitlines(keepends=True), 1):
        number, following = following, following + whole.endswith("\n")
        after_normal, is_normal = is_normal, whole.endswith("\n")
        line = "".join(whole.splitlines())
        if line.strip():
            name = name if count_indent(line) > name else -1
            if count_indent(line) <= block:
                found = None if after_normal else BLOCK.match(line)
                block, script = (-1, 0) if after_normal else (len(found.group(1)) if found else block, position)
        if name >= 0:
            continue
        if block < 0:
            line = PROPERTY.sub(r"\1\2", line)
            found = STEP_NAME.match(line)
            if found:
                name = len(found.group(1))
                continue
            found = BLOCK.match(line)
            block, script = (len(found.group(1)), position) if found else (-1, 0)
        yield number, line, script


class Command(NamedTuple):
    first: int  # the number of its first line
    last: str  # its last line, which can hold the reason
    text: str
    links: Tuple[Tuple[int, str, str], ...]  # the same for each part before a separator. A part can hold others, which come before it


def join_parts(text: str) -> Iterator[Command]:
    """Leave out names and lines that are only a comment, and join a command that goes on in the next line."""
    start, end, held, goes_on = 0, "", "", False
    links: List[Tuple[int, str, str]] = []
    link_start, link = 0, ""  # what follows the last operator at the end of a line
    part_start, part = 0, ""  # what follows the last separator
    script_of_held, after_operator, is_bare = 0, False, False
    repeated = 0  # how much of the held text is already there in both ways
    outer, inner, before = -1, 0, 0  # the indent of a folded "run", of the lines in its block (0 without ">"), and of the line before
    for number, line, script in leave_out_names(text):
        indent = count_indent(line)
        if after_operator and not line.strip():
            continue
        if after_operator and script != script_of_held:  # the script ends here
            yield Command(start, end, leave_out_yaml_quotes(held), tuple(links))
            start, held, goes_on, after_operator, links = 0, "", False, False, []
        ends = bool(line.strip()) and indent <= outer
        needs_more = OPERATOR_AT_END.match(held) if outer >= 0 else None  # then the shell goes on also after a line break
        if needs_more and needs_more.group(2):
            held += " ; " + needs_more.group(1)[repeated:]  # it is not sure if this is a comment, so read the line in both ways
            repeated = len(held)
        if held and not goes_on and (ends or not needs_more and (not line.strip() or inner and not indent == before == inner)):
            yield Command(start, end, leave_out_yaml_quotes(held), tuple(links))
            start, held, links = 0, "", []
        if ends and not held:
            outer = -1
        if not line.strip() and not held or line.lstrip().startswith("#"):
            continue
        if is_bare and re.match(KEY % r"[\w-]+" + r"(?:\s|$)|\s*-\s", line):
            outer = -1  # it was no command, but for example a job with the name "run"
        is_bare = False
        folded = FOLDED.match(line) if not held and outer < 0 else None
        if folded:
            outer, inner = len(folded.group(1)), 0
            if folded.group(2) or folded.group(3) is not None:  # the command starts in the next line
                inner, is_bare = (-1, False) if folded.group(2) else (0, True)
                continue
        inner, before = indent if inner < 0 else inner, indent
        if not held:
            script_of_held, repeated = script, 0
            link = part = ""
        rest = REASON.split(line.rstrip("\\"))[0]
        separators = [found.span() for found in SEPARATOR.finditer(rest) if found.group(1)] if script and outer < 0 else []
        if separators:
            (first_start, first_end), last_end = separators[0], separators[-1][1]
            if part.strip():  # it starts in a line before, so the reason of this line is only its own if nothing else follows
                last = line if CLOSING.fullmatch(rest[first_end:]) else end
                links.append((part_start, last, part + " " + rest[:first_start]))
                links.append((link_start, last, link + " " + rest[:first_start]))
                links.append((number, line, rest[first_end:last_end]))
                link = link if rest[:first_start].strip() else ""
            else:
                links.append((number, line, rest[:last_end]))
            part, rest = "", rest[last_end:]
        part_start, part = part_start if part.strip() else number, part + " " + rest
        link_start, link = link_start if link else number, link + " " + line.rstrip("\\")
        start, end, held = start or number, line, held + " " + line.rstrip("\\")
        operator = None if outer >= 0 or not script or BLOCK.match(line) else OPERATOR_AT_END.match(line.rstrip("\\"))  # after an operator, a backslash changes nothing
        after_operator = operator is not None
        if operator and operator.group(2):
            held += " ; " + operator.group(1)  # it is not sure if this is a comment, so read the line in both ways
            link += " ; " + operator.group(1)
            part += " ; " + operator.group(1)
        if operator and not re.search(r"(?<!\|)\|$", operator.group(1)):  # the parts of a pipe belong together
            links.append((link_start, line, link))
            link = part = ""
        goes_on = line.endswith("\\") or after_operator
        if not goes_on and outer < 0:
            yield Command(start, end, leave_out_yaml_quotes(held), tuple(links))
            start, held, links = 0, "", []
    if held:
        yield Command(start, end, leave_out_yaml_quotes(held), tuple(links))


def join_lines(text: str) -> Iterator[Tuple[int, str]]:
    """Give each command as one line, with the number of its first line."""
    return ((command.first, command.text) for command in join_parts(text))


def read_skill_commands(text: str) -> List[str]:
    """Read the commands that a skill starts to install a tool."""
    return [" ".join(item.get("install", [])) for item in json.loads(text)["dependencies"]]


def read_requirement(line: str) -> str:
    return f"pip install {re.split('[ ;]', line)[0]}"


def read_file(path: str, text: str) -> Iterator[Dependency]:
    name = path.rsplit("/", 1)[-1]
    if path.startswith(".github/") and name.endswith((".yml", ".yaml")):
        for number, line in join_lines(text):
            yield from read_command(line, f"{path}:{number}")
    elif name == "dependencies.json":
        for command in read_skill_commands(text):
            yield from read_command(command, path)
    elif name.endswith("requirements.txt"):
        for number, line in enumerate(text.split("\n"), 1):
            for piece in line.splitlines():  # pip knows more line breaks than Git and GitHub do
                if piece[:1].isalnum():
                    yield from read_command(read_requirement(piece), f"{path}:{number}")
    elif name == "github_cli.py":
        version = GITHUB_CLI.search(text)
        yield Dependency("go", "github.com/cli/cli/v2", version.group(1) if version else None, path)


def has_reason(rule: str, line: str) -> bool:
    return rule in IGNORE.findall(line)


def is_ignored(rule: str, text: str, number: int) -> bool:
    return has_reason(rule, text.split("\n")[number - 1])


def find_unread(path: str, text: str, paths: Optional[Collection[str]] = None) -> Iterator[str]:
    """Give the place of every install command that read_command cannot read. The paths are those of all files of the repo."""
    if path.startswith(".github/") and path.endswith((".yml", ".yaml")):
        for command in join_parts(text):
            if not is_unread(command.text, paths):
                continue
            if not has_reason("LIB-3", command.last):  # in a line before it, a comment breaks most commands
                yield f"{path}:{command.first}"
                continue
            reported = 0
            for first, last, link in command.links:  # one reason is not enough for what was added before it. A part around a reported one says nothing new
                if first > reported and is_unread(link, paths) and not has_reason("LIB-3", last):
                    yield f"{path}:{first}"
                    reported = first
    elif path.endswith("requirements.txt"):
        for number, line in enumerate(text.split("\n"), 1):
            # pip knows more line breaks than Git and GitHub do, so each piece needs its own reason
            if any((not READ_REQUIREMENT.match(piece) or piece[:1].isalnum() and is_unread(read_requirement(piece))) and not has_reason("LIB-3", piece) for piece in line.splitlines()):
                yield f"{path}:{number}"
    elif path.rsplit("/", 1)[-1] == "dependencies.json":
        yield from (path for command in read_skill_commands(text) if is_unread(command, paths))


def read_files(repo: Path, commit: str) -> Iterator[Tuple[str, str]]:
    """Give the path and the text of every file that can install something."""
    for path in run(["git", "ls-tree", "-r", "-z", "--name-only", commit], repo).split("\0"):
        if path.startswith(".github/") or path.endswith(("dependencies.json", "requirements.txt", "github_cli.py")):
            yield path, run(["git", "show", f"{commit}:{path}"], repo)


def read_dependencies(repo: Path, commit: str) -> List[Dependency]:
    """Read what the repo and the skills use from outside. zizmor looks at the actions, so they are not here."""
    found: Dict[Tuple[str, str, Optional[str]], Dependency] = {}
    for path, text in read_files(repo, commit):
        for dependency in read_file(path, text):
            found.setdefault(dependency.key, dependency)
    return list(found.values())


def ask_github(repo: Path) -> Ask:
    """The GitHub Advisory Database knows the packages of all ecosystems that we use. It reports malware only if asked for that type."""
    def ask(dependency: Dependency) -> List[Advisory]:
        found: List[Advisory] = []
        for kind in ("reviewed", "malware"):
            answer = json.loads(run(["gh", "api", "--method", "GET", "advisories", "-f", f"type={kind}", "-f", f"ecosystem={dependency.ecosystem}",
                                     "-f", f"affects={dependency.name}@{dependency.version}", "-F", "per_page=100"], repo))
            found += [read_advisory(item, dependency.name) for item in answer if not item.get("withdrawn_at")]
        return found

    return ask


def read_advisory(item: Dict[str, object], name: str) -> Advisory:
    versions = [part.get("first_patched_version") for part in item.get("vulnerabilities") or []
                if (part.get("package") or {}).get("name") == name]
    return Advisory(str(item["severity"]), str(item["html_url"]), str(item["summary"]), next(filter(None, versions), None),
                    item["type"] == "malware")


def check_commands(files: Iterable[Tuple[str, str]]) -> bool:
    """Show every install command that cannot be read. Return True if there is one."""
    files = list(files)
    paths = [path for path, _ in files]
    places = [place for path, text in files for place in find_unread(path, text, paths)]
    for place in places:
        print(f"{describe(True)} {place}: this check cannot read what is installed here, so it is not checked for known problems.")
    return bool(places)


def check_dependencies(dependencies: List[Dependency], ask: Ask) -> bool:
    """Show every unsafe dependency, also one that was there before the change. Return True if one blocks the merge."""
    for known, malware in ((KNOWN_UNSAFE, False), (KNOWN_MALWARE, True)):
        if not any(advisory.malware == malware for advisory in ask(known)):
            raise SecurityError(f"The GitHub Advisory Database does not report {known.name} {known.version}, which "
                                f"{'is malware' if malware else 'has known problems'}. So its other answers cannot be trusted.")
    blocked = False
    for dependency in dependencies:
        if dependency.version is None:
            blocked = True
            print(f"{describe(True)} {dependency.place}: {dependency.name} has no exact version, so it cannot be checked. Pin one.")
            continue
        for advisory in ask(dependency):
            blocked = blocked or advisory.blocks
            print(f"{describe(advisory.blocks)} {dependency.place}: {dependency.name} {dependency.version}, "
                  f"{'malware, ' if advisory.malware else ''}severity {advisory.severity}: {advisory.summary}\n"
                  f"  {describe_repair(advisory)} {advisory.address}")
    print(f"{len(dependencies)} dependencies checked for known problems and for malware.")
    return blocked


def describe_repair(advisory: Advisory) -> str:
    if advisory.malware:
        return "Remove the package, do not only change the version."
    return f"Use {advisory.repaired_in} or newer." if advisory.repaired_in else "There is no repaired version: use something else."


def describe(blocks: bool) -> str:
    return "[blocks the merge]" if blocks else "[does not block: low severity]"


def check(repo: Path, base: str, ask: Ask) -> int:
    """Run every part, also after a finding, so one run shows them all."""
    found, failed = [], []

    def run_part(title: str, part: Callable[[], bool], advice: str) -> None:
        print(f"\n== {title} ==", flush=True)
        try:
            if part():
                found.append(title)
                print(f"What to do: {advice}", flush=True)
            else:
                print("Nothing that blocks the merge.", flush=True)
        except SecurityError as error:
            failed.append(title)
            print(f"Not checked: {error}", flush=True)
        except Exception as error:  # for example a file that is not valid. The other parts still run.
            failed.append(title)
            print(f"Not checked: {type(error).__name__}: {error}", flush=True)

    for tool in list_tools(base):
        run_part(tool.title, lambda tool=tool: run_tool(tool, repo), tool.advice)
    run_part("Install commands", lambda: check_commands(read_files(repo, "HEAD")),
        "Install it with npm, pip or go and one exact version. If the line is safe, write the reason at the end of the last line of the command: "
        "'# privacy-copyright: ignore[LIB-3] <reason>'. A dependencies.json has no comments.")
    run_part("Dependencies", lambda: check_dependencies(read_dependencies(repo, "HEAD"), ask),
        "Remove malware. For any other problem, use a version without it, or do without the dependency.")
    print()
    if found:
        print(f"Findings that block the merge: {', '.join(found)}.")
    if failed:
        print(f"Not checked, start the check again or repair it: {', '.join(failed)}.")
    if not found and not failed:
        print("No finding blocks the merge.")
    return 1 if found else 2 if failed else 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Look for secrets in the changes since a commit, and for unsafe code, workflows and dependencies in the repo.")
    parser.add_argument("--base", default="origin/master", help="the commit that the change starts from, origin/master by default")
    repo = Path(__file__).resolve().parents[1]
    return check(repo, parser.parse_args().base, ask_github(repo))


if __name__ == "__main__":
    sys.exit(main())
