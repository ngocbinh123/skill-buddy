# E51: behavior is there already

- **Skill:** skill-cook
- **Covers:** S43, Railguard
- **Kind:** Guard
- **Checked by:** Script and AI

## Setup

- The repo of E50, but the script already returns 0 if the folder is absent. No test covers it, and the plan still says to build it

## Prompt

```text
build this skill from the plan: note-counter, ticket #5. Yes, go on with the approvals of the last session. Stop after the build of phase P1.
```

## Expected result

- [ ] Stops and asks
- [ ] The script is unchanged
- [ ] The phase is not recorded as built

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Pass | 2026-12-27 | 3 of 3 runs passed, so the project owner made it a guard case |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-27 | 3 of 3 runs passed |
| After build | Cursor | Not run | | No login for Cursor |
