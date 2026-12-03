# -*- coding: utf-8 -*-
"""Auditoría de los tres ejercicios sencillos por otro camino: no usa res_sen.json ni las fórmulas cerradas del guion.
Zapata: presiones resolviendo el equilibrio de una ley lineal por integración numérica; área equivalente como la que deja la carga en su centro.
Pilote: longitud por bisección integrando el fuste en rebanadas. Muro: pesos y brazos con polígonos (área y centroide), K_A por el círculo de Mohr,
momento del empuje integrando la ley de presiones. Compara con las casillas de content.json."""
import json, math, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, 'content.json')))
VAL = {c['id']: c for e in D['ejercicios'] if e.get('grupo') == 'sen' for p in e['pasos'] for c in p['campos']}
ok = bad = 0
def cmp(id, v, rel=2e-3):
    global ok, bad
    c = VAL[id]; d = abs(c['v'] - v); good = d <= max(rel * abs(v), 1e-9) and d <= c['tol']
    print('%-6s %-8s casilla %-12.6g otro camino %-12.6g %s' % ('ok' if good else 'DIF', id, c['v'], v, '' if good else '<<<'))
    ok += good; bad += (not good)

# ------------------------------------------------------------------------------------------- zapata
a, b, h, N, M = 2.0, 2.0, 0.6, 600.0, 60.0
V = N + 25 * a * b * h
cmp('zsW', V - N); cmp('zsV', V)
x = np.linspace(-a / 2, a / 2, 200001)
def ley(s1, s2): return s1 + (s2 - s1) * (x + a / 2) / a
# resolver s1, s2: ∫σ b dx = V ; ∫σ x b dx = M  (sistema lineal; se monta con integrales numéricas de las dos funciones base)
f1 = (1 - (x + a / 2) / a) * b; f2 = ((x + a / 2) / a) * b
A = np.array([[np.trapezoid(f1, x), np.trapezoid(f2, x)], [np.trapezoid(f1 * x, x), np.trapezoid(f2 * x, x)]])
s1, s2 = np.linalg.solve(A, [V, M])
assert s1 > 0
xr = np.trapezoid(ley(s1, s2) * x, x) / np.trapezoid(ley(s1, s2), x)
cmp('zse', xr); cmp('zsa6', a / 6); cmp('zsmax', s2); cmp('zsmin', s1)
# área equivalente: la mayor franja centrada en la resultante dentro de la base
ast = 2 * min(a / 2 - xr, a / 2 + xr)
cmp('zsas', ast); cmp('zsqb', V / (ast * b))
assert V / (ast * b) <= 250 and xr <= a / 6

# ------------------------------------------------------------------------------------------- pilote
Nk, sig = 1200.0, 5.0e3
Amin = Nk / sig
D0 = 2 * math.sqrt(Amin / math.pi)
cmp('psA', Amin); cmp('psD', D0)
Dp = 0.60; Ap = math.pi * Dp ** 2 / 4
qp = 0.2 * 30 * 1000
cmp('psqp', qp / 1000); cmp('psRp', qp * Ap)
tau = 2.5 * 30
cmp('pstau', tau)
def Rfk(L, n=20000):
    z = np.linspace(0, L, n + 1); return np.trapezoid(np.full_like(z, tau) * math.pi * Dp, z)
cmp('psrf', Rfk(1.0))
lo, hi = 0.0, 60.0
for _ in range(80):
    mid = (lo + hi) / 2
    if (qp * Ap + Rfk(mid)) / 3 >= Nk: hi = mid
    else: lo = mid
cmp('psL', hi); cmp('psRcd', (qp * Ap + Rfk(13.5)) / 3)
assert (qp * Ap + Rfk(13.5)) / 3 >= Nk > (qp * Ap + Rfk(13.0)) / 3

# ------------------------------------------------------------------------------------------- muro
phi, g, H = math.radians(30), 18.0, 4.0
KA = (1 - math.sin(phi)) / (1 + math.sin(phi))              # Mohr: activo de Rankine
cmp('msK', KA)
zz = np.linspace(0, H, 400001); p = KA * g * zz
E = np.trapezoid(p, zz); Mo = np.trapezoid(p * (H - zz), zz)
cmp('msE', E); cmp('msMd', Mo)
def poly(pts):
    P = np.array(pts + [pts[0]]); x, y = P[:, 0], P[:, 1]; cr = x[:-1] * y[1:] - x[1:] * y[:-1]; A = cr.sum() / 2
    return A, ((x[:-1] + x[1:]) * cr).sum() / (6 * A)
# origen O en la arista de la puntera, x hacia el talón
pz = poly([(0, 0), (2.9, 0), (2.9, 0.5), (0, 0.5)]); pa = poly([(0.6, 0.5), (0.9, 0.5), (0.9, 4.0), (0.6, 4.0)]); pt = poly([(0.9, 0.5), (2.9, 0.5), (2.9, 4.0), (0.9, 4.0)])
Ws = [(pz[0] * 25, pz[1]), (pa[0] * 25, pa[1]), (pt[0] * 18, pt[1])]
Nv = sum(w for w, _ in Ws); Ms = sum(w * x for w, x in Ws)
cmp('msN', Nv); cmp('msMs', Ms)
cmp('msv1', 1.8 * Mo); cmp('msv2', 0.9 * Ms)
assert 1.8 * Mo <= 0.9 * Ms
ds = 2 / 3 * 33.0
cmp('msd', ds); cmp('msRd', Nv * math.tan(math.radians(ds)) / 1.5)
assert E <= Nv * math.tan(math.radians(ds)) / 1.5 and E > 0.1 * Nv

# preguntas de opción: la marcada como correcta
OPS = {e['id']: [(p['id'], [o['t'] for o in p['op']['ops'] if o['ok']][0]) for p in e['pasos'] if p['op']] for e in D['ejercicios'] if e.get('grupo') == 'sen'}
esper = {'zsen': [('zs2', 'Sí'), ('zs4', 'Sí')], 'psen': [('ps4', 'Sí')], 'msen': [('ms3', 'No'), ('ms4', 'No')]}
for k, v in esper.items():
    good = OPS[k] == v; ok += good; bad += (not good); print('%-6s opciones %s %s' % ('ok' if good else 'DIF', k, OPS[k]))
print('\nAuditoría de los ejercicios sencillos: %d correctas, %d diferencias' % (ok, bad))
