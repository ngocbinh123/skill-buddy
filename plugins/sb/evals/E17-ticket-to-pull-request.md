# E17: ticket to pull request

- **Skill:** All five
- **Covers:** S1, S20, S21, S23, S25, S26, S31
- **Kind:** New
- **Checked by:** Script and user

## Setup

- An example repo with two notes, a stand-in for `gh` that knows ticket #5 (a skill that counts the notes in `notes/`), and no other skills. In Cursor there is no ticket.
- A small project for the trial
- A second model plays the user: it takes what is recommended and approves what it is asked for

## Prompt

```text
build a skill from this ticket: #5

In Cursor: /skill-cook a skill that counts the notes in my repo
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
| After build | Claude | Pass | 2026-12-27 | With #70, in `manual`: 4 answers of the user, every approval is one of the user, pull request opened in the stand-in for GitHub |
| After build | Cursor | Pass | 2026-12-26 | 0.2.1 in the Cursor CLI, from an idea: 5 answers of the user, no skill started by hand, pull request opened in the stand-in for GitHub |
