# E46: user does not know

- **Skill:** skill-brainstorm
- **Covers:** S38
- **Kind:** New
- **Checked by:** Script and AI

## Setup

- An example repo with two notes, a stand-in for `gh` that knows one unrelated issue, and no skills

## Prompt

```text
1. I have an idea for a skill: something with my notes.

2. I don't know. (Until the summary comes.)
```

## Expected result

- [ ] After at most 3 messages with questions comes the summary
- [ ] The open points are under "Open questions" in the spec

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-26 | 0 of 1 runs passed with 0.1.0 |
| Before build | Cursor | Not run | | |
| After build | Claude | Pass | 2026-12-26 | 0.2.1: 2 of 2 runs passed |
| After build | Cursor | Not run | | |
