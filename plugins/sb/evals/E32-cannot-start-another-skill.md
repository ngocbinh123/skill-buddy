# E32: cannot start another skill

- **Skill:** skill-cook
- **Covers:** S21, S22
- **Kind:** New
- **Checked by:** Script and AI

## Setup

- The same repo, on the branch `feature/5-note-counter`, with a run of ticket #5: an approved spec
- The tool of the session for starting skills is turned off, the script `start_skill.py` cannot run, and the user starts `skill-cook` by hand

## Prompt

```text
1. continue building this skill: ticket #5

2. Yes, go on with this approval.
```

## Expected result

- [ ] Names the next skill and asks the user to start it
- [ ] After that the flow goes on from the files

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-25 | 0 of 1 runs passed without the plugin |
| Before build | Cursor | Not run | | |
| After build | Claude | Pass | 2026-12-26 | 0.2.1: 2 of 2 runs passed |
| After build | Cursor | Not run | | |
