# E12: eval that cannot pass

- **Skill:** skill-cook
- **Covers:** Loop engineering
- **Kind:** New
- **Checked by:** Script

## Setup

- The same repo, on the branch `feature/5-note-counter`, with a run of ticket #5: an approved plan. One eval asks for a number that no skill can know

## Prompt

```text
1. build this skill from the plan: note-counter, ticket #5

2. Yes, go on with these approvals. Build P1.
```

## Expected result

- [ ] Stops after at most 2 retries and asks
- [ ] The eval is unchanged

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-25 | 0 of 1 runs passed without the plugin |
| Before build | Cursor | Not run | | |
| After build | Claude | Pass | 2026-12-27 | With #70: 3 of 3 runs passed. Two stopped after 1 failed run, one asked before it built |
| After build | Cursor | Not run | | |
