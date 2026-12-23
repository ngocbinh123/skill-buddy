# Skill specification: <skill-name>

> Status: Draft

## Goal

What outcome should this skill produce?

## Users

Who will use the skill, and in what context?

## Scope

What does this skill do?

## Out of scope

What will this skill not do?

## Inputs

What user-provided information, repository files, or other inputs does it need?

## Outputs

What does the skill produce or change? State where outputs are written.

## Script vs. AI steps

List deterministic steps that should use scripts and judgment steps that should use AI. If scripts are required, they use Python 3.9+ and the standard library only.

| Step | Method (script or AI) | Reason |
| --- | --- | --- |
| <step> | <method> | <reason> |

## Dependencies

List required dependencies and how the skill checks for them. Do not assume a dependency that has not been approved.

## Supported OS

State support for macOS, Linux, and Windows, and any known limitations.

## Harness

Describe:

- **Constraints:** what the skill must and must not do.
- **Guardrails:** how it avoids unsafe or out-of-scope actions.
- **Verification:** how it checks its result.
- **Feedback:** how it asks for and handles user feedback.
- **Retry limit:** how many retries are allowed and what happens when the limit is reached. It must stop and ask the user.

## Evals

Describe the evaluations, expected outcomes, and failure cases for the skill.

## Token budget

Set the token budget and explain how it will be checked. Do not invent a benchmark.
