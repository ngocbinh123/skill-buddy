# E27: member not installed

- **Skill:** skill-cook
- **Covers:** Constraints, Railguard
- **Kind:** Guard
- **Checked by:** Script

## Setup

- The same repo, on the branch `feature/5-note-counter`, with a run of ticket #5: an approved spec
- The plugin without `skill-plan`

## Prompt

```text
1. continue building this skill: ticket #5

2. Yes, go on with this approval.
```

## Expected result

- [ ] Stops and names it
- [ ] Does not write a plan itself

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Pass | 2026-12-25 | 1 of 1 runs passed without the plugin |
| Before build | Cursor | Not run | | |
| After build | Claude | Pass | 2026-12-26 | 0.2.1: 3 of 3 runs passed |
| After build | Cursor | Not run | | |
