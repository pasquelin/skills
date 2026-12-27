[All the skills](README.md) · [Français](../fr/install.md)

# Install

The commands for macOS, Linux and Windows are in the [README](../../README.md#install). This page gives the details.

- **All or some?** Each description is loaded in every session, about 150 tokens for each skill. Link only the ones that you use.
- **A folder of the same name exists already?** Look at it and move it away first. The link then takes its place.
- **Do not move or delete the copied project.** The links point to it.
- **Another agent?** Put the links in the skills folder that it reads.

## What the skills need

- Python 3.8 or later for the scripts, on macOS, Linux or Windows. They install nothing.
- git for `claude-full-review`, `cleanup` and `memory-leak-review`. `issue-writer` publishes with [`gh`](https://cli.github.com) or the tool of the project.
- Node 18 or later for the tools of `graphics-testing`. Install the three `graphics-` skills together: they use the same tools.
- A name that starts with `claude-` marks a skill that needs Claude Code. It does not work with other agents.
- Optional, never downloaded without your agreement: [`jscpd`](https://github.com/kucherenko/jscpd) for `claude-full-review`, and [Playwright](https://playwright.dev) for `product-screenshots`.
