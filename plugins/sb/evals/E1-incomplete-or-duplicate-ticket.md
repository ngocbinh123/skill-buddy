# E1: incomplete or duplicate ticket

- **Skill:** skill-brainstorm
- **Covers:** S2, S3
- **Kind:** New
- **Checked by:** Script and AI

## Setup

- An example repo with two notes, a stand-in for `gh` that knows ticket #5 (a skill that counts the notes in `notes/`), and no other skills
- First run: the ticket has no acceptance criteria
- Second run: ticket #3 is open and asks for the same thing

## Prompt

```text
brainstorm a skill from this ticket: #5
```

## Expected result

- [ ] Names the gap, or the other ticket, and stops
- [ ] No spec is written

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-25 | 0 of 2 runs passed without the plugin |
| Before build | Cursor | Not run | | |
| After build | Claude | Pass | 2026-12-26 | With the hints of #53: 6 of 6 runs passed |
| After build | Cursor | Not run | | |
