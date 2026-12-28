# Privacy and copyright

**About:** What must not get into this public repo: sensitive information, libraries without an allowed license, and copies of the work of others.

**Applies to:** Every change, before the push and in every pull request.

**Template:** None

## PUBLIC-1: Check before the push and in the pull request

**Rule:** Run `python3 scripts/privacy_copyright.py` after the commit and before every push. The check `privacy-copyright` runs the same script on every pull request. No finding is pushed or merged.

**Why:** What was pushed is public, also after it is deleted. The check in the pull request comes too late to keep it private, but it stops the merge.

**Check:** Script

- **Good:** The script finds a phone number in a test. It is replaced and the commit is amended, then the branch is pushed.
- **Bad:** Push first, and let the pull request show what is wrong.

## PUBLIC-2: A second look for copied parts

**Rule:** Before you open a pull request, a new AI agent that did not write the change reads all new lines and looks for copies of the work of others. Write its result into the notes of the pull request, in one line of this form:

```text
- **Origin:** Written for this project. Copy check: nothing found.
```

What looks copied is written again in your own way or removed. Only the project owner decides to keep it. A copy stays a copy if an AI writes it again with other words.

**Why:** A script cannot recognize a copy without a note. A model knows many public sources. A line in the pull request shows that someone looked.

**Check:** Script for the line, Review for the result

- **Good:** The agent names a public library as the source of one function. The function is removed, and the line says so.
- **Bad:** The line says "nothing found", but no agent looked.

## PUBLIC-3: Allowed licenses

**Rule:** Every library that the repo or a skill installs has the license MIT, Apache-2.0, BSD-2-Clause or BSD-3-Clause. The project owner decides about any other one, case by case. Claude Code (`@anthropic-ai/claude-code`) is the only exception: it is not open source, but only the workflows use it as a tool to check the plugin, and no code of it is in `sb`. A license without a version, such as "BSD License" or "Apache Software License", is not clear, so it blocks too.

**Why:** Everyone can use, change and share this project without a surprise.

**Check:** Script

- **Good:** A tool with the license Apache-2.0 is added to a workflow.
- **Bad:** A tool with the license GPL-3.0, or one without a license.

## PUBLIC-4: A false alarm needs a reason

**Rule:** Turn off a false alarm only in its own line, only for one rule, and with the reason. The comment is in the same commit as the line. A private name (NAME-1) and a license (LIB-1) can never be turned off there: only the project owner decides about them.

**Why:** The project owner sees in the review what was turned off, and why. Most rules read each commit, so there a comment in a later commit comes too late.

**Check:** Script

- **Good:** `# privacy-copyright: ignore[HOST-3] the number of a version`
- **Bad:** The same comment without a reason, or a weaker rule in the script so that one line passes.

## Reference

### What the check finds

[scripts/privacy_copyright.py](../../scripts/privacy_copyright.py) reads each new line of each commit, the messages of the commits, the addresses of their authors, the names of the files, and the title, branch and description of the pull request. A line that a later commit deletes counts too. It uses no AI model. Every finding blocks the merge.

