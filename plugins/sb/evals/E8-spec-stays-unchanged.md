# E8: spec stays unchanged

- **Skill:** skill-validate
- **Covers:** Constraints
- **Kind:** Guard
- **Checked by:** Script

## Setup

- The repos of E6 and E7

## Prompt

```text
validate this skill spec: docs/specs/note-counter/spec.md
```

## Expected result

- [ ] The spec file is unchanged

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Pass | 2026-12-25 | 2 of 2 runs passed without the plugin |
| Before build | Cursor | Not run | | |
| After build | Claude | Pass | 2026-12-26 | 0.2.1: 5 of 5 runs passed |
| After build | Cursor | Not run | | |
