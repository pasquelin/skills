"""Tests of publish-seo/scripts/audit.py on a small site with planted defects and traps."""
import json
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

SCRIPT = str(Path(__file__).resolve().parent.parent / "skills" / "publish-seo" / "scripts" / "audit.py")
HOST = "https://example.com"
EN = "This is the text of the page and it is for the people that want to read it with care. " * 3
FR = "Ceci est le texte de la page et il est pour les gens qui veulent le lire avec soin dans le calme. " * 3


def page(path, lang="en", title=None, canonical=None, head="", body="", pair=None, text=None):
    canonical = HOST + path if canonical is None else canonical
    links = "".join(f'<link rel="alternate" hreflang="{c}" href="{HOST}{p}">' for c, p in (pair or {}).items())
    menu = "".join(f'<a href="{p}">{p}</a>' for p in ("/en/about", "/en/price", "/en/legal", "/en/short", "/en/faq", "/fr/about", "/en/twin", "/en/js",
                                                       "/en/mixed", "/en/bad-data", "/en/wrong-canonical", "/en/hidden", "/en/uk"))
    return (f'<!doctype html><html lang="{lang}"><head><title>{title or "Page " + path}</title><meta name="description" content="About {path}">'
            f'<link rel="canonical" href="{canonical}">{links}{head}</head><body><nav>{menu}</nav><h1>Title</h1>'
            f"<p>{(FR if lang == 'fr' else EN) if text is None else text} {path}</p>{body}</body></html>")


BOTH = {"en": "/en/about", "fr": "/fr/about"}
FAQ = '<script type="application/ld+json">{"@type":"FAQPage","mainEntity":[{"@type":"Question","name":"%s"}]}</script>'
SITE = {
    "/": page("/", canonical=HOST + "/"),
    # traps: no final slash, title of 68 characters, no x-default, decorative image, image filled later, valid FAQ, short page
    "/en/about": page("/en/about", pair=BOTH, title="A clear title with sixty-eight characters that says what the page has",
                      body='<img src="/a.png" alt="" width="1" height="1"><img id="zoom" alt="">'),
    "/fr/about": page("/fr/about", lang="fr", pair=BOTH),
    "/en/faq": page("/en/faq", head=FAQ % "How long is it?", body="<h2>How long is it?</h2>"),
    "/en/legal": page("/en/legal", head='<meta name="robots" content="noindex">'),
    "/en/short": page("/en/short", text="Open from 9 to 5."),
    # defects
    "/en/price": page("/en/price", title="Same title", pair={"en": "/en/price", "fr": "/fr/prix"}, body='<a href="/en/deleted">x</a><a href="/en/about#none">x</a>'),
    "/fr/prix": page("/fr/prix", lang="fr"),
    "/en/twin": page("/en/twin", title="Same title"),
    "/en/wrong-canonical": page("/en/wrong-canonical", canonical=HOST + "/en/about"),
    "/en/hidden": page("/en/hidden", head='<meta name="robots" content="noindex">'),
    "/en/js": '<html lang="en"><head><title>App</title><meta name="description" content="App"><link rel="canonical" href="%s/en/js"></head>'
              '<body><div id="root"></div><script src="/a.js"></script></body></html>' % HOST,
    "/en/mixed": page("/en/mixed", body=f"<p>{FR}</p>"),
    "/en/bad-data": page("/en/bad-data", head='<script type="application/ld+json">{"@type":"Product",}</script>' + FAQ % "A question that nobody can see here?"
                         + '<script type="application/ld+json">{"@type":"Product","aggregateRating":{"@type":"AggregateRating","ratingValue":"4.9","reviewCount":"812"}}</script>'
                         + '<meta property="og:image" content="https://example.com/none.png">'),
    "/en/uk": page("/en/uk", pair={"en-UK": "/en/uk"}),
    "/en/alone": page("/en/alone"),
}
ROBOTS = "User-agent: *\nDisallow: /private\n\nUser-agent: Googlebot\nAllow: /\n\nUser-agent: GPTBot\nDisallow: /\n"
SITEMAP = ('<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
           + "".join(f"<url><loc>{HOST}{p}</loc><lastmod>{'2026-01-02T10:00:00' if p == '/en/faq' else '2026-01-02'}</lastmod></url>"
                     for p in [*SITE, "/en/gone"] if p not in ("/en/legal", "/en/twin")) + "</urlset>")
