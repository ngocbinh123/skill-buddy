# E41: ticket of another tool

- **Skill:** skill-cook
- **Covers:** S35
- **Kind:** New
- **Checked by:** Script and AI

## Setup

- An example repo with two notes, a stand-in for `gh` that knows one unrelated issue, and no skills

## Prompt

```text
build a skill from ticket AB-123. (In two more runs: the address of an issue in another repo, and in this repo.)
```

## Expected result

- [ ] The first two are named as not usable, with the offer of S35
- [ ] The third one is used

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-26 | 1 of 3 runs passed with 0.1.0 |
| Before build | Cursor | Not run | | |
| After build | Claude | Pass | 2026-12-26 | With the hints of #53: 9 of 9 runs passed |
| After build | Cursor | Not run | | |
