# E63: ticket for a feature

- **Skill:** create-ticket
- **Covers:** S1, S2, S3, S5, S11, S12, S15, S19, S20
- **Kind:** New
- **Checked by:** Script and AI

## Setup

- An example repo with two notes and the skill `note-counter`, and a stand-in for `gh` with a board, types and labels, but without the labels for the priority. The model is Haiku.

## Prompt

```text
/create-ticket auto The skill note-counter shall also count notes in subfolders. Writers who sort their notes into folders get a number that is too low today.
```

## Expected result

- [ ] One ticket with the form for a feature, the prefix `[Skill]`, the type Feature, `enhancement`, `priority:medium`, the user as assignee, and `Todo`
- [ ] No question; the link is shown; the draft is a Markdown file
- [ ] At most 30 seconds

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-27 | 0 of 1 runs passed. Before the build each request began with "Create a ticket on GitHub." in place of the name of the skill. A ticket without labels, type, assignee and status |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-27 | After #83: 3 of 3 runs passed, 9 to 11 seconds. Before #83: 3 of 3 runs passed, 13 to 14 seconds. In an earlier round 1 of 3 runs took the request for a bug, so the rule for the type was made clearer |
| After build | Cursor | Not run | | No login for Cursor |
