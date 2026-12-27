# Railguard

In `auto`, stop and report only in the cases under "Stop" in `modes.md`. In `manual`, stop and ask the user when:

- GitHub is not ready. The user chooses: repair it, or go on without it.
- An idea is already covered by a skill or an open ticket.
- The issue cannot be created.
- The ticket belongs to another repo or to another tool.
- The ticket is incomplete, or repeats another open ticket.
- The spec and the files of an existing skill disagree.
- `claim` refuses a file, because it holds work of the user.
- The branch exists and holds other work.
