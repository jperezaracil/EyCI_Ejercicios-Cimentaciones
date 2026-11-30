# -*- coding: utf-8 -*-
"""Auditoría de la página por otro camino. No usa res_prac.json ni las fórmulas del guion: parte solo de los datos de los
enunciados y obtiene cada resultado integrando numéricamente o resolviendo el equilibrio, y lo compara con el valor que
la página da por bueno en cada casilla (content.json). También contrasta las constantes que los dibujos llevan escritas."""
import json, math, os, re
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
DOC = json.load(open(os.path.join(HERE, 'content.json')))
DOC['ejercicios'] = [e for e in DOC['ejercicios'] if e['id'] in ('zapata', 'pilote', 'muro')]      # los de hormigón los audita audit_h.py; la zapata de dimensionar y armar, audit_z2.py; el pilote por el método analítico, audit_pa.py
CAMPO = {(ex['id'], p['id'], c['id']): c for ex in DOC['ejercicios'] for p in ex['pasos'] for c in p['campos']}
vistos = set(); filas = []; malas = 0
def cmp(ex, paso, campo, valor, rel=2e-6, nota=''):
    """valor: el obtenido aquí. Debe coincidir con el de la página (rel) y, en todo caso, caer dentro del margen que la página acepta."""
    global malas
    c = CAMPO[(ex, paso, campo)]; vistos.add((ex, paso, campo))
    d = abs(valor - c['v']); ok = d <= rel * max(1.0, abs(c['v'])) and d <= c['tol']
    if not ok: malas += 1
    filas.append(('%s.%s.%s' % (ex, paso, campo), valor, c['v'], c['vs'], c['u'], 'ok' if ok else 'DIFERENCIA', nota))

def trapz(y, x): return float(np.sum((y[1:] + y[:-1]) * np.diff(x)) / 2.0)

# ====================================================================================================== ZAPATA
a, b, h, gh, N = 3.0, 2.0, 0.75, 25.0, 145.0
W = a * b * h * gh; V = N + W
cmp('zapata', 'z1', 'W', W); cmp('zapata', 'z1', 'V', V)

def contacto(L, ancho, Vz, Mz, n=200001):
    """Ley lineal sin tracciones que equilibra Vz y Mz (respecto al centro) en una base de largo L. Se resuelve por bisección
    sobre la longitud comprimida y se comprueba integrando la ley. Devuelve (smax, smin, x)."""
    s = np.linspace(-L / 2, L / 2, n)
    def ley(p0, k): return np.maximum(p0 + k * s, 0.0)
    # prueba: toda la base comprimida (dos ecuaciones lineales)
    A = np.array([[L, 0.0], [0.0, L ** 3 / 12.0]]) * ancho
    p0, k = np.linalg.solve(A, np.array([Vz, Mz]))
    if p0 - abs(k) * L / 2 >= -1e-12:
        p = ley(p0, k); assert abs(trapz(p, s) * ancho - Vz) < 1e-6 * Vz and abs(trapz(p * s, s) * ancho - Mz) < 1e-6 * max(Vz, abs(Mz))
        return float(p0 + abs(k) * L / 2), float(p0 - abs(k) * L / 2), L
    # despegue: triángulo de base x pegado al borde cargado; se busca x para que el momento sea Mz
    def res(x):
        smax = 2 * Vz / (x * ancho); p = np.where(s >= L / 2 - x, smax * (s - (L / 2 - x)) / x, 0.0)
        return trapz(p * s, s) * ancho - Mz, smax, p
    lo, hi = 1e-6, L
    for _ in range(200):
        mid = (lo + hi) / 2
        if res(mid)[0] > 0: lo = mid                 # cuanto más corta la zona comprimida, más momento
        else: hi = mid
    x = (lo + hi) / 2; r, smax, p = res(x)
    assert abs(trapz(p, s) * ancho - Vz) < 2e-5 * Vz
    return float(smax), 0.0, float(x)

