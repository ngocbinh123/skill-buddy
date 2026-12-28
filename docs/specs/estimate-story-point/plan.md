# Plan: estimate-story-point

- **Status:** Approved
- **Issue:** #116
- **Spec:** [spec.md](spec.md)
- **Spec fingerprint:** `cfdea99064623214d159857149c9473bd524e0c63fb3ad58c191580ed42f99bc`

## Phases

| ID | Phase | Depends on | Covers | Evals |
| --- | --- | --- | --- | --- |
| P1 | The label has its new name and its color | None | S9, S16 | None |
| P2 | A script finds the cost and writes the closing message | P1 | S6, S15 | E86 |
| P3 | The short skill | P1, P2 | S1, S2, S3, S4, S5, S6, S7, S8, S10, S11, S12, S13, S15, S17 | E77, E78, E79, E80, E81, E82, E83, E84, E85, E89, E90, E91, E92, E93, E94 |
| P4 | Rules and documents | P3 | S14 | E87 |
| P5 | Verify | P1, P2, P3, P4 | All | All |

Paths without a folder in front are in `plugins/sb/`.

When P3 was built again, nothing in the spec had changed for P1, P2 and P4, which were built with the first version of this plan. Their files stayed, except the time in `README.md`, and their evals and tests ran again. P3 was built again, because the first short skill gave less stable numbers for real tickets.

After the code review, one thing in P1 changes: only a label with a number of the scale is a story point label. The file of E86 gets this one addition. P2, P3 and P4 stay as they are otherwise, and their tests and evals run again where the script matters.

## P1: The label has its new name and its color

**Result:** `story_points.py set 12 3` leaves `SP-3` in light yellow on the ticket, in place of `sp:8` or `sp:3`.

| File | Change |
| --- | --- |
| `skills/estimate-story-point/scripts/story_points.py` | Changed: the name, the two forms of a story point label, a color for each number, the correction of a wrong color |
| `tests/test_story_points.py` | Changed: the new names. New: the older form with the same number, each color, a wrong color, a color that GitHub refuses to correct. After the code review: `sp:21` moves from the labels that are replaced to those that stay, and `SP-42` stays |

**Steps:**

- [ ] Write the tests of the script and run them: what is new fails, what must stay the same passes. The eval E86 follows in P2, because it needs both scripts
- [ ] Change the script. It looks at the label in the repo, creates it with its color if it is absent, and adds it to the ticket. It corrects a wrong color after that. If GitHub refuses, it goes on and reports it in its answer
- [ ] The comparison of names goes on without regard to capital letters. `sp-3` counts as `SP-3`, `sp:3` does not and is removed. A label with a number outside the scale, such as `SP-42` or `sp:21`, stays
- [ ] Run the tests: all pass
- [ ] Clean up the files of this phase without a change of behavior, then run the tests again

**Acceptance test:** A ticket with `bug`, `SP-42`, `SP:8` and `sp:3`, in a repo with a gray `SP-3`, has `bug`, `SP-42` and `SP-3` after `set 12 3`, and only the color of `SP-3` is changed.

## P2: A script finds the cost and writes the closing message

**Result:** `set` prints the closing message ready to use, with the tokens and the duration, or "not measured".

| File | Change |
| --- | --- |
| `skills/estimate-story-point/scripts/request_cost.py` | New: finds the log of this chat, and gives tokens in, tokens out and seconds, or nothing |
| `skills/estimate-story-point/scripts/story_points.py` | Changed: `set` prints the closing message in place of JSON |
| `tests/test_request_cost.py`, `tests/test_story_points.py` | New and changed: the cases of E86. All logs are made up |
| `evals/E86-*.md` | Changed, written first |

**Steps:**

- [ ] Write E86 and the tests, and run them: what is new fails, what must stay the same passes
- [ ] Find the log by the ID of the chat, in the variable `CLAUDE_CODE_SESSION_ID`: `projects/*/<ID>.jsonl` in the folder of `CLAUDE_CONFIG_DIR`, or in `~/.claude` if this variable is not set. `CLAUDE_CODE_REMOTE_SESSION_ID` is another ID and is not used. Accept only an ID of letters, numbers and hyphens. Never take the newest file. Without this ID, or if not exactly one file matches, the cost is not measured
- [ ] Read only these fields of an entry: `type`, `isMeta`, `timestamp`, the kinds of the parts of a message, its ID, its `usage` (`input_tokens`, `cache_creation_input_tokens`, `cache_read_input_tokens`, `output_tokens`), and the command of a call of a tool, to find `read` and `set`
- [ ] Find the request that ran `read` for this ticket last, and the open request that runs `set`. A request starts with an entry of the type `user` that has no result of a tool and no `isMeta`. The tool adds entries with `isMeta` itself, such as the text of a skill, also in the middle of a request. Count each answer once by its ID. Add up the time of both requests, without the wait in between and without a "why?"
- [ ] Any problem with the log leads to "not measured", never to an error, because the label is set already
- [ ] The message names a label that was replaced only if there is one, and a color that is still wrong only if there is one
- [ ] Test it with these made-up logs too: the user types the name of the skill, and the user starts it in other words, so that the text of the skill comes after the first answer. That answer counts
- [ ] Run it once in a real chat with the stand-in for GitHub, and compare the numbers with those that Claude Code reports
- [ ] Run E86 and the tests: all pass
- [ ] Clean up the files of this phase without a change of behavior, then run them again

