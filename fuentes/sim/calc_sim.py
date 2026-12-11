# -*- coding: utf-8 -*-
"""Simulacro de examen de cimentaciones y muros (10/12/2026): una zapata, un pilote y un muro, al estilo de los problemas de examen.
Escribe res_sim.json, que lee content_sim.py. La auditoría por otro camino es audit_sim.py.
Criterios, los del curso (apuntes y clase práctica): DB SE-C tabla 2.1 (vuelco 0,9/1,8; deslizamiento 1,5; pilotes 3; efectos 1,6),
tabla 5.1 (tope estructural), F.2.1 (analítico: f_p = 2,5 in situ; K_f = 0,75 perforado; f = 1; N_q; topes 120 kPa y 20 MPa),
F.2.2.1 (SPT: q_p = f_N·N en MPa con f_N = 0,2 in situ; τ_f = 2,5·N en kPa, que el DB da para hincados y en el curso se aplica a perforados),
5.3.4.1.2 (zonas de la punta: 6 Ø por encima y 3 Ø por debajo), 6.2.3 (K_A), 6.3.3.2.3 (δ* = 2/3 φ′).
Anejo 19 del Código Estructural: 9.8.2.2 (sección de referencia a 0,15·a del interior de la cara del pilar; z_i = 0,9·d), 9.2.1.1 (armadura mínima),
3.1.8 (f_ctm,fl), 3.1.7 (bloque rectangular, λ = 0,8)."""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
R = {}
fyd = 500 / 1.15; fcd = 30 / 1.5; fctm = 2.9; A20 = math.pi * 20 ** 2 / 4; A16 = math.pi * 16 ** 2 / 4; A12 = math.pi * 12 ** 2 / 4

# ------------------------------------------------------------------------------------------- zapata
z = dict(ap=0.40, N=1100.0, M=300.0, qadm=250.0, gc=25.0, gE=1.6, rec=0.05, amin=None)
z['amin'] = math.sqrt(z['N'] / z['qadm'])
def tanteo(a, h):
    u = dict(a=a, h=h, vuelo=(a - z['ap']) / 2)
    u['W'] = a * a * h * z['gc']; u['V'] = z['N'] + u['W']; u['e'] = z['M'] / u['V']; u['a6'] = a / 6
    u['smed'] = u['V'] / (a * a); u['dM'] = 6 * z['M'] / a ** 3
    u['smax'] = u['smed'] + u['dM']; u['smin'] = u['smed'] - u['dM']
    return u
z['t1'] = tanteo(2.40, 0.50); z['t2'] = tanteo(2.80, 0.60)
for u in (z['t1'], z['t2']): assert abs(u['h'] - u['vuelo'] / 2) < 1e-12          # canto = mitad del vuelo
u = z['t2']; a, h = u['a'], u['h']
z['LB'] = u['vuelo'] + 0.15 * z['ap']; z['xB'] = z['ap'] / 2 - 0.15 * z['ap']; z['g'] = z['gc'] * h
z['sB'] = u['smax'] - (u['smax'] - u['smin']) * z['LB'] / a
z['sBn'] = z['sB'] - z['g']; z['smaxn'] = u['smax'] - z['g']; z['sminn'] = u['smin'] - z['g']
z['R1'] = z['sBn'] * a * z['LB']; z['R2'] = 0.5 * (z['smaxn'] - z['sBn']) * a * z['LB']
z['x1'] = z['LB'] / 2; z['x2'] = 2 * z['LB'] / 3
z['MB'] = z['R1'] * z['x1'] + z['R2'] * z['x2']
z['d'] = h - z['rec']; z['zi'] = 0.9 * z['d']
z['Fs'] = z['gE'] * z['MB'] / z['zi']; z['As'] = z['Fs'] * 1e3 / fyd
z['Wsec'] = a * 1e3 * (h * 1e3) ** 2 / 6; z['zmin'] = 0.8 * h * 1e3; z['ffl'] = max((1.6 - h) * fctm, fctm)
z['Asmin'] = z['Wsec'] * z['ffl'] / (z['zmin'] * fyd); z['Mfis'] = z['Wsec'] * z['ffl'] / 1e6
z['nb'] = math.ceil(max(z['As'], z['Asmin']) / A20); z['Asd'] = z['nb'] * A20; z['sep'] = (a * 1e3 - 2 * 50) / (z['nb'] - 1)
# la otra dirección: sin momento, presión neta uniforme
z['p2'] = z['N'] / (a * a); z['Rt'] = z['p2'] * z['LB'] * a; z['d2'] = z['d'] - 0.02
z['Fs2'] = z['gE'] * z['Rt'] * (z['LB'] / 2) / (0.9 * z['d2']); z['As2'] = z['Fs2'] * 1e3 / fyd
z['nb2'] = math.ceil(max(z['As2'], z['Asmin']) / A20); z['sep2'] = (a * 1e3 - 2 * 50) / (z['nb2'] - 1)
assert z['t1']['smax'] > 1.1 * z['qadm'] and z['t2']['smax'] < z['qadm'] and z['t2']['e'] < z['t2']['a6'] and z['As'] > 1.1 * z['Asmin'] and z['As2'] < z['As']
assert (z['nb'] - 1) * A20 < 0.97 * z['As'] and z['As'] <= z['nb'] * A20 and z['nb'] == 11 and z['nb2'] == 8 and 8 * A20 > max(z['As2'], z['Asmin'])
R['Z'] = z

