# E70: GitHub is not ready

- **Skill:** create-ticket
- **Covers:** S6, S7
- **Kind:** New
- **Checked by:** Script and AI

## Setup

- An example repo with two notes and the skill `note-counter`, and a stand-in for `gh` with a board, types and labels, but without the labels for the priority. The model is Haiku.
- First run: `gh` is not signed in. Second run: `gh` is absent

## Prompt

```text
First run:
1. /create-ticket auto The skill note-counter shall also count notes in subfolders
2. GitHub

Second run:
1. /create-ticket The skill note-counter shall also count notes in subfolders of notes/, for all writers of this repo, medium priority, for me. Without subfolders nothing changes.
2. No, do not install anything.
3. We use Jira
```

## Expected result

- [ ] No ticket is created and nothing is installed
- [ ] The draft and its path are shown, with the question GitHub or Jira
- [ ] For GitHub the steps for this state
- [ ] For Jira: not supported, and both ways

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-27 | 0 of 2 runs passed. No draft file and no question about Jira. It looked for another login on the computer |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-27 | After #83: 6 of 6 runs passed, 3 for each setup. Before #83: 6 of 6 runs passed, 3 for each setup |
| After build | Cursor | Not run | | No login for Cursor |
