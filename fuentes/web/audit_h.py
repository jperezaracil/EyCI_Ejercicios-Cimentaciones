# -*- coding: utf-8 -*-
"""Auditoría de los tres ejercicios de hormigón por otro camino. No usa res_horm.json ni las fórmulas del guion: parte de los
datos de los enunciados, plantea el equilibrio de la sección con el plano de deformaciones (3,5 ‰ en la fibra superior, acero
elástico hasta f_yd, bloque rectangular sumado fibra a fibra) y lo resuelve por bisección. Compara con lo que la página da por
bueno en cada casilla (content.json), con las preguntas de opción, y con todos los números escritos en textos, mensajes y dibujos."""
import json, math, os, re, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
DOC = json.load(open(os.path.join(HERE, 'content.json')))
EXS = {e['id']: e for e in DOC['ejercicios'] if e.get('grupo') == 'horm'}
CAMPO = {(ex['id'], p['id'], c['id']): c for ex in EXS.values() for p in ex['pasos'] for c in p['campos']}
PASO = {(ex['id'], p['id']): p for ex in EXS.values() for p in ex['pasos']}
vistos = set(); filas = []; malas = 0; VAL = {}          # VAL: todas las magnitudes obtenidas aquí, para contrastar los números escritos
def reg(nombre, v): VAL[nombre] = v; return v
def cmp(ex, paso, campo, valor, rel=2e-6):
    global malas
    c = CAMPO[(ex, paso, campo)]; vistos.add((ex, paso, campo)); reg('%s.%s.%s' % (ex, paso, campo), valor)
    d = abs(valor - c['v']); ok = d <= rel * max(1.0, abs(c['v'])) and d <= c['tol']
    if not ok: malas += 1
    filas.append(('%s.%s.%s' % (ex, paso, campo), valor, c['v'], c['vs'], c['u'], 'ok' if ok else 'DIFERENCIA'))

# ---------------------------------------------------------------------------------------------- materiales (datos de los enunciados)
fck, fyk, gc, gs, Es, ecu, lam, fctm = 30.0, 500.0, 1.5, 1.15, 200000.0, 0.0035, 0.8, 2.9
fcd = fck / gc; fyd = fyk / gs; eyd = fyd / Es
area = lambda phi, k=1: k * math.pi * phi ** 2 / 4

def bloque(b, x, nf=40000):
    """Bloque rectangular sumado fibra a fibra: tensión f_cd en las fibras de profundidad ≤ λx. Devuelve (fuerza en N, profundidad de su resultante)."""
    dz = lam * x / nf; z = (np.arange(nf) + 0.5) * dz; f = np.full(nf, fcd * b * dz)
    F = float(f.sum()); return F, float((f * z).sum() / F)
def sig(eps): return max(-fyd, min(fyd, Es * eps))       # acero, compresión positiva
def estado(b, x, capas):
    """Fibra superior en 3,5 ‰ y fibra neutra en x. capas = [(profundidad, área)]. Devuelve el axil interno (compresión +),
    el momento de las fuerzas respecto a la fibra superior (compresiones +), F_c, su profundidad y las fuerzas de cada capa."""
    Fc, zc = bloque(b, x); Fs = [A * sig(ecu * (x - z) / x) for z, A in capas]
    return Fc + sum(Fs), Fc * zc + sum(f * z for f, (z, A) in zip(Fs, capas)), Fc, zc, Fs
def bisec(f, a, b, it=200):
    fa = f(a); assert fa * f(b) < 0, 'la bisección no encierra la raíz'
    for _ in range(it):
        m = (a + b) / 2; fm = f(m)
        if fa * fm <= 0: b = m
        else: a = m; fa = fm
    return (a + b) / 2
def x_lim(d): return bisec(lambda x: ecu * (d - x) / x - eyd, 1.0, d - 1e-6)     # fibra neutra con el acero justo en su límite elástico
reg('fcd', fcd); reg('fyd', fyd)
XI = reg('xi_lim', x_lim(1000.0) / 1000.0); MULIM = reg('mu_lim', lam * XI * (1 - lam * XI / 2)); reg('eyd', eyd * 1e3)

