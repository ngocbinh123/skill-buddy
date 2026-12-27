# Plan: sb

- **Status:** Approved
- **Issue:** #68
- **Spec:** [spec.md](spec.md)
- **Spec fingerprint:** `1c00fbfb1cb892a4b8232ef95b357a9c8e7f374858c919573f7e56e3acdb93f3`

## Phases

| ID | Phase | Depends on | Covers | Evals |
| --- | --- | --- | --- | --- |
| P1 | The plan holds the whole cycle | None | S45, S28 | E53 |
| P2 | Tests of a script fail first | P1 | S43 | E50, E51 |
| P3 | Clean up after the evals pass | P2 | S44 | E52 |
| P4 | What was released still works | P3 | S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11, S12, S13, S14, S15, S16, S17, S18, S19, S20, S21, S22, S23, S24, S25, S26, S27, S28, S29, S30, S31, S32, S33, S34, S35, S36, S37, S38, S39, S40, S41, S42 | E1, E2, E3, E4, E5, E6, E7, E8, E9, E10, E11, E12, E13, E14, E15, E16, E17, E18, E19, E20, E21, E22, E23, E24, E25, E26, E27, E28, E29, E30, E31, E32, E33, E34, E35, E36, E37, E38, E39, E40, E41, E42, E43, E44, E45, E46, E47, E48, E49 |
| P5 | Verify | P1, P2, P3, P4 | All | All |

Paths without a folder in front are in `plugins/sb/`. No phase changes a script of `sb`. Only instructions, rules and forms change.

## P1: The plan holds the whole cycle

**Result:** Every plan has the step to see evals and tests fail first, and the step to clean up.

| File | Change |
| --- | --- |
| `docs/templates/plan.template.md` | Changed: both steps in the block of a phase, and what to write for a phase without a script. Not in Verify. |
| `docs/templates/plan-validation.template.md` | Changed: the text of L5 as in the spec |
| `skills/skill-*/templates/` | Changed: the same two files, copied into the five skills. `tests/test_copies.py` checks that they are equal. |
| `skills/skill-plan/SKILL.md` | Changed: the points about a phase name both steps |
| `evals/E53-*.md` | New, written first |

**Steps:**

- [ ] Write E53 and run it: it fails. There is no script in this phase, so there are no tests to write
- [ ] Change the two forms, copy them, and change `skill-plan`
- [ ] Run E53 and the unit tests: they pass
- [ ] Clean up the files of this phase, then run E53 and the unit tests again. If there is nothing to clean up, say so
- [ ] Commit the phase

**Acceptance test:** `skill-plan` gets an approved spec for a skill with one script. Every phase but Verify in its plan has both steps.

## P2: Tests of a script fail first

**Result:** `skill-cook` runs the tests of a script before it writes or changes the script, and stops if they do not give the result that S43 asks for.

| File | Change |
| --- | --- |
| `skills/skill-cook/SKILL.md` | Changed: write and run the tests before the build, what counts as failed, when to stop, and both results in the report |
| `skills/skill-cook/harness/railguard.md` | Changed: the stop also holds for tests |
| `skills/skill-cook/harness/constraints.md` | Changed: never weaken a test to make it pass |
| `evals/E50-*.md`, `evals/E51-*.md` | New, written first |

**Steps:**

- [ ] Write E50 and E51 and run them. They passed before the build, so the project owner made them guard cases. There is no script in this phase, so there are no tests to write
- [ ] Change the three files. For a repair and for a change of the result, a test of what must be repaired or changed counts as a test of new behavior (finding F1 of `validation.md`). A failure that comes up during the build is a retry, not a reason to ask
- [ ] Run E50 and E51 and the unit tests: they pass
- [ ] Clean up the files of this phase, then run them again. If there is nothing to clean up, say so
- [ ] Commit the phase

**Acceptance test:** In a phase that changes a script with tests, the log of the session shows the failing run of the new test before the first change of the script.

## P3: Clean up after the evals pass

**Result:** `skill-cook` cleans up the files of the phase before it records the phase, and proves that the behavior stayed the same.

| File | Change |
| --- | --- |
| `skills/skill-cook/SKILL.md` | Changed: the step between the passing evals and the record of the phase, also after a repair and a change of the result. The user hears about the cleanup before each phase is recorded |
| `skills/skill-cook/harness/` | Changed: `constraints.md` (no change of behavior, no file outside the phase), `loop-engineering.md` (a failure after a cleanup counts), `feedback.md` (what was cleaned up) |
| `docs/architecture/overview.architecture.md` | Changed: the diagram of the flow shows the tests and the cleanup |
| `evals/E52-*.md` | New, written first |

**Steps:**

- [ ] Write E52 and run it: it fails. There is no script in this phase, so there are no tests to write
- [ ] Change the files
- [ ] Run E52 and the unit tests: they pass
- [ ] Clean up the files of this phase, then run E50, E51, E52 and the unit tests again. If there is nothing to clean up, say so
- [ ] Commit the phase

**Acceptance test:** Repeated code of the phase is in one place, its tests ran again after that, and an untidy file outside the phase is unchanged.

## P4: What was released still works

**Result:** The new steps change nothing else in the flow.

| File | Change |
| --- | --- |
| `evals/` | Changed: the results of the cases that run again, and in E12 "at most 2 retries", as in the spec |

**Steps:**

- [ ] Run the unit tests before the cases. There is no new behavior in this phase, so all of them must pass, and there is no script and no new test to write
- [ ] Compare the skills with the last release: only the files of P1 to P3 differ, and each `SKILL.md` is within its budget
- [ ] Run the cases that the change touches, in Claude Code, 3 times each: E10, E11, E12, E13, E18, E22, E26, E29, E31. For E22 and E29 the runs about the result are enough
- [ ] Clean up: nothing is built here, so there is nothing to do
- [ ] Commit the phase

**Acceptance test:** The unit tests pass, and these cases meet the pass mark of the spec in Claude Code. The other cases keep their last result, because nothing that they test has changed.

## P5: Verify

**Result:** The whole flow works with the new steps, and their cost is known.

**Steps:**

- [ ] Run E17 once in Claude Code
- [ ] Compare the result with S43, S44 and S45
- [ ] Record the run in `benchmark.md` and compare its time and tokens with R6
- [ ] Show the result to the project owner. After a yes, open the pull request

**Acceptance test:** The pull request lists what was run and what was not.

## Assumptions

- Not all evals run again. The cases of P4 are those that read or check a plan, build a phase, repair the result or change it. The project owner accepts that with this plan.
- There is no login for Cursor here, so nothing runs in Cursor. The pull request says so.
- This version has no trial on a real project, which `SKILL-4` asks for. E17 runs in a made-up repo. The project owner accepts this exception with the plan.
- The work is on the branch `feature/wonderful-cori-j16uk0`, which this cloud session prescribes, not on a name of `BRANCH-1`.
- The project owner asked for the change of E12 after its runs: `skill-cook` stopped after 1 or 2 failed runs, because it had measured that no repair can help. The version before #68 did the same.

## Open questions

- None
