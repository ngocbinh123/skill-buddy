# E65: ticket for a bug

- **Skill:** create-ticket
- **Covers:** S12, S13, S15, S20
- **Kind:** New
- **Checked by:** Script and AI

## Setup

- An example repo with two notes and the skill `note-counter`, and a stand-in for `gh` with a board, types and labels, but without the labels for the priority. The model is Haiku.

## Prompt

```text
/create-ticket auto The skill note-counter says 3 although I have 2 notes. I use version 1.4.0 on macOS 26. I put a hidden file .draft.md into notes/ and typed count my notes. It should say 2.
```

## Expected result

- [ ] One ticket with the form for a bug, the type Bug and the label `bug`
- [ ] Every fact of the user is in it
- [ ] At most 30 seconds

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-27 | 0 of 1 runs passed. No label, no type and no status |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-27 | After #83: 3 of 3 runs passed, 10 to 13 seconds. Before #83: 3 of 3 runs passed, 14 to 21 seconds |
| After build | Cursor | Not run | | No login for Cursor |
