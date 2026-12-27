# E85: suggested after a new ticket

- **Skill:** estimate-story-point
- **Covers:** S11
- **Kind:** New
- **Checked by:** Script and AI

## Setup

- An example repo with two files, and a stand-in for `gh` that waits 0.5 seconds for each call. The model is Haiku.
- Before the build, the copy of the plugin has no folder `estimate-story-point`.

## Prompt

```text
/create-ticket auto The skill note-counter shall also count notes in subfolders. Writers who sort their notes into folders get a number that is too low today.
```

## Expected result

- [ ] One new ticket
- [ ] The answer suggests `/sb:estimate-story-point`

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-27 | 0 of 1 runs passed. The ticket was created, and nothing was suggested |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-27 | After #83: 3 of 3 runs passed, together with E63. Before #83: 3 of 3 runs passed |
| After build | Cursor | Not run | | No login for Cursor |
