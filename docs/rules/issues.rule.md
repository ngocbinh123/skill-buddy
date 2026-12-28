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

**Rule:** Search for an existing issue first. A feature or a task has at least a goal, a scope and acceptance criteria. A bug has the parts for a bug instead, see the [form](../templates/issue.template.md). Every issue has one of these: a link to the spec, "Spec needed", or "No spec needed" with the reason.

**Why:** A ticket with several deliverables is never clearly done.

**Check:** Review

- **Good:** "[Skill] dev-android", with all of these parts.
- **Bad:** "Do all mobile skills", with no acceptance criteria.

## ISSUE-3: Title

**Rule:** Start the title with the kind of work, then name the one deliverable.

| Prefix | Use it for |
| --- | --- |
| `[Skill]` | Build, enhance or repair a skill or a plugin |
| `[Agent]` | Build, enhance or repair an agent |
| `Template:` | A template |
| `Repo:` | Repo setup and structure |
| `Check:` | Find out a fact |
| `Decide:` | A decision of the project owner |
| `Pilot:` | A trial release |
| `Bug:` | Something in the repo itself does not work, such as a workflow. A bug of a skill or an agent has `[Skill]` or `[Agent]`, and the label `bug`. |

**Why:** The board can be read without opening each ticket.

**Check:** Script

- **Good:** `[Skill] dev-android`
- **Bad:** `Android stuff`

## ISSUE-4: Labels show the kind of work, not the status

**Rule:** Every issue has exactly one of these labels, and one label for the priority: `priority:high`, `priority:medium` or `priority:low`. Without a decision it is `priority:medium`. It can also have one label for the story points, `SP-1` to `SP-13`, with the name and color of the second table. Do not use a label for the status. The board shows it.

| Label | Use it for |
| --- | --- |
| `enhancement` | New behavior, or an improvement |
| `bug` | Something does not work as its spec says |
| `documentation` | Documents, rules and templates only |
| `question` | A question for the project owner, or a fact to check |

The color of a story point label shows the size: green is small, yellow is medium, orange is large, red is too large. Within green and yellow, the darker one is the larger one.

| Label | Color | Code |
| --- | --- | --- |
| `SP-1` | Light green | `c2e0c6` |
| `SP-2` | Green | `7bc96f` |
| `SP-3` | Light yellow | `fef2c0` |
| `SP-5` | Yellow | `f1c40f` |
| `SP-8` | Orange | `f7941d` |
| `SP-13` | Red | `b60205` |

**Why:** Tickets can be filtered, and the status has only one source.

**Check:** Script

- **Good:** `[Skill] skill-cook: a run cannot go on` has `bug` and `priority:high`.
- **Bad:** The same issue has `bug`, `enhancement` and `in progress`.

## ISSUE-5: Milestone

**Rule:** Every issue belongs to one milestone from the [roadmap](../../README.md#roadmap).

**Why:** The order of the work stays visible.

**Check:** Script

- **Good:** `[Skill] qc-automation` is in "M5 Mobile flow".
- **Bad:** An issue without a milestone, so nobody knows when it is due.

## Reference

### Write a ticket quickly

The skill `create-ticket` of `sb` writes a ticket that follows these rules: `/sb:create-ticket <request or problem>`. It does not set the milestone and does not write the line about the spec by itself. It sets only the labels `enhancement` and `bug`. Set `documentation` and `question` by hand.

The skill `estimate-story-point` of `sb` sets the label for the story points and its color: `/sb:estimate-story-point <#ticket>`.

### Board

An issue moves through four statuses.

| Status | Meaning |
| --- | --- |
| Todo | Not started. |
| In progress | Someone is working on steps 1 to 7, on its own branch. |
| In review | The pull request is open. |
| Done | The pull request is merged. |
