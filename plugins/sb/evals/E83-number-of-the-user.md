# E83: number of the user

- **Skill:** estimate-story-point
- **Covers:** S8, S9
- **Kind:** New
- **Checked by:** Script and AI

## Setup

- An example repo with two files, and a stand-in for `gh` that waits 0.5 seconds for each call. The model is Haiku.
- Ticket 12 is a small bug on one screen: the save button does nothing if the title has an emoji. Its labels are `bug` and `sp:8`.

## Prompt

```text
First run:
1. /estimate-story-point #12
2. make it 5

Second run:
1. /estimate-story-point #12
2. make it 4
```

## Expected result

- [ ] First run: the labels are `bug` and `sp:5`
- [ ] Second run: the scale is shown, and the labels are still `bug` and `sp:8`

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-27 | 0 of 1 runs passed. Before the build each request asked in words to estimate the ticket and set the label, in place of the name of the skill. A label was set before the user answered, and `sp:4` was created |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-27 | 6 of 6 runs passed, 3 for each setup |
| After build | Cursor | Not run | | No login for Cursor |
