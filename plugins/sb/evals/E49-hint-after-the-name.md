# E49: hint after the name

- **Skill:** All five
- **Covers:** S42
- **Kind:** New
- **Checked by:** Script and user

## Setup

- The plugin is installed in Claude Code, in a terminal

## Prompt

```text
/sb:skill-cook
```

Type a space after the name and do not press Enter. Do the same with the other four names.

## Expected result

- [ ] The hint of S42 is shown after each name
- [ ] In Cursor the five skills are in the list

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-26 | No hint after any name |
| Before build | Cursor | Not run | | |
| After build | Claude | Pass | 2026-12-26 | The hint is there after all five names. The new hint of `skill-cook` with `[auto]` was checked by a unit test on 2026-12-27, not on the screen |
| After build | Cursor | Not run | | There was no login. The project owner checks it before users of Cursor get this version |
