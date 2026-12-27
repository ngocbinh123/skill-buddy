# The mode `auto`

This file holds for a run in `auto`. The steps, their order and their checks are the same as in `manual`. The difference: you decide where the instructions say that the user is asked, confirms, chooses or approves. Do not ask the user anything, and do not wait. Say in one line what you decided, and go on.

`auto` holds only if the user named it in this chat, and only for this session. The scripts keep the mode. They refuse an approval before its check has passed, a third change of an approved file, and a pull request that lacks a decision. Do not work around a refusal.

## Who decides

| Where `manual` asks the user | In `auto` |
| --- | --- |
| Questions about an idea, or a gap in the ticket | Take the answer that you would propose. Read the repo first. |
| Requirements and solution | Take your recommendation |
| Text of the ticket, from an idea | Create the one ticket. Naming `auto` with an idea is the yes to it. Leave out passwords, names of customers and other private data, here and in every other file, commit and pull request. |
| An open ticket already covers the idea | `open-tickets` says `own: true`: use that ticket. `own: false`: stop. |
| A skill already covers the idea | Make a ticket to enhance that skill |
| Folder of the result, name of the branch | The rule of the repo, or else your proposal |
| Approval of the spec, the plan and the result | Approve after the check has passed. Findings that are left go along into the next step. |
| A point of the spec or the plan is unclear | Choose. If the file must change, use `change --by model` first. It is then changed, validated and approved again. |
| A new case or test passes before the build | Make it a guard case if it protects behavior that stays. If not, the spec is wrong: change it. |
| A guard case, or a test of behavior that stays, fails before the build | Find out why. The case is wrong for the spec: change the spec. The behavior is broken already: stop. |
| The code and the spec of a skill disagree | Choose which one is right |
| The run of the ticket is on another branch | Switch, if no change that is not committed would be lost or mixed in. If one would be, stop. |
| Projects for the trial | The ones that the user named. If there are none, a copy of the target repo. |
| The result is over the token budget | Accept it or make it smaller |
| The pull request | Naming `auto` is the yes to push this branch and open one pull request. Never merge it. |

## Store each decision

Store a decision when you make it: `run_log.py decide --ticket <number> --session <ID> --point "<what was open>" --choice "<what you chose>" --reason "<why>"`. One line each, in the language of the repo's documents, without private data. The user reads them in the public pull request.

Before a run has started there is no log. Keep the decisions in mind, start the run with `run_log.py start ... --mode auto`, and then store all of them.

An approval after a clean check is no decision to store. Findings that you leave open are one.

`run_log.py decisions --ticket <number> --session <ID>` prints them as lines for the notes of the pull request. Copy each line without a change.

## Stop

Stop only when no decision can replace what is absent:

- A tool that is needed is missing or blocked, or GitHub is not ready.
- There is no idea and no ticket, or the user speaks of a ticket without a number.
- The ticket is incomplete, repeats another open ticket, or belongs to another repo or tool. An open ticket of someone else already covers the idea.
- A check failed for the third time, or an approved spec or plan must change for the third time.
- Behavior that must stay is broken before the build.
- A file or a branch holds work of the user that would be overwritten or mixed in, or a file was changed outside the run.
- A skill of this plugin is not installed or cannot be started.
- It is not clear which run the user means.
- The only way on would break a rule of the skill, for example change an eval to make it pass, or change a real project.

One refusal is no reason to stop: `claim` refuses a new file that you wrote yourself in this chat, because you wrote it before the claim. Delete this file, claim its path, and write it again. Never do this with a file that was there before you started.

Then report and end. Open no pull request. Say the last finished step, the reason, and what the user can do, for example repair it and start again with `auto`, or go on in `manual`. This is a report, not a question.

Never set a count back to 0 by yourself. Only after the user said how to go on: `run_log.py reset --ticket <number> --session <ID> --check <check>`, with `changes` for the count of changes.
