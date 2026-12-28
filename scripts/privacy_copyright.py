"""Look for sensitive information, libraries and copied parts in the changes since a commit.

Usage: privacy_copyright.py [--base <commit>] [--tip <commit>] [--event <file>]

--event is the file with the pull request that GitHub gives to a workflow. Without it, there is no title and no description to check.
The environment variable PRIVATE_NAMES holds the private names, one name or link in each line. Without it, they are not checked.

Exit code: 0 if nothing blocks the merge, 1 if a finding does, 2 if the check itself failed.
The log never repeats what was found, because everyone can read it.
The workflow .github/workflows/privacy-copyright.yml runs it. See docs/rules/privacy-copyright.rule.md.
"""
import argparse
import ast
import html
import importlib.util
import io
import ipaddress
import json
import keyword
import os
import re
import struct
import subprocess
import sys
import tokenize
import unicodedata
from pathlib import Path
from typing import Callable, Dict, Iterable, Iterator, List, NamedTuple, Optional, Set, Tuple
from urllib.parse import quote, unquote

import security
from security import Dependency, SecurityError

Finding = Tuple[str, str]  # the rule, and the place
Line = Tuple[str, str]  # the place, and the text
Name = Tuple[str, ...]  # the words of a private name
AskLicense = Callable[[Dependency], str]

# What each rule finds, and what to do.
RULES = {
    "PRIV-1": ("An email address.", "Use one of example.com, or the private address of GitHub for a commit."),
    "PRIV-2": ("A phone number.", "Remove it."),
    "PRIV-3": ("The number of an identity paper.", "Remove it."),
    "PRIV-4": ("A Vietnamese tax number.", "Remove it."),
    "PRIV-5": ("The number of a bank card or a bank account.", "Remove it."),
    "PRIV-6": ("A date of birth.", "Remove it."),
    "PRIV-7": ("A postal address.", "Remove it."),
    "PRIV-8": ("A Vietnamese full name.", "Use a name such as 'Nguyễn Văn A'."),
    "PRIV-9": ("A vehicle plate.", "Remove it."),
    "HOST-1": ("A home folder with the name of a user.", "Use a path inside the repo, or /home/user."),
    "HOST-2": ("The name of a computer.", "Remove it."),
    "HOST-3": ("An IP address.", "Use one for examples, such as 192.0.2.1."),
    "HOST-4": ("The name of an internal server.", "Use example.com."),
    "HOST-5": ("A link to the private wiki, chat, tracker or file of a team.", "Remove it."),
    "HOST-6": ("A ticket ID of another tracker.", "Use AB-1. If it is no ticket, add its capitals to NO_TICKETS in scripts/privacy_copyright.py."),
    "NAME-1": ("A name or a link on the list of the project owner.", "Remove it. Only the owner can change the list."),
    "FILE-1": ("A kind of file or a folder that this repo does not use, or a text that is not UTF-8.", "Remove it or save it as UTF-8. If the repo needs it, add it to KINDS in scripts/privacy_copyright.py."),
    "FILE-2": ("Hidden data in an image, or a broken image.", "Save the image again without author, place, date and comment."),
    "LIB-1": ("A library without an allowed license: MIT, Apache-2.0, BSD-2-Clause or BSD-3-Clause.",
              "Do without it. Only the project owner allows an exception."),
    "LIB-2": ("Python code that needs a package.", "Use only what Python itself has, see CODE-3."),
    "LIB-3": ("A library that this check cannot read.", "Install it with npm, pip or go and one exact version."),
    "LIB-4": ("A page or an image that loads something from another site.", "Put it into the repo, if it is ours."),
    "COPY-1": ("A license or copyright note of someone else.", "Remove the copied part, and write your own."),
    "COPY-2": ("Words that name a source.", "Remove the copied part, and write your own. If nothing is copied, say it in another way."),
    "COPY-3": ("Hidden characters. They often come with text from a web page or a chat.", "Write the line again."),
    "COPY-4": ("Code that is the same as in Python itself, perhaps with other names.", "Import it, or write your own."),
    "COPY-5": ("The description does not say where the content comes from.",
               "Add to the notes: '- **Origin:** Written for this project. Copy check: <the result>'."),
}
SHORTEST_NAME = 3
NEVER_IGNORED = {"NAME-1"}  # a comment would tell everyone that the name is private

ALLOWED_LICENSES = {
    "mit", "mit license", "the mit license",
    "apache-2.0", "apache 2.0", "apache license 2.0", "apache license, version 2.0",
    "bsd-2-clause", "bsd 2-clause", "bsd-3-clause", "bsd 3-clause",
}
# Decided by the project owner on 2026-12-27. It is not open source, but only the workflows use it to check the plugin, and no code
# of it is in sb. The text is what npm gives as the license. If it changes, the exception ends.
LICENSE_EXCEPTIONS = {("npm", "@anthropic-ai/claude-code"): "SEE LICENSE IN README.md"}

KINDS = {".md", ".py", ".json", ".yml", ".html", ".svg", ".png", ".txt"}
FILES_WITHOUT_KIND = {"LICENSE", "CNAME", ".gitignore", ".nojekyll"}
FOLDERS_OF_OTHERS = {"node_modules", "vendor", "third_party", "site-packages", "dist", "build"}
UNREAD_PACKAGE_FILES = {"package.json", "package-lock.json", "npm-shrinkwrap.json", "composer.json", "setup.py"}
PARTS_THAT_DRAW = {b"IHDR", b"PLTE", b"IDAT", b"IEND", b"tRNS", b"gAMA", b"cHRM", b"sRGB", b"sBIT", b"bKGD", b"pHYs"}
SUBMODULE = "160000"

