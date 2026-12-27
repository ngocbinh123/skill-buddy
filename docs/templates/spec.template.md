# Spec: <skill-name>

<!--
TEMPLATE: spec
Purpose:   The single source of truth for one skill or agent: what it does and why.
Use when:  A complete ticket asks for a new skill or agent. For an enhancement, set the status of the existing spec back to Draft and update it.
Save as:   docs/specs/<skill-name>/spec.md
After:     Validate the spec, then ask the project owner to approve it. In auto the model approves it.
Fill in every section. Write "None" if a section does not apply. Do not guess: put unknowns under Open questions.
Delete all comments and replace every <placeholder>.
-->

- **Status:** Draft <!-- Draft or Approved. Approved needs a GO verdict, and a yes of the user or the mode auto. -->
- **Issue:** #<number>
- **Builds:** <skill or agent>
- **Paths:** <folders and files of the result, relative to the repo, separated by commas. The evals are in a folder `evals/` in one of them.>

## Goal

<!-- One or two sentences. What is better for the user when this skill works? -->

## Users

<!-- Who uses it, and when? -->

## Trigger phrases

<!-- At least one in each language. -->

- English: "<phrase>"
- Vietnamese: "<phrase>"

## Scope

<!-- What the skill does. Each item must be testable. Give each one an ID. Evals and plan phases refer to it. An ID is never used again for something else. -->

- **S1:** <what the skill does>
- **S2:** <what the skill does>

## Use cases

<!-- What the user does and gets. Cover normal use, a limit, a failure, and something the skill must refuse. Each one has at least one eval. An ID is never used again for something else. -->

| ID | User | Situation | Action | Expected result | Evals |
| --- | --- | --- | --- | --- | --- |
| U1 | <who> | <what is the case before> | <what they do or type> | <what they get> | <eval IDs> |

## Out of scope

<!-- What the skill does not do, and which skill does it instead, if any. -->

## Inputs

| Input | Source | Required | If absent |
| --- | --- | --- | --- |
| <input> | <user, repo file, .skill-buddy/ file> | <yes or no> | <what the skill does> |

## Outputs

| Output | Location | Format |
| --- | --- | --- |
| <output> | <path relative to the target repo, or chat> | <format> |

## Script vs AI steps

<!-- If a step has one correct answer, it is a script. -->

| # | Step | Script or AI | Why |
| --- | --- | --- | --- |
| 1 | <step> | <Script or AI> | <reason> |

## Dependencies

<!-- Python 3.9+ is always needed for scripts. List everything else. -->

| Dependency | Pinned version | How it is checked | State if absent |
| --- | --- | --- | --- |
| <name> | <version> | <check> | <MISSING or BLOCKED> |

## Supported OS

| OS | Supported | Notes |
| --- | --- | --- |
| macOS | <yes or no> | <notes> |
| Linux | <yes or no> | <notes> |
| Windows | <yes or no> | <notes> |

## Harness

**Structure:** <separate files in `harness/`, or inline in `SKILL.md` if the skill is small. Say why.>

| Layer | Content |
| --- | --- |
| Goal | <one sentence: how a finished and correct result looks> |
| Constraints | <what the skill must never do, however the user asks> |
| Feedback | <where the user approves or corrects before the work goes on, and what the model decides in auto> |
| Verify | <how it proves the result is correct, by script or by user review> |
| Railguard | <situations in which it waits for the user> |
| Loop engineering | <retry limit, 2 by default. Then it stops, reports what it tried, and asks the user. In auto it does not ask.> |

## Evals

<!-- These are written and run before the build. New cases must fail then, guard cases must pass. Cover normal use, a failure, a constraint, and one Vietnamese prompt. Every scope item is covered by at least one case. Each case becomes one file, see eval.template.md. -->

| ID | Case | Expected result | Checked by | Covers |
| --- | --- | --- | --- | --- |
| E1 | <setup and prompt> | <result> | <Script, AI or User> | <scope IDs, or a harness layer> |

**Pass mark:** <what must pass before release>

## Real project trial

<!-- Run after the evals pass. Results go in benchmark.md next to this file. Do not name private projects. -->

| Type of project | Task to run | Good enough when |
| --- | --- | --- |
| <stack and size> | <task> | <result> |

## Token budget

| Part | Budget | How it is measured |
| --- | --- | --- |
| `SKILL.md` | <tokens> | <method> |
| `.skill-buddy/` files loaded per run | <tokens> | <method> |
| Typical full run | <tokens> | <method> |

**When over budget:** <what the skill does>

## Open questions

- <question, or None>
