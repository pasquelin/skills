#!/usr/bin/env python3
"""scan: the places where a program takes something it must give back, in any language.

  scan.py [--diff FILE] [--all] [PATH...]

Without --diff, reads the source files git knows under PATH (the whole repository by default).
With --diff, reads only the lines the diff adds. Prints the languages found, then the leads: a
resource taken, a collection that lives as long as the program, a reference that can form a cycle.
A lead whose release is not seen in the same file comes first. The others are listed too in a diff, in a
short list or with --all, else only counted. A collection nothing fills in its file is not listed. A lead is not a leak: the release may be elsewhere, or the resource may live on purpose.
"""

import argparse
import os
import re
import subprocess
import sys

MAX_BYTES = 1024 * 1024
MAX_LEADS = 60
MANY = 3
LANGUAGES = {
    "js-ts": (".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".mts", ".cts", ".vue", ".svelte"),
    "rust": (".rs",), "go": (".go",), "python": (".py",),
    "jvm": (".java", ".kt", ".kts", ".scala", ".groovy"),
    "c-cpp": (".c", ".h", ".cc", ".cpp", ".cxx", ".hpp", ".hh"),
    "dotnet": (".cs", ".vb", ".fs"), "swift-objc": (".swift", ".m", ".mm"),
    "others": (".dart", ".rb", ".php", ".ex", ".exs"),
}
TESTS = re.compile(r"(^|/)(tests?|__tests__|specs?|fixtures?)/|[._-](test|spec)s?\.[^/]+$|(^|/)test_[^/]+$")
COMMENT = re.compile(r"^\s*(//|/\*|\*|#(?!\[|include|import|define)|--)")
# language: (what, how it is taken, how it is given back). None: no release to look for.
RULES = {
    "js-ts": [
        ("listener", r"\.addEventListener\(", r"removeEventListener|AbortController|signal\b|once:\s*true"),
        ("subscription", r"\.(?:subscribe|observe|watch)\(|\.on\(\s*['\"`]", r"unsubscribe|unobserve|disconnect\(|\.off\(|removeListener|removeAllListeners|\.unwatch\(|takeUntil|return\s*\(\)\s*=>|\boff\w*\("),
        ("timer", r"\bsetInterval\(", r"clearInterval"),
        ("animation loop", r"\brequestAnimationFrame\(", r"cancelAnimationFrame"),
        ("worker, socket or channel", r"new (?:Shared)?Worker\(|new WebSocket\(|new EventSource\(|new BroadcastChannel\(|new RTCPeerConnection\(", r"\.terminate\(|\.close\("),
        ("object URL", r"createObjectURL\(", r"revokeObjectURL"),
        ("image bitmap or video frame", r"createImageBitmap\(|new VideoFrame\(", r"\.close\("),
        ("media stream", r"getUserMedia\(|getDisplayMedia\(", r"\.stop\("),
        ("file or stream", r"\bcreate(?:Read|Write)Stream\(|\bfs\.open(?:Sync)?\(|\bopen\(.*await", r"\.close\(|closeSync|\.destroy\(|pipeline\("),
        ("program-long collection", r"^(?:export\s+)?(?:const|let|var)\s+\w+(?:\s*:[^=]+)?\s*=\s*(?:new (?:Map|Set|Array)\b|\[\s*\]|\{\s*\})", r"\.delete\(|\.clear\(|\.shift\(|\.splice\(|\.length\s*=\s*0"),
    ],
    "rust": [
        ("memory given up on purpose", r"mem::forget\(|Box::leak\(|ManuallyDrop::new\(|\.into_raw\(|::into_raw\(", r"from_raw\(|ManuallyDrop::drop|ManuallyDrop::into_inner"),
        ("shared owner, possible cycle", r"(?:Rc|Arc)<\s*(?:RefCell|Mutex|RwLock)<|(?:RefCell|Mutex|RwLock)<\s*(?:(?:Option|Vec)<\s*)?(?:Rc|Arc)<", r"\bWeak\b|downgrade\("),
        ("detached task or thread", r"(?:tokio|async_std|smol)::(?:task::)?spawn\(|thread::spawn\(", r"\.abort\(|JoinSet|\.join\(|\.await|CancellationToken|TaskTracker|select!"),
        ("unbounded queue", r"unbounded_channel\(|mpsc::channel\(\)|unbounded\(\)", None),
        ("program-long collection", r"static\s+(?:ref\s+)?\w+\s*:\s*.*(?:HashMap|Vec|DashMap|BTreeMap|HashSet)", r"\.remove\(|\.clear\(|\.retain\(|\.truncate\(|\.pop"),
        ("foreign memory", r"\b(?:malloc|calloc|CString::into_raw)\(", r"\bfree\(|from_raw"),
    ],
    "go": [
        ("goroutine", r"\bgo\s+(?:func\b|[\w.]+\()", r"ctx\.Done\(\)|context\.|<-\s*(?:done|stop|quit)|WaitGroup|errgroup|\.Wait\("),
        ("response body", r"\bhttp\.(?:Get|Post|Head|PostForm)\(|\.Do\(\s*req", r"Body\.Close\("),
        ("timer or ticker", r"time\.NewTicker\(|time\.Tick\(", r"\.Stop\("),
        ("cancel function", r"context\.With(?:Cancel|Timeout|Deadline)\(", r"defer\s+\w*[cC]ancel\w*\(|\bcancel\w*\(\)"),
        ("file, connection or rows", r"os\.(?:Open|Create|OpenFile)\(|net\.(?:Dial|Listen)\w*\(|\.Query(?:Context)?\(|sql\.Open\(", r"\.Close\("),
        ("program-long collection", r"^var\s+\w+\s*=\s*(?:make\(map|map\[)|^var\s+\w+\s+(?:map\[|sync\.Map)", r"\bdelete\(|\.Delete\(|\bclear\("),
        ("C memory", r"C\.(?:CString|malloc|CBytes)\(", r"C\.free\("),
    ],
    "python": [
        ("file or connection", r"(?<!with )\b(?:open|socket\.socket|sqlite3\.connect|urlopen)\(", r"\bwith\b|\.close\("),
        ("client session", r"(?:aiohttp\.ClientSession|requests\.Session|httpx\.(?:Async)?Client)\(", r"\bwith\b|\.close\(|\.aclose\("),
        ("task", r"asyncio\.create_task\(|ensure_future\(", r"\.cancel\(|TaskGroup|gather\(|add_done_callback|await\s+\w*task"),
        ("thread or pool", r"\bThread\(|(?:Thread|Process)PoolExecutor\(|\bPool\(", r"\.join\(|\.shutdown\(|\bwith\b|\.terminate\("),
        ("cache without limit", r"@(?:functools\.)?(?:cache\b|lru_cache\(\s*(?:maxsize\s*=\s*)?None)", r"cache_clear"),
        ("cache on a method", r"^\s+@(?:functools\.)?(?:lru_)?cache\b", None),
        ("program-long collection", r"^\w+(?:\s*:\s*[^=]+)?\s*=\s*(?:\{\s*\}|\[\s*\]|dict\(\)|list\(\)|set\(\)|defaultdict\()", r"\.pop\(|\.popitem\(|\.clear\(|\bdel\s|maxlen"),
        ("signal or callback", r"signals?\.\w+\.connect\(|\.connect\(\s*self\.|register_callback\(|atexit\.register\(", r"\.disconnect\(|unregister|weak"),
    ],
    "jvm": [
        ("stream, connection or cursor", r"new\s+\w*(?:InputStream|OutputStream|Reader|Writer|Socket|Scanner)\(|\.getConnection\(|\.prepareStatement\(|\.rawQuery\(|\.openInputStream\(", r"try\s*\(|\.use\s*\{|\.close\("),
        ("executor or thread", r"Executors\.new\w+\(|new\s+(?:Thread|Timer)\(|HandlerThread\(", r"\.shutdown|\.interrupt\(|\.cancel\(|\.quit"),
        ("listener or receiver", r"\.add\w*Listener\(|\.register(?:Receiver|Listener|Callback|Observer)\w*\(|observeForever\(", r"\.remove\w*Listener\(|\.unregister|removeObserver"),
        ("thread local", r"ThreadLocal[<(.]", r"\.remove\("),
        ("coroutine outside a scope", r"GlobalScope\.|CoroutineScope\(", r"\.cancel\("),
        ("program-long collection", r"static\s+(?:final\s+)?(?:\w+\s+)*(?:Concurrent)?(?:Hash)?(?:Map|List|Set)\s*<", r"\.remove\(|\.clear\(|Weak|Caffeine|maximumSize"),
        ("static view or context", r"static\s+(?:\w+\s+)*(?:Context|Activity|View|Fragment|Drawable)\s+\w+", None),
    ],
    "c-cpp": [
        ("heap memory", r"\b(?:malloc|calloc|realloc|strdup|asprintf)\s*\(", r"\bfree\s*\("),
        ("object", r"=\s*new\s+\w|\bnew\s+\w+\s*[\[(]", r"\bdelete\b|unique_ptr|shared_ptr|\.reset\("),
        ("file, descriptor or map", r"\b(?:fopen|open|socket|accept|mmap|opendir|dup)\s*\(", r"\b(?:fclose|close|munmap|closedir)\s*\("),
        ("base class without virtual destructor", r"^\s*virtual\s+(?!~)", r"virtual\s+~|~\w+\(\)\s*(?:override|=)"),
        ("shared owner, possible cycle", r"(?:std::)?shared_ptr<\w+>\s+m?_?\w*(?:parent|owner|next|prev|self|child)", r"weak_ptr"),
        ("detached thread", r"\.detach\(\)|pthread_create\s*\(", r"pthread_join|\.join\("),
    ],
    "dotnet": [
        ("event handler", r"\w\s*\+=\s*(?:new\s+\w+Handler|\w+\s*;|\([^)]*\)\s*=>)", r"-="),
        ("disposable", r"new\s+\w*(?:Stream|Reader|Writer|Connection|Command|Client|Timer|CancellationTokenSource|Bitmap)\(", r"\busing\b|\.Dispose(?:Async)?\("),
        ("subscription", r"\.Subscribe\(", r"\.Dispose\(|DisposeWith|TakeUntil"),
        ("program-long collection", r"static\s+(?:readonly\s+)?(?:Concurrent)?(?:Dictionary|List|HashSet|ConcurrentBag)\s*<", r"\.(?:Try)?Remove\(|\.Clear\("),
        ("unmanaged memory", r"Marshal\.AllocHGlobal\(|GCHandle\.Alloc\(", r"FreeHGlobal|\.Free\("),
    ],
    "swift-objc": [
        ("closure that may hold self", r"(?:sink|receive|scheduledTimer|addObserver|asyncAfter|completion\w*|on\w+)\b.*\{(?!.*\[(?:weak|unowned))", r"\[(?:weak|unowned) self\]"),
        ("timer or display link", r"Timer\.(?:scheduledTimer|publish)|CADisplayLink\(", r"\.invalidate\(|\.cancel\("),
        ("observer", r"\.addObserver\(", r"removeObserver"),
        ("strong delegate", r"^\s*(?:public |private |internal )?var\s+\w*[dD]elegate\b", r"weak\s+var\s+\w*[dD]elegate"),
        ("manual memory", r"\.allocate\(|passRetained\(|\b(?:malloc|CF\w+Create\w*|CG\w+Create\w*)\(", r"\.deallocate\(|\.release\(|takeRetainedValue|CFRelease|\bfree\("),
    ],
    "others": [
        ("controller, stream or timer (Dart)", r"(?:AnimationController|TextEditingController|ScrollController|FocusNode|StreamController)(?:<[^>]*>)?\(|\.listen\(|Timer\.periodic\(", r"\.dispose\(|\.cancel\(|\.close\("),
        ("program-long collection (Ruby)", r"^\s*(?:@@\w+|[A-Z][A-Z_]+)\s*(?:\|\|)?=\s*(?:\{\}|\[\]|Hash\.new|Array\.new)", r"\.delete|\.clear|\.shift"),
        ("static collection (PHP worker)", r"static\s+(?:array\s+)?\$\w+\s*=\s*(?:\[\]|array\(\))", r"unset\(|array_shift"),
        ("process or table (Elixir)", r"\bspawn\(|:ets\.new\(", r":ets\.delete|Process\.exit|Supervisor"),
    ],
}
# Graphics memory, whatever the language calling it.
GRAPHICS = [
    ("graphics resource", r"\.create(?:Buffer|Texture|Framebuffer|Renderbuffer|QuerySet|VertexArray)\(|\bglGen\w+\(|vkCreate\w+\(|vkAllocateMemory\(", r"\.destroy\(|\.delete(?:Buffer|Texture|Framebuffer|Renderbuffer|VertexArray)\(|glDelete\w+\(|vkDestroy\w+\(|vkFreeMemory\(|\.dispose\("),
    ("scene object", r"new\s+(?:THREE\.)?\w*(?:Geometry|Material|Texture|RenderTarget)\(", r"\.dispose\("),
]
RULES = {language: [(what, re.compile(take), give and re.compile(give)) for what, take, give in rules + GRAPHICS]
         for language, rules in RULES.items()}


# A program-long collection is followed by its own name: what fills it, and what empties it.
NAMED = re.compile(r"(\$?\b[A-Za-z_]\w*)\s*(?::[^=]*?|<[^=]*?)?\s*(?:\|\|)?=(?!=)|static\s+(?:ref\s+)?(?:mut\s+)?(\w+)\s*:|var\s+(\w+)\s")
FILLS = r"\s*(?:\??\.(?:set|add|push|unshift|append|extend|insert|update|setdefault|put\w*|entry|push_back|Add|TryAdd|Store|Enqueue|enqueue|offer|lock|write|borrow_mut|computeIfAbsent|GetOrAdd|merge)\b|\[[^\]]*\]\s*(?:\|\|)?=(?!=)|\s<<\s)"
EMPTIES = r"\s*(?:\??\.(?:delete|clear|pop\w*|shift|splice|remove\w*|retain|truncate|drain|discard|Remove\w*|TryRemove|Clear|Delete|evict\w*)\b|\.length\s*=\s*0)"


def collection_state(line, text):
    """None when nothing here fills this collection, else whether something empties it."""
    match = NAMED.search(line)
    name = match and next((group for group in match.groups() if group), None)
    if not name:
        return False
    name = re.escape(name)
    if not re.search(r"(?<![\w.])" + name + FILLS, text):
        return None
    return bool(re.search(r"(?<![\w.])" + name + EMPTIES, text)
                or re.search(r"\b(?:delete|del|unset)\b[\s(]*" + name + r"\b|\bclear\(" + name, text))


def git(*args):
    done = subprocess.run(["git", "-c", "core.quotePath=false", *args], capture_output=True)
    if done.returncode:
        sys.exit("scan: " + done.stderr.decode(errors="replace").strip())
    return done.stdout


def language_of(path):
    end = os.path.splitext(path)[1].lower()
    return next((language for language, ends in LANGUAGES.items() if end in ends), None)


def content(path):
    if os.path.islink(path) or not os.path.isfile(path) or os.path.getsize(path) > MAX_BYTES:
        return None
    with open(path, encoding="utf-8", errors="replace") as file:
        return file.read()


def added_lines(diff):
    """The lines a diff adds: {file: {line number: text}}."""
    files, name, at, old, new = {}, None, 0, 0, 0
    with open(diff, encoding="utf-8", errors="replace") as file:
        for line in file.read().split("\n"):
            if old or new:
                if line.startswith("+"):
                    files.setdefault(name, {})[at] = line[1:]
                    new, at = new - 1, at + 1
                elif line.startswith("-"):
                    old -= 1
                elif not line.startswith("\\"):
                    old, new, at = old - 1, new - 1, at + 1
            elif line.startswith("+++ "):
                name = line[4:].rstrip("\t")
                name = name[2:] if name.startswith("b/") else name
            else:
                hunk = re.match(r"@@ -\d+(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", line)
                if hunk:
                    old, at, new = int(hunk.group(1) or 1), int(hunk.group(2)), int(hunk.group(3) or 1)
    return files


def gathered(group):
    """One row for each file and kind, when it has more than MANY leads: all the lines, and the code of the first."""
    kinds = {}
    for _, path, at, what, line in group:
        kinds.setdefault((path, what), []).append((at, line))
    return [(path, what, part) for (path, what), places in kinds.items()
            for part in ([places] if len(places) > MANY else [[place] for place in places])]


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--diff", help="read only the lines this diff adds")
    parser.add_argument("--all", action="store_true", help="list the leads whose release is seen too")
    parser.add_argument("paths", nargs="*")
    args = parser.parse_args()
    diff = args.diff and os.path.abspath(args.diff)
    here = [os.path.abspath(path) for path in args.paths]
    os.chdir(git("rev-parse", "--show-toplevel").decode().strip())
    if diff:
        chosen = added_lines(diff)
    else:
        raw = git("ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", *(here or ["."]))
        chosen = {name.decode(errors="surrogateescape"): None for name in raw.split(b"\0") if name}

    counts, leads = {}, []
    for path, lines in sorted(chosen.items()):
        language = language_of(path)
        text = content(path) if language and not TESTS.search(path) else None
        if text is None:
            continue
        counts[language] = counts.get(language, 0) + 1
        numbered = lines.items() if lines is not None else enumerate(text.split("\n"), 1)
        numbered = [(at, line) for at, line in numbered if not COMMENT.match(line)]
        for what, take, give in RULES[language]:
            released = bool(give and give.search(text))
            for at, line in numbered:
                if not take.search(line):
                    continue
                state = collection_state(line, text) if "collection" in what else released
                if state is not None:
                    leads.append((state, path, at, what, line.strip()[:110]))

    print("languages: " + (", ".join("%s (%d files)" % item for item in sorted(counts.items(), key=lambda i: -i[1])) or "none known"))
    unseen = [lead for lead in leads if not lead[0]]
    seen = [lead for lead in leads if lead[0]]
    print("leads: %d with no release seen in the file, %d with one" % (len(unseen), len(seen)))
    for title, group in (("No release seen in the file", unseen), ("Release seen: check every path reaches it", seen if args.all or diff or len(leads) <= MAX_LEADS else [])):
        if group:
            print("\n## %s (%d)" % (title, len(group)))
        rows = gathered(group)
        for path, what, places in rows[:MAX_LEADS]:
            print("- %s:%s  [%s]  %s" % (path, ",".join(str(at) for at, _ in places), what, places[0][1]))
        if len(rows) > MAX_LEADS:
            areas = {}
            for path, _, places in rows[MAX_LEADS:]:
                area = "/".join(path.split("/")[:-1][:3]) or "."
                areas[area] = areas.get(area, 0) + len(places)
            most = sorted(areas.items(), key=lambda item: -item[1])[:12]
            print("- and %d more. Pass a folder to see them: %s" % (sum(areas.values()), ", ".join("%s (%d)" % area for area in most)))


if __name__ == "__main__":
    main()
