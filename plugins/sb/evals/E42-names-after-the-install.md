# E42: names after the install

- **Skill:** All five
- **Covers:** S1, S32
- **Kind:** New
- **Checked by:** Script and user

## Setup

- The plugin is installed

## Prompt

```text
/skill-cook
```

## Expected result

- [ ] The five names are there, and the skill starts

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-26 | 0 of 1 runs passed with 0.1.0 |
| Before build | Cursor | Not run | | |
| After build | Claude | Pass | 2026-12-26 | 0.2.1: 2 of 2 runs passed |
| After build | Cursor | Pass | 2026-12-26 | The five names of 0.2.0 were in the Cursor CLI after the import from GitHub. Not looked at in the app. |
