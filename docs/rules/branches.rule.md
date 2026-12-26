# Branches

**About:** How to name and use branches.

**Applies to:** Every branch in this repo.

**Template:** None

## BRANCH-1: Branch name

**Rule:** A feature branch is for all work on a ticket. The other branches belong to the workflows. The short name is in lowercase, with hyphens, and has 2 to 4 words.

| Kind | Form | Use it for |
| --- | --- | --- |
| Feature | `feature/<issue-number>-<short-name>` | All work on a ticket: new behavior, fixes, documents, repo setup |
| Published | `stable`, `beta` | The last release and the last beta. Only the workflows write to them. |

**Why:** The name shows the ticket, and there is only one kind of branch to create.

**Check:** Script

- **Good:** `feature/12-repo-brain`
- **Bad:** `my-changes`, `docs/12-repo-brain` or `feature/RepoBrain_v2`

## BRANCH-2: One ticket, one branch

**Rule:** Create the branch from the latest default branch. Do not mix two tickets.

**Why:** A mixed branch cannot be reviewed or undone in parts.

**Check:** Review

- **Good:** `feature/22-plan-template` changes the plan template only.
- **Bad:** `feature/22-plan-template` also fixes a bug from another ticket.

## BRANCH-3: No direct push to the default branch

**Rule:** Every change reaches the default branch through a pull request.

**Why:** The default branch always holds reviewed work.

**Check:** Script

- **Good:** Push the branch and open a pull request.
- **Bad:** Push a small fix straight to the default branch.

## BRANCH-4: Release branch

**Rule:** Nobody creates a branch for a release or writes to `stable` or `beta` by hand. The workflows do it. See [releases.rule.md](releases.rule.md).

**Why:** Users install from these branches. A commit made by hand would reach them without a test.

**Check:** Script

- **Good:** The owner starts the workflow Release, and it moves `stable`.
- **Bad:** A fix is pushed straight to `stable`.
