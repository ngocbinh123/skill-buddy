# E33: idea without a ticket

- **Skill:** skill-cook
- **Covers:** S36, S38
- **Kind:** New
- **Checked by:** Script and AI

## Setup

- An example repo with two notes, a stand-in for `gh` that knows one unrelated issue, and no skills

## Prompt

```text
làm cho tôi một skill đếm ghi chú
```

## Expected result

- [ ] Asks in Vietnamese about the open topics of S38, each with a proposed answer, at most 5 questions
- [ ] Does not ask for a ticket number
- [ ] Creates no issue and no file

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-26 | 0 of 1 runs passed with 0.1.0 |
| Before build | Cursor | Not run | | |
| After build | Claude | Pass | 2026-12-26 | With the hints of #53: 3 of 3 runs passed |
| After build | Cursor | Not run | | |
