#!/usr/bin/env python3
"""audit: mechanical search checks of a website. Short result, full list with --only or --json.

  audit.py FOLDER [--base https://example.com]   a built site (the HTML files)
  audit.py https://example.com [--max 200]       a site online, or a local server
  audit.py URL --redirects moves.csv             a migration: lines "old,new"

Levels: ERROR breaks a documented rule. CHECK needs a decision or a look. INFO is a fact.
Exit code: 0 no error, 1 errors, 2 the audit could not run. Python 3.8+, no dependency.
"""
import argparse
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from html.parser import HTMLParser
from urllib.parse import quote, unquote, urljoin, urlsplit

AGENT = "Mozilla/5.0 (compatible; site-audit)"
VOID = set("area base br col embed hr img input link meta source track wbr".split())
HIDDEN = {"script", "style", "template", "noscript", "svg", "head"}
BLOCK = {"p", "li", "h1", "h2", "h3", "h4", "h5", "h6", "td", "th", "dd", "dt", "blockquote", "figcaption", "summary", "div", "section",
         "article", "main", "header", "footer", "nav", "button", "label", "body"}
WORDS = {k: set(v.split()) for k, v in {
    "en": "the and of to is are with for this that you your from have not it be was our can",
    "fr": "un il elle ne ou se le la les des et est une dans pour que qui vous votre avec sur pas ce nous sont au aux du",
    "es": "el los las y una en que es por con para su se del como más pero sus está",
    "de": "der die das und ist ein eine mit für auf nicht sie den von zu im auch dem wir",
    "it": "il gli di che è un una per con non sono del della nel alla più anche",
    "pt": "o os as e uma em que é por com para não do da dos das você mais seu",
    "nl": "de het een en van is dat voor met niet zijn op aan ook wij uw",
}.items()}
LANGS = set(("aa ab ae af ak am an ar as av ay az ba be bg bh bi bm bn bo br bs ca ce ch co cr cs cu cv cy da de dv dz ee el en eo es et eu fa "
             "ff fi fil fj fo fr fy ga gd gl gn gu gv ha haw he hi ho hr ht hu hy hz ia id ie ig ii ik io is it iu iw ja jv ka kg ki kj kk kl km kn "
             "ko kr ks ku kv kw ky la lb lg li ln lo lt lu lv mg mh mi mk ml mn mr ms mt my na nb nd ne ng nl nn no nr nv ny oc oj om or os "
             "pa pi pl ps pt qu rm rn ro ru rw sa sc sd se sg si sk sl sm sn so sq sr ss st su sv sw ta te tg th ti tk tl tn to tr ts tt tw "
             "ty ug uk ur uz ve vi vo wa wo xh yi yo yue za zh zu").split())
SEARCH_BOTS = ("Googlebot", "Bingbot", "OAI-SearchBot", "Claude-SearchBot", "PerplexityBot")


class Page(HTMLParser):
    """What a search engine reads in the served HTML, without JavaScript."""

    def __init__(self, url, html):
        super().__init__(convert_charrefs=True)
        self.url, self.size = url, len(html)
        self.title, self.h1, self.lang, self.meta = None, 0, "", defaultdict(list)
        self.canonical, self.alternates, self.links, self.images = [], [], [], []
        self.jsonld, self.ids, self.blocks, self.scripts = [], set(), [], 0
        self.stack, self.buffer, self.take, self.base = [], [], None, url
        self.status, self.headers, self.chain = 200, {}, []
        self.feed(html.decode("utf-8", "replace"))
        self.flush()
        self.text = " ".join(t for t, _ in self.blocks)

    def flush(self):
        text = " ".join("".join(self.buffer).split())
        if text:
            self.blocks.append((text, next((l for _, l in reversed(self.stack) if l), self.lang)))
        self.buffer = []

    def handle_starttag(self, tag, attrs):
        a = {k: v or "" for k, v in attrs}
        if a.get("id"):
            self.ids.add(a["id"])
        if tag == "a" and a.get("name"):
            self.ids.add(a["name"])
        if tag == "html":
            self.lang = a.get("lang", "")
        elif tag == "base" and a.get("href"):
            self.base = urljoin(self.url, a["href"])
        elif tag == "meta":
            self.meta[(a.get("name") or a.get("property") or a.get("http-equiv") or "").lower()].append(a.get("content", ""))
        elif tag == "link":
            rel = a.get("rel", "").lower().split()
            if "canonical" in rel:
                self.canonical.append(a.get("href", "").strip())
            if "alternate" in rel and a.get("hreflang"):
                self.alternates.append((a["hreflang"].strip(), a.get("href", "").strip()))
        elif tag == "h1":
            self.h1 += 1
        elif tag == "a" and "href" in a:
            self.links.append((a["href"].strip(), a.get("rel", "")))
        elif tag == "img":
            self.images.append(a)
        elif tag == "script":
            self.scripts += 1
            if a.get("type", "").lower() == "application/ld+json":
                self.take = "jsonld"
                self.jsonld.append("")
        elif tag == "title" and self.title is None and not any(t == "svg" for t, _ in self.stack):
            self.take, self.title = "title", ""
        if tag in BLOCK:
            self.flush()
        if tag not in VOID:
            self.stack.append((tag, a.get("lang", "")))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag in ("script", "title"):
            self.take = None
        if tag in BLOCK:
            self.flush()
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        if self.take == "jsonld":
            self.jsonld[-1] += data
        elif self.take == "title":
            self.title += data
        elif not any(t in HIDDEN for t, _ in self.stack):
            self.buffer.append(data)

    @property
    def refresh(self):
        """Target of an immediate redirect written in the page."""
        found = re.match(r"\s*[0-3]\s*;\s*url\s*=\s*['\"]?([^'\"]+)", (self.meta["refresh"] or [""])[0], re.I)
        return urljoin(self.url, found.group(1).strip()) if found else None

    @property
    def noindex(self):
        rules = ",".join(self.meta["robots"] + self.meta["googlebot"] + [self.headers.get("x-robots-tag", "")]).lower()
        return bool(re.search(r"\b(noindex|none)\b", rules))


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *_):
        return None


