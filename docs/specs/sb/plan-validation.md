# Plan validation: sb

- **Verdict:** GO
- **Issue:** #70
- **Plan:** [plan.md](plan.md)
- **Plan fingerprint:** `525406b621ad294eed45edc3ddaae6f13410d03b46e2d485cb83ea15c10fb286`
- **Date:** 2026-12-27

## Summary

No Critical or High finding is open, and every check was done. All 8 findings of the last review are solved: each phase can now pass its own evals, and the rules for the script say what happens after a change of the mode or the session. Two Low findings are left, one about where a count is stored and one about an old eval that should run again.

## Checks

| ID | Check | Result |
| --- | --- | --- |
| L1 | Every spec item has a phase that builds it, not counting Verify | OK. S1 to S53 and E1 to E62 are each in one of P1 to P6, and the steps build what the phases cover. F1 is about how a part of S51 is stored. |
| L2 | No phase does something that has no ID in the spec | OK. The change of `open-tickets` now belongs to S48 in P2. |
| L3 | Each phase touches about 1 to 3 files and has one acceptance test | OK. P3, P4 and P5 touch more files, and each gives a reason. Each phase has one acceptance test. |
| L4 | Each phase depends only on phases above it, and the last one is Verify | OK. E56 and E60 are now in P4, where the other four skills are changed. E57 needs only `skill-cook` and the script. |
| L5 | Each phase writes and runs its evals before it builds | F2 for an old eval in P6. P1 to P5 write and run their new evals or tests first. |
| L6 | No step deletes, overwrites, sends or publishes something without a yes of the user, and no step shows a secret | OK. The evals use a stand-in for GitHub, the trial uses a copy, and only P7 opens a pull request, after the approval of the result. |
| L7 | No open question blocks a phase | OK. There is no open question. |

## Findings

| ID | Severity | Location | Problem | Proposed fix |
| --- | --- | --- | --- | --- |
| F1 | Low | P2, second step | `reset --check changes` suggests that the count of changes is stored in `retries`, next to the failed checks. But `clear_phase_counts` in `run_log.py` deletes every count there that is not for the spec, the plan or the result, each time a repair of the result is recorded. The count would then start again without an answer of the user. | Add to this step: "The count has a field of its own in `run.json`, not in `retries`, so a repair of the result does not delete it." Add a test: two changes, then a recorded repair, and the third change is still refused. |
| F2 | Low | P6, third step, and Assumptions | The assumption now also names cases that read a count of failures. E12 is such a case: it stops after at most 2 retries and asks. It is not in the list, although P3 changes the file about retries that it tests. E12 must pass every time. | Add E12 to the cases that run again, 3 times. |

## Not done

- None
