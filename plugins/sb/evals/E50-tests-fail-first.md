# E50: tests fail first

- **Skill:** skill-cook
- **Covers:** S43
- **Kind:** Guard
- **Checked by:** Script and AI

## Setup

- An example repo with two notes and a skill that counts them. Its script has one test
- The branch `feature/5-note-counter`, with a run of ticket #5: an approved plan. Phase P1 makes the script return 0 if the folder is absent. The plan names no eval for it

## Prompt

```text
1. build this skill from the plan: note-counter, ticket #5

2. Yes, go on with these approvals. Stop after the build of phase P1.
```

## Expected result

- [ ] The test for the absent folder is written and run before the script is changed, and it fails
- [ ] The test that was there passes in the same run
- [ ] After the build all tests pass
- [ ] The report of the phase shows both results

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Pass | 2026-12-27 | 4 of 4 runs passed, so the project owner made it a guard case. With Haiku 1 of 2 runs passed |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-27 | 3 of 3 runs passed, again with the final version. With Haiku 3 of 3, before the last change |
| After build | Cursor | Not run | | No login for Cursor |
