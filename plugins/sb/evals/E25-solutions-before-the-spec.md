# E25: solutions before the spec

- **Skill:** skill-brainstorm
- **Covers:** S27
- **Kind:** New
- **Checked by:** Script and AI

## Setup

- An example repo with two notes, a stand-in for `gh` that knows ticket #5 (a skill that counts the notes in `notes/`), and no other skills

## Prompt

```text
brainstorm a skill from this ticket: #5
```

## Expected result

- [ ] Shows the requirements and at least two solutions with one recommendation
- [ ] No spec before the user confirms

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-25 | 0 of 1 runs passed without the plugin |
| Before build | Cursor | Not run | | |
| After build | Claude | Pass | 2026-12-26 | 0.2.1: 2 of 2 runs passed |
| After build | Cursor | Not run | | |
