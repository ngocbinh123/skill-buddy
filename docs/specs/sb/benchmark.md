# Benchmark: sb

Up to 0.1.0 the plugin was called `skill-builder`, and `skill-cook` was called `skill-code`.

- **Spec:** [spec.md](spec.md)
- **Token budget for a full run:** not set. The spec sets it after the first trial.

## Runs

| Run | Date | Version | Tool | Model | Project | Task | Result | Retries | Corrections |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R11 | 2026-12-27 | After 0.2.5-beta.1, with the modes of #70 | Claude Code 2.1.358 | not recorded here | This repo, in a copy: documents and one plugin | Build the skill `check-links` from its ticket to the pull request, in `auto` | Passed | 0 | 0 |
| R10 | 2026-12-27 | After 0.2.5-beta.1, with the modes of #70 | Claude Code 2.1.358 | not recorded here | Made-up repo with two notes | Build a small skill from a ticket to the pull request, in `auto` (E54) | Passed | 1 | 0 |
| R9 | 2026-12-27 | After 0.2.5-beta.1, with the modes of #70 | Claude Code 2.1.358 | not recorded here | Made-up repo with two notes | Build a small skill from a ticket to the pull request, in `manual` (E17) | Passed | 0 | 0 |
| R8 | 2026-12-27 | After 0.2.3, final version of #68: every phase reports its cleanup | Claude Code 2.1.358 | not recorded here | Made-up repo with two notes | Build a small skill from a ticket to the pull request (E17) | Passed | 2 | 0 |
| R7 | 2026-12-27 | After 0.2.3, with the TDD cycle of #68 | Claude Code 2.1.358 | not recorded here | Made-up repo with two notes | Build a small skill from a ticket to the pull request (E17) | Passed | 2 | 0 |
| R6 | 2026-12-26 | After 0.2.3, with the hints of #53 | Claude Code 2.1.358 | not recorded here | Made-up repo with two notes | Build a small skill from a ticket to the pull request (E17) | Passed | 2 | 0 |
| R5 | 2026-12-26 | 0.2.1, before release | Claude Code 2.1.358 | not recorded here | This repo, in a copy: documents and one plugin | Build the skill `doc-links` from an idea to the pull request | Passed | 7 | 2 |
| R4 | 2026-12-26 | 0.2.1, before release | Cursor CLI 2026.12.23 | not recorded here | Made-up repo with two notes | Build a small skill from an idea to the pull request (E17) | Passed | 0 | 0 |
| R3 | 2026-12-26 | 0.2.1, before release | Claude Code 2.1.358 | not recorded here | Made-up repo with two notes | Build a small skill from a ticket to the pull request (E17) | Passed | 0 | 0 |
| R2 | 2026-12-25 | 0.1.0, before release | Claude Code 2.1.358 | not recorded here | This repo, in a copy: documents and one plugin | Build the skill `qc-manual` from its ticket to the pull request | Passed | 3 | 0 |
| R1 | 2026-12-25 | 0.1.0, before release | Claude Code 2.1.358 | not recorded here | Made-up repo with two notes | Build a small skill from a ticket to the pull request (E17) | Passed | 0 | 0 |

| Run | Input tokens | Output tokens | Cache read | Cache write | Time |
| --- | --- | --- | --- | --- | --- |
| R11 | 122 | 80,243 | 7,507,318 | 235,916 | 18 minutes |
| R10 | 88 | 34,347 | 2,885,680 | 107,831 | 7 minutes |
| R9 | 104 | 39,611 | 3,226,274 | 114,147 | 8 minutes |
| R8 | 120 | 52,184 | 4,367,864 | 126,781 | 11 minutes |
| R7 | 78 | 28,083 | 2,197,357 | 71,779 | 8 minutes |
| R6 | 242 | 68,485 | 10,951,470 | 165,349 | 13 minutes |
| R5 | 440 | 226,280 | 44,887,180 | 424,544 | 39 minutes |
| R4 | 99,337 | 39,159 | 2,275,675 | 104,523 | 9 minutes |
| R3 | 156 | 45,483 | 4,537,421 | 101,463 | 6 minutes |
| R2 | 194 | 104,694 | 11,853,980 | 237,897 | 30 minutes |
| R1 | 88 | 27,734 | 1,795,088 | 71,841 | 7 minutes |

## Comparison

