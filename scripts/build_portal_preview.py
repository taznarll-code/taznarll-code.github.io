"""Generate an isolated, non-indexable Cloudflare Pages candidate. Never deploys."""
import argparse
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import urlsplit

ORIGIN = "https://taznarll-code.github.io"
APP = ORIGIN + "/mi-cocina-inteligente/"
PAGES = (
    "index.html", "como-funciona.html", "contacto.html", "privacidad.html",
    "quienes-somos.html", "guias/index.html", "guias/comparar-precios.html",
    "guias/coste-real-receta.html", "guias/despensa.html", "guias/menu-semanal.html",
    "guias/tickets.html", "guias/tres-cenas.html", "herramientas/index.html",
    "recetas/index.html", "recetas/garbanzos-salteados.html",
    "recetas/lentejas-verduras.html", "recetas/pasta-tomate-calabacin.html",
    "recetas/patatas-pimiento-cebolla.html", "recetas/trempo.html", "recetas/tumbet.html",
)
ASSETS = ("portal.css", "herramientas/calculadoras.js", "recetas/recetario.js")
HEADERS = """/*
  X-Robots-Tag: noindex, nofollow
  X-Content-Type-Options: nosniff
  X-Frame-Options: DENY
  Referrer-Policy: no-referrer
  Permissions-Policy: camera=(), microphone=(), geolocation=()
  Cache-Control: no-store
"""
NOT_FOUND = """<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>Página no encontrada</title>
<link rel="stylesheet" href="/portal.css"></head><body><main>
<h1>Página no encontrada</h1><p>Esta ruta no existe en la copia de prueba.</p>
<a href="/">Volver al inicio</a></main></body></html>
"""

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
    def handle_starttag(self, tag, attrs):
        self.links.extend((tag, key, value) for key, value in attrs if key in ("href", "src") and value)

def generate(root, out):
    if out.exists():
        raise ValueError("El destino debe ser nuevo; no se sobrescriben archivos.")
    if any((root / p).is_symlink() or not (root / p).is_file() for p in PAGES + ASSETS):
        raise ValueError("Falta un archivo permitido o es un enlace simbólico.")
    contents = {}
    for path in PAGES:
        source = (root / path).read_text(encoding="utf-8")
        source = re.sub(r'<meta\s+name="google-adsense-account"[^>]*>\s*', "", source, flags=re.I)
        source = source.replace("</head>", '<meta name="robots" content="noindex,nofollow"></head>')
        source = source.replace('href="/mi-cocina-inteligente/"', f'href="{APP}"')
        if path == "privacidad.html":
            source = source.replace(
                'El portal se aloja en GitHub Pages.',
                'El portal público original se aloja en GitHub Pages. Esta copia de ensayo, si se publica en Cloudflare Pages, usará ese proveedor.')
            source = source.replace(
                'El identificador de verificación y el archivo de autorización de vendedores publicitarios no cargan anuncios por sí solos.',
                'Esta copia tampoco incluye identificadores de verificación ni el archivo de autorización de vendedores publicitarios.')
        if "ca-pub-" in source or "googlesyndication.com" in source:
            raise ValueError(f"Marcador publicitario inesperado: {path}")
        if source.count('name="robots"') != 1 or 'href="/mi-cocina-inteligente/' in source:
            raise ValueError(f"Metadatos o ruta app incorrectos: {path}")
        contents[path] = source
    for path in ASSETS:
        contents[path] = (root / path).read_text(encoding="utf-8")
    contents.update({"404.html": NOT_FOUND, "_headers": HEADERS,
                     "robots.txt": "User-agent: *\nAllow: /\n"})
    for path in PAGES + ("404.html",):
        parser = Links()
        parser.feed(contents[path])
        for tag, key, value in parser.links:
            target = urlsplit(value)
            if target.scheme or target.netloc or not target.path:
                continue
            if not target.path.startswith("/"):
                raise ValueError(f"Enlace relativo no previsto: {path}: {value}")
            route = target.path.lstrip("/")
            if target.path.endswith("/"):
                route += "index.html"
            if route not in contents:
                raise ValueError(f"Enlace sin destino: {path}: {value}")
    out.mkdir(parents=True, exist_ok=False)
    for path, content in contents.items():
        dest = out / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(content, encoding="utf-8")
    return len(contents)

if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--output", required=True, type=Path)
    args = cli.parse_args()
    root = Path(__file__).resolve().parents[1]
    print(f"Preview: {generate(root, args.output.resolve())} files; no deployment.")
