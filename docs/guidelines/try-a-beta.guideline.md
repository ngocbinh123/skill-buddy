# Try a beta, or go back to an old version

**About:** How to install a version of `sb` that is not the last release, and how to return.

**For:** Users of Claude Code, and the project owner.

> **Tested on 2026-12-26** with Claude Code 2.1.358. Not tested in Cursor.

A beta is a version that was merged but not released. You get one only if you ask for it.

Every change has the same three steps in a terminal. Only the second one differs. Removing the marketplace also removes `sb` and its saved options. The files in your repos stay.

1. Remove the marketplace:

   ```bash
   claude plugin marketplace remove skill-buddy
   ```

2. Add it again with the version that you want:

   | You want | Command |
   | --- | --- |
   | The last beta | `claude plugin marketplace add 'ngocbinh123/skill-buddy#beta'` |
   | Back to the last release | `claude plugin marketplace add ngocbinh123/skill-buddy` |
   | An old version, for example 0.2.2 | `claude plugin marketplace add 'ngocbinh123/skill-buddy#sb-v0.2.2'` |

3. Install `sb`, then restart Claude Code:

   ```bash
   claude plugin install sb@skill-buddy
   ```

The versions are on the [releases page](https://github.com/ngocbinh123/skill-buddy/releases). A beta has the label "Pre-release".

## Good to know

- With `#beta`, an [update](../../README.md#update) brings the next beta. It never brings you back to the releases.
- With the tag of an old version, an update changes nothing. You stay on that version.
