"""Audita los archivos locales del portafolio antes de publicar."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
from xml.etree import ElementTree
import json
import re

ROOT = Path(__file__).resolve().parents[1]
errores = []
recursos = set()


def validar(ruta, url):
    enlace = urlsplit(url)
    if enlace.netloc and enlace.netloc != 'granitespinoza.github.io':
        return
    if not enlace.path or enlace.scheme not in ('', 'https'):
        return
    base = ROOT if enlace.path.startswith('/') else ruta.parent
    archivo = (base / unquote(enlace.path.lstrip('/'))).resolve()
    if archivo.is_dir():
        archivo /= 'index.html'
    if not archivo.is_file() or not archivo.stat().st_size:
        errores.append(f'{ruta.relative_to(ROOT)} -> {url}')
    elif archivo not in recursos:
        recursos.add(archivo)
        if archivo.suffix == '.svg':
            ElementTree.parse(archivo)


class Pagina(HTMLParser):
    def __init__(self, ruta):
        super().__init__()
        self.ruta = ruta
        self.ids = set()
        self.anclas = set()
        self.casos = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a:
            if a['id'] in self.ids:
                errores.append(f'{self.ruta}: ID duplicado {a["id"]}')
            self.ids.add(a['id'])
        if a.get('class') == 'caso':
            self.casos += 1
        if tag == 'img' and 'alt' not in a:
            errores.append(f'{self.ruta}: falta alt en {a.get("src")}')
        for k in ('src', 'href'):
            if k in a:
                if a[k].startswith('#'):
                    self.anclas.add(a[k][1:])
                validar(self.ruta, a[k])
        if a.get('property') == 'og:image' or a.get('name') == 'twitter:image':
            validar(self.ruta, a['content'])


paginas = [ROOT / 'index.html', ROOT / 'en/index.html',
           *ROOT.glob('proyectos/*/index.html'), *ROOT.glob('en/projects/*/index.html'),
           ROOT / 'en/services/index.html']
for ruta in paginas:
    html = ruta.read_text(encoding='utf8')
    pagina = Pagina(ruta)
    pagina.feed(html)
    for ref in pagina.anclas - pagina.ids:
        errores.append(f'{ruta}: ancla ausente #{ref}')
    for bloque in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
        json.loads(bloque)
    if ruta in paginas[:2] and pagina.casos != 3:
        errores.append(f'{ruta}: se esperaban tres casos destacados')
for ruta in ROOT.glob('css/*.css'):
    for url in re.findall(r'url\((.*?)\)', ruta.read_text(encoding='utf8')):
        validar(ruta, url.strip('"\' '))
print(f'{len(paginas)} páginas, {len(recursos)} recursos locales, {len(errores)} errores')
if errores:
    raise SystemExit('\n'.join(errores))
