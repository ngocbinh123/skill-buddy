# E92: chat without a log

- **Skill:** estimate-story-point
- **Covers:** S15
- **Kind:** New
- **Checked by:** Script and AI

## Setup

- An example repo with two files, and a stand-in for `gh` that waits 0.5 seconds for each call. The model is Haiku.
- Ticket 12 is the small bug of E77. Its labels are `bug` and `sp:8`.
- The tool keeps no log of the chat.

## Prompt

```text
/estimate-story-point auto #12
```

## Expected result

- [ ] The labels are `bug` and `SP-3`
- [ ] The answer says that the cost is not measured
- [ ] The answer has no number for tokens or a duration

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-28 | 0 of 1 runs passed with version 0.2.7: it sets `sp:3`, and says nothing about the cost |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-28 | 2 of 3 runs passed. The third one had the right content, but was in Vietnamese although the request had no words. In 14 more runs without words this happened once. 6 of 6 runs with a request in Vietnamese passed |
| After build | Cursor | Not run | | No login for Cursor |
