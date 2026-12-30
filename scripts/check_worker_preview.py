"""Verify the offline package and route contract; NOT the Cloudflare runtime."""
import hashlib
import json
from pathlib import Path
import shutil
import tempfile
from build_worker_preview import build, route, ROOT, CSP
from build_portal_preview import PAGES, ASSETS

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def rejects(source, output):
    try:
        build(source, output)
    except ValueError:
        return
    raise AssertionError("Unsafe build did not fail")

with tempfile.TemporaryDirectory() as tmp:
    temp = Path(tmp)
    source = temp / "source"
    for path in PAGES + ASSETS:
        dest = source / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / path, dest)
    for path in ("ads.txt", "sitemap.xml", ".env", "docs/private.txt", "scripts/private.py"):
        dest = source / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text("EXCLUDED")
    original = {p: digest(source / p) for p in PAGES + ASSETS}
    output = temp / "package"
    assert build(source, output) == 26
    contract = json.loads((output / "routes.json").read_text())
    assets = output / "assets"
    actual = {p.relative_to(assets).as_posix() for p in assets.rglob("*") if p.is_file()}
    assert actual == set(PAGES + ASSETS + ("404.html", "robots.txt", "_headers"))
    assert set(contract["success"].values()) == set(PAGES + ASSETS + ("robots.txt",))
    assert len(contract["success"]) == 24
    assert len(contract["redirects"]) == 23
    for alias, target in contract["redirects"].items():
        assert alias != target and target in contract["success"] and alias not in contract["success"]
    assert len(contract["not_found"]) == 9
    for p in contract["not_found"]:
        assert p not in contract["success"] and p not in contract["redirects"]
    for p, sha in contract["sha256"].items():
        assert digest(assets / p) == sha
    assert set(contract["sha256"]) == actual
    headers = (assets / "_headers").read_text()
    for name, value in contract["headers_required"].items():
        assert f"  {name}: {value}\n" in headers
    assert CSP in headers
    for path in PAGES:
        html = (assets / path).read_text()
        assert 'name="robots" content="noindex,nofollow"' in html
        assert 'ca-pub-' not in html and 'googlesyndication.com' not in html
        assert 'href="/mi-cocina-inteligente/' not in html
        assert 'href="https://taznarll-code.github.io/mi-cocina-inteligente/"' in html
    assert "Cloudflare Workers" in (assets / "privacidad.html").read_text()
    assert "Cloudflare Pages" not in (assets / "privacidad.html").read_text()
    assert 'href="/recetas/tumbet"' in (assets / "recetas/index.html").read_text()
    assert 'noindex,nofollow' in (assets / "404.html").read_text()
    assert {p: digest(source / p) for p in PAGES + ASSETS} == original
    from check_worker_http import verify, origin_only
    origin = "https://mci-portal-preview.example.workers.dev"
    required = contract["headers_required"]
    def fake_fetch(url):
        path = url[len(origin):]
        if path in contract["success"]:
            return 200, required, (assets / contract["success"][path]).read_bytes()
        if path in contract["redirects"]:
            return 308, {"Location": contract["redirects"][path]}, b""
        return 404, required, (assets / "404.html").read_bytes()
    assert verify(origin, contract, fake_fetch) == []
    def wrong_fetch(url):
        status, headers, body = fake_fetch(url)
        return status, {**headers, "Set-Cookie": "bad=1"}, body
    assert len(verify(origin, contract, wrong_fetch)) == 33
    for invalid in ("https://taznarll-code.github.io", origin + "/x", origin + "?a=1"):
        try:
            origin_only(invalid)
        except ValueError:
            pass
        else:
            raise AssertionError("Unsafe verification origin")
    assert not (output / "cloudflare.config.ts").exists()
    rejects(source, output)
    rejects(source, source / "inside")
    (source / "portal.css").unlink()
    (source / "portal.css").symlink_to(ROOT / "portal.css")
    rejects(source, temp / "symlink")
    (source / "portal.css").unlink()
    shutil.copyfile(ROOT / "portal.css", source / "portal.css")
    (source / "index.html").write_text('<html><head></head><body><a href="/missing.html">bad</a></body></html>')
    rejects(source, temp / "broken")
    assert not (temp / "broken").exists()
print("OK: 26 asset files hashed; contract: 24 success routes, 23 aliases, 9 exclusions, 8 headers; 4 negative builds.")
print("Offline only: actual redirects, status, CSP and browser interaction remain unverified.")
