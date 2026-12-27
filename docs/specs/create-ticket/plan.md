# Plan: create-ticket

- **Status:** Approved
- **Issue:** #83
- **Spec:** [spec.md](spec.md)
- **Spec fingerprint:** `cc0579c832ff43f49a44079bfb94afe4ed190d1f7c9d411880b11711435268a9`

## Phases

| ID | Phase | Depends on | Covers | Evals |
| --- | --- | --- | --- | --- |
| P1 | The agent gets its model in every tool | None | S3, S22 | E74, E88, E89 |
| P2 | The user knows which model runs | P1 | S22, S23 | E90 |
| P3 | What was built already still works | P2 | S1, S2, S4, S5, S6, S7, S8, S9, S10, S11, S12, S13, S14, S15, S16, S17, S18, S19, S20, S21 | E63, E64, E65, E66, E67, E68, E69, E70, E71, E72, E73, E75, E76 |
| P4 | Verify | P1, P2, P3 | All | All |

Paths without a folder in front are in `plugins/sb/`. The change of `estimate-story-point` belongs to this run too. Its spec is changed and validated with this one, and its `SKILL.md` stays as it is, because it already has `model: haiku` and names no tool.

## P1: The agent gets its model in every tool

**Result:** The agent runs on Sonnet where the tool offers this name, and on the default model elsewhere. Haiku finishes the ticket in Claude Code.

| File | Change |
| --- | --- |
| `skills/create-ticket/SKILL.md` | Changed: the part about an analysis or a proposed solution |
| `evals/E88-*.md`, `evals/E89-*.md` | New, written first |

**Steps:**

- [ ] Write the evals and run them: new cases fail, guard cases pass. No script in this phase
- [ ] Say when the model is `sonnet`, when it is left out, that the skill waits for the agent in the foreground, and what the report says if the analysis did not run on Sonnet
- [ ] Run E74, E88 and E89, three times each: they pass
- [ ] Clean up the files of this phase without a change of behavior, then run them again

**Acceptance test:** In a chat on Opus, `/create-ticket auto` with the wish for a proposed solution uses Haiku and Sonnet only. With an agent tool that does not know `sonnet`, no other name is tried.

## P2: The user knows which model runs

**Result:** The documents say it for Claude Code and Cursor, and the owner can measure in Cursor.

| File | Change |
| --- | --- |
| `README.md` in `plugins/sb/` | Changed: a short part about the model of both skills |
| `docs/specs/create-ticket/benchmark.md`, `docs/specs/estimate-story-point/benchmark.md` | Changed: Cursor is "not measured", with the way to measure the time and to see the model |
| `evals/E90-*.md` | New, written first |

**Steps:**

- [ ] Write E90 and run it: it fails. No script in this phase
- [ ] Change the documents. The commands for Cursor come from the help of its CLI, and the text says that they were not tried with a login
- [ ] Run E90: it passes
- [ ] Clean up the files of this phase without a change of behavior, then run it again

**Acceptance test:** Someone who never saw this repo can say which model runs in each tool, and what to type to test both skills in Cursor.

## P3: What was built already still works

**Result:** Nothing else has changed for the user.

**Steps:**

- [ ] Run E63 to E73 with the new `SKILL.md` as often as the pass mark says, the unit tests for E75, and E76. No script and no new eval in this phase
- [ ] If a case fails, find out if the change of P1 is the reason, and repair that
- [ ] Clean up: nothing is written here except results

**Acceptance test:** The pass mark is met for each of these cases.

## P4: Verify

**Result:** Both skills do what their specs say, except in Cursor, where nobody could run them.

**Steps:**

- [ ] Compare the result with every scope item. Results of P1 to P3 count if nothing changed after them
- [ ] Check the token budget of both `SKILL.md`
- [ ] Run the trial in a copy of this repo with a stand-in for GitHub, and record it in `benchmark.md`
- [ ] Open the pull request with one commit

**Acceptance test:** The pass mark in the spec is met, and the pull request names every criterion that needs a run in Cursor as open.

## Assumptions

- GitHub and the agent tool of another product are replaced by stand-ins. No test ticket is created on GitHub.
- There is no login for Cursor here, so nothing runs in Cursor.
- E77 to E87 of `estimate-story-point` are not run again, because no file of that skill changes.

## Open questions

- None
