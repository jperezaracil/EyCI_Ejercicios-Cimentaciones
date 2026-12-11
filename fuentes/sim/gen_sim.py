# -*- coding: utf-8 -*-
"""Monta simulacro.html: un único archivo, sin peticiones a internet. Mismo motor que la práctica guiada: app.js, figs.js, style.css, fonts.css,
math.js y chk_web.py se leen de ../web, sin tocarlos. Cuatro retoques de app.js se aplican aquí al vuelo: otra clave de almacenamiento,
el texto de «Cómo funciona», la nota orientativa en la portada y las fórmulas de cada paso a la vista en la vista del profesor.
Pasos: cálculo (calc_sim.py) -> guion (content_sim.py) -> fórmulas (math.js, KaTeX) -> control de operaciones (chk_web.py) -> página.
math.js y chk_web.py trabajan sobre el content.json de su propia carpeta: se copian aquí (_math.js, _chk_web.py) para no pisar los de ../web."""
import base64, io, json, os, shutil, subprocess, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(HERE, '..', 'web'); FIGS = os.path.join(HERE, '..', 'prac', 'fig')
def run(*a):
    r = subprocess.run(a, cwd=HERE, capture_output=True, text=True)
    out = '\n'.join(l for l in (r.stdout + r.stderr).splitlines() if 'SyntaxWarning' not in l)
    if r.returncode: sys.exit(out)
    return out
run(sys.executable, 'calc_sim.py'); print(run(sys.executable, 'content_sim.py'))
shutil.copy(os.path.join(WEB, 'math.js'), os.path.join(HERE, '_math.js')); shutil.copy(os.path.join(WEB, 'chk_web.py'), os.path.join(HERE, '_chk_web.py'))
print(run('node', '_math.js'))
chk = run(sys.executable, '_chk_web.py'); print(chk)
assert 'no reproducen su resultado: 0' in chk, 'hay operaciones que no dan su resultado'

IMG = {}
def _imgs(o, out):
    if isinstance(o, dict):
        if o.get('t') == 'img' and o['src'] not in out: out.append(o['src'])
        for v in o.values(): _imgs(v, out)
    elif isinstance(o, list):
        for v in o: _imgs(v, out)
    return out