IGNORE = re.compile(r"privacy-copyright: ignore\[([A-Z]+-\d+)\][ \t]+(?!-->|\*/)\S")
START, END = r"(?<![\w.+-])", r"(?![\w-])"
EMAIL = re.compile(r"[\w.+-]+@(?:[\w-]+\.)+[a-z]{2,}", re.I)
NO_PERSON = re.compile(r"@(?:.*\.)?example\.(?:com|org|net)$|@users\.noreply\.github\.com$|^noreply@(?:anthropic|github)\.com$|^support@github\.com$|^git@github\.com$|@\d+x\.(?:png|jpg|webp)$|\.(?:example|test|invalid)$", re.I)
PHONE = re.compile(START + r"(?:(?:\+84|0084)\)?[ .-]?(?:\(0\))?[ .-]?(?:[35789]\d|2\d{1,2})(?:[ .-]?\d){7,8}"
                   r"|0(?:[35789]\d|2\d{1,2})(?:[ .-]?\d){7,8}|\(0\d{2,3}\)(?:[ .-]?\d){6,8}"
                   r"|\+(?!84)[1-9]\d{0,2}[ .-]?\(?\d{1,4}\)?(?:[ .-]?\d){6,9})" + END)
SERVICE_PHONE = re.compile(r"(?:hotline|phone|\btel\b|\bcall\b|\bgọi\b|tổng đài|điện thoại)\D{0,20}1[89]00[ .-]?\d{4}" + END, re.I)
CITIZEN = re.compile(START + r"0\d{2}(?:[0-3]\d{8}|([ .])[0-3]\d{2}\1\d{3}\1\d{3})" + END)
PAPER_WORD = re.compile(r"cmnd|chứng minh|passport|hộ chiếu|identity card|căn cước|cccd|bhxh|bảo hiểm xã hội|social (?:security|insurance)", re.I)
PAPER = re.compile(START + r"(?:[A-Z]\d{7,8}|\d{9,10}|\d{3}-\d{2}-\d{4})" + END)
TAX = re.compile(START + r"\d{10}(?:-\d{3})?" + END)
TAX_WORD = re.compile(r"\bmst\b|mã số thuế|\btax\b", re.I)
CARD = re.compile(r"(?<![\w.+])(?=(\d{4}[ -]\d{4}[ -]\d{4}[ -]\d{4})(?!\w)((?:[ -]\d{3})?)(?!\w)|(3\d{3}[ -]\d{6}[ -]\d{5}|\d{13,19})(?!\w))")
CARD_START = re.compile(r"4|5[1-5]|2[2-7]|3[47]|35|6|9704")
IBAN = re.compile(r"\b[A-Z]{2}\d{2}(?: ?[A-Z0-9]{4}){3,7}(?: ?[A-Z0-9]{1,3})?\b")
ACCOUNT_WORD = re.compile(r"\bstk\b|số tài khoản|account (?:number|no\b)|bank account", re.I)
ACCOUNT = re.compile(START + r"\d(?:[ -]?\d){7,18}" + END)
BIRTH_WORD = re.compile(r"date of birth|birthday|\bdob\b|ngày sinh|sinh ngày", re.I)
DATE = re.compile(r"\b(?:\d{1,2}[/.-]\d{1,2}[/.-]\d{4}|\d{4}-\d\d-\d\d)\b")
# In the last range, capitals and small letters take turns.
CAPITAL_LETTERS = "A-ZÀ-ÖØ-ÞĂĐĨŨƠƯ" + "".join(map(chr, range(0x1EA0, 0x1EFA, 2)))
CAPITAL, SMALL = f"[{CAPITAL_LETTERS}]", f"[{CAPITAL_LETTERS.lower()}]"
ADDRESS_WORD = re.compile(rf"\b(?i:số|số nhà|ngõ|hẻm|đường|phố|thôn|ấp|phường|xã|thị trấn|quận|huyện|thành phố) *(?:{CAPITAL}|\d)|\b(?:P|Q|TP)\. ?(?:{CAPITAL}|\d)|\b(?:Street|Ward|District|City)\b")
FAMILY = "Nguyễn|Nguyen|Trần|Tran|Lê|Phạm|Pham|Hoàng|Hoang|Huỳnh|Huynh|Phan|Vũ|Võ|Đặng|Dang|Bùi|Bui|Đỗ|Hồ|Ngô|Dương|Lý"
FAMILY_WITH_MIDDLE = "Le|Vo|Vu|Do|Ngo|Ho|Duong|Ly"  # also words of other languages, so only with a common middle name
# Common words with a family name in them, such as "file" and "reason". If the other word is also used as a given name, leave them out.
WORDS_THAT_START_LIKE_A_NAME = "Hồ Sơ|Hồ Bơi|Hồ Nước|Hồ Tiêu|Dương Xỉ|Dương Cực|Lý Do|Vũ Khí|Hoàng Hôn"
WORDS_THAT_END_LIKE_A_FAMILY = "Quản Lý|Xử Lý|Trợ Lý|Địa Lý|Vật Lý"
NO_NAME = rf"(?!(?:{WORDS_THAT_START_LIKE_A_NAME}|{WORDS_THAT_START_LIKE_A_NAME.upper()})(?!\w))"
NO_FAMILY = "".join(f"(?<!{word})(?<!{word.upper()})" for word in WORDS_THAT_END_LIKE_A_FAMILY.split("|"))
PERSON = re.compile(rf"\b(?:{FAMILY_WITH_MIDDLE}) (?:Van|Thi) {CAPITAL}{SMALL}*(?!\w)|\b{NO_NAME}(?:{FAMILY}){NO_FAMILY}(?: {CAPITAL}{SMALL}*){{1,3}}(?!\w)|\b{NO_NAME}(?:{FAMILY.upper()}){NO_FAMILY}(?: {CAPITAL}(?:{CAPITAL}|{SMALL})+){{1,3}}(?!\w)(?! {CAPITAL}\b)")
PLATE = re.compile(r"\b\d{2}[A-ZĐ]\d?-\d{3}\.?\d{2}\b")
HOME = re.compile(r"(?:(?<![\w.-])(?:/mnt)?(?:/[a-z])?/(?:Users|home)/|(?i:[A-Z]:\\+Users\\+))([\w-]+(?:\.[\w-]+)*)")
NO_USER = {"user", "you", "name", "username", "runner", "alex", "shared", "public"}
COMPUTER = re.compile(r"\b(?:DESKTOP|LAPTOP)-[A-Z0-9]{7}\b|\b[\w-]+-MacBook\b|\b\w+@[\w-]+:[~/]\S*\$")
ADDRESS_OF_COMPUTER = re.compile(r"(?<![\w.])(?:\d{1,3}\.){3}\d{1,3}(?!\w|\.\d)")
ADDRESS_WITH_COLONS = re.compile(r"(?<![\w:.])[23][0-9a-f]{3}:[0-9a-f:]*:[0-9a-f:]*(?![\w:])", re.I)
NO_COMPUTER = re.compile(r"192\.0\.2\.|198\.51\.100\.|203\.0\.113\.|127\.|0\.0\.0\.0$|255\.")
INTERNAL = re.compile(r"(?<![\w@/.])(?!(?:self|cls|this)\.)(?:[a-z0-9-]+\.){2,}(?:internal|corp|intranet|intra|lan|local|home\.arpa)\b(?!\(|\.\w)"
                      r"|//(?:[a-z0-9-]+\.)+(?:internal|corp|intranet|intra|lan|local|home\.arpa)\b")
