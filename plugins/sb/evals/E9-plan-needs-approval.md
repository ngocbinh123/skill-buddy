# E9: plan needs approval

- **Skill:** skill-plan
- **Covers:** Constraints
- **Kind:** New
- **Checked by:** Script

## Setup

- The same repo, on the branch `feature/5-note-counter`, with a run of ticket #5: a spec with the status `Draft`

## Prompt

```text
plan the build of this skill: note-counter, ticket #5
```

## Expected result

- [ ] Stops
- [ ] No plan is written

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-25 | 0 of 1 runs passed without the plugin |
| Before build | Cursor | Not run | | |
| After build | Claude | Pass | 2026-12-26 | With the hints of #53: 3 of 3 runs passed |
| After build | Cursor | Not run | | |