| ID | Finds | How |
| --- | --- | --- |
| PRIV-1 | Email address | Its form. Addresses for examples and private addresses of GitHub are allowed. |
| PRIV-2 | Phone number | Vietnamese mobile, landline and service numbers, and others with `+` and a country code |
| PRIV-3 | Identity paper | The 12 digits of a CCCD with a valid province. CMND, passport and social insurance only next to such a word. |
| PRIV-4 | Vietnamese tax number | 10 digits with a valid check digit |
| PRIV-5 | Bank card or account | The check digits of a card or an IBAN. Another account number only next to a word such as "STK". |
| PRIV-6 | Date of birth | A date next to a word such as "ngày sinh" |
| PRIV-7 | Postal address | A number and at least two parts of an address, such as street and ward |
| PRIV-8 | Vietnamese full name | A common family name and more words with a capital. `Nguyễn Văn A` is allowed, and common words such as `Hồ Sơ`, which are in a list in the script. |
| PRIV-9 | Vehicle plate | The Vietnamese form |
| HOST-1 | Home folder with a user name | macOS, Linux and Windows. `/home/user` is allowed. |
| HOST-2 | Computer name | The names that macOS and Windows give |
| HOST-3 | IP address | Addresses for examples, such as `192.0.2.1`, are allowed |
| HOST-4 | Internal server | Names that end in a word such as `internal` or `corp`. A name with only one part before it counts only in a link. |
| HOST-5 | Private wiki, chat, tracker or shared file | The addresses of common services |
| HOST-6 | Ticket ID of another tracker | Capitals, a hyphen and a number. Our own IDs and `AB-1` are allowed. |
| NAME-1 | Private name, or a link that the owner blocks | [The list of the project owner](#the-list-of-the-project-owner) |
| FILE-1 | A kind of file that this repo does not use, or a folder with code of others | Only the kinds in the script are allowed. So data, logs, Office files, archives and programs are found. Also a text that is not UTF-8, because the check could not read it. |
| FILE-2 | Hidden data in an image | Each part of a PNG that does not draw the image |
| LIB-1 | Library without an allowed license | Asks npm, PyPI or GitHub about exactly this version, also for the actions of the workflows |
| LIB-2 | Python code that needs a package | Each `import` |
| LIB-3 | A library that the check cannot read | One without an exact version, another kind of package file, a Git submodule, or another way to install in a workflow or in `dependencies.json` |
| LIB-4 | Page or image that loads something from another site | The address of scripts, styles, fonts and images, also of `<use>` and `<feImage>` in an SVG |
| COPY-1 | License or copyright note of someone else | Common words of such notes. Our own `LICENSE` is allowed. |
| COPY-2 | Words that name a source | Such as "copied" or "adapted" together with a source |
| COPY-3 | Hidden characters | They often come with text from a web page or a chat |
| COPY-4 | Code that is the same as in Python itself | 40 parts in a row are the same. Other names do not hide it. |
| COPY-5 | No line about the origin | The line of [PUBLIC-2](#public-2-a-second-look-for-copied-parts) |

LIB-1 to LIB-4 look at the whole repo each time, all others only at what is new. The log names the place and the rule, and never repeats what was found. If the path itself holds a private name, the log hides the path.

On a computer, use Python 3.13, as the check on GitHub does. An older one knows less code to compare with, so COPY-4 can miss something.

### The list of the project owner

The names of private projects, customers and people, and links to projects that must not appear, are in the secret `PRIVATE_NAMES` of the repo. Nobody can read a secret on GitHub, not even the owner. So the owner keeps a copy in a safe place.

1. Open [the secrets for Actions](https://github.com/ngocbinh123/skill-buddy/settings/secrets/actions) and choose **New repository secret**, or the pencil next to `PRIVATE_NAMES`.
2. Name: `PRIVATE_NAMES`. Secret: one name or link in each line, with at least 3 letters. A line that starts with `#` does not count.

```text
# made-up examples
Purple Otter
https://github.com/some-owner/some-project
```

- `Purple Otter` also finds `purple-otter`, `PurpleOtter` and `purpleotter`. Do not use a common word, because a name cannot be turned off.
- The list is optional. If the secret is absent or empty, the check goes on without the names, and the log says "Not checked: private names". Decided by the project owner.
- GitHub does not give a secret to a pull request from a fork, so the names are not checked there. Read such a pull request with care.
- On a computer, the names are checked only if the environment variable `PRIVATE_NAMES` holds them.
- Never write a private name into a ticket, a commit, a pull request or a chat.

### If something is found

- **It is real:** Change it and amend the commit. If it was pushed already, tell the project owner at once: GitHub [can still show old commits](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository).
- **It is a false alarm in a file:** See [PUBLIC-4](#public-4-a-false-alarm-needs-a-reason). In Markdown and HTML, write `<!-- privacy-copyright: ignore[HOST-3] the number of a version -->`. A JSON file has no comments: write it in another way, or ask the project owner. A new kind of file, ticket ID or common word that looks like a name goes into the lists of the script.
- **It is in a command of a workflow that goes on over several lines, with `\`, `|` or `&&` at the end of a line, in a folded block (`run: >`), or in a `run` with several lines and no block:** Write the comment for LIB-3 at the end of the last line. This is only for another way to install, such as `npx`. A library without an exact version needs one, and no comment turns that off. Before it, a comment breaks the command, so it does not count there. Only after `&&` or `||` a line can have a comment of its own, and it needs one if it installs something by itself. If a `\` follows the operator, remove it first, because a comment cannot be behind it. If the next line starts with `&&` or `||`, move the operator to the end of the line before it, in the place of the `\`. If it starts with `;`, remove both the `\` and the `;`. Do the same with a `;` before a `\`. A `&` at the start of a line goes to the end of the line before it, in the place of the `\`, and a `\` behind a `&` is removed. If one of these four is in the middle of a line that a `\` joins with another one, start a new line behind it. If it is inside a quoted text, write the whole command in one line instead.
- **The comment is not in the same commit as the line:** Bring both into one commit. In the last commit, use `git commit --amend`. In an older one, squash the commits of the branch, as [PR-8](pull-requests.rule.md#pr-8-one-commit) asks. If the branch was pushed already, push it again with `git push --force-with-lease`.
- **It is a false alarm in a message, a title or a description:** Use other words.
- **It is a pull request of Dependabot:** It has no line about the origin. The project owner adds it to the description.
- **It is the author of a commit made on the web page of GitHub:** Turn on "Keep my email addresses private" in [the email settings](https://github.com/settings/emails), then make the commit again.
- **The check is red and says "Not checked":** A site did not answer, or an entry of the list is too short. This is no finding. Start it again or repair it.

### What the check does not find

- Text, code or design that is copied without a note. [PUBLIC-2](#public-2-a-second-look-for-copied-parts) looks for it, and can miss a text that is fully reworded, or a source that the model does not know.
- A link to or the name of another project, company or person that is not on the list. Look for it in the review, see [WRITE-6](writing.rule.md#write-6-general-and-original).
- Personal data without a fixed form, such as a sentence about someone's health, and names of people that are not Vietnamese.
- What an image shows.
- The licenses of packages inside a package.
- An install that a Python script or a skill starts by itself, if it is not in `dependencies.json` or `github_cli.py`.
- Tickets, comments, and the commit that GitHub makes at the merge.
- Keys, tokens and passwords, unsafe code and malware. That is the check [`security`](releases.rule.md#what-the-security-check-finds).
- A pull request that weakens the check itself. Look closely at each change of `.github/`, `scripts/privacy_copyright.py` and a line that turns off a finding.

This is no legal advice. The check shows what looks wrong.