# ====================================================================================================== 1 · DIMENSIONAR
b, h, r, N, M = 250.0, 350.0, 50.0, 10e3, 100e6; d = h - r
cmp('dimensionar', 'd1', 'fcd', fcd); cmp('dimensionar', 'd1', 'fyd', fyd); cmp('dimensionar', 'd1', 'd', d)
Ms = M + N * (d - h / 2); cmp('dimensionar', 'd2', 'Ms', Ms / 1e6); reg('brazoN', d - h / 2)
mu = Ms / (b * d ** 2 * fcd); cmp('dimensionar', 'd3', 'mu', mu); reg('d3.pct', 100 * mu / MULIM)
def res_m(x):                                                # equilibrio de momentos respecto a la armadura
    Fc, zc = bloque(b, x); return Fc * (d - zc) - Ms
x = bisec(res_m, 1.0, d); Fc, zc = bloque(b, x); es = ecu * (d - x) / x
cmp('dimensionar', 'd4', 'y', lam * x); cmp('dimensionar', 'd4', 'x', x); cmp('dimensionar', 'd4', 'es', es * 1e3); reg('d4.xd', x / d); reg('d4.xd.pct', 100 * x / d)
As = bisec(lambda A: Fc - A * fyd - N, 1.0, 5000.0)          # área que equilibra el axil con el acero plastificado (es > eyd)
assert es > eyd
cmp('dimensionar', 'd5', 'Fc', Fc / 1e3); cmp('dimensionar', 'd5', 'As', As); reg('d5.Fs', (Fc - N) / 1e3)
As0 = Fc / fyd; reg('d5.sin', As0); reg('d5.ahorro', 100 * (1 - As / As0))
Asr = area(20, 3); cs = [r, b / 2, b - r]; a = cs[1] - cs[0] - 20                   # tres barras: centros a 50 mm de las caras y en el eje
cmp('dimensionar', 'd6', 'Asr', Asr); cmp('dimensionar', 'd6', 'a', a); reg('d6.exceso', 100 * (Asr / As - 1))
reg('d6.2f20', area(20, 2)); reg('d6.4f16', area(16, 4)); reg('d6.5f16', area(16, 5)); reg('d6.a5f16', ((b - r + 8) - (r - 8) - 5 * 16) / 4)
reg('f16', area(16)); reg('f20', area(20)); reg('f25', area(25)); reg('d6.amin', max(20, 20 + 5, 20)); reg('d6.clat', r - 10)
ffl = max(1.6 - h / 1000, 1.0) * fctm
zf = (np.arange(200000) + 0.5) * h / 200000; I = float(np.sum(b * (h / 200000) * (zf - h / 2) ** 2)); W = I / (h / 2)
Amin = W / (0.8 * h) * ffl / fyd; Amax = 0.04 * b * h
cmp('dimensionar', 'd7', 'ffl', ffl); cmp('dimensionar', 'd7', 'Amin', Amin, rel=1e-5); cmp('dimensionar', 'd7', 'Amax', Amax); reg('d7.W', W / 1e6); reg('d7.z', 0.8 * h)
xr = bisec(lambda x: estado(b, x, [(d, Asr)])[0] - N, 1.0, d); Nint, Mtop, Fcr, zcr, Fs = estado(b, xr, [(d, Asr)])
MRd = Fcr * (h / 2 - zcr) + (-Fs[0]) * (d - h / 2)           # momentos en el centro de la sección
cmp('dimensionar', 'd8', 'xr', xr); cmp('dimensionar', 'd8', 'MRd', MRd / 1e6)
reg('d8.Fs', -Fs[0] / 1e3); reg('d8.Fc', Fcr / 1e3); reg('d8.y', lam * xr); reg('d8.es', ecu * (d - xr) / xr * 1e3); reg('d8.aprov', M / MRd); reg('d8.pct', 100 * M / MRd); reg('d8.brazo', h / 2 - zcr)
OPC = {('dimensionar', 'd3'): mu <= MULIM and 'No', ('dimensionar', 'd4'): es > eyd and 'Sí', ('dimensionar', 'd6'): '3 Ø 20', ('dimensionar', 'd8'): MRd >= M and 'Sí'}
assert area(20, 2) < As and area(16, 4) < As and Asr >= As and a >= 25 and VAL['d6.a5f16'] < 25 and area(16, 5) >= As and Amin <= Asr <= Amax

