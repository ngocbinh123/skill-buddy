# Architecture

> **Status: partly built.** `plugins/sb/`, the marketplace lists, the workflows, the scripts in `scripts/` and `tests/` exist. `manual_install.py`, `repo-brain` and all other plugins are planned. File names marked as planned may change during review.

## Repository structure

The folders for documents are explained in [docs/README.md](../README.md). Each plugin is one self-contained folder. It holds one skill. `sb` is the exception: it holds seven.

```text
skill-buddy/
├── README.md
├── LICENSE
├── AGENTS.md
├── .claude/settings.json                # Claude Code settings: no AI signature
├── docs/                                # see docs/README.md
│   ├── architecture/
│   ├── rules/
│   ├── guidelines/
│   ├── templates/
│   └── specs/<plugin>/
├── .github/workflows/                   # tests, security, privacy-copyright, code review, beta and release
├── scripts/publish.py                   # checks the plugin and publishes it
├── scripts/skill_catalog.py             # makes the rows of the skill catalog
├── scripts/security.py                  # looks for security problems and unsafe dependencies
├── scripts/privacy_copyright.py         # looks for sensitive information, libraries and copied parts
├── scripts/security-requirements.txt    # the tools of security.py, with pinned versions
├── scripts/review_comments.py           # writes the findings of the code review as comments
├── scripts/review_request.py            # answers the comment /review of the owner
├── scripts/review_check.py              # asks if the findings of earlier reviews are fixed
├── scripts/review_result.py             # blocks the merge or approves after the code review
├── tests/                               # unit tests of scripts/
├── manual_install.py                    # planned: list, install and update skills by hand
├── .claude-plugin/marketplace.json      # list of plugins for Claude
├── .cursor-plugin/marketplace.json      # list of plugins for Cursor
└── plugins/                             # sb exists, the others are planned
    └── <plugin>/
        ├── .claude-plugin/plugin.json   # manifest for Claude
        ├── .cursor-plugin/plugin.json   # manifest for Cursor
        ├── skills/<skill>/
        │   ├── SKILL.md                 # instructions, shared by both tools
        │   ├── harness/                 # the six harness layers, one file each
        │   ├── templates/               # copies of the templates that the skill needs
        │   ├── dependencies.json        # pinned dependencies and supported OS
        │   └── scripts/
        │       ├── health_check.py
        │       └── install.py
        ├── assets/                      # logo
        ├── tests/                       # unit tests of the scripts
        └── evals/E<n>-<name>.md         # eval cases, written before the skill
```

`create-ticket` and `estimate-story-point` are small. They have only `SKILL.md`, which holds the six harness layers, and `scripts/`, where `github_cli.py` finds or installs the GitHub CLI.

Plugins do not share code through a common folder. A skill cannot rely on files outside its own folder, because an installed plugin is a separate copy. If two skills need the same script, each one ships its own copy. This also applies to the skills in `sb`. The same is true for templates: a skill ships its own copy, because `docs/templates/` is not there in the repo of a user.

## One source, two tools

Claude and Cursor both use a `skills/<name>/SKILL.md` file inside a plugin. Only the manifest differs. So one folder holds both manifests, and the skill itself is written once.

```mermaid
flowchart TD
    S["plugins/&lt;plugin&gt;/skills/&lt;skill&gt;<br/>SKILL.md, scripts"]
    CM[".claude-plugin/plugin.json"] --> S
    UM[".cursor-plugin/plugin.json"] --> S
    CL["Claude marketplace"] --> CM
    CU["Cursor marketplace"] --> UM
    MS["Manual install script"] --> S
```

- `SKILL.md` must not depend on a feature that only one tool has.
- `design-canvas` is the exception. It is Claude only, so it has no Cursor manifest and is not in the Cursor list.
- There is no build step. If a real difference between the tools appears, we decide then how to handle it.

### What we checked

