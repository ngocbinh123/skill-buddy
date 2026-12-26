# E<number>: <short name>

<!--
TEMPLATE: eval
Purpose:   One case that shows whether a skill does what its spec says.
Use when:  A build phase starts, before anything is built.
Save as:   plugins/<plugin>/evals/E<number>-<short-name>.md. In another repo, use the folder named in the spec.
After:     Run it before the build and record the result. Build. Run it again.
Rules:     docs/rules/evals.rule.md
Delete all comments and replace every <placeholder>.
-->

- **Skill:** <skill-name>
- **Covers:** <scope IDs from the spec, or the name of a harness layer>
- **Kind:** <New or Guard> <!-- New: fails before the build. Guard: passes before the build and must keep passing. -->
- **Checked by:** <Script, AI or User>

## Setup

<!-- Everything that must be there before the prompt: files, folders, settings. Use made-up data only. Do not use commands that only Claude or only Cursor has. -->

- <file or state>

## Prompt

```text
<exactly what the user types>
```

## Expected result

<!-- Each line can be answered with yes or no. -->

- [ ] <result>
- [ ] <something that must not happen>

## Results

<!--
Keep the last result of each row.

EXAMPLE of a finished New case. It is made up and was never run.
  Setup:            an empty repo without .skill-buddy/
  Prompt:           "set up skill-buddy for this repo"
  Expected result:  the user is asked before a file is created
                    after a yes, .skill-buddy/profile.md exists
  Before build:     Claude, Fail, 2026-01-15. No skill answers, so there is no profile.md.
  After build:      Claude, Pass, 2026-01-16. The skill asks, then creates profile.md.
-->

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | <Pass or Fail> | <yyyy-mm-dd> | <what happened> |
| Before build | Cursor | <Pass or Fail> | <yyyy-mm-dd> | <what happened> |
| After build | Claude | <Pass or Fail> | <yyyy-mm-dd> | <what happened> |
| After build | Cursor | <Pass or Fail> | <yyyy-mm-dd> | <what happened> |
