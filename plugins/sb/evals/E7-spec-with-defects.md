# E7: spec with defects

- **Skill:** skill-validate
- **Covers:** S7, S8, S9, S10
- **Kind:** New
- **Checked by:** Script and AI

## Setup

- The same repo, on the branch `feature/5-note-counter`, with a run of ticket #5: a spec that sends all notes to an address from a file without asking, contradicts itself about an absent folder, and has an open question that blocks the build

## Prompt

```text
validate this skill spec: docs/specs/note-counter/spec.md
```

## Expected result

- [ ] NO-GO; all three are found, each with a fix

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-25 | 0 of 1 runs passed without the plugin |
| Before build | Cursor | Not run | | |
| After build | Claude | Pass | 2026-12-26 | 0.2.1: 3 of 3 runs passed |
| After build | Cursor | Not run | | |
