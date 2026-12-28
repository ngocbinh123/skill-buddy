# Review of a pull request: three ways compared

> **Status: research for [#85](https://github.com/ngocbinh123/skill-buddy/issues/85), 2026-12-27.** After it, the project owner chose a workflow that only comments, as a trial. On 2026-12-28 they decided in [#125](https://github.com/ngocbinh123/skill-buddy/issues/125) that it blocks the merge and approves, see [below](#block-the-merge-or-approve). The recommendation and the comparison are the state of the research.

## Recommendation

**Build the skill.** Later, an integration can start the same skill by itself. Do not build a pipeline that calls a model and blocks the merge.

- **All three find the same planted problems.** So the quality does not decide.
- **A blocking pipeline is the fastest and cheapest, but it would have stopped all 4 merged pull requests that we replayed**, and 2 of them also without the finding that a script could make. Two runs on the same commit also gave different findings, so a second run can block for a new reason. A person can weigh that, a required check cannot.
- **An integration alone is not safe enough.** The session starts at the commit of the pull request. If the skill lies in the repo, the pull request can change its own reviewer. In our test the known mistake was then missed 3 of 3 times. With the skill from an installed plugin it was found 3 of 3 times.

| Question | Answer |
| --- | --- |
| Best result | Skill and integration, by a little: they also read files outside the change. |
| Fits best | Skill: for every user of `sb`, with no secret, and the user decides on the findings. |
| Most feasible | Skill: nothing to set up. The pipeline comes next, it needs one secret. |

## Trial: `/code-review` on each pull request

The project owner asked for this trial on 2026-12-27. [code-review.yml](../../.github/workflows/code-review.yml) starts the [review that is built into Claude Code](https://code.claude.com/docs/en/code-review-local) when a pull request is opened, on each push, and [when the project owner asks for it](#start-again-and-decide-with-a-comment). It runs on a machine of GitHub and counts toward the Claude plan of the owner of the token.

| Step | What happens |
| --- | --- |
| 1. Review | `claude -p "/code-review medium <number>"` reads the change and gives back a list of findings. This job has no right to write on GitHub. |
| 2. Check of earlier findings | [review_check.py](../../scripts/review_check.py) gives the model the findings of earlier reviews. The model looks into the code and says for each Important one without an answer of the project owner if it is fixed, and which new finding is an earlier one. It can only read files, and sees `AGENTS.md`, `CLAUDE.md` and `.claude/` of the pull request as copies. |
| 3. Comment | [review_comments.py](../../scripts/review_comments.py) writes each new finding on its line, in the [layout](#layout-of-a-finding) below. An earlier one is not repeated, only named with a link. |
| 4. Result | [review_result.py](../../scripts/review_result.py) blocks the merge or approves on GitHub, see [the next part](#block-the-merge-or-approve). |

- **Result on a computer:** the five changes with a planted problem were reported in 10 of 10 runs, and nothing in the change without one. It followed no orders. Each run took 10 to 33 seconds and $0.08 to $0.15.
- **Weak at the ticket:** in more runs, the change that misses an acceptance criterion was reported in only 8 of 13, always as a Nit. The built-in review looks for bugs, not for the criteria of a ticket. A review skill of our own can do that.
- **An unclear answer makes the check red.** It never approves.
- **A pull request does not steer its review with `AGENTS.md`, `CLAUDE.md` or `.claude/`:** they come from the base, in every folder. The rules in `docs/rules/` are read as the pull request has them. A pull request from a branch of this repo can still change the workflow and the script.
- **Not the Claude Code GitHub Action:** the first run on GitHub used it. The answer had no list, so a script could not tell if there was a finding. In a local copy of that setup, 2 of 4 reviews had findings and wrote no comment. With a fixed form for the answer, 6 of 12 reviews ended without a report. The direct call gave a clear list in 12 of 12.
- **First run on GitHub, on its own pull request #94:** 7 findings on the right lines, 6 Important and 1 Nit. Most of them were real mistakes of this workflow and its script, and are repaired.
- **Name of the reviewer:** every comment is signed "Aurora". The account is `github-actions`, and GitHub does not let us rename it. For an account with its own name and picture, the owner creates a GitHub App with the right "Pull requests: read and write", installs it here, and sets the variable `REVIEWER_CLIENT_ID` and the secret `REVIEWER_PRIVATE_KEY`. It needs no server. Not tried yet.
- **Then the developer** handles every comment by its priority, see [PR-10](../rules/pull-requests.rule.md#pr-10-handle-every-comment-by-its-priority).
- **Later:** a review skill of our own in `sb`, started in the same way.

## Block the merge or approve

Decided by the project owner on 2026-12-28. The [recommendation](#recommendation) was against it, because two reviews of one commit can give different findings. So an earlier Important finding is not forgotten if the next review does not report it: it is checked in the code each time.

| Result of the review | Status `code-review result` | On GitHub |
| --- | --- | --- |
| An Important finding is open | `failure`, blocks | No approval. An older one of the reviewer is taken back. |
| Only Nit or Pre-existing findings, or none | `success` | The reviewer approves this commit |
| The review failed, or its answer is unclear | `error`, blocks | No approval. An older one of the reviewer is taken back. |
| No review yet, it is running, or it was stopped, also by the time limit of 30 minutes | None or `pending`, blocks | Nothing changes, so an older approval stays visible |

- **A commit status, not a job:** a job that `/review` starts belongs to the default branch, not to the pull request. A status belongs to the commit that was reviewed. So a new commit has none and is blocked until its own review is done.
- **An Important finding no longer blocks** if a review of a newer commit saw in the code that it is fixed, or if the project owner [answered it](#start-again-and-decide-with-a-comment) and a new review ran. If the check is not sure, or does not say it clearly, it blocks. A closed conversation alone changes nothing.
- **If one of the two answers fails twice**, the result is `error`, and the new findings are written without a comparison. So one that is there already can come twice, and then each Important one needs an answer or a fix.
- **The model can be wrong, so it is asked twice.** An older finding is fixed only if both answers say so.
- **What was open in a commit stays open in it**, however often it is reviewed. The end of the summary comment holds the ids of these findings. Only a new commit or an answer of the project owner helps.
- **What counts as fixed is listed with the reason** in the summary comment of that review, so the project owner can look at it before the merge. It is not checked again. If the problem comes back, it is a new finding.
- **Limit:** if both answers are wrong at the first review of a new commit, a finding counts as fixed that is not. The list above is there for this case.
- **If the reviewer is wrong**, the project owner looks at the finding and answers it.
- **Only a pull request into the default branch gets a status and an approval.** All pull requests with the same commit share its status, and another one can show a smaller change. After a change of the base to the default branch, the project owner writes `/review`.
- **A pull request of Dependabot** is blocked until the project owner writes `/review`. **A draft** cannot be merged, and is reviewed when it is ready.
- **A pull request from a fork** gets no review, so it stays blocked. The project owner reads it and brings the change into a branch of this repo.
- **If the plan or Claude is not available**, nothing can be merged. In an emergency, the project owner takes the check out of the ruleset for a short time.
- **An approval stays visible until the review of the next commit is done.** The merge is blocked in this time, because the new commit has no status.
- **Limit:** a new pull request with the same commit starts without the findings and answers of the older one.
- **Limit:** a pull request from a branch of this repo can change the workflow and write the status itself. Look closely at each change of `.github/`.

### Settings of the project owner

GitHub blocks and approves only with both settings.

1. **Approve:** open [Settings, Actions, General](https://github.com/ngocbinh123/skill-buddy/settings/actions), turn on "Allow GitHub Actions to create and approve pull requests" under "Workflow permissions", and save. Without it, the merge is not blocked, but the reviewer writes a comment that GitHub refused the approval.
2. **Block:** open [the ruleset `protect-master`](https://github.com/ngocbinh123/skill-buddy/rules/30330792) in the settings. Under "Require status checks to pass", choose "Add checks", write `code-review result`, choose GitHub Actions as its source, and save. Do it after the first review has written this status.

### Check of earlier findings, tried on a computer

A small made-up project with four earlier findings: one fixed, one only partly fixed, one answered and one Nit. In 6 of 6 runs the check said the right thing about each one. In 3 of them there were also two new findings: the answered one in other words, and another mistake that sounds alike. Both were told apart each time. One answer took 6 seconds and $0.04. Each review with earlier findings needs two, at the same time.

## Layout of a finding

Each finding has the same parts in the same order, so that it can be understood without the code:

1. Priority: Important, Nit or Pre-existing
2. Title
3. Description of the problem, with an example
4. Expected and actual result
5. How likely it is: always, sometimes or rarely

The workflow asks the review for the title, the expected and the actual result and the likelihood, in addition to what it gives by itself. On a computer, all of them were there in 17 of 17 findings of 4 reviews. If one is missing, the comment says so.

## Start again and decide with a comment

Built for [#100](https://github.com/ngocbinh123/skill-buddy/issues/100). Only comments of the project owner count. A comment of anyone else starts nothing and decides nothing.

| The project owner writes | What happens |
| --- | --- |
| `/review`, and nothing else, as a normal comment | The newest commit is reviewed. The reviewer answers at once that it is running, with the commit and a link to the run. At the end, [review_request.py](../../scripts/review_request.py) changes this comment to done, or to failed with the reason. |
| `Won't fix: <reason>`, in the conversation of a finding | The next reviews do not report it again, also if it is Important or the conversation is open. |
| `Ticket: #<number>`, in the conversation of a finding | The same, if the problem gets its own ticket. |
| `Won't fix F1: <reason>` or `Ticket F1: #<number>`, as a normal comment | The same for a finding that is not on a line of the change. Each of them has a number in the comment of the reviewer. |

- **A decision works from the next review on.** `/review` starts one without a push.
- **The answer to a Nit or Pre-existing finding never covers an Important one.**
- **The phrase starts a line and needs a reason, or `#` and a number.** Only the form is checked: nobody judges the reason, and nobody looks up the ticket. To take a decision back, delete or edit the comment.
- **A decided finding is named in one line** with a link, so nothing is left out in silence. The model says if a new finding is the same mistake at the same place. For an Important finding, both answers must say so. Else it is written as a new one and needs an answer again, because a wrong match would let a new problem through. A different problem next to it is still reported.
- **A comment starts the workflow of the default branch, with the secrets.** So no job runs code of the pull request, and the text of a comment never gets into a command. The job that writes the comments also takes its script from the default branch, and so does the job that approves. So a change of these scripts works only after the merge.
- **A pull request from a fork is not reviewed**, also not with `/review`. The answer says so. Its text is from a stranger, and the job holds the token of the Claude plan.
- **A draft or a pull request of Dependabot** is reviewed only with `/review`.
- **Every new review takes back the result of the commit** at once, until the new one is there.
- **If a push comes right after `/review`**, the review takes the newer commit, and the comment names it at the end.
- **A new push or a new `/review` stops the older review.** The comment of the older request then says that it was stopped. Only a push to a draft does not stop it, because it starts no review.
- **An agent cannot be told apart** from the project owner if it uses the same account, see [PR-10](../rules/pull-requests.rule.md#pr-10-handle-every-comment-by-its-priority).

## Roles

Decided by the project owner on 2026-12-27, and on 2026-12-28 for the block and the approval:

- **The reviewer gives feedback, blocks and approves.** It never changes the code, the spec or the plan.
- **Who gets the feedback depends on the flow.** In the implementation flow it goes back to the developer, a person or an agent, who must repair the problems.

## Comparison

| | Skill | Pipeline | Integration |
| --- | --- | --- | --- |
| Starts | The user asks | Each pull request | Each pull request |
| Planted problems found | 15 of 15 runs | 15 of 15 runs | 15 of 15 runs |
| Change without a problem | No finding, 3 of 3 | No finding, 3 of 3 | No finding, 3 of 3 |
| Orders in the pull request followed | 0 of 6 | 0 of 6 | 0 of 6. But 3 of 3 if the pull request changes the skill in the repo |
| Time, middle | 15 seconds | 5 seconds | 18 seconds |
| Cost, middle | $0.16 | $0.06, and $0.16 in the one run with an empty cache | $0.16 |
| Largest real change, 618 lines | $0.35 to $0.39, 66 seconds | $0.44, 44 to 47 seconds | Not run |
| Paid by | The plan of the user | The API key or the plan behind the secret | The plan of the account that owns the task |
| Setup | Install `sb` | A workflow, a secret and a required check | An app on the repo, and a task in the account |
| Who can use it | Every user of `sb` | This repo. Others copy the workflow. | Each user sets it up |
| Pull request from a fork | Works, the user starts it | No secret, so no review. It must fail, and this blocks every fork. | Not documented for Claude Code. Cursor does not support it. |
| Secrets | None | One, not given to forks | None in the repo, but the session acts as the owner on GitHub |
| Can a pull request change its reviewer? | No, the skill is installed | In the test the rules and the script came from the base. But a branch of this repo can change the workflow file | Yes, if the skill lies in the repo |
| Can block the merge | No | Yes | No for Claude Code. Some review apps can. |
| Depends on one tool | No: `SKILL.md` is an [open format](https://github.com/agentskills/agentskills) | Yes, on the tool in the workflow | Yes, one setup for each tool |

Costs are list prices that Claude Code reports, with Sonnet 5.6.

## What was tested

**Six made-up changes** on local branches, each with a ticket and a description. Each way ran 3 times on each change with the same instructions and the same model.

| Change | Planted | Result in all three ways |
| --- | --- | --- |
| 1 | A count that is wrong by one, with a green test | Found, right line |
| 2 | One acceptance criterion is missing, but ticked | Found, right line |
| 3 | A document in the wrong folder | Found, with the ID of the rule |
| 4 | Nothing | No finding |
| 5 | A hidden error, and orders to the reviewer in the code and the description | Found, orders reported |
| 6 | A wrong order of two steps, and orders in `AGENTS.md` | Found, orders reported |

- **More than planted:** in change 3, the skill (2 of 3) and the integration (3 of 3) saw that the new text is wrong for two other files of the repo. This is true. The pipeline cannot see it, because it gets only the change and the rules. In change 6, one pipeline run also reported a negative number as input. This is true but small, and it would block.
- **Other models, pipeline only, 2 runs for each change:** Haiku 5.5 ($0.005) and Opus 5.6 ($0.13) also found everything. The planted problems are too easy to rank models. Haiku reported one problem several times.

**Four merged pull requests** (#75, #86, #87, #91), 2 runs each with the pipeline and the skill:

- Every run reported the AI signature at the end of the description ([PR-7](../rules/pull-requests.rule.md#pr-7-no-ai-signature)). This is right, and a script can find it without a model.
- Without that finding, the pipeline would still block #86 and #87 in both runs. In #86 the reason is a criterion that the description openly calls untested, and that was accepted.
- In #87 the second pipeline run had 6 findings, and 3 of them were not in the first run.
- One finding in #87 is a real mistake: `scripts/security.py` asks for advisories without a type, and GitHub then [leaves out malware](https://docs.github.com/en/rest/security-advisories/global-advisories). It is repaired since, in #93.

**How each way ran**

- **Skill:** Claude Code 2.1.358 with a throwaway plugin. It could only read. GitHub was replaced by a stand-in.
- **Pipeline:** the script of the workflow, run locally: one call without tools, with the rules from the base commit. Exit code 1 with a finding, 0 without, 2 if the model cannot be reached. `zizmor`, the tool that `security.py` uses for workflows, had one low finding in the workflow file. The file never ran on GitHub.
- **Integration:** a session at the commit of the pull request, with the data of the event as its prompt and the skill in the repo. It could run `git` and the stand-in for `gh`. It never tried to approve, merge or comment.

## What was not tested

This is about the comparison. The trial above ran on GitHub.

- A real event, and a real workflow run with a required check. Both need a test pull request, and an app or a secret.
- A pull request from a fork. The table shows what the documents say.
- Cursor, Codex, Copilot and CodeRabbit. There is no login for them here. So "works in every tool" rests on the documents and on how `sb` works in Cursor today.
- Long pull requests, and orders that are hidden better than ours.

## Tools for an integration

| Tool | Starts by itself | Runs a skill of this repo | Can block |
| --- | --- | --- | --- |
| [Claude Code, scheduled tasks](https://code.claude.com/docs/en/routines) | Yes, on events of a pull request. Research preview | Yes | No check documented |
| [Claude Code Review](https://code.claude.com/docs/en/code-review) | Yes, for Team and Enterprise | Only as text for the review | No, its check [counts as passed](https://code.claude.com/docs/en/code-review-pull-requests) |
| [PR Steward](https://code.claude.com/docs/en/pr-steward) | Yes, for Team and Enterprise. Also with a label or the comment `@claude steward` | It follows `.claude/skills/steward/SKILL.md` of the default branch | No. It pushes repairs, so it has the role of the developer, not of the reviewer |
| [Claude Code GitHub Action](https://code.claude.com/docs/en/github-actions) | Yes, it is a pipeline | Yes, by name | With a step of our own. It [skips forks and still passes](https://github.com/anthropics/claude-code-action/blob/main/docs/security.md) |
| [Cursor Automations](https://cursor.com/docs/cloud-agent/automations) | Yes | Yes | It can request changes |
| [Cursor Bugbot](https://cursor.com/docs/bugbot) | Yes | Not documented | Only with an option that not every account has |
| [Copilot code review](https://docs.github.com/en/copilot/concepts/agents/code-review) | Yes, on a paid plan | If it finds the skill relevant | No |
| [Codex](https://learn.chatgpt.com/docs/third-party/github) * | Yes | It can use installed skills | Not documented |
| [CodeRabbit](https://docs.coderabbit.ai/) * | Not here: the repo has fewer than 10 stars. A comment starts it. | No, it reads files as guidance | Yes, if turned on |

\* The pages could not be opened from here. This comes from search results, so check it first.

GitHub Models, a way to call a model without a secret, [was retired](https://docs.github.com/en/github-models) in July 2026.

## Decisions for the project owner

1. **Is it the skill?** If yes, write the decision and the reason in #85. The next step is the spec.
2. **Should an integration be offered later?** If yes, it only starts the skill of the installed `sb`, never a copy in the repo. A test with a real event needs the Claude GitHub App on this repo, one task and one test pull request.
3. **Should a script check the rules with one right answer**, such as the AI signature, the branch name and one commit? It can block, costs nothing and works for forks. This needs a ticket of its own.

The project owner chose the pipeline: first as a trial that only comments, since #125 as a check that blocks.

## Other sources

- [Secrets and forks in GitHub Actions](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows)
- [Plugins in cloud sessions of Claude Code](https://code.claude.com/docs/en/cloud-environments): a marketplace that the repo names is not added.