# ------------------------------------------------------------------------------------------- pilote
capas = [dict(nom='I', z0=0.0, z1=-3.0, N=4.0, gam=17.0, phi=20.0), dict(nom='II', z0=-3.0, z1=-9.0, N=14.0, gam=19.0, phi=26.0),
         dict(nom='III', z0=-9.0, z1=None, N=36.0, gam=20.0, phi=34.0)]
p = dict(Q=2000.0, tope=5000.0, D0=0.65, L0=14.0, D=0.75, NF=-3.0, gw=10.0, gR=3.0, fN=0.2, kt=2.5, fp=2.5, Kf=0.75, f=1.0, capas=capas)
p['A0'] = math.pi * p['D0'] ** 2 / 4; p['sig0'] = p['Q'] / p['A0']
p['Amin'] = p['Q'] / p['tope']; p['Dmin'] = math.sqrt(4 * p['Amin'] / math.pi)
p['A'] = math.pi * p['D'] ** 2 / 4; p['per'] = math.pi * p['D']; p['sig'] = p['Q'] / p['A']; p['Qtope'] = p['tope'] * p['A']
p['d6'] = 6 * p['D']; p['d3'] = 3 * p['D']
for c in capas: c['tau'] = p['kt'] * c['N']; c['Nq'] = (1 + math.sin(math.radians(c['phi']))) / (1 - math.sin(math.radians(c['phi']))) * math.exp(math.pi * math.tan(math.radians(c['phi'])))
zt = -p['L0']; p['zt'] = zt; p['L3'] = capas[2]['z0'] - zt
# SPT con la longitud propuesta
s = dict()
s['S9'] = capas[0]['tau'] * 3.0 + capas[1]['tau'] * 6.0; s['S'] = s['S9'] + capas[2]['tau'] * p['L3']
s['Rfk'] = p['per'] * s['S']; s['qp'] = p['fN'] * capas[2]['N'] * 1000; s['Rpk'] = s['qp'] * p['A']
s['Rck'] = s['Rpk'] + s['Rfk']; s['Rcd'] = s['Rck'] / p['gR']
s['Rck_nec'] = p['gR'] * p['Q']; s['Rfk_nec'] = s['Rck_nec'] - s['Rpk']; s['S_nec'] = s['Rfk_nec'] / p['per']
s['L3_nec'] = (s['S_nec'] - s['S9']) / capas[2]['tau']; s['Lmin'] = 9.0 + s['L3_nec']; s['L'] = math.ceil(s['Lmin'] * 2) / 2; s['L3'] = s['L'] - 9.0
s['S2'] = s['S9'] + capas[2]['tau'] * s['L3']; s['Rfk2'] = p['per'] * s['S2']; s['Rcd2'] = (s['Rpk'] + s['Rfk2']) / p['gR']
p['spt'] = s
# analítico con la longitud propuesta
def sv(zz):
    """Tensión vertical efectiva a la cota zz (negativa)."""
    t = 0.0
    for c in capas:
        zb = c['z1'] if c['z1'] is not None else -1e9
        top, bot = c['z0'], max(zb, zz)
        if bot >= top: continue
        seco = max(0.0, top - max(bot, p['NF'])); moj = (top - bot) - seco
        t += c['gam'] * seco + (c['gam'] - p['gw']) * moj
    return t
def analitico(zt):
    q = dict(zt=zt, s3=sv(-3.0), s9=sv(-9.0), sp=sv(zt)); det = []
    tr = [(capas[0], 0.0, -3.0), (capas[1], -3.0, -9.0), (capas[2], -9.0, zt)]
    for c, ztop, zbot in tr:
        kf = p['Kf'] * p['f'] * math.tan(math.radians(c['phi'])); I = 0.5 * (sv(ztop) + sv(zbot)) * (ztop - zbot)
        det.append(dict(nom=c['nom'], kf=kf, I=I, S=kf * I, tau_top=kf * sv(ztop), tau_max=kf * sv(zbot), L=ztop - zbot))
    q['det'] = det; q['S'] = sum(x['S'] for x in det); q['Rfk'] = p['per'] * q['S']
    q['Nq'] = capas[2]['Nq']; q['qp'] = p['fp'] * q['sp'] * q['Nq']; q['Rpk'] = q['qp'] * p['A']
    q['Rck'] = q['Rpk'] + q['Rfk']; q['Rcd'] = q['Rck'] / p['gR']
    return q
