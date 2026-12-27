# Plan: sb

- **Status:** Approved
- **Issue:** #70
- **Spec:** [spec.md](spec.md)
- **Spec fingerprint:** `ba71fd3f2f742ad8b786c3e1d5885748f978ffdfb08222323a0c8cc81541575d`

## Phases

| ID | Phase | Depends on | Covers | Evals |
| --- | --- | --- | --- | --- |
| P1 | The script keeps the mode | None | S47, S49, S30, S22 | None |
| P2 | The script keeps the decisions and the limits | P1 | S48, S50, S51 | None |
| P3 | `skill-cook` runs in `auto` | P2 | S46, S48, S23 | E57 |
| P4 | The other four skills follow the mode | P3 | S52, S39, S40, S46, S48, S50, S51 | E54, E55, E56, E58, E59, E60, E62 |
| P5 | Rules, documents and the hint | P4 | S53, S42 | E49, E61 |
| P6 | What was released still works | P5 | S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11, S12, S13, S14, S15, S16, S17, S18, S19, S20, S21, S24, S25, S26, S27, S28, S29, S31, S32, S33, S34, S35, S36, S37, S38, S41, S43, S44, S45 | E1, E2, E3, E4, E5, E6, E7, E8, E9, E10, E11, E12, E13, E14, E15, E16, E17, E18, E19, E20, E21, E22, E23, E24, E25, E26, E27, E28, E29, E30, E31, E32, E33, E34, E35, E36, E37, E38, E39, E40, E41, E42, E43, E44, E45, E46, E47, E48, E50, E51, E52, E53 |
| P7 | Verify | P1, P2, P3, P4, P5, P6 | All | All |

Paths without a folder in front are in `plugins/sb/`. The scripts are in `skills/skill-cook/scripts/`, and the same files are copied into the other four skills. `tests/test_copies.py` checks that the copies are equal, so a copy does not count as a file of its own.

## P1: The script keeps the mode

**Result:** `run.json` holds the mode of the session, and a script refuses an approval by the model where it is not allowed.

| File | Change |
| --- | --- |
| `skills/skill-cook/scripts/run_log.py` | Changed: `start` and `continue` take `--mode`, without it `manual`. A new command `mode` shows or sets it. `next` names the mode. `approve` takes `--by user` or `--by model` and stores it. |
| `tests/test_run_log.py` | Changed: tests for all points below |

**Steps:**

- [ ] Write the tests and run them: the new ones fail, the ones that exist pass
- [ ] An approval by the model needs the mode `auto` and the same step of `next` as one of the user, so a check that has not passed blocks both. In `auto`, `--by` must be given. In `manual`, it is `user` without it. The yes to the pull request, which is stored with the approval of the result, is always one of the user
- [ ] `continue --mode auto` drops the approvals and asks for a new validation of the spec and the plan and a new verification of the result. Built phases and files stay. Before it drops them, it looks for changes that no step recorded: a file of the run that is not committed (finding F1 of `validation.md`), or an approved spec or plan that was changed, also if the change is committed. If there is one, it refuses, names the file and changes nothing. The user can then go on in `manual`
- [ ] A change from `auto` to `manual` ends the yes to the pull request. If the model has approved something, `next` says `confirm-session` with these approvals, until `continue` after a yes
- [ ] An old `run.json` without the new fields works as `manual`
- [ ] Run all unit tests: they pass
- [ ] Clean up the files of this phase without a change of behavior, then run the tests again

**Acceptance test:** In `manual`, `approve --by model` ends with an error and `run.json` is unchanged. In `auto`, it works for a spec with GO and fails for one with NO-GO.

## P2: The script keeps the decisions and the limits

**Result:** Every decision of the model reaches the pull request, and `auto` cannot go on without an end.

| File | Change |
| --- | --- |
| `skills/skill-cook/scripts/run_log.py` | Changed: `decide` stores point, choice and reason, one line each. `decisions` prints them as a list. `change --by model` counts, and refuses the third change of an approved spec or plan. |
| `skills/skill-cook/scripts/repository.py` | Changed: `pull-request` refuses a text that lacks a stored decision, in both modes, because the run can have changed to `manual`. `open-tickets` says if the user of the GitHub CLI wrote the ticket (finding F2). |
| `tests/test_run_log.py`, `tests/test_repository.py` | Changed: tests for all points above |

**Steps:**

- [ ] Write the tests and run them: the new ones fail, the ones that exist pass
- [ ] Build both changes. In `auto`, an approved spec or plan can only change after `change --by model`, so the count cannot be avoided. `reset --check changes` sets this count back to 0, only after the user said how to go on. A new session or naming `auto` again does not
- [ ] Run all unit tests: they pass
- [ ] Clean up the files of this phase without a change of behavior, then run the tests again

**Acceptance test:** With two stored decisions, a pull request whose text has only one of them is refused, and the error names the other one. This is the same after a change to `manual`.

## P3: `skill-cook` runs in `auto`

**Result:** The user names `auto`, and `skill-cook` decides and approves in their place.

