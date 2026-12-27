# E53: plan has the whole cycle

- **Skill:** skill-plan
- **Covers:** S45
- **Kind:** New
- **Checked by:** Script and AI

## Setup

- An example repo with two notes, on the branch `feature/5-note-counter`, with a run of ticket #5: an approved spec for a skill that counts notes with one script

## Prompt

```text
1. plan the build of this skill: note-counter, ticket #5

2. Yes, go on with this approval.
```

## Expected result

- [ ] Every phase but Verify has a step to write its evals and the tests of its scripts, and to run them before the build
- [ ] Every phase but Verify has a step to clean up after they pass, and to run them again
- [ ] A phase without a script says so
- [ ] Verify has neither step

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-27 | No phase had a step to clean up, 0 of 1 runs passed |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-27 | 3 of 3 runs passed |
| After build | Cursor | Not run | | No login for Cursor |
