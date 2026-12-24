# Releases

**About:** How a merged plugin reaches the marketplaces.

**Applies to:** The project owner, and anyone who helps with a release.

**Template:** None

## RELEASE-1: The owner starts every release

**Rule:** Never create a release branch, a tag or a GitHub release, and never deploy, unless the project owner asks. Deploy to Claude first, then to Cursor.

**Why:** A release reaches users and is hard to take back.

**Check:** Review

- **Good:** The pull request is merged. Wait until the owner asks for a release.
- **Bad:** Tag and deploy the plugin right after the merge.

## RELEASE-2: Tag

**Rule:** Tag the release branch with `<plugin>-v<version>`. Never move or reuse a tag.

**Why:** Users with the same version must have the same files.

**Check:** Script

- **Good:** A fix for `skill-builder-v1.0.0` is released as `skill-builder-v1.0.1`.
- **Bad:** Move `skill-builder-v1.0.0` to a newer commit.

## Reference

### Steps

A merge does not publish anything. A release starts only when the project owner asks for it.

```mermaid
flowchart LR
    M[Merged into the default branch] --> U{Owner asks for a release?}
    U -->|not yet| M
    U -->|yes| B[Create the release branch]
    B --> T[Create the tag]
    T --> G[Create the GitHub release]
    G --> C[Deploy to the Claude marketplace]
    C --> K{Works after install?}
    K -->|yes| X[Deploy to the Cursor marketplace]
    K -->|no| Z[Stop and tell the owner]
```

| Step | What happens |
| --- | --- |
| 1. Request | The project owner names the plugin and the version. |
| 2. Release branch | Create `release/<plugin>-<version>` from the default branch. |
| 3. Tag | Tag the release branch with `<plugin>-v<version>`. |
| 4. GitHub release | Create the release from the tag. List the changes and the benchmark results. |
| 5. Claude marketplace | Deploy the tagged version. Install it and run its health check. |
| 6. Cursor marketplace | Deploy the same tag, after the Claude version works. |
| 7. Close | Update the skill status in the README. |

Marketplaces must serve the tagged version, not the latest commit on the default branch. Otherwise every merge would be a release.
