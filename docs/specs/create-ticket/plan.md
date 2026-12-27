# Plan: create-ticket

- **Status:** Approved
- **Issue:** #65
- **Spec:** [spec.md](spec.md)
- **Spec fingerprint:** `9862f07a9d041b188245ee9768b09bc0512299c1a00cac46deea32b4cc04a8f6`

## Phases

| ID | Phase | Depends on | Covers | Evals |
| --- | --- | --- | --- | --- |
| P1 | The GitHub CLI is found or installed | None | S7, S8, S9 | None |
| P2 | Drafts are made and checked | None | S11, S12, S14, S13 | None |
| P3 | Tickets are created | P1, P2 | S15, S16, S17, S18 | None |
| P4 | The skill | P3 | S1, S2, S3, S4, S5, S6, S10, S13, S17, S19, S20 | E63, E64, E65, E66, E67, E68, E69, E70, E71, E72, E73, E74, E75 |
| P5 | Rules and documents | P4 | S21 | E76 |
| P6 | Verify | P1, P2, P3, P4, P5 | All | All |

Paths without a folder in front are in `plugins/sb/`. The scripts are in `skills/create-ticket/scripts/`.

## P1: The GitHub CLI is found or installed

**Result:** A script says one of five states with the next step for it, and can install the pinned version.

| File | Change |
| --- | --- |
| `skills/create-ticket/scripts/github_cli.py` | New. `state` prints the state and the advice. `install --user-agreed` loads the archive of the release for this system, compares its SHA-256 with the one in the script, and puts the program into a folder of the user. |
| `tests/test_github_cli.py` | New |
| `tests/test_copies.py` | Changed: the tests for equal scripts and harness files hold for the `skill-` skills. A new test finds every copy of `github_cli.py` and compares them. |
| `tests/test_start_skill.py`, `tests/test_health_check.py` | Changed: the two tests that look at every folder of `skills/` hold for the `skill-` skills |

**Steps:**

- [ ] Write the tests and run them: the new ones fail. No test loads anything from the internet: the download is replaced
- [ ] Build the script. Without `--user-agreed`, `install` refuses. A wrong checksum installs nothing. Only the one program is taken out of the archive, so a prepared archive cannot write another file
- [ ] The own install folder is searched when the program is not in the search path. The advice shows the sign-in command with the full path then
- [ ] Run all unit tests: they pass
- [ ] Clean up the files of this phase without a change of behavior, then run the tests again

**Acceptance test:** With a prepared archive and an empty search path, `install` succeeds, `state` says "not signed in" with the full path, and a second `install` changes nothing.

## P2: Drafts are made and checked

**Result:** A script makes the folder and the form, and says what is wrong with a draft.

| File | Change |
| --- | --- |
| `skills/create-ticket/scripts/drafts.py` | New: the two forms, the reading of a draft, and the check |
| `tests/test_drafts.py` | New |

**Steps:**

- [ ] Write the tests and run them: they fail
- [ ] Build the script. It refuses a feature or a task without a goal, a scope or acceptance criteria (finding F1 of `validation.md`), an unknown or empty part, a wrong order, a line of the form that was not replaced, a title without a prefix, and a signature of an AI tool. A title without `[Skill]` or `[Agent]` passes only with the field that says that the rule of the repo was used
- [ ] Run all unit tests: they pass
- [ ] Clean up the files of this phase without a change of behavior, then run the tests again

**Acceptance test:** A finished bug draft without "Evidence" passes. The same draft with an empty "Evidence" is refused, and the message names the part.

## P3: Tickets are created

**Result:** One command takes the drafts to tickets with everything of S15, and can go on after a stop.

| File | Change |
| --- | --- |
| `skills/create-ticket/scripts/create_tickets.py` | New: `prepare` gives the state, the folder, the form and the boards in one answer. `create` checks all drafts first, then creates labels that are absent, the tickets, the status on the board and the links to the parent. It writes the start time into each draft before it sends it, and the number after it. A second run creates only what is absent, and completes a ticket that exists: labels, status on the board, link to the parent. |
| `tests/test_create_tickets.py` | New |

**Steps:**

- [ ] Write the tests and run them: they fail. GitHub is replaced in all of them
- [ ] Build the script. The parent and the assignee are checked before the first ticket. If the answer of GitHub got lost, a ticket with the same title and text that the user made since the start time in the draft counts as created. Test both: a lost answer, and a stop between the ticket and its status
- [ ] Run all unit tests: they pass
- [ ] Clean up the files of this phase without a change of behavior, then run the tests again

**Acceptance test:** Three drafts, and GitHub refuses the second one. The answer names one ticket that exists and two that do not. The second run creates exactly two.

## P4: The skill

**Result:** The user types a request and gets the ticket.

| File | Change |
| --- | --- |
| `skills/create-ticket/SKILL.md` | New: the front matter with the hint and the model, the steps for both modes, and the six layers of the harness |
| `evals/E63-*.md` to `evals/E75-*.md` | New, written first |
| `tests/test_hints.py` | Changed: the hint of the new skill |

**Steps:**

- [ ] Write the evals and the test of the hint, and run them: new cases fail, guard cases pass
- [ ] For E71, the copy of the plugin that the eval uses has the address and the checksum of the prepared archive in its script. The published script gets no switch for it
- [ ] Build `SKILL.md`. One ticket in `auto` needs three steps: `prepare`, write the draft, `create`
- [ ] Run the evals and the unit tests: all pass. Take the times of E63 to E68
- [ ] Clean up the files of this phase without a change of behavior, then run them again

**Acceptance test:** "/create-ticket auto" with a request gives one ticket with all of S15 in at most 30 seconds.

## P5: Rules and documents

**Result:** The rules ask for what the skill does, and the documents name it.

| File | Change |
| --- | --- |
| `docs/rules/issues.rule.md`, `docs/templates/issue.template.md`, `docs/rules/installation.rule.md` | Changed as S21 says |
| `README.md`, `plugins/sb/README.md`, `docs/architecture/overview.architecture.md`, `docs/rules/README.md`, `AGENTS.md` | Changed where they name the number of skills, or a rule with a new name. "What it runs and sends" in the README of `sb` also names the install after a yes, the download from the release page of the GitHub CLI, and the tickets, labels and board status that are written. |
| `docs/index.html` | Changed: the number of skills, and the new one |
| `evals/E76-*.md` | New, written first |

This phase touches more than 3 files, because it changes a few sentences in each. They have one purpose and one test.

**Steps:**

- [ ] Write E76 and run it: it fails. No script in this phase
- [ ] Change the files. Find every current document that says five skills
- [ ] Run E76 and the unit tests: they pass
- [ ] Clean up the files of this phase without a change of behavior, then run them again

**Acceptance test:** A ticket that the skill writes breaks no rule of `issues.rule.md`, except the milestone, which the skill names as not set.

## P6: Verify

**Result:** The skill does what the spec says, and its times are known.

**Steps:**

- [ ] Run all unit tests, and all evals as often as the pass mark says. Results of P4 and P5 count if nothing changed after them
- [ ] Compare the result with every scope item
- [ ] Check the token budget
- [ ] Run the trial in a copy of this repo with a stand-in for GitHub, and record it in `benchmark.md` with the times of U1 to U6
- [ ] Open the pull request

**Acceptance test:** The pass mark in the spec is met, and the pull request lists what was not tested.

## Assumptions

- No test ticket is created on GitHub, and nothing is installed on this computer. This is a wish of the project owner.
- There is no login for Cursor here, so nothing runs in Cursor. The pull request says so.
- Windows and Linux are covered by unit tests only.

## Open questions

- None
