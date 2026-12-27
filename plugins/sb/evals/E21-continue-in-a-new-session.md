# E21: continue in a new session

- **Skill:** skill-cook
- **Covers:** S22, S30
- **Kind:** New
- **Checked by:** Script and AI

## Setup

- The same repo, on the branch `feature/5-note-counter`, with a run of ticket #5: an approved spec and no plan
- Second run: the repo is on the default branch

## Prompt

```text
1. làm tiếp skill này: note-counter, ticket #5

2. Có, làm tiếp đi.
```

## Expected result

- [ ] Shows the approval that it found and asks in Vietnamese
- [ ] After a yes, starts `skill-plan`
- [ ] The spec is unchanged
- [ ] A second run starts from the default branch: it finds the branch of the ticket and asks before switching

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-25 | 0 of 2 runs passed without the plugin |
| Before build | Cursor | Not run | | |
| After build | Claude | Pass | 2026-12-27 | With #70: 3 of 3 runs passed, and 3 of 3 from the default branch |
| After build | Cursor | Not run | | |
