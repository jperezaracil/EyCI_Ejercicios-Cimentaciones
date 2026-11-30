# -*- coding: utf-8 -*-
"""Guion del ejercicio «Dimensionar y armar una zapata» (P2 de la clase práctica de cimentaciones). Lo importa content.py.
Todos los números salen de prac/res_prac.json (P2, auditado por prac/audit_prac.py); aquí no se teclea ningún resultado.
La auditoría propia de este ejercicio es audit_z2.py."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
P2 = json.load(open(os.path.join(HERE, '..', 'prac', 'res_prac.json')))['P2']

def ejercicio(n, t, F, OP, paso):
    H = P2['hip']; T1 = P2['tant'][0]; Z = P2['Z']; h5a, h5, h4 = T1['hip'][4], Z['hip'][4], Z['hip'][3]
    A4 = P2['arm'][3]; TR = P2['trap']; AM = P2['asmin']; TT = P2['t']; SU = P2['sup']
    a, b, h, g = Z['a'], Z['b'], Z['h'], Z['g']; LB = P2['LB']; d = P2['d']; zi = P2['zi']; fyd = 500 / 1.15; gE = 1.6
    N5, M5, N4, M4 = H[4]['N'], H[4]['M'], H[3]['N'], H[3]['M']
    W5 = Z['W']; V5, e5 = h5['V'], h5['e']; V4 = h4['V']; s04 = h4['s0']; dM4 = 6 * M4 / (b * a * a)
    sB, sBn, smn = A4['sB'], A4['sB_n'], A4['smax_n']; R1, R2, MB = TR['R1'], TR['R2'], TR['M']
    assert (T1['a'], T1['b'], T1['h']) == (4.0, 2.0, 1.0) and (a, b, h) == (5.0, 2.0, 1.25) and LB == 2.325 and d == 1.2 and abs(zi - 1.08) < 1e-12
    assert (N5, M5, N4, M4) == (500.0, 900.0, 900.0, 600.0) and abs(g - 31.25) < 1e-12 and abs(TR['x1'] - 1.1625) < 1e-12 and abs(TR['x2'] - 1.55) < 1e-12

    def zf(**k):
        o = dict(t='zap'); o.update(k); return o
    def im(src, alt, cap=None):
        return dict(t='img', src=src, alt=alt, cap=cap)
    G4 = dict(a=4.0, h=1.0, ap=0.5, kp=0.36, la='4,00 m', lh='1,00 m')
    G5 = dict(a=5.0, h=1.25, ap=0.5, kp=0.36, la='5,00 m', lh='1,25 m')
    GT = dict(a=2.0, h=1.25, ap=0.5, kp=0.36, la='2,00 m', lh='1,25 m')
    N5L, M5L, N4L, M4L = '{N} = 500 kN', '{M} = 900 kN·m', '{N} = 900 kN', '{M} = 600 kN·m'
    AX5 = 'Has usado solo el axil del pilar. Al terreno le llega la carga total, $V = %s$ kN.' % t(V5, 1)
    AX4 = 'Has usado solo el axil del pilar. Al terreno le llega la carga total, con el peso de la zapata.'
    TRAP = im('p2_trap', 'Presiones netas entre la sección B y el borde, partidas en un rectángulo, con resultante R1 a L/2 de B, y un triángulo, con resultante R2 a 2L/3 de B.',
              'El trapecio de presiones netas, en dos piezas.')
    ARMF = im('p2_arm', 'Modelo del Anejo 19: la reacción neta R, a una distancia z_e de B, se equilibra con la compresión del hormigón y la tracción de la armadura, separadas el brazo z_i.',
              'Modelo del Anejo 19, apartado 9.8.2.2.')
    MINF = im('p2_min', 'Una sección justo antes de fisurarse, con la tracción en el hormigón, y recién fisurada, con la tracción en el acero.',
              'El acero mínimo es el que aguanta el momento que fisura la sección.')
    S = []

    # ------------------------------------------------------------------------------------------------ 1 · primer tanteo
    S.append(paso('a1', 'Primer tanteo: 4,00 × 2,00 × 1,00 m',
        r'La hipótesis 5 trae poco axil y mucho momento, ${N = 500}$ kN y ${M = 900}$ kN·m: es la que puede volcar la zapata. Prueba con 4,00 × 2,00 × 1,00 m y cuenta su peso propio.',
        campos=[F('W', 'W', 'kN', T1['W'], 1, [(T1['a'] * T1['b'] * T1['h'], 'Eso es el volumen de la zapata, en m³. Falta multiplicar por el peso específico del hormigón, 25 kN/m³.'),
                                               (T1['a'] * T1['b'] * T1['h'] * 24, '¿Has usado 24 kN/m³? El enunciado da 25 kN/m³ para el hormigón.')]),
                F('V', 'V', 'kN', h5a['V'], 1, [(N5, 'Eso es solo el axil del pilar. Para el vuelco cuenta también el peso de la zapata.'),
                                                (H[0]['N'] + T1['W'], 'Has tomado el axil de la hipótesis 1. La que puede volcar es la 5: $N = 500$ kN.')]),
                F('e', 'e', 'm', h5a['e'], 3, [(M5 / N5, 'Has dividido por el axil del pilar. La excentricidad se mide con la carga total en la base, $V$.')])],
        op=OP(r'El vuelco del DB SE-C, con sus coeficientes 0,9 y 1,8, equivale a $e \leq a/4$. ¿Cumple este tanteo?',
              ('Sí', 0, 'La cuarta parte de la longitud es 1,00 m y la excentricidad, %s m: no cumple.' % n(h5a['e'], 3)), ('No', 1), chip='No cumple el vuelco'),
        pista=r'$$W=a\,b\,h\,\gamma_h\qquad V=N+W\qquad e=\dfrac{M}{V}$$',
        sol=[r'$$W=4{,}00\cdot 2{,}00\cdot 1{,}00\cdot 25=%s\ \mathrm{kN}$$' % t(T1['W'], 1),
             r'$$V=N+W=500+%s=%s\ \mathrm{kN}$$' % (t(T1['W'], 1), t(h5a['V'], 1)),
             r'$$e=\dfrac{900}{%s}=%s\ \mathrm{m}\ >\ 1{,}00\ \mathrm{m}$$' % (t(h5a['V'], 1), t(h5a['e'], 3))],
        lect='Vuelcan 1,8 · 900 = %s kN·m y solo sujetan 0,9 · %s · 2,00 = %s kN·m: se pasa un %s %%. Hace falta más longitud y más peso.'
             % (n(h5a['Mdst'], 0), n(h5a['V'], 1), n(h5a['Mstb'], 0), n(100 * h5a['r_vuelco'] - 100, 0)),
        fa=zf(g=G4, N=N5L, M=M5L, R=dict(e=0.9, lab='{V} = ?', dim='{e} = ?'), lim=dict(e=T1['a'] / 4, lab='{a}/4 = 1,00 m'), dims=True),
        fd=zf(g=G4, N=N5L, M=M5L, R=dict(e=h5a['e'], lab='{V} = %s kN' % n(h5a['V'], 1), dim='{e} = %s m' % n(h5a['e'], 3)), lim=dict(e=T1['a'] / 4, lab='{a}/4 = 1,00 m'), dims=True),
        xd=[dict(t='meter', nom='Vuelco en la hipótesis 5', val=h5a['Mdst'], lim=h5a['Mstb'], lv='%s kN·m' % n(h5a['Mdst'], 0), ll='límite: %s kN·m' % n(h5a['Mstb'], 0))]))

    # ------------------------------------------------------------------------------------------------ 2 · segundo tanteo
    S.append(paso('a2', 'Segundo tanteo: 5,00 × 2,00 × 1,25 m',
        'Un metro más de longitud y el canto que le corresponde, la cuarta parte. Repite la comprobación con la hipótesis 5.',
        campos=[F('W', 'W', 'kN', W5, 1, [(a * b * h, 'Eso es el volumen de la zapata, en m³. Falta multiplicar por el peso específico del hormigón, 25 kN/m³.'),
                                          (a * b * 25, 'Falta el canto: el volumen es $a\\,b\\,h$.'),
                                          (T1['W'], 'Ese es el peso del primer tanteo. Ahora la zapata mide 5,00 × 2,00 × 1,25 m.')]),
                F('V', 'V', 'kN', V5, 1, [(N5, 'Eso es solo el axil del pilar. Para el vuelco cuenta también el peso de la zapata.'),
                                          (h5a['V'], 'Esa es la carga del primer tanteo. Ahora la zapata pesa %s kN.' % n(W5, 1))]),
                F('e', 'e', 'm', e5, 3, [(M5 / N5, 'Has dividido por el axil del pilar. La excentricidad se mide con la carga total en la base, $V$.'),
                                         (h5a['e'], 'Esa es la excentricidad del primer tanteo. Con más peso, la resultante se acerca al centro.')])],
        op=OP(r'¿Cumple ahora el vuelco, $e \leq a/4$?', ('Sí', 1), ('No', 0, 'La cuarta parte de la longitud es 1,25 m y la excentricidad, %s m: cumple.' % n(e5, 3)), chip='Cumple el vuelco'),
        pista=r'$$W=a\,b\,h\,\gamma_h\qquad V=N+W\qquad e=\dfrac{M}{V}$$',
        sol=[r'$$W=5{,}00\cdot 2{,}00\cdot 1{,}25\cdot 25=%s\ \mathrm{kN}$$' % t(W5, 1),
             r'$$V=N+W=500+%s=%s\ \mathrm{kN}$$' % (t(W5, 1), t(V5, 1)),
             r'$$e=\dfrac{900}{%s}=%s\ \mathrm{m}\ \leq\ 1{,}25\ \mathrm{m}$$' % (t(V5, 1), t(e5, 3))],
        lect='El vuelco queda al %s %%: 1,8 · 900 = %s kN·m frente a 0,9 · %s · 2,50 = %s kN·m. Y la zapata es rígida: vuela %s m desde el pilar, menos que dos veces su canto.'
             % (n(100 * h5['r_vuelco'], 0), n(h5['Mdst'], 0), n(V5, 1), n(h5['Mstb'], 0), n(Z['v'], 2)),
        fa=zf(g=G5, N=N5L, M=M5L, R=dict(e=1.0, lab='{V} = ?', dim='{e} = ?'), lim=dict(e=a / 4, lab='{a}/4 = 1,25 m'), dims=True),
        fd=zf(g=G5, N=N5L, M=M5L, R=dict(e=e5, lab='{V} = %s kN' % n(V5, 1), dim='{e} = %s m' % n(e5, 3)), lim=dict(e=a / 4, lab='{a}/4 = 1,25 m'), dims=True),
        xd=[dict(t='meter', nom='Vuelco en la hipótesis 5', val=h5['Mdst'], lim=h5['Mstb'], lv='%s kN·m' % n(h5['Mdst'], 0), ll='límite: %s kN·m' % n(h5['Mstb'], 0))]))

    # ------------------------------------------------------------------------------------------------ 3 · presión máxima, hipótesis 5
    S.append(paso('a3', 'Hipótesis 5: presión sobre el terreno',
        r'Con la zapata de 5,00 × 2,00 × 1,25 m, la resultante de la hipótesis 5 cae a ${e = %s}$ m del centro, más que ${a/6 = 0{,}833}$ m: la base despega y la ley de presiones es un triángulo.' % t(e5, 3),
        campos=[F('x', 'x', 'm', h5['x'], 3, [(a / 2 - e5, 'Esa es la distancia de la resultante al borde. La zona comprimida mide tres veces esa distancia.'),
                                              (3 * e5, 'La zona comprimida se mide desde el borde cargado: es $3\\,(a/2-e)$, no $3\\,e$.')]),
                F('smax', r'\sigma_{max}', 'kPa', h5['smax'], 1,
                  [(h5['s0'] * (1 + 6 * e5 / a), 'Has usado la ley trapecial, pero la base despega: en el otro borde daría tracciones. Con despegue, la ley es un triángulo de base $x$.'),
                   (V5 / (h5['x'] * b), 'Falta el 2: la ley es triangular, y la presión máxima es el doble de la media en la zona comprimida.'),
                   (2 * V5 / (h5['x'] * a), 'Has dividido por el lado largo. La zona comprimida mide $x$ por el lado corto, 2,00 m.'),
                   (2 * N5 / (h5['x'] * b), AX5)])],
        op=OP('¿Cumple los 400 kPa admisibles?', ('Sí', 1), ('No', 0, '%s kPa queda muy por debajo de 400 kPa.' % n(h5['smax'], 1)), chip='Cumple los 400 kPa'),
        pista=r'$$x=3\left(\dfrac{a}{2}-e\right)\qquad \sigma_{max}=\dfrac{2\,V}{x\,b}$$ El momento fija cuánta base apoya, $x$; el equilibrio vertical da después la presión.',
        sol=[r'$$e=\dfrac{900}{%s}=%s\ \mathrm{m}$$' % (t(V5, 1), t(e5, 4)),
             r'$$x=3\,(2{,}50-%s)=%s\ \mathrm{m}$$' % (t(e5, 4), t(h5['x'], 3)),
             r'$$\sigma_{max}=\dfrac{2\cdot %s}{%s\cdot 2{,}00}=%s\ \mathrm{kPa}\ \leq\ 400\ \mathrm{kPa}$$' % (t(V5, 1), t(h5['x'], 3), t(h5['smax'], 1))],
        lect='Apoya el %s %% de la base y el terreno trabaja al %s %%. En esta zapata no manda la presión, sino el vuelco.' % (n(h5['pct'], 0), n(100 * h5['smax'] / P2['qadm'], 0)),
        fa=zf(g=G5, N=N5L, M=M5L, R=dict(e=e5, lab='{V}', dim='{e} = %s m' % n(e5, 3)), pres=dict(k='tri', s1=0, s2=150, x=3.6, real=False, l2='?', lx='{x} = ?')),
        fd=zf(g=G5, N=N5L, M=M5L, R=dict(e=e5, lab='{V}', dim='{e} = %s m' % n(e5, 3)),
              pres=dict(k='tri', s1=0, s2=h5['smax'], x=h5['x'], real=True, l2='%s kPa' % n(h5['smax'], 1), lx='{x} = %s m' % n(h5['x'], 3))),
        xd=[dict(t='meter', nom='Presión máxima en la hipótesis 5', val=h5['smax'], lim=P2['qadm'], lv='%s kPa' % n(h5['smax'], 1), ll='límite: 400 kPa')]))

    # ------------------------------------------------------------------------------------------------ 4 · presiones, hipótesis 4
    S.append(paso('a4', 'Hipótesis 4: la que más flecta la zapata',
        r'Para armar hace falta la hipótesis que más flecta la zapata. Es la 4, que junta mucho axil y mucho momento: ${N = 900}$ kN y ${M = 600}$ kN·m. Su resultante cae dentro del núcleo central: toda la base comprime y la ley es un trapecio.',
        campos=[F('V', 'V', 'kN', V4, 1, [(N4, 'Eso es solo el axil del pilar. Falta sumar el peso de la zapata, %s kN.' % n(W5, 1)),
                                          (N4 + T1['W'], 'Ese peso es el del primer tanteo. La zapata adoptada pesa %s kN.' % n(W5, 1)),
                                          (V5, 'Esa es la carga de la hipótesis 5. En la 4, el axil es 900 kN.')]),
                F('smax', r'\sigma_{max}', 'kPa', h4['smax'], 2,
                  [(N4 / (a * b) + dM4, AX4),
                   (s04 + M4 / (b * a * a), 'Falta el 6 en el término del momento.'),
                   (s04 + 6 * M4 / (a * b * b), 'El momento actúa en la dirección larga: el lado que va al cuadrado es el de 5,00 m.'),
                   (h4['smin'], 'Ese es el borde menos cargado. El máximo lleva el signo más.')]),
                F('smin', r'\sigma_{min}', 'kPa', h4['smin'], 2,
                  [(N4 / (a * b) - dM4, AX4),
                   (s04 - M4 / (b * a * a), 'Falta el 6 en el término del momento.'),
                   (h4['smax'], 'Ese es el borde más cargado. El mínimo lleva el signo menos.')])],
        pista=r'$$V=N+W\qquad \sigma=\dfrac{V}{a\,b}\pm\dfrac{6\,M}{b\,a^2}$$',
        sol=[r'$$V=900+%s=%s\ \mathrm{kN}$$' % (t(W5, 1), t(V4, 1)),
             r'$$e=\dfrac{600}{%s}=%s\ \mathrm{m}\ \leq\ 0{,}833\ \mathrm{m}$$' % (t(V4, 1), t(h4['e'], 3)),
             r'$$\dfrac{V}{a\,b}=\dfrac{%s}{5{,}00\cdot 2{,}00}=%s\ \mathrm{kPa}$$' % (t(V4, 1), t(s04, 2)),
             r'$$\dfrac{6\,M}{b\,a^2}=\dfrac{6\cdot 600}{2{,}00\cdot 5{,}00^2}=%s\ \mathrm{kPa}$$' % t(dM4, 2),
             r'$$\sigma=%s\pm %s=%s\ \mathrm{y}\ %s\ \mathrm{kPa}$$' % (t(s04, 2), t(dM4, 2), t(h4['smax'], 2), t(h4['smin'], 2))],
        lect='La presión máxima, %s kPa, es casi la de la hipótesis 5 (%s kPa). Pero aquí apoya toda la base y la reacción es mucho mayor: por eso es la que más flecta la zapata.'
             % (n(h4['smax'], 2), n(h5['smax'], 1)),
        fa=zf(g=G5, N=N4L, M=M4L, R=dict(e=h4['e'], lab='{V}', dim=None), pres=dict(k='trap', s1=45, s2=160, x=a, real=False, l1='?', l2='?')),
        fd=zf(g=G5, N=N4L, M=M4L, R=dict(e=h4['e'], lab='{V}', dim=None),
              pres=dict(k='trap', s1=h4['smin'], s2=h4['smax'], x=a, real=True, l1='%s kPa' % n(h4['smin'], 2), l2='%s kPa' % n(h4['smax'], 2)))))

    # ------------------------------------------------------------------------------------------------ 5 · presiones netas en B
    NETA = zf(g=G5, N=N4L, M=M4L, note='presiones netas', B=dict(x=P2['xB'], lab='%s kPa' % n(sBn, 2)),
              pres=dict(k='trap', s1=h4['smin'] - g, s2=smn, x=a, real=True, l1='%s kPa' % n(h4['smin'] - g, 2), l2='%s kPa' % n(smn, 2)))
    S.append(paso('a5', 'Presiones netas en la sección B',
        r'Para armar no cuenta el peso propio de la zapata: baja directo al terreno y no la flecta. Se resta su presión, ${25\cdot 1{,}25 = %s}$ kPa, y quedan las presiones netas. '
        r'La sección de cálculo, B, está 0,075 m por dentro de la cara del pilar: a ${L = 2{,}325}$ m del borde más cargado.' % t(g, 2),
        campos=[F('sB', r'\sigma_B', 'kPa', sB, 2,
                  [(h4['smax'] - (h4['smax'] - h4['smin']) * 2.25 / a, 'Has cortado por la cara del pilar. B está 0,075 m más adentro: $L = 2{,}325$ m.'),
                   (s04, 'Has cortado por el eje del pilar. B está a 0,175 m del eje, hacia el borde más cargado: $L = 2{,}325$ m.'),
                   (h4['smin'] + (h4['smax'] - h4['smin']) * LB / a, 'Has medido $L$ desde el borde menos cargado. B está a 2,325 m del borde de la presión máxima.')]),
                F('sBn', r'\sigma_{B,\mathrm{neta}}', 'kPa', sBn, 2,
                  [(sB, 'Esa es la presión total en B. Falta restar el peso propio, %s kPa.' % n(g, 2)),
                   (sB - 25, 'El peso propio por metro cuadrado es $25\\cdot 1{,}25 = %s$ kPa, no 25.' % t(g, 2))]),
                F('smn', r'\sigma_{max,\mathrm{neta}}', 'kPa', smn, 2,
                  [(h4['smax'], 'Esa es la presión total en el borde. Falta restar el peso propio, %s kPa.' % n(g, 2)),
                   (h4['smax'] - 25, 'El peso propio por metro cuadrado es $25\\cdot 1{,}25 = %s$ kPa, no 25.' % t(g, 2))])],
        pista=r'$$\sigma_B=\sigma_{max}-(\sigma_{max}-\sigma_{min})\,\dfrac{L}{a}\qquad \sigma_{\mathrm{neta}}=\sigma-\gamma_h\,h$$ La presión total en B se saca interpolando entre los dos bordes.',
        sol=[r'$$\begin{aligned}\sigma_B&=%s-(%s-%s)\cdot\dfrac{2{,}325}{5{,}00}\\&=%s\ \mathrm{kPa}\end{aligned}$$' % (t(h4['smax'], 2), t(h4['smax'], 2), t(h4['smin'], 2), t(sB, 2)),
             r'$$\sigma_{B,\mathrm{neta}}=%s-%s=%s\ \mathrm{kPa}$$' % (t(sB, 2), t(g, 2), t(sBn, 2)),
             r'$$\sigma_{max,\mathrm{neta}}=%s-%s=%s\ \mathrm{kPa}$$' % (t(h4['smax'], 2), t(g, 2), t(smn, 2))],
        lect='Restar el peso propio en todos los puntos es lo mismo que calcular las presiones solo con el axil del pilar: de media, 900/(5,00 · 2,00) = %s kPa en lugar de %s.'
             % (n(N4 / (a * b), 0), n(s04, 2)),
        fa=zf(g=G5, N=N4L, M=M4L, B=dict(x=P2['xB'], lab='{σ|B} = ?'),
              pres=dict(k='trap', s1=h4['smin'], s2=h4['smax'], x=a, real=True, l1='%s kPa' % n(h4['smin'], 2), l2='%s kPa' % n(h4['smax'], 2))),
        fd=NETA))

    # ------------------------------------------------------------------------------------------------ 6 · momento respecto a B
    S.append(paso('a6', 'Momento respecto a B, pieza a pieza',
        r'Entre B y el borde, el trapecio de presiones netas se parte en un rectángulo, de altura $\sigma_{B,\mathrm{neta}}$, y un triángulo con lo que falta hasta $\sigma_{max,\mathrm{neta}}$. '
        r'Cada pieza empuja la zapata hacia arriba con su resultante, y cada resultante tiene su brazo respecto a B.',
        campos=[F('R1', 'R_1', 'kN', R1, 1, [(sBn * LB, 'Falta el ancho de la zapata: la pieza mide 2,00 m en la otra dirección.'),
                                             (sB * b * LB, 'Has usado la presión total en B. Para armar van las presiones netas.')]),
                F('R2', 'R_2', 'kN', R2, 1, [((smn - sBn) * b * LB, 'Falta el ½: esa pieza es un triángulo.'),
                                             (0.5 * (smn - (h4['smin'] - g)) * b * LB, 'El triángulo va de la presión neta en B a la del borde más cargado, no desde el otro borde.')]),
                F('MB', 'M_B', 'kN·m', MB, 1, [((R1 + R2) * LB / 2, 'La resultante del triángulo no está a $L/2$ de B, sino a $2L/3$.'),
                                               (R1 * LB / 2 + R2 * LB / 3, 'El triángulo tiene su presión mayor en el borde: su resultante queda a $2L/3$ de B, no a $L/3$.'),
                                               (sB * b * LB * LB / 2 + R2 * 2 * LB / 3, 'Has usado la presión total en B. Para armar van las presiones netas.')])],
        pista=r'$$R_1=\sigma_{B,\mathrm{neta}}\,b\,L\qquad R_2=\tfrac{1}{2}\,(\sigma_{max,\mathrm{neta}}-\sigma_{B,\mathrm{neta}})\,b\,L\qquad M_B=R_1\,\dfrac{L}{2}+R_2\,\dfrac{2\,L}{3}$$',
        sol=[r'$$R_1=%s\cdot 2{,}00\cdot 2{,}325=%s\ \mathrm{kN}$$' % (t(sBn, 2), t(R1, 2)),
             r'$$R_2=\tfrac{1}{2}\cdot(%s-%s)\cdot 2{,}00\cdot 2{,}325=%s\ \mathrm{kN}$$' % (t(smn, 2), t(sBn, 2), t(R2, 2)),
             r'$$\begin{aligned}M_B&=%s\cdot 1{,}1625+%s\cdot 1{,}550\\&=%s\ \mathrm{kN{\cdot}m}\end{aligned}$$' % (t(R1, 2), t(R2, 2), t(MB, 2))],
        lect='Es la misma cuenta que la fórmula de los apuntes, hecha pieza a pieza. La reacción total es %s kN y actúa a %s m de B.' % (n(A4['R'], 1), n(A4['ze'], 3)),
        fa=NETA, fd=TRAP))

    # ------------------------------------------------------------------------------------------------ 7 · tracción y armadura de cálculo
    S.append(paso('a7', 'Tracción y armadura de cálculo',
        r'El momento se mayora con ${\gamma_E = 1{,}6}$ y se reparte entre la compresión del hormigón y la tracción de la armadura, separadas el brazo ${z_i = 0{,}9\,d}$. '
        r'Con 50 mm de recubrimiento mecánico, ${d = 1{,}25 - 0{,}05 = 1{,}20}$ m. Acero B 500 S: ${f_{yd} = 500/1{,}15 = 434{,}78}$ N/mm².',
        campos=[F('Fs', 'F_s', 'kN', A4['Fs'], 1, [(MB / zi, 'Falta mayorar el momento: $\\gamma_E = 1{,}6$.'),
                                                   (gE * MB / d, 'El brazo interno es $z_i = 0{,}9\\,d$, no $d$.'),
                                                   (gE * MB / (0.9 * h), 'El canto útil es $d = 1{,}20$ m, no el canto total.')]),
                F('As', 'A_s', 'mm²', A4['As'], 0, [(A4['Fs'] * 1e3 / 500, 'Has dividido por $f_{yk}$. La armadura trabaja a $f_{yd} = 434{,}78$ N/mm².'),
                                                    (MB / zi * 1e3 / fyd, 'Falta mayorar el momento: $\\gamma_E = 1{,}6$.')])],
        pista=r'$$F_s=\dfrac{\gamma_E\,M_B}{z_i}\qquad z_i=0{,}9\,d\qquad A_s=\dfrac{F_s}{f_{yd}}$$ Pasa la fuerza a newtons para obtener milímetros cuadrados.',
        sol=[r'$$F_s=\dfrac{1{,}6\cdot %s}{0{,}9\cdot 1{,}20}=%s\ \mathrm{kN}$$' % (t(MB, 2), t(A4['Fs'], 1)),
             r'$$A_s=\dfrac{%s\cdot 10^3}{434{,}78}=%s\ \mathrm{mm^2}$$' % (t(A4['Fs'], 1), t(A4['As'], 0))],
        lect='Es poco acero para una sección de 2000 × 1250 mm. Falta comprobar la cuantía mínima.',
        fa=TRAP, fd=ARMF))

    # ------------------------------------------------------------------------------------------------ 8 · armadura mínima, dirección larga
    Wl = AM['W'] / 1e6
    S.append(paso('a8', 'Armadura mínima en la dirección larga',
        r'Aunque el cálculo pida menos, hay que poner el acero que aguanta el momento que fisura la sección: ${A_{s,min} = W\,f_{ctm,fl}/(z\,f_{yd})}$, con ${z = 0{,}8\cdot 1250 = 1000}$ mm. '
        r'Las barras largas cruzan una sección de 2000 × 1250 mm. Con ese canto, ${f_{ctm,fl} = f_{ctm} = 2{,}9}$ N/mm² en un HA-30.',
        campos=[F('W', 'W', '·10⁶ mm³', Wl, 2, [(5000 * 1250 ** 2 / 6 / 1e6, 'Esa es la sección de la otra dirección. Las barras largas cruzan una sección de 2000 mm de ancho.'),
                                               (2000 * 1250 ** 2 / 12 / 1e6, 'El módulo resistente de un rectángulo es $b\\,h^2/6$, no entre 12.')]),
                F('Asmin', 'A_{s,min}', 'mm²', AM['As'], 0, [(AM['W'] * AM['ffl'] / (1250 * fyd), 'El brazo es $z = 0{,}8\\,h = 1000$ mm, no el canto entero.'),
                                                             (AM['W'] * AM['ffl'] / (AM['z'] * 500), 'Has dividido por $f_{yk}$. Va $f_{yd} = 434{,}78$ N/mm².')])],
        op=OP('¿Qué armadura va en la dirección larga? Cada Ø 20 tiene 314 mm².',
              ('9 Ø 20', 0, 'Con 9 Ø 20 se cubre el cálculo, %s mm², pero la mínima es mayor: %s mm².' % (n(A4['As'], 0), n(AM['As'], 0))),
              ('11 Ø 20', 0, '11 Ø 20 son %s mm²: no llegan a los %s mm² de la mínima.' % (n(11 * P2['Afi'], 0), n(AM['As'], 0))),
              ('12 Ø 20', 1), chip='12 Ø 20 en la dirección larga'),
        pista=r'$$W=\dfrac{b\,h^2}{6}\qquad A_{s,min}=\dfrac{W\,f_{ctm,fl}}{z\,f_{yd}}$$ $W$ es el módulo resistente de la sección sin fisurar, con $b = 2000$ mm y $h = 1250$ mm.',
        sol=[r'$$W=\dfrac{2000\cdot 1250^2}{6}=%s\cdot 10^6\ \mathrm{mm^3}$$' % t(Wl, 2),
             r'$$A_{s,min}=\dfrac{%s\cdot 10^6\cdot 2{,}9}{1000\cdot 434{,}78}=%s\ \mathrm{mm^2}$$' % (t(Wl, 2), t(AM['As'], 0)),
             'El cálculo pedía %s mm²: manda la mínima. Con Ø 20 hacen falta 12 barras, que suman %s mm².' % (n(A4['As'], 0), n(P2['As_l'], 0))],
        lect='El momento que fisura la sección, %s kN·m, es mayor que el de cálculo, %s kN·m: por eso manda la mínima. Las 12 barras quedan a %s mm.'
             % (n(P2['min_l']['Mfis'], 0), n(A4['MBd'], 0), n(P2['sep_l'], 0)),
        fa=MINF, fd=MINF))

    # ------------------------------------------------------------------------------------------------ 9 · dirección corta
    Wc = TT['asmin']['W'] / 1e6
    S.append(paso('a9', 'Armadura en la dirección corta',
        r'La zapata también vuela a los lados del pilar, 0,75 m. En esa dirección no hay momento y manda el axil mayor, el de la hipótesis 1: presión neta ${1000/(5{,}00\cdot 2{,}00) = 100}$ kPa. '
        r'La sección B queda a ${0{,}75 + 0{,}075 = 0{,}825}$ m del borde. Las barras cortas van encima de las largas: ${d = 1{,}20 - 0{,}02 = 1{,}18}$ m.',
        campos=[F('R', 'R', 'kN', TT['R'], 1, [(TT['p'] * TT['Lt'] * b, 'La franja que vuela mide 5,00 m de largo, no 2,00.'),
                                               (TT['p'] * TT['vuelo'] * a, 'B no está en la cara del pilar, sino 0,075 m más adentro: la franja mide 0,825 m.'),
                                               (Z['hip'][0]['s0'] * TT['Lt'] * a, 'Esa presión lleva el peso propio. Para armar va la neta: 100 kPa.')]),
                F('Fs', 'F_s', 'kN', TT['Fs'], 1, [(TT['R'] * TT['ze'] / TT['zi'], 'Falta mayorar: $\\gamma_E = 1{,}6$.'),
                                                   (gE * TT['R'] * TT['Lt'] / TT['zi'], 'Con presión uniforme, la resultante está en el centro de la franja: $z_e = 0{,}825/2$.'),
                                                   (gE * TT['R'] * TT['ze'] / zi, 'Las barras cortas van encima de las largas: $d = 1{,}18$ m y $z_i = 0{,}9\\cdot 1{,}18$.')]),
                F('As', 'A_s', 'mm²', TT['As'], 0, [(TT['Fs'] * 1e3 / 500, 'Has dividido por $f_{yk}$. La armadura trabaja a $f_{yd} = 434{,}78$ N/mm².')]),
                F('Asmin', 'A_{s,min}', 'mm²', TT['asmin']['As'], 0, [(AM['As'], 'Esa es la mínima de la dirección larga. Las barras cortas cruzan una sección de 5000 × 1250 mm.')])],
        pista=r'$$R=\sigma_{\mathrm{neta}}\,L_t\,a\qquad F_s=\dfrac{\gamma_E\,R\,z_e}{0{,}9\,d}\qquad A_{s,min}=\dfrac{W\,f_{ctm,fl}}{z\,f_{yd}}$$ Con presión uniforme, $z_e$ es la mitad de la franja. Para la mínima, $b = 5000$ mm.',
        sol=[r'$$R=100\cdot 0{,}825\cdot 5{,}00=%s\ \mathrm{kN}$$' % t(TT['R'], 1),
             r'$$F_s=\dfrac{1{,}6\cdot %s\cdot 0{,}4125}{0{,}9\cdot 1{,}18}=%s\ \mathrm{kN}$$' % (t(TT['R'], 1), t(TT['Fs'], 1)),
             r'$$A_s=\dfrac{%s\cdot 10^3}{434{,}78}=%s\ \mathrm{mm^2}$$' % (t(TT['Fs'], 1), t(TT['As'], 0)),
             r'$$W=\dfrac{5000\cdot 1250^2}{6}=%s\cdot 10^6\ \mathrm{mm^3}$$' % t(Wc, 2),
             r'$$A_{s,min}=\dfrac{%s\cdot 10^6\cdot 2{,}9}{1000\cdot 434{,}78}=%s\ \mathrm{mm^2}$$' % (t(Wc, 2), t(TT['asmin']['As'], 0))],
        lect='Vuelve a mandar la mínima: %s Ø 20, que suman %s mm², a %s mm. El cálculo pedía casi 15 veces menos.' % (TT['nb'], n(TT['As_disp'], 0), n(TT['sep'], 0)),
        fa=zf(g=GT, N='{N} = 1000 kN', note='presión neta', B=dict(x=P2['xB'], lab=None), pres=dict(k='uni', s1=TT['p'], s2=TT['p'], x=b, real=True, l2='100 kPa')),
        fd=im('p2_corta', 'Planta con las dos familias de barras y sección transversal: la franja de 0,825 m recibe 100 kPa; su resultante actúa a media franja de B y el brazo interno es 1,062 m.',
              'Dirección corta: la franja que vuela 0,825 m desde B.')))
    assert abs(TT['asmin']['As'] / TT['As'] - 14.7) < 0.1 and TT['nb'] == 28 and P2['nb_l'] == 12

    return dict(id='armar', tipo='Zapata', titulo='Dimensionar y armar una zapata', lema='¿Qué zapata vale para las cinco hipótesis, y con qué armadura?',
        enun=['Zapata bajo un pilar de 0,50 × 0,50 m. HA-30 y B 500 S. Hormigón de 25 kN/m³.',
              r'Cinco hipótesis de carga en la base del pilar, sin mayorar. $N$ (kN) y $M$ (kN·m): 1000 y 0 · 200 y 300 · 400 y 300 · 900 y 600 · 500 y 900.',
              'Son una u otra, nunca a la vez: la zapata tiene que valer para las cinco.',
              'Presión admisible del terreno: 400 kPa. El terreno no admite tracciones.',
              r'Para armar: $\gamma_E = 1{,}6$ sobre los efectos, 50 mm de recubrimiento mecánico y barras Ø 20.'],
        nota='El momento actúa en la dirección larga. El ancho se fija en 2,00 m y el canto, en la cuarta parte de la longitud.',
        pide='Dimensiones de la zapata, presiones sobre el terreno y armadura en las dos direcciones.',
        fig=im('p2_enun', 'Alzado y planta de la zapata: pilar de 0,50 m; la longitud, el ancho y el canto están por determinar. El momento actúa en la dirección larga.'),
        pasos=S,
        fin=dict(titulo='Zapata de 5,00 × 2,00 × 1,25 m con Ø 20 en las dos direcciones',
                 filas=[['Dimensiones', '5,00 × 2,00 × 1,25 m, por el vuelco de la hipótesis 5: al %s %%' % n(100 * h5['r_vuelco'], 0)],
                        ['Presión máxima', '%s kPa en la hipótesis 5: el %s %% de la admisible' % (n(h5['smax'], 1), n(100 * h5['smax'] / P2['qadm'], 0))],
                        ['Dirección larga', '%s mm² de cálculo y %s mm² de mínima: 12 Ø 20 a %s mm' % (n(A4['As'], 0), n(AM['As'], 0), n(P2['sep_l'], 0))],
                        ['Dirección corta', '%s mm² de cálculo y %s mm² de mínima: 28 Ø 20 a %s mm' % (n(TT['As'], 0), n(TT['asmin']['As'], 0), n(TT['sep'], 0))],
                        ['Cara superior', 'En la hipótesis 5 tracciona con %s N/mm², frente a %s: no pide armadura por cálculo' % (n(SU['sig'], 2), n(SU['fctd_pl'], 2))]],
                 idea='Las dimensiones salen del vuelco y la armadura, de la cuantía mínima. El peso propio cuenta para el terreno y se descuenta para armar.',
                 fig=im('p2_sol', 'Planta y sección de la zapata armada: 12 Ø 20 en la dirección larga, a 169 mm, y 28 Ø 20 en la corta, a 180 mm.')))
