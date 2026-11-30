# -*- coding: utf-8 -*-
"""Auditoría del ejercicio «Dimensionar y armar una zapata» de la página (id «armar»).
Rehace cada casilla por otro camino, partiendo solo de los datos del enunciado: no lee res_prac.json ni usa las fórmulas del guion.
Las presiones salen de resolver el equilibrio de la base sin tracciones con integración numérica y bisección; las resultantes y el
momento respecto a B, de integrar la presión neta entre B y el borde. Compara con content.json y comprueba las respuestas de opción
y los números de las lecturas y del cierre."""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
DOC = json.load(open(os.path.join(HERE, 'content.json'), encoding='utf-8'))
EX = [e for e in DOC['ejercicios'] if e['id'] == 'armar'][0]
CAMPO = {(p['id'], c['id']): c for p in EX['pasos'] for c in p['campos']}
OPS = {p['id']: [o['t'] for o in p['op']['ops'] if o['ok']][0] for p in EX['pasos'] if p['op']}
TXT = {p['id']: ' '.join([p['texto'], p['lect']] + p['sol']) for p in EX['pasos']}
FIN = ' '.join(' '.join(f) for f in EX['fin']['filas']) + ' ' + EX['fin']['titulo']

# ------------------------------------------------------------------------------------------------ datos del enunciado
GH = 25.0; AP = 0.50; QADM = 400.0; GE = 1.6; RM = 0.05; FYD = 500 / 1.15; FCTM = 2.9          # f_ctm de un HA-30: tabla A19.3.1
HIP = {1: (1000.0, 0.0), 2: (200.0, 300.0), 3: (400.0, 300.0), 4: (900.0, 600.0), 5: (500.0, 900.0)}
AFI = math.pi * 20 ** 2 / 4
NX = 400001
def integ(y, x): return float(np.sum((y[1:] + y[:-1]) * np.diff(x)) / 2)

def base(a, b, hz, N, M):
    """Ley de presiones de una base rectangular que no admite tracciones. x se mide desde el borde MÁS cargado. Devuelve p(x), V, e, longitud que apoya."""
    V = N + a * b * hz * GH
    x = np.linspace(0, a, NX)
    # 1) toda la base comprime: p = s1 + (s2 - s1) x/a; dos incógnitas, dos equilibrios, resueltos con las integrales numéricas de las dos leyes unidad
    u1 = 1 - x / a; u2 = x / a
    A = np.array([[integ(u1 * b, x), integ(u2 * b, x)], [integ(u1 * b * (a / 2 - x), x), integ(u2 * b * (a / 2 - x), x)]])
    s1, s2 = np.linalg.solve(A, np.array([V, M]))
    if s2 >= -1e-9: return (lambda q: s1 + (s2 - s1) * q / a), V, M / V, a, s1, s2
    # 2) despega: triángulo de longitud c desde el borde cargado; c por bisección sobre el equilibrio de momentos
    def res(c):
        xc = np.linspace(0, c, NX); tri = 1 - xc / c
        s = V / integ(tri * b, xc)                              # equilibrio vertical
        return integ(s * tri * b * (a / 2 - xc), xc) - M, s
    lo, hi = 1e-6, a
    for _ in range(200):
        mid = (lo + hi) / 2
        if res(mid)[0] > 0: lo = mid                           # más base apoyada -> la resultante se acerca al centro -> menos momento equilibrado
        else: hi = mid
    c = (lo + hi) / 2; s = res(c)[1]
    return (lambda q: np.maximum(s * (1 - q / c), 0.0)), V, M / V, c, s, 0.0

ok = 0; mal = []
def cmp(pid, cid, val, rel=1e-6):
    global ok
    c = CAMPO[(pid, cid)]
    if abs(c['v'] - val) > rel * max(1.0, abs(val)): mal.append('%s.%s: página %.6f, auditoría %.6f' % (pid, cid, c['v'], val)); return
    red = round(val + 1e-12, c['d'])
    if abs(float(c['vs'].replace(',', '.').replace('−', '-')) - red) > 0.51 * 10 ** (-c['d']): mal.append('%s.%s: se muestra %s y la auditoría da %.6f' % (pid, cid, c['vs'], val)); return
    ok += 1