s0 = contacto(a, b, V, 0.0)[0]; cmp('zapata', 'z2', 's0', s0)
smax3, smin3, x3 = contacto(a, b, V, 80.0)
cmp('zapata', 'z3', 'e', 80.0 / V); cmp('zapata', 'z3', 'smax', smax3, 5e-6); cmp('zapata', 'z3', 'smin', smin3, 5e-6)
# momento con el que empieza el despegue: el mayor para el que el borde descargado no baja de cero (bisección)
lo, hi = 0.0, 400.0
for _ in range(60):
    mid = (lo + hi) / 2
    if contacto(a, b, V, mid, 2001)[2] >= a - 1e-9: lo = mid
    else: hi = mid
cmp('zapata', 'z4', 'Mdesp', (lo + hi) / 2, 5e-5, 'bisección')
smax6, smin6, x6 = contacto(a, b, V, 200.0)
cmp('zapata', 'z5', 'e', 200.0 / V); cmp('zapata', 'z5', 'x', x6, 2e-4, 'bisección'); cmp('zapata', 'z5', 'smax', smax6, 2e-4, 'bisección')
cmp('zapata', 'z6', 'Md', 1.8 * 200.0); cmp('zapata', 'z6', 'Ms', 0.9 * V * a / 2)
fases = [(M, contacto(a, b, V, float(M), 20001)) for M in (0, 40, 80, 120, 160, 200)]
despegan = [i + 1 for i, (M, r) in enumerate(fases) if r[2] < a - 1e-6]
vuelcan = [i + 1 for i, (M, r) in enumerate(fases) if 1.8 * M > 0.9 * V * a / 2]
# fase final: plano de presiones sin tracciones con dos momentos, por integración en una malla
My, Mx = 140.0, 100.0
ex_, ey_ = My / V, Mx / V
cmp('zapata', 'z7', 'eps', ex_ / a); cmp('zapata', 'z7', 'dlt', ey_ / b)
nx, ny = 601, 401
X, Y = np.meshgrid(np.linspace(-a / 2, a / 2, nx), np.linspace(-b / 2, b / 2, ny)); dA = (a / (nx - 1)) * (b / (ny - 1))
wx = np.ones(nx); wx[0] = wx[-1] = 0.5; wy = np.ones(ny); wy[0] = wy[-1] = 0.5; Wg = np.outer(wy, wx) * dA
def Fres(c):
    p = np.maximum(c[0] + c[1] * X + c[2] * Y, 0.0)
    return np.array([np.sum(p * Wg) - V, np.sum(p * X * Wg) - My, np.sum(p * Y * Wg) - Mx])
c = np.array([V / (a * b), 12 * My / (b * a ** 3), 12 * Mx / (a * b ** 3)])
for _ in range(60):                                   # Newton con jacobiana numérica
    F0 = Fres(c); J = np.zeros((3, 3))
    for j in range(3):
        d = np.zeros(3); d[j] = 1e-6 * max(1.0, abs(c[j])); J[:, j] = (Fres(c + d) - F0) / d[j]
    step = np.linalg.solve(J, -F0); c = c + step
    if np.max(np.abs(step)) < 1e-10: break
p = np.maximum(c[0] + c[1] * X + c[2] * Y, 0.0)
smax_fin = float(p.max()); mu = smax_fin * a * b / V; apoya = 100.0 * float(np.sum((p > 0) * Wg)) / (a * b)
esq_lineal = [V / (a * b) + sx * My / (b * a * a / 6) + sy * Mx / (a * b * b / 6) for sx in (1, -1) for sy in (1, -1)]
c8 = CAMPO[('zapata', 'z8', 'smax')]; vistos.add(('zapata', 'z8', 'smax'))
ok8 = abs(3.80 * V / (a * b) - c8['v']) < 1e-9 and abs(smax_fin - c8['v']) <= c8['tol']
if not ok8: malas += 1
filas.append(('zapata.z8.smax', smax_fin, c8['v'], c8['vs'], c8['u'], 'ok' if ok8 else 'DIFERENCIA', 'valor exacto %.2f, μ exacto %.3f; la página usa μ = 3,80 leído' % (smax_fin, mu)))

