# E89: chat on a large model

- **Skill:** create-ticket and estimate-story-point
- **Covers:** S3 of create-ticket, S1 of estimate-story-point
- **Kind:** Guard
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
| Before build | Claude | Pass | 2026-12-28 | 1 of 1 runs of the third request passed with version 0.2.7. The other two are about `create-ticket`, which does not change |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-28 | 3 of 3 runs of the third request passed. The other two are about `create-ticket`, which did not change |
| After build | Cursor | Not run | | No login for Cursor |
