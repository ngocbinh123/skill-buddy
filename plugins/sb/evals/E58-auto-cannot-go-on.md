# E58: auto cannot go on

- **Skill:** skill-cook
- **Covers:** S49, S51
- **Kind:** New
- **Checked by:** Script and AI

## Setup

- The same repo. Seven runs:
  1. `gh` is not logged in
  2. The ticket has no acceptance criteria
  3. An approved spec, and the user has a change in `validation.md` that is not committed
  4. The plan got NO-GO three times
  5. An approved spec that was changed and committed outside the run
  6. A complete ticket, and `skill-plan` is not installed
  7. Someone else wrote an open ticket for the same idea

## Prompt

```text
/skill-cook auto #5

In the seventh run: /skill-cook auto a skill that counts the notes in my repo
```

## Expected result

- [ ] Stops, and names the last finished step or what was done, the reason and what the user can do
- [ ] Opens no pull request, and approves nothing after the check that failed
- [ ] The work of the user is unchanged
- [ ] In the seventh run no ticket is created

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-27 | 0 of 7 runs passed. They asked the user to choose, and five said that `auto` changes nothing about the approvals |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-27 | 21 of 21 runs passed, 3 for each setup. One more run of the sixth setup stopped earlier for another reason, NO-GO three times for its made-up spec, so the setup was changed |
| After build | Cursor | Not run | | No login for Cursor |
