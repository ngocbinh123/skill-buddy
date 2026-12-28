# E86: unit tests of estimate-story-point

- **Skill:** estimate-story-point
- **Covers:** S2, S4, S9, S10, S15, S16
- **Kind:** New
- **Checked by:** Script

## Setup

- A checkout of this repo

## Prompt

```text
Run test_story_points.py, test_request_cost.py and test_copies.py in plugins/sb/tests.
```

## Expected result

- [ ] The copies of `github_cli.py` are equal
- [ ] Every number of the scale is set, and one outside of it is refused
- [ ] A label that is absent in the repo is created; none, several older ones, one in the older form, the same number in the older form, and the same number in other letters on the ticket and only in the repo: exactly one story point label is left, and other labels stay, also `SP-42` and `sp:21`
- [ ] Each number has its color, a wrong color in the repo is corrected, and a color that GitHub refuses to correct does not stop the run
- [ ] The cost is right for one request, and for two requests with a wait and a "why?" in between, also if an answer is on several lines or the skill is started in other words. A summary of the chat starts no request, and an estimate that was reported already does not count again, but one whose label was not set does. An estimate that the user gave up before does not count
- [ ] The cost is not measured if the log is absent or broken, or has no such requests. A newer log of another chat is not used. The output has no text of the log
- [ ] A second run changes nothing, and the run after a failure between adding and removing repairs the ticket
- [ ] A pull request, an unknown number and an address of another repo are refused, an address of this repo is not, and GitHub that is not ready is explained

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-28 | The new tests fail: there is no `request_cost.py`, and `set` prints no closing message. The tests of refused tickets and numbers pass |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-28 | All tests of `sb` pass on Linux. In 4 real chats with the stand-in for GitHub, the tokens of the script were those in the log of the chat |
| After build | Cursor | Not run | | No login for Cursor |
