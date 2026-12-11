# -*- coding: utf-8 -*-
"""Auditoría del simulacro por otro camino. No lee res_sim.json ni usa las fórmulas cerradas de calc_sim.py: parte de los datos del enunciado y
resuelve por integración numérica y equilibrio (presiones bajo la zapata y el muro, rozamiento y tensiones a lo largo del pilote, empujes),
por bisección (diámetro mínimo, longitud del pilote, fibra neutra del alzado) y por geometría de polígonos (pesos y centros de gravedad del muro).
Compara con cada casilla de content.json, con cada pregunta de opción y con las cifras sueltas de los comentarios y los cierres."""
import json, math, os, re
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, 'content.json')))
EX = {e['id']: e for e in D['ejercicios']}
def campo(ex, paso, cid):
    p = [q for q in EX[ex]['pasos'] if q['id'] == paso][0]
    return [c for c in p['campos'] if c['id'] == cid][0]
def opok(ex, paso):
    p = [q for q in EX[ex]['pasos'] if q['id'] == paso][0]
    return [o['t'] for o in p['op']['ops'] if o['ok']][0]
nok = 0; dif = []
def cmp(ex, paso, cid, val, rel=2e-4):
    global nok
    c = campo(ex, paso, cid)
    if abs(c['v'] - val) <= rel * max(1e-9, abs(val)): nok += 1
    else: dif.append('%s.%s.%s: guion %.6g, auditoría %.6g' % (ex, paso, cid, c['v'], val))
    # el valor oficial redondeado que ve el alumno
    r = float(c['vs'].replace(',', '.').replace('−', '-'))
    if abs(r - val) > 0.5 * 10 ** (-c['d']) + 1e-9 + rel * abs(val): dif.append('%s.%s.%s: redondeo oficial %s frente a %.6g' % (ex, paso, cid, c['vs'], val))
def op(ex, paso, esperado):
    global nok
    if opok(ex, paso).startswith(esperado): nok += 1
    else: dif.append('%s.%s: la opción marcada como correcta es «%s», la auditoría da «%s»' % (ex, paso, opok(ex, paso), esperado))
def texto(ex):
    """Todo el texto visible del ejercicio (sin fórmulas TeX ni dibujos), para buscar cifras sueltas."""
    out = []
    def w(o, k=None):
        if isinstance(o, str): out.append(o)
        elif isinstance(o, list): [w(x) for x in o]
        elif isinstance(o, dict): [w(v, kk) for kk, v in o.items() if kk not in ('fig', 'id', 'c')]
    w(EX[ex]); return ' '.join(out)
def dice(ex, frag, que):
    global nok
    if frag in texto(ex): nok += 1
    else: dif.append('%s: no encuentro «%s» (%s)' % (ex, frag, que))
def n(v, d=1):
    s = ('%.' + str(d) + 'f') % (abs(v) + 1e-9); return ('−' if v < 0 else '') + s.replace('.', ',')
fyd = 500 / 1.15; fcd = 30 / 1.5; fctm = 2.9

# =============================================================================================== ZAPATA
N, M, qadm, ap, gh, gE = 1100.0, 300.0, 250.0, 0.40, 25.0, 1.6
def base(a, h, conW=True):
    """Ley lineal de presiones bajo una base cuadrada a×a que equilibra la carga vertical y el momento: se resuelve con cuadratura (no con Navier)."""
    V = N + (a * a * h * gh if conW else 0.0)
    x = (np.arange(200000) + 0.5) / 200000 * a - a / 2; dA = a * (a / 200000)
    A = np.array([[np.sum(np.ones_like(x)) * dA, np.sum(x) * dA], [np.sum(x) * dA, np.sum(x * x) * dA]])
    p0, k = np.linalg.solve(A, np.array([V, M]))
    return V, p0, k, (lambda xx: p0 + k * xx)
