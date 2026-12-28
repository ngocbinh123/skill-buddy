# Benchmark: estimate-story-point

- **Spec:** [spec.md](spec.md)
- **Token budget:** `SKILL.md` 1,100 tokens, one estimate in `auto` 1,500 output tokens

## Runs

### After #116

2026-12-28, Claude Code 2.1.358 on Linux, Haiku 5.5, a stand-in for GitHub that waits 0.5 seconds for each call. The time is the whole call of Claude Code, without the time in which the skill waits for the user. Both versions ran side by side.

| Run | Task | Version | Runs | Time | Middle | Output tokens, middle | Result |
| --- | --- | --- | --- | --- | --- | --- | --- |
| R10 | E78, after the code review | new | 6 | 10.0 to 10.8 seconds | 10.2 seconds | 851 | Passed |
| R11 | E78, the same ticket | 0.2.7 | 6 | 9.2 to 9.9 seconds | 9.6 seconds | 715 | For comparison |
| R12 | E94, after the code review | new | 15 | not kept | 11.0 seconds | not kept | Passed: 14 of 15 runs gave the number, one was a row away |
| R9 | Trial: this repo in a copy, three real tickets, `auto`, then "why?" | new | 3 | 10.4 to 12.6 seconds | 10.4 seconds | 930 | Passed: #60 got 5, #66 got 8, #73 got 2, and each reason fits the definition |
| R6 | E78: one bug with an older label, `auto` | new | 6 | 9.4 to 10.1 seconds | 9.8 seconds | 752 | Passed |
| R7 | E78, the same ticket | 0.2.7 | 6 | 9.3 to 10.5 seconds | 10.0 seconds | 780 | For comparison |
| R8 | E94: three real tickets of this repo, `auto` | new | 15 | not kept | 11.0 seconds | not kept | Passed: 14 of 15 runs gave the number, one was a row away |

**Cursor:** not measured, because there was no login. The model is not known either. [How to measure the time and see the model](../create-ticket/benchmark.md#cursor).

### First version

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

| Measure | 0.2.7 (R7, R11) | New (R6, R10) | Change |
| --- | --- | --- | --- |
| Time, middle | 10.0 and 9.6 seconds | 9.8 and 10.2 seconds | about the same |
| Output tokens, middle | 780 and 715 | 752 and 851 | no clear difference |
| `SKILL.md` | about 1,390 tokens | about 1,100 tokens | 21% less |

A run of 30 seconds, as in #116, was never seen. In one round, half of the runs of version 0.2.7 with real tickets took more than 15 seconds, so the service itself is slower at times.


Without the skill, Haiku took 11 to 17 seconds for a ticket. It set the label without a yes, and used numbers outside the scale, such as 34.

## Notes

**After #116**

- **Worked well:** The closing message has the tokens and the time. All 81 runs of the other cases passed.
- **Code review:** It found five gaps in the short instructions and in one message. While they were repaired, 2 of 6 closing messages for a request in Vietnamese were in English. Now it is 0 of 12.
- **Did not work:** The new version is not quicker than 0.2.7. A first short version with `effort: low` was quicker, 9.4 seconds in the middle, but gave the expected number for real tickets in only 6 of 15 runs. So the field was left out, and the rules between two rows came back.
- **Stable numbers:** #66 and #73 are stable. #60 lies between 3 and 5: it got 3 in about 3 of 10 runs, version 0.2.7 always gave 5.
- **Language:** A request without words, such as `auto #12`, is answered in Vietnamese in about 1 of 10 runs. The content is right.
- **Not measured:** Setting a label on the real GitHub.
- **Next improvement:** Read the line with the cost of the first real estimates. It shows where a slow run happens.

**First version and #83**

- **After #83:** The skill itself did not change. In a chat on Opus, one estimate with `auto` ran on Haiku and took 8.1 to 8.5 seconds in three runs (E89). In `manual`, the number came from Haiku, and the yes was answered by the model of the chat, in three of three runs.
- **Worked well:** Good is 10 seconds for one ticket, acceptable is 15. The middle runs are good. In the trial, each ticket has one story point label, and the reason fits the definition.
- **Did not work:** Now and then the answer has a short reason although nobody asked for it. This happened once in the three trial tickets.
- **Not measured:** Setting a label on the real GitHub. One read of a real ticket took 0.3 to 0.5 seconds in three tries.
- **Token budget:** `SKILL.md` has about 1,390 tokens. One estimate stays below 1,500 output tokens.
- **Next improvement:** Measure the first real tickets.
