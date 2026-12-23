# Project rules

These rules apply to project documentation, implementation, and skill behavior. Examples illustrate the expected practice; commands, tools, or dependencies shown in a bad example are not project recommendations.

## 1. Scripts before AI

Use a script when a step has one correct answer. Use AI for judgment.

- **Good:** Use a deterministic check to report whether a required file exists; ask AI to assess whether a proposed design meets the user's goals.
- **Bad:** Ask AI to guess whether a required file exists when a direct check can answer it.

## 2. Run anywhere

Do not hardcode absolute paths, usernames, or environment assumptions. Work on macOS, Linux, and Windows.

- **Good:** Resolve a path from the target repository supplied to the skill.
- **Bad:** Read from `/home/alex/project` or assume a particular username or shell.

## 3. Python standard library only

Scripts use Python 3.9 or later and the standard library only.

- **Good:** Implement a small file check with Python's standard-library `pathlib`.
- **Bad:** Add a third-party Python package as a script dependency.

## 4. Keep skills self-contained

Each skill reads files only from its own folder and the target repository.

- **Good:** Read the skill's instructions and the user's target-repository files.
- **Bad:** Read another installed skill's private folder or an unrelated directory on the user's machine.

## 5. Docs first

Write or update the relevant documentation before writing code.

- **Good:** Update and approve the skill spec before implementing the skill.
- **Bad:** Implement a workflow first and document its behavior afterward.

## 6. Every skill has a harness

Each skill's harness must define constraints, guardrails, verification, feedback, and a retry limit. Once the retry limit is reached, the skill stops and asks the user.

- **Good:** Verify the result, collect feedback, retry within a stated limit, then stop and ask.
- **Bad:** Retry indefinitely or finish without checking the result.

## 7. Follow YAGNI, KISS, and SDD

Avoid unnecessary features (YAGNI) and complexity (KISS). Use spec-driven development (SDD): spec, approval, plan, build, evaluations, release.

- **Good:** Get approval for a focused spec, then plan, build, evaluate, and release that scope.
- **Bad:** Build speculative features without an approved spec or evaluation.

## 8. Use English for project artifacts

Documentation, code, comments, and commit messages are in English.

- **Good:** Write a code comment and commit message in English.
- **Bad:** Write a project README or commit message in another language.

## 9. Reply in the user's language

Skills reply in the language used by the user.

- **Good:** Reply in Vietnamese when the user asks in Vietnamese.
- **Bad:** Always reply in English even when the user writes in another language.

## 10. Support English and Vietnamese trigger phrases

Skill trigger phrases include both English and Vietnamese.

- **Good:** Document an English and a Vietnamese phrase for the same skill trigger.
- **Bad:** Define triggers only in English.

## 11. Keep language plain and factual

Use short sentences and plain words. Do not add marketing filler or invent features, commands, benchmarks, or dependencies that have not been listed.

- **Good:** State that a skill is planned and no installer is available yet.
- **Bad:** Claim an unimplemented skill is available or advertise an unmeasured performance improvement.

## 12. Do not choose a license

The license is an open question until the project owner decides.

- **Good:** List the license as an open question.
- **Bad:** Add a license or state that a particular license has been selected.

## 13. Record assumptions and open questions

Put every assumption and open question in the pull request description.

- **Good:** Explicitly list unresolved marketplace packaging and licensing decisions in the PR description.
- **Bad:** Leave an assumption unstated and present it as an approved requirement.

## 14. Start with a ticket

Every change starts from a GitHub issue on the project board. The first documentation pull request is the one exception and does not need an issue.

- **Good:** For a later change, find or create an issue before making a branch or pull request.
- **Bad:** Start a branch for a later change without an issue. For this first documentation pull request, requiring an issue is also incorrect.

## 15. Make one deliverable per issue

An issue covers one deliverable and includes its goal, scope, acceptance criteria, and a link to the spec or the words “spec needed.”

- **Good:** Create one issue for the `repo-brain` spec and include all four elements.
- **Bad:** Combine unrelated skills into one issue without a clear deliverable or acceptance criteria.

## 16. Use the project board statuses

Use `Todo`, `In progress`, `In review`, and `Done`.

- **Good:** Move an approved deliverable to `In review` when its pull request is ready for review.
- **Bad:** Invent an alternate status such as `Nearly finished`.

## 17. Name branches consistently

Use `<type>/<issue-number>-<short-name>`, for example `feat/12-repo-brain`.

- **Good:** Name a branch `feat/12-repo-brain` for issue 12.
- **Bad:** Name a branch `repo-brain-work` without the type and issue number.

## 18. Link the issue from the pull request

The pull request description includes `Closes #<issue-number>`. The first documentation pull request is exempt because it does not need an issue.

- **Good:** Include `Closes #12` in a pull request for issue 12.
- **Bad:** Omit the issue-closing reference on a later pull request. Do not invent an issue reference for the first documentation pull request.

## 19. Search before creating an issue

Search for an existing issue before creating a new one, to avoid duplicates.

- **Good:** Search the project issues for the same deliverable before opening a ticket.
- **Bad:** Create a new issue for work already tracked by an existing issue.
