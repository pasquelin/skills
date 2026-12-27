---
name: cleanup
description: Finds and deletes what no longer has a use on a developer machine - merged or abandoned git branches (local and remote), forgotten worktrees, build output, old logs and measures, temporary files, leftovers of AI coding tools (sessions, screenshots, caches). Works on one project, or on all projects and the machine with --all. Use it when the user runs /cleanup, says "clean", "clean up", "free disk space", "my disk is full", "delete old branches / worktrees", "nettoie", "fais le ménage", or after a merge. macOS, Linux and Windows.
---

# cleanup

Nothing without a use stays: not on the disk, not on the git server. No work is lost.

## What is fixed, and what is not

Fixed: the limits below, the user's agreement for each entry of class `ask`, and an honest report.

The steps are a tested default, not a ceiling. Use your own judgment. Look also for waste that the script does not
know. If you find a better way that gives the same safety, use it and tell it.

## 1. Scan

`<skill>` is the folder of this file. Python 3.8 or later is sufficient (`python3`, or `py -3` on Windows).

```
python3 <skill>/scripts/clean.py scan            # the current project
python3 <skill>/scripts/clean.py scan --all      # all projects under the home folder, and the machine
python3 <skill>/scripts/clean.py scan PATH ...   # the projects under these folders
```

`--all` in the user's request means `scan --all`. A scan deletes nothing. It updates the list of remote branches
(`git fetch --prune`), unless you add `--offline`. It prints a summary and writes the full list in a plan file.
Do not read the plan file: it is large. `scan --help` shows the delays, for example `--days 3`, and `--exclude PATH`.

| Class | Content |
|---|---|
| `SAFE` | Merged branches and their clean worktrees. Idle local branches with a complete copy on the server. Remote branches whose merge is proved. Build output, logs and tool leftovers that are idle. |
| `ASK` | Commits that exist only here. Remote branches without proof of merge. Work files, old AI conversations, caches, large files. |
| `KEPT` | Work not committed, or a process that runs there. |

## 2. Delete the safe class

Read the summary. Read also the rules that the project gives (`AGENTS.md`, `CONTRIBUTING.md`): they win. Remove with
`--skip` each entry that you know is in use, or that a rule protects. Then:

```
python3 <skill>/scripts/clean.py apply <plan> --safe [--skip 4,7-9]
```

The script checks each entry again. It refuses an entry that changed since the scan.
If the user asked only for a list or an audit, stop before this step.

## 3. Ask for the rest

Ask one time, in one short list, largest gain first. For each group give the size, what is lost, and your advice.
Before you advise to delete a large file or an unknown folder, find its owner and its use. If its tool has its own
command to clean it, prefer that command. Say it clearly when commits exist only here. Then:

```
python3 <skill>/scripts/clean.py apply <plan> --ids 21,24-26
```

If waste comes back each time, tell the user the cause and the setting that stops it at the source. Examples: the
retention time of AI conversations, the cache folder of a test tool, automatic deletion of merged branches on the
git server.

## Limits

- Delete only with the script, or with the clean command of the owner tool. Do not write your own `rm`.
- Do not delete work that is not committed, a branch with an open pull request, or a protected branch.
- Do not stop a process to free a folder.
- Do not empty the memory that the user gave to an AI tool, its settings or its credentials.
- Write no notes file. Each run starts from the real state.

## Report

Short, in the user's language:

```
Deleted: <counts by kind>     Disk: <free before> -> <free after>
Kept: <one line for each reason>
Waits for your answer: <groups with their size>
Not deleted, with the reason: <entries that the script refused>
```
