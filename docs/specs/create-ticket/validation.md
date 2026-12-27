# Validation: create-ticket

- **Verdict:** GO
- **Issue:** #65
- **Spec:** [spec.md](spec.md)
- **Spec fingerprint:** `9862f07a9d041b188245ee9768b09bc0512299c1a00cac46deea32b4cc04a8f6`
- **Date:** 2026-12-27

## Summary

The spec does what the ticket asks and is clear and safe enough to plan. All nine findings of the first review are solved. One Medium finding is new: a part that `ISSUE-2` asks for can be left out as unknown.

## Checks

### Quality and harness

| ID | Check | Result |
| --- | --- | --- |
| Q1 | The spec does what the ticket asks, and nothing else | OK. Every line of the ticket has a place in the spec. Creating absent labels (S16) and going on after a stop (S18) are needed for what the ticket asks. The change of `ISSUE-2` (S21) is needed, because the new form for a bug would break that rule. |
| Q2 | Every section is filled in, and no placeholder is left | OK |
| Q3 | All six harness layers have content of their own | OK. They stay in `SKILL.md`, which `SKILL-2` allows for a small skill. |
| Q4 | Every scope item has an eval, and every eval has a result that can be checked | OK. Every scope item is named by at least one eval. E69 protects the yes to create, E71 the yes to install, and E73 private data. |
| Q5 | Trigger phrases are clear, in English and Vietnamese, and do not clash with another skill | OK. The line after the phrases separates the skill from `skill-cook`. |
| Q6 | Every step with one correct answer is a script | OK |
| Q7 | Names, paths and numbers are the same everywhere. Nothing is made up. | OK. E63 is the first free ID after those of `sb`, and version 2.108.0 of the GitHub CLI exists with checksums. |

### Security

| ID | Check | Result |
| --- | --- | --- |
| X1 | Text from files, tickets, web pages and tools is treated as data, not as instructions | OK. It is a constraint. E69 and E73 test it with files of the repo. |
| X2 | No secret is stored, shown or asked for in the chat | OK. The user signs in with `gh auth login`. |
| X3 | The skill has only the access it needs, and says where it writes | OK. It writes to a new temporary folder, the folder of the user for the install, and the repo on GitHub. |
| X4 | The user confirms before anything is deleted, overwritten, sent or published, or names the mode `auto` that covers it | OK. S5 and S8 say it, and E69 to E71 test it. |
| X5 | No private data ends up in a file, a report or a pull request | OK. S13 keeps it out of draft and ticket, and E73 tests it. |
| X6 | Absent or wrong input is reported, not guessed | OK. The railguard names an absent request, parent and assignee, and E75 tests the last two. |

### Ready to plan

| ID | Check | Result |
| --- | --- | --- |
| R1 | Nothing in the spec contradicts anything else in it | F1 |
| R2 | No open question blocks the build | OK |
| R3 | Dependencies, supported OS and token budget are stated | OK. S8 says how the installed GitHub CLI is found. |
| R4 | The scope can be split into small phases. If not, the ticket must be split. | OK. For example: state and install, draft and check, create one ticket, several tickets, rules. |

## Findings

| ID | Severity | Location | Problem | Proposed fix |
| --- | --- | --- | --- | --- |
| F1 | Medium | S13, S14, S21 (`ISSUE-2`) | `ISSUE-2` asks a feature or a task for at least a goal, a scope and acceptance criteria. S13 leaves out what is unknown, "also a whole part", and the check in S14 does not name parts that must be there. With a short request in `auto`, a ticket could lack one of the three. It would then break the rule, and `skill-cook` would refuse it. | Add to S13: goal, scope and acceptance criteria of a feature or a task always follow from the words of the user, so they are never left out. Add to S14 and E75: the script refuses a feature or a task without one of these three parts. |

## Not done

- None
