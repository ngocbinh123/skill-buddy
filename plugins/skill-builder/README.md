# skill-builder

Turn a GitHub issue into a tested skill or agent. You describe what you want in the issue and make the decisions. `skill-builder` writes the spec and the plan, builds, tests and opens the pull request.

> Version 0.1.0 is an early version. It was tested in Claude Code on Linux. It has not been tested in Cursor, on macOS or on Windows yet.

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
claude plugin install skill-builder@skill-buddy
```

Then turn on updates, because Claude Code does not do it for you: start Claude Code, type `/plugin`, open the **Marketplaces** tab, select `skill-buddy` and turn on auto-update.

For Cursor, see [Install a skill in Cursor](https://github.com/ngocbinh123/skill-buddy/blob/master/docs/guidelines/install-from-cursor.guideline.md).

## Use it

1. Open an issue in your repo with three headings: **Goal**, **Scope** and **Acceptance criteria**. For example:

   ```markdown
   ## Goal

   Writers see at once how many notes they have.

   ## Scope

   - A skill that counts the Markdown files in `notes/` and says the number.
   - It never changes a note.

   ## Acceptance criteria

   - [ ] With three notes it says 3.
   - [ ] Without the folder it says 0.
   ```

2. Start Claude Code in your repo and type, with the number of your issue:

   ```text
   build a skill from this ticket: #5
   ```

3. Answer when it asks. It waits for you at four points, and more often only if something is unclear or goes wrong:

   | It shows | You decide |
   | --- | --- |
   | The requirements and possible solutions | Is this what you want, and which solution? |
   | The spec | Approve it, or ask for a change |
   | The plan | Approve it, or ask for a change |
   | The test results | Accept them and agree to the pull request, or ask for a change |

Nothing is pushed before you agree to the pull request, and it never merges. You can stop at any time and type "continue building this skill" later.

In our two trial runs, a small skill took 7 minutes and a larger one 30 minutes. It uses many tokens: see the [benchmark](https://github.com/ngocbinh123/skill-buddy/blob/master/docs/specs/skill-builder/benchmark.md).

## The five skills

`skill-code` starts the others for you. You can also start each one alone.

| Skill | What it does | Say |
| --- | --- | --- |
| `skill-code` | Leads the whole way and builds | "build a skill from this ticket", "làm skill từ ticket này" |
| `skill-brainstorm` | Turns the issue into a spec | "brainstorm a skill from this ticket", "brainstorm skill từ ticket này" |
| `skill-validate` | Checks the spec or the plan | "validate this skill spec", "kiểm tra spec của skill này" |
| `skill-plan` | Splits the spec into small phases | "plan the build of this skill", "lên plan build skill này" |
| `skill-verify` | Tests the result, measures it and opens the pull request | "verify this skill end to end", "chạy thử và đánh giá skill này" |

## What it writes into your repo

- `docs/specs/<name>/`: the spec, the plan, the reports, the benchmark and a log of the run.
- The skill or agent, in the folder that you choose.
- One branch for the issue. Your other changes are not touched and not committed.

## Update

New versions are listed on the [releases page](https://github.com/ngocbinh123/skill-buddy/releases) with what changed.

- **With auto-update:** Claude Code loads the new version when you start it the next time after the download.
- **By hand:** type `/plugin`, open the **Marketplaces** tab, select `skill-buddy` and choose **Update marketplace**. Then restart Claude Code.

## Remove

```bash
claude plugin uninstall skill-builder@skill-buddy
```

The files in your repo stay.

## If it does not work

| Problem | Try this |
| --- | --- |
| It says `BLOCKED` | Do what the reason says, usually install a tool or run `gh auth login` |
| Claude answers without the skill | Type `/skill-builder:skill-code build a skill from this ticket: #5` |
| Something else | [Open an issue](https://github.com/ngocbinh123/skill-buddy/issues) |

License: [MIT](LICENSE).
