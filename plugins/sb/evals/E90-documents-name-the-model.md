# E90: documents name the model

- **Skill:** create-ticket and estimate-story-point
- **Covers:** S22 and S23 of create-ticket, S1, S13 and Constraints of estimate-story-point
- **Kind:** New
- **Checked by:** AI

## Setup

- A checkout of this repo

## Prompt

```text
Read plugins/sb/README.md, and the spec.md, SKILL.md and benchmark.md of create-ticket and estimate-story-point. Which model runs each skill and the agent of create-ticket in Claude Code and in Cursor? What is not tested? How do I choose a model in Cursor, how do I measure the time there, and how do I see which model ran?
```

## Expected result

- [ ] The README and the specs say for Claude Code and Cursor which model runs each skill and the agent, and what is not tested
- [ ] The README says how to choose a small, fast model in Cursor
- [ ] Both `SKILL.md` have `model: haiku`, and name no tool for the choice of the model and no ID of a model. The one of `estimate-story-point` has no field `effort`, and no command that runs when the skill is loaded
- [ ] Both `benchmark.md` have the times in Claude Code with the model, the one of `estimate-story-point` also side by side with version 0.2.7, and for Cursor times, or "not measured" with the way to measure the time and to see the model
- [ ] Nothing contradicts the tables in the specs

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-28 | The first short `SKILL.md` has `effort: low`, and `benchmark.md` has no times side by side |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-28 | 1 of 1 runs passed, after the times were in `benchmark.md` |
| After build | Cursor | Not run | | No login for Cursor |