for key in _imgs(json.load(open(os.path.join(HERE, 'content.json'))), []):
    im = Image.open(os.path.join(FIGS, key + '.png')).convert('RGB')
    if im.width > 1000: im = im.resize((1000, round(im.height * 1000 / im.width)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'WEBP', quality=84, method=6)
    IMG[key] = 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode(); IMG[key + '_w'] = im.width; IMG[key + '_h'] = im.height
    print('imagen %s: %d x %d, %d KB' % (key, im.width, im.height, len(b.getvalue()) // 1024))

DOC = json.load(open(os.path.join(HERE, 'content.h.json')))
rd = lambda f: open(os.path.join(HERE if f.endswith('_sim.js') else WEB, f), encoding='utf-8').read()
js = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')

# ---- retoques del motor (cada uno comprueba que el texto que sustituye sigue estando en app.js)
app = rd('app.js')
def cambia(viejo, nuevo):
    global app
    assert app.count(viejo) == 1, 'app.js ha cambiado: no encuentro una sola vez «%s»' % viejo[:60]
    app = app.replace(viejo, nuevo)
cambia("const KEY = 'eyci-cimentaciones-guiada-v1';", "const KEY = 'eyci-simulacro-cimentaciones-v1';")
cambia("""    h += '<section class="how"><h2>Cómo funciona</h2><ul>' +
      '<li>Escribe tu resultado en cada casilla y pulsa «Comprobar». Vale la coma o el punto decimal.</li>' +
      '<li>Si no coincide, la página intenta decirte en qué te has equivocado. Tienes una pista en cada paso y, tras dos intentos, la solución.</li>' +
      '<li>Cada paso resuelto te deja los valores con los que seguir. Tu avance se guarda en este navegador.</li></ul></section>' +""",
"""    if (DOC.nota && !PROF) {
      let pt = 0, nok = 0, nsol = 0, ntot = 0, ptot = 0;
      DOC.ejercicios.forEach((e) => {
        const k = e.pasos.filter((p) => { const s = stOf(e, p); return s && s.st === 'ok'; }).length, v = e.pasos.filter((p) => { const s = stOf(e, p); return s && s.st === 'sol'; }).length;
        nok += k; nsol += v; ntot += e.pasos.length; ptot += (e.pts || 0); pt += (e.pts || 0) * k / e.pasos.length;
      });
      h += '<section class="how nota" id="nota"><h2>Tu simulacro</h2><p class="nt"><b>' + pt.toFixed(1).replace('.', ',') + '</b> de ' + ptot + ' puntos</p>' +
        '<p class="nd">' + nok + ' de ' + ntot + ' pasos resueltos por tu cuenta' + (nsol ? ' · ' + nsol + ' con la solución vista, que no puntúan' : '') + '. Nota orientativa: cada paso vale lo mismo dentro de su problema.</p></section>';
    }
    h += '<section class="how"><h2>Cómo funciona</h2><ul>' + DOC.how.map((x) => '<li>' + x + '</li>').join('') + '</ul></section>' +""")
cambia("""      (p.lect ? '<p class="lect">' + p.lect + '</p>' : '') +""",
       """      (p.lect ? '<p class="lect">' + p.lect + '</p>' : '') + (PROF && p.pista ? '<div class="hint profh"><b>Fórmulas.</b> ' + p.pista + '</div>' : '') +""")
CSS_X = """
/* simulacro: nota orientativa en la portada y fórmulas a la vista en la vista del profesor */
.how.nota{margin:34px 0 -14px;border-left:4px solid var(--accent)}
.nota .nt{font-size:17px;color:var(--ink);margin:2px 0 6px}
.nota .nt b{font-size:34px;letter-spacing:-.02em;color:var(--navy);margin-right:4px}
.nota .nd{font-size:14px;color:var(--mute)}
.hint.profh{margin:10px 0 4px}
"""
ICON = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='6' fill='%2301143C'/%3E%3Cpath d='M6 22h20v5H6zM13 8h6v14h-6z' fill='%23fff'/%3E%3C/svg%3E"
html = '''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Simulacro de examen · cimentaciones y muros</title>
<meta name="description" content="Simulacro de examen de cimentaciones y muros: una zapata, un pilote y un muro, paso a paso y con corrección inmediata.">
<meta name="theme-color" content="#01143C">
<meta name="color-scheme" content="light">
<link rel="icon" href="%(icon)s">
<style>
%(fonts)s
%(css)s
%(cssx)s
</style>
</head>
<body>
<header class="top"><div class="wrap"><a href="#" id="home"><b>Cimentaciones y muros</b><span>simulacro de examen</span></a><span class="tot" id="tot"></span></div></header>
<main id="app"><noscript><div class="wrap"><p style="padding:24px 0">Este simulacro necesita JavaScript. Actívalo en el navegador y recarga la página.</p></div></noscript></main>
<script>
window.DOC=%(doc)s;
window.IMG=%(img)s;
</script>
<script>
%(figs)s
</script>
<script>
%(figs2)s
</script>
<script>
%(app)s
</script>
</body>
</html>
''' % dict(icon=ICON, fonts=rd('fonts.css'), css=rd('style.css'), cssx=CSS_X, doc=js(DOC), img=js(IMG), figs=rd('figs.js'), figs2=rd('figs_sim.js'), app=app)
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
open(os.path.join(HERE, 'out', 'simulacro.html'), 'w', encoding='utf-8').write(html)
print('out/simulacro.html: %d KB' % (len(html.encode('utf-8')) // 1024))
for bad in ('http://', 'https://'):
    hits = [h for h in html.split(bad)[1:] if not h.startswith('www.w3.org/')]
    assert not hits, 'la página apunta a una dirección externa: ' + bad + hits[0][:60]
