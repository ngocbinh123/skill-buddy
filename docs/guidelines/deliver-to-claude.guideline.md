# Deliver a plugin to Claude Code

**About:** How to get a plugin from this repo to Claude Code users.

**For:** Maintainers. A release starts only when the project owner asks. See [releases.rule.md](../rules/releases.rule.md).

There is nothing to upload. This repo is the marketplace: [.claude-plugin/marketplace.json](../../.claude-plugin/marketplace.json) lists each plugin and points to the branch `stable`, which holds the last release. Nobody types a version or makes a tag.

## Try the beta

After a merge that changes the plugin, the workflow **Beta** publishes the next beta. It takes a few minutes. Then install it as in [Try a beta](try-a-beta.guideline.md).

## Release

1. On GitHub, open **Actions**, select **Release** on the left, then **Run workflow**.
2. Leave the branch on `master` and choose the part of the version to raise:

   | Choice | Use it for | From 0.2.2 to |
   | --- | --- | --- |
   | `patch` | A fix | 0.2.3 |
   | `minor` | Something new | 0.3.0 |
   | `major` | Users must change something | 1.0.0 |

3. Select the green button **Run workflow**. It publishes the last beta. Code that was merged later and has no beta yet is not in it.
4. The notes on the [release page](https://github.com/ngocbinh123/skill-buddy/releases) list the merged changes and name the new and the removed skills. Edit them if users must do something. Use only headings, lists and plain text, because the [changelog](https://skillbuddy.ngocbinh.dev/changelog) shows other Markdown as it was typed.
5. Test with an empty `CLAUDE_CONFIG_DIR`. Follow only the `README.md` of the plugin: install, start a skill, and update from the version before.

## If a workflow fails

| Case | What to do |
| --- | --- |
| A test failed | Nothing was published. Fix it with a pull request. |
| The version is there, but its release page is missing | Start the same workflow again. It adds the page. |
| "There is no new beta" | Nothing changed since the last release |
| "was published after this release was started" | A newer beta came while the release waited. Nothing was released. Try the newer beta, then start a new release. |
| The release was skipped | It was not started by the owner of the repo, or not on `master` |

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
