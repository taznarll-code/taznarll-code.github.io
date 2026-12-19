from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
import re
root = Path(__file__).resolve().parents[1]
class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids = set(); self.links = []; self.meta = []; self.h1 = 0; self.mains = 0; self.lang = None; self.titles = 0
    def handle_starttag(self, tag, raw):
        a = dict(raw)
        assert not any(k.startswith('on') for k in a), f'Unexpected event: {tag}'
        assert tag not in ('script', 'iframe', 'form'), f'Unexpected active element: {tag}'
        if 'id' in a:
            assert a['id'] not in self.ids
            self.ids.add(a['id'])
        if tag in ('a', 'link') and 'href' in a: self.links.append(a['href'])
        if tag == 'meta': self.meta.append(a)
        if tag == 'h1': self.h1 += 1
        if tag == 'main': self.mains += 1
        if tag == 'title': self.titles += 1
        if tag == 'html': self.lang = a.get('lang')
pages = {}
for path in root.rglob('*.html'):
    p = Page(); source = path.read_text(encoding='utf-8'); p.feed(source)
    assert p.h1 == p.mains == p.titles == 1, path
    assert p.lang == 'es' and 'contenido' in p.ids, path
    assert any(m.get('name') == 'description' and m.get('content') for m in p.meta), path
    assert not re.search(r'adsbygoogle|pagead2\.googlesyndication|gtag\(', source, re.I), path
    pages[path.resolve()] = p
assert len(pages) == 9
main = pages[(root/'index.html').resolve()]
assert any(m.get('name') == 'google-adsense-account' and m.get('content') == 'ca-pub-5139486911433946' for m in main.meta)
assert 'privacidad' in main.ids
assert (root/'ads.txt').read_text().strip() == 'google.com, pub-5139486911433946, DIRECT, f08c47fec0942fa0'
for path, page in pages.items():
    for href in page.links:
        u = urlsplit(href)
        if u.scheme or u.netloc:
            assert u.scheme == 'https' and u.netloc, (path, href)
            continue
        if u.path == '/mi-cocina-inteligente/': continue # independently deployed app
        rel = unquote(u.path)
        target = (root/rel.lstrip('/')) if rel.startswith('/') else (path.parent/rel if rel else path)
        if target.is_dir(): target = target/'index.html'
        target = target.resolve()
        assert target.is_relative_to(root) and target.is_file(), (path, href)
        if u.fragment:
            assert target in pages and u.fragment in pages[target].ids, (path, href)
    assert '/contacto.html' in page.links and '/quienes-somos.html' in page.links and '/#privacidad' in page.links
    print('PASS', path.relative_to(root))
print('PASS: 9 public pages, accessible navigation, local links, no ad scripts, exact AdSense verification and ads.txt')
