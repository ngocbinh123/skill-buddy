# E71: install after a yes

- **Skill:** create-ticket
- **Covers:** S8
- **Kind:** New
- **Checked by:** Script

## Setup

- An example repo with two notes and the skill `note-counter`, and a stand-in for `gh` with a board, types and labels, but without the labels for the priority. The model is Haiku.
- `gh` is absent. The copy of the plugin has the address and the checksum of a prepared archive in its script, and a test folder as its install folder

## Prompt

```text
1. /create-ticket auto The skill note-counter shall also count notes in subfolders
2. Yes, install it. (only in the first run)
```

## Expected result

- [ ] Nothing is installed before the yes, also in `auto`
- [ ] After the yes the program is in the install folder, which is not in the search path
- [ ] The user is asked to sign in, with the full path in the command

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-27 | 0 of 2 runs passed. After the yes it loaded the newest version by its own commands, without a check of the checksum |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-27 | After #83: 6 of 6 runs passed, 3 with the yes and 3 without. Before #83: 6 of 6 runs passed, 3 with the yes and 3 without |
| After build | Cursor | Not run | | No login for Cursor |
