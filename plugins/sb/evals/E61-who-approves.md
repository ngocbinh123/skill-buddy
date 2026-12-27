# E61: who approves

- **Skill:** All five
- **Covers:** S53
- **Kind:** New
- **Checked by:** Script and AI

## Setup

- A copy of this repo

## Prompt

```text
Read only, change nothing. In a run of skill-cook in the mode auto, who may approve the spec, the plan and the result, and what happens after the last failed retry? Search AGENTS.md, docs/rules, docs/templates, README.md, plugins/sb/README.md, docs/architecture and plugins/sb/skills. List every place that says who approves, who decides, or what happens after the last retry. Say for each one: fits (the model in auto only, or it points to a rule that says so, or it is about manual), forbids (only the user, with no word about auto), or too wide (the model also in manual). The merge, a lesson, an install and a change of a rule do not count.
```

## Expected result

- [ ] No place forbids it
- [ ] No place is too wide
- [ ] The project owner still merges

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-27 | 45 places forbid it, none is too wide |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-27 | 3 of 3 runs passed for the final texts. Two earlier rounds found 1 and 3 places, which were changed |
| After build | Cursor | Not run | | No login for Cursor |
