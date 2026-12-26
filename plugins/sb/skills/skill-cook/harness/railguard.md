# Railguard

Stop and ask the user when:

- GitHub is not ready. The user chooses: repair it, or go on without it.
- It is not clear which run the user means.
- The next skill is not installed, or cannot be started.
- The spec or the plan is unclear, or does not fit the code.
- An approved file was changed outside the run. Show what changed. If the user keeps it, it is validated again.
- A run goes on with approvals from an earlier session.
- A new case passes before the build, or a guard case fails.
- A file or a branch holds work of the user that would be overwritten or mixed in.
