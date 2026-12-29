"""Repeatable HTTP smoke tests. Default: local preview only; --live: read-only baseline."""
import argparse
import functools
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import tempfile
import threading
from urllib.error import HTTPError, URLError
from urllib.request import urlopen, Request
from build_portal_preview import generate, PAGES, ASSETS, ORIGIN

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ("/", "/mi-cocina-inteligente/", "/guias/", "/ads.txt",
            "/robots.txt", "/sitemap.xml", "/recetas/", "/herramientas/", "/privacidad.html")

class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass

def fetch(origin, path):
    try:
        response = urlopen(Request(origin + path, headers={"User-Agent": "MCI-Portal-Check/1.0"}), timeout=15)
    except HTTPError as exc:
        response = exc
    with response:
        return response.status, response.geturl(), response.headers, response.read(4_000_000)

def route(path):
    if path == "index.html":
        return "/"
    return "/" + (path[:-len("index.html")] if path.endswith("/index.html") else path)

def local():
    with tempfile.TemporaryDirectory() as tmp:
        output = Path(tmp) / "preview"
        generate(ROOT, output)
        server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(QuietHandler, directory=str(output)))
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        origin = f"http://127.0.0.1:{server.server_port}"
        try:
            for path in PAGES + ASSETS + ("robots.txt",):
                relative = route(path)
                status, final, headers, body = fetch(origin, relative)
                assert status == 200 and final == origin + relative, relative
                assert body == (output / path).read_bytes(), relative
                if path in PAGES:
                    assert headers.get_content_type() == "text/html", relative
                    assert b'name="robots" content="noindex,nofollow"' in body, relative
                    assert b"ca-pub-" not in body and b"googlesyndication.com" not in body, relative
            excluded = ("/ads.txt", "/sitemap.xml", "/.env", "/docs/", "/scripts/",
                        "/.git/config", "/mi-cocina-inteligente/", "/ruta-inexistente/")
            for path in excluded:
                assert fetch(origin, path)[0] == 404, path
            print(f"OK: {len(PAGES)+len(ASSETS)+1} successful HTTP routes and {len(excluded)} expected 404s; source bytes verified.")
            print("Local simple HTTP server: no proof of Cloudflare headers, custom 404, browser rendering or production.")
        finally:
            server.shutdown()
            server.server_close()
            thread.join()

def live():
    from concurrent.futures import ThreadPoolExecutor
    def inspect(path):
        try:
            status, final, headers, _ = fetch(ORIGIN, path)
            return {"path": path, "status": status, "final_url": final,
                    "content_type": headers.get_content_type(),
                    "x_robots_tag": headers.get("X-Robots-Tag"),
                    "set_cookie_present": "Set-Cookie" in headers}
        except (URLError, TimeoutError, OSError) as exc:
            return {"path": path, "error": type(exc).__name__}
    with ThreadPoolExecutor(max_workers=3) as pool:
        rows = list(pool.map(inspect, BASELINE))
    print(json.dumps(rows, indent=2, ensure_ascii=False))
    return 2 if any(row.get("status") != 200 for row in rows) else 0

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="GET nine fixed public routes; no mutations.")
    args = parser.parse_args()
    if args.live:
        raise SystemExit(live())
    local()