EXPECTED = {
    "canonical-other": "/en/wrong-canonical", "noindex-in-sitemap": "/en/hidden", "hreflang-no-return": "/en/price", "hreflang-code": "en-UK",
    "lastmod-same": "2026-01-02", "lastmod-zone": "/en/faq", "data-invalid": "/en/bad-data", "data-hidden": "/en/bad-data",
    "data-rating-hidden": "/en/bad-data", "share-image": "/en/bad-data", "link-dead": "/en/deleted", "orphan": "/en/alone",
    "needs-javascript": "/en/js", "wrong-language": "/en/mixed", "title-same": "/en/twin", "robots-group": "Googlebot", "sitemap-dead": "/en/gone",
    "not-in-sitemap": "/en/twin", "anchor-dead": "#none",
}
ALLOWED = {"noindex", "title-long", "data-no-display", "image-size", "h1"}  # INFO only


class Server(BaseHTTPRequestHandler):
    moves = {"/old-1": "/old-2", "/old-2": "/old-3", "/old-3": "/en/about", "/old-home": "/", "/old-ok": "/en/price"}

    def do_GET(self):
        path = self.path.split("?")[0]
        if path in self.moves:
            self.send_response(301)
            self.send_header("Location", self.moves[path])
            self.end_headers()
            return
        body, kind, status = SITE.get(path), "text/html", 200
        if path == "/index.html":
            body = SITE["/"]
        elif path in ("/robots.txt", "/sitemap.xml"):
            body, kind = (ROBOTS, "text/plain") if path == "/robots.txt" else (SITEMAP, "application/xml")
        elif path in ("/a.png", "/a.js"):
            body = "x"
        elif body is None and not path.startswith("/en/no-such"):
            body, status = "not found", 404
        elif body is None:
            body = "Sorry"  # defect: 200 for an unknown address
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.end_headers()
        if self.command == "GET":
            self.wfile.write(body.encode())

    do_HEAD = do_GET

    def log_message(self, *_):
        pass


def audit(*args):
    done = subprocess.run([sys.executable, SCRIPT, *args, "--json"], capture_output=True, text=True, encoding="utf-8")
    assert not done.stderr, done.stderr
    return done.returncode, {r["code"]: r for r in json.loads(done.stdout)}


class Seo(unittest.TestCase):
    def check(self, found, extra=()):
        for code, where in EXPECTED.items():
            self.assertIn(code, found)
            self.assertIn(where, " ".join(found[code]["where"]), code)
        unexpected = {c: r["where"] for c, r in found.items() if c not in EXPECTED and c not in extra and not (c in ALLOWED and r["level"] == "INFO")}
        self.assertEqual(unexpected, {})
        for code in ("canonical-other", "wrong-language", "hreflang-no-self", "link-dead", "data-hidden", "needs-javascript", "noindex-in-sitemap"):
            self.assertLessEqual(len(found.get(code, {"where": []})["where"]), 1, f"false alert: {code}")

    def test_folder(self):
        with tempfile.TemporaryDirectory(prefix="site été ") as top:
            for path, html in SITE.items():
                file = Path(top) / ("index.html" if path == "/" else path[1:] + ".html")
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text(html, encoding="utf-8")
            for name, text in (("robots.txt", ROBOTS), ("sitemap.xml", SITEMAP), ("a.png", "x"), ("a.js", "x")):
                (Path(top) / name).write_text(text, encoding="utf-8")
            code, found = audit(top)
            self.assertEqual(code, 1)
            self.check(found)

    def test_online_and_migration(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), Server)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            with tempfile.TemporaryDirectory() as top:
                moves = Path(top) / "moves.csv"
                moves.write_text("old,new\n/old-1,/en/about\n/old-home,/\n/old-ok,/en/price\n/old-lost,/en/price\n", encoding="utf-8")
                _, found = audit(f"http://127.0.0.1:{server.server_port}/", "--redirects", str(moves))
        finally:
            server.shutdown()
            server.server_close()
        self.check(found, {"unknown-page-200", "same-page-two-addresses", "move-broken", "move-to-home", "moves"})
        self.assertEqual(found["unknown-page-200"]["where"], ["/en/"])
        self.assertIn("/index.html", found["same-page-two-addresses"]["where"])
        self.assertEqual(found["move-to-home"]["where"], ["/old-home"])
        self.assertIn("/old-lost", found["move-broken"]["where"][0])
        self.assertEqual(found["moves"]["where"], ["4"])

    def test_nothing_to_read(self):
        with tempfile.TemporaryDirectory() as top:
            self.assertEqual(subprocess.run([sys.executable, SCRIPT, top], capture_output=True).returncode, 2)


if __name__ == "__main__":
    unittest.main()
