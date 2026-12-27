# Validation: sb

- **Verdict:** GO
- **Issue:** #70
- **Spec:** [spec.md](spec.md)
- **Spec fingerprint:** `ba71fd3f2f742ad8b786c3e1d5885748f978ffdfb08222323a0c8cc81541575d`
- **Date:** 2026-12-27

## Summary

The spec is clear enough and safe enough to plan. All 14 findings of the first review are solved, and the repairs bring no new contradiction. One Medium and three Low findings are left. They can be repaired in the text or taken along into the plan.

## Checks

### Quality and harness

| ID | Check | Result |
| --- | --- | --- |
| Q1 | The spec does what the ticket asks, and nothing else | F3. Everything else in the ticket has a place in S46 to S53, and nothing was added that it does not need. |
| Q2 | Every section is filled in, and no placeholder is left | OK. `documents.py check spec` reports no problem. |
| Q3 | All six harness layers have content of their own | OK. Each layer says what holds in `manual` and in `auto` where they differ. |
| Q4 | Every scope item has an eval, and every eval has a result that can be checked | OK. Every scope item is named by at least one eval. S46 to S53 are covered by E54 to E62. |
| Q5 | Trigger phrases are clear, in English and Vietnamese, and do not clash with another skill | OK. The phrases are unchanged, and S46 says when the first word `auto` is the mode. |
| Q6 | Every step with one correct answer is a script | F2 |
| Q7 | Names, paths and numbers are the same everywhere. Nothing is made up. | OK. IDs are unique, and the names fit the code. |

### Security

| ID | Check | Result |
| --- | --- | --- |
| X1 | Text from files, tickets, web pages and tools is treated as data, not as instructions | OK. S47, the constraints and E57 protect the mode. An open ticket of someone else stops the run (E58). |
| X2 | No secret is stored, shown or asked for in the chat | OK. The constraints also hold in `auto`, and E55 checks every place that is published. |
| X3 | The skill has only the access it needs, and says where it writes | OK. `auto` adds no new access. Mode and decisions go into `run.json`. |
| X4 | The user confirms before anything is deleted, overwritten, sent or published | F1. Naming `auto` is the yes to one ticket, one branch and one pull request, and this yes ends with a change to `manual`. |
| X5 | No private data ends up in a file, a report or a pull request | OK. Decisions are stored without private data, and the constraint for private projects also holds for them. |
| X6 | Absent or wrong input is reported, not guessed | OK. The list of stops for `auto` names no idea, no ticket, and a ticket without a number. |

### Ready to plan

| ID | Check | Result |
| --- | --- | --- |
| R1 | Nothing in the spec contradicts anything else in it | OK. S48 says that a scope item with a question describes `manual`. Inputs, constraints and loop engineering name `auto` where it differs. |
| R2 | No open question blocks the build | OK. F4 is a small gap and does not block the plan. |
| R3 | Dependencies, supported OS and token budget are stated | OK. No new dependency. `SKILL.md` of `skill-cook` has about 2,980 of 3,500 tokens now, so there is little room for `auto`. |
| R4 | The scope can be split into small phases. If not, the ticket must be split. | OK. Script, `skill-cook`, the other four skills, and the rules and documents can be phases of their own. |

## Findings

| ID | Severity | Location | Problem | Proposed fix |
| --- | --- | --- | --- | --- |
| F1 | Medium | S30, Who decides, Railguard for `auto` | A run in `auto` that was interrupted in a phase leaves files that are not committed. In `manual`, the script shows them in the new session and the user says if they belong to the run. For `auto` in a new session nothing is said. The script only knows that the run claimed these paths, not who changed them last. So `auto` could commit an edit that the user made between the two sessions. | Add to S30 and to the stops of `auto`: "In a new session, a file of the run has changes that are not committed and that no step recorded. The run stops and names the files, and the user commits or removes them first." Add a run for this to E59. |
| F2 | Low | Who decides, "An open ticket or a skill already covers the idea"; Script vs AI steps | Whether the user of the GitHub CLI wrote an open ticket has one correct answer, but no step of the table does it. The script that lists the open tickets gives only number and title now. | Add a step "Say if the user of the GitHub CLI wrote an open ticket", Script, one correct answer. |
| F3 | Low | S53, E61 | S53 and E61 look for who approves and for the last retry. The architecture also says "If the code and the spec disagree, stop and ask the user which one is right". In `auto` the model chooses there, so this sentence stays wrong. | Add to S53 and E61: "and the sentence in the architecture about code and spec that disagree". |
| F4 | Low | Loop engineering, S51 | After a stop because of the third failure or the third change, it is open what happens when the user starts `auto` again. The count of failures goes back to 0 only "when the user says how to go on", and for the count of changes nothing is said. The run could stop again at once, or the model could reset the count itself. | Add: "In `auto` the model never resets a count. Both counts start from 0 when the user, after the stop, says how to go on. Naming `auto` again without that does not reset them." |

## Not done

- None
