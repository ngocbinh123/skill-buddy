# Writing

**About:** How to write documents, comments and messages.

**Applies to:** Every document, comment, commit and message in this repo.

**Template:** [rule.template.md](../templates/rule.template.md), [template.template.md](../templates/template.template.md)

## WRITE-1: Project language is English

**Rule:** Docs, code, comments and commits are in English.

**Why:** Everyone can read the project in one language.

**Check:** Review

- **Good:** Commit message: `[#12] add po spec`
- **Bad:** Commit message: `[#12] thêm spec cho po`

## WRITE-2: Plain words

**Rule:** Use short sentences and plain words. No marketing filler.

**Why:** Short text is read. Long text is skipped.

**Check:** Review

- **Good:** "The health check lists missing tools."
- **Bad:** "A next-generation health check that supercharges your workflow."

## WRITE-3: Do not invent

**Rule:** Do not add features, commands, benchmarks or dependencies that nobody has approved.

**Why:** A made-up fact is believed and built on.

**Check:** Review

- **Good:** "The token budget will be set after the first eval run."
- **Bad:** "Uses 40% fewer tokens", with no measurement.

## WRITE-4: Rules and templates are separate files

**Rule:** A rule says what must happen. A template is a form to fill in. Never mix them in one file. The folder and the suffix show which one it is.

| Kind | Folder | Suffix | Created from |
| --- | --- | --- | --- |
| Rule | `docs/rules/` | `.rule.md` | [rule.template.md](../templates/rule.template.md) |
| Template | `docs/templates/` | `.template.md` | [template.template.md](../templates/template.template.md) |

**Why:** The name shows the purpose of a file before it is opened.

**Check:** Script

- **Good:** `docs/rules/branches.rule.md` and `docs/templates/spec.template.md`
- **Bad:** `docs/branches.md`, which holds both the rules and a form to copy.

## WRITE-5: Every document has one home

**Rule:** Put each document in the folder for its kind, as shown in [docs/README.md](../README.md). Only `README.md`, the files of the web page and, on `beta` and `stable`, the skill catalog lie directly in `docs/`. A document says one thing in one place. Other documents link to it.

**Why:** People know where to look and where to add something, and no copy gets out of date.

**Check:** Script

- **Good:** `docs/guidelines/trigger-phrases.guideline.md`
- **Bad:** `docs/trigger-phrases.md`, or the same rule written in two files.

## WRITE-6: General and original

**Rule:** Everything here is written for this project and works for any repo. Never mention another project, company or person, in rules, specs, templates, examples or tickets. Never copy text, code or design from someone else. Naming a tool or platform that a skill works with is allowed, with a link to its official documents.

**Why:** The library is for everyone, and it must be ours to share.

**Check:** Review

- **Good:** An example uses "a small web app" or `Project A`.
- **Bad:** A checklist is taken from another library, or an example names the app of a customer.
