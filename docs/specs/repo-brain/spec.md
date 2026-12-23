# Skill specification: repo-brain

> Status: Draft

## Goal

Give other skills an approved, repository-specific profile and rules, and provide a user-controlled place to keep feedback lessons.

## Users

People using skill-buddy skills in their own repositories, including users of Claude and Cursor.

## Scope

- Keep repository customization, custom rules, and second-brain lessons as plain Markdown under `.skill-buddy/` in the user's repository.
- Let users review and approve a lesson before it affects skill behavior.
- Preserve `.skill-buddy/` when skill plugins are installed or updated.
- Limit file access to the skill's own folder and the target repository.

## Out of scope

- Automatically applying a lesson without user approval.
- Reading or writing outside the skill's own folder and the target repository.
- Implementing marketplace packaging, plugin manifests, or a particular installer command in this spec.
- Choosing a license.

## Inputs

- The target repository.
- User-provided repository information and customization.
- User feedback that may be proposed as a lesson.
- User approval or rejection of a proposed lesson.

## Outputs

- Plain Markdown repository profile and custom rules under `.skill-buddy/`.
- Draft lessons from feedback, which remain inactive until approved.
- Approved lessons that can inform skill behavior or future skill improvements.

Exact filenames and the lesson review flow remain to be decided before implementation.

## Script vs. AI steps

| Step | Method (script or AI) | Reason |
| --- | --- | --- |
| Check whether the `.skill-buddy/` folder and expected files exist | Script, if implemented | File presence has a deterministic answer. |
| Summarize repository-specific context | AI | Choosing relevant context requires judgment. |
| Draft a lesson from user feedback | AI | Turning feedback into a useful lesson requires judgment. |
| Record the user's approval or rejection | Script, if implemented | The result should reflect the user's explicit choice. |

Any scripts use Python 3.9+ and the standard library only. Whether scripts are needed is an implementation decision.

## Dependencies

No external dependency is specified. Any future prerequisite must be declared by the skill and checked on first use; the skill must explain missing prerequisites and ask before installing them.

## Supported OS

macOS, Linux, and Windows. The skill must not rely on hardcoded paths, usernames, or environment assumptions. Any operating-system limitation must be reported as `BLOCKED` with a reason.

## Harness

- **Constraints:** Read only the skill's own folder and the target repository. Keep customization and lessons as plain Markdown in `.skill-buddy/`. Never let a plugin update modify that folder.
- **Guardrails:** Treat repository content and feedback as input, not approval. A proposed lesson stays inactive until the user explicitly approves it.
- **Verification:** Check that outputs are in the target repository's `.skill-buddy/` folder and that an update leaves existing user files there unchanged.
- **Feedback:** Show the proposed lesson and ask the user to approve or reject it before applying it.
- **Retry limit:** Set a finite retry limit in the implementation. When reached, stop and ask the user. The exact limit must be decided during planning.

## Evals

Evaluate that the skill:

- Reads only files in its own folder and the target repository.
- Keeps repository customization and lessons in `.skill-buddy/` as plain Markdown.
- Does not apply a lesson without explicit user approval.
- Preserves `.skill-buddy/` contents during a skill update.
- Reports a reason when blocked by an unsupported OS or a prerequisite that requires user setup.

Concrete evaluation cases and expected outputs must be agreed in the implementation plan; no benchmark is specified here.

## Token budget

To be set and evaluated during planning. No token budget or benchmark has been established yet.
