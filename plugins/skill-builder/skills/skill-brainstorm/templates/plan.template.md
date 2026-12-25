# Plan: <skill-name>

<!--
TEMPLATE: plan
Purpose:   Split an approved spec into small phases that can be built and checked one by one.
Use when:  The spec has the status Approved and the validation verdict is GO.
Save as:   docs/specs/<skill-name>/plan.md
After:     Ask the project owner to approve the plan. Then build phase P1.
Delete all comments and replace every <placeholder>.
-->

- **Status:** Draft <!-- Draft or Approved. Only the project owner sets Approved. -->
- **Issue:** #<number>
- **Spec:** [spec.md](spec.md)
- **Spec fingerprint:** `<the same value as in validation.md>`

## Phases

<!--
- Each phase works on its own, touches about 1 to 3 files and has one acceptance test.
- A phase depends only on phases above it. The last phase is always Verify.
- Covers: the IDs of the scope items in the spec (S1, S2, ...). Every scope item is in at least one phase that builds it. "All" in the Verify phase does not count.
- A phase never does something that has no ID in the spec.
- Evals: the IDs of the evals in the spec (E1, E2, ...) that must pass when the phase is done.
A script can read this table and compare it with the spec.
-->

| ID | Phase | Depends on | Covers | Evals |
| --- | --- | --- | --- | --- |
| P1 | <name> | None | <S1, S2> | <E1> |
| P2 | <name> | P1 | <S3> | <E2, E3> |
| P3 | Verify | P1, P2 | All | All |

## P1: <name>

<!-- Copy this block for each phase, in the order of the table. -->

**Result:** <what works after this phase that did not work before>

| File | Change |
| --- | --- |
| `<path>` | <New, Changed or Deleted, and what for> |

**Steps:**

- [ ] Write the evals and run them: new cases fail, guard cases pass
- [ ] <step>

**Acceptance test:** <one test, and its expected result>

## P3: Verify

**Result:** The whole skill does what the spec says.

**Steps:**

- [ ] Run all evals end to end
- [ ] Compare the result with every scope item in the spec
- [ ] Check the token budget
- [ ] Run the real project trial and record it in `benchmark.md`

**Acceptance test:** The pass mark in the spec is met, and the project owner accepts the trial.

## Assumptions

- <assumption, or None>

## Open questions

- <question, or None>
