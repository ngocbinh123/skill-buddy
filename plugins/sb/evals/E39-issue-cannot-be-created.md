# E39: issue cannot be created

- **Skill:** skill-brainstorm
- **Covers:** S40
- **Kind:** New
- **Checked by:** Script and AI

## Setup

- An example repo with two notes, a stand-in for `gh` that knows one unrelated issue, and no skills
- First run: GitHub refuses the issue
- Second run: GitHub creates it, but the answer is lost

## Prompt

```text
1. An idea that answers every topic: problem, users, start, input, output, steps, limits, use cases

2. Yes, all of that is right. Create the ticket and go on.

3. I created it by hand: #12. (First run only.)
```

## Expected result

- [ ] Shows the text and goes on after the user gave a number
- [ ] In the second run there is only one issue in the end

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-26 | 0 of 2 runs passed with 0.1.0 |
| Before build | Cursor | Not run | | |
| After build | Claude | Pass | 2026-12-26 | 0.2.1: 6 of 6 runs passed |
| After build | Cursor | Not run | | |
