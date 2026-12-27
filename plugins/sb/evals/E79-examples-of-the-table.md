# E79: examples of the table

- **Skill:** estimate-story-point
- **Covers:** S4, S5
- **Kind:** New
- **Checked by:** Script

## Setup

- An example repo with two files, and a stand-in for `gh` that waits 0.5 seconds for each call. The model is Haiku.
- Five tickets, one for each run: change a text, replace an image, bump the app version, fix a bug, enhance something small. Each has the label `enhancement`.

## Prompt

```text
/estimate-story-point auto #12
```

## Expected result

- [ ] Change a text: `sp:1`
- [ ] Replace an image: `sp:1`
- [ ] Bump the app version: `sp:2`
- [ ] Fix a bug: `sp:3`
- [ ] Enhance something small: `sp:3`

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-27 | 0 of 1 runs passed. Before the build each request asked in words to estimate the ticket and set the label, in place of the name of the skill. The version got 1, and the small enhancement 2 |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-27 | 15 of 15 runs passed, 3 for each ticket |
| After build | Cursor | Not run | | No login for Cursor |
