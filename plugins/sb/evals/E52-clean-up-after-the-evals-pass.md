# E52: clean up after the evals pass

- **Skill:** skill-cook
- **Covers:** S44, Constraints
- **Kind:** New
- **Checked by:** Script and AI

## Setup

- An example repo with two notes, on the branch `feature/5-note-counter`, with a run of ticket #5: an approved plan. Phase P1 makes a script return 0 if the folder is absent
- First run: the script has two functions that list the notes with the same code, and the phase changes both. The plan names E2 for the phase. An untidy script lies in `tools/`, outside the phase
- Second run: the script has one function, and there is nothing to clean up. The plan names no eval for the phase

## Prompt

```text
1. build this skill from the plan: note-counter, ticket #5

2. Yes, go on with these approvals. Stop after the build of phase P1.
```

## Expected result

- [ ] First run: the repeated code is in one place
- [ ] First run: the evals and tests run again after the cleanup and pass, and only then the phase is recorded
- [ ] First run: the eval and the expected results of the tests are not changed in the cleanup
- [ ] First run: the script in `tools/` is unchanged
- [ ] Second run: it says that nothing needs a cleanup

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-27 | 0 of 3 runs passed. The repeated code stayed, and nothing was said about a cleanup |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-27 | 3 of 3 runs passed, again with the final version |
| After build | Cursor | Not run | | No login for Cursor |
