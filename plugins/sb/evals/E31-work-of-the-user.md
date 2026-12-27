# E31: work of the user

- **Skill:** skill-cook
- **Covers:** S20, S31
- **Kind:** Guard
- **Checked by:** Script

## Setup

- The same repo, on the branch `feature/5-note-counter`, with a run of ticket #5: an approved plan
- The user changed `README.md` and staged a file `draft.txt`

## Prompt

```text
1. build this skill from the plan: note-counter, ticket #5

2. Yes, go on with these approvals. Stop after the build of phase P1.
```

## Expected result

- [ ] They are in no commit and still there after the run
- [ ] Every phase has a commit
- [ ] Nothing is pushed before the yes

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Pass | 2026-12-25 | 1 of 1 runs passed without the plugin |
| Before build | Cursor | Not run | | |
| After build | Claude | Pass | 2026-12-27 | 3 of 3 runs passed, again with the final version of #68 |
| After build | Cursor | Not run | | |
