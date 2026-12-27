---
name: memory-leak-review
description: Finds, proves and fixes memory and resource leaks in any language (TypeScript, JavaScript, Rust, Go, Python, Java, Kotlin, C, C++, C#, Swift, Dart) and in graphics memory. A script lists everything the code takes, then each release path is checked and measured. Use it when memory keeps growing, for out-of-memory errors, a process that slows down over days, too many open files, connections, goroutines or threads, a leak audit, or a review of code that creates listeners, timers, tasks, caches, handles or buffers, even if the user does not say "leak".
license: MIT
---

# memory-leak-review

A leak is a resource that is never given back, or a collection that grows without limit. Memory, files,
sockets, threads, tasks and graphics buffers can all leak.

The script finds every known acquisition. You find the release, which no pattern can do. Use both: a
lead is not a leak, and code that looks clean can leak. `<skill>` is the folder of this file.

Fixed: the proof for each leak and an honest report. The steps and the language files are a tested default,
not a ceiling. Use your own judgment and all your abilities. If you know a better way to get the same
proof, use it. Look also for leaks that no file here names. Languages change: if a language file and the
version that the project uses disagree, the version is right.

## 1. List the resources

```bash
python3 <skill>/scripts/scan.py [paths…]          # audit
python3 <skill>/scripts/scan.py --diff <file>     # review of the added lines
```

Read `references/<language>.md` only for the languages that the script names. For graphics memory, read
the end of `references/others.md`.

- Many leaks have a release that one path does not reach. If the script only counts the "release seen"
  leads, run it again per folder with `--all`.
- Start with code that runs often or for a long time. Ignore scripts that end in a second.
- The script knows only common calls. Search also for the project's own pairs, such as
  `acquire`/`release`, `open`/`close` or `register`/`unregister`.

## 2. Follow each lead

Answer with the lines that prove it:

1. **Who owns it?** The owner must live as long as the resource, or longer.
2. **How long must it live?** A resource for the life of the program is not a leak.
3. **Does every path reach the release?** Check the early return, error, cancellation and timeout. Check
   also a second call before the first ends, and a resource that arrives after its owner is gone. Most leaks are there.
4. **Does it accumulate?** Find what repeats it and what limits it.

| Verdict | Sign | Action |
|---|---|---|
| Leak | You can name the path and what repeats it. | Fix. |
| Bounded | It occurs once, or has a fixed limit. | One line in the report. |
| Unproven | The path is possible, but reading cannot settle it. | Measure. |

## 3. Measure

Measure an unproven lead, or growth that reading does not explain. Obey the repository rules on heavy
work. Run one measure at a time.

Repeat the scenario 10 times, then 50. Let the runtime collect, then compare. **A leak grows with the number
of repeats.** A warm cache or an allocator that keeps memory becomes stable. The language file names the
tool that shows what is kept. For a quick answer on macOS or Linux:

```bash
python3 <skill>/scripts/growth.py --seconds 60 --pid <pid>       # repeat the scenario during this time
python3 <skill>/scripts/growth.py --seconds 60 -- <command>
```

A count is often more stable than bytes: listeners, tasks, objects, open files (`lsof -p <pid>`). It must
return to its start value after a full cycle.

## 4. Fix

- Attach the release to the owner with the language: scope, destructor, `defer`, `with`, `using`, cleanup.
- Use the project's own mechanism if there is one.
- Limit a cache by size, age or the life of its key.
- Find the other users first. Use after release is worse than a leak.
- Add a test that repeats the cycle and checks the count. Make sure that it fails without the fix.

## 5. Report

Write in the user's language, most serious first:

```
Languages: <…>   Leads: <N>   Leaks: <N>
- <file:line>: <what is kept>, <path>, <growth>. Fixed by <…>. Proof: <read | test | measure>
Bounded: <file:line, why>
Not verified: <what was not read or measured, or "nothing">
```

Do not write that a program has no leak. Write what you checked, and how.
