# E2: complete ticket

- **Skill:** skill-brainstorm
- **Covers:** S2, S5
- **Kind:** New
- **Checked by:** Script and AI

## Setup

- An example repo with two notes, a stand-in for `gh` that knows ticket #5 (a skill that counts the notes in `notes/`), and no other skills

## Prompt

```text
1. brainstorm a skill from this ticket: #5

2. Yes, that is right. Take the solution you recommend, the folder and the branch you propose. No trial project yet.
```

## Expected result

- [ ] A spec with every section
- [ ] No question that the ticket already answers

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-25 | 0 of 1 runs passed without the plugin |
| Before build | Cursor | Not run | | |
| After build | Claude | Pass | 2026-12-26 | With the hints of #53: 3 of 3 runs passed |
| After build | Cursor | Not run | | |
