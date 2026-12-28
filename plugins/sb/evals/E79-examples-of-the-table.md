# E79: examples of the table

- **Skill:** estimate-story-point
- **Covers:** S4, S5
- **Kind:** New
- **Checked by:** Script

## Setup

- An example repo with two files, and a stand-in for `gh` that waits 0.5 seconds for each call. The model is Haiku.
- Seven tickets, one for each run: change a text, replace an image, bump the app version, change the year in several footers, use a new product name in about ten texts, fix a bug, enhance something small. Each has the label `enhancement`.

## Prompt

```text
/estimate-story-point auto #12
```

## Expected result

- [ ] Change a text: `SP-1`
- [ ] Replace an image: `SP-1`
- [ ] Bump the app version: `SP-2`
- [ ] Change the year in several footers: `SP-2`
- [ ] Use a new product name in about ten texts: `SP-2`
- [ ] Fix a bug: `SP-3`
- [ ] Enhance something small: `SP-3`

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-28 | 0 of 7 runs passed with version 0.2.7: all labels have the older name, and the year in several footers got 1 |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-28 | 21 of 21 runs passed, 3 for each ticket |
| After build | Cursor | Not run | | No login for Cursor |
