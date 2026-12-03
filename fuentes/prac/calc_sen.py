# -*- coding: utf-8 -*-
"""Tres ejercicios sencillos para la práctica guiada (3/12/2026): una zapata, un pilote y un muro, de 3 o 4 pasos cada uno.
Datos redondos elegidos para que los resultados salgan limpios. Escribe res_sen.json, que lee web/content_s.py.
La auditoría por otro camino es web/audit_s.py.
Criterios, los del curso y los apuntes: DB SE-C tabla 2.1 (vuelco 0,9/1,8; deslizamiento 1,5; pilotes 3), 4.3.1.3 (área equivalente),
tabla 5.1 (tope de pilotes perforados entubados en suelo firme: 5 MPa), F.2.2.1 (q_p = f_N·N en MPa, f_N = 0,2 en perforados;
τ_f = 2,5·N en kPa, que el DB da para hincados y en el curso se aplica a perforados), 6.2.3 (K_A), 6.3.3.2.3 (δ* = 2/3 φ′)."""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
R = {}

# ------------------------------------------------------------------------------------------- zapata
z = dict(a=2.0, b=2.0, h=0.6, ap=0.4, N=600.0, M=60.0, gc=25.0, qadm=250.0)
z['W'] = z['a'] * z['b'] * z['h'] * z['gc']
z['V'] = z['N'] + z['W']
z['e'] = z['M'] / z['V']
z['a6'] = z['a'] / 6
z['smed'] = z['V'] / (z['a'] * z['b'])
z['smax'] = z['smed'] * (1 + 6 * z['e'] / z['a'])
z['smin'] = z['smed'] * (1 - 6 * z['e'] / z['a'])
z['as'] = z['a'] - 2 * z['e']
z['qb'] = z['V'] / (z['as'] * z['b'])
assert z['e'] <= z['a6'] and z['qb'] <= z['qadm']
R['Z'] = z

# ------------------------------------------------------------------------------------------- pilote
p = dict(N=1200.0, sig=5000.0, Nspt=30.0, fN=0.2, kf=2.5, gR=3.0, Dadop=0.60)
p['Amin'] = p['N'] / p['sig']
p['Dmin'] = math.sqrt(4 * p['Amin'] / math.pi)
p['A'] = math.pi * p['Dadop'] ** 2 / 4
p['per'] = math.pi * p['Dadop']
p['qp'] = p['fN'] * p['Nspt'] * 1000          # kPa
p['Rpk'] = p['qp'] * p['A']
p['tau'] = p['kf'] * p['Nspt']                 # kPa
p['rf'] = p['tau'] * p['per']                  # kN por metro de pilote
p['Lmin'] = (p['gR'] * p['N'] - p['Rpk']) / p['rf']
p['L'] = math.ceil(p['Lmin'] * 2) / 2          # al medio metro
p['Rfk'] = p['rf'] * p['L']
p['Rck'] = p['Rpk'] + p['Rfk']
p['Rcd'] = p['Rck'] / p['gR']
p['Qtope'] = p['sig'] * p['A']
assert p['Dmin'] < p['Dadop'] and p['Rcd'] >= p['N'] and p['Nspt'] <= 50 and p['L'] == 13.5
R['P'] = p

# ------------------------------------------------------------------------------------------- muro
m = dict(H=4.0, ha=3.5, hz=0.5, ea=0.3, pun=0.6, tal=2.0, g=18.0, phi=30.0, gc=25.0, phib=33.0, gR=1.5)
m['B'] = m['pun'] + m['ea'] + m['tal']
m['KA'] = math.tan(math.radians(45 - m['phi'] / 2)) ** 2
m['E'] = 0.5 * m['KA'] * m['g'] * m['H'] ** 2
m['yE'] = m['H'] / 3
m['Mdst'] = m['E'] * m['yE']
W = [dict(n='zapata', W=m['B'] * m['hz'] * m['gc'], x=m['B'] / 2),
     dict(n='alzado', W=m['ea'] * m['ha'] * m['gc'], x=m['pun'] + m['ea'] / 2),
     dict(n='tierras', W=m['tal'] * m['ha'] * m['g'], x=m['pun'] + m['ea'] + m['tal'] / 2)]
for w in W: w['M'] = w['W'] * w['x']
m['pesos'] = W
m['Nv'] = sum(w['W'] for w in W)
m['Mstb'] = sum(w['M'] for w in W)
m['r_vuelco'] = 1.8 * m['Mdst'] / (0.9 * m['Mstb'])
m['dstar'] = 2 / 3 * m['phib']
m['Rd'] = m['Nv'] * math.tan(math.radians(m['dstar'])) / m['gR']
m['r_desl'] = m['E'] / m['Rd']
assert m['E'] > 0.1 * m['Nv'] and m['r_vuelco'] < 1 and m['r_desl'] < 1
R['M'] = m

json.dump(R, open(os.path.join(HERE, 'res_sen.json'), 'w'), indent=1)
print('zapata: W=%.2f V=%.2f e=%.5f smax=%.3f smin=%.3f a*=%.4f qb=%.3f' % (z['W'], z['V'], z['e'], z['smax'], z['smin'], z['as'], z['qb']))
print('pilote: Amin=%.4f Dmin=%.4f A=%.5f qp=%.0f Rpk=%.2f tau=%.1f rf=%.3f Lmin=%.3f L=%.1f Rfk=%.2f Rck=%.2f Rcd=%.2f' % (
    p['Amin'], p['Dmin'], p['A'], p['qp'], p['Rpk'], p['tau'], p['rf'], p['Lmin'], p['L'], p['Rfk'], p['Rck'], p['Rcd']))
print('muro: B=%.2f KA=%.5f E=%.3f Mdst=%.3f N=%.3f Mstb=%.4f vuelco=%.3f d*=%.1f Rd=%.3f desl=%.3f' % (
    m['B'], m['KA'], m['E'], m['Mdst'], m['Nv'], m['Mstb'], m['r_vuelco'], m['dstar'], m['Rd'], m['r_desl']))
for w in W: print('   %-8s W=%.4f x=%.3f M=%.4f' % (w['n'], w['W'], w['x'], w['M']))
