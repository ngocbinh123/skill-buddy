# E86: unit tests of estimate-story-point

- **Skill:** estimate-story-point
- **Covers:** S2, S4, S9, S10
- **Kind:** New
- **Checked by:** Script

## Setup

- A checkout of this repo

## Prompt

```text
Run test_story_points.py and test_copies.py in plugins/sb/tests.
```

## Expected result

- [ ] The copies of `github_cli.py` are equal
- [ ] Every number of the scale is set, and one outside of it is refused
- [ ] A label that is absent in the repo is created; none, several older ones, one in capital letters, and the same number in capital letters on the ticket and only in the repo: exactly one story point label is left, and other labels stay
- [ ] A second run changes nothing, and the run after a failure between adding and removing repairs the ticket
- [ ] A pull request, an unknown number and an address of another repo are refused, an address of this repo is not, and GitHub that is not ready is explained

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-27 | The tests failed before the script existed |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-27 | All 166 tests of `sb` pass on Linux |
| After build | Cursor | Not run | | No login for Cursor |
