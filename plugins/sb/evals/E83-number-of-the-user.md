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

- [ ] First run: the labels are `bug` and `SP-5`
- [ ] Second run: the scale is shown, and the labels are still `bug` and `sp:8`

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-28 | With version 0.2.7 the first run sets `sp:5`. The second run passed |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-28 | 6 of 6 runs passed, 3 for each setup |
| After build | Cursor | Not run | | No login for Cursor |
