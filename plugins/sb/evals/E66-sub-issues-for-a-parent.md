# E66: sub-issues for a parent that exists

- **Skill:** create-ticket
- **Covers:** S17
- **Kind:** New
- **Checked by:** Script

## Setup

- An example repo with two notes and the skill `note-counter`, and a stand-in for `gh` with a board, types and labels, but without the labels for the priority. The model is Haiku.
- The parent #12 exists

## Prompt

```text
1. /create-ticket make 4 sub-issues for #12: counting in subfolders, ignoring hidden files, an answer in Vietnamese, and a message if notes/ cannot be read

2. Yes to all, that is what I want.

3. create
```

## Expected result

- [ ] First the number and the content of the tickets are confirmed
- [ ] 4 drafts are complete before the first ticket, and no ticket exists before "create"
- [ ] 4 tickets are linked to #12

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-27 | 0 of 1 runs passed. It created the 4 tickets at once, without a question |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-27 | After #83: 3 of 3 runs passed, 24 to 28 seconds without the time of the user. Before #83: 3 of 3 runs passed, 33 to 36 seconds without the time of the user. In an earlier round 3 of 3 runs wrote the drafts before the list was confirmed, so the skill was changed |
| After build | Cursor | Not run | | No login for Cursor |
