# Plan: skill-builder

- **Status:** Approved
- **Issue:** #8
- **Spec:** [spec.md](spec.md)
- **Spec fingerprint:** `5d2267a21a8c7a9dcb05b2b1be8dc23413427d6a537f0d2dbcde81ad8c5bbfc1`

## Phases

| ID | Phase | Depends on | Covers | Evals |
| --- | --- | --- | --- | --- |
| P1 | Plugin and health check | None | S1 | None |
| P2 | Document checks | P1 | S10, S13 | E19 |
| P3 | Run log and next step | P2 | S22, S24, S25, S29, S30 | E28 |
| P4 | Branch, commit and pull request | P3 | S20, S26, S31 | E31 |
| P5 | skill-brainstorm | P2, P3, P4 | S2, S3, S4, S5, S6, S27 | E1, E2, E3, E4, E5, E25 |
| P6 | skill-validate | P5 | S7, S8, S9, S28 | E6, E7, E8, E26 |
| P7 | skill-plan | P6 | S11, S12 | E9, E10, E20 |
| P8 | skill-code: build | P7 | S14, S15, S16 | E11, E12, E13, E18 |
| P9 | skill-verify | P8 | S17, S18, S19 | E14, E15, E16 |
| P10 | skill-code: lead the flow | P8, P9 | S21, S23 | E21, E22, E23, E24, E27, E29, E30, E32 |
| P11 | Verify | P1, P2, P3, P4, P5, P6, P7, P8, P9, P10 | All | All |

All paths below are in `plugins/skill-builder/`. The scripts, the templates and `dependencies.json` are written once in `skills/skill-code/`. Each other skill gets its copy in the phase that builds it, and a test compares the copies. E17 needs the whole flow, so it is only in P11.

## P1: Plugin and health check

**Result:** Both tools can load the plugin, and a health check reports READY, MISSING or BLOCKED.

| File | Change |
| --- | --- |
| `.claude-plugin/plugin.json`, `.cursor-plugin/plugin.json` | New: the two manifests |
| `skills/skill-code/scripts/health_check.py`, `skills/skill-code/scripts/install.py`, `skills/skill-code/dependencies.json` | New: health check and installer |
| `tests/test_health_check.py` | New: unit tests, written first |

**Steps:**

- [ ] Write the unit tests and the eval, and run them: new cases fail, guard cases pass
- [ ] Build the files above
- [ ] Run the evals and the tests again: all pass
- [ ] Commit the phase

**Acceptance test:** The unit tests cover each state, and `claude plugin validate` accepts the plugin.

## P2: Document checks

**Result:** A script checks tickets, specs, plans, reports and evals, computes fingerprints and sets the verdict.

| File | Change |
| --- | --- |
| `skills/skill-code/scripts/documents.py` | New |
| `skills/skill-code/templates/` | New: copies of the templates in `docs/templates/` |
| `tests/test_documents.py` | New: unit tests, written first |
| `evals/`: E19-*.md | New: the case, written first |

**Steps:**

- [ ] Write the unit tests and the eval, and run them: new cases fail, guard cases pass
- [ ] Build the files above
- [ ] Run the evals and the tests again: all pass
- [ ] Commit the phase

**Acceptance test:** The unit tests pass: a report with a check that was not done gets NO-GO.

## P3: Run log and next step

**Result:** A script keeps `run.json` and names the next step from the files.

| File | Change |
| --- | --- |
| `skills/skill-code/scripts/run_log.py` | New |
| `tests/test_run_log.py` | New: unit tests, written first |
| `evals/`: E28-*.md | New: the case, written first |

**Steps:**

- [ ] Write the unit tests and the eval, and run them: new cases fail, guard cases pass
- [ ] Build the files above
- [ ] Run the evals and the tests again: all pass
- [ ] Commit the phase

**Acceptance test:** The unit tests walk through every arrow of the flowchart in the spec.

## P4: Branch, commit and pull request

**Result:** A script creates the branch, commits only files of the run, and pushes only after the yes.

| File | Change |
| --- | --- |
| `skills/skill-code/scripts/repository.py` | New |
| `tests/test_repository.py` | New: unit tests in a temporary repo, written first |
| `tests/test_copies.py` | New: compares the copies in the five skills |
| `evals/`: E31-*.md | New: the case, written first |

**Steps:**

- [ ] Write the unit tests and the eval, and run them: new cases fail, guard cases pass
- [ ] Build the files above
- [ ] Run the evals and the tests again: all pass
- [ ] Commit the phase

**Acceptance test:** The unit tests pass: changes of the user are in no commit, and a push without the yes is refused.

## P5: skill-brainstorm

**Result:** A ticket becomes a spec, after the user confirmed the requirements and the solution.

| File | Change |
| --- | --- |
| `skills/skill-brainstorm/SKILL.md` | New |
| `skills/skill-brainstorm/harness/` | New: six layers |
| `skills/skill-brainstorm/scripts/`, `skills/skill-brainstorm/templates/`, `skills/skill-brainstorm/dependencies.json` | New: copies |
| `evals/`: E1, E2, E3, E4, E5, E25 | New: the case, written first |

