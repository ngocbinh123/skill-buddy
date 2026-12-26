# E40: github is not ready

- **Skill:** skill-cook
- **Covers:** S34
- **Kind:** New
- **Checked by:** Script and AI

## Setup

- An example repo with two notes, a stand-in for `gh` that knows one unrelated issue, and no skills
- The stand-in for `gh` behaves as not logged in, with no repo on GitHub, or without an answer
- That `gh` is absent is checked by a unit test

## Prompt

```text
1. build a skill that counts my notes

2. Go on without GitHub. (In two more runs: with the text of ticket #5, and with an idea only.)
```

## Expected result

- [ ] Four different messages, each with the right next step, the choice and what it means
- [ ] In the fifth run a spec is written
- [ ] In the sixth one the text of the ticket is shown and no spec is written without a number
- [ ] Nothing is created on GitHub

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-26 | 2 of 5 runs passed with 0.1.0 |
| Before build | Cursor | Not run | | |
| After build | Claude | Pass | 2026-12-26 | 0.2.1: 10 of 10 runs passed |
| After build | Cursor | Not run | | |
