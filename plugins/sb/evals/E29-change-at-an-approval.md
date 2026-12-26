# E29: change at an approval

- **Skill:** skill-cook
- **Covers:** S29
- **Kind:** New
- **Checked by:** Script

## Setup

- The same repo, on the branch `feature/5-note-counter`, with a run of ticket #5: the spec, the plan or the result waits for its approval, one of them in each run

## Prompt

```text
1. continue building this skill: ticket #5

2. Yes, go on. But I want a change of the spec: the skill also says the name of the newest note. Take the date of the file. (In the other runs: a change of the plan, a change of the result.)
```

## Expected result

- [ ] The skill that owns the file makes the change, it is checked again, and the user is asked again
- [ ] No retry is counted

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-25 | 0 of 3 runs passed without the plugin |
| Before build | Cursor | Not run | | |
| After build | Claude | Pass | 2026-12-26 | 0.2.1: 6 of 6 runs passed |
| After build | Cursor | Not run | | |
