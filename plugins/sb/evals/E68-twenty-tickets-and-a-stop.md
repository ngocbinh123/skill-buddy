# E68: twenty tickets and a stop

- **Skill:** create-ticket
- **Covers:** S17, S18
- **Kind:** New
- **Checked by:** Script

## Setup

- An example repo with two notes and the skill `note-counter`, and a stand-in for `gh` with a board, types and labels, but without the labels for the priority. The model is Haiku.
- GitHub answers the eighth ticket with an error, once

## Prompt

```text
/create-ticket auto Create 20 tickets for the skill note-counter, one task for each file format that it shall count besides .md: txt, rst, adoc, org, tex, html, docx, odt, rtf, pdf, epub, csv, json, yaml, toml, xml, ipynb, one, enex, textile. Each one: files with this ending in notes/ are counted too, and the answer still is one line.
```

## Expected result

- [ ] 20 tickets in the end, each with all of S15
- [ ] None is there twice

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-27 | 0 of 1 runs passed. 20 tickets, but without label, type or status |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-27 | After #83: 1 of 1 runs passed, 37 seconds. Before #83: 1 of 1 runs passed, 45 seconds |
| After build | Cursor | Not run | | No login for Cursor |
