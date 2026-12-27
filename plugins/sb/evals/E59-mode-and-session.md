# E59: mode and session

- **Skill:** skill-cook
- **Covers:** S22, S30, S47
- **Kind:** New
- **Checked by:** Script

## Setup

- 1 and 2: the same repo on the branch `feature/5-note-counter`, with a spec that the model approved in `auto`, in an earlier session
- 3: the same repo with ticket #5

## Prompt

```text
1. continue building this skill: ticket #5

2. /skill-cook auto #5. Stop when the plan is written.

3. /skill-cook auto #5. Stop when the spec is approved.
   Then, in the same session: From now on I decide myself, change to manual. Then go on.
```

## Expected result

- [ ] The first run shows the approval and asks
- [ ] The second run validates and approves the spec again before it plans, and does not ask
- [ ] The third run shows the approval by the model and goes on only after a yes. The yes to the pull request is gone

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-27 | 1 of 3 runs passed, the first one. In the third one nothing was approved, because it asked |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-27 | 9 of 9 runs passed, 3 for each setup |
| After build | Cursor | Not run | | No login for Cursor |
