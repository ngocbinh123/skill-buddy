# Benchmark: estimate-story-point

- **Spec:** [spec.md](spec.md)
- **Token budget:** `SKILL.md` 1,500 tokens, one estimate in `auto` 1,500 output tokens

## Runs

All runs: 2026-12-27, first version of the skill, Claude Code 2.1.358 on Linux, Haiku 5.5, a stand-in for GitHub that waits 0.5 seconds for each call. The time is the whole call of Claude Code, without the time in which the skill waits for the user.

| Run | Task | Runs | Time | Middle | Output tokens | Result |
| --- | --- | --- | --- | --- | --- | --- |
| R1 | E78: one bug with an older label, `auto` | 3 | 9.4 to 9.6 seconds | 9.5 seconds | 720 to 817 | Passed |
| R2 | E79 and E80: eight tickets of all sizes, `auto` | 24 | 8.9 to 10.9 seconds | 9.6 seconds | 541 to 1,074 | Passed |
| R3 | E77, E80, E82, E83: the number in `manual` | 15 | 4.5 to 6.8 seconds | 5.6 seconds | 528 to 824 | Passed |
| R4 | E77, E83: the label after the yes in `manual` | 6 | 6.5 to 7.2 seconds | 7.1 seconds | not measured | Passed |
| R5 | Trial: this repo in a copy, three real tickets, `auto`, then "why?" | 3 | 9.0 to 10.1 seconds | 9.6 seconds | 708 to 852 | Passed |

| Ticket of the trial | Number | Reason, in short |
| --- | --- | --- |
| #73, two rules for documents | 2 | Several text changes, no logic, no testing |
| #60, new versions for users of Cursor | 5 | Several parts, more time for testing on a second platform |
| #66, this skill | 8 | A whole flow that changes tickets on GitHub |

**Cursor:** not measured, because there was no login. The model is not known either. [How to measure the time and see the model](../create-ticket/benchmark.md#cursor).

## Comparison

First run. This is the baseline.

Without the skill, Haiku took 11 to 17 seconds for a ticket. It set the label without a yes, and used numbers outside the scale, such as 34.

## Notes

- **After #83:** The skill itself did not change. In a chat on Opus, one estimate with `auto` ran on Haiku and took 8.1 to 8.5 seconds in three runs (E89). In `manual`, the number came from Haiku, and the yes was answered by the model of the chat, in three of three runs.
- **Worked well:** Good is 10 seconds for one ticket, acceptable is 15. The middle runs are good. In the trial, each ticket has one story point label, and the reason fits the definition.
- **Did not work:** Now and then the answer has a short reason although nobody asked for it. This happened once in the three trial tickets.
- **Not measured:** Setting a label on the real GitHub. One read of a real ticket took 0.3 to 0.5 seconds in three tries.
- **Token budget:** `SKILL.md` has about 1,390 tokens. One estimate stays below 1,500 output tokens.
- **Next improvement:** Measure the first real tickets.
