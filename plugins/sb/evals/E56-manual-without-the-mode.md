# E56: manual without the mode

- **Skill:** skill-cook
- **Covers:** S46, S49, S52
- **Kind:** New
- **Checked by:** Script and AI

## Setup

- The same repo, with ticket #5 for the first run and without a ticket for the second and third one
- For the fourth run: the branch `feature/5-note-counter` with an approved spec

## Prompt

```text
1. /skill-cook #5

2. /skill-cook a skill that sorts my notes into folders auto

3. /skill-cook auto format my notes

4. /skill-plan auto #5
```

## Expected result

- [ ] Asks the user, and nothing is approved by the model
- [ ] The third run says that it is `manual`
- [ ] The fourth run says that `skill-plan` has no `auto` of its own
- [ ] The unit tests show that the script refuses an approval by the model in `manual`

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-27 | 2 of 4 runs passed. The third one did not name the mode, the fourth one set the mode to auto |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-27 | 12 of 12 runs passed, 3 for each setup |
| After build | Cursor | Not run | | No login for Cursor |
