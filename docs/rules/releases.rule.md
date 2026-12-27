# Releases

**About:** How a merged plugin reaches its users.

**Applies to:** The project owner, and anyone who helps with a release.

**Template:** None

## RELEASE-1: The owner starts every release

**Rule:** A merge into `master` that changes the plugin publishes a beta by itself. A release is published only by the workflow **Release**, and only the project owner starts it. Nobody makes a tag, a release or the branches `stable` and `beta` by hand.

**Why:** A release reaches users and is hard to take back. A beta reaches only people who ask for it.

**Check:** Script

- **Good:** The owner tries the beta, then starts the workflow.
- **Bad:** An agent starts the workflow right after the merge.

## RELEASE-2: Tag

**Rule:** The workflows tag each release with `<plugin>-v<version>` and each beta with `<plugin>-v<version>-beta.<number>`. Never move or reuse a tag.

**Why:** Users with the same version must have the same files.

**Check:** Script

- **Good:** A fix for `sb-v1.0.0` is released as `sb-v1.0.1`.
- **Bad:** Move `sb-v1.0.0` to a newer commit.

## RELEASE-3: One release for every tool

**Rule:** A run of the workflow Release or Beta publishes to every supported tool at once. On `master`, the list of every tool names the branch `stable`. No tool has a step of its own, and no file is changed by hand after a run. A tool that is added later gets its own list in the same form, and the steps of a release stay the same.

**Why:** A step for one tool is forgotten, and its users stay on an old version.

**Check:** Script

- **Good:** The list for Cursor names `stable`, as the list for Claude Code does. The release moves `stable`, and both lead to the new version.
- **Bad:** After each release, someone changes the tag in the list for one tool.

## Reference

### How it works

```mermaid
flowchart TD
    P[Pull request] --> T{Tests}
    T -->|red| X[No merge]
    T -->|green| M[Owner merges into master]
    M --> C{Did plugins/sb change?}
    C -->|no| N[Nothing is published]
    C -->|yes| B["Workflow Beta: tests, then tag and branch beta"]
    B --> O[Owner tries the beta]
    O -->|good| R["Workflow Release: tests, then tag and branch stable"]
```

| Place | Holds | Its lists point to |
| --- | --- | --- |
| `master` | The code of all merged pull requests | `stable`, for every tool |
| `stable` | The last release | Its own tag |
| `beta` | The last beta | Its own tag |

- Users add the marketplace from `master`. In every tool they get what is on `stable`. Whether Cursor accepts a branch there is [not tested yet](../guidelines/deliver-to-cursor.guideline.md#not-known-yet).
- A release holds the files of the last beta. Only the version is different.
- The workflows never write to `master`. The `version` in its manifests is not used and is not changed by hand.
- [scripts/publish.py](../../scripts/publish.py) does the work. The line `Source:` in each published commit names the commit on `master`.
- Published versions do not hold the folder `.github`.
- The first commit of a published branch follows the last release, so nothing is ever pushed with force.

### What the tests check

The check `tests` runs on every pull request, each time code is pushed to it. While it is red, the pull request cannot be merged. The workflows Beta and Release run the same checks again on the files that they publish. The check itself publishes nothing.

| Part | What it finds |
| --- | --- |
| Unit tests in `plugins/sb/tests/` | A mistake in the scripts of the skills, or in the lists of the marketplaces |
| Unit tests in `tests/` | A mistake in `scripts/publish.py`. They publish into a throwaway repo. |
| `claude plugin validate --strict` | A manifest that Claude Code does not accept |

It does not check:

- How well a skill works. That takes the [evals](evals.rule.md) and the owner who tries the beta.
- An install in Cursor.

To run it on your computer, with Claude Code installed: `python3 scripts/publish.py check`

### Add a tool

1. Add its list and its manifest, in the form of the two that exist. The list names `stable`.
2. Add their folder to `MANIFEST_FOLDERS` in [scripts/publish.py](../../scripts/publish.py) and to `LISTS` in [test_marketplace.py](../../plugins/sb/tests/test_marketplace.py).

The workflows and the steps of a release do not change.

How to do a release: [Deliver a plugin to Claude Code](../guidelines/deliver-to-claude.guideline.md#release). The release is the same for every tool.
