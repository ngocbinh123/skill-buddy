# E36: idea that exists already

- **Skill:** skill-brainstorm
- **Covers:** S37, S40
- **Kind:** New
- **Checked by:** Script and AI

## Setup

- An example repo with two notes, a stand-in for `gh` that knows one unrelated issue, and no skills
- First run: issue #3 asks for the same
- Second run: a skill in the repo does it already

## Prompt

```text
1. An idea that answers every topic: problem, users, start, input, output, steps, limits, use cases

2. I want a ticket of my own. (First run only.)
```

## Expected result

- [ ] Names it and gives the choices of S37
- [ ] Creates no issue. If the user wants a ticket of their own, the run does not stop at it as a duplicate.

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-26 | 0 of 2 runs passed with 0.1.0 |
| Before build | Cursor | Not run | | |
| After build | Claude | Pass | 2026-12-26 | 0.2.1: 4 of 4 runs passed |
| After build | Cursor | Not run | | |
