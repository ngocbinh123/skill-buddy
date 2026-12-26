# Plan: sb

- **Status:** Approved
- **Issue:** #43
- **Spec:** [spec.md](spec.md)
- **Spec fingerprint:** `acae94a8dffeccefb8c9075d33f4e6de7973a30e2b22830ac34da663046f05aa`

## Phases

| ID | Phase | Depends on | Covers | Evals |
| --- | --- | --- | --- | --- |
| P1 | skill-cook starts the next skill | None | S1, S21 | E32, E47, E48 |
| P2 | Version, guides and rule | P1 | S32, S33 | E42, E43 |
| P3 | What 0.2.0 can do still works | P1 | S2, S3, S4, S5, S6, S7, S8, S9, S10, S11, S12, S13, S14, S15, S16, S17, S18, S19, S20, S22, S23, S24, S25, S26, S27, S28, S29, S30, S31, S34, S35, S36, S37, S38, S39, S40, S41 | E1, E2, E3, E4, E5, E6, E7, E8, E9, E10, E11, E12, E13, E14, E15, E16, E18, E19, E20, E21, E22, E23, E24, E25, E26, E27, E28, E29, E30, E31, E33, E34, E35, E36, E37, E38, E39, E40, E41, E44, E45, E46 |
| P4 | Verify | P1, P2, P3 | All | All |

Paths without a folder in front are in `plugins/sb/`. The scripts are copied into the other four skills, and a test compares the copies.

## P1: skill-cook starts the next skill

**Result:** In Cursor the flow goes on without a command from the user, and a skill of the repo with the same name is never started.

| File | Change |
| --- | --- |
| `skills/skill-cook/scripts/start_skill.py` | New: prints the instructions of a skill that lies next to `skill-cook` |
| `skills/skill-cook/SKILL.md`, `skills/skill-cook/harness/constraints.md` | Changed: the three ways, the full name, the exception |
| `tests/test_start_skill.py`, `evals/E47-*.md`, `evals/E48-*.md`, `evals/E32-*.md` | New or changed, written first |
| `evals/E17-*.md` | Changed: in Cursor the run starts from an idea |

**Steps:**

- [ ] Write the unit tests and the evals and run them: new cases fail, guard cases pass
- [ ] Change the files above
- [ ] In way 3, name the skill as `/sb:skill-plan` if the tool knows the full name
- [ ] Run the evals and the tests again: all pass
- [ ] Commit the phase

**Acceptance test:** `/skill-cook` with an idea leads to the questions of `skill-brainstorm` in one answer, in Claude Code and in the Cursor CLI, also in a repo with a changed `skill-brainstorm`.

## P2: Version, guides and rule

**Result:** Users get 0.2.1, and the guides for Cursor describe the import that works.

| File | Change |
| --- | --- |
| `.claude-plugin/marketplace.json`, `.cursor-plugin/marketplace.json`, both `plugin.json` | Changed: version 0.2.1 and tag `sb-v0.2.1` |
| `README.md` of the plugin, `docs/guidelines/install-from-cursor.guideline.md`, `docs/guidelines/deliver-to-cursor.guideline.md`, `docs/architecture/overview.architecture.md` | Changed: the import works, how to update, how the next skill is started |
| `docs/rules/skills.rule.md` | Changed: one sentence in `SKILL-1`, as in the spec |

**Steps:**

- [ ] Read the guides as a new user of Cursor and list what is wrong
- [ ] Change the files above
- [ ] Read them again: nothing on the list is left
- [ ] Commit the phase

**Acceptance test:** The test of the lists passes, and no guide says that the import fails.

## P3: What 0.2.0 can do still works

**Result:** The user of Claude Code sees the same steps as before.

| File | Change |
| --- | --- |
| `evals/` | Changed: results of this version |

**Steps:**

- [ ] Run the evals of 0.2.0 again: all are guard cases and pass
- [ ] Commit the phase

**Acceptance test:** The cases that protect the user pass 3 of 3 times, the others at least 2 of 3 times. If the first two runs of such a case pass, the third one is left out, because it cannot change the result.

## P4: Verify

**Result:** The whole plugin does what the spec says.

**Steps:**

- [ ] Run E17 in Claude Code, and in the Cursor CLI from an idea to the pull request
- [ ] Run one trial in a copy of this repo, in Claude Code, from an idea to the pull request in the stand-in for GitHub
- [ ] Compare the result with every scope item in the spec
- [ ] Check the token budget
- [ ] Record the runs in `benchmark.md` and compare the trial with the last one

**Acceptance test:** The pass mark in the spec is met.

## Assumptions

- The evals use a stand-in for `gh`, so no test creates a real issue or pull request.
- An install or an update is tested with an empty `CLAUDE_CONFIG_DIR` and a local copy of this repo with local tags.
- "Do it in one go up to the merge" from the project owner is the approval of this plan after a GO.
- The project owner asked for 0.2.1 with its release, and creates the release on GitHub. The merge and the release follow each other directly, because the lists name the new tag from the merge on.
- E42: the five names of 0.2.0 were seen in the Cursor CLI on 2026-12-26 after the import from GitHub. The names do not change. The project owner started `skill-brainstorm` and `skill-code` of 0.1.0 in the app.
- Tokens in Cursor are taken from the output of the CLI. For the app they are not measured.
- The project owner tries E47 in the Cursor app after the release.

## Open questions

- None
