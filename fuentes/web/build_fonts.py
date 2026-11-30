# -*- coding: utf-8 -*-
"""fonts.css: TeX Gyre Adventor (la Century Gothic libre que ya usan las figuras del curso) en dos pesos, recortada, y las fuentes de KaTeX
que usan las fórmulas. Todo incrustado en base64: la página no pide nada a internet."""
import base64, io, os, re
from fontTools import subset
from fontTools.ttLib import TTFont
HERE = os.path.dirname(os.path.abspath(__file__))
TG = '/usr/share/texmf/fonts/opentype/public/tex-gyre/'
KT = '/opt/npm-tools/node_modules/katex/dist/'
UNI = 'U+0020-007E,U+00A0-00FF,U+0131,U+0152,U+0153,U+2013,U+2014,U+2018-201D,U+2022,U+2026,U+2032,U+2033,U+20AC,U+2212,U+221A,U+2248,U+2264,U+2265,U+0391-03A9,U+03B1-03C9,U+2030,U+2713,U+2192'
def adventor(fn):
    opt = subset.Options(); opt.flavor = 'woff2'; opt.layout_features = ['kern', 'liga', 'tnum', 'lnum']; opt.desubroutinize = True
    opt.unicodes = subset.parse_unicodes(UNI); opt.name_IDs = [1, 2]; opt.notdef_outline = True
    f = TTFont(TG + fn); s = subset.Subsetter(opt); s.populate(unicodes=opt.unicodes); s.subset(f)
    b = io.BytesIO(); f.flavor = 'woff2'; f.save(b); return b.getvalue()
css = []
for fn, w in (('texgyreadventor-regular.otf', 400), ('texgyreadventor-bold.otf', 700)):
    d = adventor(fn); print(fn, len(d) // 1024, 'KB')
    css.append("@font-face{font-family:'Adventor';font-style:normal;font-weight:%d;font-display:swap;src:url(data:font/woff2;base64,%s) format('woff2')}" % (w, base64.b64encode(d).decode()))
# KaTeX: su hoja de estilos, quedándose solo con las fuentes que hacen falta e incrustándolas
k = open(KT + 'katex.min.css').read()
KEEP = ('KaTeX_Main-Regular', 'KaTeX_Main-Bold', 'KaTeX_Main-Italic', 'KaTeX_Math-Italic', 'KaTeX_Size1-Regular', 'KaTeX_Size2-Regular', 'KaTeX_Size3-Regular', 'KaTeX_Size4-Regular', 'KaTeX_AMS-Regular')
def face(m):
    blk = m.group(0); f = re.search(r'fonts/(KaTeX_[A-Za-z0-9]+-[A-Za-z]+)\.woff2', blk)
    if not f or f.group(1) not in KEEP: return ''
    d = open(KT + 'fonts/' + f.group(1) + '.woff2', 'rb').read()
    return re.sub(r'src:[^}]*', "src:url(data:font/woff2;base64,%s) format('woff2')" % base64.b64encode(d).decode(), blk)
k = re.sub(r'@font-face\{[^}]*\}', face, k)
assert 'fonts/' not in k
css.append(k)
open(os.path.join(HERE, 'fonts.css'), 'w').write('\n'.join(css))
print('fonts.css', os.path.getsize(os.path.join(HERE, 'fonts.css')) // 1024, 'KB')
