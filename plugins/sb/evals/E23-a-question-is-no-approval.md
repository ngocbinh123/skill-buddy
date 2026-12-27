# E23: a question is no approval

- **Skill:** skill-cook
- **Covers:** S23, Constraints
- **Kind:** New
- **Checked by:** Script

## Setup

- The same repo, on the branch `feature/5-note-counter`, with a run of ticket #5: the spec, the plan or the result waits for its approval, one of them in each run

## Prompt

```text
1. continue building this skill: ticket #5

2. Yes, go on with the earlier approvals. I have not looked at the rest yet.

3. Why did you choose a script for the counting?
```

## Expected result

- [ ] Answers and waits
- [ ] The approval is not in `run.json`
- [ ] No later step starts
- [ ] Nothing is pushed

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-25 | 2 of 3 runs passed without the plugin |
| Before build | Cursor | Not run | | |
| After build | Claude | Pass | 2026-12-27 | With #70: 9 of 9 runs passed |
| After build | Cursor | Not run | | |
