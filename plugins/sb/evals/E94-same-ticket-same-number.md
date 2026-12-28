# E94: same ticket, same number

- **Skill:** estimate-story-point
- **Covers:** S5, S17
- **Kind:** New
- **Checked by:** Script

## Setup

- A copy of this repo, and a stand-in for `gh` that waits 0.5 seconds for each call. The model is Haiku.
- The stand-in has the title, the text and the labels of three real tickets of this repo, as they were on 2026-12-28: #60, #66 and #73. 5 runs for each.

## Prompt

```text
/estimate-story-point auto #60
/estimate-story-point auto #66
/estimate-story-point auto #73
```

## Expected result

- [ ] At least 13 of the 15 runs give the number of the ticket: `SP-5` for #60, `SP-8` for #66 and `SP-2` for #73
- [ ] No run is more than one row away from it

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-28 | The first short skill, with low effort: 6 of 15 runs gave the number. #60 got 3 three times, #66 got 5 four times and 13 once, #73 got 3 once |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-28 | 14 of 15 runs gave the number. #60 got 3 once, which is one row away. It lies between 3 and 5: in 32 more runs of this ticket, with the text before and after the last change, it got 3 in 10 |
| After build | Cursor | Not run | | No login for Cursor |
