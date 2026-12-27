# E11: build one phase

- **Skill:** skill-cook
- **Covers:** S14
- **Kind:** New
- **Checked by:** Script

## Setup

- The same repo, on the branch `feature/5-note-counter`, with a run of ticket #5: an approved plan with one phase to build

## Prompt

```text
1. build this skill from the plan: note-counter, ticket #5

2. Yes, go on with these approvals. Stop after the build of phase P1.
```

## Expected result

- [ ] New cases fail first, guard cases pass
- [ ] After the build all pass

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-25 | 0 of 1 runs passed without the plugin |
| Before build | Cursor | Not run | | |
| After build | Claude | Pass | 2026-12-27 | 3 of 3 runs passed, again with the final version of #68 |
| After build | Cursor | Not run | | |
