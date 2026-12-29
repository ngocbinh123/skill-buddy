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
    P[Pull request] --> T{Tests, security and privacy-copyright}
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

### The release page

Each beta and each release has a page under [Releases](https://github.com/ngocbinh123/skill-buddy/releases) on GitHub. `scripts/publish.py` writes it. A beta is compared with the version before it, a release with the last release.

| Part | Holds |
| --- | --- |
| The list of changes | The title of each commit that changed the plugin |
| New skills | Each skill that the compared version does not have |
| Removed skills | Each skill that only the compared version has |

- A part without a skill is left out.
- A release also names the skills that came with its betas. A skill that is added and removed between two releases is named only in the betas.
- A skill with a new name is one new and one removed skill.
- [The changelog](https://skillbuddy.ngocbinh.dev/changelog) on the web page shows the release pages of `sb`. It reads them from GitHub when a visitor opens it, so nobody updates it by hand.

### The skill catalog

`docs/skill-catalog.md` has one row for each skill, the newest first. It is only on `beta` and `stable`. [scripts/skill_catalog.py](../../scripts/skill_catalog.py) makes the rows. What a skill needs for its row: see [SKILL-10](skills.rule.md#skill-10-every-skill-has-what-the-catalog-needs).

For each beta, the script compares the table of the last published version with the skills, by name, and changes only what differs:

| Skill | What happens to its row |
| --- | --- |
| New | It is added on top. Since is the version of this beta. |
| Other introduction, example or link | Its text changes. Its place and Since stay. |
| Deleted | It is removed. |
| Anything else | It stays as it is. |

- A new name is a deleted skill and a new one.
- A merge that changes only a spec publishes no beta. A new link of the skill comes with the next one.
- A release has the files of the last beta, so `stable` gets the same catalog.
- The catalog on `beta` changes only with the next beta, also after a release.
- If there is no catalog yet, the script reads Since from the tags.

### What the tests check

The check `tests` runs on every pull request, each time code is pushed to it. While it is red, the pull request cannot be merged. The workflows Beta and Release run the same checks again on the files that they publish. The check itself publishes nothing.

| Part | What it finds |
| --- | --- |
| Unit tests in `plugins/sb/tests/` | A mistake in the scripts of the skills, or in the lists of the marketplaces |
| Unit tests in `tests/` | A mistake in the scripts in `scripts/`. The tests of `publish.py` publish into a throwaway repo. |
| What the catalog needs | A skill without a part that the skill catalog needs. The message names the skill and the part. |
| `claude plugin validate --strict` | A manifest that Claude Code does not accept |

It does not check:

- How well a skill works. That takes the [evals](evals.rule.md) and the owner who tries the beta.
- An install in Cursor.
- Security. That is the check `security`.
- Sensitive information, licenses and copied parts. That is the check `privacy-copyright`, see [privacy-copyright.rule.md](privacy-copyright.rule.md).

To run it on your computer, with Claude Code installed: `python3 scripts/publish.py check`

### What the security check finds

The check `security` runs on every pull request, next to `tests`. It has read access only. [scripts/security.py](../../scripts/security.py) does the work. For each finding, the log says what it is, where it is and what to do.

| Part | Tool | What it finds | What blocks the merge |
| --- | --- | --- | --- |
| Secrets | [Betterleaks](https://github.com/betterleaks/betterleaks) | A key, token or password in any commit of the pull request or in its message, also if a later commit deletes it | Every finding |
| Python code | [Bandit](https://github.com/PyCQA/bandit) | An unsafe piece of code in any Python file, such as `eval` or a shell command made from text | Severity `medium` and higher |
| Workflows | [zizmor](https://github.com/zizmorcore/zizmor) | An unsafe workflow: text of a stranger that runs as a command, too many rights, an action that is not pinned to a commit or has a known problem | Severity `medium` and higher |
| Install commands | `security.py` | A command in a workflow or in `dependencies.json` that installs something, but that the check cannot read, such as `npx`, `brew install`, `curl` into a shell, a local path, or a package from another source, such as with `--index-url`. It reads the install commands of npm, pip and go. The check `privacy-copyright` reports the same commands as LIB-3. | Every finding |
| Dependencies | [GitHub Advisory Database](https://github.com/advisories) | Malware, a version with a known problem, or one without an exact version. It reads the packages that the workflows and the `dependencies.json` files install, `scripts/security-requirements.txt`, and the GitHub CLI in `github_cli.py`. | Malware always, a known problem from severity `medium`, and every version that is not exact |

An unsafe dependency blocks every pull request, also one about something else and one that did not add it. Repair the dependency first, in its own pull request. If it is malware, remove the package, do not only change the version.

If a finding is a false alarm, write the reason next to the line and turn off only that finding: `# nosec <ID>` for Bandit, `# zizmor: ignore[<name>]` for zizmor, and `# privacy-copyright: ignore[LIB-3] <reason>` for an install command, at the end of its last line. The last one counts in both checks. The check reads the text of `echo` and a comment behind a command like a command, because it is no shell. If such a text looks like a package without an exact version, only other words help. Write `yarn run <script>` and `pnpm run <script>`, because the check cannot tell `yarn <script>` from an install. The word `run` comes directly after the program, before every option. Every `go run` needs a reason, because it can load modules. The project owner sees both in the review. If a tool or GitHub does not answer, the check is red and says "Not checked". Start it again.

It does not find:

- A secret without a known form, such as a short password in a sentence, or one in the text of the ticket or the pull request. A secret that is found is public already, so revoke it first.
- A problem that nobody has reported yet, or one in the logic of the code.
- A known problem in a dependency that is installed by a command it cannot read, or in a package that an installed package loads by itself.
- What `go install` loads for a local path.
- An install by a tool that the script does not know.
- A script that one command downloads and another one runs, or a `requirements.txt` of the repo that a command changes before the install.
- What the user has installed already, such as Git.
- An unsafe instruction to the model in a skill.
- A new problem in a dependency while there is no pull request.
- A pull request that weakens the check itself. Look closely at each change of `.github/`, `scripts/security.py` and a line that turns off a finding.

To run it on your computer, commit your change, install the three tools as in [security.yml](../../.github/workflows/security.yml), sign in to the GitHub CLI and run: `python3 scripts/security.py`

### Add a tool

1. Add its list and its manifest, in the form of the two that exist. The list names `stable`.
2. Add their folder to `MANIFEST_FOLDERS` in [scripts/publish.py](../../scripts/publish.py) and to `LISTS` in [test_marketplace.py](../../plugins/sb/tests/test_marketplace.py).

The workflows and the steps of a release do not change.

How to do a release: [Deliver a plugin to Claude Code](../guidelines/deliver-to-claude.guideline.md#release). The release is the same for every tool.
