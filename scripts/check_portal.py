"""Read-only checks for public portal. Run: python3 scripts/check_portal.py"""
import json
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
HOST = "https://taznarll-code.github.io"
APP = "/mi-cocina-inteligente/"
class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids, self.labels, self.links, self.canonicals = [], [], [], []
        self.schemas, self._ld = [], False
        self.h1 = self.titles = self.descriptions = 0
        self.feed(path.read_text(encoding="utf-8"))
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "script" and a.get("type") == "application/ld+json": self._ld = True
        if "id" in a: self.ids.append(a["id"])
        if tag == "h1": self.h1 += 1
        if tag == "title": self.titles += 1
        if tag == "meta" and a.get("name") == "description" and a.get("content"): self.descriptions += 1
        if tag == "label" and "for" in a: self.labels.append(a["for"])
        if tag == "link" and a.get("rel") == "canonical": self.canonicals.append(a.get("href"))
        if tag in ("a", "link", "script", "img"):
            v = a.get("href") or a.get("src")
            if v: self.links.append(v)
    def handle_data(self, data):
        if self._ld: self.schemas.append(json.loads(data))
    def handle_endtag(self, tag):
        if tag == 'script': self._ld = False
def url_for(p):
    rel = p.relative_to(ROOT).as_posix()
    return "/" + (rel[:-10] if rel.endswith("index.html") else rel)
files = [ROOT / n for n in ("index.html", "como-funciona.html", "quienes-somos.html", "contacto.html", "privacidad.html")]
for area in ("recetas", "guias", "herramientas"):
    files.extend(sorted((ROOT / area).glob("*.html")))
pages = {url_for(p): Page(p) for p in files}
errors = []
def check(ok, detail):
    if not ok: errors.append(detail)
for url, p in pages.items():
    check(p.h1 == p.titles == p.descriptions == 1, f"{url}: title, H1 or description count")
    check(p.canonicals == [HOST + url], f"{url}: canonical")
    check(not [k for k,v in Counter(p.ids).items() if v > 1], f"{url}: repeated IDs")
    check(all(k in p.ids for k in p.labels), f"{url}: label target missing")
    if url.startswith(("/recetas/", "/guias/")) and not url.endswith("/"):
        crumbs = [s for s in p.schemas if s.get("@type") == "BreadcrumbList"]
        check(len(crumbs) == 1, f"{url}: breadcrumb schema missing")
        if len(crumbs) == 1:
            items = crumbs[0].get("itemListElement", [])
            check([i.get("position") for i in items] == [1,2,3], f"{url}: breadcrumb positions")
            check([i.get("item") for i in items] == [HOST + "/", HOST + url.rsplit("/", 1)[0] + "/", HOST + url], f"{url}: breadcrumb targets")
    for href in p.links:
        u = urlsplit(href)
        if u.scheme or u.netloc: continue
        target = u.path or url
        if target == APP: continue # separate application, not checked here
        check(target.startswith("/") and not target.startswith("//"), f"{url}: unexpected relative link {href}")
        if target in pages:
            check(not u.fragment or u.fragment in pages[target].ids, f"{url}: invalid fragment {href}")
        else:
            check((ROOT / target.lstrip("/")).is_file(), f"{url}: missing local link {href}")
ns = {"s":"http://www.sitemaps.org/schemas/sitemap/0.9"}
locs = [x.text for x in ET.parse(ROOT / "sitemap.xml").findall("s:url/s:loc", ns)]
check(len(locs) == len(set(locs)) and set(locs) == {HOST + p for p in pages}, "sitemap mismatch")
for url in pages:
    if url.startswith("/recetas/") and url != "/recetas/":
        check(url in pages["/recetas/"].links, f"recipe absent from index: {url}")
    if url.startswith("/guias/") and url != "/guias/":
        check(url in pages["/guias/"].links, f"guide absent from index: {url}")
if errors:
    raise SystemExit("\n".join(errors))
print(f"OK: {len(pages)} pages; {len(locs)} unique sitemap URLs; links, metadata, anchors and labels checked.")