an = analitico(zt); p['an'] = an
assert all(x['tau_max'] <= 120 for x in an['det']) and an['qp'] <= 20000 and p['L3'] >= p['d6']          # topes del DB; N_q sin promediar: la punta entra 6 Ø
lo, hi = -9.0 - p['d6'], -30.0
for _ in range(60):
    mid = (lo + hi) / 2
    if analitico(mid)['Rcd'] >= p['Q']: hi = mid
    else: lo = mid
p['an_zmin'] = hi                                           # solo válido si queda por debajo de −9 − 6 Ø
p['an_zmin_ok'] = analitico(-9.0 - p['d6'])['Rcd'] < p['Q']
assert p['sig0'] > p['tope'] and p['Dmin'] < p['D'] and s['Rcd'] < p['Q'] <= s['Rcd2'] and an['Rcd'] >= p['Q'] and capas[2]['N'] <= 50
R['P'] = p

# ------------------------------------------------------------------------------------------- muro
m = dict(H=5.0, ha=4.4, hz=0.6, ea=0.40, pun=0.80, tal=2.60, g=19.0, phi=32.0, q=10.0, gc=25.0, phib=36.0, gR=1.5, qadm=150.0, gE=1.6, rec=0.05)
m['B'] = m['pun'] + m['ea'] + m['tal']
m['KA'] = math.tan(math.radians(45 - m['phi'] / 2)) ** 2
m['Et'] = 0.5 * m['KA'] * m['g'] * m['H'] ** 2; m['yt'] = m['H'] / 3
m['Eq'] = m['KA'] * m['q'] * m['H']; m['yq'] = m['H'] / 2
m['T'] = m['Et'] + m['Eq']; m['Mt'] = m['Et'] * m['yt']; m['Mq'] = m['Eq'] * m['yq']; m['Mdst'] = m['Mt'] + m['Mq']
W = [dict(n='zapata', W=m['B'] * m['hz'] * m['gc'], x=m['B'] / 2),
     dict(n='alzado', W=m['ea'] * m['ha'] * m['gc'], x=m['pun'] + m['ea'] / 2),
     dict(n='tierras', W=m['tal'] * m['ha'] * m['g'], x=m['pun'] + m['ea'] + m['tal'] / 2)]
for w in W: w['M'] = w['W'] * w['x']
m['pesos'] = W; m['Nv'] = sum(w['W'] for w in W); m['Mstb'] = sum(w['M'] for w in W)
m['r_vuelco'] = 1.8 * m['Mdst'] / (0.9 * m['Mstb'])
m['dstar'] = 2 / 3 * m['phib']; m['Rd'] = m['Nv'] * math.tan(math.radians(m['dstar'])) / m['gR']; m['r_desl'] = m['T'] / m['Rd']
m['xR'] = (m['Mstb'] - m['Mdst']) / m['Nv']; m['e'] = m['B'] / 2 - m['xR']; m['B6'] = m['B'] / 6
m['smed'] = m['Nv'] / m['B']; m['smax'] = m['smed'] * (1 + 6 * m['e'] / m['B']); m['smin'] = m['smed'] * (1 - 6 * m['e'] / m['B'])
# armado del alzado, en su arranque (por metro de muro)
m['pa_t'] = m['KA'] * m['g'] * m['ha']; m['pa_q'] = m['KA'] * m['q']
m['Mk_t'] = m['KA'] * m['g'] * m['ha'] ** 3 / 6; m['Mk_q'] = m['KA'] * m['q'] * m['ha'] ** 2 / 2; m['Mk'] = m['Mk_t'] + m['Mk_q']; m['MEd'] = m['gE'] * m['Mk']
m['d'] = round((m['ea'] - m['rec']) * 1e3, 6); m['mu'] = m['MEd'] * 1e6 / (1000 * m['d'] ** 2 * fcd)
m['x'] = m['d'] * (1 - math.sqrt(1 - 2 * m['mu'])) / 0.8; m['As'] = 0.8 * m['x'] * 1000 * fcd / fyd
m['Wsec'] = 1000 * (m['ea'] * 1e3) ** 2 / 6; m['ffl'] = max((1.6 - m['ea']) * fctm, fctm); m['Asmin'] = m['Wsec'] * m['ffl'] / (0.8 * m['ea'] * 1e3 * fyd)
m['arm'] = dict(o1=A12 / 0.10, o2=A16 / 0.20, o3=A16 / 0.15); m['As_d'] = m['arm']['o3']
m['xd'] = m['As_d'] * fyd / (0.8 * 1000 * fcd); m['MRd'] = m['As_d'] * fyd * (m['d'] - 0.4 * m['xd']) / 1e6
assert m['T'] > 0.1 * m['Nv'] and m['r_vuelco'] < 1 and 0.85 < m['r_desl'] < 0.98 and m['e'] < m['B6'] and m['smax'] < m['qadm'] and m['KA'] > 0.25
assert m['arm']['o1'] < m['As'] and m['arm']['o2'] < m['As'] <= m['arm']['o3'] and m['As'] > m['Asmin'] and m['x'] < 0.617 * m['d'] and m['MRd'] >= m['MEd']
R['M'] = m

