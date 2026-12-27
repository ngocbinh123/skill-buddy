# Install a skill in Cursor

**About:** How to install, use, update and remove a skill of skill-buddy in Cursor.

**For:** Users.

> **Checked on 2026-12-26** with a real account: after the import from GitHub, the Cursor CLI loads the five skills of `sb`, and `/skill-cook` starts. The steps in the app come from the official docs. The Cursor docs now call the product "Grok Build".

A skill comes inside a plugin. You install the plugin, and its skills come with it.

```mermaid
flowchart TD
    A[Open Customize] --> B{Is the plugin in the marketplace?}
    B -->|yes| D[Select Install]
    B -->|no| C[Import our GitHub repo]
    C --> D
    D --> E[Choose project or user scope]
    E --> F["Type /skill-name in the chat"]
```

## Install from the marketplace

This works after a plugin is listed in the public marketplace.

1. In Cursor, open **Customize** in the sidebar.
2. Search for the name of the plugin.
3. Select **Install**.
4. Choose the scope: **project** for this project only, or **user** for all your projects.

Source: [Installing plugins](https://docs.grok.com/build/agents-window/plugins#installing-plugins).

## Install from GitHub

Use this while a plugin is not listed in the marketplace.

1. Open **Customize**.
2. Choose **From GitHub Repository**.
3. Enter `https://github.com/ngocbinh123/skill-buddy`.
4. Find the plugin, then follow steps 3 and 4 above.

Source: [Installing skills from a repository](https://docs.grok.com/build/agents-window/skills#installing-skills-from-a-repository).

If your team has its own marketplace, an admin can add the repo there. You then find the plugin in **Customize**.

## Install a local copy

Use this only to try a version that is not released, or if the import does not work. Remove the imported plugin in **Customize** first, or you see each skill twice. On macOS and Linux:

```bash
git clone --depth 1 https://github.com/ngocbinh123/skill-buddy.git ~/skill-buddy
```

```bash
mkdir -p ~/.cursor/plugins/local
```

```bash
cp -R ~/skill-buddy/plugins/sb ~/.cursor/plugins/local/
```

Then run **Developer: Reload Window** in Cursor.

To update, run `git -C ~/skill-buddy pull`, delete `~/.cursor/plugins/local/sb`, and copy the folder again.

Source: [Test plugins locally](https://docs.grok.com/build/agents-window/plugins#test-plugins-locally).

## Check and use it

1. Open **Customize** and look for the skill.
2. Open a chat that runs on your computer, not in the cloud. Type `/<skill-name>` in the chat, for example `/skill-cook`, or describe your task. The agent can also choose the skill itself.
3. On first use, the skill checks what it needs and asks before it installs anything. See [Health check](../../README.md#health-check).

## Update

| You installed from | What to do |
| --- | --- |
| The public marketplace | Cursor reviews each update first. The docs do not say how it reaches your computer. |
| A team marketplace | Ask your admin to select **Refresh**, or to turn on **Enable Auto Refresh**. |
| GitHub | In the app: remove the plugin and install it again. With the [Cursor CLI](https://cursor.com/install): `agent plugin marketplace update ngocbinh123-skill-buddy`, then start a new chat. |
| A local copy | See [Install a local copy](#install-a-local-copy) |

## Remove

Open **Customize** and find the plugin. The docs do not describe the exact step. A plugin that your team set to **Required** cannot be removed.

## If it does not work

| Problem | Try this |
| --- | --- |
| The skill is not in the list | Run **Developer: Reload Window** |
| "Error loading plugin" | You imported the repo before 2026-12-26. Update as shown above. If it stays, remove the marketplace and import the repo again. |
| The skill is there twice | Look for a second copy in `~/.cursor/plugins/local/`, `~/.cursor/skills/` or `~/.claude/skills/`. Cursor reads all three. |
| You cannot find the plugin | The only plugin is `sb`. Import the repo first, see [Install from GitHub](#install-from-github). |
