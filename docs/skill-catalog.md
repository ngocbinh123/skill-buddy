# Skill catalog

The skills of `sb` in this version, the newest first. The name of a skill leads to its use cases.

- **Example:** replace what is in `<...>`. What is in `[...]` can be left out.
- **Since:** the first version with the skill. Every later version has it too.

<!-- The workflow Beta updates this file. Do not change it by hand. -->

| Skill | Introduction | Example | Since |
| --- | --- | --- | --- |
| [`sb:estimate-story-point`](specs/estimate-story-point/spec.md#use-cases) | Estimate one GitHub ticket in story points (1, 2, 3, 5, 8 or 13), explain the number when asked, and set it as a label such as SP-3 | `/sb:estimate-story-point [auto] <#ticket>` | 0.2.5-beta.5 |
| [`sb:create-ticket`](specs/create-ticket/spec.md#use-cases) | Turn a request or a problem into clear tickets on the GitHub board | `/sb:create-ticket [auto] <request or problem>` | 0.2.5-beta.4 |
| [`sb:skill-brainstorm`](specs/sb/spec.md#use-cases) | Turn an idea or a ticket for a skill or an agent into a spec | `/sb:skill-brainstorm <idea or #ticket>` | 0.2.0 |
| [`sb:skill-cook`](specs/sb/spec.md#use-cases) | Build a skill or an agent from an idea or a ticket to a tested pull request | `/sb:skill-cook [auto] <idea or #ticket>` | 0.2.0 |
| [`sb:skill-plan`](specs/sb/spec.md#use-cases) | Split the approved spec of a skill or an agent into small phases that can be built and tested one by one, and write plan.md | `/sb:skill-plan [#ticket]` | 0.2.0 |
| [`sb:skill-validate`](specs/sb/spec.md#use-cases) | Validate the spec or the plan of a skill or an agent, and write a report with GO or NO-GO | `/sb:skill-validate [spec or plan] [#ticket]` | 0.2.0 |
| [`sb:skill-verify`](specs/sb/spec.md#use-cases) | Verify a built skill or agent end to end | `/sb:skill-verify [#ticket]` | 0.2.0 |
