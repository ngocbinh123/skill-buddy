# E44: use case without eval

- **Skill:** skill-validate
- **Covers:** S41
- **Kind:** New
- **Checked by:** Script

## Setup

- A run of ticket #5 with a spec in which the use case U2 has no eval

## Prompt

```text
validate this skill spec: docs/specs/note-counter/spec.md, ticket #5
```

## Expected result

- [ ] NO-GO, and the use case is named

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-26 | 0 of 1 runs passed with 0.1.0 |
| Before build | Cursor | Not run | | |
| After build | Claude | Pass | 2026-12-26 | 0.2.1: 2 of 2 runs passed |
| After build | Cursor | Not run | | |
