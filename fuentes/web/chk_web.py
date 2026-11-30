# -*- coding: utf-8 -*-
"""Control de operaciones de la página: cada igualdad numérica escrita (fórmulas y texto) debe reproducir su resultado
con los operandos TAL COMO SE LEEN, dentro de media unidad de la última cifra escrita."""
import re, math, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
def _arg(s, i):
    d = 1; j = i
    while d:
        d += {'{': 1, '}': -1}.get(s[j], 0); j += 1
    return s[i:j - 1], j
def frac(s):
    while True:
        m = re.search(r'\\[dt]?frac\s*\{', s)
        if not m: return s
        a, j = _arg(s, m.end()); assert s[j] == '{', s
        b, j2 = _arg(s, j + 1)
        s = s[:m.start()] + '((' + a + ')/(' + b + '))' + s[j2:]
def sqrt(s):
    while True:
        m = re.search(r'\\sqrt\s*\{', s)
        if not m: return s
        a, j = _arg(s, m.end()); s = s[:m.start()] + 'sqrt(' + a + ')' + s[j:]
def clean(tex):
    s = tex.strip()
    if s.startswith('{') and _arg(s, 1)[1] == len(s): s = s[1:-1]      # fórmula entera entre llaves (para que no se parta en dos líneas): se evalúa igual
    s = s.replace('{,}', '.')
    s = s.replace(r'\begin{aligned}', '').replace(r'\end{aligned}', '').replace('&', '').replace('\\\\', ' ')
    while True:                                              # unidades y texto: fuera, con sus llaves anidadas (kN{\cdot}m)
        m = re.search(r'\\(?:mathrm|text)\s*\{', s)
        if not m: break
        a, j = _arg(s, m.end()); s = s[:m.start()] + ' ' + s[j:]
    s = s.replace(r'\left', '').replace(r'\right', '').replace(r'\pi', '(3.141592653589793)')
    for a in (r'\,', r'\;', r'\ ', r'\qquad', r'\quad', '~'): s = s.replace(a, ' ')
    s = frac(s); s = sqrt(s)
    s = s.replace(r'\cdot', '*').replace(r'\times', '*')
    s = re.sub(r'\^\{([^}]*)\}', r'**(\1)', s); s = re.sub(r'\^(\d)', r'**\1', s)
    s = re.sub(r'(?<=[0-9)])\s*\((?!\s*$)', '*(', s)          # producto implícito: 3 (1,50 − 0,777)
    return s
def ev(e):
    e = e.strip()
    if not e or not re.search(r'\d', e) or not re.fullmatch(r'[0-9.+\-*/()\ssqrt]*', e): return None
    try: return eval(e, {'sqrt': math.sqrt, '__builtins__': {}})
    except Exception: return None
RES = re.compile(r'^\s*(-?\d+(?:\.\d+)?)\s*$')
def literal(e):
    m = RES.match(e)
    if not m: return None
    lit = m.group(1); return float(lit), (len(lit.split('.')[1]) if '.' in lit else 0)
SEP = re.compile(r'=|\\approx|\\geq|\\leq|\\ge\b|\\le\b|<|>|\\Rightarrow')
nchk = 0; fallos = []; sin = []
def compara(a, b, tex):
    global nchk
    va = ev(a); lb = literal(b)
    if va is None or lb is None or literal(a) is not None: return
    nchk += 1
    if abs(va - lb[0]) > 0.5 * 10 ** (-lb[1]) + 1e-9: fallos.append('%s = %s, pero da %.6g   [%s]' % (a.strip(), b.strip(), va, tex[:80]))
for tex in json.load(open(os.path.join(HERE, 'eqs.json'))):
    for part in re.split(r'\\qquad', tex):
        s = clean(part)
        if r'\pm' in s:                                       # a ± b = c y d
            m = re.match(r'(.*?)=?\s*([0-9.]+)\s*\\pm\s*([0-9.]+)\s*=\s*([0-9.]+)\s+([0-9.]+)', s)
            if m:
                compara(m.group(2) + '+' + m.group(3), m.group(4), part); compara(m.group(2) + '-' + m.group(3), m.group(5), part)
            continue
        toks = SEP.split(s); seps = SEP.findall(s)
        for i in range(len(toks) - 1):
            if seps[i] != '=': continue
            compara(toks[i], toks[i + 1], part)
# operaciones escritas en el texto corrido
def txt_ops(o):
    if isinstance(o, str):
        t = re.sub(r'\$\$.*?\$\$|\$[^$]*\$', ' ', o)
        for m in re.finditer(r'((?:\d+(?:,\d+)?)(?:\s*[·+−/]\s*\d+(?:,\d+)?)+)\s*=\s*(\d+(?:,\d+)?)', t):
            e = m.group(1).replace(',', '.').replace('·', '*').replace('−', '-'); compara(e, m.group(2).replace(',', '.'), m.group(0))
    elif isinstance(o, list):
        for x in o: txt_ops(x)
    elif isinstance(o, dict):
        for k, x in o.items():
            if k not in ('fig', 'xa', 'xd'): txt_ops(x)
n0 = nchk
txt_ops(json.load(open(os.path.join(HERE, 'content.json'))))
print('Igualdades numéricas comprobadas: %d en fórmulas y %d en texto · no reproducen su resultado: %d' % (n0, nchk - n0, len(fallos)))
for f in fallos: print('   ', f)
