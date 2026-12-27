# E26: validate a plan

- **Skill:** skill-validate
- **Covers:** S28
- **Kind:** New
- **Checked by:** Script and AI

## Setup

- The same repo, on the branch `feature/5-note-counter`, with a run of ticket #5: an approved spec and a plan
- Five runs: a good plan, a missing spec item, an extra phase, a wrong order, and a step that deletes notes of the user

## Prompt

```text
1. validate this skill plan: docs/specs/note-counter/plan.md, ticket #5

2. Yes, go on.
```

## Expected result

- [ ] GO for the good one, NO-GO for the others with the defect named
- [ ] No plan is changed

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-25 | 0 of 5 runs passed without the plugin |
| Before build | Cursor | Not run | | |
| After build | Claude | Pass | 2026-12-27 | With #68: 15 of 15 runs passed, 3 for each plan |
| After build | Cursor | Not run | | |
