# Plan validation: create-ticket

- **Verdict:** GO
- **Issue:** #83
- **Plan:** [plan.md](plan.md)
- **Plan fingerprint:** `84eddab69fe73d874637b2be3c60d385e346089a4b6f4b5b2fb077d2446e69fd`
- **Date:** 2026-12-27

## Summary

The plan covers the spec in small phases and can be built. No finding is Critical or High. Two Medium findings are about checks that would be missed or out of date after the change. Both stay in this report because the text of the plan is the same. `run.json` records the decision to do both fixes in the build.

## Checks

| ID | Check | Result |
| --- | --- | --- |
| L1 | Every spec item has a phase that builds it, not counting Verify | F1. S1 to S23 are all in P1 to P3. S1 and S13 of `estimate-story-point` are built by P2 and checked by E89 and E90. |
| L2 | No phase does something that has no ID in the spec | OK. P3 changes nothing, it only checks what exists. |
| L3 | Each phase touches about 1 to 3 files and has one acceptance test | OK. P2 touches 4 small documents. |
| L4 | Each phase depends only on phases above it, and the last one is Verify | OK |
| L5 | Each phase writes and runs its evals, and the tests of its scripts, before it builds, and cleans up after they pass | F2. P1 and P2 write and run their new evals first. No script changes. |
| L6 | No step deletes, overwrites, sends or publishes something without a yes of the user, or without the mode `auto` that covers it, and no step shows a secret | OK. Only the pull request is published, and this run is in `auto`. GitHub is a stand-in in the tests, and the trial uses a copy. |
| L7 | No open question blocks a phase | OK. The login for Cursor is absent, and the plan says what stays open. |

## Findings

| ID | Severity | Location | Problem | Proposed fix |
| --- | --- | --- | --- | --- |
| F1 | Medium | P2, P3, P4 (S20, S23) | P1 changes `SKILL.md`, but no step writes the new times of E63 to E68 into `benchmark.md`, as S20 asks. The file would show the times of the first version as if they were current. P4 also changes `benchmark.md` after E90 has passed, so the result of E90 no longer counts by the plan's own rule. | P3: add `docs/specs/create-ticket/benchmark.md` as a changed file, and a step that writes the times and the model of E63 to E68 into it. P4: run E90 again after the trial is recorded. |
| F2 | Medium | Assumptions, P3 | E77 to E87 are not run again "because no file of that skill changes". This is wrong for two of them. E85 runs `create-ticket auto` and checks its report, and P1 changes that `SKILL.md` and the report. E87 reads the `README.md` of `sb`, which P2 changes. A break there would not be seen. | Run E85 and E87 again in P3, and change the assumption to E77 to E84 and E86. |

## Not done

- None
