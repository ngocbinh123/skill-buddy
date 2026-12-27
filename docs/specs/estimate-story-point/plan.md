# Plan: estimate-story-point

- **Status:** Approved
- **Issue:** #66
- **Spec:** [spec.md](spec.md)
- **Spec fingerprint:** `5416aa9633d3c6739d82693bf45a874364723860468f41daaa2bec98a822005a`

## Phases

| ID | Phase | Depends on | Covers | Evals |
| --- | --- | --- | --- | --- |
| P1 | A script reads the ticket and sets the label | None | S2, S4, S9, S10 | E86 |
| P2 | The skill | P1 | S1, S2, S3, S4, S5, S6, S7, S8, S10, S11, S12, S13 | E77, E78, E79, E80, E81, E82, E83, E84, E85 |
| P3 | Rules and documents | P2 | S14 | E87 |
| P4 | Verify | P1, P2, P3 | All | All |

Paths without a folder in front are in `plugins/sb/`.

## P1: A script reads the ticket and sets the label

**Result:** One command prints what the estimate needs. Another one leaves exactly one story point label on the ticket.

| File | Change |
| --- | --- |
| `skills/estimate-story-point/scripts/story_points.py` | New. `read <ticket>` prints the number, title, text and story point labels. `set <ticket> <points>` adds the label, removes older ones, reads the ticket again and prints what GitHub stored. |
| `skills/estimate-story-point/scripts/github_cli.py` | New: the identical copy from `create-ticket` |
| `tests/test_story_points.py` | New |
| `evals/E86-*.md` | New, written first |

**Steps:**

- [ ] Write E86 and the tests, and run them: the new ones fail. GitHub is replaced in all of them
- [ ] Build the script. `read` asks GitHub for the ticket at once, and looks for the state of the GitHub CLI only if that fails, so a normal run needs one call. An address counts only if GitHub says that the issue belongs to the open repo. The ticket is only a number in every call, never a text from the user
- [ ] `set` refuses a number outside the scale before any call. It compares label names without regard to capital letters. It adds first and removes afterwards, so a failure in between never leaves the ticket without a label, and the next run repairs it
- [ ] Run all unit tests: they pass. `tests/test_copies.py` finds the new copy by itself
- [ ] Clean up the files of this phase without a change of behavior, then run the tests again

**Acceptance test:** A ticket with `bug`, `SP:8` and `sp:5` has `bug` and `sp:3` after `set 12 3`, also if the first run fails after adding and a second one follows.

## P2: The skill

**Result:** The user names a ticket and gets the number and the label.

| File | Change |
| --- | --- |
| `skills/estimate-story-point/SKILL.md` | New: the front matter with the hint and the model, the steps for both modes, the table of the spec, and the six layers of the harness |
| `evals/E77-*.md` to `evals/E85-*.md` | New, written first |
| `tests/test_hints.py` | Changed: the hint of the new skill |

**Steps:**

- [ ] Write the evals and the test of the hint, and run them: new cases fail, guard cases pass
- [ ] For the last run of E81, the copy of the plugin that the eval uses has the address and the checksum of a prepared archive in its script, and the folder of the user is a temporary one. The published script gets no switch for it
- [ ] Build `SKILL.md`. One estimate in `auto` needs two commands: `read`, then `set`
- [ ] Run the evals and the unit tests: all pass. Take the times of E78
- [ ] Clean up the files of this phase without a change of behavior, then run them again

**Acceptance test:** "/estimate-story-point auto #12" leaves exactly one story point label on the ticket in at most 15 seconds.

## P3: Rules and documents

**Result:** The rules allow what the skill does, and the documents name it.

| File | Change |
| --- | --- |
| `docs/rules/issues.rule.md`, `docs/rules/installation.rule.md` | Changed: `ISSUE-4` allows one label `sp:<number>`, `INSTALL-1` names the skill |
| `README.md`, `plugins/sb/README.md`, `docs/architecture/overview.architecture.md`, `docs/index.html` | Changed where they name the number of skills, list them, or say what `sb` sends, writes or installs |
| `evals/E87-*.md` | New, written first |

This phase touches more than 3 files, because it changes a few sentences in each. They have one purpose and one test.

**Steps:**

- [ ] Write E87 and run it: it fails. No script in this phase
- [ ] Change the files. Find every current document that says six skills
- [ ] Run E87 and the unit tests: they pass
- [ ] Clean up the files of this phase without a change of behavior, then run them again

**Acceptance test:** E87 finds no contradiction, no wrong number of skills and no wrong text about what `sb` sends or installs.

## P4: Verify

**Result:** The skill does what the spec says, and its times are known.

**Steps:**

- [ ] Run all unit tests, and all evals as often as the pass mark says. Results of P2 and P3 count if nothing changed after them
- [ ] Compare the result with every scope item
- [ ] Check the token budget
- [ ] Run the trial in a copy of this repo with the stand-in for GitHub, and record it in `benchmark.md` with the times and one measured read of a real ticket
- [ ] Open the pull request

**Acceptance test:** The pass mark in the spec is met, and the pull request lists what was not tested.

## Assumptions

- No label is set on the real GitHub, and nothing is installed on this computer outside a temporary folder.
- There is no login for Cursor here, so nothing runs in Cursor. The pull request says so.
- Windows and macOS are not tested.

## Open questions

- None
