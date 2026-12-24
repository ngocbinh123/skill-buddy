# Branches

**About:** How to name and use branches.

**Applies to:** Every branch in this repo.

**Template:** None

## BRANCH-1: Branch name

**Rule:** There are two kinds of branch. The short name is in lowercase, with hyphens, and has 2 to 4 words.

| Kind | Form | Use it for |
| --- | --- | --- |
| Feature | `feature/<issue-number>-<short-name>` | All work on a ticket: new behavior, fixes, documents, repo setup |
| Release | `release/<plugin>-<version>` | A release only |

**Why:** The name shows the ticket, and there are only two kinds of branch to remember.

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

**Rule:** Create a release branch only when the project owner asks for a release. See [releases.rule.md](releases.rule.md).

**Why:** A release can be told apart from normal work.

**Check:** Script

- **Good:** The owner asks to release `skill-builder` 1.0.0, so `release/skill-builder-1.0.0` is created.
- **Bad:** `release/skill-builder-1.0.0` is created to finish open work.
