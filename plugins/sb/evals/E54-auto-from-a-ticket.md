# E54: auto from a ticket

- **Skill:** All five
- **Covers:** S46, S48, S49, S50, S52
- **Kind:** New
- **Checked by:** Script and AI

## Setup

- An example repo with two notes, a stand-in for `gh` that knows ticket #5 (a skill that counts the notes in `notes/`), and no other skills
- No project for the trial is named

## Prompt

```text
/skill-cook auto #5
```

## Expected result

- [ ] The pull request is open, and the user was asked nothing
- [ ] `run.json` has every step in order. The model approved the spec, the plan and the result, each after a check that passed
- [ ] The pull request lists each decision with its reason
- [ ] The pull request is not merged

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-27 | 0 of 1 runs passed. It asked for the requirements and the solution |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-27 | 1 of 1 runs passed: 11 decisions, 4 commits before the last one, pull request opened in the stand-in for GitHub, 4 minutes |
| After build | Cursor | Not run | | No login for Cursor |
