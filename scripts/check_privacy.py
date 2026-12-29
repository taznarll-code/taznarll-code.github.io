"""Static privacy regression checks for public portal only. Not a legal or network audit."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import re
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
HOST = "https://taznarll-code.github.io"
ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
urls = [e.text for e in ET.parse(ROOT / "sitemap.xml").findall("s:url/s:loc", ns)]
errors, scripts, publishers = [], set(), []
def require(ok, message):
    if not ok: errors.append(message)
class Review(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.path = path
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        where = str(self.path.relative_to(ROOT))
        require(not any(k.startswith("on") for k in a), where + ": inline event handler")
        require(tag not in ("iframe", "embed", "object"), where + ": embedded content")
        require(not (tag == "meta" and a.get("http-equiv", "").lower() == "refresh"), where + ": redirect")
        if tag == "meta" and a.get("name") == "google-adsense-account":
            publishers.append(a.get("content", ""))
        if tag == "script":
            src = a.get("src")
            if src:
                require(src in ("/recetas/recetario.js", "/herramientas/calculadoras.js"), where + ": unexpected script")
                scripts.add(src)
            else:
                require(a.get("type") == "application/ld+json", where + ": inline executable script")
        if tag == "form": require(not a.get("action") and a.get("method", "get").lower() == "get", where + ": form endpoint")
        if tag in ("input", "select", "textarea", "button"): require("name" not in a, where + ": named input can submit data")
        for key in ("src", "srcset", "poster", "ping"):
            if key not in a: continue
            require(key == "src" and a[key].startswith("/") and not a[key].startswith("//"), where + ": unexpected external or compound resource")
        if tag == "link" and a.get("rel") != "canonical":
            require(a.get("rel") == "stylesheet" and a.get("href") == "/portal.css", where + ": unexpected linked resource")
for url in urls:
    require(url.startswith(HOST + "/"), "unexpected sitemap host")
    p = urlsplit(url).path
    path = ROOT / (p.lstrip("/") + ("index.html" if p.endswith("/") else ""))
    parser = Review(path)
    parser.feed(path.read_text(encoding="utf-8"))
require(len(publishers) == 1 and re.fullmatch(r"ca-pub-\d{16}", publishers[0]), "invalid publisher verification")
if len(publishers) == 1:
    require(any(line.strip().startswith("google.com, " + publishers[0][3:] + ", DIRECT,") for line in (ROOT / "ads.txt").read_text().splitlines()), "ads.txt publisher mismatch")
for src in scripts:
    content = (ROOT / src.lstrip("/")).read_text()
    require(not re.search(r"\b(fetch|XMLHttpRequest|sendBeacon|WebSocket|EventSource|localStorage|sessionStorage|indexedDB|document\.cookie|innerHTML|eval|importScripts)\b", content), src + ": possible network, storage or injection API")
css = (ROOT / "portal.css").read_text()
require(not re.search(r"@import|url\s*\(", css, re.I), "CSS external resource review needed")
if errors: raise SystemExit("\n".join(errors))
print(f"OK: {len(urls)} pages; {len(scripts)} local scripts; publisher meta matches ads.txt; no reviewed network/storage or external asset markers.")
