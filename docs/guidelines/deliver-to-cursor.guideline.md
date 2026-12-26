# Deliver a plugin to Cursor

**About:** How to get a plugin from this repo to Cursor users.

**For:** Maintainers. A release starts only when the project owner asks. See [releases.rule.md](../rules/releases.rule.md).

> **Status:** The import from GitHub works, checked on 2026-12-26 with the Cursor CLI. The public marketplace was not tried yet. The steps for the app come from the official Cursor docs, read on 2026-12-24.

Merging and delivering are two separate things. A merge only puts the files in the repo. It does not deliver anything to users.

```mermaid
flowchart LR
    subgraph X[Merge]
        P[1. Prepare] --> T[2. Test] --> G[3. Merge]
    end
    subgraph Y[Deliver]
        R[4. Release a tag] --> M[5. Deliver to Cursor]
    end
    G -.->|owner asks for a release| R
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

## 3. Merge

Open a pull request and merge it as usual. The work on the ticket ends here.

## 4. Release a tag

Start only when the project owner asks. Follow the [release steps](../rules/releases.rule.md#steps) up to the tag.

## 5. Deliver to Cursor

Cursor must serve the tag, not the latest commit. So the entry in [.cursor-plugin/marketplace.json](../../.cursor-plugin/marketplace.json) names the tag, in the same form as the list for Claude Code: `source` with `git-subdir`, `url`, `path` and `ref`. A test compares both lists.

Never write only a path there. Cursor then looks for the branch `main`, which this repo does not have, and shows "Error loading plugin" ([#41](https://github.com/ngocbinh123/skill-buddy/issues/41)).

| Way | What to do |
| --- | --- |
| GitHub import, suggested for the pilot | Send users the repo link and the [install guide](install-from-cursor.guideline.md) ([docs](https://docs.grok.com/build/agents-window/skills#installing-skills-from-a-repository)) |
| Public marketplace | The plugin must be open source. Ours has the [MIT license](../../LICENSE). Go through the [checklist](https://docs.grok.com/build/agents-window/reference/plugins#submission-checklist). Submit the repo link on the [publish page](https://cursor.com/marketplace/publish) and wait for the review ([docs](https://docs.grok.com/build/agents-window/help/security-and-privacy/marketplace-security)). |
| Team marketplace | An admin of the team imports the repo. Needs a Teams or Enterprise plan ([docs](https://docs.grok.com/build/agents-window/plugins#add-a-team-marketplace)). |

## Update a plugin

Raise `version`, then go through all steps again. Cursor also reviews every update in the public marketplace. The docs do not say how to send one in.

## Not known yet

- How a user of the app updates a repo that they imported. In the CLI it is `agent plugin marketplace update <name>`.
- If the public marketplace accepts an entry with a tag, and how long the review takes.
