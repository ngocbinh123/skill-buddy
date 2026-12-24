# Evals

**About:** How to write, run and record eval cases.

**Applies to:** Every eval of every skill and agent in this library.

**Template:** [eval.template.md](../templates/eval.template.md)

## EVAL-1: One case, one file, both tools

**Rule:** Write each case as one Markdown file with a setup, a prompt and an expected result. The same case runs in Claude and in Cursor, so it uses no command that only one of them has. A skill that supports one tool only is tested in that tool.

**Why:** Two sets of cases would drift apart, and results could not be compared.

**Check:** Review

- **Good:** `E4-remember-feedback.md` has the prompt "remember this for next time".
- **Bad:** Two files with different prompts, one for each tool.

## EVAL-2: New cases and guard cases

**Rule:** A case is `New` or `Guard`. A `New` case fails before the build and passes after it. A `Guard` case already passes before the build and must keep passing.

**Why:** A case that passes before anything is built proves nothing, unless it protects something that already works.

**Check:** Script

- **Good:** "No file is created if the user says no" passes without the skill, so it is marked `Guard`.
- **Bad:** A `New` case passes before the build, and nobody asks why.

## EVAL-3: Record both results

**Rule:** Write the result before the build and the result after it in the case file, with tool and date.

**Why:** Without the first result, nobody can tell if the skill made the difference.

**Check:** Script

- **Good:** "Before build: Fail. After build: Pass."
- **Bad:** Only "Pass".

## EVAL-4: Do not change an eval to make it pass

**Rule:** Change an expected result only if the spec changed first.

**Why:** A weakened eval hides the problem that it was written to find.

**Check:** Review

- **Good:** The eval fails, so the skill is fixed.
- **Bad:** The eval fails, so "asks the user" is removed from the expected result.

## EVAL-5: Expected results can be answered with yes or no

**Rule:** Each line of the expected result is true or false. If only a person can judge it, write that the user checks it.

**Why:** Two people must come to the same result.

**Check:** Review

- **Good:** "One file exists in `lessons/proposed/`."
- **Bad:** "The output looks good."
