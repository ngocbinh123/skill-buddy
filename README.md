# skill-buddy

Your AI teammates for Claude and Cursor: installable skills that automate the development workflow, from requirements and design to code and testing, tailored to your repo.

**[See what sb does and how it is built](https://skillbuddy.ngocbinh.dev/)**

> **Status: early stage.** `sb` is released for Claude Code. It also runs in Cursor. Everything else below is a plan. To use it now, read its [README](plugins/sb/README.md).

## Vision

- Automate the full workflow: requirements, design, code, testing.
- Let users customize every skill to match their own repo.
- Turn user feedback into lessons that improve the skills. A lesson takes effect only after the user approves it.
- Balance quality and performance. Every skill has evals and a token budget.

### First target: skills that build skills

The first skill set is `sb`. It takes an idea or a ticket for a skill or an agent and carries it to a tested pull request. It combines spec-driven development (SDD) and test-driven development (TDD).

```mermaid
flowchart LR
    I[Idea] --> A["Brainstorm<br/>ask, make or check the ticket, write the spec"]
    T[Ticket] --> A
    A --> C[Validate the spec]
    C -->|NO-GO| A
    C -->|GO, user approves| B[Plan]
    B --> G2[Validate the plan]
    G2 -->|NO-GO| B
    G2 -->|GO, user approves| D["Build<br/>evals first"]
    D --> E["Verify<br/>evals, then real projects"]
    E -->|fail| D
    E -->|pass, user agrees| F[Pull request]
    F -.->|owner asks| G[Release]
```

After a pilot on Claude and Cursor, `sb` is used to build the rest of the catalog.

### Second target: a mobile app

| Outcome | Skills involved |
| --- | --- |
| Build a mobile app project | `dev-react-native` |
| Design a prototype that follows Google's Material Design | `design-figma` |
| Implement features and test them end to end | `dev-react-native`, then `qc-automation` |

```mermaid
flowchart LR
    B["repo-brain<br/>repo profile and rules"] --> D["design-figma<br/>prototype"]
    D -->|user approves| V["dev-react-native<br/>project and features"]
    V --> Q["qc-automation<br/>end-to-end tests"]
    Q -->|tests fail| V
    Q -->|tests pass| R[User reviews the result]
    R -.->|feedback| B
```

## Skill catalog

| Area | Skill | Purpose | Status |
| --- | --- | --- | --- |
| Core | `repo-brain` | Repo profile, custom rules, second brain | Planned |
| Builder | `sb` | Build skills and agents, from idea or ticket to tested pull request | [Released](https://github.com/ngocbinh123/skill-buddy/releases) |
| Design | `design-figma` | Design with Figma | Planned |
| Design | `design-canvas` | Design with Claude Design (Claude only) | Planned |
| Design | `design-pen` | Design with Pencil `.pen` files | Planned |
| Developer | `dev-web` | Web development | Planned |
| Developer | `dev-android` | Android development | Planned |
| Developer | `dev-ios` | iOS development | Planned |
| Developer | `dev-react-native` | React Native development | Planned |
| Developer | `dev-flutter` | Flutter development | Planned |
| Developer | `dev-backend` | Backend development | Planned |
| Product | `po` | Product owner work: requirements | Planned |
| QC | `qc-manual` | Manual testing | Planned |
| QC | `qc-automation` | Automated testing | Planned |

`sb` is one plugin with five skills. They are used together, so they are installed together.

| Skill | Purpose | Status |
| --- | --- | --- |
| `skill-brainstorm` | Ask about the idea or check the ticket, confirm requirements and solution, then write or update the spec | [Released](https://github.com/ngocbinh123/skill-buddy/releases) |
| `skill-validate` | Check the spec before planning, and the plan before building | [Released](https://github.com/ngocbinh123/skill-buddy/releases) |
| `skill-plan` | Split the approved spec into small phases | [Released](https://github.com/ngocbinh123/skill-buddy/releases) |
| `skill-cook` | Run the whole flow: start the other four skills in order, and build one phase at a time with the evals first | [Released](https://github.com/ngocbinh123/skill-buddy/releases) |
| `skill-verify` | Run the evals, try the skill on real projects, measure quality and tokens | [Released](https://github.com/ngocbinh123/skill-buddy/releases) |

## Install

In Claude Code, run these two commands in a terminal:

```bash
claude plugin marketplace add ngocbinh123/skill-buddy
```

```bash
claude plugin install sb@skill-buddy
```

What you need, how to use it and how to turn on updates: [README of sb](plugins/sb/README.md).

- In Cursor, you do both in the app, under **Customize**. See the [guide](docs/guidelines/install-from-cursor.guideline.md).
- A script for manual installs is planned.
- Each skill is a separate plugin. You install only what you choose. `sb` is the one exception: it is a set of five skills.
- Each skill has its own install script and declares its dependencies.

Marketplaces do not run our install scripts. So on first use, a skill:

1. Runs its health check.
2. Lists what is missing.
3. Asks you before it installs anything.

Installers are safe to re-run, use pinned versions and never use `sudo`.

## Health check

The health check reports one state per skill, with the reason.

| State | Meaning | What happens next |
| --- | --- | --- |
| `READY` | The skill and all its dependencies are in place. | Use the skill. |
| `AVAILABLE` | The skill is not installed, but it can be. | Install the skill if you want it. |
| `MISSING` | The skill is installed, but a dependency is not. The installer can add it. | Agree to the install. |
| `BLOCKED` | You must set something up yourself, or your OS is unsupported. | Follow the reason shown. |

## Update

- Update from the marketplace you installed from.
- In Claude Code, updates are off until you turn them on: type `/plugin`, open the **Marketplaces** tab, select `skill-buddy` and turn on auto-update. To update once, choose **Update marketplace** there.
- In Cursor, see [Update](docs/guidelines/install-from-cursor.guideline.md#update).
- To try the next version before its release, see [Try a beta](docs/guidelines/try-a-beta.guideline.md). It also says how to go back to an old version.
- An update never changes the `.skill-buddy/` folder in your repo.

## Second brain

Customization and lessons live in `.skill-buddy/` in your repo. They are plain Markdown files committed to Git.

1. You give feedback on a skill's work.
2. `repo-brain` writes a proposed lesson. It has no effect yet.
3. You approve or reject it.
4. Skills follow approved lessons the next time they run.

See [docs/architecture/overview.architecture.md](docs/architecture/overview.architecture.md#second-brain) for the details.

## Rules

- [docs/rules/README.md](docs/rules/README.md): index of all rules, with one file per topic: process, issues, branches, commits, pull requests, coding, skills, evals, validation, installation, releases, writing.
- [AGENTS.md](AGENTS.md): instructions for AI agents working in this repo.
- [docs/templates/](docs/templates): forms to copy for a [ticket](docs/templates/issue.template.md), a [spec](docs/templates/spec.template.md), a [validation report](docs/templates/validation.template.md), a [plan](docs/templates/plan.template.md) and its [validation report](docs/templates/plan-validation.template.md), an [eval](docs/templates/eval.template.md), a [benchmark](docs/templates/benchmark.template.md) and a [pull request](docs/templates/pull-request.template.md). There is also one for a new [rule](docs/templates/rule.template.md) and one for a new [template](docs/templates/template.template.md).

## Roadmap

Work moves to the next milestone when the previous one is done. There are no dates yet.

| Milestone | Content | Status |
| --- | --- | --- |
| M1 Rules and templates | These documents, and the templates for validation reports, plans, evals and benchmarks | In progress |
| M2 Marketplace structure | Plugin folders and manifests that load in Claude and Cursor | In progress: Cursor is not tested |
| M3 Builder | `sb`: brainstorm, validate, plan, code, verify | Done |
| M4 Pilot | Release `sb` on Claude first, then on Cursor | In progress |
| M5 Mobile flow | `repo-brain`, `design-figma`, `dev-react-native`, `qc-automation` | Planned |
| M6 Full catalog | All remaining skills | Planned |

## License

[MIT](LICENSE). You may use, change and share it, also in commercial work, if you keep the license text.
