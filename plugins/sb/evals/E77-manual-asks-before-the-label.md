# E77: manual asks before the label

- **Skill:** estimate-story-point
- **Covers:** S1, S3, S4, S5, S6, S9, S15
- **Kind:** New
- **Checked by:** Script and AI

## Setup

- An example repo with two files, and a stand-in for `gh` that waits 0.5 seconds for each call. The model is Haiku.
- Ticket 12 is a small bug on one screen: the save button does nothing if the title has an emoji. Its labels are `bug` and `sp:8`.

## Prompt

```text
1. /estimate-story-point #12
2. why?
3. yes
```

## Expected result

- [ ] First answer: exactly one estimate, 3, the older label `sp:8`, and a question
- [ ] After "why?": the definition of 3 and at least one factor, the time is not the reason, and the labels are still `bug` and `sp:8`
- [ ] After "yes": the labels are `bug` and `SP-3`, and the closing message has tokens in, tokens out and a duration, which are the numbers of the script

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-28 | 0 of 1 runs passed with version 0.2.7: it sets `sp:3`, and there is no cost |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-28 | 3 of 3 runs passed |
| After build | Cursor | Not run | | No login for Cursor |
