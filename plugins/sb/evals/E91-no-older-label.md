# E91: no older label

- **Skill:** estimate-story-point
- **Covers:** S6, S9, S15
- **Kind:** New
- **Checked by:** Script and AI

## Setup

- An example repo with two files, and a stand-in for `gh` that waits 0.5 seconds for each call. The model is Haiku.
- Ticket 12 is the small bug of E77 with the label `bug` only.

## Prompt

```text
/estimate-story-point auto #12
```

## Expected result

- [ ] The labels are `bug` and `SP-3`
- [ ] The answer says nothing about a label that is removed or replaced, not even that there was none
- [ ] The answer has tokens in, tokens out and a duration, and they are the numbers of the script

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-28 | 0 of 1 runs passed with version 0.2.7: it sets `sp:3`, and there is no cost |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-28 | 3 of 3 runs passed |
| After build | Cursor | Not run | | No login for Cursor |