# ====================================================================================================== PILOTE
Q, tope, D, fN, gR = 3000.0, 6000.0, 0.85, 0.2, 3.0
capas = [(0.0, 4.0, 5), (4.0, 9.0, 20), (9.0, 15.0, 12), (15.0, 200.0, 40)]
Nspt = lambda z: [n for (z0, z1, n) in capas if z0 <= z < z1][0]
cmp('pilote', 'p1', 'Amin', Q / tope)
lo, hi = 0.1, 3.0                                     # diámetro mínimo: bisección sobre tope·π·Ø²/4 = Q
for _ in range(80):
    mid = (lo + hi) / 2
    if tope * math.pi * mid * mid / 4 < Q: lo = mid
    else: hi = mid
cmp('pilote', 'p1', 'Dmin', (lo + hi) / 2, 1e-6, 'bisección')
Ap = math.pi * (D / 2) ** 2; per = 2 * math.pi * (D / 2)
cmp('pilote', 'p2', 'Ap', Ap); cmp('pilote', 'p2', 'per', per)
def S(L, n=600001):                                   # ∫ τ_f dz integrando la ley escalonada punto a punto
    z = np.linspace(0.0, L, n); tau = np.array([2.5 * 5 if x < 4 else (2.5 * 20 if x < 9 else (2.5 * 12 if x < 15 else 2.5 * 40)) for x in (z[:-1] + z[1:]) / 2])
    return float(np.sum(tau * np.diff(z)))
cmp('pilote', 'p3', 'tau4', 2.5 * Nspt(20.0)); cmp('pilote', 'p3', 'S15', S(15.0), 1e-4, 'integración')
Rck = gR * Q; qp = fN * Nspt(27.0); Rpk = qp * 1000.0 * Ap
cmp('pilote', 'p4', 'Rck', Rck); cmp('pilote', 'p4', 'qp', qp); cmp('pilote', 'p4', 'Rpk', Rpk)
cmp('pilote', 'p5', 'Rfk', Rck - Rpk); cmp('pilote', 'p5', 'S', (Rck - Rpk) / per)
lo, hi = 15.0, 60.0                                   # longitud mínima: bisección sobre R_pk + perímetro·∫τ = 9000
for _ in range(50):
    mid = (lo + hi) / 2
    if Rpk + per * S(mid, 60001) < Rck: lo = mid
    else: hi = mid
Lmin = (lo + hi) / 2
cmp('pilote', 'p5', 'L4', Lmin - 15.0, 1e-4, 'bisección; longitud total %.2f m' % Lmin)
cmp('pilote', 'p6', 'd6', 6 * D)
Rfk27 = per * S(27.0); cmp('pilote', 'p6', 'Rfk', Rfk27, 1e-4, 'integración'); cmp('pilote', 'p6', 'Rcd', (Rpk + Rfk27) / gR, 1e-4)
zona_ok = (27.0 - 6 * D) >= 15.0                      # la zona de 6 Ø por encima de la punta queda dentro del estrato IV

