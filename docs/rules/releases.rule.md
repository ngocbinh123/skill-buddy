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
| `master` | The code of all merged pull requests | `stable` for Claude Code, the tag of a release for Cursor |
| `stable` | The last release | Its own tag |
| `beta` | The last beta | Its own tag |

- Users add the marketplace from `master`. In Claude Code they get what is on `stable`. In Cursor they get a new release after [the tag in the list is changed](../guidelines/deliver-to-cursor.guideline.md#update-a-plugin).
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

How to do it: [Deliver a plugin to Claude Code](../guidelines/deliver-to-claude.guideline.md).
