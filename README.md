# skill-buddy

Skills for Claude Code and Cursor that build skills and agents. `sb` takes your idea to a tested pull request, and you make the decisions.

**[See what sb does and how it is built](https://skillbuddy.ngocbinh.dev/)**

> **Status: early stage.** `sb` is released for Claude Code. It also runs in Cursor. To use it now, read its [README](plugins/sb/README.md).

## What sb does

`sb` takes an idea or a ticket for a skill or an agent and carries it to a tested pull request. It combines spec-driven development (SDD) and test-driven development (TDD).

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

`sb` is one plugin with five skills. They are used together, so they are installed together. What each one does: [The five skills](plugins/sb/README.md#the-five-skills).

## Install

In Claude Code, run these two commands in a terminal:

```bash
claude plugin marketplace add ngocbinh123/skill-buddy
```

```bash
claude plugin install sb@skill-buddy
```

What you need, how to use it and how to turn on updates: [README of sb](plugins/sb/README.md).

In Cursor, you do both in the app, under **Customize**. See the [guide](docs/guidelines/install-from-cursor.guideline.md).

Marketplaces do not run install scripts. So each skill runs its health check first. It lists what is missing and asks you before it installs anything.

## Health check

The health check reports one state for the skill that runs it, with the reason.

| State | Meaning | What happens next |
| --- | --- | --- |
| `READY` | The skill and all its dependencies are in place. | Use the skill. |
| `MISSING` | The skill is installed, but a dependency is not. The installer can add it. | Agree to the install. |
| `BLOCKED` | You must set something up yourself, or your OS is unsupported. | Follow the reason shown. |

## Update

- Update from the marketplace you installed from.
- In Claude Code, updates are off until you turn them on: type `/plugin`, open the **Marketplaces** tab, select `skill-buddy` and turn on auto-update. To update once, choose **Update marketplace** there.
- In Cursor, see [Update](docs/guidelines/install-from-cursor.guideline.md#update).
- To try the next version before its release, see [Try a beta](docs/guidelines/try-a-beta.guideline.md). It also says how to go back to an old version.
- An update never changes the `.skill-buddy/` folder in your repo, where you can keep your own rules for the skills.

## Rules

- [docs/rules/README.md](docs/rules/README.md): index of all rules.
- [AGENTS.md](AGENTS.md): instructions for AI agents working in this repo.
- [docs/templates/](docs/templates): forms to copy, for example for a ticket or a spec.

## Roadmap

Work moves to the next milestone when the previous one is done. There are no dates yet.

| Milestone | Content | Status |
| --- | --- | --- |
| M1 Rules and templates | These documents, and the templates for validation reports, plans, evals and benchmarks | In progress |
| M2 Marketplace structure | Plugin folders and manifests that load in Claude and Cursor | In progress: tested in Claude Code and the Cursor CLI, no full run in the Cursor app yet |
| M3 Builder | `sb`: brainstorm, validate, plan, code, verify | Done |
| M4 Pilot | Release `sb` on Claude first, then on Cursor | In progress |
| M5 Mobile flow | Skills to build a mobile app | Planned |
| M6 Full catalog | Skills for the other parts of the development workflow | Planned |

## License

[MIT](LICENSE). You may use, change and share it, also in commercial work, if you keep the license text.