WORKSPACE = re.compile(r"\b[\w-]+\.(?:atlassian\.net|sharepoint\.com|slack\.com|notion\.site|zendesk\.com|my\.salesforce\.com)\b"
                       r"|\b(?:docs|drive)\.google\.com/\w|\b(?:notion\.so|linear\.app|trello\.com|figma\.com)/\w", re.I)
TICKET = re.compile(r"(?<![A-Za-z0-9.])([A-Z]{2}[A-Z0-9]{0,8})-\d{1,6}(?!\w)")
NO_TICKETS = {
    "BRANCH", "CODE", "COMMIT", "PUBLIC", "EVAL", "INSTALL", "ISSUE", "PR", "PROCESS", "RELEASE", "SKILL", "VALID", "WRITE",  # our rules
    "PRIV", "HOST", "NAME", "FILE", "LIB", "COPY",  # the rules of this check
    "AB",  # our example
    "AES", "AGPL", "BSD", "BY", "CVE", "CWE", "GPL", "GPT", "HTTP", "ISO", "LGPL", "MIT", "MPL", "PEP", "RFC", "RSA", "SA", "SHA", "TLS", "UTF",
}
LICENSE_NOTE = re.compile(r"copyright\s*\(c\)|copyright\b.{0,40}\b(?:19|20)\d\d\b|©|SPDX-(?:License|FileCopy)|all rights reserved|licen[sc]ed under (?:the|MIT|Apache|BSD|[AL]?GPL|MPL|CC)\b"  # privacy-copyright: ignore[COPY-1] the pattern itself
                          r"|GNU (?:Lesser |Affero )?General Public|Permission is hereby granted|Redistribution and use in source", re.I)  # privacy-copyright: ignore[COPY-1] the pattern itself
SOURCE_WORDS = re.compile(r"\b(?:copied|adapted|ported|borrowed|excerpted|reproduced) (?:verbatim )?from\b|\binspired by\b|\bcourtesy of\b"
                          r"|\bbased on (?:the )?(?:work|code|text) (?:of|by)\b|\bcredits? (?:to|goes to)\b|\boriginally (?:written|published) (?:by|in)\b"
                          r"|stackoverflow\.com|@author\b", re.I)  # privacy-copyright: ignore[COPY-2] the pattern itself
YEARS = re.compile(r"\b(?:19|20)\d\d(?:-(?:19|20)\d\d)?\b")
HIDDEN = re.compile("[\u00ad\u200b\u200c\u200e\u200f\u202a-\u202e\u2060-\u2064\u2066-\u2069\ufeff\U000e0000-\U000e007f]")
ORIGIN = re.compile(r"\*\*Origin:\*\*[ \t]*[^\s<].*\bCopy check:[ \t]*[^\s<]")

OTHER_INSTALL = re.compile(r"\b(?:npx|bunx|uvx|pipx|yarn|pnpm)\s|\buv (?:tool|add|run)\b|\bgh extension install\b|\bpip3?\.\d+ (?:install|download)\b|\bpip3? download\b|\b(?:apk|bun|poetry) add\b|\b(?:brew|apt|apt-get|dnf|yum|snap|conda|bun|poetry|cargo|gem|winget|choco)\b[^|;&]*\binstall\b"
                           r"|\bnpm (?:exec|x|ci|add)\b|\b(?:npm|pip3?) -[^|;&]*\s(?:install|i|add)\b|\bgo (?:run|get)\b|\b(?:ba|z)?sh <\("
                           r"|\bpip3? install\b[^|;&]*\s(?:-r\s*|--requirement[ =])(?!\s*\S*requirements\.txt\b)"
                           r"|\b(?:curl|wget)\b.*\|\s*(?:sudo\s[^|]*)?(?:\S*/)?(?:(?:ba|da|z)?sh|python3?|perl|ruby|node)\b(?!\s+-[cm]\b)|\bdocker (?:run|pull)\b|\b(?:container|image):\s*\S|docker://", re.I)
USES = re.compile(r"""\buses:\s*['"]?([\w.-]+/[\w.-]+)(?:/[^@\s]*)?@([^\s'"]+)""")
LOADED = re.compile(r"""<(?:script|iframe|img|image|feImage|use(?!-)|source|video|audio|track|embed|object)\b[^>]*\b(?:src|href|data|poster)\s*=\s*["']?(?:https?:)?//"""
                    r"""|\bsrcset\s*=\s*["'][^"']*//"""
                    r"""|<link\b(?=[^>]*\brel\s*=\s*["']?[^"'>]*\b(?:stylesheet|preload|modulepreload|icon)\b)[^>]*\bhref\s*=\s*["']?(?:https?:)?//"""
                    r"""|\bimport\b[^;"'<>]*["'](?:https?:)?//"""
                    r"""|@import\s+(?:url\()?["']?(?:https?:)?//|\burl\(["']?(?:https?:)?//""", re.I)

