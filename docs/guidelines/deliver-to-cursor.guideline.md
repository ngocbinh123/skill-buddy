# Deliver a plugin to Cursor

**About:** How to get a plugin from this repo to Cursor users.

**For:** Maintainers. A release starts only when the project owner asks. See [releases.rule.md](../rules/releases.rule.md).

> **Status:** The import from GitHub works, checked on 2026-12-26 with the Cursor CLI. The public marketplace was not tried yet. The steps for the app come from the official Cursor docs, read on 2026-12-24.

A merge publishes a beta at most. Users get a new version only after a release.

```mermaid
flowchart LR
    subgraph X[Merge]
        P[1. Prepare] --> T[2. Test] --> G[3. Merge]
    end
    subgraph Y[Deliver]
        R[4. Release] --> M[5. Deliver to Cursor]
    end
    G -.->|owner starts the release| R
```

## 1. Prepare

Add two files. All fields are in the [plugins reference](https://docs.grok.com/build/agents-window/reference/plugins).

| File | Fields to fill in |
| --- | --- |
| `.cursor-plugin/marketplace.json` | `name`, `owner.name`, and `plugins` with the `name` and `source` of each plugin |
| `plugins/<plugin>/.cursor-plugin/plugin.json` | `name`, `description`, `version` |

## 2. Test on your computer

1. Copy the plugin folder to `~/.cursor/plugins/local/<plugin>`.
2. In Cursor, run **Developer: Reload Window**.
3. Open **Customize** and check that each skill is there once.
4. Type `/<skill>` in the chat and check the result.
5. Delete the copy, or Cursor loads it next to the installed plugin.

Source: [Test plugins locally](https://docs.grok.com/build/agents-window/plugins#test-plugins-locally).

### Test a list before the merge

A change of [.cursor-plugin/marketplace.json](../../.cursor-plugin/marketplace.json) is tested from its own branch, with the [Cursor CLI](https://cursor.com/install) and an account of Cursor:

1. Sign in: `agent login`
2. Remove the marketplace if you have it: `agent plugin marketplace remove ngocbinh123-skill-buddy`
3. Add it from the branch: `agent plugin marketplace add https://github.com/ngocbinh123/skill-buddy --git-ref <branch>`
4. Start a new chat with `agent` and type `/`. The skills of the last release are in the list.
5. Go back: repeat step 2, then step 3 without `--git-ref`.

Only the help of these commands was read. The steps were not run yet.

## 3. Merge

Open a pull request and merge it as usual. The work on the ticket ends here.

## 4. Release

The project owner starts the workflow **Release**, see [Release](deliver-to-claude.guideline.md#release). It is one release for every tool, see [RELEASE-3](../rules/releases.rule.md#release-3-one-release-for-every-tool).

## 5. Deliver to Cursor

Cursor must serve a release, not the latest commit. So the entry in [.cursor-plugin/marketplace.json](../../.cursor-plugin/marketplace.json) names the branch `stable`, which holds the last release. It has the same form as the list for Claude Code: `source` with `git-subdir`, `url`, `path` and `ref`. A test compares both lists.

Never write only a path there. Cursor then looks for the branch `main`, which this repo does not have, and shows "Error loading plugin" ([#41](https://github.com/ngocbinh123/skill-buddy/issues/41)).

| Way | What to do |
| --- | --- |
| GitHub import, suggested for the pilot | Send users the repo link and the [install guide](install-from-cursor.guideline.md) ([docs](https://docs.grok.com/build/agents-window/skills#installing-skills-from-a-repository)) |
| Public marketplace | The plugin must be open source. Ours has the [MIT license](../../LICENSE). Go through the [checklist](https://docs.grok.com/build/agents-window/reference/plugins#submission-checklist). Submit the repo link on the [publish page](https://cursor.com/marketplace/publish) and wait for the review ([docs](https://docs.grok.com/build/agents-window/help/security-and-privacy/marketplace-security)). |
| Team marketplace | An admin of the team imports the repo. Needs a Teams or Enterprise plan ([docs](https://docs.grok.com/build/agents-window/plugins#add-a-team-marketplace)). |

## Update a plugin

Change nothing by hand. The release moves `stable`, and the list on `master` already names it. A beta works in the same way: its branch `beta` holds a list for Cursor that names the tag of that beta. Users then update as in the [install guide](install-from-cursor.guideline.md#update). Cursor also reviews every update in the public marketplace. The docs do not say how to send one in.

## Not known yet

- If Cursor accepts the branch `stable` in `ref`. A test needs an account of Cursor, see [Test a list before the merge](#test-a-list-before-the-merge). What speaks for it: the Cursor CLI 2026.12.23 takes a "branch, tag, or commit" for a marketplace, and it looks up a `ref` among the branches and the tags.
- If **Enable Auto Refresh** of a team marketplace notices a release. It follows the branch that was imported, which is `master`, and a release does not change `master`. Until this is known, the admin selects **Refresh** after a release.
- How a user of the app updates a repo that they imported. In the CLI it is `agent plugin marketplace update <name>`.
- If the public marketplace accepts an entry with a branch, and how long the review takes.
