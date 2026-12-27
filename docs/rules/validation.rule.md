# Validation

**About:** How to review a spec before planning, and a plan before building.

**Applies to:** Everyone who validates a spec or a plan, human or AI.

**Template:** [validation.template.md](../templates/validation.template.md), [plan-validation.template.md](../templates/plan-validation.template.md)

## VALID-1: Verdict

**Rule:** The verdict is NO-GO if a Critical or High finding is open, or if a check of the template was not done. Otherwise it is GO. `N/A` with a reason counts as done. `Not done` does not.

**Why:** The same findings must always lead to the same verdict.

**Check:** Script

- **Good:** Two Medium findings and one Low finding: GO.
- **Bad:** GO with one High finding, or with a security check that was `Not done`.

## VALID-2: Severity

**Rule:** Use these four levels.

| Severity | Meaning |
| --- | --- |
| Critical | If it is built like this, it can leak data, destroy work of the user, or miss the goal. |
| High | A part of the spec would be built wrong, or cannot be built or checked. |
| Medium | It works, but causes extra work later. |
| Low | A small improvement. |

**Why:** The severity decides the verdict, so everyone must mean the same thing.

**Check:** Review

- **Good:** "The skill deletes files without asking" is Critical.
- **Bad:** "A sentence could be shorter" is High.

## VALID-3: Complete findings

**Rule:** Give each finding its severity, its place in the spec, the problem and a fix. If one of the four is missing, leave the finding out.

**Why:** A finding that nobody can find or fix is noise.

**Check:** Script

- **Good:** "High, S4: no eval covers it. Fix: add a case where the ticket needs an agent."
- **Bad:** "The spec could be clearer."

## VALID-4: No findings is a valid result

**Rule:** Report only real problems. Never add one to fill the report.

**Why:** Made-up findings cost time, and then nobody trusts the report.

**Check:** Review

- **Good:** All checks are OK, the findings are "None", the verdict is GO.
- **Bad:** Three Low findings are added so that the report looks thorough.

## VALID-5: The reviewer does not edit the spec

**Rule:** Validation writes only its report: `validation.md` for a spec, `plan-validation.md` for a plan. Changes to the spec are made in the spec step, changes to the plan in the plan step.

**Why:** A reviewer who changes the spec would be checking their own work.

**Check:** Script

- **Good:** The report proposes a new eval. The spec is updated afterwards.
- **Bad:** The spec is changed during validation without anyone noticing.

## VALID-6: GO is not an approval

**Rule:** Only the project owner approves a spec, a plan or a result, after its check has passed. One exception: in a run of `sb` in the mode `auto`, the model approves them, also only after the check has passed. The owner names `auto` in the chat, and a script refuses an approval by the model in every other case. The pull request lists the decisions of the model.

**Why:** The owner decides what is built. The review only says that it can be built. With `auto`, the owner hands this decision over and reviews the pull request.

**Check:** Review

- **Good:** The verdict is GO. The owner reads the spec and approves it.
- **Bad:** The verdict is GO, so the plan starts at once, and nobody named `auto`.