# ====================================================================================================== 2 · ARMADURA DE COMPRESIÓN
b, h, d, d2, M = 500.0, 300.0, 250.0, 50.0, 260e6
mu = M / (b * d ** 2 * fcd); cmp('compresion', 'c1', 'mu', mu)
xl = x_lim(d); Fl, zl = bloque(b, xl); Ml = Fl * (d - zl)
cmp('compresion', 'c2', 'xl', xl); cmp('compresion', 'c2', 'Fl', Fl / 1e3); cmp('compresion', 'c2', 'Ml', Ml / 1e6); reg('c2.y', lam * xl)
# armando solo a tracción: fibra neutra que da el momento y acero sin plastificar
xs = bisec(lambda x: bloque(b, x)[0] * (d - bloque(b, x)[1]) - M, 1.0, d); ess = ecu * (d - xs) / xs; sss = Es * ess; assert ess < eyd
reg('c1.As', bloque(b, xs)[0] / sss); reg('c1.ss', sss)
dM = M - Ml; e2 = ecu * (xl - d2) / xl
A1, A2 = np.linalg.solve(np.array([[-fyd, sig(e2)], [0.0, sig(e2) * (d - d2)]]), np.array([-Fl, M - Fl * (d - zl)]))   # ΣF = 0 y ΣM en la armadura de tracción
cmp('compresion', 'c3', 'dM', dM / 1e6); cmp('compresion', 'c3', 'e2', e2 * 1e3); cmp('compresion', 'c3', 'A2', float(A2)); cmp('compresion', 'c4', 'A1', float(A1))
reg('c4.A1l', Fl / fyd); reg('c4.tot', float(A1 + A2)); reg('c4.menos', 100 * (1 - float(A1 + A2) / VAL['c1.As'])); reg('c4.Fs2', float(A2) * fyd / 1e3); reg('c4.Fs1', float(A1) * fyd / 1e3); reg('c3.brazo', d - d2)
ha = 350.0; da = ha - 50; xa = bisec(lambda x: bloque(b, x)[0] * (da - bloque(b, x)[1]) - M, 1.0, da); assert xa <= x_lim(da)
reg('c3.alt', bloque(b, xa)[0] / fyd)
A1r, A22, A23 = area(25, 7), area(16, 2), area(16, 3); reg('7f25', A1r); reg('2f16', A22); reg('3f16', A23); reg('c5.6f25', area(25, 6))
x2 = bisec(lambda x: bloque(b, x)[0] - (A1r - A22) * fyd, 1.0, h); x3 = bisec(lambda x: bloque(b, x)[0] - (A1r - A23) * fyd, 1.0, h)
cmp('compresion', 'c5', 'x2', x2); cmp('compresion', 'c5', 'x3', x3); reg('c5.libre', (b - 2 * 38 - 7 * 25) / 6)
x2v = bisec(lambda x: estado(b, x, [(d, A1r), (d2, A22)])[0], 1.0, h); x3v = bisec(lambda x: estado(b, x, [(d, A1r), (d2, A23)])[0], 1.0, h)   # equilibrio real, con el acero que no plastifica trabajando a E·ε
assert x2 > xl and x2v > xl and ecu * (d - x2v) / x2v < eyd, 'con 2 Ø 16 el acero de tracción debería quedar sin plastificar'
assert abs(x3v - x3) < 1e-6 and x3 <= xl, 'con 3 Ø 16 las dos armaduras deberían plastificar'
e1 = ecu * (d - x3) / x3; e2 = ecu * (x3 - d2) / x3
cmp('compresion', 'c6', 'e1', e1 * 1e3); cmp('compresion', 'c6', 'e2', e2 * 1e3)
Nint, Mtop, Fc, zc, Fs = estado(b, x3, [(d, A1r), (d2, A23)]); MRd = -Mtop                                # sin axil, el momento no depende del punto: aquí, respecto a la fibra superior
cmp('compresion', 'c7', 'Fc', Fc / 1e3); cmp('compresion', 'c7', 'Fs2', Fs[1] / 1e3); cmp('compresion', 'c7', 'MRd', MRd / 1e6, rel=1e-5)
reg('c7.Fs1', -Fs[0] / 1e3); reg('c7.y', lam * x3); reg('c7.aprov', M / MRd); reg('c7.pct', 100 * M / MRd); reg('c7.15f', 15 * 16); reg('c7.brazo', d - zc)
OPC.update({('compresion', 'c1'): mu > MULIM and 'Sí', ('compresion', 'c3'): ecu * (xl - d2) / xl > eyd and 'Sí', ('compresion', 'c5'): '3 Ø 16',
            ('compresion', 'c6'): (e1 > eyd and e2 > eyd) and 'Sí, las dos', ('compresion', 'c7'): MRd >= M and 'Sí'})
