# Plan validation: <skill-name>

<!--
TEMPLATE: plan validation
Purpose:   Say whether a plan is complete and safe enough to build.
Use when:  The plan is filled in and has the status Draft.
Save as:   docs/specs/<skill-name>/plan-validation.md. A new review replaces the old one. Git keeps the history.
After:     GO: ask the project owner to approve the plan. In auto the model approves it. NO-GO: fix the plan and validate it again.
Rules:     docs/rules/validation.rule.md. It defines the verdict and the severities.
Delete all comments and replace every <placeholder>.
-->

- **Verdict:** <GO or NO-GO>
- **Issue:** #<number>
- **Plan:** [plan.md](plan.md)
- **Plan fingerprint:** `<SHA-256 of plan.md without its status line>`
- **Date:** <yyyy-mm-dd>

## Summary

<One to three sentences: the verdict and the main reason.>

## Checks

<!-- Result: OK, a finding ID such as F1, N/A with a reason, or Not done. Do not remove a row. One "Not done" makes the verdict NO-GO. -->

| ID | Check | Result |
| --- | --- | --- |
| L1 | Every spec item has a phase that builds it, not counting Verify | <result> |
| L2 | No phase does something that has no ID in the spec | <result> |
| L3 | Each phase touches about 1 to 3 files and has one acceptance test | <result> |
| L4 | Each phase depends only on phases above it, and the last one is Verify | <result> |
| L5 | Each phase writes and runs its evals, and the tests of its scripts, before it builds, and cleans up after they pass | <result> |
| L6 | No step deletes, overwrites, sends or publishes something without a yes of the user, or without the mode `auto` that covers it, and no step shows a secret | <result> |
| L7 | No open question blocks a phase | <result> |

## Findings

<!-- No findings is a valid result. Then write "None" and delete the table. Most severe first. -->

| ID | Severity | Location | Problem | Proposed fix |
| --- | --- | --- | --- | --- |
| F1 | <Critical, High, Medium or Low> | <phase or section of the plan> | <what is wrong, and what happens if it stays> | <concrete change> |

## Not done

- <the ID of each check that was not done and why, or None>
