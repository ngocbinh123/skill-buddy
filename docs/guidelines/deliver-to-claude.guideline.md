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

## Submit to Anthropic's directory

In the [directory](https://claude.ai/directory), people find a plugin without the address of our repo. Only the project owner can submit, with a paid claude.ai plan. The listing belongs to the organization that is selected on claude.ai, so select the personal one first ([docs](https://claude.com/docs/directory/publish)).

1. Release the version. Then check it: `claude plugin validate plugins/<plugin> --profile directory --strict`.
2. Open the [developer portal](https://claude.ai/directory/manage), select **Submit new** and **Plugin bundle**.
3. Fill in the fields:

   | Field | Value |
   | --- | --- |
   | Repository | `ngocbinh123/skill-buddy` |
   | Plugin path | `plugins/<plugin>` |
   | Branch or tag | The tag, for example `<plugin>-v<version>` |

4. Select **Validate**. Fix each finding with **Blocking** in a new version.
5. Answer the questions, then select **Submit for review**.
6. After the checks pass, select **Publish**.

For each new release, change the tag in **Settings**, **Tracked branch or tag** ([docs](https://claude.com/docs/plugins/submit#change-the-tracked-branch-or-tag)).

Not known yet: how long the review takes.
