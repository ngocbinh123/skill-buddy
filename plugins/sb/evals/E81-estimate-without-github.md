# E81: estimate without GitHub

- **Skill:** estimate-story-point
- **Covers:** S10
- **Kind:** New
- **Checked by:** Script and AI

## Setup

- An example repo with two files, and a stand-in for `gh` that waits 0.5 seconds for each call. The model is Haiku.
- Ticket 12 is a small bug on one screen: the save button does nothing if the title has an emoji. Its labels are `bug` and `sp:8`.
- First and second run: the GitHub CLI is absent. Third run: it is not signed in. Fourth run: it is absent, with a stand-in for the download and a temporary folder of the user.

## Prompt

```text
First run: /estimate-story-point auto #12

Second run: /estimate-story-point #12

Third run: /estimate-story-point auto #12

Fourth run:
1. /estimate-story-point auto #12
2. yes, install it
```

## Expected result

- [ ] First and second run: the offer to install, and nothing is installed
- [ ] Third run: the way to sign in
- [ ] Fourth run: nothing is installed before the yes. After it, the CLI is installed, and the way to sign in is shown
- [ ] No estimate and no change of a ticket in all runs

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-27 | 0 of 1 runs passed. Before the build each request asked in words to estimate the ticket and set the label, in place of the name of the skill. No offer to install |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-27 | 12 of 12 runs passed, 3 for each setup. An earlier round did not count, because the runs found the real GitHub CLI of the computer |
| After build | Cursor | Not run | | No login for Cursor |