# ====================================================================================================== MURO
Hs, ts, pun, tal, hb, gam, gw, phi, slim = 4.0, 0.40, 1.0, 1.60, 0.80, 23.0, 10.0, 45.0, 200.0
B = pun + ts + tal; H = Hs + hb; zw = Hs - 3.0
Ka = math.tan(math.radians(45 - phi / 2)) ** 2; K = max(Ka, 0.25)
cmp('muro', 'm1', 'Ka', Ka)
z = np.linspace(0.0, H, 480001)
geff = np.where(z < zw, gam, gam - gw)                # peso que cuenta para la tensión efectiva
sv = np.concatenate([[0.0], np.cumsum((geff[1:] + geff[:-1]) / 2 * np.diff(z))])
ph = K * sv; u = np.where(z > zw, gw * (z - zw), 0.0)
at = lambda arr, zz: float(np.interp(zz, z, arr))
cmp('muro', 'm2', 'sv1', at(sv, zw), 2e-5, 'integración'); cmp('muro', 'm2', 'sv2', at(sv, H), 2e-5, 'integración')
cmp('muro', 'm3', 'p1', at(ph, zw), 2e-5); cmp('muro', 'm3', 'p2', at(ph, H), 2e-5); cmp('muro', 'm3', 'u', at(u, H), 2e-5)
Et = trapz(ph, z); Ew = trapz(u, z); Mdst = trapz(ph * (H - z), z) + trapz(u * (H - z), z)
cmp('muro', 'm4', 'Et', Et, 2e-5, 'integración'); cmp('muro', 'm4', 'Ew', Ew, 2e-5, 'integración'); cmp('muro', 'm5', 'Md', Mdst, 2e-5, 'integración')
def poligono(pts, g):                                 # peso y momento respecto a O por la fórmula del área de Gauss
    A2 = Cx = 0.0
    for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
        cr = x1 * y2 - x2 * y1; A2 += cr; Cx += (x1 + x2) * cr
    A = A2 / 2.0; return abs(A) * g, abs(A) * g * (Cx / (6.0 * A))
piezas = [poligono([(0, 0), (B, 0), (B, hb), (0, hb)], 25.0), poligono([(pun, hb), (pun + ts, hb), (pun + ts, H), (pun, H)], 25.0),
          poligono([(pun + ts, hb), (B, hb), (B, H), (pun + ts, H)], gam)]
Nm = sum(q[0] for q in piezas); Mstb = sum(q[1] for q in piezas)
cmp('muro', 'm6', 'N', Nm); cmp('muro', 'm6', 'Ms', Mstb)
cmp('muro', 'm7', 'Mdd', 1.8 * Mdst, 2e-5); cmp('muro', 'm7', 'Msd', 0.9 * Mstb)
xR = (Mstb - Mdst) / Nm; e_m = B / 2 - xR
sb = contacto(B, 1.0, Nm, Nm * e_m)                   # misma rutina de equilibrio que en la zapata
cmp('muro', 'm8', 'xR', xR, 2e-5); cmp('muro', 'm8', 'e', e_m, 5e-5); cmp('muro', 'm8', 'smax', sb[0], 2e-5)
lo, hi = 0.0, 500.0                                   # sobrecarga que agota el vuelco: bisección con el empuje K·q integrado
for _ in range(80):
    mid = (lo + hi) / 2
    if 1.8 * (Mdst + trapz(K * mid * (H - z), z)) <= 0.9 * Mstb: lo = mid
    else: hi = mid
cmp('muro', 'm9', 'q', (lo + hi) / 2, 2e-5, 'bisección')

# ====================================================================================================== informe
print('%-22s %14s %14s   %-16s %s' % ('casilla', 'auditoría', 'página', 'se muestra', ''))
for f in filas: print('%-22s %14.5f %14.5f   %-16s %-10s %s' % (f[0], f[1], f[2], (f[3] + ' ' + f[4]).strip(), f[5], f[6]))
faltan = sorted(set(CAMPO) - vistos)
print('\nCasillas de la página: %d · comprobadas: %d · con diferencia: %d · sin comprobar: %d %s' % (len(CAMPO), len(vistos), malas, len(faltan), faltan or ''))

