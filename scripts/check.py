"""Checks for the Ninayra site. Run: python3 scripts/check.py

Fails (exit 1) on broken internal links or anchors, missing page basics, or any
OUTSTANDING marker left in a page. Outstanding markers are how unfinished items
are tracked, so a non-zero exit means "not ready to publish", not "broken".
"""
import os, re, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES = ["index.html", "privacy/index.html"]


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.ids, self.h1, self.tags = [], set(), 0, []
        self.title = self.lang = self.desc = None
        self._in_title = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tags.append(tag)
        if "id" in a:
            self.ids.add(a["id"])
        if tag == "html":
            self.lang = a.get("lang")
        if tag == "h1":
            self.h1 += 1
        if tag == "title":
            self._in_title = True
        if tag == "meta" and a.get("name") == "description":
            self.desc = a.get("content")
        for k in ("href", "src"):
            if k in a and tag != "link" or (tag == "link" and k == "href" and a.get("rel") in ("stylesheet", "icon", "preload")):
                if a.get(k):
                    self.links.append(a[k])

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_title:
            self.title = (self.title or "") + data


def resolve(href, page):
    path, _, frag = href.partition("#")
    if not path:
        target = page
    elif path.startswith("/"):
        target = path.lstrip("/")
        if target == "" or target.endswith("/"):
            target += "index.html"
    else:
        target = os.path.normpath(os.path.join(os.path.dirname(page), path))
    return target, frag


errors, outstanding, parsed = [], [], {}
for p in PAGES:
    text = open(os.path.join(ROOT, p), encoding="utf-8").read()
    pg = Page()
    pg.feed(text)
    parsed[p] = pg
    for m in re.finditer(r"<!--\s*OUTSTANDING:(.*?)-->", text, re.S):
        outstanding.append(f"{p}: {' '.join(m.group(1).split())}")
    if pg.lang != "en-GB":
        errors.append(f"{p}: html lang should be en-GB")
    if not (pg.title or "").strip():
        errors.append(f"{p}: no <title>")
    if not pg.desc:
        errors.append(f"{p}: no meta description")
    if pg.h1 != 1:
        errors.append(f"{p}: {pg.h1} <h1> elements, expected 1")
    if "main" not in pg.tags:
        errors.append(f"{p}: no <main>")

for p, pg in parsed.items():
    for href in pg.links:
        if re.match(r"^(https?:|mailto:|tel:)", href):
            continue
        target, frag = resolve(href, p)
        if not os.path.exists(os.path.join(ROOT, target)):
            errors.append(f"{p}: link {href} -> missing file {target}")
        elif frag and target in parsed and frag not in parsed[target].ids:
            errors.append(f"{p}: link {href} -> no id '{frag}' in {target}")

for e in errors:
    print("ERROR", e)
for o in outstanding:
    print("OUTSTANDING", o)
if errors:
    sys.exit(1)
if outstanding:
    print(f"\n{len(outstanding)} outstanding item(s): not ready to publish.")
    sys.exit(1)
print("All checks passed.")
