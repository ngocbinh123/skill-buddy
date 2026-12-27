# Skills

**About:** What every skill and agent in this library must do.

**Applies to:** Every skill and agent in this library.

**Template:** [spec.template.md](../templates/spec.template.md), [benchmark.template.md](../templates/benchmark.template.md)

## SKILL-1: Self-contained skills

**Rule:** A skill never reads files outside its own folder and the target repo. Exception: `skill-cook` opens the `SKILL.md` of the other skills of its plugin to start them.

**Why:** An installed plugin is a separate copy. Files outside it may not be there.

**Check:** Review

- **Good:** `dev-web` reads `.skill-buddy/rules.md` in the target repo.
- **Bad:** `dev-web` reads a script from the installed folder of `repo-brain`.

## SKILL-2: Every skill has a harness

**Rule:** A harness has six layers. Each one answers a different question.

| Layer | Question |
| --- | --- |
| Goal | How does a finished and correct result look? |
| Constraints | What must the skill never do? |
| Feedback | Where does the user steer before the work goes on? |
| Verify | How do we prove the result is correct? |
| Railguard | In which situations does it wait for the user? |
| Loop engineering | How often may it retry? The limit is 2. Then it stops and asks the user, or in `auto` stops and reports. |

Keep each layer in its own file in `harness/`. A small skill may keep all six in `SKILL.md`. The spec says which one applies.

**Why:** Without limits, a skill behaves differently every run and may never stop.

**Check:** Review

- **Good:** Tests still fail after 2 retries. The skill stops, shows what it tried, and asks.
- **Bad:** The skill edits and re-runs the tests until something passes.

## SKILL-3: Every skill has evals and a token budget

**Rule:** Both are written in the spec and checked before release.

**Why:** Quality and cost can only be balanced if both are measured.

**Check:** Script

- **Good:** A skill passes its evals but is over budget, so it is not released.
- **Bad:** A skill is released because it worked once in a demo.

## SKILL-4: Measure on real projects

**Rule:** Try every skill on real projects before its pull request. Record the results and the tokens used in `benchmark.md`, and compare them with the last run. This repo is public, so never name a private project or include its code or data.

**Why:** Evals are small. Real projects show what they miss, and give the baseline for the next version.

**Check:** Review

- **Good:** "Medium React Native app: passed, 1 retry", with the token count from the run.
- **Bad:** "Works well and is cheap to run", with no numbers.

## SKILL-5: The user approves every lesson

**Rule:** A lesson has no effect until the user approves it.

**Why:** A wrong lesson would make every later run worse.

**Check:** Script

- **Good:** The skill shows a proposed lesson and waits for an answer.
- **Bad:** The skill applies a lesson because the user did not object.

## SKILL-6: Updates never change `.skill-buddy/`

**Rule:** The folder belongs to the user. It holds plain Markdown, committed to Git.

**Why:** Users must be able to update without losing their own work.

**Check:** Script

- **Good:** An update replaces the plugin and leaves `.skill-buddy/` as it was.
- **Bad:** An update rewrites `.skill-buddy/rules.md` in a new format.

## SKILL-7: A skill replies in the language the user writes in

**Rule:** A skill replies in the language of the user. It writes files in the language of the repo's documents, or in English if there are none.

**Why:** Users understand and correct a skill best in their own language.

**Check:** Review

- **Good:** The user writes in Vietnamese. The skill replies in Vietnamese.
- **Bad:** The skill replies in English because its instructions are in English.

## SKILL-8: Users can start a skill in English or Vietnamese

**Rule:** Every skill has at least one trigger phrase in English and one in Vietnamese. A trigger phrase is what a user types to start the skill.

**Why:** A skill that does not start on natural words is not used.

**Check:** Script

- **Good:** "write test cases" and "viết test case" both start `qc-manual`.
- **Bad:** Only "write test cases" starts it.

## SKILL-9: Every skill has the modes `manual` and `auto`

**Rule:** Every skill supports two modes. `manual` is the default: the skill asks, and the user makes every decision. In `auto` the model makes every decision and does not ask. If `auto` cannot go on, it stops and says why.

**Why:** Users know what to expect from every skill, and choose how much they want to decide.

**Check:** Review

- **Good:** Without a mode, the skill shows its draft and waits for a yes. With `auto`, it finishes the work and shows the result.
- **Bad:** The skill has no `auto`, or it runs in `auto` although the user named no mode.
