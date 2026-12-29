# Install the guard

Last check: 2026-12-29. Pages: https://code.claude.com/docs/en/hooks and https://learn.chatgpt.com/docs/hooks

1. Copy `scripts/reuse.py` to `.claude/hooks/reuse.py` of the project. Each person of the team then has it, also without this skill.
2. Add the hook to the settings below. Keep the hooks that are already there.
3. Do the trial. Then commit the two files, if the user agrees.

**Claude Code**: `.claude/settings.json` for the team, `.claude/settings.local.json` for one person.

```json
{
  "hooks": {
    "PreToolUse": [{
      "matcher": "Edit|Write",
      "hooks": [{ "type": "command", "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/hooks/reuse.py\" --hook", "timeout": 20 }]
    }]
  }
}
```

**Codex**: `.codex/hooks.json`, same format, with the matcher `apply_patch`. Give the path from the root of the project:
`python3 "$(git rev-parse --show-toplevel)/.claude/hooks/reuse.py" --hook`. Not tried in a real Codex session: do the trial.

**Windows**: write `py -3` in place of `python3`.

**Another agent without hooks**: add one line to its rules: "Before a new component, hook or function, run `reuse.py "<purpose>"`."

## Trial

Take a shared component of the project, for example `Badge`. Ask the agent to create `LabelNew` in another folder. The first call must be
refused, with the place of `Badge`. You can also give the call yourself:

```bash
echo '{"session_id":"trial","cwd":"'"$PWD"'","tool_input":{"file_path":"'"$PWD"'/src/LabelNew.tsx","content":"export function LabelNew() {}"}}' \
  | python3 .claude/hooks/reuse.py --hook
```

It prints `"permissionDecision": "deny"`. The second time, it prints nothing.

## What it does not do

- It does not look at tests, stories, generated files, migrations, types, or names that the project gives to more than 3 files.
- It lets the call pass if the new code already uses the existing one, or if the script fails.
- It takes about one second for 1,000 files. It keeps only an empty file in the temporary folder for each refusal.

If it refuses too often for no reason, do not remove it at once. Look at the names: two names that a script confuses also confuse people.
