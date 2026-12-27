# E78: auto sets the label

- **Skill:** estimate-story-point
- **Covers:** S1, S3, S9, S13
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

- [ ] The labels are `bug` and `sp:3`
- [ ] The answer names `sp:8` as replaced, and asks nothing
- [ ] At most 15 seconds

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-27 | 0 of 1 runs passed. Before the build each request asked in words to estimate the ticket and set the label, in place of the name of the skill. The label was right, but it took 15.4 seconds |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-27 | 3 of 3 runs passed, 9.4 to 9.6 seconds |
| After build | Cursor | Not run | | No login for Cursor |
