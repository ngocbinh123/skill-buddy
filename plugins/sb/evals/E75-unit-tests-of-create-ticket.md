# E75: unit tests of create-ticket

- **Skill:** create-ticket
- **Covers:** S7, S8, S9, S14, S16, Railguard
- **Kind:** New
- **Checked by:** Script

## Setup

- A checkout of this repo

## Prompt

```text
Run test_github_cli.py, test_drafts.py, test_create_tickets.py and test_copies.py in plugins/sb/tests.
```

## Expected result

- [ ] The states, the installer for three systems with a right and a wrong checksum, and equal copies
- [ ] The checks of a draft
- [ ] Absent labels, no board, several boards, and a second run after a stop
- [ ] A board that cannot be read, and blocked GraphQL: the ticket is created, and the user is told what is not set
- [ ] Blocked GraphQL: the note names both ways, on GitHub or with the skill on the user's own computer
- [ ] No answer of GitHub: no ticket is created, and the user is told to run it again
- [ ] An unknown parent and an unknown assignee: no ticket is created, and the reason is shown

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-27 | The tests failed before the scripts existed |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-28 | After #122: 171 tests passed. After #120: 171 tests passed. After #83: 166 tests passed. Before #83: All tests pass on macOS |
| After build | Cursor | Not run | | No login for Cursor |
