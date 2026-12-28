# Documents

This is the map of `docs/`. Every document has one home. Nothing else lies loose in this folder.

```text
docs/
├── README.md                              # this map
├── index.html, assets/, .nojekyll, CNAME  # the web page that introduces sb, for GitHub Pages
├── changelog.html                         # the page /changelog: it reads the release pages from GitHub
├── skill-catalog.md                       # only on beta and stable, written by the workflow Beta
├── architecture/<topic>.architecture.md   # how the library is designed
├── pocs/<topic>/<name>.poc.md             # what was tried for a decision, and the result
├── rules/<topic>.rule.md                  # what must or must not happen
├── guidelines/<topic>.guideline.md        # how to do a task well
├── templates/<name>.template.md           # forms to copy and fill in
└── specs/<plugin>/                        # everything about one plugin
    ├── spec.md
    ├── validation.md
    ├── plan.md
    ├── plan-validation.md                 # written by sb
    ├── run.json                           # written by sb
    └── benchmark.md
```

GitHub Pages serves [the web page](https://skillbuddy.ngocbinh.dev/) from the branch `master` and the folder `/docs`. With the folder `/ (root)` it shows the README instead. `CNAME` holds the domain. Change it with a pull request, because GitHub cannot write to the protected branch.

The table of the skills on the web page, and their number in the heading, are not in `index.html`. The browser of the visitor reads them from `skill-catalog.md` on the branch `stable`, so a new skill is on the page a few minutes after its release. If the file cannot be read, the page shows a link to it.

## Where does a document go?

```mermaid
flowchart TD
    Q[New document] --> A{About one plugin only?}
    A -->|yes| S[specs/]
    A -->|no| B{A form to fill in?}
    B -->|yes| T[templates/]
    B -->|no| C{Must it be followed?}
    C -->|yes| R[rules/]
    C -->|no| D{Does it explain how to do a task?}
    D -->|yes| G[guidelines/]
    D -->|no| E{Was something tried to prepare a decision?}
    E -->|yes| P[pocs/]
    E -->|no, it explains the design| H[architecture/]
```

| Folder | Question it answers | Example | Start from |
| --- | --- | --- | --- |
| [architecture/](architecture/overview.architecture.md) | How is it designed, and why? | How the second brain works | None yet |
| [pocs/](pocs) | What did we try, and what do we propose? | [Where to run E2E for real](pocs/e2e/real-e2e-runs.poc.md) | None yet |
| [rules/](rules/README.md) | What must I do or not do? | How to name a branch | [rule.template.md](templates/rule.template.md) |
| [guidelines/](guidelines) | How do I do this well? | [How to deliver a plugin to Cursor](guidelines/deliver-to-cursor.guideline.md) | None yet |
| [templates/](templates) | What form do I fill in? | The form of a plan | [template.template.md](templates/template.template.md) |
| [specs/](specs) | What does this plugin do? How was it planned and measured? | The spec of `repo-brain` | [spec.template.md](templates/spec.template.md) |

A rule and a guideline are different. A rule must be followed, and someone can check it. A guideline is advice. If advice must be followed, make it a rule.

Two files stay in the root of the repo: `README.md` for users, and `AGENTS.md` for AI agents.