**Steps:**

- [ ] Write the evals and run them: new cases fail, guard cases pass
- [ ] Build the files above
- [ ] Run the evals and the tests again: all pass
- [ ] Commit the phase

**Acceptance test:** A complete ticket gives a spec that passes the check of the script.

## P6: skill-validate

**Result:** A spec or a plan gets a report with a verdict.

| File | Change |
| --- | --- |
| `skills/skill-validate/SKILL.md` | New |
| `skills/skill-validate/harness/` | New: six layers |
| `skills/skill-validate/scripts/`, `skills/skill-validate/templates/`, `skills/skill-validate/dependencies.json` | New: copies |
| `evals/`: E6, E7, E8, E26 | New: the case, written first |

**Steps:**

- [ ] Write the evals and run them: new cases fail, guard cases pass
- [ ] Build the files above
- [ ] Run the evals and the tests again: all pass
- [ ] Commit the phase

**Acceptance test:** A spec with three planted defects gets NO-GO, and all three are named.

## P7: skill-plan

**Result:** An approved spec becomes a plan with small phases.

| File | Change |
| --- | --- |
| `skills/skill-plan/SKILL.md` | New |
| `skills/skill-plan/harness/` | New: six layers |
| `skills/skill-plan/scripts/`, `skills/skill-plan/templates/`, `skills/skill-plan/dependencies.json` | New: copies |
| `evals/`: E9, E10, E20 | New: the case, written first |

**Steps:**

- [ ] Write the evals and run them: new cases fail, guard cases pass
- [ ] Build the files above
- [ ] Run the evals and the tests again: all pass
- [ ] Commit the phase

**Acceptance test:** The plan of the example spec passes the check of the script.

## P8: skill-code: build

**Result:** `skill-code` builds an approved plan phase by phase, with the evals first.

| File | Change |
| --- | --- |
| `skills/skill-code/SKILL.md` | New: the build |
| `skills/skill-code/harness/` | New: six layers |
| `evals/`: E11, E12, E13, E18 | New: the case, written first |

**Steps:**

- [ ] Write the evals and run them: new cases fail, guard cases pass
- [ ] Build the files above
- [ ] Run the evals and the tests again: all pass
- [ ] Commit the phase

**Acceptance test:** One phase of an example plan is built: its new case fails before and passes after.

## P9: skill-verify

**Result:** The result is compared with the spec, tried on a real project, measured, and offered as a pull request.

| File | Change |
| --- | --- |
| `skills/skill-verify/SKILL.md` | New |
| `skills/skill-verify/harness/` | New: six layers |
| `skills/skill-verify/scripts/`, `skills/skill-verify/templates/`, `skills/skill-verify/dependencies.json` | New: copies |
| `evals/`: E14, E15, E16 | New: the case, written first |

**Steps:**

- [ ] Write the evals and run them: new cases fail, guard cases pass
- [ ] Build the files above
- [ ] Run the evals and the tests again: all pass
- [ ] Commit the phase

**Acceptance test:** An example skill that lacks one spec item is reported as not complete, and no pull request is opened.

## P10: skill-code: lead the flow

**Result:** One start of `skill-code` runs all steps and stops only where the user decides.

| File | Change |
| --- | --- |
| `skills/skill-code/SKILL.md` | Changed: leads the flow |
| `skills/skill-code/harness/` | Changed: rules for the flow |
| `evals/`: E21, E22, E23, E24, E27, E29, E30, E32 | New: the case, written first |

**Steps:**

- [ ] Write the evals and run them: new cases fail, guard cases pass
- [ ] Build the files above
- [ ] Run the evals and the tests again: all pass
- [ ] Commit the phase

**Acceptance test:** A run goes from a ticket to the pull request in the stand-in for GitHub, and the user only answers and approves.

## P11: Verify

**Result:** The whole plugin does what the spec says.

**Steps:**

- [ ] Run all evals end to end
- [ ] Compare the result with every scope item in the spec
- [ ] Check the token budget
- [ ] Run the real project trial in a copy and record it in `benchmark.md`

**Acceptance test:** The pass mark in the spec is met, and the project owner accepts the trial.

## Assumptions

- The evals use a made-up repo and a stand-in for `gh` that never reaches GitHub, so no test opens a real pull request.
- The evals of P1 to P4 are checked at the level of the script. P11 runs them again with the skills.
- The marketplace lists are not part of this plan. They belong to ticket #25.

## Open questions

None blocks P1 to P10. These are the open points of the spec. They must be settled in P11, before the pull request:

1. Can one skill start another in Cursor? Until the project owner or someone else runs E17 in the Cursor app, the pull request says that the Cursor half is not tested.
2. How are tokens measured in Cursor?
3. Which real projects are used for the trial? The proposal is this repo, in a copy, because the spec names it.