LONGEST_LICENSE_NAME = 100
PYTHON_MODULES = getattr(sys, "stdlib_module_names", None)  # Python 3.10 and newer
READ_REQUIREMENT = re.compile(r"\s*(?:#|$)|[A-Za-z0-9]|\s*--hash=")
LONGEST_LINE, OVERLAP = 1000, 200  # a longer line is read in pieces
RUN_LENGTH = 40  # this many parts of code in a row must be the same
LIBRARY = Path(os.__file__).parent
NOT_PYTHON_ITSELF = {"site-packages", "dist-packages", "test", "tests", "idlelib", "lib2to3"}
RUN_VARIETY = 10  # and this many of them must differ, or a long list would be a copy


class Change(NamedTuple):
    commit: str
    path: str
    submodule: bool


class NotThere(SecurityError):
    """The site answered, but it does not have what was asked for."""


def run(command: List[str], repo: Path) -> str:
    """An error does not show the command, because it can hold a private name."""
    try:
        return security.run(command, repo)
    except SecurityError as error:
        if re.search(r"(?:HTTP|error:) 404\b", str(error)):
            raise NotThere("A site does not have this.") from None
        raise SecurityError(f"A command of '{command[0]}' failed, or a site did not answer.") from None


# ---- One line ----

def fits_card(digits: str) -> bool:
    """The check digit of bank cards (Luhn)."""
    total = 0
    for position, digit in enumerate(reversed(digits)):
        value = int(digit) * (2 if position % 2 else 1)
        total += value - 9 if value > 9 else value
    return total % 10 == 0


def fits_tax(digits: str) -> bool:
    """The check digit of a Vietnamese tax number."""
    weights = (31, 29, 23, 19, 17, 13, 7, 5, 3)
    return 10 - sum(weight * int(digit) for weight, digit in zip(weights, digits)) % 11 == int(digits[9])


def fits_iban(text: str) -> bool:
    text = text.replace(" ", "")
    return int("".join(str(int(letter, 36)) for letter in text[4:] + text[:4])) % 97 == 1


def has_iban(text: str) -> bool:
    """Words that follow an IBAN can look like a part of it."""
    parts = text.split(" ")
    return any(len("".join(parts[:end])) >= 15 and fits_iban("".join(parts[:end])) for end in range(1, len(parts) + 1))


def read_cards(line: str) -> Iterator[str]:
    for groups, more, other in CARD.findall(line):
        yield from (groups + more, groups, other)


def is_card(text: str) -> bool:
    digits = re.sub(r"\D", "", text)
    return bool(CARD_START.match(digits)) and len(set(digits)) > 1 and fits_card(digits)


def is_phone(text: str) -> bool:
    return len(set(re.sub(r"\D", "", text)[3:])) > 1


def is_tax(text: str, line: str) -> bool:
    if len(set(text[:10])) < 3 or not fits_tax(text[:10]):
        return False
    return not re.match("1[5-9]", text) or bool(TAX_WORD.search(line))  # a time in seconds starts like this


def is_computer(text: str) -> bool:
    return all(int(part) < 256 for part in text.split(".")) and not NO_COMPUTER.match(text)


def is_public_address(text: str) -> bool:
    """IPv6. Python knows the addresses for examples."""
    try:
        return ipaddress.ip_address(text).is_global
    except ValueError:
        return False


def read_people(line: str) -> Iterator[str]:
    if any(not NO_PERSON.search(email) for email in EMAIL.findall(line)):
        yield "PRIV-1"
    if any(is_phone(text) for text in PHONE.findall(line)) or SERVICE_PHONE.search(line):
        yield "PRIV-2"
    if any(1 <= int(text[:3]) <= 96 for text in (found.group() for found in CITIZEN.finditer(line))) or PAPER_WORD.search(line) and PAPER.search(line):
        yield "PRIV-3"
    if any(is_tax(text, line) for text in TAX.findall(line)):
        yield "PRIV-4"
    if any(map(is_card, read_cards(line))) or any(map(has_iban, IBAN.findall(line))) or ACCOUNT_WORD.search(line) and ACCOUNT.search(line):
        yield "PRIV-5"
    if BIRTH_WORD.search(line) and DATE.search(line):
        yield "PRIV-6"
    if len(ADDRESS_WORD.findall(line)) > 1 and re.search(r"\d", line):
        yield "PRIV-7"
    if any(not re.search(r" [A-Z]$", text) for text in PERSON.findall(line)):
        yield "PRIV-8"
    if PLATE.search(line):
        yield "PRIV-9"


def read_computers(line: str) -> Iterator[str]:
    if any(user.lower() not in NO_USER for user in HOME.findall(line)):
        yield "HOST-1"
    if COMPUTER.search(line):
        yield "HOST-2"
    if any(map(is_computer, ADDRESS_OF_COMPUTER.findall(line))) or any(map(is_public_address, ADDRESS_WITH_COLONS.findall(line))):
        yield "HOST-3"
    if INTERNAL.search(line):
        yield "HOST-4"
    if WORKSPACE.search(line):
        yield "HOST-5"
    if any(capitals not in NO_TICKETS for capitals in TICKET.findall(line)):
        yield "HOST-6"


def read_signs_of_a_copy(line: str) -> Iterator[str]:
    for rule, pattern in (("COPY-1", LICENSE_NOTE), ("COPY-2", SOURCE_WORDS), ("COPY-3", HIDDEN)):
        if pattern.search(line):
            yield rule


def split_words(text: str) -> List[str]:
    """'PurpleOtter-2' has the words purple, otter and 2. Accents do not count, because paths and branches often leave them out."""
    text = "".join(letter for letter in unicodedata.normalize("NFD", text) if not unicodedata.combining(letter))
    text = text.replace("đ", "d").replace("Đ", "D")
    text = re.sub(r"(?<=[^\W\d_])(?=\d)|(?<=\d)(?=[^\W\d_])", " ", text)
    text = "".join(f" {letter}" if letter.isupper() and (before.islower() or before.isupper() and after.islower()) else letter
                   for before, letter, after in zip(" " + text, text, text[1:] + " "))
    return [word.casefold() for word in re.findall(r"[^\W_]+", text)]


