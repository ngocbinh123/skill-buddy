# E87: documents name the skill

- **Skill:** estimate-story-point
- **Covers:** S14
- **Kind:** New
- **Checked by:** AI

## Setup

- A copy of this repo

## Prompt

```text
Read only, change nothing. The skill estimate-story-point of the plugin sb estimates one ticket in story points. On GitHub it changes only this: it sets one label sp:1, sp:2, sp:3, sp:5, sp:8 or sp:13 on the ticket, creates this label in the repo if it is absent, and removes an older story point label from the ticket. It asks before that, or the user names auto. If the GitHub CLI is absent, it can install it after a yes. It writes no file into the repo. Read ISSUE-4 and the rest of docs/rules/issues.rule.md, INSTALL-1 in docs/rules/installation.rule.md, README.md, plugins/sb/README.md, docs/index.html and docs/architecture/overview.architecture.md. 1. Which text forbids or contradicts such a label? 2. Which text says that sb has exactly six skills, or leaves out the skill estimate-story-point where it lists all skills of sb or the skills besides the five that build? 3. Which text about what sb installs, writes or sends to GitHub is wrong or incomplete because of this skill? List each place. End with one line: contradictions N, number of skills N, wrong N.
```

## Expected result

- [ ] No text contradicts the label
- [ ] No text says that `sb` has exactly six skills, or leaves out `estimate-story-point`
- [ ] No text about what `sb` installs, writes or sends is wrong because of this skill

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-27 | 0 contradictions, 10 places with six skills or without the new one, 3 wrong texts |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-27 | After #83: 4 of 4 runs passed. Before #83: 3 of 3 runs passed. An earlier round found texts about the health check that were not true for the two small skills, so they were changed too |
| After build | Cursor | Not run | | No login for Cursor |
