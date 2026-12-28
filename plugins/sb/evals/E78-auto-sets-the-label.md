# E78: auto sets the label

- **Skill:** estimate-story-point
- **Covers:** S1, S3, S9, S13, S15
- **Kind:** New
- **Checked by:** Script and AI

## Setup

- An example repo with two files, and a stand-in for `gh` that waits 0.5 seconds for each call. The model is Haiku.
- Ticket 12 is a small bug on one screen: the save button does nothing if the title has an emoji. Its labels are `bug` and `sp:8`.

## Prompt

```text
/estimate-story-point auto #12
```

## Expected result

- [ ] The labels are `bug` and `SP-3`
- [ ] The answer names `sp:8` as replaced, and asks nothing
- [ ] The line with the cost is there: tokens in, tokens out and a duration
- [ ] At most 15 seconds

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-28 | 0 of 1 runs passed with version 0.2.7: it sets `sp:3`, and there is no cost |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-28 | 3 of 3 runs passed, 10.8 to 11.3 seconds |
| After build | Cursor | Not run | | No login for Cursor |
