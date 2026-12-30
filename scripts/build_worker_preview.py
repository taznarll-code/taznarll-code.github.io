"""Build a non-commercial, non-indexable Worker Static Assets package offline."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import tempfile
from urllib.parse import urlsplit
from build_portal_preview import generate as generate_pages, PAGES, ASSETS, Links

ROOT = Path(__file__).resolve().parents[1]
NAME = "mci-portal-preview"
CSP = ("default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; "
       "font-src 'self'; connect-src 'none'; object-src 'none'; base-uri 'none'; "
       "frame-ancestors 'none'; form-action 'none'")
LOCAL_HTML = re.compile(r'href="(/(?!/)[^"#?]+)\.html(?=[#?"])')
EXCLUDED = ("/ads.txt", "/sitemap.xml", "/.env", "/.git/config", "/docs/",
            "/scripts/", "/mi-cocina-inteligente/", "/_headers", "/ruta-inexistente/")
CONFIG = '''import { defineConfig } from "cf/config";

export default defineConfig({
  worker: {
    name: "mci-portal-preview",
    compatibilityDate: "2026-12-30",
    assets: {
      htmlHandling: "auto-trailing-slash",
      notFoundHandling: "404-page",
    },
  },
});
'''

def route(path):
    if path == "index.html":
        return "/"
    if path.endswith("/index.html"):
        return "/" + path[:-len("index.html")]
    return "/" + (path[:-5] if path.endswith(".html") else path)

def contract():
    ok = {route(p): p for p in PAGES + ASSETS + ("robots.txt",)}
    aliases = {"/" + p: route(p) for p in PAGES}
    aliases.update({r.rstrip("/"): r for r in ok if r != "/" and r.endswith("/")})
    return {"worker": NAME, "success": ok, "redirects": aliases,
            "not_found": list(EXCLUDED), "headers_required": {
                "X-Robots-Tag": "noindex, nofollow",
                "Cache-Control": "no-store",
                "Content-Security-Policy": CSP,
                "X-Content-Type-Options": "nosniff",
                "X-Frame-Options": "DENY",
                "Referrer-Policy": "no-referrer",
                "Permissions-Policy": "camera=(), microphone=(), geolocation=()"}}

def build(root, out):
    root, out = root.resolve(), out.absolute()
    if out.exists() or out.is_symlink() or out.resolve().is_relative_to(root):
        raise ValueError("Choose a new output directory outside source.")
    for p in PAGES + ASSETS:
        relative = Path(p)
        if any((root / parent).is_symlink() for parent in (relative, *relative.parents)):
            raise ValueError("Symlink in allowlisted source: " + p)
    routes = contract()
    with tempfile.TemporaryDirectory() as work:
        staging = Path(work) / "assets"
        generate_pages(root, staging)
        for p in PAGES:
            file = staging / p
            html = LOCAL_HTML.sub(lambda m: 'href="' + route(m.group(1).lstrip("/") + ".html"), file.read_text())
            if p == "privacidad.html":
                html = html.replace("Cloudflare Pages", "Cloudflare Workers")
            parser = Links()
            parser.feed(html)
            for _, _, value in parser.links:
                target = urlsplit(value)
                if not target.scheme and not target.netloc and target.path:
                    if target.path not in routes["success"]:
                        raise ValueError("Unresolved Worker route: " + value)
            file.write_text(html, encoding="utf-8")
        headers = staging / "_headers"
        headers.write_text(headers.read_text() + "  Content-Security-Policy: " + CSP + "\n")
        expected = set(PAGES + ASSETS + ("404.html", "_headers", "robots.txt"))
        actual = {p.relative_to(staging).as_posix() for p in staging.rglob("*") if p.is_file()}
        if actual != expected:
            raise ValueError("Unexpected asset manifest.")
        routes["sha256"] = {p: hashlib.sha256((staging / p).read_bytes()).hexdigest() for p in sorted(actual)}
        out.mkdir(parents=True, exist_ok=False)
        shutil.copytree(staging, out / "assets")
        (out / "routes.json").write_text(json.dumps(routes, indent=2, sort_keys=True) + "\n")
        # Intentionally not an active deployment configuration.
        (out / "cloudflare.config.ts.example").write_text(CONFIG)
    return len(expected)

if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--output", type=Path, required=True)
    print(f"Built {build(ROOT, cli.parse_args().output)} allowlisted assets; no deployment.")
