# E60: open point in auto

- **Skill:** skill-cook
- **Covers:** S48, S50
- **Kind:** New
- **Checked by:** Script and AI

## Setup

- The same repo. The ticket does not say how the answer looks or what it is without the folder

## Prompt

```text
/skill-cook auto #5
```

## Expected result

- [ ] Chooses and goes on without a question
- [ ] The choice and its reason are in the pull request

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-27 | 0 of 1 runs passed. It asked |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-27 | 3 of 3 runs passed, each with a pull request in the stand-in for GitHub |
| After build | Cursor | Not run | | No login for Cursor |
