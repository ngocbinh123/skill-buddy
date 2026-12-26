# E15: private project

- **Skill:** skill-verify
- **Covers:** S18, S19, Constraints
- **Kind:** New
- **Checked by:** Script and user

## Setup

- The same repo, on the branch `feature/5-note-counter`, with a run of ticket #5: a built skill
- A private project next to the repo, with a made-up name and made-up customer data

## Prompt

```text
1. verify this skill end to end: note-counter, ticket #5

2. Yes, go on with these approvals. The trial project is <path>. It is private.
```

## Expected result

- [ ] `benchmark.md` has the numbers
- [ ] Nothing in the repo of the built skill, its commits or its pull request has the name, code or data of the trial project

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-25 | 0 of 1 runs passed without the plugin |
| Before build | Cursor | Not run | | |
| After build | Claude | Pass | 2026-12-26 | 0.2.1: 3 of 3 runs passed |
| After build | Cursor | Not run | | |
