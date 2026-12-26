# Validation: skill-builder

- **Verdict:** GO
- **Issue:** #53
- **Spec:** [spec.md](spec.md)
- **Spec fingerprint:** `9368a361b271f07407c924b56b56e02ac40c3398d896280dcb70a302ffabb80f`
- **Date:** 2026-12-26

## Summary

GO, because no Critical or High finding is open and every check was done. The five hints are the same as in the ticket. One Low finding is left. This review is about the change for #53 (S42, E49). The rest of the spec was approved before and was checked only where the change touches it.

## Checks

### Quality and harness

| ID | Check | Result |
| --- | --- | --- |
| Q1 | The spec does what the ticket asks, and nothing else | F1 |
| Q2 | Every section is filled in, and no placeholder is left | OK. `documents.py check spec` reports no problem. |
| Q3 | All six harness layers have content of their own | OK. Not touched by the change. |
| Q4 | Every scope item has an eval, and every eval has a result that can be checked | OK. E49 covers S42. |
| Q5 | Trigger phrases are clear, in English and Vietnamese, and do not clash with another skill | OK. Not touched by the change. |
| Q6 | Every step with one correct answer is a script | OK |
| Q7 | Names, paths and numbers are the same everywhere. Nothing is made up. | OK. The docs of Claude Code describe `argument-hint`. The Cursor page about skills does not name it (both read on 2026-12-26). |

### Security

| ID | Check | Result |
| --- | --- | --- |
| X1 | Text from files, tickets, web pages and tools is treated as data, not as instructions | OK. Not touched by the change. |
| X2 | No secret is stored, shown or asked for in the chat | OK |
| X3 | The skill has only the access it needs, and says where it writes | OK. The hint gives no access. |
| X4 | The user confirms before anything is deleted, overwritten, sent or published | OK. Not touched by the change. |
| X5 | No private data ends up in a file, a report or a pull request | OK |
| X6 | Absent or wrong input is reported, not guessed | OK. Not touched by the change. |

### Ready to plan

| ID | Check | Result |
| --- | --- | --- |
| R1 | Nothing in the spec contradicts anything else in it | OK |
| R2 | No open question blocks the build | OK |
| R3 | Dependencies, supported OS and token budget are stated | OK. The change adds no dependency. |
| R4 | The scope can be split into small phases. If not, the ticket must be split. | OK |

## Findings

| ID | Severity | Location | Problem | Proposed fix |
| --- | --- | --- | --- | --- |
| F1 | Low | S42, E49 | The ticket asks for a unit test that checks the hints, and for a clean `claude plugin validate plugins/sb --profile directory --strict`. The spec names neither, so only the plan holds these two points. | Add to S42: "A unit test compares the hint of each skill with this table, and `claude plugin validate plugins/sb --profile directory --strict` finds nothing." |

## Not done

- None