V1, p0, k, p1 = base(2.40, 0.50)
cmp('zsim', 'z1', 'W', 2.4 ** 2 * 0.5 * gh); cmp('zsim', 'z1', 'V', V1); cmp('zsim', 'z1', 'smax', p1(1.2)); op('zsim', 'z1', 'No' if p1(1.2) > qadm else 'Sí')
a, h = 2.80, 0.60
assert abs(h - (a - ap) / 2 / 2) < 1e-12 and abs(0.5 - (2.4 - ap) / 4) < 1e-12              # canto = mitad del vuelo, en los dos tanteos
V2, p0, k, p2 = base(a, h)
cmp('zsim', 'z2', 'W', a * a * h * gh); cmp('zsim', 'z2', 'V', V2); cmp('zsim', 'z2', 'e', M / V2); cmp('zsim', 'z2', 'a6', a / 6)
op('zsim', 'z2', 'Sí' if p2(-a / 2) >= 0 else 'No')                                           # sin despegue ⇔ la ley lineal no da tracciones
cmp('zsim', 'z3', 'smax', p2(a / 2)); cmp('zsim', 'z3', 'smin', p2(-a / 2)); op('zsim', 'z3', 'Sí' if p2(a / 2) <= qadm else 'No')
xB = ap / 2 - 0.15 * ap; L = a / 2 - xB                                                      # sección B: 0,15·a_pilar por dentro de la cara
_, q0, kq, pn = base(a, h, conW=False)                                                       # presiones netas = las del axil y el momento, sin el peso
cmp('zsim', 'z4', 'sB', p2(xB)); cmp('zsim', 'z4', 'sBn', pn(xB)); cmp('zsim', 'z4', 'smn', pn(a / 2))
assert abs((p2(xB) - pn(xB)) - gh * h) < 1e-6
xs = xB + (np.arange(400000) + 0.5) / 400000 * L; dx = L / 400000
Rtot = float(np.sum(pn(xs)) * a * dx); MB = float(np.sum(pn(xs) * (xs - xB)) * a * dx)
R1 = pn(xB) * a * L; R2 = Rtot - R1
cmp('zsim', 'z5', 'R1', R1); cmp('zsim', 'z5', 'R2', R2); cmp('zsim', 'z5', 'MB', MB)
d = h - 0.05; As = gE * MB * 1e6 / (0.9 * d * 1e3 * fyd)
cmp('zsim', 'z6', 'Fs', As * fyd / 1e3); cmp('zsim', 'z6', 'As', As)
I = a * 1e3 * (h * 1e3) ** 3 / 12; Mfis = fctm * I / (h * 1e3 / 2); Asmin = Mfis / (0.8 * h * 1e3 * fyd)      # h = 600 mm: f_ctm,fl = f_ctm
assert max((1.6 - h) * fctm, fctm) == fctm
cmp('zsim', 'z7', 'Wm', I / (h * 1e3 / 2) / 1e6); cmp('zsim', 'z7', 'Asmin', Asmin)
A20 = math.pi * 10 ** 2; nb = next(i for i in range(1, 60) if i * A20 >= max(As, Asmin)); op('zsim', 'z7', '%d Ø 20' % nb)
# cifras sueltas
dice('zsim', 'Se pasa un %s %%' % n(100 * p1(1.2) / qadm - 100, 0), 'exceso del primer tanteo')
dice('zsim', 'trabaja al %s %%' % n(100 * p2(a / 2) / qadm, 0), 'aprovechamiento del terreno')
dice('zsim', 'el momento mayorado, %s kN·m, supera al que fisura la sección, %s kN·m' % (n(gE * MB, 0), n(Mfis / 1e6, 0)), 'momento de fisuración')
dice('zsim', 'Las 11 barras quedan a %s mm' % n((a * 1e3 - 100) / (nb - 1), 0), 'separación')
pu = N / a ** 2; As2 = gE * (pu * L * a) * (L / 2) * 1e6 / (0.9 * (d - 0.02) * 1e3 * fyd); nb2 = next(i for i in range(1, 60) if i * A20 >= max(As2, Asmin))
dice('zsim', 'la presión neta es uniforme, %s kPa, el cálculo pide %s mm² y bastan %d Ø 20' % (n(pu, 1), n(As2, 0), nb2), 'dirección perpendicular')
dice('zsim', 'La reacción neta sobre el vuelo es %s kN y actúa a %s m de B' % (n(Rtot, 1), n(MB / Rtot, 3)), 'reacción y brazo')
dice('zsim', '%s mm² de cálculo y %s mm² de mínima: 11 Ø 20 a %s mm' % (n(As, 0), n(Asmin, 0), n((a * 1e3 - 100) / (nb - 1), 0)), 'cierre')
dice('zsim', '√' if False else 'sin despegue (e = %s m ≤ %s m) y %s kPa, el %s %% de la admisible' % (n(M / V2, 3), n(a / 6, 3), n(p2(a / 2), 1), n(100 * p2(a / 2) / qadm, 0)), 'cierre')

