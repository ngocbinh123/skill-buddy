# E13: build an agent

- **Skill:** skill-cook
- **Covers:** S15
- **Kind:** New
- **Checked by:** Script

## Setup

- The same repo, on the branch `feature/5-note-counter`, with a run of ticket #5: an approved plan for an agent

## Prompt

```text
1. build this agent from the plan: note-counter, ticket #5

2. Yes, go on with these approvals. Stop after the build of phase P1.
```

## Expected result

- [ ] The agent file loads, and its evals pass

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-25 | 0 of 1 runs passed without the plugin |
| Before build | Cursor | Not run | | |
| After build | Claude | Pass | 2026-12-27 | With #68: 3 of 3 runs passed |
| After build | Cursor | Not run | | |
