# Plan validation: sb

- **Verdict:** GO
- **Issue:** #68
- **Plan:** [plan.md](plan.md)
- **Plan fingerprint:** `ff1691368e93ce22442fb673baf2fc96f873eb2e3d4aa3db81a93bda85e0a85a`
- **Date:** 2026-12-27

## Summary

No Critical or High finding is open and every check was done. One Medium finding is left: P4 leaves out cases that the change touches. With the approval, the project owner also accepts three limits that the plan names: only a part of the evals runs again, nothing runs in Cursor, and there is no trial on a real project.

## Checks

| ID | Check | Result |
| --- | --- | --- |
| L1 | Every spec item has a phase that builds it, not counting Verify | OK. S1 to S45 and E1 to E53 are each in one of P1 to P4. |
| L2 | No phase does something that has no ID in the spec | OK. How P2 handles a repair is the fix of F1 in `validation.md` and fits S43 and S24. |
| L3 | Each phase touches about 1 to 3 files and has one acceptance test | F1. The size is OK: P1 to P3 touch more than 3 files, but the copies of the forms count as one item and the changes in the rules are single lines. |
| L4 | Each phase depends only on phases above it, and the last one is Verify | OK |
| L5 | Each phase writes and runs its evals before it builds | OK. P1 to P3 write and run their evals first, say that there is no script, and clean up at the end. P4 builds nothing and says so. |
| L6 | No step deletes, overwrites, sends or publishes something without a yes of the user, and no step shows a secret | OK. Nothing is pushed before the pull request, which is opened after a yes. |
| L7 | No open question blocks a phase | OK. There is no open question. |

## Findings

| ID | Severity | Location | Problem | Proposed fix |
| --- | --- | --- | --- | --- |
| F1 | Medium | P4, steps and acceptance test, and the first assumption | P4 says that nothing changed for the cases that do not run again. That is not true for E22 and E29. P2 and P3 also change what `skill-cook` does after a failed verification (`repair`, E22) and after a change of the result (`change-result`, E29). New stops are added there, and the list has no case for these two ways. E31 checks that each phase has a commit and that work of the user stays out of it, and P3 changes the steps just before that commit. E22 and E31 must pass every time. So a regression there would be found only after the release. | Add E22, E29 and E31 to the list of cases in P4. For E22 and E29, the runs about the result are enough if the plan says so. Change the first assumption to: "The cases of P4 are those that read or check a plan, build a phase, repair the result or change it." |

## Not done

- None