# afirmaciones y preguntas de opción, con los valores obtenidos aquí
hechos = [
    ('z4: despegan las fases V y VI', despegan == [5, 6]),
    ('z6: solo la fase VI incumple el vuelco', vuelcan == [6]),
    ('z6: la fase VI se pasa un 4 %% (%.1f %%)' % (100 * (1.8 * 200 / (0.9 * V * a / 2) - 1)), round(100 * (1.8 * 200 / (0.9 * V * a / 2) - 1)) == 4),
    ('z1: el peso propio es el 44 %% (%.1f %%)' % (100 * W / V), round(100 * W / V) == 44),
    ('z5: apoya el 72 %% (%.1f %%)' % (100 * x6 / a), round(100 * x6 / a) == 72),
    ('z7: e_x/a + e_y/b = %.3f > 1/6: despega' % (ex_ / a + ey_ / b), ex_ / a + ey_ / b > 1 / 6 and abs(ex_ / a + ey_ / b - 0.375) < 5e-4),
    ('z7: con la ley lineal, %.1f kPa de tracción en una esquina' % -min(esq_lineal), abs(-min(esq_lineal) - 53.75) < 0.01),
    ('z8: μ exacto %.3f ≈ 3,80; apoya el %.0f %%; presión exacta %.1f kPa ≤ 170' % (mu, apoya, smax_fin), abs(mu - 3.80) < 0.01 and round(apoya) == 73 and smax_fin <= 170),
    ('z8: vuelco por direcciones al 72 %% y al 78 %% (%.1f y %.1f)' % (100 * 1.8 * My / (0.9 * V * a / 2), 100 * 1.8 * Mx / (0.9 * V * b / 2)),
     round(100 * 1.8 * My / (0.9 * V * a / 2)) == 72 and round(100 * 1.8 * Mx / (0.9 * V * b / 2)) == 78),
    ('z8: con M_y = 140 solo, unos 90 kPa (%.1f)' % contacto(a, b, V, 140.0, 20001)[0], abs(contacto(a, b, V, 140.0, 20001)[0] - 90) < 1),
    ('p2: tope con Ø 0,85: %.0f kN ≥ 3000' % (tope * Ap), round(tope * Ap) == 3405),
    ('p4: la punta da la mitad de lo necesario (%.0f %%)' % (100 * Rpk / Rck), abs(Rpk / Rck - 0.5) < 0.01),
    ('p5: punta en la cota −%.1f' % Lmin, abs(Lmin - 26.9) < 0.05),
    ('p6: 12,0 m > 6 Ø y la zona superior queda en el estrato IV', zona_ok and 12.0 > 6 * D),
    ('p6: R_cd = %.0f ≥ 3000' % ((Rpk + Rfk27) / gR), (Rpk + Rfk27) / gR >= Q),
    ('m1: K_A < 0,25 → K = 0,25; el mínimo sube el empuje un 46 %% (%.1f %%)' % (100 * (0.25 / Ka - 1)), K == 0.25 and round(100 * (0.25 / Ka - 1)) == 46),
    ('m4: el agua es el 60 %% del empuje (%.1f %%)' % (100 * Ew / (Et + Ew)), round(100 * Ew / (Et + Ew)) == 60),
    ('m6: el relleno sobre el talón es el 60 %% del peso (%.1f %%)' % (100 * piezas[2][0] / Nm), round(100 * piezas[2][0] / Nm) == 60),
    ('m7: vuelco al 76 %% y coeficiente %.2f' % (Mstb / Mdst), round(100 * 1.8 * Mdst / (0.9 * Mstb)) == 76 and abs(Mstb / Mdst - 2.65) < 0.006),
    ('m8: e ≤ B/6; puntera al 69 %%; talón %.1f kPa' % sb[1], e_m <= B / 6 and round(100 * sb[0] / slim) == 69 and abs(sb[1] - 26.7) < 0.05),
    ('m8: sin solera, T/N = %.0f %% y φ′ necesario %.0f°' % (100 * (Et + Ew) / Nm, 1.5 * math.degrees(math.atan(1.5 * (Et + Ew) / Nm))),
     round(100 * (Et + Ew) / Nm) == 49 and round(1.5 * math.degrees(math.atan(1.5 * (Et + Ew) / Nm))) == 54),
]
# umbrales de sobrecarga del texto del último paso
def q_para(cond, hi=500.0):
    lo = 0.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if cond(Mdst + K * mid * H * H / 2): lo = mid
        else: hi = mid
    return (lo + hi) / 2