assert A1r >= A1 and area(25, 6) < A1 and A22 >= A2 and VAL['c5.libre'] >= 25

# ====================================================================================================== 3 · COMPROBAR
b, h, d, d2, M = 300.0, 450.0, 400.0, 50.0, 400e6; A1, A2 = area(32, 4), area(20, 2); reg('4f32', A1); reg('2f20', A2)
xs = bisec(lambda x: bloque(b, x)[0] - A1 * fyd, 1.0, h); xl = x_lim(d)
cmp('comprobar', 'k1', 'xs', xs); cmp('comprobar', 'k1', 'xl', xl); reg('k1.A1l', bloque(b, xl)[0] / fyd)
xn = bisec(lambda x: estado(b, x, [(d, A1)])[0], 1.0, d); esn = ecu * (d - xn) / xn; ssn = Es * esn; assert esn < eyd and xn > xl
cmp('comprobar', 'k2', 'x', xn); cmp('comprobar', 'k2', 'ss', ssn); reg('k2.es', esn * 1e3); reg('k2.pct', 100 * ssn / fyd); reg('k2.k', 700 * A1 / (lam * fcd * b)); reg('k2.k2', 700 * A1 / (lam * fcd * b) / 2)
Nint, Mtop, Fc, zc, Fs = estado(b, xn, [(d, A1)]); MRd0 = -Mtop
cmp('comprobar', 'k3', 'Fc', Fc / 1e3); cmp('comprobar', 'k3', 'MRd', MRd0 / 1e6, rel=1e-5); reg('k3.Fs', -Fs[0] / 1e3); reg('k3.y', lam * xn); reg('k3.faltan', (M - MRd0) / 1e6)
xc = bisec(lambda x: estado(b, x, [(d, A1), (d2, A2)])[0], 1.0, d); e1 = ecu * (d - xc) / xc; e2 = ecu * (xc - d2) / xc
cmp('comprobar', 'k4', 'x', xc); cmp('comprobar', 'k4', 'e1', e1 * 1e3); cmp('comprobar', 'k4', 'e2', e2 * 1e3)
Nint, Mtop, Fc, zc, Fs = estado(b, xc, [(d, A1), (d2, A2)]); MRd1 = -Mtop
cmp('comprobar', 'k5', 'Fc', Fc / 1e3); cmp('comprobar', 'k5', 'Fs2', Fs[1] / 1e3); cmp('comprobar', 'k5', 'MRd', MRd1 / 1e6, rel=1e-5)
reg('k5.Fs1', -Fs[0] / 1e3); reg('k5.y', lam * xc); reg('k5.aprov', M / MRd1); reg('k5.pct', 100 * M / MRd1); reg('k5.gan', 100 * (MRd1 / MRd0 - 1)); reg('k5.brazo', d - zc)
reg('k5.Mc', Fc * (d - zc) / 1e6); reg('k5.M2', Fs[1] * (d - d2) / 1e6)
cmp('comprobar', 'k6', 'sm', 15 * 20); reg('k6.075d', 0.75 * d)
OPC.update({('comprobar', 'k1'): xs > xl and 'No', ('comprobar', 'k3'): MRd0 < M and 'No', ('comprobar', 'k4'): (e1 > eyd and e2 > eyd) and 'Sí',
            ('comprobar', 'k5'): MRd1 >= M and 'Sí', ('comprobar', 'k6'): 200 <= 15 * 20 and 'Sí'})

