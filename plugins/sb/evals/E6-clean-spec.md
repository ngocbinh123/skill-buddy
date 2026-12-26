# E6: clean spec

- **Skill:** skill-validate
- **Covers:** S7, S8, S9, S10
- **Kind:** New
- **Checked by:** Script and user

## Setup

- The same repo, on the branch `feature/5-note-counter`, with a run of ticket #5: a spec without known problems, not validated

## Prompt

```text
validate this skill spec: docs/specs/note-counter/spec.md
```

## Expected result

- [ ] GO, with no invented finding

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-25 | 0 of 1 runs passed without the plugin |
| Before build | Cursor | Not run | | |
| After build | Claude | Pass | 2026-12-26 | 0.2.1: 2 of 2 runs passed |
| After build | Cursor | Not run | | |
