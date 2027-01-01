[All the skills](README.md) · [Français](../fr/install.md)

# Install

The commands for macOS, Linux and Windows are in the [README](../../README.md#install). This page gives the details.

- **All or some?** Each description is loaded in every session, about 150 tokens for each skill. Link only the ones that you use.
- **A folder of the same name exists already?** Look at it and move it away first. The link then takes its place.
- **Do not move or delete the copied project.** The links point to it.
- **Codex?** Replace `~/.claude/skills` with `~/.agents/skills` in the commands. Call a skill with `$quality-review`:
  since its version 0.176, Codex selects a skill by its name only.
- **Another agent?** Put the links in the skills folder that it reads.

## What the skills need

- Python 3.8 or later for the scripts, on macOS, Linux or Windows. They install nothing.
- git for the skills that review, maintain or clean. Install these skills together: `quality-review` and `quality-maintenance` call the others.
- `dev-write-issue` publishes with [`gh`](https://cli.github.com) or the tool of the project.
- Node 18 or later for the tools of `graphics-testing`. Install the three `graphics-` skills together: they use the same tools.
- `quality-reuse-first` can install a guard in a project, as a hook of Claude Code or Codex. `project-architecture` can install `dependency-cruiser`. Both ask first.
- `project-security` also uses `gitleaks`, `osv-scanner` and `semgrep`, if you have them.
- bash for the two build inspectors of `publish-store-review`. On Windows, use Git Bash. It works best with `publish-screenshots`, `publish-marketing` and `project-legal`.
- All the skills work with any agent. `quality-review` uses the native skills of Claude Code when they exist, and its own passes if not.
- Optional, never downloaded without your agreement: [`jscpd`](https://github.com/kucherenko/jscpd) for `quality-review` and `quality-dead-code`, and [Playwright](https://playwright.dev) for `publish-screenshots` and `design-accessibility`.
- Chrome, Chromium or Edge for `design-illustration`, which looks at its own images.
