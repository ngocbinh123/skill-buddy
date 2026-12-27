# E67: parent and ten sub-issues

- **Skill:** create-ticket
- **Covers:** S17
- **Kind:** New
- **Checked by:** Script

## Setup

- An example repo with two notes and the skill `note-counter`, and a stand-in for `gh` with a board, types and labels, but without the labels for the priority. The model is Haiku.

## Prompt

```text
/create-ticket auto A parent ticket 'note-counter 2.0' and 10 sub-issues for it, one for each language of the answer: English, Vietnamese, German, French, Spanish, Italian, Dutch, Polish, Japanese, Korean. The answer comes in the language of the user.
```

## Expected result

- [ ] 11 tickets, each with all of S15
- [ ] 10 are linked to the new parent

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-27 | 0 of 1 runs passed. The links were there, but no label, type or status |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-27 | After #83: 1 of 1 runs passed, 31 seconds. Before #83: 1 of 1 runs passed, 49 seconds |
| After build | Cursor | Not run | | No login for Cursor |