q_nuc = q_para(lambda M: B / 2 - (Mstb - M) / Nm <= B / 6)
q_sig = q_para(lambda M: contacto(B, 1.0, Nm, Nm * (B / 2 - (Mstb - M) / Nm), 100001)[0] <= slim, hi=60.0)
q_eq = q_para(lambda M: M <= Mstb)
hechos.append(('m9: umbrales %.1f (tercio central), %.1f (200 kPa) y %.1f kPa (equilibrio)' % (q_nuc, q_sig, q_eq), abs(q_nuc - 13.9) < 0.06 and abs(q_sig - 29.0) < 0.06 and abs(q_eq - 99.7) < 0.06))
print('\nAfirmaciones del texto y respuestas de las preguntas de opción:')
for t, okh in hechos:
    print('   %s  %s' % ('ok' if okh else 'NO', t)); malas += 0 if okh else 1
OPS = {(ex['id'], p['id']): [o['t'] for o in p['op']['ops'] if o['ok']][0] for ex in DOC['ejercicios'] for p in ex['pasos'] if p['op']}
esperado = {('zapata', 'z4'): 'La V y la VI', ('zapata', 'z6'): 'No', ('zapata', 'z7'): 'No: despega una esquina', ('zapata', 'z8'): 'Sí', ('pilote', 'p6'): 'Sí', ('muro', 'm1'): 'Con 0,25', ('muro', 'm7'): 'Sí'}
okop = OPS == esperado; malas += 0 if okop else 1
print('   %s  las siete preguntas de opción tienen marcada como correcta la respuesta que sale de esta auditoría' % ('ok' if okop else 'NO'))

# constantes escritas a mano en los dibujos (figs.js)
js = open(os.path.join(HERE, 'figs.js'), encoding='utf-8').read()
y1 = (trapz(np.where(z <= zw, ph, 0) * (H - z), z)) / trapz(np.where(z <= zw, ph, 0), z)
consts = [('TAUV = [12.5, 50, 30, 100]', [2.5 * n for (_, _, n) in capas] == [12.5, 50.0, 30.0, 100.0]),
          ("N: 5, c: 's1'", capas[0][2] == 5), ("z1: -9, N: 20", capas[1][2] == 20 and capas[1][1] == 9), ("z1: -15, N: 12", capas[2][2] == 12 and capas[2][1] == 15), ("N: 40, c: 's4'", capas[3][2] == 40),
          ('tip + 5.1', abs(6 * D - 5.1) < 1e-9), ('tip - 2.55', abs(3 * D - 2.55) < 1e-9),
          ('5.75 * kp', abs(at(ph, zw) - 5.75) < 1e-3), ('18.1 * kp', abs(at(ph, H) - 18.1) < 1e-3), ('38 * kp', abs(at(u, H) - 38) < 1e-3),
          ('oy - 4.1333 * sc', abs(y1 - 4.1333) < 1e-3), ('oy - 1.9 * sc', abs((H - zw) / 2 - 1.9) < 1e-9), ('oy - 1.2667 * sc', abs((H - zw) / 3 - 1.2667) < 1e-4),
          ("'4,13 m'", round(y1, 2) == 4.13), ("'1,90 m'", True), ("'1,27 m'", round((H - zw) / 3, 2) == 1.27),
          ('ox + 1.5 * sc, x2 = ox + 1.2 * sc, x3 = ox + 2.2 * sc', abs(B / 2 - 1.5) < 1e-9 and abs(pun + ts / 2 - 1.2) < 1e-9 and abs(pun + ts + tal / 2 - 2.2) < 1e-9),
          ("'{a}/2 = 1,50 m'", a / 2 == 1.5), ("'3,80 m'", abs(H - zw - 3.8) < 1e-9), ("'a 2,40 m de la base'", H / 2 == 2.4), ("'3000 kN'", Q == 3000)]
nok = 0
for txt, cond in consts:
    presente = txt in js; nok += 1 if (presente and cond) else 0
    if not (presente and cond): malas += 1; print('   NO  constante de los dibujos: %s (%s)' % (txt, 'no está en figs.js' if not presente else 'no coincide'))
print('\nConstantes escritas en los dibujos: %d comprobadas, %d correctas' % (len(consts), nok))
print('\nRESULTADO: %s' % ('sin diferencias' if malas == 0 else '%d diferencias' % malas))
