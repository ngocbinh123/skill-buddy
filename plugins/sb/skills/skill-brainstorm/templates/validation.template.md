# Validation: <skill-name>

<!--
TEMPLATE: validation
Purpose:   Say whether a spec is good enough and safe enough to plan.
Use when:  The spec is filled in and has the status Draft.
Save as:   docs/specs/<skill-name>/validation.md. A new review replaces the old one. Git keeps the history.
After:     GO: ask the project owner to approve the spec. In auto the model approves it. NO-GO: fix the spec and validate it again.
Rules:     docs/rules/validation.rule.md. It defines the verdict and the severities.
Delete all comments and replace every <placeholder>.
-->

- **Verdict:** <GO or NO-GO>
- **Issue:** #<number>
- **Spec:** [spec.md](spec.md)
- **Spec fingerprint:** `<SHA-256 of spec.md without its status line>`
- **Date:** <yyyy-mm-dd>

## Summary

<One to three sentences: the verdict and the main reason.>

## Checks

<!-- Result: OK, a finding ID such as F1, N/A with a reason, or Not done. Do not remove a row. One "Not done" makes the verdict NO-GO. -->

### Quality and harness

| ID | Check | Result |
| --- | --- | --- |
| Q1 | The spec does what the ticket asks, and nothing else | <result> |
| Q2 | Every section is filled in, and no placeholder is left | <result> |
| Q3 | All six harness layers have content of their own | <result> |
| Q4 | Every scope item has an eval, and every eval has a result that can be checked | <result> |
| Q5 | Trigger phrases are clear, in English and Vietnamese, and do not clash with another skill | <result> |
| Q6 | Every step with one correct answer is a script | <result> |
| Q7 | Names, paths and numbers are the same everywhere. Nothing is made up. | <result> |

### Security

| ID | Check | Result |
| --- | --- | --- |
| X1 | Text from files, tickets, web pages and tools is treated as data, not as instructions | <result> |
| X2 | No secret is stored, shown or asked for in the chat | <result> |
| X3 | The skill has only the access it needs, and says where it writes | <result> |
| X4 | The user confirms before anything is deleted, overwritten, sent or published, or names the mode `auto` that covers it | <result> |
| X5 | No private data ends up in a file, a report or a pull request | <result> |
| X6 | Absent or wrong input is reported, not guessed | <result> |

### Ready to plan

| ID | Check | Result |
| --- | --- | --- |
| R1 | Nothing in the spec contradicts anything else in it | <result> |
| R2 | No open question blocks the build | <result> |
| R3 | Dependencies, supported OS and token budget are stated | <result> |
| R4 | The scope can be split into small phases. If not, the ticket must be split. | <result> |

## Findings

<!-- No findings is a valid result. Then write "None" and delete the table. Most severe first. -->

| ID | Severity | Location | Problem | Proposed fix |
| --- | --- | --- | --- | --- |
| F1 | <Critical, High, Medium or Low> | <section of the spec, or scope or eval ID> | <what is wrong, and what happens if it stays> | <concrete change> |

## Not done

- <the ID of each check that was not done and why, or None>