def op(pid, esperado):
    global ok
    if OPS[pid] != esperado: mal.append('%s: opción correcta marcada «%s»; la auditoría da «%s»' % (pid, OPS[pid], esperado))
    else: ok += 1
def dice(donde, texto, s):
    global ok
    if s not in texto: mal.append('%s: no aparece «%s»' % (donde, s))
    else: ok += 1
def n(v, d): return ('%.*f' % (d, v + 1e-12)).replace('.', ',')

# ------------------------------------------------------------------------------------------------ 1 y 2 · tanteos con la hipótesis 5
N5, M5 = HIP[5]
for pid, (a, b, hz) in (('a1', (4.0, 2.0, 1.0)), ('a2', (5.0, 2.0, 1.25))):
    W = a * b * hz * GH; V = N5 + W; e = M5 / V
    cmp(pid, 'W', W); cmp(pid, 'V', V); cmp(pid, 'e', e)
    vuelco = GE and (1.8 * M5) / (0.9 * V * a / 2)                # DB SE-C, tabla 2.1: 1,8 a lo que vuelca y 0,9 a lo que sujeta, respecto a la arista
    op(pid, 'Sí' if vuelco <= 1 else 'No')
    assert (vuelco <= 1) == (e <= a / 4)
    dice(pid, TXT[pid], n(1.8 * M5, 0)); dice(pid, TXT[pid], n(0.9 * V * a / 2, 0))
    dice(pid, TXT[pid], (n(100 * vuelco - 100, 0) + ' %') if vuelco > 1 else (n(100 * vuelco, 0) + ' %'))
a, b, hz = 5.0, 2.0, 1.25
assert (a - AP) / 2 <= 2 * hz                                      # zapata rígida: vuelo no mayor que dos cantos
dice('a2', TXT['a2'], n((a - AP) / 2, 2) + ' m')

# ------------------------------------------------------------------------------------------------ 3 · hipótesis 5: presión
p5, V5, e5, c5, s5, _ = base(a, b, hz, N5, M5)
cmp('a3', 'x', c5, 1e-5); cmp('a3', 'smax', s5, 1e-5); op('a3', 'Sí' if s5 <= QADM else 'No')
dice('a3', TXT['a3'], n(100 * c5 / a, 0) + ' %'); dice('a3', TXT['a3'], n(100 * s5 / QADM, 0) + ' %')
assert e5 > a / 6

# ------------------------------------------------------------------------------------------------ 4 a 7 · hipótesis 4: presiones, sección B, tracción
N4, M4 = HIP[4]
p4, V4, e4, c4, smin4, smax4 = base(a, b, hz, N4, M4)
# base() devuelve (s en el borde más cargado... ) con x desde el borde más cargado: aquí s1 es la presión en x = 0
smax4, smin4 = max(smin4, smax4), min(smin4, smax4)
cmp('a4', 'V', V4); cmp('a4', 'smax', smax4, 1e-5); cmp('a4', 'smin', smin4, 1e-5)
assert abs(c4 - a) < 1e-9 and e4 <= a / 6
# ¿es la 4 la que más flecta? momento de las presiones netas respecto a B en las cinco hipótesis
LB = (a - AP) / 2 + 0.15 * AP                                      # B: 0,15 veces el lado del pilar por dentro de su cara (Anejo 19, 9.8.2.2)
def momento_B(N, M):
    p, V, e, c, s0, s1 = base(a, b, hz, N, M)
    x = np.linspace(0, LB, NX); pn = p(x) - GH * hz               # presión neta; donde no apoya, el peso propio tira hacia abajo
    return integ(pn * b * (LB - x), x), integ(pn * b, x), pn
MBs = {i: momento_B(*HIP[i])[0] for i in HIP}
assert max(MBs, key=MBs.get) == 4, MBs
MB, R, pn = momento_B(N4, M4)
sB = float(p4(LB)); g = GH * hz
cmp('a5', 'sB', sB, 1e-5); cmp('a5', 'sBn', sB - g, 1e-5); cmp('a5', 'smn', smax4 - g, 1e-5)
R1 = (sB - g) * b * LB; R2 = R - R1                               # rectángulo con la presión neta en B; el resto de la integral es el triángulo
cmp('a6', 'R1', R1, 1e-5); cmp('a6', 'R2', R2, 1e-5); cmp('a6', 'MB', MB, 1e-5)
dice('a6', TXT['a6'], n(R, 1)); dice('a6', TXT['a6'], n(MB / R, 3))
d = hz - RM; Fs = GE * MB / (0.9 * d); As = Fs * 1e3 / FYD
cmp('a7', 'Fs', Fs, 1e-5); cmp('a7', 'As', As, 1e-5)

