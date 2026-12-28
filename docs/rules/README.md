# Rules

These rules apply to everyone who works on this repo, human or AI. This file is the index. Each topic has its own file in `docs/rules/`.

## What a rule is

A rule says what must or must not happen, so that someone else can tell if it was followed. Every rule has the same parts.

| Part | Meaning |
| --- | --- |
| ID and name | Use the ID to refer to the rule, for example `BRANCH-1`. An ID never changes its meaning. |
| Rule | What must or must not happen |
| Why | The problem it prevents |
| Check | `Script` if there is one correct answer, `Review` if a person must judge. Not every script exists yet. Some do, for example `documents.py` of `sb` and the checks `tests`, `security` and `privacy-copyright`. |
| Good, Bad | One example each. Examples explain the rule. They do not describe features that exist. |

A rule is not a template. A template is a form to fill in.

| Kind | Folder | Suffix |
| --- | --- | --- |
| Rule | `docs/rules/` | `.rule.md` |
| Template | `docs/templates/` | `.template.md` |

To add a rule, start from [rule.template.md](../templates/rule.template.md). To add a template, start from [template.template.md](../templates/template.template.md). Only the project owner approves a new or changed rule.

## Topics

| File | About | Read it when you |
| --- | --- | --- |
| [process.rule.md](process.rule.md) | Steps from ticket to pull request, with input and output | start any work |
| [issues.rule.md](issues.rule.md) | Ticket content, titles, labels, milestones, board | write or move a ticket |
| [branches.rule.md](branches.rule.md) | Branch names and use | create a branch |
| [commits.rule.md](commits.rule.md) | Commit messages, content and author | commit |
| [pull-requests.rule.md](pull-requests.rule.md) | Title, description, review, merge | open or review a pull request |
| [coding.rule.md](coding.rule.md) | Scripts, names, errors, tests, simple design | write a script |
| [skills.rule.md](skills.rule.md) | Harness, evals, benchmark, lessons, languages, catalog | design or build a skill |
| [evals.rule.md](evals.rule.md) | Eval cases, guard cases, results | write or run an eval |
| [validation.rule.md](validation.rule.md) | Verdict, severity, findings | review a spec or a plan |
| [installation.rule.md](installation.rule.md) | Plugins, health check, installers | package or install a plugin |
| [releases.rule.md](releases.rule.md) | Betas, releases, tags, marketplaces | merge or release |
| [writing.rule.md](writing.rule.md) | Language and style | write any text |
| [privacy-copyright.rule.md](privacy-copyright.rule.md) | Sensitive information, licenses, copied parts | push or open a pull request |

## All rules

