# Pull requests

**About:** How to open, review and merge a pull request.

**Applies to:** Everyone who opens, reviews or merges a pull request.

**Template:** [pull-request.template.md](../templates/pull-request.template.md)

## PR-1: One ticket, one pull request

**Rule:** The description includes `Closes #<issue-number>`. The first documentation pull request is the only one without its own ticket.

**Why:** The ticket closes by itself, and the review has one subject.

**Check:** Script

- **Good:** `Closes #12`
- **Bad:** A pull request that closes nothing, or closes three unrelated tickets.

## PR-2: Title

**Rule:** Use the same form as a commit message.

**Why:** The list of merged work reads like a change log.

**Check:** Script

- **Good:** `[#7] add repo-brain`
- **Bad:** `Final version`

## PR-3: Description

**Rule:** Fill in the four sections of the template, and add no others.

| Section | Content |
| --- | --- |
| Summary | What changed and why, in one to three sentences, with `Closes #<issue-number>` |
| Acceptance criteria | The criteria from the ticket. Tick only what was really checked. |
| Video / Screenshots | Before and after. Write "None" and why if there is nothing to see. |
| Notes | Assumptions, open questions and skipped steps. One line each, with a link instead of a copy. |

**Why:** The reviewer knows what to look at and what was already checked.

**Check:** Review

- **Good:** Every criterion of the ticket is listed, and the ticked ones were checked.
- **Bad:** A list of every changed file, and no word about the criteria.

## PR-4: State assumptions and open questions

**Rule:** Put all of them in the notes of the pull request. An open question stays open until the project owner decides.

**Why:** A hidden assumption becomes a wrong decision.

**Check:** Review

- **Good:** "Open question: which license?"
- **Bad:** Adding a license file because most projects have one.

## PR-5: Before review

**Rule:** The evals pass, the token budget is kept, and the documents match the code. Read your own diff first.

**Why:** The time of the reviewer goes to judgment, not to finding failures.

**Check:** Script

- **Good:** Fix a failing eval, then ask for review.
- **Bad:** Ask for review and write "one eval fails, ignore it".

## PR-6: Review

**Rule:** Answer every comment: fix it, or say why not. Only the project owner approves and merges.

**Why:** An open comment is an open problem.

**Check:** Review

- **Good:** "Fixed: the path is now relative."
- **Bad:** Mark a comment as resolved without an answer.