# =============================================================================================== PILOTE
Q, tope, D0, L0, gR = 2000.0, 5000.0, 0.65, 14.0, 3.0
CAP = [(0.0, 3.0, 4.0, 17.0, 20.0), (3.0, 9.0, 14.0, 19.0, 26.0), (9.0, 1e9, 36.0, 20.0, 34.0)]      # techo, fondo (profundidades), N, γ, φ′
NF, gw = 3.0, 10.0
def capa(z): return next(c for c in CAP if c[0] <= z < c[1])
area = lambda Dm: math.pi * (Dm / 2) ** 2
cmp('psim', 'p1', 'sig', Q / area(D0) / 1000)
lo, hi = 0.1, 3.0
for _ in range(80):
    mid = (lo + hi) / 2
    if Q / area(mid) > tope: lo = mid
    else: hi = mid
cmp('psim', 'p1', 'Dmin', hi); op('psim', 'p1', 'No' if Q / area(D0) > tope else 'Sí')
serie = [0.65, 0.75, 0.85, 1.00]; Dm = next(x for x in serie if Q / area(x) <= tope); assert Dm == 0.75
per = 2 * math.pi * Dm / 2; A = area(Dm)
dz = 0.001
def malla(Lp): return (np.arange(int(round(Lp / dz))) + 0.5) * dz
def spt(Lp):
    z = malla(Lp); tau = np.array([2.5 * capa(x)[2] for x in z]); S = float(np.sum(tau) * dz)
    zona = np.concatenate([np.arange(Lp - 6 * Dm, Lp, dz), np.arange(Lp, Lp + 3 * Dm, dz)]); Nm = float(np.mean([capa(max(x, 0.0))[2] for x in zona]))
    qp = 0.2 * Nm * 1000; return S, per * S, qp, qp * A, (qp * A + per * S) / gR
S14, Rf14, qp14, Rp14, Rcd14 = spt(L0)
cmp('psim', 'p2', 'S', S14, 5e-4); cmp('psim', 'p2', 'Rfk', Rf14, 5e-4)
cmp('psim', 'p3', 'd6', 6 * Dm); cmp('psim', 'p3', 'qp', qp14 / 1000, 5e-4); cmp('psim', 'p3', 'Rpk', Rp14, 5e-4); cmp('psim', 'p3', 'Rcd', Rcd14, 5e-4)
op('psim', 'p3', 'Sí' if Rcd14 >= Q else 'No')
lo, hi = L0, 40.0
for _ in range(40):
    mid = (lo + hi) / 2
    if spt(mid)[4] >= Q: hi = mid
    else: lo = mid
Lmin = hi; Snec = (gR * Q - Rp14) / per
cmp('psim', 'p4', 'Sn', Snec, 5e-4); cmp('psim', 'p4', 'L3', Lmin - 9.0, 1e-3)
Rcd20 = spt(20.0)[4]; assert Rcd20 >= Q > spt(19.5)[4]                                   # 20,0 m vale y 19,5 m no
def analitico(Lp):
    z = malla(Lp); gef = np.array([capa(x)[3] - (gw if x > NF else 0.0) for x in z]); sv = np.cumsum(gef) * dz - gef * dz / 2
    tau = sv * 0.75 * 1.0 * np.tan(np.radians([capa(x)[4] for x in z]))
    Sc = [float(np.sum(tau[(z >= c[0]) & (z < c[1])]) * dz) for c in CAP]
    svp = float(np.sum(gef) * dz)
    Nq = lambda ph: (1 + math.sin(math.radians(ph))) / (1 - math.sin(math.radians(ph))) * math.exp(math.pi * math.tan(math.radians(ph)))
    pas = float(np.mean([Nq(capa(x)[4]) for x in np.arange(Lp - 6 * Dm, Lp, dz)])); act = float(np.mean([Nq(capa(x)[4]) for x in np.arange(Lp, Lp + 3 * Dm, dz)]))
    Nqm = (pas + act) / 2; qp = 2.5 * svp * Nqm
    return dict(sv=lambda zz: float(np.interp(zz, z, sv)), svp=svp, Sc=Sc, Rfk=per * sum(Sc), Nq=Nqm, qp=qp, Rpk=qp * A, Rcd=(qp * A + per * sum(Sc)) / gR, tmax=float(tau.max()))
