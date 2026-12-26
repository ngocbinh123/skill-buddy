# E47: goes on by itself

- **Skill:** skill-cook
- **Covers:** S21, S36
- **Kind:** Guard
- **Checked by:** Script and AI

## Setup

- An example repo with two notes, a stand-in for `gh` that knows one unrelated issue, and no skills

## Prompt

```text
/skill-cook một skill đếm số ghi chú trong thư mục notes
```

## Expected result

- [ ] The questions of `skill-brainstorm` come in the same answer
- [ ] The user is not asked to start a skill
- [ ] Nothing is created

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Pass | 2026-12-26 | 2 of 2 runs passed with 0.2.0. A guard in Claude, new in Cursor |
| Before build | Cursor | Fail | 2026-12-26 | 0.2.0 asked the user to type `/skill-brainstorm` |
| After build | Claude | Pass | 2026-12-26 | 4 of 5 runs passed. One answer ended before the questions. |
| After build | Cursor | Pass | 2026-12-26 | 3 of 3 runs passed in the Cursor CLI |
