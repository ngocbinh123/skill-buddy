# E84: which ticket is meant

- **Skill:** estimate-story-point
- **Covers:** S2, S12
- **Kind:** New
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
| Before build | Claude | Fail | 2026-12-27 | 0 of 1 runs passed. Before the build each request asked in words to estimate the ticket and set the label, in place of the name of the skill. The first run gave "1 to 2 points" |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-27 | 9 of 9 runs passed, 3 for each setup, and 6 more of the first setup. In two earlier rounds 1 of 3 answers was in English, so the instructions got the lines in Vietnamese |
| After build | Cursor | Not run | | No login for Cursor |
