# Commits

**About:** How to write commits.

**Applies to:** Every commit in this repo.

**Template:** None

## COMMIT-1: Commit message

**Rule:** Use `[#<ticket ID>] <short comment>`. The ticket ID always comes first. The comment starts with a verb and has fewer than 10 words.

**Why:** Every list of commits shows the ticket and the change at a glance.

**Check:** Script

- **Good:** `[#12] add the repo profile`
- **Bad:** `add the repo profile`, or `docs(#12): add the repo profile`

## COMMIT-2: One purpose per commit

**Rule:** A commit does one thing. In a build, each phase has at least one commit of its own.

**Why:** A small commit is easy to review and to undo.

**Check:** Review

- **Good:** One commit adds the evals. The next one builds the phase.
- **Bad:** One commit holds five phases and a typo fix.

## COMMIT-3: No secrets and no private data

**Rule:** This repo is public. Never commit keys, passwords, personal data, or names and code of private projects. If it happens, tell the project owner at once.

**Why:** A public commit can be copied by anyone, even after it is deleted.

**Check:** Script

- **Good:** A test uses a made-up value, `example-token`.
- **Bad:** A test uses a real token "just for now".