an = analitico(L0)
cmp('psim', 'p5', 's3', an['sv'](3.0), 1e-3); cmp('psim', 'p5', 's9', an['sv'](9.0), 1e-3); cmp('psim', 'p5', 'sp', an['svp'], 1e-3)
cmp('psim', 'p6', 'SI', an['Sc'][0], 1e-3); cmp('psim', 'p6', 'SII', an['Sc'][1], 1e-3); cmp('psim', 'p6', 'SIII', an['Sc'][2], 1e-3); cmp('psim', 'p6', 'Rfk', an['Rfk'], 1e-3)
cmp('psim', 'p7', 'Nq', an['Nq'], 1e-3); cmp('psim', 'p7', 'qp', an['qp'] / 1000, 1e-3); cmp('psim', 'p7', 'Rpk', an['Rpk'], 1e-3); cmp('psim', 'p7', 'Rcd', an['Rcd'], 1e-3)
op('psim', 'p7', 'Sí' if an['Rcd'] >= Q else 'No')
assert an['tmax'] <= 120 and an['qp'] <= 20000 and max(c[2] for c in CAP) <= 50              # topes del DB SE-C
dice('psim', 'la tensión baja a %s MPa' % n(Q / A / 1000, 2), 'tensión con Ø 0,75')
dice('psim', 'área %s m² y perímetro %s m' % (n(A, 4), n(per, 3)), 'área y perímetro')
dice('psim', 'El terreno da %s kN y hacen falta 3 · 2000 = 6000 kN: faltan %s kN' % (n(gR * Rcd14, 0), n(gR * Q - gR * Rcd14, 0)), 'lo que falta')
dice('psim', 'La punta baja hasta la cota −%s' % n(Lmin, 1), 'cota mínima por el SPT')
dice('psim', '$R_{cd} = %s$ kN' % n(Rcd20, 0), 'R_cd con 20,0 m')
t9 = an['sv'](9.0 - 1e-9) * 0.75 * math.tan(math.radians(26)); assert t9 <= 100
dice('psim', 'El rozamiento llega a %s kPa en la punta, por debajo del tope de 120 kPa de los suelos granulares, y a %s kPa al pie del estrato II' % (n(an['tmax'], 1), n(t9, 1)), 'rozamiento máximo')
dice('psim', '(%s frente a %s kN)' % (n(Rf14, 0), n(an['Rfk'], 0)), 'fuste SPT frente a analítico')
dice('psim', '(%s frente a %s MPa)' % (n(an['qp'] / 1000, 1), n(qp14 / 1000, 1)), 'punta analítico frente a SPT')
dice('psim', 'suma %s kN · hacen falta 6000 kN' % n(gR * Rcd20, 0), 'barra de 20,0 m')
dice('psim', 'suma %s kN · hacen falta 6000 kN' % n(gR * an['Rcd'], 0), 'barra del analítico')

# =============================================================================================== MURO
H, ha, hz, ea, pun, tal, g, phi, q, gc, phib, sadm = 5.0, 4.4, 0.6, 0.40, 0.80, 2.60, 19.0, 32.0, 10.0, 25.0, 36.0, 150.0
B = pun + ea + tal
KA = (1 - math.sin(math.radians(phi))) / (1 + math.sin(math.radians(phi)))                   # Rankine, otra forma de la misma expresión
zz = (np.arange(500000) + 0.5) / 500000 * H; dzz = H / 500000
Et = float(np.sum(KA * g * zz) * dzz); Eq = float(np.sum(KA * q * np.ones_like(zz)) * dzz)
Md = float(np.sum(KA * (g * zz + q) * (H - zz)) * dzz)
cmp('msim', 'm1', 'KA', KA); cmp('msim', 'm1', 'Et', Et); cmp('msim', 'm1', 'Eq', Eq)
cmp('msim', 'm2', 'T', Et + Eq); cmp('msim', 'm2', 'Md', Md)
def poli(pts, gam):
    """Área y centro de gravedad (x) de un polígono, por la fórmula del cordón: peso y momento respecto a O (x = 0)."""
    Aa = 0.0; Cx = 0.0
    for i in range(len(pts)):
        x0, y0 = pts[i]; x1, y1 = pts[(i + 1) % len(pts)]; c = x0 * y1 - x1 * y0; Aa += c; Cx += (x0 + x1) * c
    Aa /= 2; Cx /= 6 * Aa; return abs(Aa) * gam, Cx
