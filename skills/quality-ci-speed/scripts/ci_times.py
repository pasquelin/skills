#!/usr/bin/env python3
"""ci_times: where the time of a GitHub Actions pipeline goes, and what its files forget.

  ci_times.py [PROJECT] [--runs 15] [--branch NAME] [--workflow FILE]
  ci_times.py [PROJECT] --files      only the files, without the network

It reads the last successful runs with `gh` (read only) and gives, for each workflow, the median of: the wait of the
person, the queue, each job, the slowest steps. It names the jobs that decide the total time. It also counts the runs
that passed only at a second attempt. Then it reads the workflow files. CHECK needs a look. Nothing is modified.
"""

import argparse
import json
import os
import re
import subprocess
import sys
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from statistics import median

INSTALL = re.compile(r"\b(npm (ci|install|i)|pnpm (install|i)|yarn( install)?$|bun install|pip install|poetry install|uv sync|bundle install|composer install|cargo (build|test|clippy)|go (build|test)|gradlew?|mvn)\b", re.M)
CACHE = re.compile(r"actions/cache|^\s*cache\s*:|rust-cache|sccache|setup-uv|gradle/actions|setup-gradle|cache-from|enable-cache|bundler-cache|turbo|nx-cloud|setup-go", re.M)


def gh(top, path):
    try:
        done = subprocess.run(["gh", "api", path], cwd=top, capture_output=True, timeout=40)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise RuntimeError("gh does not answer: %s" % type(error).__name__) from None
    if done.returncode:
        raise RuntimeError(done.stderr.decode("utf-8", "replace").strip().split("\n")[0][:200])
    return json.loads(done.stdout)


def when(text):
    return datetime.fromisoformat(text.replace("Z", "+00:00")) if text else None


def seconds(start, end):
    return max(0, (when(end) - when(start)).total_seconds()) if start and end else 0


def shown(value):
    return "%d min %02d s" % divmod(round(value), 60) if value >= 60 else "%d s" % round(value)


def history(top, args):
    """The lines of the report on the real runs."""
    query = "per_page=100" + ("&branch=" + args.branch if args.branch else "")
    where = "actions/workflows/%s/runs" % args.workflow if args.workflow else "actions/runs"
    every = gh(top, "repos/{owner}/{repo}/%s?%s" % (where, query))["workflow_runs"]
    chosen = defaultdict(list)
    for run in every:
        if run["conclusion"] == "success" and len(chosen[run["name"]]) < args.runs:
            chosen[run["name"]].append(run)
    runs = [run for group in chosen.values() for run in group]
    with ThreadPoolExecutor(8) as pool:
        jobs = dict(zip((run["id"] for run in runs), pool.map(
            lambda run: gh(top, "repos/{owner}/{repo}/actions/runs/%d/jobs?per_page=100" % run["id"])["jobs"], runs)))
    lines = []
    for name, group in sorted(chosen.items()):
        total, machine, queue, ends = [], [], [], Counter()
        times, steps = defaultdict(list), defaultdict(list)
        for run in group:
            done = [job for job in jobs[run["id"]] if job["conclusion"] == "success" and job["started_at"] and job["completed_at"]]
            if not done:
                continue
            last = max(done, key=lambda job: when(job["completed_at"]))
            total.append(seconds(min(job["created_at"] or job["started_at"] for job in done), last["completed_at"]))
            machine.append(sum(seconds(job["started_at"], job["completed_at"]) for job in done))
            ends[last["name"]] += 1
            for job in done:
                queue.append(seconds(job["created_at"], job["started_at"]))
                times[job["name"]].append(seconds(job["started_at"], job["completed_at"]))
                for step in job["steps"] or []:
                    steps[job["name"], step["name"]].append(seconds(step["started_at"], step["completed_at"]))
        if not total:
            continue
        lines += ["", "## %s: %s to wait, %s of machine (median of %d runs)" % (name, shown(median(total)), shown(median(machine)), len(total)),
                  "Queue: %s median, %s at worst. Total: %s to %s." % (shown(median(queue)), shown(max(queue)), shown(min(total)), shown(max(total))),
                  "Ends last: " + ", ".join("%s (%d of %d)" % (job, count, len(total)) for job, count in ends.most_common(3))]
        lines += ["- job %s: %s" % (job, shown(median(spent))) for job, spent in sorted(times.items(), key=lambda item: -median(item[1]))[:12]]
        slow = sorted(((median(spent), job, step) for (job, step), spent in steps.items()), reverse=True)[:12]
        lines += ["  - step %s > %s: %s" % (job, step, shown(spent)) for spent, job, step in slow if spent >= 5]
    states = Counter(run["conclusion"] or run["status"] for run in every)
    again = [run for run in every if run["conclusion"] == "success" and run["run_attempt"] > 1]
    lines += ["", "## The last %d runs" % len(every), ", ".join("%s %d" % state for state in states.most_common())]
    lines += ["- passed only at attempt %d, same commit: an unstable test or service? %s" % (run["run_attempt"], run["html_url"]) for run in again[:10]]
    return lines


def files(top):
    """What the workflow files forget. A regular expression reads them: each line is a question."""
    folder = os.path.join(top, ".github", "workflows")
    names = sorted(name for name in os.listdir(folder) if name.endswith((".yml", ".yaml"))) if os.path.isdir(folder) else []
    lines = ["", "## Workflow files (%d)" % len(names)]
    for name in names:
        with open(os.path.join(folder, name), encoding="utf-8", errors="replace") as file:
            text = re.sub(r"(?m)^\s*#.*$", "", file.read())
        def check(message):
            lines.append("- CHECK %s: %s" % (name, message))
        asked = "pull_request" in text
        installs = len(INSTALL.findall(text))
        if installs and not CACHE.search(text):
            check("installs or builds, and no cache is visible")
        if asked and not re.search(r"^\s*concurrency\s*:", text, re.M):
            check("no `concurrency`: an old run continues after a new push")
        if asked and not re.search(r"^\s*paths(-ignore)?\s*:|paths-filter|changed-files", text, re.M):
            check("runs for each change, documentation too")
        if "timeout-minutes" not in text:
            check("no `timeout-minutes`: a blocked job runs for 6 hours")
        if re.search(r"fetch-depth:\s*0", text):
            check("`fetch-depth: 0` downloads all the history")
        if installs > 2:
            check("%d install or build commands: the same work several times?" % installs)
        if asked and re.search(r"macos-|windows-", text):
            check("macOS or Windows for each pull request: are they necessary there, or only on main?")
        if re.search(r"continue-on-error:\s*true|\|\|\s*true", text):
            check("a failure is hidden (`continue-on-error` or `|| true`)")
        if re.search(r"nick-fields/retry|--retries|--reruns|retry-on", text):
            check("new tries are automatic: they hide an unstable test")
    return lines


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("project", nargs="?", default=".")
    parser.add_argument("--runs", type=int, default=15)
    parser.add_argument("--branch")
    parser.add_argument("--workflow")
    parser.add_argument("--files", action="store_true")
    args = parser.parse_args()
    lines = ["# CI of %s" % os.path.abspath(args.project)]
    if not args.files:
        try:
            lines += history(args.project, args)
        except RuntimeError as error:
            lines += ["", "## Real times not read: %s" % error]
    print("\n".join(lines + files(args.project)))


if __name__ == "__main__":
    main()
