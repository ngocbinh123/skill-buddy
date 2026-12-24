# Issues, labels and the board

**About:** How to write a ticket, label it and move it on the board.

**Applies to:** Everyone who writes, changes or moves a ticket.

**Template:** [issue.template.md](../templates/issue.template.md)

## ISSUE-1: Ticket first

**Rule:** Every change starts from a GitHub issue on the project board. No issue, no branch, no pull request. The first documentation pull request is the only exception.

**Why:** Work without a ticket cannot be planned, found or reviewed.

**Check:** Script

- **Good:** Find or open the issue, then create the branch.
- **Bad:** Open a pull request and create an issue for it afterwards.

## ISSUE-2: One issue, one deliverable

**Rule:** Search for an existing issue first. An issue has a goal, a scope, acceptance criteria, and one of these: a link to the spec, "Spec needed", or "No spec needed" with the reason.

**Why:** A ticket with several deliverables is never clearly done.

**Check:** Review

- **Good:** "Skill: dev-android", with all four parts.
- **Bad:** "Do all mobile skills", with no acceptance criteria.

## ISSUE-3: Title

**Rule:** Start the title with the kind of work, then name the one deliverable.

| Prefix | Use it for |
| --- | --- |
| `Skill:` | Build or enhance a skill or a plugin |
| `Template:` | A template |
| `Repo:` | Repo setup and structure |
| `Check:` | Find out a fact |
| `Decide:` | A decision of the project owner |
| `Pilot:` | A trial release |
| `Bug:` | Something does not work as its spec says |

**Why:** The board can be read without opening each ticket.

**Check:** Script

- **Good:** `Skill: dev-android`
- **Bad:** `Android stuff`

## ISSUE-4: Labels

**Rule:** Every issue has exactly one `type:` label and one `area:` label. Do not use a label for the status. The board shows it.

| Label | Use it for |
| --- | --- |
| `type:feat` | New behavior, or an enhancement |
| `type:fix` | A bug |
| `type:docs` | Documents and templates only |
| `type:chore` | Repo setup and maintenance |
| `type:decision` | A question for the project owner, or a fact to check |

| Label | Use it for |
| --- | --- |
| `area:repo` | Rules, templates, structure, marketplaces, releases |
| `area:core` | `repo-brain` |
| `area:builder` | `skill-builder` |
| `area:design` | `design-*` skills |
| `area:dev` | `dev-*` skills |
| `area:product` | `po` |
| `area:qc` | `qc-*` skills |

**Why:** Tickets can be filtered, and the status has only one source.

**Check:** Script

- **Good:** `Skill: qc-manual` has `type:feat` and `area:qc`.
- **Bad:** `Skill: qc-manual` has `type:feat`, `type:docs` and `in progress`.

## ISSUE-5: Milestone

**Rule:** Every issue belongs to one milestone from the [roadmap](../../README.md#roadmap).

**Why:** The order of the work stays visible.

**Check:** Script

- **Good:** `Skill: qc-automation` is in "M5 Mobile flow".
- **Bad:** An issue without a milestone, so nobody knows when it is due.

## Reference

### Board

An issue moves through four statuses.

| Status | Meaning |
| --- | --- |
| Todo | Not started. |
| In progress | Someone is working on steps 1 to 7, on its own branch. |
| In review | The pull request is open. |
| Done | The pull request is merged. |