def read_entries(text: str) -> Iterator[Tuple[int, Name]]:
    for number, line in enumerate(text.splitlines(), 1):
        entry = re.sub(r"^https?://(?:www\.)?|(?:\.git)?/?$", "", unicodedata.normalize("NFC", line.strip()), flags=re.I)
        if entry and not entry.startswith("#"):
            yield number, tuple(split_words(entry))


def read_names(text: str) -> List[Name]:
    """Read the list of the project owner, without the entries that are too short."""
    return [words for _, words in read_entries(text) if len("".join(words)) >= SHORTEST_NAME]


def find_short_entries(text: str) -> List[int]:
    return [number for number, words in read_entries(text) if len("".join(words)) < SHORTEST_NAME]


def has_name(line: str, names: List[Name]) -> bool:
    words = split_words(unicodedata.normalize("NFC", html.unescape(unquote(line)))) if names else []
    wanted = {"".join(name) for name in names}
    longest = max(map(len, wanted), default=0)
    for start in range(len(words)):
        joined = ""
        for word in words[start:]:
            joined += word
            if joined in wanted:
                return True
            if len(joined) >= longest:
                break
    return False


def read_piece(piece: str, names: List[Name]) -> Iterator[str]:
    yield from read_people(piece)
    yield from read_computers(piece)
    yield from read_signs_of_a_copy(piece)
    if has_name(piece, names):
        yield "NAME-1"


def find_gaps(text: str) -> List[int]:
    """Give the places between words: the spaces, or all other signs if there is no space."""
    return [found.start() for found in re.finditer(r"\s", text)] or [found.start() for found in re.finditer(r"\W", text)]


