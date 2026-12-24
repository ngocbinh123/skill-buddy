# Coding

**About:** How to write scripts and choose a design.

**Applies to:** Every script and every design decision.

**Template:** None

## CODE-1: Scripts before AI

**Rule:** If a step has one correct answer, use a script. Use AI only for judgment.

**Why:** A script gives the same answer every time and uses no tokens.

**Check:** Review

- **Good:** A script checks that a file exists. AI decides if a screen design meets the requirement.
- **Bad:** AI reads a folder listing and guesses if the file exists.

## CODE-2: Run anywhere

**Rule:** Do not hardcode absolute paths, usernames or environment assumptions. Everything must work on macOS, Linux and Windows. If a tool exists on one OS only, the health check reports `BLOCKED` on the others.

**Why:** Users have other machines than we do.

**Check:** Script

- **Good:** `Path(repo_root) / ".skill-buddy" / "profile.md"`
- **Bad:** `open("/Users/alex/project/.skill-buddy/profile.md")`

## CODE-3: Python 3.9+ standard library only

**Rule:** Scripts use no third-party packages.

**Why:** Users can run the scripts without installing packages.

**Check:** Script

- **Good:** `import json` to read a config file.
- **Bad:** `import yaml`, which needs a package from PyPI.

## CODE-4: YAGNI

**Rule:** Build only what the approved spec needs now.

**Why:** Code that nobody asked for still has to be maintained.

**Check:** Review

- **Good:** Support the one test tool named in the spec.
- **Bad:** Add a plugin system for test tools that nobody has asked for.

## CODE-5: KISS

**Rule:** Choose the simplest design that works.

**Why:** A simple design is easier to check and to change.

**Check:** Review

- **Good:** A lesson is approved when its file is in `approved/`.
- **Bad:** A database tracks the state of each lesson.

## CODE-6: Names

**Rule:** Names say what a thing is or does. Do not shorten words.

| Thing | Form | Example |
| --- | --- | --- |
| Plugin and skill | lowercase with hyphens | `repo-brain` |
| Python file, function, variable | lowercase with underscores | `health_check.py`, `find_repo_root` |
| Python class | words joined, each with a capital | `HealthReport` |
| Constant | uppercase with underscores | `MAX_RETRIES` |
| Markdown file | lowercase with hyphens. Rules and templates have a suffix, see [WRITE-4](writing.rule.md) | `pull-requests.rule.md` |

Files with a fixed name keep it: `README.md`, `AGENTS.md`, `SKILL.md`.

**Why:** A clear name saves a comment and a question.

**Check:** Review

- **Good:** `find_repo_root()`
- **Bad:** `frr()` or `doStuff()`

## CODE-7: Small functions with types

**Rule:** A function does one thing. It has type hints that work in Python 3.9.

**Why:** Small functions are easy to test, and types show what goes in and out.

**Check:** Review

- **Good:** `def read_version(path: Path) -> Optional[str]:`
- **Bad:** `def run(x, y, z):`, 200 lines long. Or `str | None`, which fails in Python 3.9.

## CODE-8: Clear errors

**Rule:** A script never hides an error. It says what is wrong and what to do, and exits with a code other than 0.

**Why:** A hidden error shows up later, far away from its cause.

**Check:** Review

- **Good:** `plan.md not found. Run skill-plan first.`, exit code 1
- **Bad:** `except Exception: pass`

## CODE-9: Safe input

**Rule:** Treat file names, ticket text and tool output as data. Open text files as UTF-8. Never build a shell command from input.

**Why:** Input can hold text that runs as a command.

**Check:** Review

- **Good:** `subprocess.run(["git", "status"])`
- **Bad:** `os.system("git checkout " + name)`

## CODE-10: Tests for scripts

**Rule:** Every script has tests that use `unittest` from the standard library. Write the test first.

**Why:** Scripts carry the steps that must never be wrong.

**Check:** Script

- **Good:** `test_health_check.py` covers each of the states.
- **Bad:** A script that was only tried by hand.
