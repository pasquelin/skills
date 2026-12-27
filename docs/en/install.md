[All the skills](README.md) · [Français](../fr/install.md)

# Install

Install only the skills that you use: each description is loaded in every session.

On macOS or Linux:

```sh
git clone https://github.com/pasquelin/skills.git
cd skills
mkdir -p ~/.claude/skills
ln -s "$PWD/skills/project-audit" ~/.claude/skills/project-audit
```

On Windows, in PowerShell as administrator:

```powershell
New-Item -ItemType SymbolicLink -Path "$HOME\.claude\skills\project-audit" -Target "$PWD\skills\project-audit"
```

1. If `~/.claude/skills` already has a folder of the same name, move it away first.
2. Do the same for each skill that you want.
3. Open a new session, then ask in your own words. You can also type `/project-audit`.

`git pull` updates every linked skill. For another agent, put the link in the skills folder that it reads.

## What the skills need

- Python 3.8 or later for the scripts, on macOS, Linux or Windows. They install nothing.
- git for `claude-full-review`, `cleanup` and `memory-leak-review`. `issue-writer` publishes with [`gh`](https://cli.github.com) or the tool of the project.
- Node 18 or later for the tools of `graphics-testing`. Install the three `graphics-` skills together: they use the same tools.
- A name that starts with `claude-` marks a skill that needs Claude Code. It does not work with other agents.
- Optional, never downloaded without your agreement: [`jscpd`](https://github.com/kucherenko/jscpd) for `claude-full-review`, and [Playwright](https://playwright.dev) for `product-screenshots`.