| Topic | Claude | Cursor |
| --- | --- | --- |
| Plugin manifest | `.claude-plugin/plugin.json`, `name` required ([docs](https://code.claude.com/docs/en/plugins-reference)) | `.cursor-plugin/plugin.json`, `name` required ([schema](https://github.com/cursor/plugins/blob/main/schemas/plugin.schema.json)) |
| Marketplace list | `.claude-plugin/marketplace.json` ([docs](https://code.claude.com/docs/en/plugin-marketplaces)) | `.cursor-plugin/marketplace.json` ([example](https://github.com/cursor/plugins/blob/main/.cursor-plugin/marketplace.json)) |
| Skill path | `skills/<name>/SKILL.md` | `skills/<name>/SKILL.md` ([scaffold guide](https://github.com/cursor/plugins/blob/main/create-plugin/skills/create-plugin-scaffold/SKILL.md)) |
| Required marketplace fields | `name`, `owner.name`, `plugins`. Each entry needs `name` and `source` ([docs](https://code.claude.com/docs/en/plugins/marketplace-reference)) | `name`, `owner.name`, `plugins`. Each entry needs `name` ([docs](https://docs.grok.com/build/agents-window/reference/plugins#marketplace-manifest-fields)) |
| Install | `claude plugin marketplace add <owner>/<repo>`, then `claude plugin install <plugin>@<marketplace>` ([docs](https://code.claude.com/docs/en/plugins/install)) | In the app: **Customize**, **From GitHub Repository** ([docs](https://docs.grok.com/build/agents-window/skills#installing-skills-from-a-repository)). Then **Install**, and choose project or user scope ([docs](https://docs.grok.com/build/agents-window/plugins#installing-plugins)) |
| Update | `claude plugin update <plugin>@<marketplace>`. Auto-update is off by default for our kind of marketplace ([docs](https://code.claude.com/docs/en/plugins/install)) | Team marketplace: **Refresh**, or **Enable Auto Refresh** ([docs](https://docs.grok.com/build/agents-window/plugins#keep-plugins-up-to-date)). Public marketplace: each update is reviewed first ([docs](https://docs.grok.com/build/agents-window/help/security-and-privacy/marketplace-security)). Repo imported by one user: not documented for the app. In the CLI: `agent plugin marketplace update <name>` |
| Serve a tagged version | Yes, with `ref` or `sha` on the plugin entry ([docs](https://code.claude.com/docs/en/plugins/marketplace-reference#plugin-sources)). Tested with a tag | Yes, with the same form of `source` as for Claude: `git-subdir` and `ref`. The docs say only that `source` can be an object. Tested on 2026-12-26 with the CLI. Auto Refresh follows a branch ([docs](https://docs.grok.com/build/agents-window/plugins#keep-plugins-up-to-date)) |
| Files outside the plugin folder | Not copied on install, so a script cannot find them ([docs](https://code.claude.com/docs/en/plugins/loading)). Tested. Exception: a marketplace added from a local path loads in place | Manifest paths must not contain `..` ([docs](https://docs.grok.com/build/agents-window/reference/plugins#submission-checklist)). Reading such files at run time: not documented |
| Both manifests in one folder | Works. Tested | Works. Tested on 2026-12-26 with the CLI. The docs say that Cursor looks for `.cursor-plugin/plugin.json` ([docs](https://docs.grok.com/build/agents-window/reference/plugins#how-resolution-works)) |

Checked on 2026-12-24. The Claude tests used Claude Code 2.1.358 and a throwaway plugin with both manifests:

- `claude plugin validate --strict` passed. Install and update worked, and the version came from the Claude manifest.
- A broken `.cursor-plugin/plugin.json` did not change the validation result, so Claude does not check that file.
- An entry with `ref` set to a tag installed the tagged version, not the newer commit.
- An entry with `ref` set to a branch: users got the new version after the branch moved. Tested on 2026-12-26.
- The installed copy held both manifests and the skill, but not a file that lay next to the plugin folder.

What this means for the design:

- One folder with both manifests stays the plan. It works in both tools.
- Claude users get a new version only when `version` in `.claude-plugin/plugin.json` changes.
- On `master`, the list of every tool names the branch `stable`, which holds the last release. In Cursor a branch was not tried yet. The lists of a published version name its own tag. See [releases.rule.md](../rules/releases.rule.md#how-it-works).
- The Cursor docs moved to `docs.grok.com` and now call the product "Grok Build". The manifest folder is still `.cursor-plugin/`. We keep the name Cursor here until the project owner decides.
- That product also has a terminal version. It reads Claude marketplaces and plugins without setup ([docs](https://docs.grok.com/build/features/skills-plugins-marketplaces#claude-code-compatibility)). We have not tested this.

## First use and health check

Marketplaces do not run our install scripts. The skill does the work on first use. `create-ticket` and `estimate-story-point` have no health check. They need only the GitHub CLI, and `github_cli.py` says if it is absent, not signed in or ready, and installs it after a yes. The rest of this section is about the other skills.

```mermaid
flowchart TD
    A[User starts a skill] --> B[Run the health check]
    B --> C{State}
    C -->|READY| D[Do the task]
    C -->|MISSING| E[List what is missing]
    E --> F{User agrees?}
    F -->|Yes| G[Run the install script]
    G --> K[Run the health check again]
    K --> L{Still MISSING?}
    L -->|No, READY| D
    L -->|No, BLOCKED| I
    L -->|Yes| H{Retry limit reached?}
    H -->|No| G
    H -->|Yes| Z[Stop and ask the user]
    F -->|No| Z
    C -->|BLOCKED| I[Show the reason]
    I --> Z
```

- When several problems exist, the worst state wins: `BLOCKED`, then `MISSING`, then `READY`.
- `AVAILABLE` is not in this diagram. A skill that is not installed cannot check itself. See [Who reports AVAILABLE](#who-reports-available).
- The scripts need Python 3.9+. If Python is not there, the health check cannot run. `SKILL.md` then tells the agent to report `BLOCKED`.
- A dependency that needs `sudo` or an account login is `BLOCKED`, never `MISSING`.

### Who reports AVAILABLE

> **Decided** by the project owner on 2026-12-24. Not built yet.

| Option | For | Against |
| --- | --- | --- |
| **A. Whoever holds the list of skills (chosen)** | It knows skills that are not installed. No skill reads another skill. | Two places: the marketplace and the manual script |
| B. `repo-brain` | One place to ask | Must read the folders of other skills, which breaks [SKILL-1](../rules/skills.rule.md#skill-1-self-contained-skills). Does not help if it is not installed. |
| C. Nobody. Drop the state. | No work | A user of the manual script cannot see what there is to install |

| Who | Reports |
| --- | --- |
| The health check of a skill | `READY`, `MISSING` or `BLOCKED`, for itself only |
| The marketplace, for its users | Plugins that are not installed, in its own words. We build nothing. |
| `manual_install.py`, for manual users | One state per skill |

`manual_install.py` lies in the root of this repo. It is a repo tool, not a skill, so it may read every plugin in its own copy of the repo. For each skill it does this:

- **No manual copy found:** report `AVAILABLE`, or `BLOCKED` if the OS is not supported.
- **Manual copy found:** run the health check of that copy and show its answer.

It does not see marketplace installs. So the reason says "no manual copy found", not "not installed".

### Manual install and update

> **Decided** by the project owner on 2026-12-24. Not built yet.

| Option | For | Against |
| --- | --- | --- |
| **A. Copy to the personal skills folder (chosen)** | One copy for all projects. Never writes to the user's repo. | Cloud sessions do not read this folder |
| B. Copy to the skills folder of the project | The team gets it through Git | Adds our files to the user's repo. One copy to update per repo. |
| C. Add a local copy of this repo as a marketplace | No copy step of our own | It is the marketplace route again, not a manual one |

| Tool | OS | Folder |
| --- | --- | --- |
| Claude Code | macOS, Linux | `~/.claude/skills/<skill>/` |
| Claude Code | Windows | `%USERPROFILE%\.claude\skills\<skill>\` |
| Claude Code, if `CLAUDE_CONFIG_DIR` is set | All | `skills/<skill>/` in that folder |
| Cursor only | macOS, Linux | `~/.cursor/skills/<skill>/` |
| Cursor only | Windows | Not documented. Test it before the script supports it. |

Someone who uses both tools installs for Claude Code only, because Cursor also reads `~/.claude/skills/`. If a skill is already there, `--tool cursor` stops and says so. Otherwise Cursor would find two copies. With `CLAUDE_CONFIG_DIR` set, Cursor may not find the Claude Code copy.

The user gets a copy of this repo, then runs the script from it:

```text
python3 manual_install.py --tool claude              # list the skills and their states; or --tool cursor
python3 manual_install.py --tool claude <plugin>     # install or update one plugin
```

On Windows the Python command can differ. The script copies each folder in `plugins/<plugin>/skills/`, so `sb` gives seven folders. It does not install dependencies. The skill does that on first use, the same as after a marketplace install.

```mermaid
flowchart TD
    A[Run the script for a plugin] --> B{Skill folder exists?}
    B -->|No| C[Copy to a temporary folder]
    B -->|Yes| D{installed.json from this plugin?}
    D -->|No, or the folder is a link| Z[Stop. Change nothing.]
    D -->|Yes| E{Same version?}
    E -->|Yes| Y[Done. Change nothing.]
    E -->|No| C
    C --> F[Swap the folders]
    F --> G[Delete the old copy]
```

- **Update:** get the new version of this repo, then run the same command.
- **`installed.json`:** the script writes it into each copy, with the plugin name and version. It protects a skill of the user that has the same name.
- **Swap:** the temporary folder is next to `skills/`, not in it, so no half copy is ever loaded. If the swap fails, the script puts the old copy back.
- **`.skill-buddy/`:** the script takes no path to a user repo and writes only to the folders above. A test compares `.skill-buddy/` before and after, byte for byte ([SKILL-6](../rules/skills.rule.md#skill-6-updates-never-change-skill-buddy)).
- **Changes made by hand** in an installed copy are lost in an update. Customization belongs in `.skill-buddy/`.
- **Use one route per skill.** If a plugin is also installed from the marketplace, Claude Code loads both copies.

### Dependency file

> **Decided** by the project owner on 2026-12-24. Built in `sb`.

| Option | For | Against |
| --- | --- | --- |
| **A. JSON with the commands in it (chosen)** | The scripts stay the same for every skill. Python 3.9 can read it. | No comments in the file |
| B. JSON with names and versions, commands in Python | Can handle any special case | Each skill needs its own code and tests |
| C. TOML | Easier to read, allows comments | The standard library reads it only [from Python 3.11](https://docs.python.org/3/library/tomllib.html) |

The tools in this example are made up:

```json
{
  "supported_os": ["macos", "linux", "windows"],
  "dependencies": [
    {
      "name": "example-tool",
      "check": ["example-tool", "--version"],
      "version": "1.2.3",
      "install": ["npm", "install", "--global", "example-tool@1.2.3"]
    },
    {
      "name": "npm",
      "check": ["npm", "--version"],
      "min_version": "10.0",
      "help": "Install Node.js, which includes npm."
    },
    {
      "name": "example-tool login",
      "check": ["example-tool", "whoami"],
      "help": "Run: example-tool login"
    }
  ]
}
```

| Field | Required | Meaning |
| --- | --- | --- |
| `supported_os` | Yes | `macos`, `linux`, `windows`. Any other OS is `BLOCKED`. |
| `dependencies` | Yes | Can be an empty list |
| `name` | Yes | Shown to the user |
| `check` | Either this or `script` | Command that must end with exit code 0 |
| `script` | Either this or `check` | Name of a script in the `scripts/` folder of the skill, for a check that needs more than one command. Exit code 0 means `READY`, any other `BLOCKED`. The script says itself what is wrong, so no other field is needed. |
| `version` | With `install` | Pinned version. The check must find exactly this one. |
| `install` | With `check`: either this or `help` | Command that adds the pinned version. Never `sudo`. |
| `min_version` | No, only with `help` | Lowest version, for a tool that the user installs |
| `help` | With `check`: either this or `install` | What the user must do |

- **State:** if a check fails, a dependency with `install` is `MISSING`, and one with `help` is `BLOCKED`. No field for the state is needed.
- **Version:** the first number with a dot in the output of `check`, such as `1.2.3`.
- **Another version is installed:** also `MISSING`. The question to the user shows the version found and the pinned one, because the install can replace it.
- **Commands** are lists, run without a shell ([CODE-9](../rules/coding.rule.md#code-9-safe-input)). The script finds the full path of the program first, because on Windows it can be a `.cmd` file.
- **Python** is not in the file. `health_check.py` checks its own interpreter first.
- **Order:** checks and installs run from top to bottom.

### What we checked for these decisions

| Fact | Source or test | Result |
| --- | --- | --- |
| Personal skills folder of Claude Code | [Skills docs](https://code.claude.com/docs/en/skills#where-skills-live), [folder docs](https://code.claude.com/docs/en/claude-directory) for Windows | Documented. Tested on Linux only. |
| `CLAUDE_CONFIG_DIR` also moves `skills/` | Test with a demo skill, Claude Code 2.1.358 on Linux | Yes |
| Cloud sessions do not read the personal folder | [Skills docs](https://code.claude.com/docs/en/skills) | Documented |
| Claude Code lists plugins that are not installed | [Command docs](https://code.claude.com/docs/en/plugins/cli-reference), and `claude plugin list --available --json` with a demo marketplace | Yes. It does not see manual copies. |
| The same skill from both routes | Same test | Both load, as `/<skill>` and `/<plugin>:<skill>` |
| Swap of folders, run twice | Small Python test on Linux | Old files are gone, `.skill-buddy/` is unchanged |
| Reading versions with one pattern | Small Python test on Linux with `node`, `npm` and `git` | Works |
| TOML needs Python 3.11 | The linked Python docs could not be opened | Not verified |
| Everything above on macOS and Windows | None | Not verified |
| Cursor reads `~/.cursor/skills/`, and also `~/.claude/skills/` | [Cursor docs](https://docs.grok.com/build/agents-window/skills) | Documented. Not tested in the app. |
| Cursor with two copies of one skill, or with `CLAUDE_CONFIG_DIR` set | None | Not verified |

<a id="how-skill-builder-works"></a>

## How sb works

`skill-cook` leads the flow. It starts four other skills in order and does the build itself. `create-ticket` is also in the plugin, but not part of this flow: it turns a request into a ticket, see its [spec](../specs/create-ticket/spec.md). The same is true for `estimate-story-point`, which gives a ticket its story points, see its [spec](../specs/estimate-story-point/spec.md). Each of the five skills of the flow writes a file in the target repo, and the next one reads it. The skills never read each other's folders, with one exception: to start a skill in a tool that has no way for it, such as Cursor, a script of `skill-cook` prints the `SKILL.md` of that skill. Each one can also be started alone.

The diagram shows the mode `manual`. In `auto` the steps and the checks are the same, but the model answers where the diagram asks the user, and it stops and reports where the diagram stops and asks. A script keeps the mode and refuses an approval by the model in `manual`, or before the check has passed. The details are in the [spec](../specs/sb/spec.md#modes).

```mermaid
flowchart TD
    I[Idea] --> Q[skill-brainstorm: ask, show summary and ticket text]
    Q --> QY{User says yes?}
    QY -->|No| Q
    QY -->|Yes, create the ticket| S
    T[Ticket on the board] --> A[skill-brainstorm: check the ticket]
    A --> A1{Ticket complete?}
    A1 -->|No| T
    A1 -->|Yes| S[Write or update spec.md]
    S --> C[skill-validate]
    C --> V{Verdict}
    V -->|NO-GO| S
    V -->|GO| U1{User approves the spec?}
    U1 -->|No| S
    U1 -->|Yes| B[skill-plan]
    B --> W[skill-validate: check the plan]
    W -->|NO-GO| B
    W -->|GO| U2{User approves the plan?}
    U2 -->|No| B
    U2 -->|Yes| D[skill-cook: write the evals and tests for a phase]
    D --> D1[Run them: what is new fails, what stays passes]
    D1 --> D2[Build the phase until its evals and tests pass]
    D2 --> D3[Clean up the files of the phase, run the evals and tests again]
    D3 -->|next phase| D
    D3 -->|all phases done| E[skill-verify: run all evals]
    E --> R[Try it on real projects and measure]
    R --> F{Works as the spec says?}
    F -->|Yes| U3{User accepts and agrees to a pull request?}
    U3 -->|Yes| G[Open the pull request]
    U3 -->|No, change the result| D
    U3 -->|No, change the spec| S
    F -->|No| H{Retry limit reached?}
    H -->|No| D2
    H -->|Yes| Z[Stop and ask the user]
```

| Skill | Reads | Writes |
| --- | --- | --- |
| `skill-brainstorm` | The idea or the ticket, and the current `spec.md` if there is one | `spec.md`, for a skill or an agent |
| `skill-validate` | `spec.md`, later `plan.md` | `validation.md`, later `plan-validation.md`. Each problem comes with a fix. The spec and the plan stay as they are. |
| `skill-plan` | An approved `spec.md` with a GO verdict | `plan.md` |
| `skill-cook` | All files of the run, to find the next step. For the build, an approved `plan.md` | The evals, then the skill or agent |
| `skill-verify` | `spec.md`, the evals and the built result | `benchmark.md`, then the pull request after the user agrees, or in `auto`. It never edits the skill. |

- With only an idea, `skill-brainstorm` asks until requirements and use cases are clear, and creates the ticket after a yes, or in `auto`. With an incomplete ticket it stops and says what is missing.
- `skill-validate` checks three things: quality and harness, security, and whether the spec is clear enough to plan.
- Finding no problems is a valid result. It must not invent issues to fill a report.
- `skill-plan` checks its own plan with a script: every spec item has a phase that builds it, and every phase is small.
- The report and the plan belong to one exact version of the spec. If the spec changes, both are out of date and the next skill refuses them.
- After each step, a script reads the files and names the next one. So a run can stop and go on later. Each of the five skills adds its step to `run.json`. See the [spec](../specs/sb/spec.md#scope).
- `skill-cook` and `skill-verify` must work in both Claude and Cursor, so they do not depend on another vendor's skill.
- An agent gets the same process as a skill. The spec says which of the two is built.

### Spec as the single source of truth

`spec.md` says what the skill does and why. The plan, the evals and the code all follow from it.

```mermaid
flowchart LR
    N[New ticket: enhance a skill] --> S[Read spec.md]
    S --> L[Trace the logic in the evals and the code]
    L --> U[Update spec.md]
    U --> P[Validate, plan, build, verify]
    P --> M[Compare with the last benchmark.md]
```

If the code and the spec disagree, stop and ask the user which one is right. In `auto` the model chooses and gives the reason. Then fix the other one.

### Benchmark

`benchmark.md` records what happened when the skill ran on real projects. It is the baseline for the next enhancement.

| Recorded | Example of what it answers |
| --- | --- |
| Skill version, tool and model | What was measured? |
| Type and size of the project | What was it tried on? |
| Result against the spec | Did it work as expected? |
| Retries and user corrections | How much help did it need? |
| Tokens used | Is it within budget? Is it better than last time? |

This repo is public. `benchmark.md` never names a private project and never includes its code or data.

## Repo-specific customization

The user's repo holds all customization. Planned layout:

```text
<user repo>/
└── .skill-buddy/
    ├── profile.md             # what this repo is: stack, structure, commands
    ├── rules.md               # custom rules for all skills
    ├── skills/<skill>.md      # custom rules for one skill
    └── lessons/
        ├── proposed/          # waiting for the user; skills ignore these
        └── approved/          # in effect
```

Every file is optional. A skill works without them and uses its defaults.

```mermaid
flowchart LR
    subgraph R["User repo: .skill-buddy/"]
        P[profile.md]
        G[rules.md]
        K["skills/&lt;skill&gt;.md"]
        L[lessons/approved/]
        X[lessons/proposed/]
    end
    P --> S[Running skill]
    G --> S
    K --> S
    L --> S
    X -. ignored .-> S
    D[Skill defaults] --> S
```

When two sources disagree, the higher one wins:

1. The skill's constraints and railguards. Nothing in the repo can turn them off.
2. The user's current request.
3. `skills/<skill>.md`
4. `rules.md`
5. Approved lessons
6. The skill's defaults

`profile.md` holds facts, not rules, so it is not in this list.

Constraints and railguards come first for a safety reason. `.skill-buddy/` arrives with the repo, so a cloned repo may contain text written by a stranger.

### Who may write here

| Actor | `.skill-buddy/` |
| --- | --- |
| The user | Read and write |
| `repo-brain` | Read and write, only when the user asks or agrees |
| Every other skill | Read only |
| Installers and updates | No access |

## Second brain

> **Planned.** `repo-brain` is not built yet. The five skills of `sb` that build already read `.skill-buddy/` if it exists.

```mermaid
stateDiagram-v2
    [*] --> Proposed: repo-brain turns feedback into a lesson
    Proposed --> Approved: user approves
    Proposed --> Rejected: user rejects
    Approved --> Retired: user removes it
    Rejected --> [*]
    Retired --> [*]
```

- One lesson is one Markdown file. It holds the lesson, the reason, and the skills it applies to.
- The folder is the state. Approving a lesson moves its file from `proposed/` to `approved/`. A script does the move, so AI never decides what is approved.
- Saving a proposal and approving it are two decisions. The user can make both at once.
- Open question: a cloned repo can already have files in `approved/`. How the user comes to trust them is not decided yet. See the [repo-brain spec](../specs/repo-brain/spec.md#open-questions).
- Rejecting or retiring a lesson deletes its file. If it was committed, Git keeps the history.
- Lessons stay in the user's repo. skill-buddy does not collect them.

```mermaid
sequenceDiagram
    actor U as User
    participant S as Any skill
    participant B as repo-brain
    participant F as .skill-buddy/
    U->>S: Give feedback on the result
    U->>B: Ask to remember the feedback
    B->>U: Show the lesson and ask to save it
    U->>B: Agree to save
    B->>F: Write lessons/proposed/
    B->>U: Ask to put it into effect
    U->>B: Approve the lesson
    B->>F: Move to lessons/approved/
    Note over S,F: Next run
    S->>F: Read approved lessons
    S->>U: Work that follows the lesson
```
