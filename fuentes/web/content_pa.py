# -*- coding: utf-8 -*-
"""Guion del ejercicio «El mismo pilote, por el método analítico»: el pilote del ejercicio del SPT (3000 kN, Ø 0,85 m) resuelto con el
método analítico del DB SE-C (anejo F, apdo. F.2.1) y los parámetros del terreno de la clase práctica. Lo importa content.py.
Los números salen de prac/res_prac.json (clave P4a, que escribe prac/calc_prac.py); la auditoría propia es audit_pa.py."""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
RR = json.load(open(os.path.join(HERE, '..', 'prac', 'res_prac.json')))
P, P4 = RR['P4a'], RR['P4']

def ejercicio(n, t, F, OP, paso):
    p = P['p']; det = P['det']; sv = P['sv']; per = P['per']; A = P['A']; S15 = P['S15']; spt = P['spt']
    s4, s5, s9, s15, s17 = sv['-4'], sv['-5'], sv['-9'], sv['-15'], sv['-17']
    dI, dII, dIII, dIV = det
    NqIII, NqIV = P['capas'][2]['Nq'], P['capas'][3]['Nq']
    assert P['zt'] == -17.0 and abs(P['D'] - 0.85) < 1e-12 and P['Q'] == 3000.0 and [c['gam'] for c in P['capas']] == [18.0, 18.5, 19.0, 21.0] and P['NF'] == -5.0
    assert [c['phi'] for c in P['capas']] == [15.0, 20.0, 25.0, 35.0] and abs(P['zona']['d6'] - 5.1) < 1e-9 and p['qp'] == p['qp0'] < 20000 and all(x['tau_max'] <= x['lim'] for x in det)
    assert abs(p['tr_pas'][0]['L'] - 3.1) < 1e-9 and abs(p['tr_pas'][1]['L'] - 2.0) < 1e-9 and abs(p['Nq_act'] - NqIV) < 1e-9

    def pf(**k):
        o = dict(t='pil', D='Ø 0,85 m', nf=-5, capl=['γ = 18 · φ′ = 15°', 'γ = 18,5 · φ′ = 20°', 'γ = 19 · φ′ = 25°', 'γ = 21 · φ′ = 35°']); o.update(k); return o
    def kfs(x):
        """0,75·tg φ′ con las cifras justas para que el producto escrito dé el resultado redondeado."""
        for dd in (4, 5, 6):
            if abs(round(round(x['kf'], dd) * x['I'], 1) - round(x['S'] + 1e-12, 1)) < 1e-9 and abs(round(x['kf'], dd) * x['I'] - round(x['S'] + 1e-12, 1)) < 0.049: return t(x['kf'], dd)
        raise AssertionError(x['nom'])
    # diagramas a lo largo del fuste
    SV = [[0, 0], [-4, s4], [-5, s5], [-9, s9], [-15, s15]]
    SVL = [[-4, s4, n(s4, 1), -1], [-5, s5, n(s5, 1), 10], [-9, s9, n(s9, 1), -1], [-15, s15, '%s kPa' % n(s15, 1), -1]]
    TA15 = [[0, 0], [-4, dI['tau_max']], [-4, dII['tau_top']], [-5, P['tau5']], [-9, dII['tau_max']], [-9, dIII['tau_top']], [-15, dIII['tau_max']]]
    TA17 = TA15 + [[-15, dIV['tau_top']], [-17, dIV['tau_max']]]
    def tau_en(z, x): return x['tau_top'] + (x['tau_max'] - x['tau_top']) * (x_top[x['nom']] - z) / x['L']
    x_top = {'I': 0.0, 'II': -4.0, 'III': -9.0, 'IV': -15.0}
    TL15 = [[-2.2, tau_en(-2.2, dI), '%s kN/m' % n(dI['S'], 1)], [-7.0, 0.5 * (P['tau5'] + dII['tau_max']), '%s kN/m' % n(dII['S'], 1)], [-13.0, tau_en(-13.0, dIII), '%s kN/m' % n(dIII['S'], 1)]]
    TL17 = TL15 + [[-16.0, tau_en(-16.0, dIV), '%s kN/m' % n(dIV['S'], 1)]]
    DSV = dict(pts=SV, k=0.25, cls='pr', labs=SVL)
    D15 = dict(pts=TA15, k=0.5, cls='tau', labs=TL15)
    D17 = dict(pts=TA17, k=0.5, cls='tau', labs=TL17)
    D17s = dict(pts=TA17, k=0.5, cls='tau')
    DIAM = 'Has usado el diámetro. El fuste roza en todo su contorno: el perímetro es $\\pi\\,\\varnothing = %s$ m.' % t(per, 3)
    KF = 'Falta $K_f = 0{,}75$, el coeficiente de empuje de un pilote perforado.'
    C_P, C_F1, C_F2 = '#C55A11', '#2f6fb5', '#7a4fb3'
    S = []

    # ------------------------------------------------------------------------------------------------ 1 · tensión vertical efectiva
    S.append(paso('q1', 'Tensión vertical efectiva, cota a cota',
        r"El rozamiento del fuste y la resistencia de la punta dependen de la tensión vertical efectiva, $\sigma'_v$: el peso de las tierras que hay encima. "
        r"Sobre el nivel freático cuenta el peso específico entero; por debajo, el sumergido, ${\gamma - 10}$.",
        campos=[F('s4', r"\sigma'_v(-4)", 'kPa', s4, 1, [(4 * (18 - 10), 'El nivel freático está en la cota −5. Por encima cuenta el peso entero, 18 kN/m³.')]),
                F('s5', r"\sigma'_v(-5)", 'kPa', s5, 1, [(s4 + (18.5 - 10) * 1, 'Entre las cotas −4 y −5 el terreno está sobre el agua: cuenta el peso entero, 18,5 kN/m³.'),
                                                        (18.5 * 5, 'Los primeros 4 m son del estrato I, con 18 kN/m³.')]),
                F('s9', r"\sigma'_v(-9)", 'kPa', s9, 1, [(s5 + 18.5 * 4, 'Bajo el nivel freático cuenta el peso sumergido: 18,5 − 10 = 8,5 kN/m³.'),
                                                        (s4 + (18.5 - 10) * 5, 'El agua empieza en la cota −5, no en la −4: el primer metro del estrato II pesa entero.')]),
                F('s15', r"\sigma'_v(-15)", 'kPa', s15, 1, [(s9 + 19 * 6, 'Bajo el nivel freático cuenta el peso sumergido: 19 − 10 = 9 kN/m³.'),
                                                           (s5 + 18.5 * 4 + 19 * 6, 'Bajo el nivel freático cuenta el peso sumergido, en el estrato II y en el III.')])],
        pista=r"$$\sigma'_v(z)=\sigma'_v(z_0)+\gamma\,\Delta z\qquad \sigma'_v(z)=\sigma'_v(z_0)+(\gamma-\gamma_w)\,\Delta z$$ La primera, sobre el nivel freático; la segunda, por debajo. Avanza estrato a estrato, parando también en la cota −5.",
        sol=[r"$$\sigma'_v(-4)=18\cdot 4{,}0=%s\ \mathrm{kPa}$$" % t(s4, 1),
             r"$$\sigma'_v(-5)=%s+18{,}5\cdot 1{,}0=%s\ \mathrm{kPa}$$" % (t(s4, 1), t(s5, 1)),
             r"$$\sigma'_v(-9)=%s+(18{,}5-10)\cdot 4{,}0=%s\ \mathrm{kPa}$$" % (t(s5, 1), t(s9, 1)),
             r"$$\sigma'_v(-15)=%s+(19-10)\cdot 6{,}0=%s\ \mathrm{kPa}$$" % (t(s9, 1), t(s15, 1))],
        lect='Bajo el agua la tensión efectiva crece la mitad de deprisa: unos 9 kPa por metro en lugar de 18.',
        fa=pf(L='{L} = ?', dia=dict(pts=[[0, 0], [-4, 60], [-5, 75], [-9, 105], [-15, 150]], k=0.25, cls='sk', labs=[[-4, 60, '?', -1], [-9, 105, '?', -1], [-15, 150, '?', -1]])),
        fd=pf(L='{L} = ?', dia=DSV)))

    # ------------------------------------------------------------------------------------------------ 2 · fuste hasta el estrato IV
    S.append(paso('q2', 'Rozamiento por fuste hasta el estrato IV',
        r"En cada punto del fuste, ${\tau_f = \sigma'_v\,K_f\,f\,\mathrm{tg}\,\varphi'}$. Con ${K_f = 0{,}75}$, por ser perforado, y ${f = 1}$, por ser de hormigón in situ, "
        r"cada estrato aporta $0{,}75\,\mathrm{tg}\,\varphi'$ por el área de su diagrama de $\sigma'_v$.",
        campos=[F('SI', r'\sum\tau_f\,\Delta z\ \text{(estrato I)}', 'kN/m', dI['S'], 1, [(dI['kf'] * s4 * 4, 'El diagrama del estrato I es un triángulo: su área es la mitad de 72,0 · 4,0.'),
                                                         (dI['S'] / 0.75, KF)]),
                F('SII', r'\sum\tau_f\,\Delta z\ \text{(estrato II)}', 'kN/m', dII['S'], 1, [(dII['kf'] * (s4 + s9) / 2 * 5, 'El diagrama cambia de pendiente en la cota −5: son dos trapecios, uno de 1,0 m y otro de 4,0 m.'),
                                                            (dII['S'] / 0.75, KF)]),
                F('SIII', r'\sum\tau_f\,\Delta z\ \text{(estrato III)}', 'kN/m', dIII['S'], 1, [(dIII['kf'] * s15 * 6, 'Es un trapecio: la media de 124,5 y 178,5 kPa por los 6,0 m.'),
                                                               (dIII['S'] / 0.75, KF)]),
                F('S15', r'\sum\tau_f\,\Delta z\ \text{(hasta la cota −15)}', 'kN/m', S15, 1, [(dI['S'] + dII['S'], 'Falta el estrato III.')])],
        pista=r"$$\sum\tau_f\,\Delta z=0{,}75\,\mathrm{tg}\,\varphi'\cdot A$$ $A$ es el área del diagrama de $\sigma'_v$ dentro del estrato: un triángulo o un trapecio, es decir, la media de las dos tensiones por el espesor. El resultado sale en kN por metro de perímetro.",
        sol=[r"$$\text{I: }\ 0{,}75\,\mathrm{tg}\,15^\circ=%s\qquad \tfrac{1}{2}\cdot %s\cdot 4{,}0=%s\qquad %s\cdot %s=%s\ \mathrm{kN/m}$$" % (kfs(dI), t(s4, 1), t(dI['I'], 1), kfs(dI), t(dI['I'], 1), t(dI['S'], 1)),
             r"$$\text{II: }\ 0{,}75\,\mathrm{tg}\,20^\circ=%s\qquad \tfrac{%s+%s}{2}\cdot 1{,}0+\tfrac{%s+%s}{2}\cdot 4{,}0=%s\qquad %s\cdot %s=%s\ \mathrm{kN/m}$$"
             % (kfs(dII), t(s4, 1), t(s5, 1), t(s5, 1), t(s9, 1), t(dII['I'], 2), kfs(dII), t(dII['I'], 2), t(dII['S'], 1)),
             r"$$\text{III: }\ 0{,}75\,\mathrm{tg}\,25^\circ=%s\qquad \tfrac{%s+%s}{2}\cdot 6{,}0=%s\qquad %s\cdot %s=%s\ \mathrm{kN/m}$$" % (kfs(dIII), t(s9, 1), t(s15, 1), t(dIII['I'], 1), kfs(dIII), t(dIII['I'], 1), t(dIII['S'], 1)),
             r"$$%s+%s+%s=%s\ \mathrm{kN/m}$$" % (t(dI['S'], 1), t(dII['S'], 1), t(dIII['S'], 1), t(S15, 1))],
        lect='Hasta la cota −15 salen %s kN/m; con el SPT eran %s. En el fuste los dos métodos casi coinciden. El rozamiento máximo, %s kPa al pie del estrato III, queda lejos del tope de 100 kPa de los suelos finos.'
             % (n(S15, 1), n(spt['S15'], 0), n(dIII['tau_max'], 1)),
        fa=pf(L='{L} = ?', dia=DSV), fd=pf(L='{L} = ?', dia=D15)))

    # ------------------------------------------------------------------------------------------------ 3 · estrato IV y fuste total
    S.append(paso('q3', 'El estrato IV, con la punta en la cota −17,0',
        r"Prueba con la punta en la cota −17,0: 2,0 m dentro del estrato IV, que es granular. Calcula la tensión efectiva en la punta, lo que aporta el fuste en esos 2,0 m "
        r"y el rozamiento total, con el perímetro ${\pi\,\varnothing = %s}$ m." % t(per, 3),
        campos=[F('svp', r"\sigma'_{vp}", 'kPa', s17, 1, [(s15 + 21 * 2, 'Bajo el nivel freático cuenta el peso sumergido: 21 − 10 = 11 kN/m³.')]),
                F('SIV', r'\sum\tau_f\,\Delta z\ \text{(estrato IV)}', 'kN/m', dIV['S'], 1, [(dIV['kf'] * s17 * 2, 'Es un trapecio: la media de 178,5 y 200,5 kPa por los 2,0 m.'),
                                                            (dIV['S'] / 0.75, KF)]),
                F('Rfk', 'R_{fk}', 'kN', p['Rfk'], 0, [(P['D'] * p['S'], DIAM),
                                                      (per * dIV['S'], 'Faltan los %s kN/m de los estratos I a III.' % n(S15, 1)),
                                                      (per * S15, 'Falta lo que aporta el estrato IV.')])],
        pista=r"$$\sigma'_{vp}=\sigma'_v(-15)+(\gamma-\gamma_w)\,\Delta z\qquad R_{fk}=\pi\,\varnothing\,\sum\tau_f\,\Delta z$$ En el estrato IV, $\varphi' = 35^\circ$.",
        sol=[r"$$\sigma'_{vp}=%s+(21-10)\cdot 2{,}0=%s\ \mathrm{kPa}$$" % (t(s15, 1), t(s17, 1)),
             r"$$\text{IV: }\ 0{,}75\,\mathrm{tg}\,35^\circ=%s\qquad \tfrac{%s+%s}{2}\cdot 2{,}0=%s\qquad %s\cdot %s=%s\ \mathrm{kN/m}$$" % (kfs(dIV), t(s15, 1), t(s17, 1), t(dIV['I'], 1), kfs(dIV), t(dIV['I'], 1), t(dIV['S'], 1)),
             r"$$R_{fk}=%s\cdot(%s+%s)=%s\ \mathrm{kN}$$" % (t(per, 3), t(S15, 1), t(dIV['S'], 1), t(p['Rfk'], 0))],
        lect='El rozamiento llega a %s kPa en la punta: por debajo del tope de 120 kPa de los suelos granulares.' % n(dIV['tau_max'], 1),
        fa=pf(tip=-17.0, zb=-22, dia=D15), fd=pf(tip=-17.0, zb=-22, dia=D17)))

    # ------------------------------------------------------------------------------------------------ 4 · punta
    Nqp, Nqm, qp = p['Nq_pas'], p['Nqm'], p['qp']
    S.append(paso('q4', 'La punta',
        r"La resistencia unitaria de la punta es ${q_p = f_p\,\sigma'_{vp}\,N_q}$, con ${f_p = 2{,}5}$ por ser hormigonado in situ. $N_q$ se toma como media de dos zonas: "
        r"la pasiva, ${6\,\varnothing = 5{,}1}$ m por encima de la punta, y la activa, $3\,\varnothing$ por debajo. "
        r"Por encima quedan 2,0 m del estrato IV, con ${N_q = %s}$, y 3,1 m del III, con ${N_q = %s}$. Por debajo, todo es estrato IV." % (t(NqIV, 3), t(NqIII, 3)),
        campos=[F('Nqp', 'N_{q,pas}', '', Nqp, 2, [((NqIII + NqIV) / 2, 'La media se pondera con los espesores: 3,1 m del estrato III y 2,0 m del IV.'),
                                                  (NqIV, 'Ese es el del estrato IV. Los 5,1 m por encima de la punta incluyen 3,1 m del estrato III.')]),
                F('Nq', 'N_q', '', Nqm, 2, [(Nqp, 'Esa es solo la zona pasiva. Falta promediar con la activa, que es toda del estrato IV.'),
                                            ((NqIII + NqIV) / 2, 'La media es entre las dos zonas, pasiva y activa, no entre los dos estratos.')]),
                F('qp', 'q_p', 'MPa', qp / 1000, 2, [(2.5 * s17 * NqIV / 1000, 'Has usado el $N_q$ del estrato IV sin promediar las dos zonas.'),
                                                    (s17 * Nqm / 1000, 'Falta $f_p = 2{,}5$.'),
                                                    (2.5 * s15 * Nqm / 1000, 'La tensión efectiva es la de la punta, %s kPa, no la de la cota −15.' % n(s17, 1))]),
                F('Rpk', 'R_{pk}', 'kN', p['Rpk'], 0, [(qp * per, 'Has usado el perímetro. La punta es un círculo de área $A_p = %s$ m².' % t(A, 3))])],
        pista=r"$$N_{q,pas}=\dfrac{\sum N_q\,\Delta z}{6\,\varnothing}\qquad N_q=\dfrac{N_{q,pas}+N_{q,act}}{2}\qquad q_p=f_p\,\sigma'_{vp}\,N_q\qquad R_{pk}=q_p\,A_p$$ "
              r"Cuidado con las unidades: 1 MPa son 1000 kPa. El área de la punta es ${A_p = %s}$ m²." % t(A, 5),
        sol=[r"$$N_{q,pas}=\dfrac{3{,}1\cdot %s+2{,}0\cdot %s}{5{,}1}=%s$$" % (t(NqIII, 3), t(NqIV, 3), t(Nqp, 3)),
             r"$$N_q=\dfrac{%s+%s}{2}=%s$$" % (t(Nqp, 3), t(NqIV, 3), t(Nqm, 3)),
             r"$$q_p=2{,}5\cdot %s\cdot %s=%s\ \mathrm{kPa}\ \leq\ 20\ \mathrm{MPa}$$" % (t(s17, 1), t(Nqm, 3), t(qp, 0)),
             r"$$R_{pk}=%s\cdot %s=%s\ \mathrm{kN}$$" % (t(qp, 0), t(A, 5), t(p['Rpk'], 0))],
        lect='La punta vale %s MPa; con el SPT eran %s MPa. Ahí está la diferencia entre los dos métodos.' % (n(qp / 1000, 2), n(spt['qp'] / 1000, 1)),
        fa=pf(tip=-17.0, zb=-22, dia=D17s, qp='{R|pk} = ?', zonas=['6 Ø = 5,1 m', '3 Ø'], zdy=-9),
        fd=pf(tip=-17.0, zb=-22, dia=D17s, qp='{R|pk} = %s kN' % n(p['Rpk'], 0), zonas=['6 Ø = 5,1 m', '3 Ø'], zdy=-9)))

    # ------------------------------------------------------------------------------------------------ 5 · comprobación
    partes = [dict(n='Punta', v=p['Rpk'], c=C_P), dict(n='Fuste, estratos I a III', v=per * S15, c=C_F1), dict(n='Fuste, estrato IV (2,0 m)', v=per * dIV['S'], c=C_F2)]
    for q in partes: q['vs'] = n(q['v'], 0)
    SEG = dict(t='seg', nom='Lo que resiste el terreno, sin dividir por 3', obj=3 * P['Q'], parts=partes, falta=None, lo='suma %s kN · hacen falta 9000 kN' % n(p['Rck'], 0))
    FIN = pf(tip=-17.0, zb=-22, dia=D17, qp='{R|pk} = %s kN' % n(p['Rpk'], 0))
    S.append(paso('q5', 'Comprobación con 17,0 m',
        r'Suma la punta y el fuste, divide por el coeficiente de seguridad, ${\gamma_R = 3}$, y compara con la carga.',
        campos=[F('Rck', 'R_{ck}', 'kN', p['Rck'], 0, [(p['Rpk'], 'Esa es solo la punta. Falta sumar el fuste, %s kN.' % n(p['Rfk'], 0)),
                                                      (p['Rfk'], 'Ese es solo el fuste. Falta sumar la punta, %s kN.' % n(p['Rpk'], 0))]),
                F('Rcd', 'R_{cd}', 'kN', p['Rcd'], 0, [(p['Rck'], 'Esa es la resistencia característica. La de cálculo se divide por $\\gamma_R = 3$.'),
                                                      (p['Rpk'] / 3, 'Falta sumar el fuste, %s kN.' % n(p['Rfk'], 0)),
                                                      (p['Rfk'] / 3, 'Falta sumar la punta, %s kN.' % n(p['Rpk'], 0))])],
        op=OP('¿Vale un pilote de Ø 0,85 m y 17,0 m?', ('Sí', 1), ('No', 0, '%s kN es más que los 3000 kN de carga: vale.' % n(p['Rcd'], 0)), chip='El pilote vale'),
        pista=r'$$R_{ck}=R_{pk}+R_{fk}\qquad R_{cd}=\dfrac{R_{ck}}{\gamma_R}$$',
        sol=[r'$$R_{ck}=%s+%s=%s\ \mathrm{kN}$$' % (t(p['Rpk'], 0), t(p['Rfk'], 0), t(p['Rck'], 0)),
             r'$$R_{cd}=\dfrac{%s}{3}=%s\ \mathrm{kN}\ \geq\ 3000\ \mathrm{kN}$$' % (t(p['Rck'], 0), t(p['Rcd'], 0))],
        lect='Con el SPT hacían falta %s m; con el método analítico bastan 17,0 m. El fuste casi coincide en los dos; la diferencia está en la punta, %s MPa frente a %s. La longitud mínima exacta es %s m.'
             % (n(spt['L'], 1), n(qp / 1000, 2), n(spt['qp'] / 1000, 1), n(-P['zmin'], 2)),
        fa=FIN, fd=FIN,
        xd=[SEG, dict(t='meter', nom='Carga frente a resistencia de cálculo', val=P['Q'], lim=p['Rcd'], lv='carga: 3000 kN', ll='resiste: %s kN' % n(p['Rcd'], 0))]))

    return dict(id='analitico', tipo='Pilote', titulo='El mismo pilote, por el método analítico', lema='¿Qué longitud sale con los parámetros del terreno en lugar del golpeo?',
        enun=['El pilote del ejercicio anterior: perforado y hormigonado in situ, 3000 kN sin mayorar y Ø 0,85 m.',
              r"El mismo terreno, ahora con sus parámetros. Estrato I, de 0 a −4: ${\gamma = 18}$ kN/m³ y ${\varphi' = 15^\circ}$. II, de −4 a −9: 18,5 kN/m³ y 20°. III, de −9 a −15: 19 kN/m³ y 25°. IV, bajo −15: 21 kN/m³ y 35°.",
              'Nivel freático en la cota −5. Agua: 10 kN/m³.',
              r"Método analítico del DB SE-C. Punta: ${q_p = f_p\,\sigma'_{vp}\,N_q}$, con ${f_p = 2{,}5}$. Fuste: ${\tau_f = \sigma'_v\,K_f\,f\,\mathrm{tg}\,\varphi'}$, con ${K_f = 0{,}75}$ y ${f = 1}$. Coeficiente de seguridad: ${\gamma_R = 3}$."],
        nota='Los tres primeros estratos son suelos finos: se calculan a largo plazo, con φ′ y sin contar la cohesión. El cuarto es granular.',
        pide='Longitud del pilote con el método analítico, y comparación con los 27,0 m del SPT.',
        fig=pf(L='{L} = ?'),
        pasos=S,
        fin=dict(titulo='Ø 0,85 m y 17,0 m de longitud, por el método analítico',
                 filas=[['Fuste', '%s kN: %s kN/m por el perímetro, %s m' % (n(p['Rfk'], 0), n(p['S'], 1), n(per, 3))],
                        ['Punta', '%s kN, con %s MPa de resistencia unitaria' % (n(p['Rpk'], 0), n(qp / 1000, 2))],
                        ['Resistencia de cálculo', '%s kN, frente a 3000 kN de carga' % n(p['Rcd'], 0)],
                        ['Con el SPT', '%s m: 10 m más, con una punta de %s MPa' % (n(spt['L'], 1), n(spt['qp'] / 1000, 1))]],
                 idea='Los dos métodos casi coinciden en el fuste y se separan en la punta. La longitud depende tanto de los datos del terreno como de la fórmula.',
                 fig=FIN))
