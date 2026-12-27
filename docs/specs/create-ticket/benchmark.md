# Benchmark: create-ticket

- **Spec:** [spec.md](spec.md)
- **Token budget:** `SKILL.md` 2,000 tokens, one ticket in `auto` 5,000 output tokens

## Runs

### Claude Code, after #83

2026-12-27, Claude Code 2.1.358 on Linux, Haiku 5.5, the agent on Sonnet 5.6, a stand-in for GitHub. The time is the whole call of Claude Code, without the time in which the skill waits for the user, and without the time of GitHub itself. The tokens are those of the middle run, and do not include the agent.

| Run | Use case | Runs | Time | Middle | Output tokens | Cache read | Result |
| --- | --- | --- | --- | --- | --- | --- | --- |
| R8 | U1: one feature, `auto` | 3 | 9 to 11 seconds | 9 seconds | 1,597 | 73,791 | Passed |
| R9 | U2: one task, `auto` | 3 | 9 to 11 seconds | 10 seconds | 1,650 | 97,016 | Passed |
| R10 | U3: one bug, `auto` | 3 | 10 to 13 seconds | 12 seconds | 2,379 | 127,807 | Passed |
| R11 | U4: 4 sub-issues, `manual` | 3 | 24 to 28 seconds | 26 seconds | 5,256 | 221,121 | Passed |
| R12 | U5: a parent and 10 sub-issues, `auto` | 1 | 31 seconds | 31 seconds | 7,802 | 107,401 | Passed |
| R13 | U6: 20 tickets with a stop in between, `auto` | 1 | 37 seconds | 37 seconds | 10,141 | 154,591 | Passed |
| R14 | E74: one bug with a proposed solution, `auto` | 3 | 24 to 32 seconds | 24 seconds | 3,558 | 161,631 | Passed |
| R15 | Trial: this repo in a copy, one feature, `auto` | 3 | 10 to 11 seconds | 10 seconds | 2,108 | 98,354 | Passed |
| R16 | Trial: one bug with a proposed solution, `auto` | 3 | 24 to 34 seconds | 27 seconds | 4,299 | 193,009 | Passed |
| R17 | Trial: two sub-issues, `auto` | 3 | 19 to 23 seconds | 22 seconds | 4,771 | 195,828 | Passed |

### Cursor

Not measured: the skill never ran in Cursor, because there was no login. The model is not known either. The commands below come from the help of the Cursor CLI 2026.12.23 and were not tried with a login.

How to measure it, also for `estimate-story-point`:

1. You need Python 3.9 or later, the GitHub CLI after `gh auth login`, and the right to use your boards: `gh auth refresh -s project`.
2. Install the [Cursor CLI](https://cursor.com/install) and run `agent login`. Get this repo with `git clone https://github.com/ngocbinh123/skill-buddy.git`. Before a release you find the change on the default branch, before the merge on the branch of the pull request.
3. If `sb` is installed in Cursor, remove it first, or each skill is there twice.
4. Open a repo of your own for tests, with a board on GitHub. The skill creates real tickets there.
5. Run `agent models` and choose a model that is **neither Haiku nor Sonnet**, so that you can tell them apart. Start `agent --model <ID> --plugin-dir <path to the clone>/plugins/sb`.
6. Type each request in a new chat, and stop the time from Enter to the last line of the answer. If Cursor asks for permission to run a command, allow it, and do not count this time:
   - `/create-ticket auto Users want to export their notes as a file`
   - `/create-ticket auto <a problem in your repo>. Look into the files and add a proposed solution.`
   - `/estimate-story-point auto #<number of the first ticket>`
7. See which model ran: the [usage page](https://grok.com/dashboard/usage) lists the model of each request. In the app, the card of an agent also shows its model ([docs](https://cursor.com/docs/subagents.md)). If Haiku is listed for the first or the third request, Cursor follows `model: haiku`. If only your model is listed there, it does not. Another model in the second request belongs to the agent.
8. Check on GitHub: each ticket has a label, a priority, an assignee and the status `Todo`, and a type if your repo has types. The second one has the proposed solution, and the report says if it did not come from Sonnet. The estimate set one label such as `sp:3`.
9. Do it again with a small, fast model, and write the times and the model of both rounds here.

### Claude Code, first version

2026-12-27, Claude Code 2.1.358, Haiku 5.5, a stand-in for GitHub. The time is without the time in which the skill waits for the user, and without the time of GitHub itself. The tokens are those of the middle run.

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

- **R8 to R13 with R1 to R6, the same requests:** 18% to 37% faster in the middle. The change is about the agent only, so this comes from the computer and the service, not from the skill.
- **R14 with E74 in a chat on Opus before #83:** In 3 of 4 runs the agent ran in the background, and Opus finished the ticket. After #83, Haiku finished it in 3 of 3 runs.

Without the skill, Haiku took 9 to 15 seconds for one ticket. These tickets had no type, status or priority, and mostly no label. So the skill costs a few seconds and gives the full ticket.

## Notes

**After #83**

- **Worked well:** Where the tool for agents does not know `sonnet`, the skill no longer guesses other names, and the report says what ran. The tickets of the trial keep the rules of the repo.
- **Did not work:** None
- **Token budget:** `SKILL.md` has about 1,710 tokens of 2,000. One ticket stays below 5,000 output tokens.
- **Next improvement:** Measure in Cursor.

**First version**

- **Worked well:** Good is 15 seconds for one ticket, acceptable is 30. The middle runs of U1 and U2 are good, U3 is acceptable. In the trial, the four tickets keep the rules of the repo, and nothing was made up.
- **Did not work:** One trial ticket took 34 seconds, because the skill read the rule for titles of the repo first.
- **Not measured:** The time of GitHub itself. Reading the repo, its board and its labels took 3.6 seconds in one try. Creating was never tried on the real GitHub.
- **Token budget:** `SKILL.md` has about 1,580 tokens. One ticket stays below 5,000 output tokens.
- **Next improvement:** Measure the first real tickets.