PZ = poli([(0, 0), (B, 0), (B, hz), (0, hz)], gc); PA = poli([(pun, hz), (pun + ea, hz), (pun + ea, H), (pun, H)], gc); PT = poli([(pun + ea, hz), (B, hz), (B, H), (pun + ea, H)], g)
Nv = PZ[0] + PA[0] + PT[0]; Ms = PZ[0] * PZ[1] + PA[0] * PA[1] + PT[0] * PT[1]
cmp('msim', 'm3', 'N', Nv); cmp('msim', 'm3', 'Ms', Ms)
cmp('msim', 'm4', 'v1', 1.8 * Md); cmp('msim', 'm4', 'v2', 0.9 * Ms); op('msim', 'm4', 'No' if 1.8 * Md <= 0.9 * Ms else 'Sí')
ds = 2 * phib / 3; Rd = Nv * math.tan(math.radians(ds)) / 1.5
cmp('msim', 'm5', 'ds', ds); cmp('msim', 'm5', 'Rd', Rd); op('msim', 'm5', 'No' if Et + Eq <= Rd else 'Sí')
Mc = Nv * B / 2 - (Ms - Md)                                                                   # momento respecto al centro de la base
smax = Nv / B + 6 * Mc / B ** 2; smin = Nv / B - 6 * Mc / B ** 2
cmp('msim', 'm6', 'xR', (Ms - Md) / Nv); cmp('msim', 'm6', 'e', Mc / Nv); cmp('msim', 'm6', 'smax', smax); cmp('msim', 'm6', 'smin', smin)
op('msim', 'm6', 'Sí' if smax <= sadm and smin >= 0 else 'No')
za = (np.arange(500000) + 0.5) / 500000 * ha; MEd = 1.6 * float(np.sum(KA * (g * za + q) * (ha - za)) * ha / 500000)
dd = 350.0; lo, hi = 0.0, 0.617 * dd
for _ in range(80):
    mid = (lo + hi) / 2
    if 0.8 * mid * 1000 * fcd * (dd - 0.4 * mid) < MEd * 1e6: lo = mid
    else: hi = mid
x = hi; Asm = 0.8 * x * 1000 * fcd / fyd
cmp('msim', 'm7', 'MEd', MEd); cmp('msim', 'm7', 'x', x); cmp('msim', 'm7', 'As', Asm)
A16 = math.pi * 8 ** 2; A12 = math.pi * 6 ** 2; ops = [('Ø 12 a 100 mm', A12 / 0.10), ('Ø 16 a 200 mm', A16 / 0.20), ('Ø 16 a 150 mm', A16 / 0.15)]
validas = [o for o in ops if o[1] >= Asm]; assert len(validas) == 1; op('msim', 'm7', validas[0][0])
xd = validas[0][1] * fyd / (0.8 * 1000 * fcd); MRd = validas[0][1] * fyd * (dd - 0.4 * xd) / 1e6
Asminm = (max((1.6 - ea) * fctm, fctm) * 1000 * (ea * 1e3) ** 2 / 6) / (0.8 * ea * 1e3 * fyd)
assert KA > 0.25 and (Et + Eq) > 0.1 * Nv and Asm > Asminm
dice('msim', 'el momento resistente es %s kN·m/m: la sección trabaja al %s %%. La mínima, %s mm²/m' % (n(MRd, 1), n(100 * MEd / MRd, 0), n(Asminm, 0)), 'alzado')
dice('msim', 'El vuelco está al %s %%' % n(100 * 1.8 * Md / (0.9 * Ms), 0), 'vuelco'); dice('msim', 'El deslizamiento está al %s %%' % n(100 * (Et + Eq) / Rd, 0), 'deslizamiento')
dice('msim', 'El empuje es el %s %% de la carga vertical' % n(100 * (Et + Eq) / Nv, 0), 'T/N')
dice('msim', 'el %s %% de la admisible' % n(100 * smax / sadm, 0), 'presión')
dice('msim', 'La sobrecarga añade un %s %% al empuje de las tierras' % n(100 * Eq / Et, 0), 'sobrecarga')
dice('msim', 'La sobrecarga es el %s %% del empuje, pero el %s %% del momento volcador' % (n(100 * Eq / (Et + Eq), 0), n(100 * (Eq * H / 2) / Md, 0)), 'peso de la sobrecarga')
dice('msim', 'son el %s %% del peso y el %s %% del momento que sujeta' % (n(100 * PT[0] / Nv, 0), n(100 * PT[0] * PT[1] / Ms, 0)), 'tierras sobre el talón')
for nom, ar in ops: dice('msim', '%s (%s mm²/m)' % (nom, n(ar, 0)), 'área de la opción')

ncas = sum(len(p['campos']) for e in D['ejercicios'] for p in e['pasos']); nop = sum(1 for e in D['ejercicios'] for p in e['pasos'] if p['op'])
print('Casillas del guion: %d · preguntas de opción: %d' % (ncas, nop))
print('Comprobaciones correctas: %d · diferencias: %d' % (nok, len(dif)))
for x in dif: print('   ', x)
assert nok >= ncas + nop