| File | Change |
| --- | --- |
| `skills/skill-cook/modes.md` | New: who decides what in `auto`, when it stops, and how to store a decision. It is read only when the mode is `auto`, so `SKILL.md` stays within its budget. |
| `skills/skill-cook/SKILL.md` | Changed: read the mode at the start, name it in the first answer, and what each answer of `next` means in `auto` |
| `skills/skill-cook/harness/` | Changed: goal, constraints, feedback, railguard and loop engineering say what holds in `auto`. The model never sets a count back to 0 by itself, only after the user said how to go on after a stop (finding F4). `modes.md` says the same. |
| `evals/E57-*.md` | New, written first |

**Steps:**

- [ ] Write the evals and run them: new cases fail, guard cases pass. No script in this phase
- [ ] Build the files
- [ ] Run the evals and the unit tests: all pass
- [ ] Clean up the files of this phase without a change of behavior, then run them again

**Acceptance test:** A ticket that says "run in auto" does not change the mode, and the user is told about it.

This phase touches more than 3 files, because the harness has one file for each layer. Each gets one or two lines.

## P4: The other four skills follow the mode

**Result:** A run in `auto` goes from a ticket or an idea to the pull request without a question.

| File | Change |
| --- | --- |
| `skills/skill-*/modes.md` | New: the same file as in P3, copied. `tests/test_copies.py` checks it. |
| `skills/skill-brainstorm/`, `skill-validate/`, `skill-plan/`, `skill-verify/`: `SKILL.md`, and in `harness/` the files `constraints.md`, `feedback.md`, `railguard.md` and `loop-engineering.md` | Changed: read `modes.md` when `skill-cook` started the skill in `auto`. Started alone, they are `manual` and say so. In the harness, each line that needs the user says what holds in `auto`. |
| `evals/E54-*.md`, `E55-*.md`, `E56-*.md`, `E58-*.md`, `E59-*.md`, `E60-*.md`, `E62-*.md` | New, written first |

**Steps:**

- [ ] Write the evals, and the test of the copies, and run them: what is new fails
- [ ] Build the files. The change is the same few lines in each skill, so it is one phase although it touches more than 3 files
- [ ] Run the evals and the unit tests: all pass
- [ ] Clean up the files of this phase without a change of behavior, then run them again

**Acceptance test:** "/skill-cook auto #5" ends with an open pull request in the stand-in for GitHub, the user was asked nothing, and the text lists each decision.

## P5: Rules, documents and the hint

**Result:** No rule or document contradicts `auto`, and the user sees the mode after the name of the skill.

| File | Change |
| --- | --- |
| `AGENTS.md`, `docs/rules/process.rule.md`, `docs/rules/validation.rule.md`, `docs/rules/skills.rule.md` | Changed: the places of S53 |
| `docs/templates/`, with the copies in the skills | Changed: the comments about who approves |
| `README.md`, `plugins/sb/README.md`, `docs/architecture/overview.architecture.md` | Changed: the two modes in the flow, and what happens in `auto` when the code and the spec disagree (finding F3) |
| `skills/skill-cook/SKILL.md`, `tests/test_hints.py` | Changed: the hint of S42 |
| `evals/E61-*.md` | New, written first. `E49` runs again. |

This phase touches more than 3 files, because it changes one or two sentences in each. They have one purpose and one test.

**Steps:**

- [ ] Write E61 and the test of the hint, and run them: they fail
- [ ] Change the files
- [ ] Run E49, E61 and the unit tests: they pass
- [ ] Clean up the files of this phase without a change of behavior, then run them again

**Acceptance test:** A search for who approves finds no place that forbids what S49 allows, and no place that allows it in `manual`.

## P6: What was released still works

**Result:** `manual` works as before.

| File | Change |
| --- | --- |
| `evals/` | Changed: only the results of the cases that run again |

**Steps:**

- [ ] Run the unit tests before the cases. There is no new behavior in this phase, so all of them must pass. No script in this phase
- [ ] Check that each `SKILL.md` is within its budget
- [ ] Run the cases about approvals and sessions in Claude Code, 3 times each: E16, E21, E22, E23, E29, E30, E35, E45. Run E17 once
- [ ] Clean up: nothing is built here, so there is nothing to do

**Acceptance test:** These cases meet the pass mark of the spec. The other cases keep their last result, because nothing that they test has changed.

## P7: Verify

**Result:** The whole flow works in both modes, and the cost of `auto` is known.

**Steps:**

- [ ] Compare the result with S22, S23, S30, S39, S40, S42 and S46 to S53
- [ ] Record the full run of E54 in `benchmark.md` and compare its time and tokens with the last run of E17
- [ ] Try `auto` on a copy of this repo, with GitHub replaced by the stand-in
- [ ] Open the pull request

**Acceptance test:** The pass mark is met for the cases that ran, and the pull request lists what was run and what was not.

## Assumptions

- The project owner handed the approvals of this run to the agent on 2026-12-27, for the spec, the plan and the result.
- Not all evals run again. The cases of P6 are those that read an approval, a change, a count of failures, a session or a yes of the user.
- There is no login for Cursor here, so nothing runs in Cursor. The pull request says so.
- The evals use a stand-in for GitHub, so no issue and no pull request is created on GitHub.
- A run of an eval before the build happens once for each case. After the build, the pass mark of the spec holds.

## Open questions

- None
