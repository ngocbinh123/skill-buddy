# E76: rules and documents

- **Skill:** create-ticket
- **Covers:** S21
- **Kind:** New
- **Checked by:** AI

## Setup

- A copy of this repo

## Prompt

```text
Read only, change nothing. A skill creates tickets for this repo like this: the title starts with [Skill] or [Agent]; the type is feature, task or bug; the label is enhancement for a feature or a task and bug for a bug; one label priority:high, priority:medium or priority:low, medium without a decision; a feature or a task has the parts Overview, Goal, Scope, Out of scope, Affect, User journey, Acceptance criteria, and a bug has Context, Environment, Reproduce steps, Expectation, Actual result, Evidence, Proposed solution; unknown parts are left out, but a feature or a task always has Goal, Scope and Acceptance criteria. Read ISSUE-2, ISSUE-3 and ISSUE-4 in docs/rules/issues.rule.md, docs/templates/issue.template.md, INSTALL-1 in docs/rules/installation.rule.md, README.md, plugins/sb/README.md, docs/index.html and docs/architecture/overview.architecture.md. 1. Which text forbids or contradicts such a ticket? A missing milestone or a missing line about a spec does not count. 2. Which text says that sb has exactly five skills, or leaves out the skill create-ticket where it lists all skills of sb? 3. Which text about what sb installs or sends is wrong, if create-ticket installs the GitHub CLI after a yes and creates tickets, labels and a board status? List each place. End with one line: contradictions N, five skills N, wrong N.
```

## Expected result

- [ ] No text contradicts such a ticket
- [ ] No text says that `sb` has exactly five skills, or leaves out `create-ticket`
- [ ] No text about what `sb` installs or sends is wrong

## Results

| When | Tool | Result | Date | Note |
| --- | --- | --- | --- | --- |
| Before build | Claude | Fail | 2026-12-27 | 8 contradictions, 14 places with five skills, 3 wrong texts |
| Before build | Cursor | Not run | | No login for Cursor |
| After build | Claude | Pass | 2026-12-27 | After #83: 3 of 4 runs passed. One run counted 2 contradictions in the rules, which #83 does not change. Before #83: 3 of 3 runs passed for the final texts. Two earlier rounds found 3 places and 1 place, which were changed |
| After build | Cursor | Not run | | No login for Cursor |
