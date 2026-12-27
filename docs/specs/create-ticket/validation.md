# Validation: create-ticket

- **Verdict:** GO
- **Issue:** #83
- **Spec:** [spec.md](spec.md)
- **Spec fingerprint:** `cc0579c832ff43f49a44079bfb94afe4ed190d1f7c9d411880b11711435268a9`
- **Date:** 2026-12-27

## Summary

The spec answers the ticket and is clear enough to plan. The last change, in the row for Cursor of S3, says that its default is "normally" the model of the chat. It fits the rest of the spec, and no finding is open. The tests in Cursor cannot be done without a login, and the spec says so.

## Checks

### Quality and harness

| ID | Check | Result |
| --- | --- | --- |
| Q1 | The spec does what the ticket asks, and nothing else | OK. S3, S22 and S23 answer the ticket. The criteria that need a run in Cursor stay open. The spec names this in S3 and in the open questions. |
| Q2 | Every section is filled in, and no placeholder is left | OK |
| Q3 | All six harness layers have content of their own | OK. They stay in `SKILL.md`, which `SKILL-2` allows for a small skill. |
| Q4 | Every scope item has an eval, and every eval has a result that can be checked | OK. E88 covers a tool without the name `sonnet`, without a choice, with a refusal and without agents. E89 checks the model in Claude Code, also after the agent. E90 reads the documents and both `SKILL.md`. |
| Q5 | Trigger phrases are clear, in English and Vietnamese, and do not clash with another skill | OK. The change does not touch them. |
| Q6 | Every step with one correct answer is a script | OK. The choice of the model for the agent stays with AI, because only the model sees which names its tool offers. |
| Q7 | Names, paths and numbers are the same everywhere. Nothing is made up. | OK. E88 to E90 are the next free IDs. The list of fields in the docs of Cursor has no `model`, checked on 2026-12-27. The page about subagents could not be opened in this review, and the tests in Claude Code were not repeated. Both rest on the word of the author. |

### Security

| ID | Check | Result |
| --- | --- | --- |
| X1 | Text from files, tickets, web pages and tools is treated as data, not as instructions | OK. It is a constraint, tested by E69 and E73. |
| X2 | No secret is stored, shown or asked for in the chat | OK. The user signs in with `gh auth login`. |
| X3 | The skill has only the access it needs, and says where it writes | OK. The change adds no access. S8 and S11 say where it writes. |
| X4 | The user confirms before anything is deleted, overwritten, sent or published, or names the mode `auto` that covers it | OK. The change does not touch S5 and S8. S3 never names a model that can cost extra. |
| X5 | No private data ends up in a file, a report or a pull request | OK. S13, tested by E73. |
| X6 | Absent or wrong input is reported, not guessed | OK. The railguard names the cases. |

### Ready to plan

| ID | Check | Result |
| --- | --- | --- |
| R1 | Nothing in the spec contradicts anything else in it | OK. S3, S22, U10 and E88 say the same about the model of the agent. S22 speaks of the default model of the tool, so it also holds for the exceptions in Cursor. |
| R2 | No open question blocks the build | OK. The model in Cursor is open, but the way in S3 works for both answers. |
| R3 | Dependencies, supported OS and token budget are stated | OK |
| R4 | The scope can be split into small phases. If not, the ticket must be split. | OK. For example: evals, `SKILL.md`, `README.md` and `benchmark.md`, then the spec of `estimate-story-point`. |

## Findings

None

## Not done

- None