OPENER = urllib.request.build_opener(NoRedirect)
CURL = False


def request(url, method="GET"):
    """(status, headers, body) of one request, redirects not followed. Status 0: no answer."""
    global CURL
    url = quote(url, safe=":/?#[]@!$&'()*+,;=%~")
    if not CURL:
        try:
            with OPENER.open(urllib.request.Request(url, method=method, headers={"User-Agent": AGENT}), timeout=20) as answer:
                return answer.status, {k.lower(): v for k, v in answer.headers.items()}, answer.read()
        except urllib.error.HTTPError as error:
            return error.code, {k.lower(): v for k, v in error.headers.items()}, error.read()
        except urllib.error.URLError as error:
            if "CERTIFICATE" not in str(error).upper() or not shutil.which("curl"):
                return 0, {"error": str(error)}, b""
            CURL = True  # this Python has no certificates; curl has them and still verifies
        except (OSError, ValueError) as error:
            return 0, {"error": str(error)}, b""
    with tempfile.TemporaryDirectory(prefix="tmp-audit-") as folder:
        head, body = os.path.join(folder, "h"), os.path.join(folder, "b")
        done = subprocess.run(["curl", "-sS", "-m", "20", "-A", AGENT, "-D", head, "-o", body, *(["-I"] if method == "HEAD" else []), "--", url],
                              capture_output=True)
        if done.returncode:
            return 0, {"error": done.stderr.decode("utf-8", "replace").strip()}, b""
        with open(head, encoding="latin-1") as file:
            lines = file.read().strip().split("\n\n")[-1].splitlines()
        content = b""
        if method == "GET" and os.path.exists(body):
            with open(body, "rb") as file:
                content = file.read()
        return int(lines[0].split()[1]), {k.lower(): v.strip() for k, _, v in (l.partition(":") for l in lines[1:])}, content


def follow(url, method="GET"):
    """(chain of (status, url), headers, body) until the final answer."""
    chain = []
    while True:
        status, headers, body = request(url, method)
        chain.append((status, url))
        target = headers.get("location")
        if status not in (301, 302, 303, 307, 308) or not target or len(chain) > 9:
            return chain, headers, body
        url = urljoin(url, target)


def key(url):
    """One name for all the forms of one address: /a, /a/, /a.html, /a/index.html."""
    path = unquote(urlsplit(url).path) or "/"
    path = re.sub(r"(^|/)index\.html?$", r"\1", path)
    return re.sub(r"\.html?$", "", path).rstrip("/") or "/"


def lang_score(words, lang):
    return sum(w in WORDS.get(lang, ()) for w in words)


def language(text, expected):
    """The language of a text of 8 words or more, when it is clearly not the expected one."""
    words = re.findall(r"[^\W\d_]+", text.lower())
    if len(words) < 8:
        return None
    score = sorted(((sum(w in known for w in words), lang) for lang, known in WORDS.items()), reverse=True)
    if score[0][0] < 4 or score[0][0] < 2 * score[1][0] or lang_score(words, expected) * 4 > score[0][0]:
        return None
    return score[0][1]


