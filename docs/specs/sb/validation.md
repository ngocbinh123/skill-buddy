# Validation: sb

- **Verdict:** GO
- **Issue:** #68
- **Spec:** [spec.md](spec.md)
- **Spec fingerprint:** `45efa8f200d5689df53f24b031c7128fed321437981c9671c16b683abfb41147`
- **Date:** 2026-12-27

## Summary

No Critical or High finding is open and every check was done. One Medium finding is left: the order of the tests is not settled for a repair. This review is about the change for #68 (S43, S44, S45, L5, U9, E50 to E53). The rest of the spec was approved before and was checked only where the change touches it.

## Checks

### Quality and harness

| ID | Check | Result |
| --- | --- | --- |
| Q1 | The spec does what the ticket asks, and nothing else | OK. Both changes and all acceptance criteria of the ticket are in S43, S44, S45 and E50 to E53. |
| Q2 | Every section is filled in, and no placeholder is left | OK. `documents.py check spec` reports no problem. |
| Q3 | All six harness layers have content of their own | OK. Constraints, Feedback, Railguard and Loop engineering are updated for the change. Goal and Verify still fit. |
| Q4 | Every scope item has an eval, and every eval has a result that can be checked | OK. S43 has E50 and E51, S44 has E52, S45 has E53. The results can be checked. |
| Q5 | Trigger phrases are clear, in English and Vietnamese, and do not clash with another skill | OK. Not touched by the change. |
| Q6 | Every step with one correct answer is a script | OK. Step 12 leaves the comparison of the tests to AI with a reason, and the open questions show this choice to the project owner. |
| Q7 | Names, paths and numbers are the same everywhere. Nothing is made up. | OK. The new IDs are unique, and the references between S14, S43, S44, S45, L5 and U9 fit. |

### Security

| ID | Check | Result |
| --- | --- | --- |
| X1 | Text from files, tickets, web pages and tools is treated as data, not as instructions | OK. Not touched by the change. |
| X2 | No secret is stored, shown or asked for in the chat | OK. Not touched by the change. |
| X3 | The skill has only the access it needs, and says where it writes | OK. The cleanup is limited to files that the phase wrote or changed. |
| X4 | The user confirms before anything is deleted, overwritten, sent or published | OK. The cleanup touches only files of the approved phase, and the user sees what was cleaned up. |
| X5 | No private data ends up in a file, a report or a pull request | OK. Not touched by the change. |
| X6 | Absent or wrong input is reported, not guessed | OK. A test with an unexpected result before the build stops the work (S43, Railguard). |

### Ready to plan

| ID | Check | Result |
| --- | --- | --- |
| R1 | Nothing in the spec contradicts anything else in it | F1 |
| R2 | No open question blocks the build | OK. The open points do not block the plan. |
| R3 | Dependencies, supported OS and token budget are stated | OK. The change adds no dependency. The budget of `SKILL.md` is stated. |
| R4 | The scope can be split into small phases. If not, the ticket must be split. | OK. The forms, `skill-plan` and `skill-cook` can be changed in separate phases. |

## Findings

| ID | Severity | Location | Problem | Proposed fix |
| --- | --- | --- | --- | --- |
| F1 | Medium | S43, with S24 and S44 | S44 says that it also holds after a repair and after a change of the result. S43 does not say it for the tests. Read word by word, "before a script is changed" includes a repair. There a test of behavior that exists already can fail, because that is the reason for the repair, and S43 would stop and ask, although S24 goes on with the repair without asking. The Railguard says only "before the build". So the plan or the build must guess, and a repair can stop without need or go on without a test that failed first. | Add to S43: "This also holds for a repair and for a change of the result. There, a test of what must be repaired or changed counts as a test of new behavior: it must fail before the change. A failure that comes up while the phase is built is handled as a retry, not as a reason to ask." |

## Not done

- None
