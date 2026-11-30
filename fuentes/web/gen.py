# -*- coding: utf-8 -*-
"""Monta index.html: un único archivo, sin peticiones a internet (tipografías, fórmulas, dibujos e imágenes van dentro).
Pasos: guion (content.py) -> fórmulas (math.js, KaTeX) -> control de operaciones (chk_web.py) -> página."""
import base64, io, json, os, subprocess, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
def run(*a):
    r = subprocess.run(a, cwd=HERE, capture_output=True, text=True)
    out = '\n'.join(l for l in (r.stdout + r.stderr).splitlines() if 'SyntaxWarning' not in l)
    if r.returncode: sys.exit(out)
    return out
print(run(sys.executable, 'content.py').splitlines()[0] if False else 'guion: ok' if run(sys.executable, 'content.py') else '')
print(run('node', 'math.js'))
chk = run(sys.executable, 'chk_web.py'); print(chk)
assert 'no reproducen su resultado: 0' in chk, 'hay operaciones que no dan su resultado'
if not os.path.exists(os.path.join(HERE, 'fonts.css')): print(run(sys.executable, 'build_fonts.py'))

IMG = {}
def _imgs(o, out):
    if isinstance(o, dict):
        if o.get('t') == 'img' and o['src'] not in out: out.append(o['src'])
        for v in o.values(): _imgs(v, out)
    elif isinstance(o, list):
        for v in o: _imgs(v, out)
    return out
WMAX = {'p1_planta': 900}                                              # las demás, 1000 px de ancho como máximo
for key in _imgs(json.load(open(os.path.join(HERE, 'content.json'))), []):
    wmax = WMAX.get(key, 1000)
    im = Image.open(os.path.join(HERE, '..', 'prac', 'fig', key + '.png')).convert('RGB')
    if im.width > wmax: im = im.resize((wmax, round(im.height * wmax / im.width)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'WEBP', quality=84, method=6)
    IMG[key] = 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode(); IMG[key + '_w'] = im.width; IMG[key + '_h'] = im.height
    print('imagen %s: %d x %d, %d KB' % (key, im.width, im.height, len(b.getvalue()) // 1024))

DOC = json.load(open(os.path.join(HERE, 'content.h.json')))
rd = lambda f: open(os.path.join(HERE, f), encoding='utf-8').read()
js = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
ICON = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='6' fill='%2301143C'/%3E%3Cpath d='M6 22h20v5H6zM13 8h6v14h-6z' fill='%23fff'/%3E%3C/svg%3E"
html = '''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cimentaciones, muros y hormigón · práctica guiada</title>
<meta name="description" content="Práctica guiada de cimentaciones, muros y secciones de hormigón: ocho ejercicios paso a paso y con corrección inmediata.">
<meta name="theme-color" content="#01143C">
<meta name="color-scheme" content="light">
<link rel="icon" href="%(icon)s">
<style>
%(fonts)s
%(css)s
</style>
</head>
<body>
<header class="top"><div class="wrap"><a href="#" id="home"><b>Cimentaciones y hormigón</b><span>práctica guiada</span></a><span class="tot" id="tot"></span></div></header>
<main id="app"><noscript><div class="wrap"><p style="padding:24px 0">Esta práctica necesita JavaScript. Actívalo en el navegador y recarga la página.</p></div></noscript></main>
<script>
window.DOC=%(doc)s;
window.IMG=%(img)s;
</script>
<script>
%(figs)s
</script>
<script>
%(app)s
</script>
</body>
</html>
''' % dict(icon=ICON, fonts=rd('fonts.css'), css=rd('style.css'), doc=js(DOC), img=js(IMG), figs=rd('figs.js'), app=rd('app.js'))
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
open(os.path.join(HERE, 'out', 'index.html'), 'w', encoding='utf-8').write(html)
print('out/index.html: %d KB' % (len(html.encode('utf-8')) // 1024))
for bad in ('http://', 'https://'):
    hits = [h for h in html.split(bad)[1:] if not h.startswith('www.w3.org/')]
    assert not hits, 'la página apunta a una dirección externa: ' + bad + hits[0][:60]
