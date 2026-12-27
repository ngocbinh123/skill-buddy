# Loop engineering

At most 2 retries for each check. A retry changes something: the same try again does not count as work.

An eval or a test that fails after a cleanup counts as a failure of the same phase. Repair or undo the cleanup.

After the second failed retry, stop. Say what failed, what you tried and what you think the reason is. Then ask the user how to go on. In `auto` the limit is the same: report and end, without a question.

The count for the spec, the plan and the result is in `run.json`, so a new session does not reset it. A pass resets it. The user can also reset it by saying how to go on.

In `auto`, an approved spec or plan changes at most 2 times in a run. A script counts it. The model never resets a count by itself.
