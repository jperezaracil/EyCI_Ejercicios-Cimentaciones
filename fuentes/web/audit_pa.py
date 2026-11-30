# -*- coding: utf-8 -*-
"""Auditoría del ejercicio «El mismo pilote, por el método analítico» de la página (id «analitico»).
Rehace cada casilla por otro camino, partiendo solo de los datos del enunciado: no lee res_prac.json ni usa las fórmulas del guion.
La tensión vertical efectiva y el rozamiento del fuste se integran numéricamente con la profundidad (malla de 1 mm); las medias de N_q
en las zonas pasiva y activa, también. La longitud mínima se busca barriendo la cota de la punta."""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
DOC = json.load(open(os.path.join(HERE, 'content.json'), encoding='utf-8'))
EX = [e for e in DOC['ejercicios'] if e['id'] == 'analitico'][0]
CAMPO = {(p['id'], c['id']): c for p in EX['pasos'] for c in p['campos']}
OPS = {p['id']: [o['t'] for o in p['op']['ops'] if o['ok']][0] for p in EX['pasos'] if p['op']}
TXT = {p['id']: ' '.join([p['texto'], p['lect']] + p['sol']).replace('{,}', ',') for p in EX['pasos']}      # los números de las fórmulas, con su coma
FIN = ' '.join(' '.join(f) for f in EX['fin']['filas']) + ' ' + EX['fin']['titulo']

# ------------------------------------------------------------------------------------------------ datos del enunciado
EST = [(0.0, -4.0, 18.0, 15.0, 100.0), (-4.0, -9.0, 18.5, 20.0, 100.0), (-9.0, -15.0, 19.0, 25.0, 100.0), (-15.0, -80.0, 21.0, 35.0, 120.0)]   # techo, base, γ, φ′, tope de τ_f (kPa)
NF = -5.0; GW = 10.0; Q = 3000.0; D = 0.85; FP = 2.5; KF = 0.75; FF = 1.0; GR = 3.0; QPMAX = 20000.0
AP = math.pi * D ** 2 / 4; PER = math.pi * D
DZ = 0.001
zg = -np.arange(0, 45000 + 1) * DZ                                   # cotas, de 0 hacia abajo, cada milímetro
def prop(z, k):                                                      # propiedad del estrato en la cota z (el punto medio de cada rebanada)
    out = np.zeros_like(z)
    for e in EST: out[(z <= e[0]) & (z > e[1])] = e[k]
    return out
zm = (zg[:-1] + zg[1:]) / 2
gam = prop(zm, 2); gef = np.where(zm > NF, gam, gam - GW)             # sobre el agua, peso entero; debajo, sumergido
sv = np.concatenate([[0.0], np.cumsum(gef * DZ)])                    # σ'_v en cada cota de la malla
def sv_en(z): return float(np.interp(-z, -zg, sv))
tau_m = np.minimum(KF * FF * np.tan(np.radians(prop(zm, 3))) * (sv[:-1] + sv[1:]) / 2, prop(zm, 4))
S = np.concatenate([[0.0], np.cumsum(tau_m * DZ)])                   # suma de τ_f·dz desde la superficie (kN/m)
def S_en(z): return float(np.interp(-z, -zg, S))
def nq(phi): f = math.radians(phi); return (1 + math.sin(f)) / (1 - math.sin(f)) * math.exp(math.pi * math.tan(f))
nq_m = np.array([nq(p) for p in (15.0, 20.0, 25.0, 35.0)])[np.searchsorted([4.0, 9.0, 15.0], -zm, side='left')]
NQ = np.concatenate([[0.0], np.cumsum(nq_m * DZ)])
def nq_media(z1, z2): return (float(np.interp(-z2, -zg, NQ)) - float(np.interp(-z1, -zg, NQ))) / (z1 - z2)
def pilote(zt):
    npas = nq_media(zt + 6 * D, zt); nact = nq_media(zt, zt - 3 * D); nqm = (npas + nact) / 2
    qp = min(FP * sv_en(zt) * nqm, QPMAX); rpk = qp * AP; rfk = PER * S_en(zt)
    return dict(npas=npas, nact=nact, nqm=nqm, qp=qp, rpk=rpk, rfk=rfk, rck=rpk + rfk, rcd=(rpk + rfk) / GR)

