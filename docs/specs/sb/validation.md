# Validation: skill-builder

- **Verdict:** GO
- **Issue:** #43
- **Spec:** [spec.md](spec.md)
- **Spec fingerprint:** `acae94a8dffeccefb8c9075d33f4e6de7973a30e2b22830ac34da663046f05aa`
- **Date:** 2026-12-26

## Summary

GO, because no Critical or High finding is open and every check was done. A skill of the target repo with the same name as one of ours can no longer be started by `skill-cook`, in Claude Code or in Cursor. One Low finding is left. This review is about the changes for 0.2.1. The rest of the spec was approved with #39 and was checked only for side effects.

## Checks

### Quality and harness

| ID | Check | Result |
| --- | --- | --- |
| Q1 | The spec does what the ticket asks, and nothing else | OK. Checked against ticket #43 and the request of the project owner to make 0.2.1. |
| Q2 | Every section is filled in, and no placeholder is left | OK. `documents.py check spec` reports no problem. |
| Q3 | All six harness layers have content of their own | OK |
| Q4 | Every scope item has an eval, and every eval has a result that can be checked | OK. Every scope item has an eval, and every use case names one. |
| Q5 | Trigger phrases are clear, in English and Vietnamese, and do not clash with another skill | OK |
| Q6 | Every step with one correct answer is a script | OK |
| Q7 | Names, paths and numbers are the same everywhere. Nothing is made up. | OK. The statements about the Cursor CLI are taken from the spec. They were not repeated in this review. |

### Security

| ID | Check | Result |
| --- | --- | --- |
| X1 | Text from files, tickets, web pages and tools is treated as data, not as instructions | F1 |
| X2 | No secret is stored, shown or asked for in the chat | OK |
| X3 | The skill has only the access it needs, and says where it writes | OK |
| X4 | The user confirms before anything is deleted, overwritten, sent or published | OK |
| X5 | No private data ends up in a file, a report or a pull request | OK |
| X6 | Absent or wrong input is reported, not guessed | OK |

### Ready to plan

| ID | Check | Result |
| --- | --- | --- |
| R1 | Nothing in the spec contradicts anything else in it | OK |
| R2 | No open question blocks the build | OK |
| R3 | Dependencies, supported OS and token budget are stated | OK |
| R4 | The scope can be split into small phases. If not, the ticket must be split. | OK |

## Findings

| ID | Severity | Location | Problem | Proposed fix |
| --- | --- | --- | --- | --- |
| F1 | Low | Starting another skill (way 3) | If `skill-cook` has to ask the user, the spec does not say which name it gives them. With the short name, for example `/skill-plan`, the user could start the skill of the repo with the same name, which ways 1 and 2 avoid. This is rare, because way 3 is used only if the script cannot run. | Add to way 3: "with the full name, for example `/sb:skill-plan`, if the tool knows it". If the spec is not changed for this, the build can do it: it does not contradict the spec. |

## Not done

- None
