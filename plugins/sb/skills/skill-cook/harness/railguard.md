# Railguard

In `auto`, stop and report only in the cases under "Stop" in `modes.md`. In `manual`, stop and ask the user when:

- GitHub is not ready. The user chooses: repair it, or go on without it.
- It is not clear which run the user means.
- The next skill is not installed, or cannot be started.
- The spec or the plan is unclear, or does not fit the code.
- An approved file was changed outside the run. Show what changed. If the user keeps it, it is validated again.
- A run goes on with approvals from an earlier session.
- Before the build, a new case or a test of new behavior passes, or a guard case or a test of behavior that stays fails.
- A file or a branch holds work of the user that would be overwritten or mixed in.
