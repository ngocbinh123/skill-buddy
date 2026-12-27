# Installation

**About:** How plugins are packaged, checked and installed.

**Applies to:** Every plugin in this library.

**Template:** None

## INSTALL-1: One skill, one plugin

**Rule:** Users install only what they choose. Each skill has its own install script and declares its dependencies. Exception: `sb` is one plugin with several skills. Five of them are always used together to build a skill or an agent. `create-ticket` and `estimate-story-point` are in it too, because the project owner wants one prefix for all skills. These two need only the GitHub CLI, and `github_cli.py` in their folder checks and installs it. A new exception needs the approval of the project owner.

**Why:** Users get only what they need.

**Check:** Script

- **Good:** A user installs `qc-manual` and gets only `qc-manual`.
- **Bad:** Installing `qc-manual` also installs the full catalog.

## INSTALL-2: Check on first use, then ask

**Rule:** A skill runs its health check on first use, lists what is missing, and installs it only after the user agrees. The report gives `READY`, `MISSING` or `BLOCKED`, with the reason.

**Why:** Marketplaces do not run our install scripts, and nobody likes surprise installs.

**Check:** Review

- **Good:** "`MISSING`: the test tool is not installed. Install it now?"
- **Bad:** The skill installs the tool silently, or fails with "something went wrong".

## INSTALL-3: Safe installers

**Rule:** Installers are safe to re-run, use pinned versions and never use `sudo`.

**Why:** A failed install can be repeated without harm, and gives the same result on every machine.

**Check:** Review

- **Good:** A second run finds the pinned version in place and changes nothing.
- **Bad:** The script runs `sudo` and installs the latest version each time.