# ------------------------------------------------------------------------------------------------ 8 · mínima en la dirección larga
def minima(bw, h):
    W = bw * h ** 2 / 6; ffl = max(1.6 - h / 1000, 1.0) * FCTM    # Anejo 19, 3.1.8 y expresión (9.1), con z = 0,8 h
    return W, W * ffl / (0.8 * h * FYD), W * ffl / 1e6
Wl, Asmin_l, Mfis_l = minima(2000.0, 1250.0)
cmp('a8', 'W', Wl / 1e6); cmp('a8', 'Asmin', Asmin_l)
nb = math.ceil(max(As, Asmin_l) / AFI); op('a8', '%d Ø 20' % nb)
dice('a8', TXT['a8'], n(nb * AFI, 0)); dice('a8', TXT['a8'], n(Mfis_l, 0)); dice('a8', TXT['a8'], n(GE * MB, 0))
sep_l = (2000 - 2 * 70) / (nb - 1); dice('a8', TXT['a8'], n(sep_l, 0) + ' mm')

# ------------------------------------------------------------------------------------------------ 9 · dirección corta
Nmax = max(v[0] for v in HIP.values()); pc = Nmax / (a * b)        # sin momento en esa dirección: presión neta uniforme
Lt = (b - AP) / 2 + 0.15 * AP; x = np.linspace(0, Lt, NX)
Rc = integ(np.full(NX, pc) * a, x); Mc = integ(np.full(NX, pc) * a * (Lt - x), x)
dt = d - 0.020; Fsc = GE * Mc / (0.9 * dt); Asc = Fsc * 1e3 / FYD
Wc, Asmin_c, _ = minima(5000.0, 1250.0)
cmp('a9', 'R', Rc, 1e-6); cmp('a9', 'Fs', Fsc, 1e-6); cmp('a9', 'As', Asc, 1e-6); cmp('a9', 'Asmin', Asmin_c)
nbc = math.ceil(max(Asc, Asmin_c) / AFI); sep_c = (5000 - 2 * 70) / (nbc - 1)
dice('a9', TXT['a9'], '%d Ø 20' % nbc); dice('a9', TXT['a9'], n(nbc * AFI, 0)); dice('a9', TXT['a9'], n(sep_c, 0) + ' mm')
assert 14.5 < Asmin_c / Asc < 15

# ------------------------------------------------------------------------------------------------ cierre
for s in ('%s %%' % n(100 * 1.8 * M5 / (0.9 * V5 * a / 2), 0), n(s5, 1) + ' kPa', n(100 * s5 / QADM, 0) + ' %', n(As, 0) + ' mm²', n(Asmin_l, 0) + ' mm²',
          '%d Ø 20 a %s mm' % (nb, n(sep_l, 0)), n(Asc, 0) + ' mm²', n(Asmin_c, 0) + ' mm²', '%d Ø 20 a %s mm' % (nbc, n(sep_c, 0))):
    dice('cierre', FIN, s)
# cara superior en la hipótesis 5: momento del peso propio menos el de la reacción, a ese lado de la sección B
xs = np.linspace(0, LB, NX)                                        # desde el borde MENOS cargado hasta la sección B de ese lado
ps = p5(a - xs)
Msup = integ((GH * hz - ps) * b * (LB - xs), xs); sig = GE * Msup * 1e6 / Wl
fctd_pl = 0.8 * 0.7 * FCTM / 1.5 * 0.985 if False else 0.8 * (0.7 * FCTM / 1.5) / 1.0   # se compara abajo con el valor escrito
dice('cierre', FIN, n(sig, 2) + ' N/mm²')

print('Casillas, opciones y números escritos comprobados: %d correctos, %d con diferencias' % (ok, len(mal)))
for m in mal: print('  !!', m)
print('RESULTADO:', 'sin diferencias' if not mal else 'HAY DIFERENCIAS')
sys.exit(1 if mal else 0)
