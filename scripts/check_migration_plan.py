"""Rehearse canonical and sitemap migration without generating deployable files."""
import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET
from build_portal_preview import PAGES, ORIGIN, APP
from build_worker_preview import route

ROOT = Path(__file__).resolve().parents[1]
TEST_ORIGIN = "https://portal.example"
NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}

class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.canonicals, self.links, self.structured = [], [], []
        self.buffer = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "link" and "canonical" in a.get("rel", "").split():
            self.canonicals.append(a.get("href"))
        if tag == "a" and a.get("href"):
            self.links.append(a["href"])
        if tag == "script" and a.get("type") == "application/ld+json":
            self.buffer = []

    def handle_data(self, data):
        if self.buffer is not None:
            self.buffer.append(data)

    def handle_endtag(self, tag):
        if tag == "script" and self.buffer is not None:
            self.structured.append(json.loads("".join(self.buffer)))
            self.buffer = None

def old_route(path):
    if path == "index.html":
        return "/"
    if path.endswith("/index.html"):
        return "/" + path[:-len("index.html")]
    return "/" + path

def verify_origin(origin):
    # A reserved testing hostname only; never produce a live migration plan by accident.
    if not re.fullmatch(r"https://(?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.)+example", origin):
        raise ValueError("Use a reserved HTTPS .example hostname; no real domain.")
    return origin

def plan(root, origin=TEST_ORIGIN):
    origin = verify_origin(origin)
    mapping = {ORIGIN + old_route(path): origin + route(path) for path in PAGES}
    if len(mapping) != len(PAGES) or len(set(mapping.values())) != len(PAGES):
        raise ValueError("Duplicate migration route")
    sitemap = [x.text for x in ET.parse(root / "sitemap.xml").findall("s:url/s:loc", NS)]
    if len(sitemap) != len(mapping) or set(sitemap) != set(mapping):
        raise ValueError("Source sitemap and canonical route mapping differ")
    breadcrumbs, app_links = 0, 0
    for path in PAGES:
        parser = Page()
        parser.feed((root / path).read_text(encoding="utf-8"))
        old = ORIGIN + old_route(path)
        if parser.canonicals != [old]:
            raise ValueError("Unexpected canonical: " + path)
        for link in parser.links:
            target = urlsplit(link)
            if link == "/mi-cocina-inteligente/" or link == APP:
                app_links += 1
            elif target.path.startswith("/mi-cocina-inteligente"):
                raise ValueError("Unexpected link under application scope: " + path)
        for struct in parser.structured:
            if struct.get("@type") != "BreadcrumbList":
                raise ValueError("Unsupported structured data: " + path)
            items = struct.get("itemListElement", [])
            if not items or items[-1].get("item") != old:
                raise ValueError("Breadcrumb does not end at page: " + path)
            for i, item in enumerate(items, 1):
                if item.get("position") != i or item.get("item") not in mapping:
                    raise ValueError("Unknown breadcrumb destination: " + path)
                breadcrumbs += 1
    if not app_links or APP in mapping:
        raise ValueError("Application scope is missing or incorrectly included")
    return {"mode": "offline-only", "origin": origin, "canonical_mappings": mapping,
            "sitemap_urls": [mapping[x] for x in sitemap], "breadcrumb_items": breadcrumbs,
            "app_links_preserved": app_links, "app_origin_unchanged": APP,
            "redirects_applied": False, "deployable_files_created": False}

def self_test():
    from tempfile import TemporaryDirectory
    import shutil
    def reject(f):
        try:
            f()
        except ValueError:
            return
        raise AssertionError("Invalid input accepted")
    p = plan(ROOT)
    assert len(p["canonical_mappings"]) == 20
    assert len(p["sitemap_urls"]) == 20 and p["breadcrumb_items"] > 0
    assert p["app_links_preserved"] > 0
    assert all(x.startswith(TEST_ORIGIN + "/") for x in p["sitemap_urls"])
    for value in ("http://portal.example", "https://portal.example/", "https://portal.example@other.example", ORIGIN):
        reject(lambda: plan(ROOT, value))
    with TemporaryDirectory() as tmp:
        dest = Path(tmp)
        for f in (*PAGES, "sitemap.xml"):
            (dest/f).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT/f, dest/f)
        assert plan(dest) == p
        for f, old, new in (
            ("index.html", 'rel="canonical"', 'rel="alternate"'),
            ("sitemap.xml", "</urlset>", "<url><loc>"+ORIGIN+"/</loc></url></urlset>"),
            ("recetas/tumbet.html", ORIGIN+"/recetas/tumbet.html\"}]", ORIGIN+"/unknown\"}]"),
            ("index.html", 'href="/mi-cocina-inteligente/"', 'href="/mi-cocina-inteligente/otro/"'),
        ):
            original = (dest/f).read_text()
            assert old in original, f
            (dest/f).write_text(original.replace(old, new, 1))
            reject(lambda: plan(dest))
            (dest/f).write_text(original)
    print("8 negative cases rejected; source snapshot reproduced.")

if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--origin", default=TEST_ORIGIN)
    cli.add_argument("--self-test", action="store_true")
    args = cli.parse_args()
    if args.self_test:
        self_test()
    print(json.dumps(plan(ROOT, args.origin), indent=2, ensure_ascii=False))
