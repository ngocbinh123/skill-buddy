# Plan validation: skill-builder

- **Verdict:** GO
- **Issue:** #8
- **Plan:** [plan.md](plan.md)
- **Plan fingerprint:** `165665aeebce35d9c27cec84b50ff2b3096b0d17c6cfebf3113c7192885d973a`
- **Date:** 2026-12-25

## Summary

GO, because no Critical or High finding is open and every check was done. The new order lets every phase finish with its own evals, the large phase is split, and the file tables are complete. Two Medium findings are left. Both are about P11 and need a decision of the project owner, so P1 to P10 can start after the approval.

## Checks

| ID | Check | Result |
| --- | --- | --- |
| L1 | Every spec item has a phase that builds it, not counting Verify | OK. A script compared the plan with the spec: S1 to S31 are each in exactly one phase, and so are E1 to E32, except E17, which runs in P11. |
| L2 | No phase does something that has no ID in the spec | OK |
| L3 | Each phase touches about 1 to 3 files and has one acceptance test | OK. Copies, eval cases and the six short harness files are counted as one item each. |
| L4 | Each phase depends only on phases above it, and the last one is Verify | OK |
| L5 | Each phase writes and runs its evals before it builds | OK. P1 has no eval and starts with its unit tests. |
| L6 | No step deletes, overwrites, sends or publishes something without a yes of the user, and no step shows a secret | OK. The tests use a stand-in for `gh` and a temporary repo, and the trial runs in a copy. |
| L7 | No open question blocks a phase | F1, F2. They concern only the end of P11. |

## Findings

| ID | Severity | Location | Problem | Proposed fix |
| --- | --- | --- | --- | --- |
| F1 | Medium | P11 acceptance test, open question 1 | The plan contradicts itself about Cursor. P11 is done when the pass mark of the spec is met, and that needs E17 to pass once in Cursor. Open question 1 lets the pull request open without that run, with a note. Then either P11 is never done, or the pass mark is skipped without a decision. | Remove the sentence about the note. The project owner decides before the pull request: E17 is run in the Cursor app, or the pass mark in the spec is changed first, for example "E17 passes in Claude; Cursor is tested in the pilot". A change of the spec needs a new validation and approval (`PROCESS-6`). |
| F2 | Medium | P11, open question 3 | The trial is proposed only in a copy of this repo. The spec lists three types: this repo, a React Native app, and a repo with an existing skill to enhance. With one trial, the enhancement of a skill (S6) and another kind of project are never tried for real. | The project owner names a project for the other two types. The third one can be this repo too: enhance the skill that the first trial built. If a type is left out, the project owner says so, and the spec is changed as in F1, in the same step. |

## Not done

- None
