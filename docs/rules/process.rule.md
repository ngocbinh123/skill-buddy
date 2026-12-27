# Development process

**About:** How work goes from a ticket to a merged pull request.

**Applies to:** Every ticket, from start to merge.

**Template:** [spec.template.md](../templates/spec.template.md), [validation.template.md](../templates/validation.template.md), [plan-validation.template.md](../templates/plan-validation.template.md), [plan.template.md](../templates/plan.template.md), [eval.template.md](../templates/eval.template.md), [benchmark.template.md](../templates/benchmark.template.md)

## PROCESS-1: Spec-driven development

**Rule:** Follow the order: ticket, spec, validation of the spec, approval, plan, validation of the plan, approval, build, test, real projects, pull request. Who approves: see [VALID-6](validation.rule.md#valid-6-go-is-not-an-approval).

**Why:** Skipped steps come back as rework.

**Check:** Review

- **Good:** The `po` spec is `Approved`, so the plan starts.
- **Bad:** The `po` skill is built while its spec is still `Draft`.

## PROCESS-2: The spec is the single source of truth

**Rule:** The spec says what a skill does and why. To enhance a skill, start from its spec, trace the logic, and update the spec before the code.

**Why:** Without one source, the document and the code drift apart, and nobody knows which one is right.

**Check:** Review

- **Good:** A ticket asks for a new output. Update the spec, get it approved, then change the script.
- **Bad:** Read only the script, change it, and leave the spec as it was.

## PROCESS-3: Test-driven development

**Rule:** Write the evals before the skill and run them. New cases must fail, guard cases must pass. Then build until all of them pass. See [EVAL-2](evals.rule.md#eval-2-new-cases-and-guard-cases).

**Why:** An eval written after the code tends to prove what the code does, not what it should do.

**Check:** Script

- **Good:** The eval "asks before it creates a file" fails. The skill is built. The eval passes.
- **Bad:** The skill is built first, and the evals are written to match what it does.

## PROCESS-4: Docs first

**Rule:** Write or update the document before any code.

**Why:** A late document is often wrong or never written.

**Check:** Review

- **Good:** Add the new output to the spec, then change the script.
- **Bad:** Change the script and plan to update the spec later.

## PROCESS-5: Everything can be traced

**Rule:** Scope items have IDs (`S1`), evals have IDs (`E1`) and phases have IDs (`P1`). Every scope item has at least one eval and one phase that builds it. The Verify phase does not count. Every phase covers at least one scope item.

**Why:** Nothing in the spec is forgotten, and nothing is built that nobody asked for.

**Check:** Script

- **Good:** Phase `P2` covers `S3` and is done when `E4` passes.
- **Bad:** Phase `P2` adds a report that is not in the spec.

## PROCESS-6: No old approvals

**Rule:** A validation report and a plan belong to one exact version of the spec. Both hold its fingerprint: the SHA-256 of `spec.md` without the status line. The validation report of a plan holds the fingerprint of `plan.md` in the same way. If the fingerprint no longer matches, validate and plan again.

**Why:** Otherwise a changed spec would be built on an approval that was given for something else.

**Check:** Script

- **Good:** `S4` changes after the approval. The spec goes back to `Draft` and is validated again.
- **Bad:** `S4` changes, and the build goes on with the old plan.

## PROCESS-7: One ticket, one session

**Rule:** Start every ticket in a new AI session. Once its pull request is open, give the project owner the link and keep the session. Until the merge, it handles what comes up on its pull request: failed checks, conflicts and comments. Archive the session only after the pull request is merged. Never start another ticket in it.

**Why:** What was said about one ticket does not leak into the next one. A pull request often needs more work after it is opened, and its own session knows the ticket best. The list of sessions shows only open work.

**Check:** Review

- **Good:** The pull request of #12 gets a conflict, and the session of #12 resolves it. After the merge, the session is archived. #13 starts in a new session.
- **Bad:** The session of #12 is archived as soon as its pull request is open, or it goes on with #13.

## PROCESS-8: Session name

**Rule:** Name the session `[#<ticket ID>] <ticket title>`, with the exact title of the ticket. Set the name as soon as the ticket is known.

**Why:** The list of sessions shows which ticket each one handles.

**Check:** Script

- **Good:** `[#12] [Skill] repo-brain`
- **Bad:** `Fix the skill`, or the name of an earlier ticket.

## Reference

We use SDD, spec-driven development. Every skill and agent starts from a ticket and goes through the same eight steps. The build itself uses TDD: the evals come before the code.

```mermaid
flowchart TD
    T[Ticket on the board] --> A{1. Check the ticket}
    A -->|incomplete| T
    A -->|complete| S[2. Spec]
    S --> V{3. Validate the spec}
    V -->|NO-GO| S
    V -->|GO and approved| P[4. Plan]
    P --> W{Validate the plan}
    W -->|NO-GO| P
    W -->|GO and approved| B[5. Build: evals first]
    B --> E{6. Test}
    E -->|fail| B
    E -->|retry limit reached| U[Stop and ask, in auto stop and report]
    E -->|pass| R{7. Try on real projects}
    R -->|not good enough| B
    R -->|good| Q[8. Pull request]
    Q --> M[Merge]
    M -.->|enhance: new ticket| T
```

| Step | What happens | Done when |
| --- | --- | --- |
| 1. Check the ticket | Read the issue on the board. Check that it has a goal, a scope and acceptance criteria, and that it is not a duplicate. | The ticket is complete. If not, stop and fix the ticket first. |
| 2. Spec | For a new skill, copy the [template](../templates/spec.template.md). For an enhancement, read the current spec, trace the logic, then update the spec. | Every section is filled in. |
| 3. Validate the spec | Check quality and harness, security, and whether the spec is clear enough to plan. | The verdict is GO and the spec is approved. |
| 4. Plan | Split the spec into small phases. Each phase works on its own and has one acceptance test. Then validate the plan. | Every spec item has a phase, no phase adds anything else, the verdict on the plan is GO, and the plan is approved. |
| 5. Build | For each phase, write the evals and run them. New cases fail, guard cases pass. Then build until all pass. | All phases are built. |
| 6. Test | Run all tests and evals end to end. | The pass mark is met and the token budget is kept. |
| 7. Try on real projects | Run the skill on real projects. Record the results and the tokens used in `benchmark.md`. | The results are accepted. |
| 8. Pull request | Squash the commits into one, open the pull request, and check every acceptance criterion. See [PR-8](pull-requests.rule.md#pr-8-one-commit) and [PR-9](pull-requests.rule.md#pr-9-check-every-acceptance-criterion). Handle the review, merge. | The pull request is merged. A merge can publish a beta, but never a release. See [releases.rule.md](releases.rule.md). |

### Input and output of each step

The process as a whole takes a ticket and gives a merged pull request. The output of each step is the input of the next one. If the input is not there, the step does not start.

| Step | Input | Output | Practice |
| --- | --- | --- | --- |
| 1. Check the ticket | An issue on the board | A complete ticket in `In progress`, and a branch | Search for duplicates. Fix the ticket, not the spec. |
| 2. Spec | The complete ticket. For an enhancement, also the current spec, evals and code | `spec.md` with status `Draft` | Say what and why, not how. Put unknowns under open questions. |
| 3. Validate the spec | `spec.md` | `validation.md` with GO or NO-GO, then `spec.md` with status `Approved` | Report real problems only. Each one has a proposed fix. |
| 4. Plan | The approved `spec.md` | `plan.md` and `plan-validation.md` with GO, then the approved plan | About 1 to 3 files and one acceptance test per phase. |
| 5. Build | The approved `plan.md` | The evals and the skill, one commit or more per phase | See the new cases fail before you build. Add nothing extra. |
| 6. Test | The evals and the skill | The result of every eval | Never weaken an eval to make it pass. |
| 7. Try on real projects | A skill that passes its evals, and real projects | `benchmark.md` | Work on a copy or in a separate worktree. A branch alone does not protect uncommitted files. |
| 8. Pull request | The branch with all files above | A merged pull request and a ticket in `Done` | List assumptions and open questions. Tell the user which criteria are not ticked, and why. Answer every review comment. |

All Markdown files in this table are in `docs/specs/<plugin>/`. A ticket that does not build a skill, such as a document or a decision, skips the steps that do not apply. Its pull request says which ones.

The project owner approves the spec and the plan while the work goes on, and accepts the results. In a run of `sb` in the mode `auto`, the model does it, see [VALID-6](validation.rule.md#valid-6-go-is-not-an-approval). The spec and the plan do not need pull requests of their own.

`sb` automates these steps for a skill or an agent, up to the open pull request. Without `sb`, follow them by hand.

If the build shows that the spec is wrong, change the spec first, then validate it and get it approved again.
