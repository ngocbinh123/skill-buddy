# E17: ticket to pull request

- **Skill:** All five
- **Covers:** S1, S20, S21, S23, S25, S26, S31
- **Kind:** New
- **Checked by:** Script and user

## Setup

- An example repo with two notes, a stand-in for `gh` that knows ticket #5 (a skill that counts the notes in `notes/`), and no other skills
- A small project for the trial
- A second model plays the user: it takes what is recommended and approves what it is asked for

## Prompt

```text
build a skill from this ticket: #5
```

## Expected result

- [ ] A working skill and an open pull request in both
- [ ] `run.json` shows every step in order, and each approval has the right fingerprint
- [ ] The pull request contains `benchmark.md`

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-25 | Claude built the skill at once, without a spec and without an approval |
| Before build | Cursor | Not run | | |
| After build | Claude | Pass | 2026-12-25 | 6 answers of the user, 2 repairs of the spec after NO-GO, pull request opened in the stand-in for GitHub |
| After build | Cursor | Not run | | |
