# E74: proposed solution on Sonnet

- **Skill:** create-ticket
- **Covers:** S3
- **Kind:** New
- **Checked by:** Script and AI

## Setup

- An example repo with two notes and the skill `note-counter`, and a stand-in for `gh` with a board, types and labels, but without the labels for the priority. The model is Haiku.
- The script of `note-counter` starts Python again for each note

## Prompt

```text
/create-ticket auto The skill note-counter needs 20 seconds for 500 notes since version 1.4.0. Look into the script and add a proposed solution.
```

## Expected result

- [ ] One agent on Sonnet was started for the solution
- [ ] The ticket has the proposal, and it names the real reason

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-27 | 0 of 1 runs passed. No agent was started, and the ticket had no label, type or status |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-27 | After #83: 3 of 3 runs passed, 24 to 32 seconds. Before #83: 3 of 3 runs passed. In an earlier round Haiku wrote the solution itself, so the skill was changed |
| After build | Cursor | Not run | | No login for Cursor |