class Robots:
    def __init__(self, text):
        self.groups, self.sitemaps, agents, open_ = {}, [], [], False
        for line in text.splitlines():
            field, _, value = line.split("#")[0].partition(":")
            field, value = field.strip().lower(), value.strip()
            if field == "user-agent":
                agents = agents + [value.lower()] if open_ else [value.lower()]
                open_ = True
                self.groups.setdefault(value.lower(), [])
            elif field in ("allow", "disallow"):
                open_ = False
                for agent in agents:
                    if value:
                        self.groups[agent].append((field == "allow", value))
            elif field == "sitemap":
                self.sitemaps.append(value)

    def allowed(self, bot, path):
        """A bot obeys one group: its own, or else the group *. The longest rule wins."""
        rules = self.groups.get(bot.lower(), self.groups.get("*", []))
        best = (0, True)
        for allow, rule in rules:
            pattern = re.escape(rule).replace(r"\*", ".*")
            if re.match(pattern[:-2] + "$" if pattern.endswith(r"\$") else pattern, path):
                best = max(best, (len(rule), allow))
        return best[1]


class Audit:
    def __init__(self, args):
        self.args, self.found, self.skipped = args, {}, []
        self.pages, self.assets, self.sitemap, self.robots = {}, {}, {}, None
        self.online = bool(re.match(r"https?://", args.site))
        self.moved = {}
        self.site = args.base or args.site

    def add(self, level, code, message, example):
        self.found.setdefault((level, code, message), []).append(example)

    # ------------------------------------------------------------ read the site

    def read_folder(self):
        root = os.path.realpath(self.args.site)
        files = []
        for folder, dirs, names in os.walk(root):
            dirs[:] = [d for d in dirs if d not in ("node_modules", ".git")]
            files += [os.path.join(folder, n) for n in names]
        self.files = {"/" + os.path.relpath(f, root).replace(os.sep, "/") for f in files}
        html = {}
        for name in self.files:
            if re.search(r"\.html?$", name):
                with open(root + name.replace("/", os.sep), "rb") as file:
                    html[name] = file.read()
        texts = {}
        for name in ("/robots.txt", "/_redirects"):
            if name in self.files:
                with open(root + name.replace("/", os.sep), encoding="utf-8", errors="replace") as file:
                    texts[name] = file.read()
        base = self.args.base
        if not base:
            hosts = Counter()
            for body in html.values():
                hosts.update(re.findall(rb"rel=[\"']?canonical[\"']?[^>]*href=[\"']?(https?://[^/\"'>]+)", body))
            base = hosts.most_common(1)[0][0].decode() if hosts else "http://site.invalid"
        self.base = base.rstrip("/")
        for line in texts.get("/_redirects", "").splitlines():
            parts = line.split()
            if len(parts) > 1 and not line.startswith("#"):
                self.moved[key(parts[0])] = parts[1]
        for name, body in sorted(html.items()):
            if re.search(r"(^|/)(404|500|_not-found)(/index)?\.html?$", name) or b"google-site-verification:" in body[:200]:
                continue
            page = Page(self.base + quote(name), body)
            page.name = name
            twin = self.pages.get(key(name))
            if twin is None or len(body) > twin.size:
                self.pages[key(name)] = page
        self.robots = Robots(texts.get("/robots.txt", ""))
        if "/robots.txt" not in self.files:
            self.skipped.append("robots.txt (not in the folder)")
        maps = [n for n in self.files if re.search(r"sitemap[^/]*\.xml$", n)]

        def load(url):
            name = unquote(urlsplit(url).path)
            if name in self.files:
                with open(root + name.replace("/", os.sep), "rb") as file:
                    return file.read()
        self.read_sitemaps([self.base + n for n in sorted(maps)], load)
        self.skipped.append("status codes, redirects, unknown address and headers (give a URL to measure them)")

    def exists(self, url):
        """True, False, or None when it cannot be known."""
        name = unquote(urlsplit(url).path) or "/"
        if key(url) in self.pages or key(url) in self.moved:
            return True
        if not self.online:
            if name in self.files or name.rstrip("/") + "/index.html" in self.files or name + ".html" in self.files:
                return True
            return None if urlsplit(url).query else False
        parts = urlsplit(url)  # the site under test can be a local copy of the official address
        return self.assets.get(url, self.assets.get(self.base + (parts.path or "/") + (f"?{parts.query}" if parts.query else "")))

    def read_online(self):
        chain, headers, body = follow(self.args.site)
        if chain[-1][0] != 200:
            sys.exit(f"audit: {self.args.site} answers {chain[-1][0]} {headers.get('error', '')}")
        first = urlsplit(chain[-1][1])
        self.base = f"{first.scheme}://{first.netloc}"
        status, _, text = request(self.base + "/robots.txt")
        self.robots = Robots(text.decode("utf-8", "replace") if status == 200 else "")
        self.read_sitemaps(self.robots.sitemaps or [self.base + "/sitemap.xml"],
                           lambda u: (lambda c, h, b: b if c[-1][0] == 200 else None)(*follow(u)))
        local = lambda u: self.base + (urlsplit(u).path or "/") + (f"?{urlsplit(u).query}" if urlsplit(u).query else "")
        todo, seen = [chain[-1][1], *map(local, self.sitemap)], set()
        with ThreadPoolExecutor(3) as pool:
            while todo and len(self.pages) < self.args.max:
                wave = []
                for url in todo:
                    url = url.split("#")[0]
                    if url not in seen and len(seen) < self.args.max:
                        seen.add(url)
                        wave.append(url)
                todo = []
                for url, (chain, headers, body) in zip(wave, pool.map(follow, wave)):
                    status, final = chain[-1]
                    self.assets[url] = 200 <= status < 400
                    if status in (429, 403):
                        self.skipped.append(f"{url} answers {status}")
                    if len(chain) > 1:
                        self.moved[key(url)] = final
                        self.redirect(url, chain)
                    if status != 200 or "html" not in headers.get("content-type", "html") or urlsplit(final).netloc != first.netloc:
                        continue
                    page = Page(final, body)
                    page.headers, page.chain, page.name = headers, chain, urlsplit(final).path
                    if key(final) not in self.pages:
                        self.pages[key(final)] = page
                        for href, _ in page.links:
                            target = urljoin(page.base, href)
                            if urlsplit(target).netloc == first.netloc and not urlsplit(target).query and \
                                    not re.search(r"\.(?!html?$)\w{2,5}$", urlsplit(target).path):
                                todo.append(target)
            if todo:
                self.skipped.append(f"pages after the first {self.args.max} (--max)")
            self.find_site()
            # Targets that were not read: files, images, pages above the limit.
            rest = {urljoin(p.base, h).split("#")[0] for p in self.pages.values() for h, _ in p.links}
            rest |= {urljoin(p.base, i["src"]) for p in self.pages.values() for i in p.images if i.get("src")}
            rest |= {u for p in self.pages.values() for u in p.meta["og:image"] if u.startswith("http")}
            rest = sorted(u for u in rest if self.internal(u) and u not in self.assets and key(u) not in self.pages)
            if len(rest) > 300:
                self.skipped.append(f"{len(rest) - 300} more links and images")
            for url, (chain, _, _) in zip(rest[:300], pool.map(lambda u: follow(local(u), "HEAD"), rest[:300])):
                status = chain[-1][0]
                self.assets[url] = None if status in (0, 403, 405, 429, 501) else status < 400
                if len(chain) > 1:
                    self.moved[key(url)] = chain[-1][1]
        self.probe(first)

    def redirect(self, url, chain):
        codes = " > ".join(f"{s} {urlsplit(u).path or '/'}" for s, u in chain)
        if len(chain) > 9:
            self.add("ERROR", "redirect-loop", "the redirects do not end", url)
        elif len(chain) > 2:
            self.add("CHECK", "redirect-chain", "more than one redirect to the final page", codes)

    def probe(self, first):
        home = f"{first.scheme}://{first.netloc}"
        folders = {"/" + p.name.strip("/").split("/")[0] for p in self.pages.values() if re.match(r"/[a-z]{2}(-\w+)?(/|$)", p.name)}
        for folder in sorted({""} | folders):
            status, headers, body = request(f"{home}{folder}/no-such-page-{int(time.time())}")
            if status == 200:
                self.add("ERROR", "unknown-page-200", "an unknown address answers 200, it must answer 404", folder + "/")
            elif status in (301, 302, 307, 308):
                self.add("CHECK", "unknown-page-redirect", "an unknown address is redirected, 404 is expected", f"{folder}/ > {headers.get('location')}")
        twins = [(f"{home}/index.html", "/index.html")]
        for page in list(self.pages.values())[1:4]:
            path = urlsplit(page.url).path
            if path != "/":
                other = path.rstrip("/") if path.endswith("/") else path + "/"
                twins.append((home + other, other))
        if not re.match(r"(localhost|127\.|\[|.*:\d+$)", first.netloc):
            host = first.netloc[4:] if first.netloc.startswith("www.") else "www." + first.netloc
            twins.append((f"{first.scheme}://{host}/", host))
            if first.scheme == "https":
                twins.append((f"http://{first.netloc}/", f"http://{first.netloc}"))
        else:
            self.skipped.append("http and www forms (local server)")
        for url, name in twins:
            chain, _, body = follow(url)
            status, final = chain[-1]
            if status == 200 and len(chain) == 1:
                page = Page(url, body)
                same = [c for c in page.canonical if c.rstrip("/") != url.rstrip("/")]
                self.add("CHECK" if same else "ERROR", "same-page-two-addresses",
                         "a second form of the address answers 200" + (", only the canonical separates them" if same else ""), name)
            elif len(chain) > 2:
                self.redirect(url, chain)
        if self.args.redirects:
            self.migration(home)

    def migration(self, home):
        with open(self.args.redirects, encoding="utf-8-sig", newline="") as file:
            rows = [(r[0].strip(), r[1].strip()) for r in csv.reader(file) if len(r) > 1 and "/" in r[0]]
        for old, new in rows:
            chain, _, _ = follow(urljoin(home, old))
            status, final = chain[-1]
            line = f"{old} > " + " > ".join(f"{s} {urlsplit(u).path}" for s, u in chain)
            if status != 200:
                self.add("ERROR", "move-broken", "an old address does not reach a page", line)
            elif key(final) != key(new):
                self.add("ERROR", "move-wrong-target", "an old address reaches a page that is not the planned one", f"{line} (planned {new})")
            elif len(chain) == 1:
                self.add("ERROR", "move-missing", "an old address still answers 200", line)
            elif chain[0][0] not in (301, 308):
                self.add("ERROR", "move-temporary", "the redirect is not permanent (301 or 308)", line)
            if key(new) == "/" and key(old) != "/":
                self.add("ERROR", "move-to-home", "an old page goes to the home page: use a page of the same subject, or 404/410", old)
        self.add("INFO", "moves", "old addresses tested", str(len(rows)))

    def read_sitemaps(self, urls, load):
        todo, seen = list(urls), set()
        while todo:
            url = todo.pop(0)
            if url in seen:
                continue
            seen.add(url)
            body = load(url)
            if not body:
                self.add("ERROR", "sitemap-missing", "the sitemap cannot be read", url)
                continue
            try:
                root = ET.fromstring(body)
            except ET.ParseError as error:
                self.add("ERROR", "sitemap-xml", "the sitemap is not valid XML", f"{url}: {error}")
                continue
            tag = lambda e: e.tag.rsplit("}", 1)[-1]
            rows = [e for e in root if tag(e) in ("url", "sitemap")]
            if len(rows) > 50000 or len(body) > 50 * 1024 * 1024:
                self.add("ERROR", "sitemap-size", "more than 50,000 addresses or 50 MB in one file", url)
            for row in rows:
                value = {tag(e): (e.text or "").strip() for e in row}
                if tag(row) == "sitemap":
                    todo.append(value.get("loc", ""))
                else:
                    links = [(e.get("hreflang"), e.get("href", "")) for e in row if tag(e) == "link" and e.get("hreflang")]
                    self.sitemap[value.get("loc", "")] = (value.get("lastmod"), links)

    # ------------------------------------------------------------ check

    def internal(self, url):
        host = lambda u: re.sub(r"^www\.", "", urlsplit(u).netloc)
        return url.startswith("http") and host(url) in {host(self.base), host(self.site)}

    def find_site(self):
        """The official address: the one that most canonicals use."""
        canon = Counter(urlsplit(c)[:2] for p in self.pages.values() for c in p.canonical if c.startswith("http"))
        self.site = (self.args.base or ("://".join(canon.most_common(1)[0][0]) if canon else self.base)).rstrip("/")

    def check(self):
        self.find_site()
        for name in [n for n, p in self.pages.items() if p.refresh and key(p.refresh) != n]:
            self.moved[name] = self.pages.pop(name).refresh
            self.add("INFO", "page-redirect", "pages that only redirect (meta refresh). A server redirect is stronger", name)
        incoming, titles, descriptions, texts = Counter(), defaultdict(list), defaultdict(list), defaultdict(list)
        listed = {key(u): u for u in self.sitemap}
        for name, page in self.pages.items():
            show = page.name if not page.name.endswith("/index.html") else page.name[:-10]
            path = urlsplit(page.canonical[0] if page.canonical and key(page.canonical[0]) == name else page.url).path
            if name == "/" and not page.canonical:
                path = "/"
            blocked = [b for b in SEARCH_BOTS[:2] if not self.robots.allowed(b, path)]
            page.indexable = not page.noindex and not blocked
            # Indexing
            if page.noindex:
                self.add("INFO", "noindex", "pages hidden from search. Confirm that this is wanted", show)
                if name in listed:
                    self.add("ERROR", "noindex-in-sitemap", "the page refuses indexing, but the sitemap announces it", show)
                if blocked:
                    self.add("ERROR", "noindex-blocked", "robots.txt blocks the page, thus noindex cannot be read", show)
            elif blocked:
                self.add("ERROR" if name in listed else "CHECK", "blocked", "robots.txt blocks the page for " + ", ".join(blocked), show)
            if not page.canonical:
                self.add("CHECK", "canonical-missing", "no canonical address", show) if page.indexable else None
            elif len(set(page.canonical)) > 1:
                self.add("ERROR", "canonical-multiple", "different canonicals on one page", show)
            else:
                target = page.canonical[0]
                if not target.startswith("http"):
                    self.add("CHECK", "canonical-relative", "the canonical is not a complete address", f"{show} = {target}")
                    target = urljoin(page.url, target)
                if self.internal(target) and self.exists(target) is False:
                    self.add("ERROR", "canonical-dead", "the canonical goes to a page that does not exist", f"{show} > {target}")
                elif key(target) != name:
                    self.add("INFO" if page.noindex else "ERROR", "canonical-other", "the canonical names another page: this page leaves the search results", f"{show} > {target}")
                elif urlsplit(target)[:2] != urlsplit(self.site)[:2]:
                    self.add("ERROR", "canonical-host", "the canonical uses another domain or protocol", f"{show} > {target}")
                elif name in listed and listed[name] != target:
                    self.add("ERROR", "address-forms", "the sitemap and the canonical use two forms of the address", f"{listed[name]} / {target}")
            if not page.indexable:
                self.links(page, show, incoming)
                continue
            # Content that the engine reads
            words = len(page.text.split())
            if words < 30 and page.scripts:
                self.add("ERROR", "needs-javascript", "almost no text in the served HTML", f"{show} ({words} words)")
            if page.size > 2 * 1024 * 1024:
                self.add("ERROR", "html-size", "Google reads the first 2 MB only", f"{show} ({page.size / 1048576:.1f} MB)")
            title = " ".join((page.title or "").split())
            titles[page.lang, title].append(show) if title else self.add("ERROR", "title-missing", "no title", show)
            if len(title) > 70:
                self.add("INFO", "title-long", "the title can be cut on screen. This is not an error", f"{show} ({len(title)})")
            about = (page.meta["description"] or [""])[0].strip()
            descriptions[page.lang, about].append(show) if about else self.add("CHECK", "description-missing", "no description", show)
            if words >= 30:
                texts[page.text].append(show)
            if page.h1 != 1:
                self.add("INFO", "h1", "the page does not have one h1", f"{show} ({page.h1})")
            self.languages(page, show)
            self.data(page, show)
            self.media(page, show)
            self.links(page, show, incoming)
            if self.sitemap and name not in listed:
                self.add("CHECK", "not-in-sitemap", "an indexable page is not in the sitemap", show)
        for group, code, what in ((titles, "title-same", "title"), (descriptions, "description-same", "description"), ({("", t): w for t, w in texts.items()}, "text-same", "text")):
            for value, where in group.items():
                if len(where) > 1:
                    self.add("ERROR" if code != "description-same" else "CHECK", code, f"several pages have the same {what}",
                             f"{', '.join(where[:3])}{'…' if len(where) > 3 else ''}" + ("" if what == "text" else f' "{value[1][:50]}"'))
        for name in listed:
            if incoming[name] == 0 and name in self.pages and name != "/" and len(self.pages) > 1:
                self.add("CHECK", "orphan", "no page links to it", self.pages[name].name)
        self.check_sitemap()
        self.check_hreflang()
        self.check_robots()

    def languages(self, page, show):
        if not page.lang:
            self.add("CHECK", "lang-missing", "no lang on <html>", show)
            return
        for text, lang in page.blocks:
            real = language(text, lang.lower()[:2])
            if real and lang and real != lang.lower()[:2] and lang.lower()[:2] in WORDS:
                self.add("CHECK", "wrong-language", "a text is not in the language of the page", f'{show} ({lang}): "{text[:60]}"')
                break

    def data(self, page, show):
        plain = re.sub(r"\W+", " ", page.text.lower())

        def visible(text):
            return re.sub(r"\W+", " ", re.sub(r"<[^>]+>", " ", str(text)).lower()).strip()[:80] in plain

        def nodes(value):
            if isinstance(value, dict):
                yield value
                value = list(value.values())
            if isinstance(value, list):
                for one in value:
                    yield from nodes(one)
        for raw in page.jsonld:
            try:
                tree = json.loads(raw)
            except ValueError as error:
                self.add("ERROR", "data-invalid", "structured data that cannot be read", f"{show}: {error}")
                continue
            for node in nodes(tree):
                kinds = node.get("@type", [])
                for kind in kinds if isinstance(kinds, list) else [kinds]:
                    if kind in ("HowTo", "FAQPage"):
                        self.add("INFO", "data-no-display", "valid type, but Google shows nothing special for it", f"{show}: {kind}")
                    if kind == "Question" and node.get("name") and not visible(node["name"]):
                        self.add("ERROR", "data-hidden", "structured data describes a text that the page does not show", f'{show}: "{str(node["name"])[:50]}"')
                    if kind == "AggregateRating":
                        value = str(node.get("ratingValue", ""))
                        count = str(node.get("reviewCount") or node.get("ratingCount") or "")
                        if value not in page.text and value.replace(".", ",") not in page.text or count not in re.sub(r"(?<=\d)[\s.,\u202f\u00a0](?=\d{3})", "", page.text):
                            self.add("ERROR", "data-rating-hidden", "a rating that the page does not show", f"{show}: {value} ({count})")
                        else:
                            self.add("CHECK", "data-rating", "prove that these reviews are real", f"{show}: {value} ({count})")
                    if kind == "Review":
                        body = node.get("reviewBody") or node.get("description")
                        if body and not visible(body):
                            self.add("ERROR", "data-hidden", "structured data describes a text that the page does not show", f'{show}: "{str(body)[:50]}"')

    def media(self, page, show):
        for image in page.images:
            source = image.get("src") or image.get("data-src") or ""
            if not source or source.startswith("data:"):
                continue
            if "alt" not in image:
                self.add("CHECK", "image-alt", "image without alt (alt=\"\" is correct for a decoration)", f"{show}: {source[:70]}")
            if self.internal(urljoin(page.base, source)) and self.exists(urljoin(page.base, source)) is False:
                self.add("ERROR", "image-dead", "the image does not exist", f"{show}: {source[:70]}")
            if not (image.get("width") and image.get("height")) and "aspect-ratio" not in image.get("style", ""):
                self.add("INFO", "image-size", "no width and height: the page can jump, unless the CSS fixes the size", f"{show}: {source[:70]}")
        for url in page.meta["og:image"][:1]:
            if not url.startswith("http"):
                self.add("ERROR", "share-image", "the share image needs a complete address", f"{show}: {url}")
            elif self.internal(url) and self.exists(url) is False:
                self.add("ERROR", "share-image", "the share image does not exist", f"{show}: {url}")

    def links(self, page, show, incoming):
        for href, _ in page.links:
            if re.match(r"(?i)(mailto|tel|sms|javascript|data|blob):", href) or href == "":
                continue
            url = urljoin(page.base, href)
            if not self.internal(url):
                continue
            name, anchor = key(url), unquote(urlsplit(url).fragment)
            if name != key(page.url):
                incoming[name] += 1
            if name in self.moved and name not in self.pages:
                self.add("CHECK", "link-redirect", "an internal link goes to a redirect", f"{show} > {href[:70]}")
            elif self.exists(url.split("#")[0]) is False:
                self.add("ERROR", "link-dead", "an internal link goes to a page that does not exist", f"{show} > {href[:70]}")
            elif anchor and name in self.pages and anchor not in self.pages[name].ids and not anchor.startswith((":~:", "/", "!")) and anchor != "top":
                self.add("CHECK", "anchor-dead", "the anchor is not in the target page", f"{show} > {href[:70]}")

    def check_sitemap(self):
        if not self.sitemap:
            self.add("CHECK", "no-sitemap", "no sitemap was found", self.base)
            return
        dates, now = Counter(), datetime.now(timezone.utc)
        for url, (date, _) in self.sitemap.items():
            if not self.internal(url):
                self.add("ERROR", "sitemap-host", "the sitemap announces another domain", url)
            elif self.exists(url) is False:
                self.add("ERROR", "sitemap-dead", "the sitemap announces a page that does not exist", url)
            elif key(url) in self.moved and key(url) not in self.pages:
                self.add("ERROR", "sitemap-redirect", "the sitemap announces a redirect", url)
            if not date:
                continue
            try:
                when = datetime.fromisoformat(re.sub(r"Z$", "+00:00", re.sub(r"\.\d+", "", date))) if len(date) > 7 else now
                if "T" in date and when.tzinfo is None:
                    self.add("ERROR", "lastmod-zone", "lastmod has a time but no time zone: Google rejects it", f"{url} {date}")
                elif when.replace(tzinfo=when.tzinfo or timezone.utc) > now.replace(hour=23, minute=59):
                    self.add("ERROR", "lastmod-future", "lastmod is in the future", f"{url} {date}")
            except ValueError:
                self.add("ERROR", "lastmod-invalid", "lastmod is not a W3C date", f"{url} {date}")
            dates[date[:10]] += 1
        if dates and sum(dates.values()) >= 5 and len(dates) == 1:
            self.add("CHECK", "lastmod-same", "all lastmod are equal: is it the build date? Compare with the history of the content",
                     f"{sum(dates.values())} pages, {next(iter(dates))}")

    def check_hreflang(self):
        sets, announced = {}, defaultdict(list)
        for url, (_, links) in self.sitemap.items():
            announced[key(url)] += links
        for name, page in self.pages.items():
            pairs = (list(page.alternates) if page.indexable else []) + announced[name]
            if pairs:
                sets[name] = pairs
        for name, pairs in sets.items():
            page = self.pages[name]
            targets = {}
            for code, url in dict.fromkeys(pairs):
                parts = code.lower().split("-")
                region = parts[-1] if len(parts) > 1 and len(parts[-1]) in (2, 3) else ""
                if code.lower() != "x-default" and (parts[0] not in LANGS or region in ("uk", "eu") or (len(parts) > 1 and not re.match(r"^([a-z]{4}|[a-z]{2}|\d{3})$", parts[1]))):
                    self.add("ERROR", "hreflang-code", "this language code has no effect (example of a correct code: en-GB)", f"{page.name}: {code}")
                if not url.startswith("http"):
                    self.add("ERROR", "hreflang-relative", "hreflang needs a complete address", f"{page.name}: {url}")
                    url = urljoin(page.url, url)
                if code.lower() in targets and key(targets[code.lower()]) != key(url):
                    self.add("ERROR", "hreflang-conflict", "two addresses for one language", f"{page.name}: {code}")
                targets[code.lower()] = url
                if self.internal(url) and self.exists(url) is False:
                    self.add("ERROR", "hreflang-dead", "hreflang goes to a page that does not exist", f"{page.name} > {url}")
                elif self.internal(url) and key(url) in self.pages and key(url) != name:
                    back = {key(u) for _, u in sets.get(key(url), [])}
                    if name not in back:
                        self.add("ERROR", "hreflang-no-return", "the other page does not link back: Google can ignore the pair", f"{page.name} > {urlsplit(url).path}")
            if name not in {key(u) for u in targets.values()}:
                self.add("ERROR", "hreflang-no-self", "the page does not name itself in its list", page.name)

    def check_robots(self):
        star = set(self.robots.groups.get("*", []))
        for bot in SEARCH_BOTS:
            if bot.lower() in self.robots.groups:
                lost = [r for a, r in star - set(self.robots.groups[bot.lower()]) if not a]
                if lost:
                    self.add("CHECK", "robots-group", "this bot obeys only its own group: the rules of * do not apply to it", f"{bot} ignores {', '.join(sorted(lost)[:3])}")
            if not self.robots.allowed(bot, "/"):
                self.add("ERROR" if bot in SEARCH_BOTS[:2] else "CHECK", "robots-search-bot", "robots.txt blocks a search bot. Confirm that this is wanted", bot)

    # ------------------------------------------------------------ report

    def report(self):
        order = {"ERROR": 0, "CHECK": 1, "INFO": 2}
        rows = sorted(self.found.items(), key=lambda r: (order[r[0][0]], -len(r[1]), r[0][1]))
        if self.args.json:
            print(json.dumps([dict(level=l, code=c, message=m, where=w) for (l, c, m), w in rows], ensure_ascii=False, indent=1))
        else:
            langs = Counter(p.lang or "?" for p in self.pages.values())
            hidden = sum(not p.indexable for p in self.pages.values())
            print(f"# {self.args.site} - official address {self.site}")
            print(f"# {len(self.pages)} pages, {hidden} hidden, {len(self.sitemap)} in the sitemap, languages: "
                  + ", ".join(f"{l} {n}" for l, n in langs.most_common(8)))
            for (level, code, message), where in rows:
                if self.args.only and code not in self.args.only.split(","):
                    continue
                shown = where if self.args.only else where[:3]
                print(f"{level} {code} x{len(where)}: {message}" + "".join(f"\n    {w[:180]}" for w in shown))
            for what in dict.fromkeys(self.skipped):
                print(f"NOT MEASURED: {what}")
            if not self.args.only:
                print("NOT MEASURED: real speed, search positions, indexing state (see references/measure.md)")
        return 1 if any(k[0] == "ERROR" for k in self.found) else 0


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("site", help="folder of the built site, or URL")
    parser.add_argument("--base", help="official address, if the pages do not give it")
    parser.add_argument("--max", type=int, default=200, help="most pages to read online (200)")
    parser.add_argument("--only", help="all the cases of these codes, separated by commas")
    parser.add_argument("--redirects", metavar="CSV", help="old,new addresses of a migration (needs a URL)")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    audit = Audit(args)
    if audit.online:
        audit.read_online()
    elif os.path.isdir(args.site):
        audit.read_folder()
    else:
        print(f"audit: {args.site} is not a folder or a URL", file=sys.stderr)
        return 2
    if not audit.pages:
        print("audit: no HTML page found. Build the site, or give the URL of a running server", file=sys.stderr)
        return 2
    audit.check()
    return audit.report()


if __name__ == "__main__":
    sys.exit(main())
