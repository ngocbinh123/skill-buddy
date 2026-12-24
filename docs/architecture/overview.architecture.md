# Architecture

> **Status: proposal.** None of this is built yet. File names marked as planned may change during review.

## Repository structure

The folders for documents are explained in [docs/README.md](../README.md). Each plugin is one self-contained folder. It holds one skill. `skill-builder` is the exception: it holds five.

```text
skill-buddy/
├── README.md
├── AGENTS.md
├── docs/                                # see docs/README.md
│   ├── architecture/
│   ├── rules/
│   ├── guidelines/
│   ├── templates/
│   └── specs/<plugin>/
├── .claude-plugin/marketplace.json      # planned: list of plugins for Claude
├── .cursor-plugin/marketplace.json      # planned: list of plugins for Cursor
└── plugins/                             # planned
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
        └── evals/E<n>-<name>.md         # eval cases, written before the skill
```

Plugins do not share code through a common folder. A skill cannot rely on files outside its own folder, because an installed plugin is a separate copy. If two skills need the same script, each one ships its own copy. This also applies to the five skills in `skill-builder`. The same is true for templates: a skill ships its own copy, because `docs/templates/` is not there in the repo of a user.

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
| Update | `claude plugin update <plugin>@<marketplace>`. Auto-update is off by default for our kind of marketplace ([docs](https://code.claude.com/docs/en/plugins/install)) | Team marketplace: **Refresh**, or **Enable Auto Refresh** ([docs](https://docs.grok.com/build/agents-window/plugins#keep-plugins-up-to-date)). Public marketplace: each update is reviewed first ([docs](https://docs.grok.com/build/agents-window/help/security-and-privacy/marketplace-security)). Repo imported by one user: not documented |
| Serve a tagged version | Yes, with `ref` or `sha` on the plugin entry ([docs](https://code.claude.com/docs/en/plugins/marketplace-reference#plugin-sources)). Tested with a tag | Not documented. Auto Refresh follows a branch ([docs](https://docs.grok.com/build/agents-window/plugins#keep-plugins-up-to-date)) |
| Files outside the plugin folder | Not copied on install, so a script cannot find them ([docs](https://code.claude.com/docs/en/plugins/loading)). Tested. Exception: a marketplace added from a local path loads in place | Manifest paths must not contain `..` ([docs](https://docs.grok.com/build/agents-window/reference/plugins#submission-checklist)). Reading such files at run time: not documented |
| Both manifests in one folder | Works. Tested | Not tested. The docs say only that Cursor looks for `.cursor-plugin/plugin.json` ([docs](https://docs.grok.com/build/agents-window/reference/plugins#how-resolution-works)) |

Checked on 2026-12-24. The Claude tests used Claude Code 2.1.358 and a throwaway plugin with both manifests:

- `claude plugin validate --strict` passed. Install and update worked, and the version came from the Claude manifest.
- A broken `.cursor-plugin/plugin.json` did not change the validation result, so Claude does not check that file.
- An entry with `ref` set to a tag installed the tagged version, not the newer commit.
- The installed copy held both manifests and the skill, but not a file that lay next to the plugin folder.

What this means for the design:

- One folder with both manifests stays the plan. The Cursor half must be tested in the app before the first plugin is built.
- Claude users get a new version only when `version` in `.claude-plugin/plugin.json` changes.
- Open question: [RELEASE-2](../rules/releases.rule.md#steps) expects the Cursor marketplace to serve the tag. We found no documented way to do that.
- The Cursor docs moved to `docs.grok.com` and now call the product "Grok Build". The manifest folder is still `.cursor-plugin/`. We keep the name Cursor here until the project owner decides.
- That product also has a terminal version. It reads Claude marketplaces and plugins without setup ([docs](https://docs.grok.com/build/features/skills-plugins-marketplaces#claude-code-compatibility)). We have not tested this.

## First use and health check

Marketplaces do not run our install scripts. The skill does the work on first use.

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
- `AVAILABLE` is not in this diagram. A skill that is not installed cannot check itself. Which part of skill-buddy reports it is an open question.
- The scripts need Python 3.9+. If Python is not there, the health check cannot run. `SKILL.md` then tells the agent to report `BLOCKED`.
- A dependency that needs `sudo` or an account login is `BLOCKED`, never `MISSING`.

## How skill-builder works

Five skills run in order. Each one writes a file in the target repo, and the next one reads it. The skills never read each other's folders.

```mermaid
flowchart TD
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
    B --> U2{User approves the plan?}
    U2 -->|No| B
    U2 -->|Yes| D[skill-build: write the evals for a phase]
    D --> D1[Run them: new cases fail, guard cases pass]
    D1 --> D2[Build the phase until its evals pass]
    D2 -->|next phase| D
    D2 -->|all phases done| E[skill-verify: run all evals]
    E --> R[Try it on real projects and measure]
    R --> F{Works as the spec says?}
    F -->|Yes| U3{User accepts and agrees to a pull request?}
    U3 -->|Yes| G[Open the pull request]
    U3 -->|No| Z[Stop and ask the user]
    F -->|No| H{Retry limit reached?}
    H -->|No| D2
    H -->|Yes| Z
```

| Skill | Reads | Writes |
| --- | --- | --- |
| `skill-brainstorm` | The ticket, and the current `spec.md` if there is one | `spec.md`, for a skill or an agent |
| `skill-validate` | `spec.md` | `validation.md`. Each problem comes with a fix. The spec stays as it is. |
| `skill-plan` | An approved `spec.md` with a GO verdict | `plan.md` |
| `skill-build` | An approved `plan.md` | The evals, then the skill or agent |
| `skill-verify` | `spec.md`, the evals and the built result | `benchmark.md`, then the pull request after the user agrees. It never edits the skill. |

- Without a complete ticket, `skill-brainstorm` stops. It says what is missing.
- `skill-validate` checks three things: quality and harness, security, and whether the spec is clear enough to plan.
- Finding no problems is a valid result. It must not invent issues to fill a report.
- `skill-plan` checks its own plan with a script: every spec item has a phase that builds it, and every phase is small.
- The report and the plan belong to one exact version of the spec. If the spec changes, both are out of date and the next skill refuses them.
- `skill-build` and `skill-verify` must work in both Claude and Cursor, so they do not depend on another vendor's skill.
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

If the code and the spec disagree, stop and ask the user which one is right. Then fix the other one.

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
