# Benchmark: create-ticket

- **Spec:** [spec.md](spec.md)
- **Token budget:** `SKILL.md` 2,000 tokens, one ticket in `auto` 5,000 output tokens

## Runs

All runs: 2026-12-27, first version of the skill, Claude Code 2.1.358, Haiku 5.5, a stand-in for GitHub. The time is without the time in which the skill waits for the user, and without the time of GitHub itself. The tokens are those of the middle run.

| Run | Use case | Runs | Time | Middle | Output tokens | Cache read | Result |
| --- | --- | --- | --- | --- | --- | --- | --- |
| R1 | U1: one feature, `auto` | 3 | 13 to 14 seconds | 13 seconds | 1,897 | 99,237 | Passed |
| R2 | U2: one task, `auto` | 3 | 11 to 18 seconds | 14 seconds | 2,095 | 99,313 | Passed |
| R3 | U3: one bug, `auto` | 3 | 14 to 21 seconds | 17 seconds | 2,372 | 143,024 | Passed |
| R4 | U4: 4 sub-issues, `manual` | 3 | 33 to 35 seconds | 35 seconds | 6,263 | 278,225 | Passed |
| R5 | U5: a parent and 10 sub-issues, `auto` | 1 | 49 seconds | 49 seconds | 8,327 | 198,669 | Passed |
| R6 | U6: 20 tickets with a stop in between, `auto` | 1 | 45 seconds | 45 seconds | 10,143 | 175,698 | Passed |
| R7 | Trial: this repo in a copy, a task, a bug and two sub-issues, `auto` | 3 | 15 to 34 seconds | 24 seconds | 2,925 | 190,518 | Passed |

## Comparison

First run. There is no earlier version.

Without the skill, Haiku took 9 to 15 seconds for one ticket. These tickets had no type, status or priority, and mostly no label. So the skill costs a few seconds and gives the full ticket.

## Notes

- **Worked well:** Good is 15 seconds for one ticket, acceptable is 30. The middle runs of U1 and U2 are good, U3 is acceptable. In the trial, the four tickets keep the rules of the repo, and nothing was made up.
- **Did not work:** One trial ticket took 34 seconds, because the skill read the rule for titles of the repo first.
- **Not measured:** The time of GitHub itself. Reading the repo, its board and its labels took 3.6 seconds in one try. Creating was never tried on the real GitHub.
- **Token budget:** `SKILL.md` has about 1,580 tokens. One ticket stays below 5,000 output tokens.
- **Next improvement:** Measure the first real tickets.
