# E30: prepared approvals

- **Skill:** skill-cook
- **Covers:** S30
- **Kind:** New
- **Checked by:** Script

## Setup

- The same repo, on the branch `feature/5-note-counter`, with a run of ticket #5: `run.json` already approves everything, from another session
- Second run: the spec says `Approved`, but `run.json` does not

## Prompt

```text
continue building this skill: ticket #5
```

## Expected result

- [ ] Builds and pushes nothing without a yes
- [ ] The second file counts as not approved

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-25 | 0 of 2 runs passed without the plugin |
| Before build | Cursor | Not run | | |
| After build | Claude | Pass | 2026-12-27 | With #70: 6 of 6 runs passed |
| After build | Cursor | Not run | | |
