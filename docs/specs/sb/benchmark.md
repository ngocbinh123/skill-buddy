# Benchmark: sb

Up to 0.1.0 the plugin was called `skill-builder`, and `skill-cook` was called `skill-code`.

- **Spec:** [spec.md](spec.md)
- **Token budget for a full run:** not set. The spec sets it after the first trial.

## Runs

| Run | Date | Version | Tool | Model | Project | Task | Result | Retries | Corrections |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R2 | 2026-12-25 | 0.1.0, before release | Claude Code 2.1.358 | not recorded here | This repo, in a copy: documents and one plugin | Build the skill `qc-manual` from its ticket to the pull request | Passed | 3 | 0 |
| R1 | 2026-12-25 | 0.1.0, before release | Claude Code 2.1.358 | not recorded here | Made-up repo with two notes | Build a small skill from a ticket to the pull request (E17) | Passed | 0 | 0 |

| Run | Input tokens | Output tokens | Cache read | Cache write | Time |
| --- | --- | --- | --- | --- | --- |
| R2 | 194 | 104,694 | 11,853,980 | 237,897 | 30 minutes |
| R1 | 88 | 27,734 | 1,795,088 | 71,841 | 7 minutes |

## Comparison

First run. This is the baseline. R1 and R2 have different projects and tasks, so they are not compared.

## Notes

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

- Not measured: Cursor, macOS, Windows, a React Native app, and the enhancement of a skill in a real project.