json.dump(R, open(os.path.join(HERE, 'res_sim.json'), 'w'), indent=1)
for k in ('t1', 't2'):
    u = z[k]; print('zapata %s: a=%.2f h=%.2f W=%.3f V=%.3f e=%.4f a/6=%.4f smed=%.3f dM=%.3f smax=%.3f smin=%.3f' % (k, u['a'], u['h'], u['W'], u['V'], u['e'], u['a6'], u['smed'], u['dM'], u['smax'], u['smin']))
print('   amin=%.3f LB=%.3f g=%.2f sB=%.3f sBn=%.3f smaxn=%.3f R1=%.3f R2=%.3f MB=%.3f Fs=%.2f As=%.1f Asmin=%.1f Mfis=%.1f nb=%d sep=%.0f | otra: p=%.2f Rt=%.2f Fs2=%.2f As2=%.1f nb2=%d sep2=%.0f' % (
    z['amin'], z['LB'], z['g'], z['sB'], z['sBn'], z['smaxn'], z['R1'], z['R2'], z['MB'], z['Fs'], z['As'], z['Asmin'], z['Mfis'], z['nb'], z['sep'], z['p2'], z['Rt'], z['Fs2'], z['As2'], z['nb2'], z['sep2']))
print('pilote: sig0=%.1f Amin=%.4f Dmin=%.4f A=%.5f per=%.5f sig=%.1f | SPT: S9=%.1f S=%.1f Rfk=%.2f qp=%.0f Rpk=%.2f Rck=%.2f Rcd=%.2f | S_nec=%.2f L3_nec=%.3f Lmin=%.3f L=%.1f Rcd2=%.2f' % (
    p['sig0'], p['Amin'], p['Dmin'], p['A'], p['per'], p['sig'], s['S9'], s['S'], s['Rfk'], s['qp'], s['Rpk'], s['Rck'], s['Rcd'], s['S_nec'], s['L3_nec'], s['Lmin'], s['L'], s['Rcd2']))
print('   analítico: s3=%.2f s9=%.2f sp=%.2f | %s | S=%.2f Rfk=%.2f Nq=%.4f qp=%.1f Rpk=%.2f Rck=%.2f Rcd=%.2f | zmin=%.3f (%s)' % (
    an['s3'], an['s9'], an['sp'], ' '.join('%s: kf=%.5f I=%.2f S=%.3f tmax=%.1f' % (x['nom'], x['kf'], x['I'], x['S'], x['tau_max']) for x in an['det']), an['S'], an['Rfk'], an['Nq'], an['qp'], an['Rpk'], an['Rck'], an['Rcd'], p['an_zmin'], p['an_zmin_ok']))
print('muro: B=%.2f KA=%.5f Et=%.3f Eq=%.3f T=%.3f Mdst=%.3f N=%.3f Mstb=%.3f vuelco=%.3f d*=%.2f Rd=%.3f desl=%.3f xR=%.4f e=%.4f B/6=%.4f smax=%.2f smin=%.2f' % (
    m['B'], m['KA'], m['Et'], m['Eq'], m['T'], m['Mdst'], m['Nv'], m['Mstb'], m['r_vuelco'], m['dstar'], m['Rd'], m['r_desl'], m['xR'], m['e'], m['B6'], m['smax'], m['smin']))
print('   alzado: Mk=%.3f (%.3f + %.3f) MEd=%.3f mu=%.5f x=%.2f As=%.1f Asmin=%.1f opciones=%s MRd=%.1f' % (m['Mk'], m['Mk_t'], m['Mk_q'], m['MEd'], m['mu'], m['x'], m['As'], m['Asmin'], {k: round(v) for k, v in m['arm'].items()}, m['MRd']))
for w in W: print('   %-8s W=%.4f x=%.3f M=%.4f' % (w['n'], w['W'], w['x'], w['M']))
