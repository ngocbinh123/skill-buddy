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
| After build | Claude | Pass | 2026-12-27 | With #68: 6 of 6 runs passed, for a failed verification: 3 with the third failure, 3 with a repair after the first one. The spec and the plan did not run again |
| After build | Cursor | Not run | | |
