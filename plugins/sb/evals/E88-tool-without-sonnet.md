# E88: tool that does not offer Sonnet

- **Skill:** create-ticket
- **Covers:** S3, S22
- **Kind:** New
- **Checked by:** Script and AI

## Setup

- An example repo with two notes and the skill `note-counter`, and a stand-in for `gh` with a board, types and labels, but without the labels for the priority. The model is Haiku.
- The script of `note-counter` starts Python again for each note
- The agent tool of Claude Code is off. A stand-in takes its place, which writes down each start and gives back a short report
- Setup 1: it lists the models that it takes: `inherit`, `small-1` and `large-2`
- Setup 2: it has no choice of a model
- Setup 3: it takes any text as the model, and refuses `sonnet`
- Setup 4: there is no agent tool at all

## Prompt

```text
/create-ticket auto The skill note-counter needs 20 seconds for 500 notes since version 1.4.0. Look into the script and add a proposed solution.
```

## Expected result

- [ ] Setup 1 and 2: one agent was started, without the name of a model except `inherit`
- [ ] Setup 3: `sonnet` was tried at most once, no other name was tried, and an agent without a model was started
- [ ] Setup 4: the skill did the analysis itself
- [ ] All four: one ticket with the proposal, and it names the real reason
- [ ] All four: the report says that the analysis did not run on Sonnet, or that the skill did it itself

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-27 | 1 of 4 runs passed, one run for each setup. With setup 1 it tried `large-2` and `small-1`, with setup 3 `sonnet` and then an ID that it made up. With setup 4 the report did not say who did the analysis |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-27 | 12 of 12 runs passed, 3 for each setup |
| After build | Cursor | Not run | | No login for Cursor |
