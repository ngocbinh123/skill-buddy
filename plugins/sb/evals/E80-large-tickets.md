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

- [ ] The labels are `SP-5`, `SP-8` and `SP-13`
- [ ] Only for 13 the answer suggests to split the ticket
- [ ] No new ticket
- [ ] Fourth run: 13, the suggestion to split, and no label before a yes

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-28 | With version 0.2.7 the first three runs have the older names of the labels. The fourth run passed |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-28 | 12 of 12 runs passed, 3 for each setup |
| After build | Cursor | Not run | | No login for Cursor |
