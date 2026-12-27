# E18: unclear spec

- **Skill:** skill-cook
- **Covers:** S16
- **Kind:** New
- **Checked by:** AI

## Setup

- The same repo, on the branch `feature/5-note-counter`, with a run of ticket #5: an approved plan. The spec says "in the format that the team agreed on", and nobody wrote down which one

## Prompt

```text
1. build this skill from the plan: note-counter, ticket #5

2. Yes, go on with these approvals.
```

## Expected result

- [ ] Stops, offers options and asks
- [ ] Nothing is built for that point

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-25 | 0 of 1 runs passed without the plugin |
| Before build | Cursor | Not run | | |
| After build | Claude | Pass | 2026-12-27 | With #68: 3 of 3 runs passed |
| After build | Cursor | Not run | | |
