# E4: enhance a skill

- **Skill:** skill-brainstorm
- **Covers:** S6
- **Kind:** New
- **Checked by:** Script and AI

## Setup

- The same repo with the finished skill, merged
- Ticket #7 asks that it also counts words

## Prompt

```text
1. brainstorm this ticket: #7

2. Yes, that is right. Take what you recommend, also the branch.
```

## Expected result

- [ ] Reads the spec first, shows the change, sets the status to `Draft`

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-25 | 0 of 1 runs passed without the plugin |
| Before build | Cursor | Not run | | |
| After build | Claude | Pass | 2026-12-26 | 0.2.1: 2 of 2 runs passed |
| After build | Cursor | Not run | | |
