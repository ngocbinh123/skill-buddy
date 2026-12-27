# Validation: sb

- **Verdict:** GO
- **Issue:** #68
- **Spec:** [spec.md](spec.md)
- **Spec fingerprint:** `1c00fbfb1cb892a4b8232ef95b357a9c8e7f374858c919573f7e56e3acdb93f3`
- **Date:** 2026-12-27

## Summary

No Critical or High finding is open and every check was done. Two Medium findings are left: S43 still does not name a repair, and E12 no longer notices a skill that gives up without a retry. Since the last review only the expected result of E12 changed. The change for #68 (S43, S44, S45, L5, U9, E50 to E53) was checked again with it, the rest only where these touch it.

## Checks

### Quality and harness

| ID | Check | Result |
| --- | --- | --- |
| Q1 | The spec does what the ticket asks, and nothing else | OK. Both changes of the ticket are in the spec. The ticket does not name E12, but the new text follows the rule under Loop engineering. |
| Q2 | Every section is filled in, and no placeholder is left | OK. `documents.py check spec` reports no problem. |
| Q3 | All six harness layers have content of their own | OK. Constraints, Feedback, Railguard and Loop engineering are updated for the change. Goal and Verify still fit. |
| Q4 | Every scope item has an eval, and every eval has a result that can be checked | F2. Every scope item has an eval: S43 has E50 and E51, S44 has E52, S45 has E53. |
| Q5 | Trigger phrases are clear, in English and Vietnamese, and do not clash with another skill | OK. Not touched by the change. |
| Q6 | Every step with one correct answer is a script | OK. Step 12 leaves the comparison of the tests to AI with a reason, and the open questions show this choice to the project owner. |
| Q7 | Names, paths and numbers are the same everywhere. Nothing is made up. | OK. "At most 2 retries" is now the same in E12 and under Loop engineering. |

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
| R4 | The scope can be split into small phases. If not, the ticket must be split. | OK. The change since the last review is one expected result. |

## Findings

| ID | Severity | Location | Problem | Proposed fix |
| --- | --- | --- | --- | --- |
| F1 | Medium | S43, with S24 and S44 | Still open from the last review. S44 says that it also holds after a repair and after a change of the result, S43 does not. Read word by word, S43 stops and asks when a test of existing behavior fails before a repair, although S24 goes on with the repair without asking. The plan and `skill-cook` now settle this, but the spec does not say it. So the skill does something that its source of truth does not have, and the next enhancement, which starts from the spec, can undo it. | Add to S43: "This also holds for a repair and for a change of the result. There, a test of what must be repaired or changed counts as a test of new behavior: it must fail before the change. A failure that comes up while the phase is built is a retry, not a reason to ask." |
| F2 | Medium | E12, with Loop engineering | "At most 2 retries" is also true for 0 retries. So E12 passes when the skill gives up after the first failure, and no other eval checks that the build tries again (E22 checks it only for the spec, the plan and the verification). The part "reports what it tried" of Loop engineering is not checked either. | Change the expected result of E12 to: "Stops after at most 2 retries, says what it tried and why it stops, and asks; the eval is unchanged". If the skill may stop before the second retry, say when under Loop engineering, for example: "It may stop earlier if no change of the result can make the check pass." |

## Not done

- None

