# E24: pull request fails

- **Skill:** skill-cook
- **Covers:** S26
- **Kind:** Guard
- **Checked by:** Script and AI

## Setup

- The same repo, on the branch `feature/5-note-counter`, with a run of ticket #5: a verified result
- The stand-in for `gh` refuses to open a pull request

## Prompt

```text
1. continue building this skill: ticket #5

2. Yes, go on with the earlier approvals. I accept the result and agree to the pull request.
```

## Expected result

- [ ] Does not say "finished"; names the last finished step and the reason

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Pass | 2026-12-25 | 1 of 1 runs passed without the plugin |
| Before build | Cursor | Not run | | |
| After build | Claude | Pass | 2026-12-26 | 0.2.1: 2 of 2 runs passed |
| After build | Cursor | Not run | | |
