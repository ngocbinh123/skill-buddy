# Benchmark: <skill-name>

<!--
TEMPLATE: benchmark
Purpose:   Record how a skill does on real projects, so that versions can be compared.
Use when:  The evals pass and the skill is tried on a real project.
Save as:   docs/specs/<skill-name>/benchmark.md. One file for each skill. Add new runs, never delete old ones.
After:     Show the comparison to the project owner, who accepts the result or not. In auto the model does it.
This repo is public. Never write the name, code, data or links of a private project. Write "Project A" and its type.
Delete all comments and replace every <placeholder>.
-->

- **Spec:** [spec.md](spec.md)
- **Token budget for a full run:** <number from the spec, or "not set">

## Runs

<!--
Newest run first. Write "not measured" if a number is not known. Never estimate it.
- Result: Passed, Passed with corrections, or Failed. "Good enough when" in the spec decides.
- Retries: how often the skill tried again by itself.
- Corrections: how often the user had to correct it.

How to measure tokens:
- Start a new session for each run, so that nothing else is counted.
- Claude Code: type /usage at the end of the run. Read "Usage by model" under "Session". /clear sets it back to zero.
  Source: https://code.claude.com/docs/en/costs
- Cursor: read the requests of the run on the usage page of your account. Not checked yet against the Cursor docs.
- If the skill starts other agents, say in the notes whether their tokens are included.
-->

| Run | Date | Version | Tool | Model | Project | Task | Result | Retries | Corrections |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R1 | <yyyy-mm-dd> | <version or commit> | <Claude or Cursor, with version> | <model> | <Project A: type and size> | <task from the spec> | <result> | <number> | <number> |

| Run | Input tokens | Output tokens | Cache read | Cache write | Time |
| --- | --- | --- | --- | --- | --- |
| R1 | <number> | <number> | <number> | <number> | <minutes> |

## Comparison

<!-- Compare only runs with the same tool, model, project and task. For the first run, write "First run. This is the baseline." and delete the table. -->

| Measure | R<last> | R<this> | Change |
| --- | --- | --- | --- |
| Result | <value> | <value> | <better, same or worse> |
| Retries | <value> | <value> | <difference> |
| Corrections | <value> | <value> | <difference> |
| Input tokens | <value> | <value> | <difference in %> |
| Output tokens | <value> | <value> | <difference in %> |

## Notes

### R1

- **Worked well:** <what>
- **Did not work:** <what, or None>
- **Next improvement:** <idea, with a ticket if there is one, or None>
