# E90: documents name the model

- **Skill:** create-ticket and estimate-story-point
- **Covers:** S22 and S23 of create-ticket, S1 and S13 of estimate-story-point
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
- [ ] Both `SKILL.md` have `model: haiku`, and name no tool for the choice of the model and no ID of a model
- [ ] Both `benchmark.md` have the times in Claude Code with the model, and for Cursor times, or "not measured" with the way to measure the time and to see the model
- [ ] Nothing contradicts the tables in the specs

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-27 | The README says only that the skills are made for Haiku. Neither `benchmark.md` names Cursor |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-27 | 4 of 5 runs passed. The first one found a condition that was absent in the README, which was repaired |
| After build | Cursor | Not run | | No login for Cursor |
