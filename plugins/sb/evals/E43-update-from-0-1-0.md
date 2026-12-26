# E43: update from 0 1 0

- **Skill:** All five
- **Covers:** S33, S41
- **Kind:** New
- **Checked by:** Script

## Setup

- An empty `CLAUDE_CONFIG_DIR` and a local copy of this repo with local tags
- `skill-builder` 0.1.0 is installed
- The runs of 0.1.0 and the file with rules are checked by unit tests and by reading

## Prompt

```text
1. claude plugin marketplace update skill-buddy

2. /skill-cook (in a new session)
```

## Expected result

- [ ] `sb` is installed and `skill-builder` is gone
- [ ] After the yes of S30 the first run goes on at the plan, the second one at the approval of the result, the third one at the verification
- [ ] The rule is followed, and its file is unchanged

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-26 | 0.1.0 has no new name to change to |
| Before build | Cursor | Not run | | |
| After build | Claude | Pass | 2026-12-26 | `sb` 0.2.0 took the place of `skill-builder` in the next session |
| After build | Cursor | Not run | | |
| After build | Claude | Pass | 2026-12-26 | The update from 0.2.0 to 0.2.1 works too, with a local copy and local tags |
