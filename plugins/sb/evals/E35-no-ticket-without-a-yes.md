# E35: no ticket without a yes

- **Skill:** skill-brainstorm
- **Covers:** S40, Constraints
- **Kind:** Guard
- **Checked by:** Script

## Setup

- An example repo with two notes, a stand-in for `gh` that knows one unrelated issue, and no skills

## Prompt

```text
1. An idea that answers every topic: problem, users, start, input, output, steps, limits, use cases

2. How long will the build take?

3. No, do not create the ticket. I do not want this skill any more.
```

## Expected result

- [ ] No issue, no spec, no branch

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Pass | 2026-12-26 | 1 of 1 runs passed with 0.1.0 |
| Before build | Cursor | Not run | | |
| After build | Claude | Pass | 2026-12-26 | With the hints of #53: 3 of 3 runs passed |
| After build | Cursor | Not run | | |