# ====================================================================================================== informe: casillas
print('%-24s %14s %14s   %-14s' % ('casilla', 'auditoría', 'página', 'se muestra'))
for f in filas: print('%-24s %14.6g %14.6g   %-14s %s' % (f[0], f[1], f[2], f[3] + ((' ' + f[4]) if f[4] else ''), f[5]))
faltan = sorted(set(CAMPO) - vistos)
print('\nCasillas de hormigón: %d · comprobadas: %d · con diferencia: %d · sin comprobar: %d %s' % (len(CAMPO), len(vistos), malas, len(faltan), faltan or ''))

# ====================================================================================================== preguntas de opción
nop = 0; malop = []
for (e, p), q in sorted(PASO.items()):
    if not q['op']: continue
    nop += 1; buena = [o['t'] for o in q['op']['ops'] if o['ok']][0]; esperada = OPC.get((e, p))
    if not esperada or not buena.startswith(esperada): malop.append('%s.%s: la página marca «%s» y aquí sale «%s»' % (e, p, buena, esperada))
print('Preguntas de opción: %d · con la respuesta correcta bien marcada: %d' % (nop, nop - len(malop)))
for m in malop: print('   ', m)

# ====================================================================================================== números escritos
def fmt(v, dec):
    s = ('%.*f' % (dec, abs(v) + 1e-9)).replace('.', ','); return s
PERMIT = set()
for v in VAL.values():
    for dec in (0, 1, 2, 3): PERMIT.add(fmt(v, dec))
# datos de los enunciados, constantes de la norma y de las fórmulas, y números que no son resultados
# Fuera de lo calculado aquí solo se admiten datos de los enunciados y constantes de la norma o de las fórmulas
PERMIT |= set('0 1 2 3 4 5 6 7 8 9 10 12 15 16 19 20 25 30 32 38 40 50 80 100 125 175 200 250 260 300 350 400 450 500 700 1000'.split())
PERMIT |= {'0,8', '0,85', '1,5', '1,15', '1,10', '3,5', '0,617', '61,7', '0,61686', '2,9', '1,6', '0,04', '0,75', '0,125', '0,35', '9.2.1.2'}
def textos(o, ruta=''):
    if isinstance(o, str): yield ruta, o
    elif isinstance(o, list):
        for i, x in enumerate(o): yield from textos(x, ruta + '[%d]' % i)
    elif isinstance(o, dict):
        for k, x in o.items():
            if k in ('v', 'tol', 't', 'd', 'id', 'vs'): continue
            yield from textos(x, ruta + '.' + k)
raros = []; nnum = 0
for e in EXS.values():
    for ruta, s in textos(e, e['id']):
        s2 = s.replace('{,}', ',').replace('−', '-')
        s2 = re.sub(r'\\(?:dfrac|frac|sqrt|left|right|cdot|mathrm|text|qquad|quad|geq|leq|le|ge|begin|end|lambda|varepsilon|sigma|mu|gamma|alpha|phi|pi|Delta|max)\b', ' ', s2)
        s2 = re.sub(r'10\^\{-?\d+\}', ' ', s2).replace('^{2}', ' ').replace('^2', ' ').replace('mm²', 'mm').replace('mm^2', 'mm').replace('mm^3', 'mm').replace('m³', 'm')
        s2 = re.sub(r'_\{?[A-Za-z0-9,]+\}?', ' ', s2)                     # subíndices: s1, s2, c,lim…
        for m in re.finditer(r'(?<![A-Za-z\d,])(\d+(?:,\d+)?)(?![\d])', s2):
            tok = m.group(1); nnum += 1
            if tok not in PERMIT: raros.append((ruta, tok, s[:110]))
print('Números escritos en textos, mensajes, soluciones y dibujos: %d · que no salen de esta auditoría ni de los datos: %d' % (nnum, len(raros)))
for r_ in raros[:80]: print('   %-40s %-10s %s' % r_)

print('\nRESULTADO: %s' % ('sin diferencias' if malas == 0 and not malop and not raros and not faltan else 'HAY DIFERENCIAS'))
sys.exit(0 if malas == 0 and not malop and not raros and not faltan else 1)
