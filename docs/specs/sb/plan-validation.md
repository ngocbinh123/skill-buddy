# Plan validation: sb

- **Verdict:** GO
- **Issue:** #68
- **Plan:** [plan.md](plan.md)
- **Plan fingerprint:** `ee8b13e52f745f6c9979c37cddb4841f7e47647e6aa801142020dc6b13781076`
- **Date:** 2026-12-27

## Summary

No Critical or High finding is open and every check was done. The finding of the last review is repaired: E22, E29 and E31 are in P4. One Medium and one Low finding are left. With the approval, the project owner also accepts the limits that the plan names: only a part of the evals runs again, nothing runs in Cursor, and there is no trial on a real project.

## Checks

| ID | Check | Result |
| --- | --- | --- |
| L1 | Every spec item has a phase that builds it, not counting Verify | OK. S1 to S45 and E1 to E53 are each in one of P1 to P4. |
| L2 | No phase does something that has no ID in the spec | OK. The report before a phase is recorded belongs to S44, the new text of E12 is in the spec. The handling of a repair in P2 is known from F1 in `validation.md`. |
| L3 | Each phase touches about 1 to 3 files and has one acceptance test | F1. The size is OK: the copies of the forms count as one item, and the changes in the rules are single lines. |
| L4 | Each phase depends only on phases above it, and the last one is Verify | OK |
| L5 | Each phase writes and runs its evals, and the tests of its scripts, before it builds, and cleans up after they pass | F2. P1 to P3 write and run their evals first, say that there is no script, and clean up at the end. P4 builds nothing and says so. |
| L6 | No step deletes, overwrites, sends or publishes something without a yes of the user, and no step shows a secret | OK. Nothing is pushed before the pull request, which is opened after a yes. |
| L7 | No open question blocks a phase | OK. There is no open question. |

## Findings

| ID | Severity | Location | Problem | Proposed fix |
| --- | --- | --- | --- | --- |
| F1 | Medium | P3, P4 and P5 | P1 to P3 are built, and results are in the eval files already. After that, `skill-cook` changed again: the user hears about the cleanup before each phase is recorded. This change is not committed, and the results of E52, of the cases in P4 and of E17 were committed before it. The plan does not say which of them must run again. `documents.py evals` accepts the old results, so P3 and P4 could be recorded although nobody tested the last version. | Add to P3: "After the change about the report, run E52 again. Older results do not count." Add to P4: "Run E11, E12 and E31 after the last change of `skill-cook`. The other cases keep their result of 2026-12-27, because the change only adds a message before a phase is recorded." Add to P5 whether E17 runs again, or that R7 counts and why. |
| F2 | Low | P2, Assumptions | The ticket asks that the new evals of both changes failed before the change. E50 and E51 passed, so this criterion is not met for S43. P2 says that the project owner made them guard cases, but not that a criterion of the ticket stays open, so the pull request could tick it by mistake. | Add to the assumptions: "E50 and E51 passed before the build, so they do not show that this change made a difference. The criterion of the ticket holds only for E52 and E53. The project owner accepts that, and the pull request says so." |

## Not done

- None

