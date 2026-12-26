# Deliver a plugin to Claude Code

**About:** How to get a plugin from this repo to Claude Code users.

**For:** Maintainers. A release starts only when the project owner asks. See [releases.rule.md](../rules/releases.rule.md).

There is nothing to upload. This repo is the marketplace: [.claude-plugin/marketplace.json](../../.claude-plugin/marketplace.json) lists each plugin and the tag that users get.

```mermaid
flowchart LR
    P[Pull request: new version and new tag name] --> M[Merge]
    M --> B[Release branch]
    B --> T[Tag]
    T --> G[GitHub release with what is new]
    G --> I[Install and update as a new user]
```

## Steps

1. In one pull request, change the version in three places. A test compares them.

   | File | Value |
   | --- | --- |
   | `plugins/<plugin>/.claude-plugin/plugin.json` | `version` |
   | `plugins/<plugin>/.cursor-plugin/plugin.json` | `version` |
   | `.claude-plugin/marketplace.json` | `ref`: `<plugin>-v<version>` |

2. Merge it, then follow the [release steps](../rules/releases.rule.md#steps) at once. Between the merge and the tag, the list names a tag that does not exist, so nobody can install the plugin.
3. Write the notes of the release for users: what is new, and what they must do.
4. Test on a clean computer or with an empty `CLAUDE_CONFIG_DIR`. Follow only the `README.md` of the plugin: install, start a skill, and update from the version before.

## What users get

| Case | Result |
| --- | --- |
| Default | No update. Auto-update is off for a marketplace like ours ([docs](https://code.claude.com/docs/en/plugins/install#keep-plugins-updated)). |
| Auto-update turned on by the user | The new version, after a session starts. It is loaded by the next start. |
| The version did not change | No update, also if the files changed |

Tested on 2026-12-26 with a throwaway plugin: after a new release, nothing changed until the user updated the marketplace and the plugin.

## Not used

Anthropic also has a public directory. It needs a paid claude.ai plan and has its own checks ([docs](https://code.claude.com/docs/en/plugins/publish#submit-to-anthropics-directory)). The project owner has not asked for it.