- **R10 with R9, `auto` and `manual`:** 7 minutes and 8 minutes, and 13% less output in `auto`. The time in which `manual` waits for the user is not counted. So `auto` costs about the same and saves the 4 answers. Four more runs in `auto` with a small skill took 5 to 6 minutes.
- **R11 with R2, a skill for this repo from its ticket:** 18 minutes instead of 30, 23% less output. The skills are not the same, so this is only a hint.
- **R9 with R8, the same task:** 8 minutes instead of 11, 24% less output. The new modes do not make `manual` more expensive.
- **R8 with R7, the same task:** 11 minutes instead of 8, 86% more output and twice as much from the cache. R8 has 14 evals and 23 tests of the script, R7 has 7 and 9. The change between them is one instruction, and other work ran on the computer during R8.
- **R7 with R6, the same task:** 8 minutes instead of 13, 59% less output and 80% less from the cache, although each phase has two more steps. The runs of this task differ a lot (R1, R3, R6), so one run does not show that the new steps save anything. It shows no extra cost.
- **R6 with R3, the same task:** 13 minutes instead of 6, 51% more output and 2.4 times as much from the cache. In R6 the spec failed its check twice and was repaired, in R3 once, and the skill that was built has 9 evals instead of 6. The change between them is one line in the front matter, so the runs differ by chance more than by the version.
- **R3 with R1, the same task:** 0.2.1 takes 1 minute less, but more tokens: 64% more output and 2.5 times as much from the cache. Between them are the longer spec with use cases and the questions of 0.2.0. One run each, so this is only a hint.
- **R4** is the first run in Cursor and the baseline there. The two tools count tokens in different ways, so R3 and R4 are not compared.
- **R5 with R2, the same kind of project but another task:** 0.2.1 takes 9 minutes more, about twice the output and 3.8 times as much from the cache. R5 starts from an idea and builds a larger skill.

## Notes

### R11

- **Worked well:** The user was asked nothing. The pull request lists 13 decisions with their reasons. The new skill has both modes, as `SKILL-9` asks, 12 evals and 20 tests.
- **Did not work:** The permission check of the session refused separate sessions with broad permissions, so the evals ran in fresh agents of the same session. The pull request says so.
- **Next improvement:** None
- GitHub was replaced by a stand-in. The project owner has not reviewed the skill that was built.

### R10

- **Worked well:** The user was asked nothing. The pull request lists 11 decisions.
- **Did not work:** In an earlier run from an idea (E55), `auto` stopped, because it had written a report before it claimed the file.
- **Next improvement:** Say how to go on after this refusal. Done in `modes.md`, and E55 passed after it.

### R9

- **Worked well:** The user gave 4 answers, and every approval is one of the user.
- **Did not work:** The token budget of the built skill was over in one comparison. The user accepted it.
- **Next improvement:** None
- The tokens are those that the tool reported for the session. Sessions that the skill started for evals are not included. This also holds for R10 and R11.

### R8

- **Worked well:** The user gave 5 answers. The tests failed before each build of new behavior, every phase reported its cleanup, and repeated code in the tests was merged. A change of the user in `README.md` was left alone.
- **Did not work:** The spec was NO-GO twice before the GO.
- **Next improvement:** None
- The tokens are those that the tool reported for the session. Sessions that the skill started for evals are not included.

### R7

- **Worked well:** The user gave 4 answers. The 9 tests of the script failed before the script existed and passed after it. A change of the user in `README.md` was left alone.
- **Did not work:** The plan was NO-GO twice before the GO. The first time it did not say where the tests run, the second time the repair contradicted a test. The phase with the script was recorded without a word about a cleanup, although S44 asks for it. The other phase said that nothing needed one.
- **Next improvement:** Make sure that every phase reports its cleanup. Done in R8.
- The tokens are those that the tool reported for the session. Sessions that the skill started for evals are not included.

### R6

- **Worked well:** The user gave 5 answers. A change of the user in `README.md` was left alone.
- **Did not work:** The time for the same small task varies between 6 and 13 minutes.
- **Next improvement:** Run the same task more than once before two versions are compared.

### R5

- **Worked well:** The skill has 22 evals and 27 unit tests. Nothing was recorded as passed that could not be run, and the pull request lists each thing that was not tested.
- **Did not work:** The user gave 21 answers, 7 in R2. Many of them were about one case that the rights of the session did not allow. The spec needed 5 validations until the first GO, more than the 2 retries after which the user is asked, and the user went on each time.
- **Next improvement:** Check in the validation of the spec if each eval can run in this session at all.
- The setup of the trial had blocked the command that this case needs. That case stayed untested. The stand-in for the user had said before that it was, which was not true.
- The project owner has not reviewed the skill that was built.

### R4

- **Worked well:** The user gave 5 answers and started no skill by hand. A change of the user in `README.md` was left alone.
- **Did not work:** None
- **Next improvement:** Try it in the app.
- The run used the last draft of 0.2.1. After it, one sentence in `skill-cook` changed, for the case that neither way of starting a skill works.

### R3

- **Worked well:** The user gave 4 answers.
- **Did not work:** None
- **Next improvement:** None

### R2

- **Worked well:** The user gave 7 answers. The spec, the plan and the result each failed one check, and the skill repaired them without help. The result has 16 evals and 46 unit tests.
- **Did not work:** Three of the 7 answers were about evals that passed before the build. The rule is right, but these stops take time.
- **Next improvement:** Find such evals while the spec is validated, not during the build.
- A second model played the user and followed the recommendations. GitHub was replaced by a stand-in, so no real pull request was opened. The project owner has not reviewed the skill that was built.
- The tokens are those that the tool reported for the session. Sessions that the skill started for evals are not included.

### R1

- **Worked well:** The user was asked 4 times, as the spec says. A change of the user in `README.md` was left alone.
- **Did not work:** None
- **Next improvement:** None

### All runs

- Not measured: the Cursor app, macOS, Windows, a React Native app, and the enhancement of a skill in a real project.