ok = 0; mal = []
def cmp(pid, cid, val, rel=2e-4):
    global ok
    c = CAMPO[(pid, cid)]
    if abs(c['v'] - val) > rel * max(1.0, abs(val)): mal.append('%s.%s: página %.6f, auditoría %.6f' % (pid, cid, c['v'], val)); return
    if abs(float(c['vs'].replace(',', '.').replace('−', '-')) - val) > 0.51 * 10 ** (-c['d']) + rel * abs(val): mal.append('%s.%s: se muestra %s y la auditoría da %.6f' % (pid, cid, c['vs'], val)); return
    ok += 1
def dice(donde, texto, s):
    global ok
    if s not in texto: mal.append('%s: no aparece «%s»' % (donde, s))
    else: ok += 1
def n(v, d): return ('%.*f' % (d, v + 1e-9)).replace('.', ',')

# 1 · tensión vertical efectiva
for cid, z in (('s4', -4.0), ('s5', -5.0), ('s9', -9.0), ('s15', -15.0)): cmp('q1', cid, sv_en(z))
# 2 · fuste hasta el estrato IV
SI, SII, SIII = S_en(-4.0), S_en(-9.0) - S_en(-4.0), S_en(-15.0) - S_en(-9.0)
cmp('q2', 'SI', SI); cmp('q2', 'SII', SII); cmp('q2', 'SIII', SIII); cmp('q2', 'S15', S_en(-15.0))
tmax3 = KF * math.tan(math.radians(25.0)) * sv_en(-15.0); assert tmax3 < 100.0
dice('q2', TXT['q2'], n(tmax3, 1) + ' kPa'); dice('q2', TXT['q2'], n(S_en(-15.0), 1) + ' kN/m')
# 3 · estrato IV y fuste total, con la punta en −17,0
ZT = -17.0; P = pilote(ZT)
cmp('q3', 'svp', sv_en(ZT)); cmp('q3', 'SIV', S_en(ZT) - S_en(-15.0)); cmp('q3', 'Rfk', P['rfk'])
tmax4 = KF * math.tan(math.radians(35.0)) * sv_en(ZT); assert tmax4 < 120.0
dice('q3', TXT['q3'], n(tmax4, 1) + ' kPa')
# 4 · punta
cmp('q4', 'Nqp', P['npas']); cmp('q4', 'Nq', P['nqm']); cmp('q4', 'qp', P['qp'] / 1000); cmp('q4', 'Rpk', P['rpk'])
assert abs(P['nact'] - nq(35.0)) < 1e-6 and P['qp'] < QPMAX
dice('q4', TXT['q4'], n(nq(35.0), 3)); dice('q4', TXT['q4'], n(nq(25.0), 3)); dice('q4', TXT['q4'], n(P['qp'] / 1000, 2) + ' MPa')
# 5 · comprobación
cmp('q5', 'Rck', P['rck']); cmp('q5', 'Rcd', P['rcd'])
if OPS['q5'] != ('Sí' if P['rcd'] >= Q else 'No'): mal.append('q5: opción correcta mal marcada')
else: ok += 1
zmin = None
for i in range(1000, 30001):                                         # cota de la punta, de centímetro en centímetro
    z = -i / 1000 * 1.0 if False else -round(i * 0.01, 2)
    if z < -40: break
    if pilote(z)['rcd'] >= Q: zmin = z; break
dice('q5', TXT['q5'], n(-zmin, 2) + ' m')
assert ZT <= zmin                                                    # la longitud adoptada no es menor que la mínima
# el pilote del SPT, para la comparación del texto: 27,0 m, punta 0,2·40 = 8 MPa, fuste 2,5·N
Rspt = (0.2 * 40 * 1000 * AP + PER * (2.5 * (5 * 4 + 20 * 5 + 12 * 6) + 2.5 * 40 * 12.0)) / GR
assert Rspt >= Q and abs(2.5 * (5 * 4 + 20 * 5 + 12 * 6) - 480.0) < 1e-9
dice('q5', TXT['q5'], '27,0 m'); dice('q2', TXT['q2'], 'eran 480')
for s in (n(P['rfk'], 0) + ' kN', n(S_en(ZT), 1) + ' kN/m', n(PER, 3) + ' m', n(P['rpk'], 0) + ' kN', n(P['qp'] / 1000, 2) + ' MPa', n(P['rcd'], 0) + ' kN', '27,0 m', '8,0 MPa'):
    dice('cierre', FIN, s)

print('Casillas, opciones y números escritos comprobados: %d correctos, %d con diferencias' % (ok, len(mal)))
for m in mal: print('  !!', m)
print('RESULTADO:', 'sin diferencias' if not mal else 'HAY DIFERENCIAS')
sys.exit(1 if mal else 0)