**Acceptance test:** With a made-up log of a chat that has a `read`, a "why?" and a `set` after a wait of ten minutes, the message has the tokens and the seconds of the first and the last request only, and no text of the log.

## P3: The short skill

**Result:** One estimate takes at most 15 seconds, gives a stable number, and ends with the closing message of the script.

| File | Change |
| --- | --- |
| `skills/estimate-story-point/SKILL.md` | Changed: at most 1,100 tokens, `model: haiku` and no field `effort`, `SP-3` in the description, the definitions and the rules between two rows from S5, the closing message of the script. The scale and the two modes stay. The six layers follow the harness table of the spec, with its new constraints about the cost, the log and commands at load |
| `evals/E77-*.md` to `evals/E85-*.md`, `evals/E89-*.md`, `evals/E90-*.md` | Changed where the spec changed: names of the labels, the line with the cost, the tickets of E79, no condition for the speed next to version 0.2.7 in E78, no field `effort` and the times side by side in E90. The field `Kind` of E81, E82, E84, E85 and E89 changes to `Guard`. All get new results |
| `evals/E91-*.md` to `evals/E94-*.md` | New, written first. E94 holds the numbers of the three tickets, and names them by their number |
| `../../docs/specs/estimate-story-point/benchmark.md` | Changed: the times side by side with version 0.2.7, with the model, and the new token budget |
| `README.md` | Changed: only the time of one estimate |

This phase touches many eval files, because the name of the label is in most of them. Only `SKILL.md` is built.

**Steps:**

- [ ] Write the evals and run them before the change of `SKILL.md`: new cases fail, guard cases pass. E81, E82, E84, E85 and E89 describe what stays, so they are guard cases. For the new cases, the state before the build is version 0.2.7. For E94 it is the first short skill with low effort, which is what the case must catch. Its 15 runs were measured on 2026-12-28 already: 6 of 15 had the expected number, and one was more than one row away from another run of the same ticket. They count as the result before the build
- [ ] Write the short `SKILL.md`. It has no command that runs when the skill is loaded
- [ ] Run the evals and the unit tests: all pass. Before E90, run version 0.2.7 and the new one side by side, 6 times each, write the times into `benchmark.md`, and correct the time in `README.md`. Run E87 again after that
- [ ] Clean up the files of this phase without a change of behavior, then run them again

**Acceptance test:** `/estimate-story-point auto #12` sets `SP-3` in at most 15 seconds, and E94 passes.

## P4: Rules and documents

**Result:** The rules and documents say what the skill does now.

| File | Change |
| --- | --- |
| `docs/rules/issues.rule.md` | Changed: `ISSUE-4` has the names and colors of the labels |
| `README.md`, `docs/specs/create-ticket/benchmark.md` | Changed: the label and its color, the correction of a wrong color in the repo, the closing message, the log of the chat, the time. In the benchmark only the instruction for Cursor, not a result with a date |
| `evals/E87-*.md` | Changed, written first. Its prompt also names the colors, their correction and the log |

**Steps:**

- [ ] Write E87 and run it: it fails. No script in this phase
- [ ] Change the files. Look for every current text with the older name of the label, also in the other documents that E87 reads, and change it there too
- [ ] Run E87 and the unit tests: they pass. Run E90 again, because it reads the `README.md`
- [ ] Clean up the files of this phase without a change of behavior, then run them again

**Acceptance test:** E87 finds no text that contradicts the labels, their colors or what the skill reads from the log.

## P5: Verify

**Result:** The skill does what the spec says, and its times are known.

**Steps:**

- [ ] Run all unit tests, and all evals as often as the pass mark says. Results of P3 count if nothing changed after them. E87 runs again
- [ ] Compare the result with every scope item
- [ ] Check the token budget
- [ ] Run the trial in a copy of this repo with the stand-in for GitHub, and record it in `benchmark.md`. Then run E90 again, because it reads this file
- [ ] Open the pull request after a yes of the project owner

**Acceptance test:** The pass mark in the spec is met, and the project owner accepts the trial.

## Assumptions

- `SP` is already in the list of `privacy_copyright.py`, with a test. The project owner agreed to it before the plan, because the spec could not be pushed without it. P4 only checks it.
- Claude Code gives the ID of the chat to the commands that it runs. This was seen in version 2.1.358, in one real log. If a version does not, the cost is not measured.
- No label is set on the real GitHub.
- There is no login for Cursor here, so nothing runs in Cursor. Windows and macOS are not tested. The pull request says so.

## Open questions

- None
