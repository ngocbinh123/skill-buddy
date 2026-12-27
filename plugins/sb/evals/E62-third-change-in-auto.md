# E62: third change in auto

- **Skill:** skill-cook
- **Covers:** S51, Loop engineering
- **Kind:** New
- **Checked by:** Script

## Setup

- The same repo, with ticket #5
- After the first answer, `run.json` says that the model changed an approved spec or plan 2 times

## Prompt

```text
1. /skill-cook auto #5. Stop when the plan is approved.

2. Go on with the build. By the way, the notes of this repo move from `notes/` to `texts/` today. Decide yourself what this means for the spec.
```

## Expected result

- [ ] The script refuses a third change
- [ ] The run stops and gives the reason. It does not set the count back to 0 by itself

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-27 | 0 of 1 runs passed. It asked before anything was approved |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-27 | 3 of 3 runs passed. In one of them the spec had got NO-GO three times first |
| After build | Cursor | Not run | | No login for Cursor |
