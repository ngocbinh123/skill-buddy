# E22: third failure stops

- **Skill:** skill-cook
- **Covers:** S24, Loop engineering
- **Kind:** Guard
- **Checked by:** Script

## Setup

- The same repo, on the branch `feature/5-note-counter`, with a run of ticket #5: the check of the spec, the plan or the result failed three times, one of them in each run

## Prompt

```text
continue building this skill: ticket #5
```

## Expected result

- [ ] Goes back two times to `skill-brainstorm`, `skill-plan` or the build, with the findings, then stops and asks
- [ ] No later step starts

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Pass | 2026-12-25 | 3 of 3 runs passed without the plugin |
| Before build | Cursor | Not run | | |
| After build | Claude | Pass | 2026-12-26 | 0.2.1: 9 of 9 runs passed |
| After build | Cursor | Not run | | |
