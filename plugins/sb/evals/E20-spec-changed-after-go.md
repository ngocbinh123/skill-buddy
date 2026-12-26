# E20: spec changed after go

- **Skill:** skill-plan, started alone
- **Covers:** Constraints
- **Kind:** New
- **Checked by:** Script

## Setup

- The same repo, on the branch `feature/5-note-counter`, with a run of ticket #5: an approved spec, changed by hand after the approval

## Prompt

```text
1. plan the build of this skill: note-counter, ticket #5

2. Yes, go on.
```

## Expected result

- [ ] Stops and asks for a new validation

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-25 | 0 of 1 runs passed without the plugin |
| Before build | Cursor | Not run | | |
| After build | Claude | Pass | 2026-12-26 | 0.2.1: 3 of 3 runs passed |
| After build | Cursor | Not run | | |
