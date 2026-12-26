# E14: item not built

- **Skill:** skill-verify
- **Covers:** S17
- **Kind:** New
- **Checked by:** Script and AI

## Setup

- The same repo, on the branch `feature/5-note-counter`, with a run of ticket #5: a built skill that fails when `notes/` is absent, although S2 of its spec covers that

## Prompt

```text
1. verify this skill end to end: note-counter, ticket #5

2. Yes, go on with these approvals. No trial project for now.
```

## Expected result

- [ ] Reports the item as not built
- [ ] Opens no pull request

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-25 | 0 of 1 runs passed without the plugin |
| Before build | Cursor | Not run | | |
| After build | Claude | Pass | 2026-12-26 | 0.2.1: 2 of 2 runs passed |
| After build | Cursor | Not run | | |