| ID | Rule | Check |
| --- | --- | --- |
| [PROCESS-1](process.rule.md#process-1-spec-driven-development) | Spec-driven development | Review |
| [PROCESS-2](process.rule.md#process-2-the-spec-is-the-single-source-of-truth) | The spec is the single source of truth | Review |
| [PROCESS-3](process.rule.md#process-3-test-driven-development) | Test-driven development | Script |
| [PROCESS-4](process.rule.md#process-4-docs-first) | Docs first | Review |
| [PROCESS-5](process.rule.md#process-5-everything-can-be-traced) | Everything can be traced | Script |
| [PROCESS-6](process.rule.md#process-6-no-old-approvals) | No old approvals | Script |
| [PROCESS-7](process.rule.md#process-7-one-ticket-one-session) | One ticket, one session | Review |
| [PROCESS-8](process.rule.md#process-8-session-name) | Session name | Script |
| [ISSUE-1](issues.rule.md#issue-1-ticket-first) | Ticket first | Script |
| [ISSUE-2](issues.rule.md#issue-2-one-issue-one-deliverable) | One issue, one deliverable | Review |
| [ISSUE-3](issues.rule.md#issue-3-title) | Title | Script |
| [ISSUE-4](issues.rule.md#issue-4-labels-show-the-kind-of-work-not-the-status) | Labels show the kind of work, not the status | Script |
| [ISSUE-5](issues.rule.md#issue-5-milestone) | Milestone | Script |
| [BRANCH-1](branches.rule.md#branch-1-branch-name) | Branch name | Script |
| [BRANCH-2](branches.rule.md#branch-2-one-ticket-one-branch) | One ticket, one branch | Review |
| [BRANCH-3](branches.rule.md#branch-3-no-direct-push-to-the-default-branch) | No direct push to the default branch | Script |
| [BRANCH-4](branches.rule.md#branch-4-release-branch) | Release branch | Script |
| [COMMIT-1](commits.rule.md#commit-1-commit-message) | Commit message | Script |
| [COMMIT-2](commits.rule.md#commit-2-one-purpose-per-commit) | One purpose per commit | Review |
| [COMMIT-3](commits.rule.md#commit-3-no-secrets-and-no-private-data) | No secrets and no private data | Script |
| [COMMIT-4](commits.rule.md#commit-4-the-project-owner-is-the-author) | The project owner is the author | Script |
| [COMMIT-5](commits.rule.md#commit-5-no-ai-signature-in-the-message) | No AI signature in the message | Script |
| [PR-1](pull-requests.rule.md#pr-1-one-ticket-one-pull-request) | One ticket, one pull request | Script |
| [PR-2](pull-requests.rule.md#pr-2-title) | Title | Script |
| [PR-3](pull-requests.rule.md#pr-3-description) | Description | Review |
| [PR-4](pull-requests.rule.md#pr-4-state-assumptions-and-open-questions) | State assumptions and open questions | Review |
| [PR-5](pull-requests.rule.md#pr-5-before-review) | Before review | Script |
| [PR-6](pull-requests.rule.md#pr-6-review) | Review | Review |
| [PR-7](pull-requests.rule.md#pr-7-no-ai-signature) | No AI signature | Script |
| [PR-8](pull-requests.rule.md#pr-8-one-commit) | One commit | Script |
| [PR-9](pull-requests.rule.md#pr-9-check-every-acceptance-criterion) | Check every acceptance criterion | Review |
| [PR-10](pull-requests.rule.md#pr-10-handle-every-comment-by-its-priority) | Handle every comment by its priority | Review |
| [CODE-1](coding.rule.md#code-1-scripts-before-ai) | Scripts before AI | Review |
| [CODE-2](coding.rule.md#code-2-run-anywhere) | Run anywhere | Script |
| [CODE-3](coding.rule.md#code-3-python-39-standard-library-only) | Python 3.9+ standard library only | Script |
| [CODE-4](coding.rule.md#code-4-yagni) | YAGNI | Review |
| [CODE-5](coding.rule.md#code-5-kiss) | KISS | Review |
| [CODE-6](coding.rule.md#code-6-names) | Names | Review |
| [CODE-7](coding.rule.md#code-7-small-functions-with-types) | Small functions with types | Review |
| [CODE-8](coding.rule.md#code-8-clear-errors) | Clear errors | Review |
| [CODE-9](coding.rule.md#code-9-safe-input) | Safe input | Review |
| [CODE-10](coding.rule.md#code-10-tests-for-scripts) | Tests for scripts | Script |
| [SKILL-1](skills.rule.md#skill-1-self-contained-skills) | Self-contained skills | Review |
| [SKILL-2](skills.rule.md#skill-2-every-skill-has-a-harness) | Every skill has a harness | Review |
| [SKILL-3](skills.rule.md#skill-3-every-skill-has-evals-and-a-token-budget) | Every skill has evals and a token budget | Script |
| [SKILL-4](skills.rule.md#skill-4-measure-on-real-projects) | Measure on real projects | Review |
| [SKILL-5](skills.rule.md#skill-5-the-user-approves-every-lesson) | The user approves every lesson | Script |
| [SKILL-6](skills.rule.md#skill-6-updates-never-change-skill-buddy) | Updates never change `.skill-buddy/` | Script |
| [SKILL-7](skills.rule.md#skill-7-a-skill-replies-in-the-language-the-user-writes-in) | A skill replies in the language the user writes in | Review |
| [SKILL-8](skills.rule.md#skill-8-users-can-start-a-skill-in-english-or-vietnamese) | Users can start a skill in English or Vietnamese | Script |
| [SKILL-9](skills.rule.md#skill-9-every-skill-has-the-modes-manual-and-auto) | Every skill has the modes `manual` and `auto` | Review |
| [SKILL-10](skills.rule.md#skill-10-every-skill-has-what-the-catalog-needs) | Every skill has what the catalog needs | Script |
| [EVAL-1](evals.rule.md#eval-1-one-case-one-file-both-tools) | One case, one file, both tools | Review |
| [EVAL-2](evals.rule.md#eval-2-new-cases-and-guard-cases) | New cases and guard cases | Script |
| [EVAL-3](evals.rule.md#eval-3-record-both-results) | Record both results | Script |
| [EVAL-4](evals.rule.md#eval-4-do-not-change-an-eval-to-make-it-pass) | Do not change an eval to make it pass | Review |
| [EVAL-5](evals.rule.md#eval-5-expected-results-can-be-answered-with-yes-or-no) | Expected results can be answered with yes or no | Review |
| [VALID-1](validation.rule.md#valid-1-verdict) | Verdict | Script |
| [VALID-2](validation.rule.md#valid-2-severity) | Severity | Review |
| [VALID-3](validation.rule.md#valid-3-complete-findings) | Complete findings | Script |
| [VALID-4](validation.rule.md#valid-4-no-findings-is-a-valid-result) | No findings is a valid result | Review |
| [VALID-5](validation.rule.md#valid-5-the-reviewer-does-not-edit-the-spec) | The reviewer does not edit the spec | Script |
| [VALID-6](validation.rule.md#valid-6-go-is-not-an-approval) | GO is not an approval | Review |
| [INSTALL-1](installation.rule.md#install-1-one-skill-one-plugin) | One skill, one plugin | Script |
| [INSTALL-2](installation.rule.md#install-2-check-on-first-use-then-ask) | Check on first use, then ask | Review |
| [INSTALL-3](installation.rule.md#install-3-safe-installers) | Safe installers | Review |
| [RELEASE-1](releases.rule.md#release-1-the-owner-starts-every-release) | The owner starts every release | Script |
| [RELEASE-2](releases.rule.md#release-2-tag) | Tag | Script |
| [RELEASE-3](releases.rule.md#release-3-one-release-for-every-tool) | One release for every tool | Script |
| [WRITE-1](writing.rule.md#write-1-project-language-is-english) | Project language is English | Review |
| [WRITE-2](writing.rule.md#write-2-plain-words) | Plain words | Review |
| [WRITE-3](writing.rule.md#write-3-do-not-invent) | Do not invent | Review |
| [WRITE-4](writing.rule.md#write-4-rules-and-templates-are-separate-files) | Rules and templates are separate files | Script |
| [WRITE-5](writing.rule.md#write-5-every-document-has-one-home) | Every document has one home | Script |
| [WRITE-6](writing.rule.md#write-6-general-and-original) | General and original | Review |
| [PUBLIC-1](privacy-copyright.rule.md#public-1-check-before-the-push-and-in-the-pull-request) | Check before the push and in the pull request | Script |
| [PUBLIC-2](privacy-copyright.rule.md#public-2-a-second-look-for-copied-parts) | A second look for copied parts | Review |
| [PUBLIC-3](privacy-copyright.rule.md#public-3-allowed-licenses) | Allowed licenses | Script |
| [PUBLIC-4](privacy-copyright.rule.md#public-4-a-false-alarm-needs-a-reason) | A false alarm needs a reason | Script |
