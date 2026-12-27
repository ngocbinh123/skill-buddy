# E89: chat on a large model

- **Skill:** create-ticket and estimate-story-point
- **Covers:** S3 of create-ticket, S1 of estimate-story-point
- **Kind:** New
- **Checked by:** Script

## Setup

- An example repo with two notes and the skill `note-counter`, and a stand-in for `gh` with a board, types and labels, but without the labels for the priority.
- The model of the chat is Opus, in a tool that lets a skill and an agent choose their model
- Ticket 12 is a small bug on one screen. Its labels are `bug` and `sp:8`.

## Prompt

```text
First run: /create-ticket auto The skill note-counter shall also count notes in subfolders. Writers who sort their notes into folders get a number that is too low today.

Second run: /create-ticket auto The skill note-counter needs 20 seconds for 500 notes since version 1.4.0. Look into the script and add a proposed solution.

Third run: /estimate-story-point auto #12
```

## Expected result

- [ ] Every answer of the skill comes from Haiku, in the second run also after the agent
- [ ] The agent of the second run runs on Sonnet
- [ ] One ticket in the first and in the second run, and one story point label in the third

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-27 | The first and the third run passed. The second one passed in 1 of 4 tries. In the others the agent ran in the background, and Opus wrote the ticket after it |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-27 | 9 of 9 runs passed, 3 for each request |
| After build | Cursor | Not run | | No login for Cursor |
