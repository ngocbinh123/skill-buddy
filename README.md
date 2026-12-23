# skill-buddy

> **Design stage:** skill-buddy is a project design, not an available product. Every skill below is **Planned**; no installable skills or installers are provided yet.

## Vision

Automate the full workflow—from requirements and design to code and testing—with installable skills for Claude and Cursor. Users will be able to customize every skill for their repository. A second brain will turn feedback into lessons, but a lesson will affect a skill only after the user approves it.

Every skill will have evaluations and a token budget to balance quality and performance.

## Skill catalog

Every item in this catalog is **Planned**.

| Area | Skill | Purpose |
| --- | --- | --- |
| Core | `repo-brain` | Repository profile, custom rules, and second brain |
| Builder | `skill-builder` | Build skills |
| Builder | `agent-builder` | Build agents |
| Design | `design-figma` | Design workflow for Figma |
| Design | `design-canvas` | Claude Design workflow; Claude only |
| Design | `design-pen` | Design workflow for Pencil `.pen` files |
| Developer | `dev-web` | Web development |
| Developer | `dev-android` | Android development |
| Developer | `dev-ios` | iOS development |
| Developer | `dev-react-native` | React Native development |
| Developer | `dev-flutter` | Flutter development |
| Developer | `dev-backend` | Backend development |
| Product | `po` | Product-owner workflow |
| QC | `qc-manual` | Manual quality checks |
| QC | `qc-automation` | Quality-check automation |

## Install

The planned distribution options are the Claude and Cursor marketplaces, or manual installation with a script. Each skill will be a separate plugin so users can install only the skills they choose. Each skill will have its own installer and declare its dependencies.

Marketplaces do not run plugin install scripts. On first use, a skill will check its prerequisites, report what is missing, and offer to install missing prerequisites. Installers must be safe to re-run, use pinned versions, and never use `sudo`.

There are no installable plugins or installer commands at this design stage.

## Health check

On first use, each skill will check its own prerequisites and report one of these states:

| State | Meaning |
| --- | --- |
| `READY` | The skill and its prerequisites are ready to use. |
| `AVAILABLE` | The skill is not installed but can be installed. |
| `MISSING` | A prerequisite is absent and the skill's installer can add it. |
| `BLOCKED` | The user must set up the prerequisite, or the operating system is unsupported. The report includes the reason. |

The report will be per skill. A skill must ask the user before installing anything.

## Update

Users will be able to update skills through the Claude and Cursor marketplaces or by manual installation. Updating a skill must never modify the user's `.skill-buddy/` folder.

Update flows are planned; no updater is available yet.

## Second brain

The planned second brain will use plain Markdown committed to the user's repository under `.skill-buddy/`. It will hold repository customization, custom rules, and feedback lessons. A lesson will take effect only after the user approves it. Updating skill plugins must leave this folder unchanged.

## Rules

Read [docs/rules.md](docs/rules.md) for the project rules. AI agents working in this repository should also read [AGENTS.md](AGENTS.md).

## Roadmap

1. Review and approve the project documentation and specifications.
2. Define and approve the `repo-brain` spec.
3. Implement and evaluate skills in small, issue-tracked deliverables.
4. Prepare distribution through the Claude and Cursor marketplaces and manual installation.

All roadmap items are planned. The license is an open question; no license has been selected.
