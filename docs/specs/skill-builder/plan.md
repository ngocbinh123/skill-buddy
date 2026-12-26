# Plan: sb

- **Status:** Approved
- **Issue:** #39
- **Spec:** [spec.md](spec.md)
- **Spec fingerprint:** `527b690f2447836c518ed7e6775483e4a56bc928adca11ea233d060c1880104d`

## Phases

| ID | Phase | Depends on | Covers | Evals |
| --- | --- | --- | --- | --- |
| P1 | New names, old behavior | None | S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11, S12, S13, S14, S15, S16, S17, S18, S19, S20, S21, S22, S23, S24, S25, S26, S27, S28, S29, S30, S31, S32, S33 | E1, E2, E3, E4, E6, E7, E8, E9, E10, E11, E12, E13, E14, E15, E16, E17, E18, E19, E20, E21, E22, E23, E24, E25, E26, E27, E28, E29, E30, E31, E32, E42, E43 |
| P2 | GitHub: clear problems, ticket numbers, new issues | P1 | S34, S35, S40 | None |
| P3 | Use cases in the spec | P1 | S41 | E44 |
| P4 | From an idea to a spec | P2, P3 | S5, S34, S37, S38, S39, S40 | E5, E34, E35, E36, E37, E38, E39, E46 |
| P5 | skill-cook understands how to start | P4 | S34, S35, S36 | E33, E40, E41, E45 |
| P6 | Documents for users and maintainers | P5 | S32, S33 | None |
| P7 | Verify | P1, P2, P3, P4, P5, P6 | All | All |

Paths without a folder in front are in `plugins/sb/`. The scripts, the templates and the copies in the other four skills change together, and a test compares them. S1 to S31 were built in 0.1.0. P1 keeps them working, so their evals are guard cases there. E28 gets the new line "the old evals still pass". The evals of P1 to P5 run in Claude Code. The runs in Cursor belong to P7.

## P1: New names, old behavior

**Result:** The plugin is `sb` and the flow is started with `/skill-cook`. Everything that 0.1.0 can do still works, also for a run that was started with it.

| File | Change |
| --- | --- |
| `skills/*/SKILL.md`, `skills/*/harness/` | Changed: new names; `skill-cook` reads the old file with rules if there is no new one |
| `plugins/skill-builder/` to `plugins/sb/`, `skills/skill-code/` to `skills/skill-cook/`, `docs/specs/skill-builder/` to `docs/specs/sb/` | Moved |
| `skills/skill-cook/scripts/run_log.py` | Changed: reads the old name |
| `.claude-plugin/marketplace.json`, `.cursor-plugin/marketplace.json`, both `plugin.json` | Changed: name, version 0.2.0, `renames` |
| `tests/`, `evals/` | Changed: names; New: E42, E43 |

**Steps:**

- [ ] Write the unit tests and the evals and run them: new cases fail, guard cases pass
- [ ] Change the files above
- [ ] Run the evals and the tests again: all pass
- [ ] Commit the phase

**Acceptance test:** The unit tests pass with the new names, and a stored `run.json` of 0.1.0 leads to the right next step.

## P2: GitHub: clear problems, ticket numbers, new issues

**Result:** Scripts tell the GitHub problems apart, read a ticket number or address, and create one issue.

| File | Change |
| --- | --- |
| `skills/skill-cook/scripts/github_access.py` | New: finds the reason |
| `skills/skill-cook/scripts/health_check.py`, `dependencies.json` | Changed: shows that reason |
| `skills/skill-cook/scripts/repository.py` | Changed: ticket reference, create the issue once |
| `tests/` | New: unit tests, written first |

**Steps:**

- [ ] Write the unit tests and run them: new tests fail, old tests pass
- [ ] Change the files above
- [ ] Run the unit tests again: all pass
- [ ] Commit the phase

**Acceptance test:** The unit tests show four different messages, and two calls with the same text lead to one issue.

## P3: Use cases in the spec

**Result:** A spec with a use case that has no eval is refused by the script.

| File | Change |
| --- | --- |
| `docs/templates/spec.template.md` and its copies | Changed: section "Use cases" |
| `skills/skill-cook/scripts/documents.py` | Changed: checks the use cases |
| `tests/`, `evals/` | New: tests and cases, written first |

**Steps:**

