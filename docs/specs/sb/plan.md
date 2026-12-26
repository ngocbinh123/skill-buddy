# Plan: sb

- **Status:** Approved
- **Issue:** #53
- **Spec:** [spec.md](spec.md)
- **Spec fingerprint:** `9368a361b271f07407c924b56b56e02ac40c3398d896280dcb70a302ffabb80f`

## Phases

| ID | Phase | Depends on | Covers | Evals |
| --- | --- | --- | --- | --- |
| P1 | A hint after each skill name | None | S42 | E49 |
| P2 | What was released still works | P1 | S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11, S12, S13, S14, S15, S16, S17, S18, S19, S20, S21, S22, S23, S24, S25, S26, S27, S28, S29, S30, S31, S32, S33, S34, S35, S36, S37, S38, S39, S40, S41 | E1, E2, E3, E4, E5, E6, E7, E8, E9, E10, E11, E12, E13, E14, E15, E16, E17, E18, E19, E20, E21, E22, E23, E24, E25, E26, E27, E28, E29, E30, E31, E32, E33, E34, E35, E36, E37, E38, E39, E40, E41, E42, E43, E44, E45, E46, E47, E48 |
| P3 | Verify | P1, P2 | All | All |

Paths without a folder in front are in `plugins/sb/`.

## P1: A hint after each skill name

**Result:** In Claude Code the user sees what to type after the name of a skill.

| File | Change |
| --- | --- |
| `skills/skill-*/SKILL.md` | Changed: one line `argument-hint` in the front matter, with the text in single quotes, because YAML cuts it at `#` without them |
| `tests/test_hints.py` | New: the whole line of each skill, with its quotes, is the one of the spec |
| `evals/E49-*.md` | New, written first |
| `README.md` | Changed: one sentence about the hint |

**Steps:**

- [ ] Write the test and the eval and run them: both fail
- [ ] Add the line to the five skills
- [ ] Run both again: they pass in Claude Code. Record Cursor as "Not run"
- [ ] Commit the phase

**Acceptance test:** In a terminal with Claude Code, each of the five names is followed by its hint.

## P2: What was released still works

**Result:** The hint changes nothing in how the skills start and work.

| File | Change |
| --- | --- |
| None | Only the front matter changes, not the instructions, the rules and the scripts |

**Steps:**

- [ ] Compare the five `SKILL.md` with the last release: only the line of the hint is new
- [ ] Run the unit tests and `claude plugin validate plugins/sb --profile directory --strict`
- [ ] Run the cases in which a user starts a skill by its name or in words, in Claude Code, 3 times each: E1, E2, E9, E33, E35, E41, E47, E48
- [ ] Commit the phase

**Acceptance test:** The tests and the check pass, and these cases meet the pass mark of the spec in Claude Code. The other cases keep their last result, because nothing that they test has changed.

## P3: Verify

**Result:** The project owner sees the hint in the beta before users of Claude Code get it.

**Steps:**

- [ ] Run E17 once in Claude Code
- [ ] Record the run in `benchmark.md`
- [ ] Show the result to the project owner. After a yes, open the pull request
- [ ] After the merge the workflow makes the beta. The project owner tries it in Claude Code
- [ ] Before `.cursor-plugin/marketplace.json` names a version with the hint, the project owner copies `plugins/sb` to `~/.cursor/plugins/local/sb` and checks that the five skills are in the list

**Acceptance test:** The pull request lists what was run and what was not.

## Assumptions

- The project owner agreed to issue #53 with the texts of the hints.
- Not all evals run again, because only one line in the front matter changes. The project owner approves that with this plan.
- There is no login for Cursor here. So E17, E47, E48 and E49 do not run in Cursor for this version, and "The skills still load in Cursor" of the issue stays open in the pull request. No user of Cursor gets the change until then, because their list stays at 0.2.2. The project owner accepts this with the plan.
- This version has no trial on a real project, which `SKILL-4` asks for. E17 runs in a made-up repo. The project owner accepts this exception with the plan.

## Open questions

- None
