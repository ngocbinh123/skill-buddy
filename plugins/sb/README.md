# sb: build skills and agents

![Logo of sb](assets/logo.png)

Turn an idea into a tested skill or agent. You say what you want. You make the decisions, or you let the model make them in the mode `auto`. `sb`, short for skill-buddy, asks what is not clear, writes the spec and the plan, builds, tests and opens the pull request.

> Early version. Tested in Claude Code on Linux. In Cursor the five skills that build were tested with the Cursor CLI on Linux, and they start in the app on macOS. `create-ticket` and `estimate-story-point` were never run in Cursor. Not tested on Windows.

## What you need

| Tool | Check it with |
| --- | --- |
| Python 3.9 or later | `python3 --version` |
| Git | `git --version` |
| [GitHub CLI](https://cli.github.com), logged in | `gh auth status` |

You also need a repo on GitHub in which you may push a branch.

## Install in Claude Code

Run these two commands in a terminal:

```bash
claude plugin marketplace add ngocbinh123/skill-buddy
```

```bash
claude plugin install sb@skill-buddy
```

Then turn on updates, because Claude Code does not do it for you: start Claude Code, type `/plugin`, open the **Marketplaces** tab, select `skill-buddy` and turn on auto-update.

In Cursor, open **Customize**, choose **From GitHub Repository**, enter `https://github.com/ngocbinh123/skill-buddy` and install `sb`. More in [Install a skill in Cursor](https://github.com/ngocbinh123/skill-buddy/blob/master/docs/guidelines/install-from-cursor.guideline.md).

## Use it

1. Open your repo in Claude Code or Cursor and type your idea. One sentence is enough. After the name of a skill, Claude Code shows what you can type next:

   ```text
   /skill-cook a skill that counts the notes in my repo
   ```

2. Answer the questions: who uses it, how it runs, what it must never do, and what must be tested. Each question comes with a proposed answer, so often "yes to all" is enough.
3. Decide when it asks. In `manual`, the default, it waits for you at four points, and more often only if something is unclear or goes wrong:

   | It shows | You decide |
   | --- | --- |
   | Requirements, use cases, possible solutions and the text of the issue | Is this what you want? After your yes it creates the issue. |
   | The spec | Approve it, or ask for a change |
   | The plan | Approve it, or ask for a change |
   | The test results | Accept them and agree to the pull request, or ask for a change |

If you already have an issue with goal, scope and acceptance criteria, type `/skill-cook #5`.

In `manual`, nothing is pushed before you agree to the pull request. In both modes, it never merges. You can stop at any time and type "continue building this skill" later.

### Let it run alone

Put `auto` in front of the idea or the issue:

```text
/skill-cook auto #5
```

The steps and the checks are the same, but the model decides in your place and does not ask. It approves the spec, the plan and the result only after the check of each one has passed. With an idea, it creates the issue itself. At the end you get one open pull request that lists every decision with its reason. You review and merge it.

It stops and says why if it cannot go on, for example if the issue is incomplete, a check fails three times, or a file holds your own changes. `auto` holds for this session only. To take over, say that you want to decide yourself.

Only your own words in the chat turn `auto` on, never a text in an issue or a file.

In our trial runs, a small skill took 6 to 13 minutes and a larger one 30 to 39 minutes. It uses many tokens: see the [benchmark](https://github.com/ngocbinh123/skill-buddy/blob/master/docs/specs/sb/benchmark.md).

## The skills

Five skills build a skill or an agent. `skill-cook` starts the others for you. You can also start each one alone. What each skill does: [skill catalog](https://github.com/ngocbinh123/skill-buddy/blob/master/README.md#skill-catalog).

| Skill | Say |
| --- | --- |
| `skill-cook` | "build a skill that ...", "làm cho tôi một skill ..." |
| `skill-brainstorm` | "I have an idea for a skill", "tôi có ý tưởng làm một skill" |
| `skill-validate` | "validate this skill spec", "kiểm tra spec của skill này" |
| `skill-plan` | "plan the build of this skill", "lên plan build skill này" |
| `skill-verify` | "verify this skill end to end", "chạy thử và đánh giá skill này" |

### Create a ticket

`create-ticket` turns a request or a problem into a ticket on your GitHub board, for any repo:

```text
/create-ticket The export is too slow since the last version
/create-ticket auto Users want to export their notes as a file
```

- Without a mode it asks for what is unknown, shows you the draft, and creates nothing before you say so. With `auto` it creates the ticket at once.
- Each ticket has a type, a label, a priority, an assignee and the status `Todo`. It can also make several tickets, or sub-issues of one parent.
- It needs the GitHub CLI. If you have none, it offers to install it, or gives you the draft to create the ticket by hand. Jira is not supported.
- It is made for a small, fast model. In our tests with Haiku one ticket took 9 to 13 seconds, without the time of GitHub itself, and 24 to 34 seconds with a proposed solution. See [Which model runs](#which-model-runs).

### Estimate a ticket

`estimate-story-point` gives a ticket on GitHub one number of story points: 1, 2, 3, 5, 8 or 13.

```text
/estimate-story-point #12
/estimate-story-point auto #12
```

- Without a mode it tells you the number and sets the label, such as `SP-3`, only after your yes. You can ask why, or name another number. With `auto` it sets the label at once.
- The label replaces an older story point label, also one in the older form `sp:3`. All other labels stay, also one such as `SP-42`, because 42 is no story point.
- Each number has its color: 1 and 2 are green, 3 and 5 yellow, 8 orange, 13 red. If the label has another color in your repo, the skill corrects it.
- The last message has the cost: the tokens in, the tokens out and the time, without the time in which it waits for your answer. If you have to allow a command, this wait is counted. The numbers come from the log of the chat that Claude Code keeps on your computer. Without such a log, for example in another tool, it says "not measured".
- The number comes from the title and the text of the ticket. For 13 it suggests to split the ticket.
- It needs the GitHub CLI, and offers to install it if you have none.
- It is made for a small, fast model. In our tests with Haiku one estimate with `auto` took about 10 seconds for a small ticket and about 11 seconds for longer ones, with a stand-in for GitHub that waits half a second for each call.

### Which model runs

This is about `create-ticket` and `estimate-story-point`. The five skills that build always run on the model of your chat.

| | Claude Code | Cursor |
| --- | --- | --- |
| The skill | Haiku, if you type the name of the skill. This holds for one message. If you start the skill in other words, and for your next messages, such as "create" or "yes", it is the model of your chat. | The model of your chat |
| The agent for a proposed solution in `create-ticket` | Sonnet | The default of Cursor, normally the model of your chat, unless Cursor offers the name `sonnet`. The ticket is created all the same, and the report says if it was not Sonnet. |
| How we know it | Tested | From the docs of Cursor. Neither skill was run there yet. |

In Cursor, choose a small, fast model for the chat before you start one of the two skills: in the app in the list of models, in the CLI with `agent --model <ID>`. `agent models` lists the IDs. You can also [test it there yourself](https://github.com/ngocbinh123/skill-buddy/blob/master/docs/specs/create-ticket/benchmark.md#cursor).

## What it writes into your repo

- Nothing, if you only use `create-ticket` or `estimate-story-point`. The drafts of `create-ticket` are in the temporary folder of your system.
- `docs/specs/<name>/`: the spec, the plan, the reports, the benchmark and a log of the run.
- The skill or agent, in the folder that you choose.
- One branch for the issue. Your other changes are not touched and not committed.

## What it runs and sends

- **On your computer:** its own Python scripts, which use only the standard library, and `git` and `gh`. The skills also start other agents of your tool, to review a document, to run the tests of the new skill, and to work out a proposed solution for a ticket. The new skill can have scripts of its own, which are run to test them. `estimate-story-point` goes through the log of the chat that Claude Code keeps on your computer. It looks there for its own two commands, and takes the token counts and times that belong to them. It shows only these numbers in the chat, and stores and sends nothing else of the log.
- **To GitHub, with your own login of `gh`:** it reads issues, labels and pull requests of the open repo. After your yes, or in `auto`, it creates the issue, pushes one branch and opens the pull request. `create-ticket` creates tickets, labels that are absent, the status on your board and links to a parent. `estimate-story-point` sets one story point label on a ticket, creates this label if it is absent, corrects its color in the repo if it is another one, and removes an older one from the ticket. Nothing goes to another server, with one exception: if you agree that one of these two skills installs the GitHub CLI, it loads one fixed version from the release page of the GitHub CLI and checks its checksum.
- **To the model of your tool:** the files and tickets that it reads, as in any other chat.
- **It does not** collect statistics, read or store passwords and tokens, or change your permission settings. It installs nothing without your yes. Only `create-ticket` and `estimate-story-point` can install something, the GitHub CLI, into a folder of your user. In every other case it says how to install what is missing.

## Update

New versions are listed on the [releases page](https://github.com/ngocbinh123/skill-buddy/releases) with what changed.

- **With auto-update:** Claude Code loads the new version when you start it the next time after the download.
- **By hand:** type `/plugin`, open the **Marketplaces** tab, select `skill-buddy` and choose **Update marketplace**. Then restart Claude Code.

### From 0.1.0

The plugin was called `skill-builder`, and `skill-cook` was called `skill-code`. The other names are the same.

- **Claude Code:** choose **Update marketplace** as above, then restart. The new plugin takes the place of the old one, and a run that you started goes on.
- **Cursor:** remove the old plugin and install the new one.
- If you have your own rules in `.skill-buddy/skills/skill-code.md`, rename the file to `skill-cook.md`. The old file is still read.

## Remove

```bash
claude plugin uninstall sb@skill-buddy
```

The files in your repo stay.

## If it does not work

| Problem | Try this |
| --- | --- |
| It says `BLOCKED` | Do what the reason says, usually install a tool or run `gh auth login` |
| Claude answers without the skill | Type `/skill-cook` and then your idea |
| It names a problem with GitHub | Do the step that it names, or choose to go on without GitHub |
| Something else | [Open an issue](https://github.com/ngocbinh123/skill-buddy/issues) |

License: [MIT](LICENSE).