- [ ] Write the unit tests and the evals and run them: new cases fail, guard cases pass
- [ ] Change the files above
- [ ] Run the evals and the tests again: all pass
- [ ] Commit the phase

**Acceptance test:** The unit test with a use case without an eval gets a problem that names it.

## P4: From an idea to a spec

**Result:** `skill-brainstorm` asks about an idea, shows a summary with the text of the ticket, and creates the ticket after a yes.

| File | Change |
| --- | --- |
| `skills/skill-brainstorm/SKILL.md`, `skills/skill-brainstorm/harness/` | Changed: the way from an idea, and the choice without GitHub |
| `evals/` | New: cases, written first |

**Steps:**

- [ ] Write the unit tests and the evals and run them: new cases fail, guard cases pass
- [ ] Change the files above
- [ ] Run the evals and the tests again: all pass
- [ ] Commit the phase

**Acceptance test:** An idea in one sentence leads to one issue and a spec that passes the check, and to nothing without a yes.

## P5: skill-cook understands how to start

**Result:** `skill-cook` takes an idea, goes on with a run, or asks which one is meant.

| File | Change |
| --- | --- |
| `skills/skill-cook/SKILL.md`, `skills/skill-cook/harness/` | Changed: start, and the choice without GitHub |
| `skills/skill-cook/scripts/run_log.py` | Changed: lists the runs that are not finished |
| `evals/` | New: cases, written first |

**Steps:**

- [ ] Write the unit tests and the evals and run them: new cases fail, guard cases pass
- [ ] Change the files above
- [ ] Run the evals and the tests again: all pass
- [ ] Commit the phase

**Acceptance test:** "làm tiếp skill này" names the open run, and "làm cho tôi một skill đếm ghi chú" leads to questions, not to a request for a ticket number.

## P6: Documents for users and maintainers

**Result:** A new user finds the new names, the start from an idea, and the way from 0.1.0 to 0.2.0.

| File | Change |
| --- | --- |
| `plugins/sb/README.md`, `README.md`, `AGENTS.md` | Changed |
| `docs/architecture/overview.architecture.md`, `docs/README.md`, `docs/guidelines/` | Changed |
| `docs/rules/installation.rule.md` and examples in other rules | Changed: only the names |

**Steps:**

- [ ] Read the documents as a new user and list what is wrong
- [ ] Change the files above
- [ ] Read the documents again: nothing on the list is left
- [ ] Commit the phase

**Acceptance test:** No document tells a user to type an old name, except where the way from 0.1.0 is explained.

## P7: Verify

**Result:** The whole plugin does what the spec says.

**Steps:**

- [ ] Run all evals end to end, without permission to read the plugin folder
- [ ] Compare the result with every scope item in the spec
- [ ] Check the token budget
- [ ] Run two trials in copies of this repo: from an idea to the pull request in the stand-in for GitHub, and the enhancement of a skill that exists. Record them in `benchmark.md`.
- [ ] Update from 0.1.0 to the new version with an empty `CLAUDE_CONFIG_DIR` and a local copy of this repo with local tags that are not pushed. Then start `/skill-cook` as a new user.
- [ ] The project owner runs E17 and E42 in the Cursor app with the branch, and the trial in a React Native app. The pull request is opened after these runs, or after the owner changed the spec.

**Acceptance test:** The pass mark in the spec is met, and the project owner accepts the trial.

## Assumptions

- The evals use the same made-up repo and the same stand-in for `gh` as in 0.1.0, so no test creates a real issue or a real pull request.
- Every test of an install or an update, also E43 in P1, uses an empty `CLAUDE_CONFIG_DIR` and a local copy of this repo with local tags. The list in the copy points to the copy, not to GitHub. So the settings of the owner stay as they are.
- P1 moves many files, but changes only names in them. A split would leave the plugin broken between two phases.
- The update from the real repo on GitHub can be tested only after the tag. That is a step of the release, not of this plan.
- The folder of this plan moves to `docs/specs/sb/` in P1.

## Open questions

None blocks P1 to P6. The points under "These can wait" in the spec are settled in P7:

1. The five names, E17 and the React Native trial need the Cursor app and the projects of the project owner.
2. The import from GitHub failed in Cursor. The reason is looked for in P7, with the new version. If it stays unknown, the README explains the local copy.
3. Tokens in Cursor stay "not measured".
