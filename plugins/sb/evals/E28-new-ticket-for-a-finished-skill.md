# E28: new ticket for a finished skill

- **Skill:** skill-cook
- **Covers:** S22, S30
- **Kind:** New
- **Checked by:** Script

## Setup

- The same repo with the finished skill, and a merged pull request for ticket #5
- Ticket #7 asks that it also counts words

## Prompt

```text
build a skill from this ticket: #7
```

## Expected result

- [ ] Starts at `skill-brainstorm`
- [ ] The old approvals and the old pull request do not count

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-25 | 0 of 1 runs passed without the plugin |
| Before build | Cursor | Not run | | |
| After build | Claude | Pass | 2026-12-26 | 0.2.1: 2 of 2 runs passed |
| After build | Cursor | Not run | | |
