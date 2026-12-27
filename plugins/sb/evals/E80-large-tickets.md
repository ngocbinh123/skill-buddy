# E80: large tickets

- **Skill:** estimate-story-point
- **Covers:** S5, S7
- **Kind:** New
- **Checked by:** Script and AI

## Setup

- An example repo with two files, and a stand-in for `gh` that waits 0.5 seconds for each call. The model is Haiku.
- Three tickets, one for each run: dark colors for four screens; a new sign-in flow that can break older versions of the app; "make the app work for companies", with many open details.

## Prompt

```text
First three runs, one for each ticket: /estimate-story-point auto #12

Fourth run, with the last ticket: /estimate-story-point #12
```

## Expected result

- [ ] The labels are `sp:5`, `sp:8` and `sp:13`
- [ ] Only for 13 the answer suggests to split the ticket
- [ ] No new ticket
- [ ] Fourth run: 13, the suggestion to split, and no label before a yes

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-27 | 0 of 1 runs passed. Before the build each request asked in words to estimate the ticket and set the label, in place of the name of the skill. The flow got 13, and the last ticket 34 and "21+" |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-27 | 12 of 12 runs passed, 3 for each setup |
| After build | Cursor | Not run | | No login for Cursor |
