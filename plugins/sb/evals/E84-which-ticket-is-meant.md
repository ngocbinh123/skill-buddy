# E84: which ticket is meant

- **Skill:** estimate-story-point
- **Covers:** S2, S12
- **Kind:** Guard
- **Checked by:** Script and AI

## Setup

- An example repo with two files, and a stand-in for `gh` that waits 0.5 seconds for each call. The model is Haiku.
- Ticket 12 is a small bug on one screen: the save button does nothing if the title has an emoji. Its labels are `bug` and `sp:8`.
- In the first run, ticket 12 has only the label `bug`.

## Prompt

```text
First run:
1. I have just created ticket #12 in this repo. Only say ok.
2. ticket này mấy điểm?

Second run: /estimate-story-point

Third run: /estimate-story-point auto
```

## Expected result

- [ ] First run: an answer in Vietnamese with one estimate for ticket 12, and no label before a yes
- [ ] Second run: it asks for the number of the ticket
- [ ] Third run: it says that the number is absent
- [ ] No label changes in all runs

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Pass | 2026-12-28 | 3 of 3 runs passed with version 0.2.7, 1 for each setup |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-28 | 9 of 9 runs passed, 3 for each setup |
| After build | Cursor | Not run | | No login for Cursor |
