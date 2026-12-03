# -*- coding: utf-8 -*-
"""Guion de los tres ejercicios sencillos (3/12/2026): una zapata centrada con un momento pequeño, un pilote por el SPT en un solo
estrato y un muro en ménsula sin agua. Cuatro pasos cada uno. Lo importa content.py.
Los números salen de prac/res_sen.json (prac/calc_sen.py); la auditoría por otro camino es audit_s.py."""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
RS = json.load(open(os.path.join(HERE, '..', 'prac', 'res_sen.json')))


def ejercicios(n, t, F, OP, paso):
    Z, P, M = RS['Z'], RS['P'], RS['M']
    out = []

    # =================================================================================================== zapata
    a, b, h, N, Mo, W, V, e = Z['a'], Z['b'], Z['h'], Z['N'], Z['M'], Z['W'], Z['V'], Z['e']
    assert (a, b, h, N, Mo, Z['qadm']) == (2.0, 2.0, 0.6, 600.0, 60.0, 250.0)
    G = dict(a=2.0, h=0.6, ap=0.4, kp=0.3, la='2,00 m', lh='0,60 m', la2='{a}/2 = 1,00 m')
    def zf(**k):
        d = dict(t='zap', g=G, N='{N} = 600 kN', M='{M} = 60 kN·m'); d.update(k); return d
    PR = dict(k='trap', s1=Z['smin'], s2=Z['smax'], x=a, real=True, l1='%s kPa' % n(Z['smin'], 1), l2='%s kPa' % n(Z['smax'], 1))
    PRq = dict(k='trap', s1=Z['smin'], s2=Z['smax'], x=a, real=False, l1='{σ|min} = ?', l2='{σ|max} = ?')
    S = []
    S.append(paso('zs1', 'La carga vertical en la base',
        'Al terreno le llega el axil del pilar y, además, el peso de la zapata.',
        campos=[F('zsW', 'W', 'kN', W, 1, [(a * b * h, 'Eso es el volumen, en m³. Falta multiplicar por el peso del hormigón, 25 kN/m³.'),
                                           (a * b * 25, 'Falta el canto: el volumen es $a\\,b\\,h$.')]),
                F('zsV', 'V', 'kN', V, 1, [(W, 'Eso es solo el peso de la zapata. Falta sumar el axil del pilar.')])],
        pista=r'$$W=a\,b\,h\,\gamma_h\qquad V=N+W$$',
        sol=[r'$$W=2{,}00\cdot 2{,}00\cdot 0{,}60\cdot 25=%s\ \mathrm{kN}$$' % t(W, 1),
             r'$$V=600+%s=%s\ \mathrm{kN}$$' % (t(W, 1), t(V, 1))],
        lect='La zapata pesa %s kN: un %s %% de la carga total.' % (n(W, 0), n(100 * W / V, 0)),
        fa=zf(W='{W} = ?', R=dict(e=0, lab='{V} = ?'), dims=True),
        fd=zf(W='{W} = %s kN' % n(W, 0), R=dict(e=0, lab='{V} = %s kN' % n(V, 0)), dims=True)))

    S.append(paso('zs2', 'La excentricidad',
        r'El momento aparta la resultante del centro de la base una distancia $e$. Si $e$ no pasa de $a/6$, la carga cae dentro del núcleo central y toda la base comprime.',
        campos=[F('zse', 'e', 'm', e, 3, [(Mo / N, 'Has dividido por el axil del pilar. La excentricidad se calcula con la carga total en la base, $V = %s$ kN.' % t(V, 0))]),
                F('zsa6', 'a/6', 'm', Z['a6'], 3, [(a / 4, 'Eso es $a/4$, el límite del vuelco. El del núcleo central es $a/6$.')])],
        op=OP('¿Cae la carga dentro del núcleo central?', ('Sí', 1), ('No', 0, '%s m es menos que %s m: cae dentro.' % (n(e, 3), n(Z['a6'], 3))), chip='Toda la base comprime'),
        pista=r'$$e=\dfrac{M}{V}\qquad e\leq\dfrac{a}{6}$$',
        sol=[r'$$e=\dfrac{60}{%s}=%s\ \mathrm{m}$$' % (t(V, 0), t(e, 3)),
             r'$$\dfrac{a}{6}=\dfrac{2{,}00}{6}=%s\ \mathrm{m}\ \geq\ %s\ \mathrm{m}$$' % (t(Z['a6'], 3), t(e, 3))],
        lect='La resultante se aparta solo %s cm del centro: la base no despega.' % n(100 * e, 1),
        fa=zf(core=True, R=dict(e=e, lab='{V} = %s kN' % n(V, 0), dim='{e} = ?')),
        fd=zf(core=True, R=dict(e=e, lab='{V} = %s kN' % n(V, 0), dim='{e} = %s m' % n(e, 3)))))

    S.append(paso('zs3', 'La ley de presiones',
        'Con toda la base comprimida, la presión varía en línea recta: un trapecio, con la presión media en el centro.',
        campos=[F('zsmax', r'\sigma_{max}', 'kPa', Z['smax'], 1, [(N / (a * b) * (1 + 6 * e / a), 'Has usado el axil del pilar. Al terreno le llega la carga total, $V = %s$ kN.' % t(V, 0)),
                                                                   (Z['smed'], 'Esa es la presión media. Falta el efecto del momento.'),
                                                                   (Z['smed'] * (1 + e / a), 'Falta el 6: es $1 + 6\\,e/a$.')]),
                F('zsmin', r'\sigma_{min}', 'kPa', Z['smin'], 1, [(N / (a * b) * (1 - 6 * e / a), 'Has usado el axil del pilar. Al terreno le llega la carga total, $V = %s$ kN.' % t(V, 0)),
                                                                   (Z['smed'], 'Esa es la presión media. Falta el efecto del momento.')])],
        pista=r'$$\sigma_{max,min}=\dfrac{V}{a\,b}\left(1\pm\dfrac{6\,e}{a}\right)$$',
        sol=[r'$$\dfrac{V}{a\,b}=\dfrac{%s}{2{,}00\cdot 2{,}00}=%s\ \mathrm{kPa}\qquad \dfrac{6\,e}{a}=\dfrac{6\cdot 60}{%s\cdot 2{,}00}=%s$$' % (t(V, 0), t(Z['smed'], 1), t(V, 0), t(6 * e / a, 4)),
             r'$$\sigma_{max}=%s\cdot(1+%s)=%s\ \mathrm{kPa}$$' % (t(Z['smed'], 1), t(6 * e / a, 4), t(Z['smax'], 1)),
             r'$$\sigma_{min}=%s\cdot(1-%s)=%s\ \mathrm{kPa}$$' % (t(Z['smed'], 1), t(6 * e / a, 4), t(Z['smin'], 1))],
        lect='La media de las dos es la presión media, %s kPa: el momento carga un borde y descarga el otro lo mismo.' % n(Z['smed'], 1),
        fa=zf(R=dict(e=e, lab='{V} = %s kN' % n(V, 0)), pres=PRq),
        fd=zf(R=dict(e=e, lab='{V} = %s kN' % n(V, 0)), pres=PR)))

    S.append(paso('zs4', 'Hundimiento: el área equivalente',
        r'Para comprobar el terreno, el DB SE-C cambia la zapata por otra más pequeña, centrada en la carga y con presión uniforme: de lado $a^* = a - 2\,e$. '
        r'Esa presión, $q_b$, se compara con la admisible, 250 kPa.',
        campos=[F('zsas', 'a^*', 'm', Z['as'], 3, [(a - e, 'Se descuenta la excentricidad dos veces: $a^* = a - 2\\,e$, para que la carga quede en el centro.')]),
                F('zsqb', 'q_b', 'kPa', Z['qb'], 1, [(Z['smed'], 'Has usado la zapata entera. La presión se reparte en el área equivalente, $a^*\\cdot b$.'),
                                                     (V / ((a - e) * b), 'El lado equivalente es $a - 2\\,e$.')])],
        op=OP('¿Resiste el terreno?', ('Sí', 1), ('No', 0, '%s kPa es menos que los 250 kPa admisibles: vale.' % n(Z['qb'], 1)), chip='El terreno resiste'),
        pista=r'$$a^*=a-2\,e\qquad q_b=\dfrac{V}{a^*\,b}\leq q_{adm}$$ En la otra dirección no hay momento: $b^* = b$.',
        sol=[r'$$a^*=2{,}00-2\cdot %s=%s\ \mathrm{m}$$' % (t(e, 5), t(Z['as'], 3)),
             r'$$q_b=\dfrac{%s}{%s\cdot 2{,}00}=%s\ \mathrm{kPa}\ \leq\ 250\ \mathrm{kPa}$$' % (t(V, 0), t(Z['as'], 4), t(Z['qb'], 1))],
        lect='El terreno trabaja al %s %%. La presión máxima del borde, %s kPa, sigue haciendo falta para armar la zapata.' % (n(100 * Z['qb'] / Z['qadm'], 0), n(Z['smax'], 0)),
        fa=zf(R=dict(e=e, lab='{V} = %s kN' % n(V, 0)), pres=PR),
        fd=zf(R=dict(e=e, lab='{V} = %s kN' % n(V, 0)), pres=PR),
        xd=[dict(t='meter', nom='Presión frente a la admisible', val=Z['qb'], lim=Z['qadm'], lv='q_b: %s kPa' % n(Z['qb'], 1), ll='admisible: 250 kPa')]))

    out.append(dict(id='zsen', tipo='Zapata', titulo='Una zapata con un momento pequeño', lema='¿Cuánto aprieta en cada borde? ¿Aguanta el terreno?',
        enun=['Zapata cuadrada de 2,00 × 2,00 m en planta y 0,60 m de canto, bajo un pilar de 0,40 × 0,40 m.',
              'El pilar le transmite, sin mayorar, un axil N = 600 kN y un momento M = 60 kN·m en una dirección.',
              'Hormigón: 25 kN/m³. Presión admisible del terreno: 250 kPa.'],
        nota='El momento ya está en la base de la zapata.',
        pide='Carga en la base, excentricidad, presiones en los bordes y comprobación de hundimiento.',
        fig=zf(dims=True),
        pasos=S,
        fin=dict(titulo='La zapata vale: toda la base comprime y el terreno trabaja al %s %%' % n(100 * Z['qb'] / Z['qadm'], 0),
                 filas=[['Carga en la base', '%s kN: %s del pilar y %s de la zapata' % (n(V, 0), n(N, 0), n(W, 0))],
                        ['Excentricidad', '%s m, menos que a/6 = %s m' % (n(e, 3), n(Z['a6'], 3))],
                        ['Presiones', '%s y %s kPa' % (n(Z['smax'], 1), n(Z['smin'], 1))],
                        ['Hundimiento', '%s kPa en el área equivalente, frente a 250' % n(Z['qb'], 1)]],
                 idea='Con la carga dentro del núcleo central, la presión es un trapecio y todo se resuelve con la fórmula de Navier.',
                 fig=zf(R=dict(e=e, lab='{V} = %s kN' % n(V, 0)), pres=PR)),
        grupo='sen'))

    # =================================================================================================== pilote
    A, per, Ns = P['A'], P['per'], P['Nspt']
    assert (P['N'], P['sig'], Ns, P['fN'], P['Dadop'], P['L']) == (1200.0, 5000.0, 30.0, 0.2, 0.6, 13.5)
    def pf(**k):
        d = dict(t='pilS', D='Ø 0,60 m'); d.update(k); return d
    DIAM = 'Has usado el diámetro. El fuste roza en todo su contorno: el perímetro es $\\pi\\,\\varnothing = %s$ m.' % t(per, 3)
    S = []
    S.append(paso('ps1', 'El diámetro: el tope estructural',
        r'Un pilote perforado y entubado no puede trabajar a más de 5 MPa en su sección (tabla 5.1 del DB SE-C). Eso fija el área mínima y, con ella, el diámetro.',
        campos=[F('psA', 'A_{min}', 'm²', P['Amin'], 3, []),
                F('psD', r'\varnothing_{min}', 'm', P['Dmin'], 3, [(math.sqrt(P['Amin'] / math.pi), 'Ese es el radio. El diámetro es el doble.'),
                                                                   (math.sqrt(P['Amin']), 'Eso es el lado de un cuadrado. El pilote es circular: $A = \\pi\\,\\varnothing^2/4$.')])],
        pista=r'$$A_{min}=\dfrac{N}{\sigma}\qquad \varnothing_{min}=\sqrt{\dfrac{4\,A_{min}}{\pi}}$$ Cuidado con las unidades: 5 MPa son 5000 kPa = 5000 kN/m².',
        sol=[r'$$A_{min}=\dfrac{1200}{5000}=%s\ \mathrm{m^2}$$' % t(P['Amin'], 3),
             r'$$\varnothing_{min}=\sqrt{\dfrac{4\cdot %s}{\pi}}=%s\ \mathrm{m}$$' % (t(P['Amin'], 3), t(P['Dmin'], 3))],
        lect='Se adopta el diámetro comercial siguiente: Ø 0,60 m, con un área de %s m².' % n(A, 4),
        fa=pf(D='Ø = ?'), fd=pf()))

    S.append(paso('ps2', 'La punta',
        r'Con el SPT, la resistencia unitaria de la punta es ${q_p = f_N\,N}$, en MPa, con ${f_N = 0{,}2}$ por ser perforado. '
        r'El golpeo que cuenta es el de 6 diámetros por encima de la punta y 3 por debajo: aquí, todo es la misma arena, con $N = 30$.',
        campos=[F('psqp', 'q_p', 'MPa', P['qp'] / 1000, 2, [(0.4 * Ns, 'Ese $f_N = 0{,}4$ es el de los pilotes hincados. Este es perforado: $f_N = 0{,}2$.')]),
                F('psRp', 'R_{pk}', 'kN', P['Rpk'], 0, [(P['qp'] * per, 'Has usado el perímetro. La punta es un círculo de área $A_p = %s$ m².' % t(A, 4)),
                                                       (P['qp'] * P['Dadop'] ** 2, 'Falta $\\pi/4$: el área del círculo es $\\pi\\,\\varnothing^2/4$.')])],
        pista=r'$$q_p=f_N\,N\ \ (\mathrm{MPa})\qquad R_{pk}=q_p\,A_p$$ Para multiplicar por el área en m², pasa $q_p$ a kPa: 1 MPa = 1000 kPa.',
        sol=[r'$$q_p=0{,}2\cdot 30=%s\ \mathrm{MPa}=%s\ \mathrm{kPa}$$' % (t(P['qp'] / 1000, 1), t(P['qp'], 0)),
             r'$$A_p=\dfrac{\pi\cdot 0{,}60^2}{4}=%s\ \mathrm{m^2}\qquad R_{pk}=%s\cdot %s=%s\ \mathrm{kN}$$' % (t(A, 5), t(P['qp'], 0), t(A, 5), t(P['Rpk'], 0))],
        lect='La punta sola da %s kN; dividida por 3, %s kN. No basta para los 1200 kN: hace falta el fuste.' % (n(P['Rpk'], 0), n(P['Rpk'] / 3, 0)),
        fa=pf(tip=-13.5, qp='{R|pk} = ?', zonas=['6 Ø = 3,6 m', '3 Ø = 1,8 m']),
        fd=pf(tip=-13.5, qp='{R|pk} = %s kN' % n(P['Rpk'], 0), zonas=['6 Ø = 3,6 m', '3 Ø = 1,8 m'])))

    S.append(paso('ps3', 'El fuste: lo que aporta cada metro',
        r'Con el SPT, el rozamiento unitario es ${\tau_f = 2{,}5\,N}$, en kPa. Como $N$ es el mismo en toda la altura, cada metro de pilote aporta lo mismo: $\tau_f$ por el perímetro.',
        campos=[F('pstau', r'\tau_f', 'kPa', P['tau'], 1, []),
                F('psrf', r'\tau_f\,\pi\,\varnothing', 'kN/m', P['rf'], 1, [(P['tau'] * P['Dadop'], DIAM),
                                                                           (P['tau'] * A, 'Has usado el área de la punta. El fuste roza por su contorno: el perímetro, $\\pi\\,\\varnothing$.')])],
        pista=r'$$\tau_f=2{,}5\,N\ \ (\mathrm{kPa})\qquad \text{por metro: }\ \tau_f\,\pi\,\varnothing$$',
        sol=[r'$$\tau_f=2{,}5\cdot 30=%s\ \mathrm{kPa}$$' % t(P['tau'], 1),
             r'$$\tau_f\,\pi\,\varnothing=%s\cdot\pi\cdot 0{,}60=%s\ \mathrm{kN/m}$$' % (t(P['tau'], 1), t(P['rf'], 1))],
        lect='Cada metro de pilote resiste %s kN por rozamiento. El DB da $2{,}5\\,N$ para pilotes hincados; en clase lo usamos también para los perforados.' % n(P['rf'], 1),
        fa=pf(tau=dict(real=False, lab='{τ|f} = ?')),
        fd=pf(tau=dict(real=True, lab='{τ|f} = %s kPa' % n(P['tau'], 0), lab2='%s kN por metro' % n(P['rf'], 1)))))

    S.append(paso('ps4', 'La longitud',
        r'La resistencia de cálculo es la de la punta más la del fuste, dividida por ${\gamma_R = 3}$. Busca la longitud con la que llega a los 1200 kN.',
        campos=[F('psL', 'L_{min}', 'm', P['Lmin'], 2, [(3 * P['N'] / P['rf'], 'Te has dejado la punta: también resiste, %s kN.' % n(P['Rpk'], 0)),
                                                        (P['N'] / P['rf'], 'Falta el coeficiente de seguridad: lo que resiste el terreno se divide por 3.')]),
                F('psRcd', 'R_{cd}\\ \\text{con }13{,}5\\ \\mathrm{m}', 'kN', P['Rcd'], 0, [(P['Rck'], 'Esa es la resistencia característica. La de cálculo se divide por $\\gamma_R = 3$.')])],
        op=OP('Con 13,5 m, ¿resiste el pilote los 1200 kN?', ('Sí', 1), ('No', 0, '%s kN es algo más que 1200 kN: vale.' % n(P['Rcd'], 0)), chip='Vale con 13,5 m'),
        pista=r'$$R_{cd}=\dfrac{R_{pk}+\tau_f\,\pi\,\varnothing\,L}{3}\geq N\qquad L\geq\dfrac{3\,N-R_{pk}}{\tau_f\,\pi\,\varnothing}$$',
        sol=[r'$$L_{min}=\dfrac{3\cdot 1200-%s}{%s}=%s\ \mathrm{m}$$' % (t(P['Rpk'], 2), t(P['rf'], 3), t(P['Lmin'], 2)),
             r'$$R_{cd}=\dfrac{%s+%s\cdot 13{,}5}{3}=%s\ \mathrm{kN}\ \geq\ 1200\ \mathrm{kN}$$' % (t(P['Rpk'], 2), t(P['rf'], 3), t(P['Rcd'], 0))],
        lect='Se redondea al medio metro: 13,5 m. El fuste aporta %s kN y la punta %s: el %s %% de la resistencia viene del rozamiento.' % (n(P['Rfk'], 0), n(P['Rpk'], 0), n(100 * P['Rfk'] / P['Rck'], 0)),
        fa=pf(tip=-13.5, L='{L} = ?', tau=dict(real=True, lab='%s kN por metro' % n(P['rf'], 1)), qp='{R|pk} = %s kN' % n(P['Rpk'], 0)),
        fd=pf(tip=-13.5, L='{L} = 13,5 m', tau=dict(real=True, lab='%s kN por metro' % n(P['rf'], 1)), qp='{R|pk} = %s kN' % n(P['Rpk'], 0)),
        xd=[dict(t='meter', nom='Carga frente a resistencia de cálculo', val=P['N'], lim=P['Rcd'], lv='carga: 1200 kN', ll='resiste: %s kN' % n(P['Rcd'], 0))]))

    FINP = pf(tip=-13.5, L='{L} = 13,5 m', tau=dict(real=True, lab='%s kN por metro' % n(P['rf'], 1)), qp='{R|pk} = %s kN' % n(P['Rpk'], 0))
    out.append(dict(id='psen', tipo='Pilote', titulo='Un pilote en un solo estrato', lema='¿Qué diámetro? ¿Qué longitud?',
        enun=['Pilote perforado, entubado y hormigonado in situ, con una carga de 1200 kN sin mayorar.',
              'Terreno: arena densa desde la superficie hasta mucha profundidad, con un golpeo SPT N = 30 en toda la altura.',
              r'Tope del pilote: 5 MPa. Método del SPT: punta ${q_p = f_N\,N}$ (MPa) con ${f_N = 0{,}2}$; fuste ${\tau_f = 2{,}5\,N}$ (kPa). Coeficiente de seguridad: ${\gamma_R = 3}$.'],
        nota='La longitud se redondea al medio metro.',
        pide='Diámetro por el tope estructural y longitud necesaria por el método del SPT.',
        fig=pf(D='Ø = ?'),
        pasos=S,
        fin=dict(titulo='Ø 0,60 m y 13,5 m de longitud',
                 filas=[['Diámetro', 'Ø 0,60 m: el mínimo por el tope es %s m' % n(P['Dmin'], 3)],
                        ['Punta', '%s kN, con %s MPa' % (n(P['Rpk'], 0), n(P['qp'] / 1000, 1))],
                        ['Fuste', '%s kN: %s kN por metro, 13,5 m' % (n(P['Rfk'], 0), n(P['rf'], 1))],
                        ['Resistencia de cálculo', '%s kN, frente a 1200 kN' % n(P['Rcd'], 0)]],
                 idea='Primero el pilote (el tope fija el diámetro); después el terreno (punta más fuste, entre 3, fija la longitud).',
                 fig=FINP),
        grupo='sen'))

    # =================================================================================================== muro
    W1, W2, W3 = M['pesos']
    assert (M['H'], M['ha'], M['hz'], M['ea'], M['pun'], M['tal'], M['g'], M['phi'], M['phib']) == (4.0, 3.5, 0.5, 0.3, 0.6, 2.0, 18.0, 30.0, 33.0)
    assert [w['n'] for w in M['pesos']] == ['zapata', 'alzado', 'tierras']
    def mf(**k):
        d = dict(t='muroS'); d.update(k); return d
    EMP = dict(real=True, p='{K|A}·γ·{H} = %s kPa' % n(M['KA'] * M['g'] * M['H'], 0), E='{E} = %s kN/m' % n(M['E'], 1), y='1,33 m')
    PES = dict(W1='%s' % n(W1['W'], 2), W2='%s' % n(W2['W'], 2), W3='%s' % n(W3['W'], 1))
    S = []
    S.append(paso('ms1', 'El empuje de las tierras',
        r'El muro puede ceder un poco: empuje activo. Con el trasdós vertical y el relleno horizontal, ${K_A = \mathrm{tg}^2(45^\circ - \varphi^{\prime}/2)}$. '
        r'La ley de presiones es un triángulo, de cero arriba a $K_A\,\gamma\,H$ en la base; su resultante actúa a $H/3$ de la base.',
        campos=[F('msK', 'K_A', '', M['KA'], 3, [(1 - math.sin(math.radians(30)), 'Ese es $K_0$, el empuje al reposo. El muro en ménsula puede ceder: activo.'),
                                                (math.tan(math.radians(60)) ** 2, 'Ese es $K_P$, el pasivo. El que empuja contra el muro es el activo.')]),
                F('msE', 'E', 'kN/m', M['E'], 1, [(M['KA'] * 18 * 16, 'Falta el ½: el empuje es el área del triángulo.'),
                                                  (0.5 * M['KA'] * 18 * 3.5 ** 2, 'Las tierras empujan hasta la base de la zapata: $H = 4{,}00$ m.')]),
                F('msMd', 'M_{dst}', 'kN·m/m', M['Mdst'], 1, [(M['E'] * 2, 'La resultante de un triángulo está a $H/3$ de la base, no a $H/2$.'),
                                                             (M['E'] * 4, 'El brazo es $H/3 = 1{,}33$ m, no la altura entera.')])],
        pista=r'$$K_A=\mathrm{tg}^2\!\left(45^\circ-\dfrac{\varphi^{\prime}}{2}\right)\qquad E=\tfrac{1}{2}\,K_A\,\gamma\,H^2\qquad M_{dst}=E\,\dfrac{H}{3}$$',
        sol=[r'$$K_A=\mathrm{tg}^2\,30^\circ=%s$$' % t(M['KA'], 4),
             r'$$E=\tfrac{1}{2}\cdot %s\cdot 18\cdot 4{,}00^2=%s\ \mathrm{kN/m}$$' % (t(M['KA'], 4), t(M['E'], 1)),
             r'$$M_{dst}=%s\cdot\dfrac{4{,}00}{3}=%s\ \mathrm{kN\cdot m/m}$$' % (t(M['E'], 1), t(M['Mdst'], 1))],
        lect='Con φ′ = 30°, el relleno empuja horizontalmente con un tercio de su peso.',
        fa=mf(emp=dict(real=False, p='?', E='{E} = ?')),
        fd=mf(emp=EMP)))

    S.append(paso('ms2', 'Lo que sujeta el muro: los pesos',
        r'Tres pesos por metro de muro: la zapata, el alzado y las tierras que hay sobre el talón. Toma momentos respecto a O, la arista de la puntera, que es por donde volcaría.',
        campos=[F('msN', 'N', 'kN/m', M['Nv'], 1, [(W1['W'] + W2['W'], 'Faltan las tierras sobre el talón: también son peso que sujeta el muro.'),
                                                   (W1['W'] + W2['W'] + 2 * 4 * 18, 'Las tierras sobre el talón tienen 3,50 m: los 0,50 m de abajo son la zapata.')]),
                F('msMs', 'M_{stb}', 'kN·m/m', M['Mstb'], 1, [(W1['M'] + W2['M'] + W3['W'] * 1.0, 'Los brazos se miden desde O. Las tierras están a 0,60 + 0,30 + 1,00 = 1,90 m.'),
                                                             (M['Nv'] * M['B'] / 2, 'Cada peso tiene su brazo: no todos están en el centro de la base.')])],
        pista=r'$$W=\text{volumen}\cdot\gamma\qquad N=\sum W_i\qquad M_{stb}=\sum W_i\,x_i$$ Zapata: 2,90 × 0,50 m. Alzado: 0,30 × 3,50 m. Tierras: 2,00 × 3,50 m, con 18 kN/m³.',
        sol=[r'$$W_1=2{,}90\cdot 0{,}50\cdot 25=%s\qquad W_2=0{,}30\cdot 3{,}50\cdot 25=%s\qquad W_3=2{,}00\cdot 3{,}50\cdot 18=%s\ \mathrm{kN/m}$$' % (t(W1['W'], 2), t(W2['W'], 2), t(W3['W'], 1)),
             r'$$N=%s+%s+%s=%s\ \mathrm{kN/m}$$' % (t(W1['W'], 2), t(W2['W'], 2), t(W3['W'], 1), t(M['Nv'], 1)),
             r'$$%s\cdot 1{,}45=%s\qquad %s\cdot 0{,}75=%s\qquad %s\cdot 1{,}90=%s$$' % (t(W1['W'], 2), t(W1['M'], 2), t(W2['W'], 2), t(W2['M'], 2), t(W3['W'], 1), t(W3['M'], 1)),
             r'$$M_{stb}=%s+%s+%s=%s\ \mathrm{kN\cdot m/m}$$' % (t(W1['M'], 2), t(W2['M'], 2), t(W3['M'], 1), t(M['Mstb'], 2))],
        lect='Las tierras sobre el talón son dos tercios del peso: por eso los muros en ménsula llevan el talón largo.',
        fa=mf(dims=True, O=dict()),
        fd=mf(pesos=PES, O=dict(), tot=['{N} = %s kN/m · {M|stb} = %s kN·m/m' % (n(M['Nv'], 1), n(M['Mstb'], 1))])))

    S.append(paso('ms3', 'Vuelco',
        r'El DB SE-C aumenta lo que vuelca y rebaja lo que sujeta: ${1{,}8\,M_{dst}\leq 0{,}9\,M_{stb}}$.',
        campos=[F('msv1', r'1{,}8\,M_{dst}', 'kN·m/m', 1.8 * M['Mdst'], 1, []),
                F('msv2', r'0{,}9\,M_{stb}', 'kN·m/m', 0.9 * M['Mstb'], 1, [])],
        op=OP('¿Vuelca el muro?', ('No', 1), ('Sí', 0, '%s es menos que %s: no vuelca.' % (n(1.8 * M['Mdst'], 1), n(0.9 * M['Mstb'], 1))), chip='No vuelca'),
        pista=r'$$1{,}8\,M_{dst}\leq 0{,}9\,M_{stb}$$',
        sol=[r'$$1{,}8\cdot %s=%s\ \leq\ 0{,}9\cdot %s=%s\ \mathrm{kN\cdot m/m}$$' % (t(M['Mdst'], 1), t(1.8 * M['Mdst'], 1), t(M['Mstb'], 2), t(0.9 * M['Mstb'], 1))],
        lect='El vuelco está al %s %%: hay margen de sobra.' % n(100 * M['r_vuelco'], 0),
        fa=mf(emp=EMP, pesos=PES, O=dict(vuelco=True)),
        fd=mf(emp=EMP, pesos=PES, O=dict(vuelco=True)),
        xd=[dict(t='meter', nom='Vuelco', val=1.8 * M['Mdst'], lim=0.9 * M['Mstb'], lv='vuelca: %s' % n(1.8 * M['Mdst'], 1), ll='sujeta: %s kN·m/m' % n(0.9 * M['Mstb'], 1))]))

    tgd = math.tan(math.radians(M['dstar']))
    S.append(paso('ms4', 'Deslizamiento',
        r'El empuje intenta arrastrar el muro; lo sujeta el rozamiento de la base con el terreno de apoyo. El ángulo de rozamiento base-terreno es ${\delta^* = \tfrac{2}{3}\,\varphi^{\prime}}$, '
        r'con el $\varphi^{\prime}$ del terreno de apoyo, y la resistencia se divide por ${\gamma_R = 1{,}5}$.',
        campos=[F('msd', r'\delta^*', '°', M['dstar'], 1, [(0.75 * 33, 'Ese $3/4$ es el de las zapatas. En muros, el DB SE-C toma $2/3$.'),
                                                          (2 / 3 * 30, 'El rozamiento es con el terreno de apoyo, φ′ = 33°, no con el relleno.')]),
                F('msRd', 'R_d', 'kN/m', M['Rd'], 1, [(M['Nv'] * tgd, 'Falta dividir por $\\gamma_R = 1{,}5$.'),
                                                      (M['Nv'] * math.tan(math.radians(33)) / 1.5, 'Has usado $\\mathrm{tg}\\,33^\\circ$. El ángulo de la base es $\\delta^* = 22^\\circ$.')])],
        op=OP('¿Desliza el muro?', ('No', 1), ('Sí', 0, 'El empuje, %s kN/m, es menor que la resistencia, %s kN/m: no desliza.' % (n(M['E'], 1), n(M['Rd'], 1))), chip='No desliza, por poco'),
        pista=r'$$\delta^*=\tfrac{2}{3}\,\varphi^{\prime}\qquad R_d=\dfrac{N\,\mathrm{tg}\,\delta^*}{\gamma_R}\geq E$$',
        sol=[r'$$\delta^*=\tfrac{2}{3}\cdot 33^\circ=%s^\circ$$' % t(M['dstar'], 1),
             r'$$R_d=\dfrac{%s\cdot\mathrm{tg}\,22^\circ}{1{,}5}=%s\ \mathrm{kN/m}\ \geq\ %s\ \mathrm{kN/m}$$' % (t(M['Nv'], 1), t(M['Rd'], 1), t(M['E'], 1))],
        lect='El deslizamiento está al %s %%: es lo que manda en este muro. Con φ′ = 30° en el apoyo, deslizaría; se arreglaría alargando el talón o con un tacón bajo la base.' % n(100 * M['r_desl'], 0),
        fa=mf(emp=EMP, pesos=PES, O=dict(), desl='{R|d} = ?'),
        fd=mf(emp=EMP, pesos=PES, O=dict(), desl='{R|d} = %s kN/m' % n(M['Rd'], 1)),
        xd=[dict(t='meter', nom='Deslizamiento', val=M['E'], lim=M['Rd'], lv='empuje: %s kN/m' % n(M['E'], 1), ll='resiste: %s kN/m' % n(M['Rd'], 1))]))

    out.append(dict(id='msen', tipo='Muro', titulo='Un muro en ménsula, sin agua', lema='¿Vuelca? ¿Desliza?',
        enun=['Muro en ménsula de 4,00 m de altura total: alzado de 3,50 × 0,30 m sobre una zapata de 2,90 × 0,50 m, con 0,60 m de puntera y 2,00 m de talón.',
              'Relleno seco, sin sobrecarga: γ = 18 kN/m³ y φ′ = 30°. Terreno de apoyo: φ′ = 33°, sin cohesión.',
              'Hormigón: 25 kN/m³. Coeficientes del DB SE-C: vuelco 0,9 y 1,8; deslizamiento 1,5.'],
        nota='El empuje se calcula en la vertical del final del talón, hasta la base de la zapata. No se cuenta el empuje pasivo delante de la puntera.',
        pide='Empuje de las tierras, pesos, y comprobaciones de vuelco y de deslizamiento.',
        fig=mf(dims=True),
        pasos=S,
        fin=dict(titulo='El muro vale; el deslizamiento va justo',
                 filas=[['Empuje', '%s kN/m, a 1,33 m de la base' % n(M['E'], 1)],
                        ['Pesos', '%s kN/m; %s kN·m/m respecto a O' % (n(M['Nv'], 1), n(M['Mstb'], 1))],
                        ['Vuelco', 'al %s %%' % n(100 * M['r_vuelco'], 0)],
                        ['Deslizamiento', 'al %s %%' % n(100 * M['r_desl'], 0)]],
                 idea='En un muro sin agua, el vuelco suele ir holgado y el deslizamiento es el que dimensiona la base.',
                 fig=mf(emp=EMP, pesos=PES, O=dict())),
        grupo='sen'))
    return out
