"""Shared set-up for the tests: example documents and a temporary repo."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_FOLDER = Path(__file__).resolve().parent.parent / "skills" / "skill-cook"
FLOW_SKILLS = sorted(SKILL_FOLDER.parent.glob("skill-*"))  # the five that lead from an idea to a pull request
sys.path.insert(0, str(SKILL_FOLDER / "scripts"))

import documents  # noqa: E402

SPEC = """# Spec: note-counter

- **Status:** Draft
- **Issue:** #5
- **Builds:** skill
- **Paths:** `skills/note-counter`

## Goal

Count notes.

## Users

Writers.

## Trigger phrases

- English: "count my notes"
- Vietnamese: "đếm ghi chú"

## Scope

- **S1:** Count the files in `notes/`.
- **S2:** Say "0" if the folder is absent.

## Use cases

| ID | User | Situation | Action | Expected result | Evals |
| --- | --- | --- | --- | --- | --- |
| U1 | Writer | Three notes | "count my notes" | 3 | E1 |
| U2 | Writer | No folder | "count my notes" | 0 | E2 |

## Out of scope

None

## Inputs

| Input | Source | Required | If absent |
| --- | --- | --- | --- |
| Folder | Repo | no | Say 0 |

## Outputs

| Output | Location | Format |
| --- | --- | --- |
| Number | chat | text |

## Script vs AI steps

| # | Step | Script or AI | Why |
| --- | --- | --- | --- |
| 1 | Count | Script | One correct answer |

## Dependencies

None

## Supported OS

| OS | Supported | Notes |
| --- | --- | --- |
| Linux | yes | |

## Harness

| Layer | Content |
| --- | --- |
| Goal | The number is right. |
| Constraints | Never change a note. |
| Feedback | None needed, it only reads. |
| Verify | Compare with a listing. |
| Railguard | The folder cannot be read. |
| Loop engineering | 2 retries, then ask. |

## Evals

| ID | Case | Expected result | Checked by | Covers |
| --- | --- | --- | --- | --- |
| E1 | Three notes | 3 | Script | S1 |
| E2 | No folder | 0 | Script | S2 |

**Pass mark:** all

## Real project trial

A small repo.

## Token budget

500 tokens.

## Open questions

- None
"""

CHECKS = {"validation": ["Q1", "Q2", "Q3", "Q4", "Q5", "Q6", "Q7", "X1", "X2", "X3", "X4", "X5", "X6", "R1", "R2", "R3", "R4"],
          "plan-validation": ["L1", "L2", "L3", "L4", "L5", "L6", "L7"]}


def make_plan(spec: str, status: str = "Draft") -> str:
    return f"""# Plan: note-counter

- **Status:** {status}
- **Issue:** #5
- **Spec:** [spec.md](spec.md)
- **Spec fingerprint:** `{documents.text_fingerprint(spec)}`

## Phases

| ID | Phase | Depends on | Covers | Evals |
| --- | --- | --- | --- | --- |
| P1 | Count | None | S1, S2 | E1, E2 |
| P2 | Verify | P1 | All | All |

## P1: Count

Build it.

## P2: Verify

Run all.

## Assumptions

- None

## Open questions

- None
"""


def make_report(kind: str, undone: str = "", severity: str = "") -> str:
    subject = "Spec" if kind == "validation" else "Plan"
    rows = "\n".join(f"| {item} | A check | {'Not done' if item == undone else 'OK'} |" for item in CHECKS[kind])
    findings = "None"
    if severity:
        findings = ("| ID | Severity | Location | Problem | Proposed fix |\n| --- | --- | --- | --- | --- |\n"
                    f"| F1 | {severity} | S1 | Not clear | Say what counts |")
    return f"""# Report: note-counter

- **Verdict:** <GO or NO-GO>
- **Issue:** #5
- **{subject} fingerprint:** `<unknown>`
- **Date:** 2026-01-15

## Summary

Done.

## Checks

| ID | Check | Result |
| --- | --- | --- |
{rows}

## Findings

{findings}

## Not done

- {undone or 'None'}
"""


def make_eval(before: str = "Fail", after: str = "Pass", kind: str = "New", identifier: str = "E1") -> str:
    return f"""# {identifier}: case

- **Kind:** {kind}

## Expected result

- [ ] 3

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | {before} | 2026-01-15 | |
| After build | Claude | {after} | 2026-01-16 | |
"""


class RepoTest(unittest.TestCase):
    """A test with a temporary Git repo."""

    def setUp(self) -> None:
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.repo = Path(holder.name).resolve() / "repo"
        self.repo.mkdir()
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Example")
        self.git("config", "user.email", "example@example.com")
        self.git("config", "commit.gpgsign", "false")
        self.write("README.md", "example\n")
        self.git("add", "README.md")
        self.git("commit", "-q", "-m", "start")

    def git(self, *arguments: str) -> str:
        done = subprocess.run(["git"] + list(arguments), cwd=str(self.repo), check=True,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return done.stdout.decode("utf-8")

    def write(self, path: str, text: str) -> Path:
        target = self.repo / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        return target
