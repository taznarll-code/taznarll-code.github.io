"""Offline regression checks for the isolated preview."""
import tempfile
from pathlib import Path
from build_portal_preview import generate, PAGES, ASSETS, APP, ORIGIN
import shutil
import hashlib

root = Path(__file__).resolve().parents[1]
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

with tempfile.TemporaryDirectory() as tmp:
    temp = Path(tmp)
    fixture = temp / "source"
    for path in PAGES + ASSETS:
        dest = fixture / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(root / path, dest)
    for path in (".env", "ads.txt", "sitemap.xml", "docs/private.txt", "recetas/unreviewed.html", "scripts/private.py"):
        dest = fixture / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text("EXCLUDED")
    original = {p: digest(fixture / p) for p in PAGES + ASSETS}
    output = temp / "dist"
    assert generate(fixture, output) == 26
    actual = {p.relative_to(output).as_posix() for p in output.rglob("*") if p.is_file()}
    assert actual == set(PAGES + ASSETS + ("404.html", "_headers", "robots.txt"))
    assert "X-Robots-Tag: noindex, nofollow" in (output / "_headers").read_text()
    assert "Disallow: /" not in (output / "robots.txt").read_text()
    for path in PAGES:
        html = (output / path).read_text()
        assert 'name="robots" content="noindex,nofollow"' in html
        assert 'google-adsense-account' not in html and 'ca-pub-' not in html
        assert 'href="/mi-cocina-inteligente/' not in html
        assert APP in html
        assert f'rel="canonical" href="{ORIGIN}/' in html
    assert "Cloudflare Pages" in (output / "privacidad.html").read_text()
    assert {p: digest(fixture / p) for p in PAGES + ASSETS} == original
    try:
        generate(fixture, output)
    except ValueError:
        pass
    else:
        raise AssertionError("Overwriting preview must fail")
    (fixture / "index.html").write_text('<html><head></head><body><a href="/missing/">broken</a></body></html>')
    try:
        generate(fixture, temp / "broken")
    except ValueError:
        pass
    else:
        raise AssertionError("Broken link must fail")
    assert not (temp / "broken").exists()
print("OK: 20 pages, 3 assets, 3 control files; exclusions, app links, noindex, unchanged sources and failure checks.")
