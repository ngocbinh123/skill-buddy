# Architecture

> **Design stage:** this document describes the intended design. The repository currently contains documentation only; the skills, installers, and distribution packages are not implemented.

## Repository structure

The planned repository separates shared skill content, host-specific packaging, and project documentation:

```text
skill-buddy/
├── skills/                 # Shared source for individual skills
├── adapters/
│   ├── claude/             # Claude-specific packaging and integration
│   └── cursor/             # Cursor-specific packaging and integration
├── docs/
│   ├── architecture.md
│   ├── rules.md
│   └── specs/
├── AGENTS.md
└── README.md
```

This is a proposed structure, not a list of files that exist today. A skill remains a separate installable plugin; users choose which plugins to install.

## One source for Claude and Cursor

Each skill's instructions and workflow should have one canonical source. Host-specific adapters should provide only the packaging and integration needed by Claude or Cursor, rather than maintaining separate copies of the skill logic.

```mermaid
flowchart LR
    S[Canonical skill source] --> C[Claude adapter]
    S --> U[Cursor adapter]
    C --> CM[Claude marketplace plugin]
    U --> UM[Cursor marketplace plugin]
    S --> M[Manual installation package]
```

The adapters and marketplace packages are planned. Their exact formats are open for later design; this document does not prescribe or claim an existing manifest or command.

## Repository-specific customization

Users will keep customization as plain Markdown committed to their own repository under `.skill-buddy/`. A skill reads customization from its own folder and the target repository only. It must not read files outside those boundaries.

```mermaid
flowchart TD
    U[User repository] --> P[.skill-buddy/ Markdown]
    K[Installed skill] --> R[Read skill files]
    K --> P
    P --> W[Repository-specific workflow]
    R --> W
    K -. update .-> V[New skill version]
    V -. must not modify .-> P
```

The `.skill-buddy/` folder is user-owned data. Installing or updating a skill must preserve it.

## Second brain

The second brain is planned to capture user feedback as Markdown lessons in `.skill-buddy/`. Capturing a suggestion does not make it active: the user must approve a lesson before it changes skill behavior. Approved lessons can inform future skill improvements, subject to the same repository boundaries and user control.

```mermaid
flowchart LR
    F[User feedback] --> D[Draft lesson in .skill-buddy/]
    D -->|User approves| A[Approved lesson]
    D -->|User declines| X[Not applied]
    A --> S[Skill behavior or future improvement]
    U[Skill update] -. preserves .-> D
    U -. preserves .-> A
```

How lessons are proposed, reviewed, and applied will be specified before implementation. No automatic application is intended without user approval.
