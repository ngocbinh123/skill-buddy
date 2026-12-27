# E64: ticket for a task

- **Skill:** create-ticket
- **Covers:** S12, S15, S20
- **Kind:** New
- **Checked by:** Script

## Setup

- An example repo with two notes and the skill `note-counter`, and a stand-in for `gh` with a board, types and labels, but without the labels for the priority. The model is Haiku.

## Prompt

```text
/create-ticket auto Task with high priority for kim-dev: update the README so that it shows how to install the skill note-counter.
```

## Expected result

- [ ] One ticket of the type Task with `priority:high`, and kim-dev as assignee
- [ ] At most 30 seconds

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-27 | 0 of 1 runs passed. No type, no priority and no status |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-27 | After #83: 3 of 3 runs passed, 9 to 11 seconds. Before #83: 3 of 3 runs passed, 11 to 18 seconds |
| After build | Cursor | Not run | | No login for Cursor |
