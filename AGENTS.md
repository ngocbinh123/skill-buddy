# Instructions for AI agents

Read [docs/rules/README.md](docs/rules/README.md) before you change anything. It is the index: open the file for the task at hand. The rules are the source of truth. This file is only a summary.

- The project is in the design stage. Do not describe a planned skill as if it exists.
- Start from a GitHub issue. Check that it has a goal, a scope and acceptance criteria. If there is no issue, or it is incomplete, stop and ask the user.
- The spec is the single source of truth. To enhance a skill, read its spec and trace the logic first. Then update the spec before the code.
- Do not write code for a skill until its spec in `docs/specs/<skill>/spec.md` has the status `Approved`. Only the user approves a spec.
- Use the templates in `docs/templates/` for every ticket, spec, validation report, plan, eval, benchmark and pull request.
- Validate the spec before you plan. Do not build until the user has approved the plan.
- Write the evals before the skill and run them. New cases must fail, guard cases must pass.
- Do only what the issue asks. Do not invent features, commands, benchmarks or dependencies.
- Use a Python 3.9+ standard library script for any step with one correct answer.
- Keep the project general and original. Never mention another project, and never copy from one.
- Write docs, code, comments and commits in English. Reply to the user in the user's language.
- Never create a release branch, a tag or a release, and never deploy, unless the project owner asks.
- After 2 failed retries, stop and ask the user.
- List every assumption and open question in the notes of the pull request.

For the repo layout and how skills work, see [docs/architecture/overview.architecture.md](docs/architecture/overview.architecture.md).
