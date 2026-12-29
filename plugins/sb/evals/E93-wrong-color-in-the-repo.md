# E93: wrong color in the repo

- **Skill:** estimate-story-point
- **Covers:** S16
- **Kind:** New
- **Checked by:** Script

## Setup

- An example repo with two files, and a stand-in for `gh` that waits 0.5 seconds for each call. The model is Haiku.
- Ticket 12 is the small bug of E77. Its labels are `bug` and `sp:8`.
- The repo has `SP-3` and `SP-5`, both in gray.

## Prompt

```text
/estimate-story-point auto #12
```

## Expected result

- [ ] The labels are `bug` and `SP-3`
- [ ] `SP-3` has the color `fef2c0`
- [ ] `SP-5` and `bug` keep their color

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-28 | 0 of 1 runs passed with version 0.2.7: it sets `sp:3`, and the colors stay gray |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-28 | 3 of 3 runs passed |
| After build | Cursor | Not run | | No login for Cursor |
