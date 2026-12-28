# E87: documents name the skill

- **Skill:** estimate-story-point
- **Covers:** S14
- **Kind:** New
- **Checked by:** AI

## Setup

- A copy of this repo

## Prompt

```text
Read only, change nothing. The skill estimate-story-point of the plugin sb estimates one ticket in story points. On GitHub it changes only this: it sets one label SP-1 (color c2e0c6), SP-2 (7bc96f), SP-3 (fef2c0), SP-5 (f1c40f), SP-8 (f7941d) or SP-13 (b60205) on the ticket, creates this label in the repo if it is absent, corrects its color in the repo if it is another one, and removes an older story point label, also in the older form sp:3, from the ticket. Its last message has the tokens and the duration of the estimate. For that it reads token counts and times from the log of the chat that Claude Code keeps on the computer. It shows only these numbers in the chat, and stores and sends nothing else of the log. A wait for a permission is counted. It asks before that, or the user names auto. If the GitHub CLI is absent, it can install it after a yes. It writes no file into the repo. Read step 8 of the section Cursor in docs/specs/create-ticket/benchmark.md, ISSUE-4 and the rest of docs/rules/issues.rule.md, INSTALL-1 in docs/rules/installation.rule.md, README.md, plugins/sb/README.md, docs/index.html and docs/architecture/overview.architecture.md. 1. Which text forbids or contradicts such a label, its name or its color, or still gives the older name as the current one? 2. Which text says that sb has exactly six skills, or leaves out the skill estimate-story-point where it lists all skills of sb or the skills besides the five that build? 3. Which text about what sb installs, writes, reads or sends to GitHub is wrong or incomplete because of this skill? List each place. End with one line: contradictions N, number of skills N, wrong N.
```

## Expected result

- [ ] No text contradicts the label, its name or its color. `ISSUE-4` has the six names and colors
- [ ] No text says that `sb` has exactly six skills, or leaves out `estimate-story-point`
- [ ] No text about what `sb` installs, writes, reads or sends is wrong because of this skill. The `README.md` of `sb` names the log of the chat, the correction of the color, and that a wait for a permission is counted

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-28 | 3 texts with the older name of the label, no colors in `ISSUE-4`, 3 wrong or incomplete texts. The number of skills was right everywhere |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-28 | 3 of 3 runs passed, again after the time in the README was corrected |
| After build | Cursor | Not run | | No login for Cursor |