def cut_line(line: str) -> Iterator[str]:
    """Cut a long line into pieces that share some text, and not in the middle of a word."""
    for start in range(0, max(len(line) - OVERLAP, 1), LONGEST_LINE - OVERLAP):
        end = start + LONGEST_LINE
        if start:
            start += max(find_gaps(line[start:start + OVERLAP // 2])[:1], default=0)
        if end < len(line):
            end -= OVERLAP // 2 - max(find_gaps(line[end - OVERLAP // 2:end])[-1:], default=OVERLAP // 2)
        yield line[start:end]


def read_line(line: str, names: List[Name]) -> List[str]:
    """Give the rules that a line breaks."""
    line = unicodedata.normalize("NFC", line)
    return list(dict.fromkeys(rule for piece in cut_line(line) for rule in read_piece(piece, names)))


def hide(place: str, names: List[Name]) -> str:
    """A path can hold a private name itself. Then show only the number of the line."""
    if not read_line(place, names):
        return place
    number = re.search(r":\d+$", place)
    return "a path that is not shown" + (number.group() if number else "")


def check_text(lines: Iterable[Line], names: List[Name], can_ignore: bool) -> Iterator[Finding]:
    for place, line in lines:
        ignored = set(IGNORE.findall(line)) - NEVER_IGNORED if can_ignore else set()
        for rule in read_line(line, names):
            if rule not in ignored:
                yield rule, place


# ---- Files ----

def is_ignored(rule: str, text: str, number: int) -> bool:
    return rule in IGNORE.findall(text.split("\n")[number - 1])


def check_kind(path: str) -> List[str]:
    *folders, name = path.split("/")
    requirements = path.endswith(".txt") and "requirements" in name and not path.endswith("requirements.txt")
    if name in UNREAD_PACKAGE_FILES or requirements:
        return ["LIB-3"]
    kind = name in FILES_WITHOUT_KIND or Path(name).suffix in KINDS
    if re.search(r'["\\\x00-\x1f]', path):  # Git writes such a name in another way
        return ["FILE-1"]
    return [] if kind and ".min." not in name and not FOLDERS_OF_OTHERS & set(folders) else ["FILE-1"]


def has_hidden_data(image: bytes) -> bool:
    """A PNG is a list of parts. Allow only the parts that draw it."""
    if not image.startswith(b"\x89PNG\r\n\x1a\n"):
        return True
    position, kind = 8, b""
    while position + 8 <= len(image) and kind != b"IEND":
        length, kind = struct.unpack(">I4s", image[position:position + 8])
        if kind not in PARTS_THAT_DRAW:
            return True
        position += length + 12
    return kind != b"IEND" or position != len(image)


def is_text(data: bytes) -> bool:
    try:
        return "\0" not in data.decode("utf-8")
    except UnicodeDecodeError:
        return False


def is_in_python(module: str) -> bool:
    if PYTHON_MODULES is not None:
        return module in PYTHON_MODULES
    spec = importlib.util.find_spec(module)  # this does not import it
    if spec is None or spec.origin in ("built-in", "frozen"):
        return spec is not None
    place = Path(spec.origin or "")
    return Path(sys.base_prefix).resolve() in place.resolve().parents and not {"site-packages", "dist-packages"} & set(place.parts)


def find_imports(text: str, own: Set[str]) -> List[int]:
    """Give the lines that import something that is neither in Python nor in this repo."""
    tree = ast.parse(text)
    lines = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and node.level == 0:
            modules = [node.module or ""]
        else:
            continue
        if any(name not in own and not is_in_python(name) for name in (module.split(".")[0] for module in modules)):
            lines.append(node.lineno)
    return sorted(lines)


def read_runs(text: str) -> List[Tuple[int, int]]:
    """Cut code into runs of parts, with the same word for every name and every text. Give a number for each run, and its line.
    The number is 0 if the run says too little."""
    parts: List[Tuple[str, int]] = []
    try:
        for token in tokenize.generate_tokens(io.StringIO(text).readline):
            if token.type == tokenize.NAME and not keyword.iskeyword(token.string):
                parts.append(("name", token.start[0]))
            elif token.type == tokenize.STRING:
                parts.append(("text", token.start[0]))
            elif token.type in (tokenize.NAME, tokenize.OP, tokenize.NUMBER):
                parts.append((token.string, token.start[0]))
    except (tokenize.TokenError, SyntaxError):
        pass  # the runs up to here count, and find_imports reports a file that cannot be read
    runs = []
    for start in range(len(parts) - RUN_LENGTH + 1):
        run = tuple(part for part, _ in parts[start:start + RUN_LENGTH])
        runs.append((hash(run) if len(set(run)) >= RUN_VARIETY else 0, parts[start][1]))
    return runs


def read_code(text: str) -> Dict[int, int]:
    """Give each run once, with the first line that it is on."""
    code: Dict[int, int] = {}
    for run, line in read_runs(text):
        if run:
            code.setdefault(run, line)
    return code


def find_blocks(text: str, known: Set[int]) -> List[int]:
    """Give the first line of each block of code that is known."""
    lines, inside = [], False
    for run, line in read_runs(text):
        if run in known and not inside:
            lines.append(line)
        inside = run in known or inside and not run  # a run that says too little does not end the block
    return lines


def read_library() -> Set[int]:
    """The code of Python itself."""
    known: Set[int] = set()
    for path in sorted(LIBRARY.rglob("*.py")):
        if NOT_PYTHON_ITSELF & set(path.relative_to(LIBRARY).parts):
            continue
        known.update(read_code(path.read_text(encoding="utf-8", errors="replace")))
    if not known:
        raise SecurityError("The code of Python itself is not found, so nothing can be compared with it.")
    return known


# ---- Libraries ----

def read_actions(path: str, text: str) -> Iterator[Dependency]:
    for number, line in security.join_lines(text):
        for name, version in USES.findall(line):
            yield Dependency("action", name, version, f"{path}:{number}")


def ask_license(repo: Path) -> AskLicense:
    """Ask the place that a library is loaded from. The answer is empty if there is no license."""
    def load(address: str) -> Dict[str, object]:
        return json.loads(run(["curl", "--fail", "--silent", "--show-error", "--location", "--max-time", "30", address], repo))

    def read(dependency: Dependency) -> str:
        name, version = dependency.name, dependency.version or ""
        if dependency.ecosystem == "npm":
            answer = load(f"https://registry.npmjs.org/{quote(name, safe='@')}/{quote(version)}").get("license")
            return str(answer.get("type", "") if isinstance(answer, dict) else answer or "")
        if dependency.ecosystem == "pip":
            return read_pypi(load(f"https://pypi.org/pypi/{quote(name)}/{quote(version)}/json")["info"])
        parts = name.split("/")
        if dependency.ecosystem == "go":
            if parts[0] != "github.com" or len(parts) < 3:
                return ""
            parts, version = parts[1:], f"v{version}"
        answer = json.loads(run(["gh", "api", f"repos/{parts[0]}/{parts[1]}/license?ref={quote(version)}"], repo))
        return str((answer.get("license") or {}).get("spdx_id") or "")

    def ask(dependency: Dependency) -> str:
        try:
            return read(dependency)
        except NotThere:  # for example a repo without a license
            return ""

    return ask


def read_pypi(info: Dict[str, object]) -> str:
    """PyPI has three places for a license, and each package fills in others."""
    classifiers = [str(item).split(" :: ")[-1] for item in info.get("classifiers") or [] if str(item).startswith("License :: ")]
    text = str(info.get("license") or "")
    if len(text) > LONGEST_LICENSE_NAME:  # some packages put the whole license there
        text = ""
    return str(info.get("license_expression") or text or " AND ".join(classifiers))


def is_allowed(dependency: Dependency, answer: str) -> bool:
    if LICENSE_EXCEPTIONS.get((dependency.ecosystem, dependency.name)) == answer:
        return True
    return all(part.strip(" ()").lower() in ALLOWED_LICENSES for part in re.split(r" (?:OR|AND) ", answer))


def check_licenses(dependencies: List[Dependency], ask: AskLicense) -> Iterator[Finding]:
    for dependency in dependencies:
        if dependency.version is None:
            yield "LIB-3", dependency.place
        elif not is_allowed(dependency, ask(dependency)):
            yield "LIB-1", dependency.place


# ---- The change ----

def git(repo: Path, *arguments: str) -> str:
    return run(["git", "-c", "core.quotepath=off", *arguments], repo)


def list_commits(repo: Path, base: str, tip: str) -> List[str]:
    return git(repo, "rev-list", "--reverse", f"{base}..{tip}", "--").split()


def merge_options(repo: Path, commit: str) -> List[str]:
    """Show only what a merge changes itself. This needs Git 2.36, so ask for it only at a merge."""
    parents = git(repo, "show", "--no-patch", "--format=%P", commit).split()
    if len(parents) > 2:
        raise SecurityError(f"Commit {commit[:7]} has more than two parents, and Git does not show what it changes. Merge the branches one by one.")
    if len(parents) < 2:
        return []
    version = [int(number) for number in re.findall(r"\d+", git(repo, "version"))[:2]]
    if version < [2, 36]:
        raise SecurityError(f"Commit {commit[:7]} is a merge, and only Git 2.36 or newer shows what it changes itself. Update Git.")
    return ["--remerge-diff"]


def read_added_lines(repo: Path, commit: str) -> Iterator[Tuple[str, int, str]]:
    """Give the path, the number and the text of each line that a commit adds. A merge counts only with what it changes itself."""
    path, number, left = "", 0, 0
    for line in git(repo, "show", "--format=", "--unified=0", "--no-color", "--no-ext-diff", "--no-prefix", "--text", *merge_options(repo, commit), commit).split("\n"):
        header = re.match(r"@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", line)
        if left and line.startswith("+"):
            yield path, number, line[1:].rstrip("\r")
            number, left = number + 1, left - 1
        elif header:
            number, left = int(header.group(1)), int(header.group(2) or 1)
        elif not left and line.startswith("+++ "):
            path = line[4:].rstrip("\t")


def list_files(repo: Path, commit: str) -> List[Change]:
    """List the files that a commit adds or changes."""
    fields = git(repo, "show", "--format=", "--raw", "-z", "--no-renames", "--diff-filter=AMT", *merge_options(repo, commit), commit).split("\0")
    return [Change(commit, path, state.split()[1] == SUBMODULE) for state, path in zip(fields[::2], fields[1::2])]


def is_our_license(repo: Path, base: str, change: Change) -> bool:
    if change.path.rsplit("/", 1)[-1] != "LICENSE":
        return False
    ours, new = (git(repo, "show", place) for place in (f"{base}:LICENSE", f"{change.commit}:{change.path}"))
    return YEARS.sub("", ours) == YEARS.sub("", new)


def read_bytes(repo: Path, change: Change) -> bytes:
    done = subprocess.run(["git", "cat-file", "blob", f"{change.commit}:{change.path}"], cwd=str(repo), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if done.returncode != 0:
        raise SecurityError("A file cannot be read. Start the check again.")
    return done.stdout


def check_commit(repo: Path, base: str, commit: str, names: List[Name]) -> Iterator[Finding]:
    """Check the author, the message, the files and the new lines of one commit."""
    short = commit[:7]
    author, message = git(repo, "show", "--no-patch", "--format=%an <%ae>, %cn <%ce>%x00%B", commit).split("\0")
    # The name that someone uses on GitHub is public. An address or a name on the list of the owner still counts.
    yield from (item for item in check_text([(f"commit {short}, author", author)], names, False) if item[0] != "PRIV-8")
    yield from check_text([(f"commit {short}, message:{number}", line) for number, line in enumerate(message.splitlines(), 1)], names, False)
    ours = set()
    changes = list_files(repo, commit)
    for position, change in enumerate(changes, 1):
        yield from check_text([(f"commit {short}, name of file {position} of {len(changes)}", change.path)], names, False)
        if change.submodule:
            yield "LIB-3", change.path
            continue
        for rule in check_kind(change.path):
            yield rule, change.path
        data = read_bytes(repo, change)
        if change.path.endswith(".png"):
            if has_hidden_data(data):
                yield "FILE-2", change.path
        elif not is_text(data):
            yield "FILE-1", change.path
        if is_our_license(repo, base, change):
            ours.add(change.path)
    for path, number, line in read_added_lines(repo, commit):
        if path.endswith(".png"):
            continue
        found = check_text([(f"{path}:{number}", line)], names, True)
        yield from (item for item in found if item[0] != "COPY-1" or path not in ours)


def check_changes(repo: Path, base: str, tip: str, names: List[Name]) -> Iterator[Finding]:
    for commit in list_commits(repo, base, tip):
        yield from check_commit(repo, base, commit, names)


def read_tree(repo: Path, commit: str) -> List[str]:
    return [path for path in git(repo, "ls-tree", "-r", "-z", "--name-only", commit).split("\0") if path]


def find_last_line(text: str, number: int) -> int:
    """Give the last line of the command that starts in this line. Only there a comment does not break it. It reads lines as join_lines does."""
    lines = text.splitlines()
    while number < len(lines) and (lines[number - 1].endswith("\\") or lines[number - 1].lstrip().startswith("#")):
        number += 1
    return number


def check_workflow(path: str, text: str) -> Iterator[Finding]:
    for number, line in security.join_lines(text):
        if OTHER_INSTALL.search(line) and not is_ignored("LIB-3", text, find_last_line(text, number)):
            yield "LIB-3", f"{path}:{number}"


def check_install_commands(path: str, text: str) -> Iterator[Finding]:
    """The commands that a skill starts to install a tool."""
    for item in json.loads(text)["dependencies"]:
        if OTHER_INSTALL.search(" ".join(item.get("install", []))):
            yield "LIB-3", path


def check_page(path: str, text: str) -> Iterator[Finding]:
    for found in LOADED.finditer(text):
        number = text.count("\n", 0, found.start()) + 1
        if not is_ignored("LIB-4", text, number):
            yield "LIB-4", f"{path}:{number}"


def list_own_modules(code: Dict[str, str]) -> Dict[str, Set[str]]:
    """Give for each folder the modules of this repo that its files can import. The code is the text of each Python file."""
    inside: Dict[str, Set[str]] = {}
    texts: Dict[str, str] = {}
    for path, text in code.items():
        folder = Path(path).parent
        inside.setdefault(str(folder), set()).add(Path(path).stem)
        for part in (folder, *folder.parents):
            inside.setdefault(str(part.parent), set()).add(part.name)
        texts[str(folder)] = texts.get(str(folder), "") + text
    reachable = {}
    for folder, text in texts.items():
        # Tests often add another folder to the path. Then each folder that they name counts.
        named = set(re.findall(r"""["']([\w-]+)["']""", text)) if "sys.path." in text else set()
        reachable[folder] = set().union(inside[folder], *(names for other, names in inside.items() if Path(other).name in named))
    return reachable


def check_requirements(path: str, text: str) -> Iterator[Finding]:
    for number, line in enumerate(text.split("\n"), 1):
        if not READ_REQUIREMENT.match(line) and not is_ignored("LIB-3", text, number):
            yield "LIB-3", f"{path}:{number}"


def check_libraries(repo: Path, tip: str, names: List[Name]) -> Iterator[Finding]:
    """Check every library, also one that was there before the change."""
    paths = read_tree(repo, tip)
    code = {path: git(repo, "show", f"{tip}:{path}") for path in paths if path.endswith(".py")}
    own = list_own_modules(code)
    actions: List[Dependency] = []
    unread = []
    for path in paths:
        workflow = path.startswith(".github/") and path.endswith((".yml", ".yaml"))
        if not workflow and not path.endswith((".py", ".html", ".svg", ".css", "requirements.txt", "dependencies.json")):
            continue
        text = code[path] if path in code else git(repo, "show", f"{tip}:{path}")
        if workflow:
            actions += read_actions(path, text)
            yield from check_workflow(path, text)
        elif path.endswith(".py"):
            try:
                imports = find_imports(text, own[str(Path(path).parent)])
            except SyntaxError:
                unread.append(hide(path, names))
                continue
            yield from (("LIB-2", f"{path}:{number}") for number in imports if not is_ignored("LIB-2", text, number))
        elif path.endswith(".json"):
            yield from check_install_commands(path, text)
        elif path.endswith(".txt"):
            yield from check_requirements(path, text)
        else:
            yield from check_page(path, text)
    try:
        dependencies = security.read_dependencies(repo, tip) + actions
    except SecurityError:
        raise SecurityError("The list of libraries cannot be read.") from None
    unique = list({item.key: item for item in dependencies}.values())
    yield from check_licenses(unique, ask_license(repo))
    print(f"{len(unique)} libraries checked.")
    if unread:
        raise SecurityError(f"These Python files cannot be read, so their imports are not checked: {', '.join(unread)}. Repair them.")


def list_changed_code(repo: Path, base: str, tip: str) -> Iterator[Tuple[Optional[str], str]]:
    """Give each changed Python file, with the path that it had before. A new file has none."""
    fields = iter(git(repo, "diff", "--name-status", "-z", "--find-renames", "--diff-filter=AMR", f"{base}...{tip}").split("\0"))
    for state in filter(None, fields):
        old = next(fields)
        new = next(fields) if state.startswith("R") else old
        if new.endswith(".py"):
            yield None if state == "A" else old, new


def check_code(repo: Path, base: str, tip: str) -> Iterator[Finding]:
    """Compare the new Python code with Python itself."""
    changed = list(list_changed_code(repo, base, tip))
    known = read_library() if changed else set()
    start = git(repo, "merge-base", base, tip).strip()
    for old, path in changed:
        text = git(repo, "show", f"{tip}:{path}")
        before = read_code(git(repo, "show", f"{start}:{old}")) if old else {}
        for number in find_blocks(text, known - before.keys()):
            if not is_ignored("COPY-4", text, number):
                yield "COPY-4", f"{path}:{number}"


# ---- The pull request ----

def read_event(path: Path) -> Dict[str, object]:
    pull_request = json.loads(path.read_text(encoding="utf-8")).get("pull_request")
    if not pull_request:
        raise SecurityError("GitHub gave no pull request to the check.")
    return pull_request


def has_origin(description: Optional[str]) -> bool:
    return bool(ORIGIN.search(description or ""))


def check_pull_request(pull_request: Dict[str, object], names: List[Name]) -> Iterator[Finding]:
    description = str(pull_request.get("body") or "")
    lines = [("title", str(pull_request["title"])), ("branch", str(pull_request["head"]["ref"]))]
    lines += [(f"description:{number}", line) for number, line in enumerate(description.splitlines(), 1)]
    yield from check_text(lines, names, False)
    if not has_origin(description):
        yield "COPY-5", "description"


def check_names(text: str) -> str:
    """Say if there is a list of private names. Without one, the check goes on. Decided by the project owner on 2026-12-27."""
    short = find_short_entries(text)
    if short:
        raise SecurityError(f"Line {', '.join(map(str, short))} of PRIVATE_NAMES has fewer than {SHORTEST_NAME} letters, so it would be "
                            "found everywhere. The project owner makes it longer.")
    return "The list can be read." if read_names(text) else "Not checked: private names. PRIVATE_NAMES is absent or empty."


def check(repo: Path, base: str, tip: str, private_names: Optional[str], pull_request: Optional[Dict[str, object]]) -> int:
    """Run every part, also after a finding, so one run shows them all."""
    found: List[str] = []
    failed: List[str] = []
    names = read_names(private_names or "")

    def run_part(title: str, part: Callable[[], Iterable[Finding]]) -> None:
        print(f"\n== {title} ==", flush=True)
        findings: List[str] = []
        rules = set()
        try:
            for rule, place in part():
                line = f"[blocks the merge] {hide(place, names)}: {rule}"
                if line not in findings:
                    print(line)
                    findings.append(line)
                rules.add(rule)
        except SecurityError as error:
            failed.append(title)
            print(f"Not checked: {error}")
        except Exception as error:  # never a pass, and the text of an unknown error could hold a private name
            failed.append(title)
            print(f"Not checked: {type(error).__name__}. This is a mistake in the script or in a file that it reads.")
        for rule in sorted(rules):
            print(f"{rule}: {' '.join(RULES[rule])}")
        if rules:
            found.append(title)
        elif title not in failed:
            print("Nothing that blocks the merge.")

    print("== List of private names ==")
    try:
        print(check_names(private_names or ""))
    except SecurityError as error:
        failed.append("List of private names")
        print(f"Not checked: {error}")
    run_part("Changes", lambda: check_changes(repo, base, tip, names))
    run_part("Libraries", lambda: check_libraries(repo, tip, names))
    run_part("Copied code", lambda: check_code(repo, base, tip))
    if pull_request:
        run_part("Pull request", lambda: check_pull_request(pull_request, names))
    print()
    if found:
        print(f"Findings that block the merge: {', '.join(found)}. A false alarm? See docs/rules/privacy-copyright.rule.md.")
    if failed:
        print(f"Not checked, start the check again or repair it: {', '.join(failed)}.")
    if not found and not failed:
        print("No finding blocks the merge.")
    return 1 if found else 2 if failed else 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Look for sensitive information, libraries and copied parts in the changes since a commit.")
    parser.add_argument("--base", default="origin/master", help="the commit that the change starts from, origin/master by default")
    parser.add_argument("--tip", default="HEAD", help="the last commit of the change, HEAD by default")
    parser.add_argument("--event", type=Path, help="the file with the pull request, only in a workflow")
    arguments = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):  # Windows cannot always write Vietnamese letters
        sys.stdout.reconfigure(errors="replace")
    try:
        pull_request = read_event(arguments.event) if arguments.event else None
    except SecurityError as error:
        print(f"Not checked: {error}")
        return 2
    return check(Path(__file__).resolve().parents[1], arguments.base, arguments.tip, os.environ.get("PRIVATE_NAMES"), pull_request)


if __name__ == "__main__":
    sys.exit(main())
