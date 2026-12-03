# -*- coding: utf-8 -*-
"""Guion de la práctica guiada (zapata, pilote y muro). Todos los números salen de prac/res_prac.json (resultados auditados
de la clase práctica): aquí no se teclea ningún resultado. Salida: content.json (con las fórmulas todavía en TeX)."""
import json, math, os
from decimal import Decimal, ROUND_HALF_UP
HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(HERE, '..', 'prac', 'res_prac.json')))
P1, P4, P5 = R['P1'], R['P4'], R['P5']

def n(v, d=1):
    """Número con coma decimal (texto). Redondeo habitual: el 5 sube."""
    s = format(Decimal(repr(abs(float(v)) + 1e-9)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP), 'f')
    return ('−' if v < 0 and float(s) != 0 else '') + s.replace('.', ',')
def t(v, d=1):
    """Número para TeX."""
    return n(v, d).replace(',', '{,}').replace('−', '-')

def F(id, lab, u, v, d, errs=(), rel=0.01, nom=None):
    """Casilla numérica. lab en TeX; u unidad (texto); v valor exacto; d decimales del resultado oficial."""
    tol = max(rel * abs(v), 0.6 * 10 ** (-d))
    out = []
    for ev, msg in errs:
        te = max(0.0025 * abs(ev), 0.6 * 10 ** (-d))
        assert abs(ev - v) > tol + te, 'error típico pegado al valor correcto: %s %s %s' % (id, ev, v)
        assert all(abs(ev - o['v']) > te + o['t'] for o in out), 'dos errores típicos coinciden: %s %s' % (id, ev)
        out.append(dict(v=ev, t=te, m=msg))
    return dict(id=id, lab=lab, u=u, v=v, d=d, vs=n(v, d), tol=tol, errs=out, nom=nom or lab)

def OP(q, *ops, chip):
    """Pregunta de opción única: (texto, correcta, mensaje si se elige y es incorrecta). chip: cómo se resume la respuesta."""
    assert sum(1 for o in ops if o[1]) == 1
    return dict(q=q, chip=chip, ops=[dict(t=o[0], ok=bool(o[1]), m=(o[2] if len(o) > 2 else '')) for o in ops])

def paso(id, titulo, texto, campos=(), op=None, pista='', sol=(), lect='', fa=None, fd=None, xa=(), xd=()):
    return dict(id=id, titulo=titulo, texto=texto, campos=list(campos), op=op, pista=pista, sol=list(sol), lect=lect,
                fig=dict(a=fa, d=fd), xa=list(xa), xd=list(xd))

AX = 'Has usado solo el axil del pilar. Al terreno le llega la carga total, $V = %s$ kN.' % t(P1['V'], 1)

# =====================================================================================================================
# 1 · ZAPATA POR FASES (P1 de la clase práctica)
# =====================================================================================================================
a, b, h = P1['a'], P1['b'], P1['h']; N1, W1, V1 = P1['N'], P1['W'], P1['V']; s0 = P1['s0']
FS = P1['fases']; f3, f6 = FS[2], FS[5]; FN = P1['fin']
def zf(**k):
    d = dict(t='zap'); d.update(k); return d
def pres_f(u, real=True, l1=None, l2=None, lx=None):
    return dict(k=('tri' if u['despega'] else ('uni' if u['M'] == 0 else 'trap')), s1=u['smin'], s2=u['smax'], x=u['x'], real=real, l1=l1, l2=l2, lx=lx)
NL = '{N} = 145 kN'

Z = []
Z.append(paso('z1', 'La carga vertical en la base',
    'Al terreno le llega el axil del pilar y, además, el peso de la propia zapata.',
    campos=[F('W', 'W', 'kN', W1, 1, [(a * b * h, 'Eso es el volumen de la zapata, en m³. Falta multiplicar por el peso específico del hormigón, 25 kN/m³.'),
                                      (a * b * h * 24, '¿Has usado 24 kN/m³? El enunciado da 25 kN/m³ para el hormigón.'),
                                      (a * b * 25, 'Falta el canto: el volumen es $a\\,b\\,h$.')]),
            F('V', 'V', 'kN', V1, 1, [(N1, 'Eso es solo el axil del pilar. Falta sumar el peso de la zapata.'),
                                      (W1, 'Eso es solo el peso de la zapata. Falta sumar el axil del pilar.')])],
    pista=r'$$W=a\,b\,h\,\gamma_h\qquad V=N+W$$',
    sol=[r'$$W=a\,b\,h\,\gamma_h=3{,}00\cdot 2{,}00\cdot 0{,}75\cdot 25=%s\ \mathrm{kN}$$' % t(W1, 1),
         r'$$V=N+W=145+%s=%s\ \mathrm{kN}$$' % (t(W1, 1), t(V1, 1))],
    lect='El peso propio es el %s %% de la carga total: en una zapata tan poco cargada no se puede despreciar.' % n(100 * W1 / V1, 0),
    fa=zf(N=NL, W='{W} = ?', R=dict(e=0, lab='{V} = ?'), dims=True),
    fd=zf(N=NL, W='{W} = %s kN' % n(W1, 1), R=dict(e=0, lab='{V} = %s kN' % n(V1, 1)), dims=True)))

Z.append(paso('z2', 'Fase I: sin momento',
    'Con la carga centrada, la presión sobre el terreno es uniforme.',
    campos=[F('s0', r'\sigma', 'kPa', s0, 1, [(N1 / (a * b), AX),
                                               (V1 / a, 'Has dividido por un lado. La carga se reparte en el área de la base: 3,00 · 2,00 = 6,00 m².'),
                                               (V1 / b, 'Has dividido por un lado. La carga se reparte en el área de la base: 3,00 · 2,00 = 6,00 m².')])],
    pista=r'$$\sigma=\dfrac{V}{a\,b}$$',
    sol=[r'$$\sigma=\dfrac{V}{a\,b}=\dfrac{%s}{3{,}00\cdot 2{,}00}=%s\ \mathrm{kPa}$$' % (t(V1, 1), t(s0, 1))],
    lect='Es la cuarta parte de los 170 kPa que admite el terreno.',
    fa=zf(N=NL, pres=dict(k='uni', s1=s0, s2=s0, x=a, real=False, l2='{σ} = ?')),
    fd=zf(N=NL, pres=dict(k='uni', s1=s0, s2=s0, x=a, real=True, l2='%s kPa' % n(s0, 1)))))

sM3 = 6 * f3['M'] / (b * a * a)
Z.append(paso('z3', 'Fase III: toda la base comprime',
    r'Con $M_y = 80$ kN·m la resultante se aparta una distancia $e$ del centro. Mientras $e \le a/6 = 0{,}50$ m, toda la base comprime y la ley de presiones es un trapecio.',
    campos=[F('e', 'e', 'm', f3['e'], 3, [(f3['M'] / N1, 'Has dividido por el axil del pilar. La excentricidad se mide con la carga total en la base, $V = %s$ kN.' % t(V1, 1))]),
            F('smax', r'\sigma_{max}', 'kPa', f3['smax'], 2,
              [(s0 + f3['M'] / (a * b * b / 6), 'Has usado el módulo resistente del lado corto. $M_y$ hace variar la presión a lo largo del lado de 3,00 m: ese es el que va al cuadrado.'),
               (s0 * (1 + f3['e'] / a), 'Falta el 6 en el término del momento.'),
               (N1 / (a * b) + sM3, AX),
               (f3['smin'], 'Ese es el borde menos cargado. El máximo lleva el signo más.')], nom=r'\sigma_{max}'),
            F('smin', r'\sigma_{min}', 'kPa', f3['smin'], 2,
              [(s0 - f3['M'] / (a * b * b / 6), 'Has usado el módulo resistente del lado corto. $M_y$ hace variar la presión a lo largo del lado de 3,00 m: ese es el que va al cuadrado.'),
               (s0 * (1 - f3['e'] / a), 'Falta el 6 en el término del momento.'),
               (f3['smax'], 'Ese es el borde más cargado. El mínimo lleva el signo menos.')])],
    pista=r'$$e=\dfrac{M_y}{V}\qquad \sigma=\dfrac{V}{a\,b}\pm\dfrac{6\,M_y}{b\,a^2}$$',
    sol=[r'$$e=\dfrac{M_y}{V}=\dfrac{80}{%s}=%s\ \mathrm{m}\ \leq\ 0{,}50\ \mathrm{m}$$' % (t(V1, 1), t(f3['e'], 3)),
         r'$$\dfrac{6\,M_y}{b\,a^2}=\dfrac{6\cdot 80}{2{,}00\cdot 3{,}00^2}=%s\ \mathrm{kPa}$$' % t(sM3, 3),
         r'$$\sigma=%s\pm %s=%s\ \mathrm{y}\ %s\ \mathrm{kPa}$$' % (t(s0, 3), t(sM3, 3), t(f3['smax'], 2), t(f3['smin'], 2))],
    lect='Un borde sube a %s kPa y el otro baja a %s kPa. La media sigue siendo %s kPa.' % (n(f3['smax'], 2), n(f3['smin'], 2), n(s0, 2)),
    fa=zf(N=NL, M='{M|y} = 80 kN·m', R=dict(e=0.32, lab='{V}', dim='{e} = ?'), pres=dict(k='trap', s1=20, s2=60, x=a, real=False, l1='?', l2='?')),
    fd=zf(N=NL, M='{M|y} = 80 kN·m', R=dict(e=f3['e'], lab='{V}', dim='{e} = %s m' % n(f3['e'], 3)),
          pres=dict(k='trap', s1=f3['smin'], s2=f3['smax'], x=a, real=True, l1='%s kPa' % n(f3['smin'], 2), l2='%s kPa' % n(f3['smax'], 2)))))

Z.append(paso('z4', '¿Con qué momento empieza a despegar?',
    r'La base deja de estar toda comprimida cuando la resultante sale del núcleo central, es decir, cuando $e$ supera $a/6$. Calcula el momento con el que la resultante llega justo a ese borde.',
    campos=[F('Mdesp', r'M_{desp}', 'kN·m', P1['Mdesp'], 2,
              [(P1['Mvuelco'], 'Ese es el momento con $e = a/4$, que es el límite de vuelco. El despegue empieza antes, con $e = a/6$.'),
               (N1 * a / 6, AX),
               (V1 * b / 6, 'Has usado el lado corto. $M_y$ trabaja a lo largo del lado de 3,00 m.'),
               (V1 / 6, 'Falta el lado: la excentricidad límite es $a/6 = 0{,}50$ m, no 1/6.')])],
    op=OP('¿Qué fases despegan?',
          ('Ninguna', 0, 'Las fases V y VI tienen 160 y 200 kN·m: superan los %s kN·m.' % n(P1['Mdesp'], 2)),
          ('Solo la VI', 0, 'La fase V, con 160 kN·m, también supera los %s kN·m.' % n(P1['Mdesp'], 2)),
          ('La V y la VI', 1),
          ('La IV, la V y la VI', 0, 'La fase IV tiene 120 kN·m: se queda por debajo de %s kN·m y toda la base comprime.' % n(P1['Mdesp'], 2)), chip='Despegan la V y la VI'),
    pista=r'$$M_{desp}=V\,\dfrac{a}{6}$$',
    sol=[r'$$M_{desp}=V\,\dfrac{a}{6}=%s\cdot 0{,}50=%s\ \mathrm{kN{\cdot}m}$$' % (t(V1, 1), t(P1['Mdesp'], 2)),
         'Fases I a IV (0, 40, 80 y 120 kN·m): no despega. Fases V y VI (160 y 200 kN·m): sí.'],
    lect='A partir de aquí la ley trapecial daría tracciones en un borde, y el terreno no las admite: hay que cambiar de fórmula.',
    fa=zf(N=NL, M='{M|y} = ?', R=dict(e=a / 6, lab='{V}', dim='{e} = {a}/6'), core=True),
    fd=dict(t='fases', f=[dict(nom=u['nom'], M=u['M'], k=('tri' if u['despega'] else ('uni' if u['M'] == 0 else 'trap')), s1=u['smin'], s2=u['smax'], x=u['x'],
                               lab='%s kPa' % n(u['smax'], 1)) for u in FS], a=a)))

Z.append(paso('z5', 'Fase VI: la base despega',
    r'Con $M_y = 200$ kN·m la resultante cae fuera del núcleo central. Solo comprime una longitud $x$, medida desde el borde más cargado, y la ley es un triángulo. El momento decide cuánta base apoya; el equilibrio vertical da después la presión.',
    campos=[F('e', 'e', 'm', f6['e'], 3, [(f6['M'] / N1, 'Has dividido por el axil del pilar. La excentricidad se mide con la carga total en la base, $V = %s$ kN.' % t(V1, 1))]),
            F('x', 'x', 'm', f6['x'], 2, [(a / 2 - f6['e'], 'Esa es la distancia de la resultante al borde. La zona comprimida mide tres veces esa distancia.'),
                                          (3 * f6['e'], 'La zona comprimida se mide desde el borde cargado: es $3\\,(a/2-e)$, no $3\\,e$.')]),
            F('smax', r'\sigma_{max}', 'kPa', f6['smax'], 1,
              [(s0 * (1 + 6 * f6['e'] / a), 'Has usado la ley trapecial, pero la base despega: en el otro borde daría tracciones. Con despegue, la ley es un triángulo de base $x$.'),
               (V1 / (f6['x'] * b), 'Falta el 2: la ley es triangular, y la presión máxima es el doble de la media en la zona comprimida.'),
               (2 * V1 / (f6['x'] * a), 'Has dividido por el lado largo. La zona comprimida mide $x$ por el lado corto, 2,00 m.'),
               (2 * N1 / (f6['x'] * b), AX)])],
    pista=r'$$e=\dfrac{M_y}{V}\qquad x=3\left(\dfrac{a}{2}-e\right)\qquad \sigma_{max}=\dfrac{2\,V}{x\,b}$$ La resultante del triángulo está a $x/3$ del borde y tiene que caer donde cae $V$, a $a/2-e$: de ahí sale $x$. El volumen del triángulo tiene que valer $V$: de ahí sale $\sigma_{max}$. El momento no aparece en esa fórmula, pero está dentro de $x$.',
    sol=[r'$$e=\dfrac{200}{%s}=%s\ \mathrm{m}\ >\ 0{,}50\ \mathrm{m}$$' % (t(V1, 1), t(f6['e'], 3)),
         r'$$x=3\,(1{,}50-%s)=%s\ \mathrm{m}$$' % (t(f6['e'], 3), t(f6['x'], 2)),
         r'$$\sigma_{max}=\dfrac{2\cdot %s}{%s\cdot 2{,}00}=%s\ \mathrm{kPa}$$' % (t(V1, 1), t(f6['x'], 2), t(f6['smax'], 1))],
    lect='Apoya el %s %% de la base y la presión se queda en %s kPa: no llega a los 170 kPa admisibles. Falta ver si la zapata es estable.' % (n(f6['pct'], 0), n(f6['smax'], 1)),
    fa=zf(N=NL, M='{M|y} = 200 kN·m', R=dict(e=0.72, lab='{V}', dim='{e} = ?'), pres=dict(k='tri', s1=0, s2=95, x=2.3, real=False, l2='?', lx='{x} = ?')),
    fd=zf(N=NL, M='{M|y} = 200 kN·m', R=dict(e=f6['e'], lab='{V}', dim='{e} = %s m' % n(f6['e'], 3)),
          pres=dict(k='tri', s1=0, s2=f6['smax'], x=f6['x'], real=True, l2='%s kPa' % n(f6['smax'], 1), lx='{x} = %s m' % n(f6['x'], 2)))))

Z.append(paso('z6', 'Vuelco en la fase VI',
    'Para el vuelco, el DB SE-C multiplica por 1,8 lo que desestabiliza y por 0,9 lo que estabiliza. Los momentos se toman respecto a la arista de la base: el volcador, con su 1,8, no puede superar al estabilizador, con su 0,9.',
    campos=[F('Md', r'1{,}8\,M_y', 'kN·m', f6['Mdst'], 0, [(f6['M'], 'Falta el coeficiente 1,8 de las acciones desestabilizadoras.'),
                                                           (0.9 * f6['M'], 'Al momento que vuelca le corresponde el 1,8. El 0,9 es para lo que estabiliza.')], nom=r'1{,}8\,M_y'),
            F('Ms', r'0{,}9\,V\,\dfrac{a}{2}', 'kN·m', f6['Mstb'], 1,
              [(V1 * a / 2, 'Falta el coeficiente 0,9 de las acciones estabilizadoras.'),
               (0.9 * V1 * a, 'El brazo es la distancia de la carga a la arista: la mitad del lado, 1,50 m.'),
               (0.9 * N1 * a / 2, 'Estabiliza toda la carga vertical, $V = %s$ kN, no solo el axil del pilar.' % t(V1, 1)),
               (0.9 * V1 * b / 2, 'Has tomado el lado corto. Con $M_y$, la zapata gira alrededor de la arista perpendicular al lado de 3,00 m.')], nom=r'0{,}9\,V\,a/2')],
    op=OP('¿Cumple el vuelco?', ('Sí', 0, '%s es mayor que %s: el momento volcador de cálculo supera al estabilizador.' % (n(f6['Mdst'], 0), n(f6['Mstb'], 1))), ('No', 1), chip='Vuelco: no cumple'),
    pista=r'$$1{,}8\,M_y\ \leq\ 0{,}9\,V\,\dfrac{a}{2}$$',
    sol=[r'$$1{,}8\,M_y=1{,}8\cdot 200=%s\ \mathrm{kN{\cdot}m}$$' % t(f6['Mdst'], 0),
         r'$$0{,}9\,V\,\dfrac{a}{2}=0{,}9\cdot %s\cdot 1{,}50=%s\ \mathrm{kN{\cdot}m}$$' % (t(V1, 1), t(f6['Mstb'], 1)),
         '%s > %s: no cumple. Se pasa un %s %%.' % (n(f6['Mdst'], 0), n(f6['Mstb'], 1), n(100 * (f6['r_vuelco'] - 1), 0))],
    lect=r'La presión cumplía y el equilibrio no: son dos comprobaciones distintas, y en esta zapata manda la segunda. El límite está en $e = a/4$, es decir, en %s kN·m.' % n(P1['Mvuelco'], 1),
    fa=zf(N=NL, M='{M|y} = 200 kN·m', piv=dict(lv='{V} = %s kN' % n(V1, 1), lm='vuelca: 1,8 · {M|y}', ls='sujeta: 0,9 · {V} · {a}/2')),
    fd=zf(N=NL, M='{M|y} = 200 kN·m', piv=dict(lv='{V} = %s kN' % n(V1, 1), lm='vuelca: %s kN·m' % n(f6['Mdst'], 0), ls='sujeta: %s kN·m' % n(f6['Mstb'], 1))),
    xd=[dict(t='meter', nom='Vuelco en la fase VI', val=f6['Mdst'], lim=f6['Mstb'], lv='%s kN·m' % n(f6['Mdst'], 0), ll='límite: %s kN·m' % n(f6['Mstb'], 1))]))

Z.append(paso('z7', 'Fase final: dos momentos a la vez',
    r'Ahora actúan $M_y = 140$ y $M_x = 100$ kN·m. La resultante se aparta del centro en las dos direcciones: $e_x = M_y/V$ a lo largo del lado $a$ y $e_y = M_x/V$ a lo largo del lado $b$. Toda la base comprime solo si $e_x/a + e_y/b \le 1/6$.',
    campos=[F('eps', r'\dfrac{e_x}{a}', '', FN['eps'], 3,
              [(FN['ex'], 'Eso es $e_x$ en metros. Falta dividir por el lado $a = 3{,}00$ m.'),
               (FN['ex'] / b, 'Cada excentricidad se divide por el lado de su dirección: $e_x$, entre 3,00 m.'),
               (140 / N1 / a, AX)], nom='e_x/a'),
            F('dlt', r'\dfrac{e_y}{b}', '', FN['dlt'], 3,
              [(FN['ey'], 'Eso es $e_y$ en metros. Falta dividir por el lado $b = 2{,}00$ m.'),
               (FN['ey'] / a, 'Cada excentricidad se divide por el lado de su dirección: $e_y$, entre 2,00 m.'),
               (100 / N1 / b, AX)], nom='e_y/b')],
    op=OP('¿Comprime toda la base?', ('Sí', 0, 'La suma es %s, mayor que 1/6 = 0,167.' % n(FN['nucleo'], 3)), ('No: despega una esquina', 1), chip='Despega una esquina'),
    pista=r'$$e_x=\dfrac{M_y}{V}\qquad e_y=\dfrac{M_x}{V}$$',
    sol=[r'$$e_x=\dfrac{140}{%s}=%s\ \mathrm{m}\qquad e_y=\dfrac{100}{%s}=%s\ \mathrm{m}$$' % (t(V1, 1), t(FN['ex'], 3), t(V1, 1), t(FN['ey'], 3)),
         r'$$\begin{aligned}\dfrac{e_x}{a}+\dfrac{e_y}{b}&=\dfrac{%s}{3{,}00}+\dfrac{%s}{2{,}00}\\&=%s+%s=%s\ >\ \dfrac{1}{6}\end{aligned}$$' % (t(FN['ex'], 3), t(FN['ey'], 3), t(FN['eps'], 3), t(FN['dlt'], 3), t(FN['nucleo'], 3))],
    lect='Con la ley lineal saldría una esquina con %s kPa de tracción: no vale. La presión máxima se lee en un ábaco de dos entradas.' % n(-min(FN['esq']), 1),
    fa=dict(t='planta', a=a, b=b, pt=None),
    fd=dict(t='planta', a=a, b=b, pt=[FN['ex'], FN['ey']], lab='{V}')))

smax_ab = 3.80 * V1 / (a * b)
Z.append(paso('z8', 'Fase final: presión máxima',
    r'En el ábaco, entrando con $e_x/a = %s$ y $e_y/b = %s$, se lee $\mu = 3{,}80$. La presión máxima es $\mu$ veces la presión media: los dos momentos están dentro de $\mu$, a través de las excentricidades.' % (t(FN['eps'], 3), t(FN['dlt'], 3)),
    campos=[F('smax', r'\sigma_{max}', 'kPa', smax_ab, 1,
              [(3.80 * N1 / (a * b), AX),
               (max(FN['esq']), 'Ese es el valor de la ley lineal, que aquí no vale porque da tracciones en la esquina opuesta. Usa el coeficiente $\\mu$ del ábaco.'),
               (s0, 'Esa es la presión media. Falta multiplicar por $\\mu = 3{,}80$.'),
               (3.80 * V1 / a, 'Has dividido por un lado. La presión media es la carga entre el área, 6,00 m².')])],
    op=OP('¿Cumple el límite de 170 kPa?', ('Sí', 1), ('No', 0, '%s kPa queda por debajo de 170 kPa.' % n(smax_ab, 1)), chip='Cumple los 170 kPa'),
    pista=r'$$\sigma_{max}=\mu\,\dfrac{V}{a\,b}$$',
    sol=[r'$$\begin{aligned}\sigma_{max}&=\mu\,\dfrac{V}{a\,b}=3{,}80\cdot\dfrac{%s}{6{,}00}\\&=%s\ \mathrm{kPa}\ \leq\ 170\ \mathrm{kPa}\end{aligned}$$' % (t(V1, 1), t(smax_ab, 1))],
    lect='Cumple, al %s %%, y apoya el %s %% de la base. El segundo momento ha subido la presión de unos 90 a %s kPa. El vuelco, comprobado en cada dirección por separado, queda al %s %% y al %s %%.'
         % (n(100 * smax_ab / P1['slim'], 0), n(FN['pct'], 0), n(smax_ab, 0), n(100 * FN['vy']['r'], 0), n(100 * FN['vx']['r'], 0)),
    fa=dict(t='img', src='p1_mu', alt='Ábaco de dos entradas: coeficiente μ en función de e_x/a y e_y/b. El punto de la fase final está marcado: μ = 3,80.', cap='Ábaco de los apuntes: μ = σ_max · a · b / V.'),
    fd=dict(t='img', src='p1_planta', alt='Planta de la zapata en la fase final: zona que no apoya, líneas de igual presión y 163,2 kPa en la esquina más cargada.', cap='Planta de la zapata. Valor exacto en la esquina: %s kPa.' % n(FN['smax'], 1)),
    xd=[dict(t='meter', nom='Presión máxima en la fase final', val=smax_ab, lim=P1['slim'], lv='%s kPa' % n(smax_ab, 1), ll='límite: 170 kPa')]))

ZAP = dict(id='zapata', tipo='Zapata', titulo='Una zapata, fase a fase', lema='¿Aguanta la zapata todas las fases de la obra?',
    enun=['Zapata de 3,00 × 2,00 × 0,75 m bajo un pilar de esquina de una nave. Hormigón de 25 kN/m³.',
          r'Axil del pilar: $N = 145$ kN en todas las fases, sin mayorar.',
          r'El momento en la base crece de fase en fase. Fases I a VI: $M_y$ = 0, 40, 80, 120, 160 y 200 kN·m. Fase final: $M_y = 140$ y $M_x = 100$ kN·m a la vez.',
          'El terreno no admite tracciones y la presión máxima no debe pasar de 170 kPa.'],
    nota=r'$M_y$ hace variar la presión a lo largo del lado de 3,00 m; $M_x$, a lo largo del de 2,00 m.',
    pide='Presión máxima en las fases, desde qué momento despega la base, hasta cuál es estable y qué pasa en la fase final.',
    fig=zf(N=NL, M='{M|y}', W='{W}', dims=True),
    pasos=Z,
    fin=dict(titulo='Aguanta todas las fases menos una',
             filas=[['¿Desde cuándo despega?', 'Desde %s kN·m: fases V y VI' % n(P1['Mdesp'], 2)],
                    ['¿Hasta cuándo es estable?', 'Hasta %s kN·m. La fase VI, con 200 kN·m, no cumple el vuelco' % n(P1['Mvuelco'], 1)],
                    ['Presión máxima con un momento', '%s kPa en la fase VI: el %s %% del límite' % (n(f6['smax'], 1), n(100 * f6['smax'] / P1['slim'], 0))],
                    ['Presión máxima en la fase final', '%s kPa: el %s %% del límite' % (n(smax_ab, 1), n(100 * smax_ab / P1['slim'], 0))]],
             idea='Presión admisible y equilibrio son dos comprobaciones distintas. En esta zapata manda la segunda.',
             fig=Z[3]['fig']['d']))

# =====================================================================================================================
# 2 · PILOTE POR EL SPT (P4)
# =====================================================================================================================
p4 = P4['p']; D4 = P4['D']; A4 = P4['A']; per4 = P4['per']; AL = P4['alt']
TAU = [12.5, 50.0, 30.0, 100.0]
def pf(**k):
    d = dict(t='pil'); d.update(k); return d
def seg(parts, falta=None):
    for q in parts: q['vs'] = n(q['v'], 0)
    tot = sum(q['v'] for q in parts)
    return dict(t='seg', nom='Lo que resiste el terreno, sin dividir por 3', obj=P4['Rck_nec'], parts=parts, falta=(dict(v=falta, vs=n(falta, 0)) if falta else None),
                lo=('suma %s kN · hacen falta 9000 kN' % n(tot, 0)) if not falta else 'hacen falta 9000 kN')
C_P, C_F1, C_F2 = '#C55A11', '#2f6fb5', '#7a4fb3'
DIAM = 'Has usado el diámetro. El fuste roza en todo su contorno: el perímetro es $\\pi\\,\\varnothing = %s$ m.' % t(per4, 3)

Q = []
Q.append(paso('p1', 'El diámetro, por el tope estructural',
    'El hormigón del pilote no puede trabajar a más de 6 MPa de tensión media. De ahí sale el área mínima y, de ella, el diámetro.',
    campos=[F('Amin', r'A_{min}', 'm²', P4['Amin'], 3, [(P4['sig_tope'] / P4['Q'], 'Está al revés: el área es la carga entre la tensión.')]),
            F('Dmin', r'\varnothing_{min}', 'm', P4['Dmin'], 3,
              [(math.sqrt(P4['Amin'] / math.pi), 'Eso es el radio. El diámetro es el doble.'),
               (math.sqrt(P4['Amin']), 'Eso sería el lado de un cuadrado con esa área. En un círculo, $A = \\pi\\,\\varnothing^2/4$.'),
               (4 * P4['Amin'] / math.pi, 'Falta la raíz cuadrada.')])],
    pista=r'$$A\geq\dfrac{Q}{\sigma_{tope}}\qquad \varnothing\geq\sqrt{\dfrac{4\,A}{\pi}}$$ Cuidado con las unidades: 6 MPa son 6000 kPa.',
    sol=[r'$$A\geq\dfrac{Q}{\sigma_{tope}}=\dfrac{3000}{6000}=%s\ \mathrm{m^2}$$' % t(P4['Amin'], 3),
         r'$$\varnothing\geq\sqrt{\dfrac{4\cdot 0{,}500}{\pi}}=%s\ \mathrm{m}$$' % t(P4['Dmin'], 3)],
    lect='Se adopta Ø 0,85 m, el diámetro del pilote tipo de los apuntes.',
    fa=pf(D='Ø = ?', tip=None, L='{L} = ?'),
    fd=pf(D='Ø 0,85 m', tip=None, L='{L} = ?')))

Q.append(paso('p2', 'Área y perímetro del pilote',
    'Con Ø 0,85 m, calcula el área de la punta y el perímetro del fuste. Harán falta en los pasos siguientes.',
    campos=[F('Ap', r'A_p', 'm²', A4, 3, [(math.pi * D4 ** 2, 'Has usado el diámetro como si fuera el radio: $A_p = \\pi\\,\\varnothing^2/4$.'),
                                          (math.pi * D4, 'Eso es el perímetro. El área es $\\pi\\,\\varnothing^2/4$.'),
                                          (D4 ** 2, 'Falta el factor $\\pi/4$: eso es el área de un cuadrado de 0,85 m de lado.')]),
            F('per', r'\pi\,\varnothing', 'm', per4, 3, [(2 * math.pi * D4, 'El perímetro es $2\\,\\pi\\,r$, y el radio es la mitad del diámetro.'),
                                                        (D4, 'Eso es el diámetro. El fuste roza en todo su contorno: $\\pi\\,\\varnothing$.')], nom=r'\pi\,\varnothing')],
    pista=r'$$A_p=\dfrac{\pi\,\varnothing^2}{4}\qquad \text{perímetro}=\pi\,\varnothing$$',
    sol=[r'$$A_p=\dfrac{\pi\cdot 0{,}85^2}{4}=%s\ \mathrm{m^2}$$' % t(A4, 3),
         r'$$\pi\,\varnothing=\pi\cdot 0{,}85=%s\ \mathrm{m}$$' % t(per4, 3)],
    lect='Con este diámetro, el tope estructural es 6000 · %s = %s kN: más que los 3000 kN de carga.' % (n(A4, 4), n(P4['Qtope'], 0)),
    fa=dict(t='circ', D='Ø 0,85 m', A='{A|p} = ?', P='perímetro = ?'),
    fd=dict(t='circ', D='Ø 0,85 m', A='{A|p} = %s m²' % n(A4, 3), P='perímetro = %s m' % n(per4, 3))))

Q.append(paso('p3', 'Rozamiento por fuste, estrato a estrato',
    r'Con el método del SPT, el rozamiento unitario es $\tau_f = 2{,}5\,N$, en kPa. Cada estrato aporta su $\tau_f$ multiplicado por su espesor.',
    campos=[F('tau4', r'\tau_f\ \text{(estrato IV)}', 'kPa', TAU[3], 0,
              [(40, 'Eso es el golpeo $N$. Falta multiplicar por 2,5.'), (8, 'Esa es la resistencia por punta, en MPa. El fuste es $2{,}5\\,N$.')], nom=r'\tau_f\,(\mathrm{IV})'),
            F('S15', r'\sum\tau_f\,h\ \text{(hasta la cota −15)}', 'kN/m', P4['S15'], 0,
              [(5 * 4 + 20 * 5 + 12 * 6, 'Has sumado $N$ por espesor. Falta el 2,5.'),
               (sum(TAU[:3]), 'Has sumado los $\\tau_f$ sin multiplicar cada uno por el espesor de su estrato.'),
               (12.5 * 4 + 50 * 9 + 30 * 15, 'Has multiplicado por la cota del fondo de cada estrato y no por su espesor: 4,0, 5,0 y 6,0 m.')], nom=r'\sum\tau_f\,h')],
    pista='Espesores de los estratos I, II y III: 4,0, 5,0 y 6,0 m. Multiplica el $\\tau_f$ de cada uno por su espesor y suma los tres.',
    sol=[r'$$\tau_f=2{,}5\cdot 40=100\ \mathrm{kPa}$$',
         r'$$2{,}5\cdot 5=12{,}5\qquad 2{,}5\cdot 20=50\qquad 2{,}5\cdot 12=30\ \mathrm{kPa}$$',
         r'$$12{,}5\cdot 4{,}0+50\cdot 5{,}0+30\cdot 6{,}0=%s\ \mathrm{kN/m}$$' % t(P4['S15'], 0)],
    lect='En el estrato IV, cada metro de pilote añade 100 kN/m. El DB SE-C da esta expresión para pilotes hincados y no ofrece otra para los perforados: aplicarla aquí es el criterio de los apuntes.',
    fa=pf(D='Ø 0,85 m', tip=None, L='{L} = ?', tau=['?', '?', '?', '?']),
    fd=pf(D='Ø 0,85 m', tip=None, L='{L} = ?', tau=['12,5 kPa', '50 kPa', '30 kPa', '100 kPa'], real=True)))

Q.append(paso('p4', 'Lo que tiene que dar el terreno, y la punta',
    r'Con $\gamma_R = 3$, el terreno tiene que resistir tres veces la carga. La punta, bien metida en el estrato IV, trabaja con $N = 40$: $q_p = f_N\,N$, en MPa, con $f_N = 0{,}2$.',
    campos=[F('Rck', r'R_{ck}', 'kN', P4['Rck_nec'], 0, [(P4['Q'], 'Esa es la carga. La resistencia característica tiene que ser $\\gamma_R = 3$ veces mayor.'),
                                                        (P4['Q'] / 3, 'Has dividido por $\\gamma_R$. Aquí se busca cuánto tiene que resistir el terreno: se multiplica.')]),
            F('qp', 'q_p', 'MPa', 8.0, 1, [(16.0, '0,4 es el valor de los pilotes hincados. Este es hormigonado in situ: $f_N = 0{,}2$.'),
                                           (100.0, 'Esa es la fórmula del fuste. La punta es $f_N\\,N$.')]),
            F('Rpk', r'R_{pk}', 'kN', P4['Rpk'], 0, [(8000 * P4['Amin'], 'Has usado el área mínima, 0,500 m². El pilote adoptado es de Ø 0,85 m: $A_p = %s$ m².' % t(A4, 3)),
                                                    (16000 * A4, '0,4 es el valor de los pilotes hincados. Este es hormigonado in situ: $f_N = 0{,}2$.'),
                                                    (8000 * per4, 'Has multiplicado por el perímetro. La punta trabaja con su área, $A_p = %s$ m².' % t(A4, 3))])],
    pista=r'$$R_{ck}\geq\gamma_R\,Q\qquad q_p=f_N\,N\qquad R_{pk}=q_p\,A_p$$ Cuidado con las unidades: 1 MPa son 1000 kPa.',
    sol=[r'$$R_{ck}\geq\gamma_R\,Q=3\cdot 3000=9000\ \mathrm{kN}$$',
         r'$$q_p=f_N\,N=0{,}2\cdot 40=8\ \mathrm{MPa}$$',
         r'$$R_{pk}=8000\cdot %s=%s\ \mathrm{kN}$$' % (t(A4, 4), t(P4['Rpk'], 0))],
    lect='La punta da la mitad de lo que hace falta. El resto, %s kN, lo tiene que poner el fuste.' % n(P4['Rfk_nec'], 0),
    fa=pf(D='Ø 0,85 m', tip=None, L='{L} = ?', tau=['12,5 kPa', '50 kPa', '30 kPa', '100 kPa'], real=True, qp='{R|pk} = ?'),
    fd=pf(D='Ø 0,85 m', tip=None, L='{L} = ?', tau=['12,5 kPa', '50 kPa', '30 kPa', '100 kPa'], real=True, qp='{R|pk} = %s kN' % n(P4['Rpk'], 0)),
    xd=[seg([dict(n='Punta', v=P4['Rpk'], c=C_P)], falta=P4['Rfk_nec'])]))

Q.append(paso('p5', 'El fuste que falta y la longitud',
    'Lo que no da la punta lo tiene que dar el fuste. Hasta la cota −15 el terreno aporta 480 kN/m; el resto sale del estrato IV, a 100 kN/m por cada metro de pilote.',
    campos=[F('Rfk', r'R_{fk}', 'kN', P4['Rfk_nec'], 0, [(P4['Rck_nec'], 'Esos son los 9000 kN completos. La punta ya da %s kN: réstalos.' % n(P4['Rpk'], 0))]),
            F('S', r'\sum\tau_f\,L', 'kN/m', P4['S_nec'], 0,
              [(P4['Rfk_nec'] / D4, DIAM),
               (P4['Rfk_nec'] / A4, 'Has dividido por el área de la punta. El fuste trabaja en su superficie lateral: divide por el perímetro, %s m.' % n(per4, 3)),
               (P4['Rck_nec'] / per4, 'Has repartido los 9000 kN enteros. La punta ya da %s kN: al fuste le quedan %s kN.' % (n(P4['Rpk'], 0), n(P4['Rfk_nec'], 0)))], nom=r'\sum\tau_f\,L'),
            F('L4', r'L_{IV}', 'm', P4['L4_nec'], 1,
              [(P4['S_nec'] / 100, 'Falta descontar los 480 kN/m que ya da el terreno hasta la cota −15.'),
               ((P4['Rfk_nec'] / D4 - 480) / 100, DIAM),
               (15 + P4['L4_nec'], 'Esa es la longitud total, desde la superficie. Aquí se pide solo el tramo dentro del estrato IV.')])],
    pista=r'$$R_{fk}\geq R_{ck}-R_{pk}\qquad \sum\tau_f\,L\geq\dfrac{R_{fk}}{\pi\,\varnothing}\qquad L_{IV}\geq\dfrac{\sum\tau_f\,L-480}{100}$$',
    sol=[r'$$R_{fk}\geq 9000-%s=%s\ \mathrm{kN}$$' % (t(P4['Rpk'], 0), t(P4['Rfk_nec'], 0)),
         r'$$\sum\tau_f\,L\geq\dfrac{%s}{%s}=%s\ \mathrm{kN/m}$$' % (t(P4['Rfk_nec'], 0), t(per4, 3), t(P4['S_nec'], 0)),
         r'$$L_{IV}\geq\dfrac{%s-%s}{100}=%s\ \mathrm{m}$$' % (t(P4['S_nec'], 0), t(P4['S15'], 0), t(P4['L4_nec'], 1))],
    lect='La punta queda en la cota −26,9. Se adopta un pilote de 27,0 m: 12,0 m dentro del estrato IV.',
    fa=pf(D='Ø 0,85 m', tip=None, L='{L|IV} = ?', tau=['12,5 kPa', '50 kPa', '30 kPa', '100 kPa'], real=True, qp='{R|pk} = %s kN' % n(P4['Rpk'], 0)),
    fd=pf(D='Ø 0,85 m', tip=-27.0, L='{L|IV} = 12,0 m', tau=['12,5 kPa', '50 kPa', '30 kPa', '100 kPa'], real=True, qp='{R|pk} = %s kN' % n(P4['Rpk'], 0)),
    xa=[seg([dict(n='Punta', v=P4['Rpk'], c=C_P)], falta=P4['Rfk_nec'])],
    xd=[seg([dict(n='Punta', v=P4['Rpk'], c=C_P), dict(n='Fuste, estratos I a III', v=per4 * 480, c=C_F1), dict(n='Fuste, estrato IV (12,0 m)', v=per4 * 1200, c=C_F2)])]))

Q.append(paso('p6', 'Comprobación con 27,0 m',
    r'Con 12,0 m dentro del estrato IV, comprueba la resistencia de cálculo. La punta vale lo supuesto si entra más de $6\,\varnothing$ en el estrato IV: así las zonas que la rodean tienen $N = 40$.',
    campos=[F('d6', r'6\,\varnothing', 'm', P4['zona']['d6'], 1, [(P4['zona']['d3'], '$3\\,\\varnothing$ es la zona por debajo de la punta. Por encima se cuentan $6\\,\\varnothing$.')], nom=r'6\,\varnothing'),
            F('Rfk', r'R_{fk}', 'kN', p4['Rfk'], 0,
              [(D4 * p4['S'], DIAM),
               (per4 * 1200, 'Faltan los 480 kN/m que aportan los estratos I a III.'),
               (per4 * (480 + 100 * 27), 'Los 100 kN/m solo cuentan en los 12,0 m del estrato IV, no en toda la longitud.')]),
            F('Rcd', r'R_{cd}', 'kN', p4['Rcd'], 0,
              [(p4['Rck'], 'Esa es la resistencia característica. La de cálculo se divide por $\\gamma_R = 3$.'),
               (p4['Rfk'] / 3, 'Falta sumar la punta, %s kN.' % n(P4['Rpk'], 0))])],
    op=OP('¿Vale un pilote de Ø 0,85 m y 27,0 m?', ('Sí', 1), ('No', 0, '%s kN es más que los 3000 kN de carga, y 12,0 m es más que 5,1 m: cumple las dos condiciones.' % n(p4['Rcd'], 0)), chip='El pilote vale'),
    pista=r'$$R_{fk}=\pi\,\varnothing\,\sum\tau_f\,L\qquad R_{cd}=\dfrac{R_{pk}+R_{fk}}{\gamma_R}$$',
    sol=[r'$$6\,\varnothing=6\cdot 0{,}85=%s\ \mathrm{m}\ <\ 12{,}0\ \mathrm{m}$$' % t(P4['zona']['d6'], 1),
         r'$$R_{fk}=%s\cdot(480+100\cdot 12{,}0)=%s\ \mathrm{kN}$$' % (t(per4, 3), t(p4['Rfk'], 0)),
         r'$$R_{cd}=\dfrac{%s+%s}{3}=%s\ \mathrm{kN}\ \geq\ 3000\ \mathrm{kN}$$' % (t(P4['Rpk'], 0), t(p4['Rfk'], 0), t(p4['Rcd'], 0))],
    lect='Un pilote hormigonado in situ rinde por punta la mitad que uno hincado: por eso la longitud se va a 27 m. Con $f_N = 0{,}4$ bastarían %s m. Y con Ø 1,00 m, %s m: casi el mismo hormigón y 7 m menos de perforación.'
         % (n(-P4['hinc']['zmin'], 0), n(-AL['zmin'], 0)),
    fa=pf(D='Ø 0,85 m', tip=-27.0, L='{L|IV} = 12,0 m', tau=['12,5 kPa', '50 kPa', '30 kPa', '100 kPa'], real=True, qp='{R|pk} = %s kN' % n(P4['Rpk'], 0), zonas=['6 Ø = ?', '3 Ø']),
    fd=pf(D='Ø 0,85 m', tip=-27.0, L='{L|IV} = 12,0 m', tau=['12,5 kPa', '50 kPa', '30 kPa', '100 kPa'], real=True, qp='{R|pk} = %s kN' % n(P4['Rpk'], 0), zonas=['6 Ø = 5,1 m', '3 Ø']),
    xd=[seg([dict(n='Punta', v=P4['Rpk'], c=C_P), dict(n='Fuste, estratos I a III', v=per4 * 480, c=C_F1), dict(n='Fuste, estrato IV (12,0 m)', v=per4 * 1200, c=C_F2)]),
        dict(t='meter', nom='Carga frente a resistencia de cálculo', val=P4['Q'], lim=p4['Rcd'], lv='carga: 3000 kN', ll='resiste: %s kN' % n(p4['Rcd'], 0))]))

PIL = dict(id='pilote', tipo='Pilote', titulo='Un pilote por el método del SPT', lema='¿Qué diámetro y qué longitud hacen falta?',
    enun=['Pilote perforado y hormigonado in situ. Carga: 3000 kN, sin mayorar.',
          'Tope estructural: 6 MPa de tensión media en el hormigón.',
          r'Terreno: cuatro estratos, con golpeo $N_{SPT}$ = 5, 20, 12 y 40.',
          r'Método del SPT. Punta: $q_p = f_N\,N$ en MPa, con $f_N = 0{,}2$ por ser hormigonado in situ. Fuste: $\tau_f = 2{,}5\,N$ en kPa. Coeficiente de seguridad: $\gamma_R = 3$.'],
    nota='Los pesos específicos y el nivel freático no intervienen en este método.',
    pide='Diámetro y longitud mínimos del pilote.',
    fig=pf(D='Ø = ?', tip=None, L='{L} = ?'),
    pasos=Q,
    fin=dict(titulo='Ø 0,85 m y 27,0 m de longitud',
             filas=[['Diámetro', 'Ø 0,85 m, por el tope estructural (mínimo: %s m)' % n(P4['Dmin'], 3)],
                    ['Punta', '%s kN, con N = 40 y la punta más de 6 Ø dentro del estrato IV' % n(P4['Rpk'], 0)],
                    ['Fuste', '%s kN: %s kN/m por el perímetro, %s m' % (n(p4['Rfk'], 0), n(p4['S'], 0), n(per4, 3))],
                    ['Resistencia de cálculo', '%s kN, frente a 3000 kN de carga' % n(p4['Rcd'], 0)]],
             idea='Con el SPT, la punta no depende de la profundidad: la longitud sale de lo que le falta al fuste, sin tantear.',
             fig=Q[5]['fig']['d']))

# =====================================================================================================================
# 3 · MURO CON AGUA (P5)
# =====================================================================================================================
e5 = P5['emp']; b5 = P5['base']; Ka = P5['Ka']; H5 = P5['Ht']; hw = P5['hw']
def mf(**k):
    d = dict(t='muro'); d.update(k); return d
KA_MSG = 'Has usado $K_A = 0{,}172$. Manda el mínimo del DB SE-C: $K = 0{,}25$.'
PRV = dict(t=['%s kPa' % n(e5['p1'], 2), '%s kPa' % n(e5['p2'], 1)], w='%s kPa' % n(e5['pw'], 1))
EMV = dict(E1='{E|1} = %s' % n(e5['E1'], 2), E2='{E|2} = %s' % n(e5['E2'], 2), E3='{E|3} = %s' % n(e5['E3'], 2), Ew='{E|w} = %s' % n(e5['Ew'], 1))
PSV = dict(W1='{W|1} = %s' % n(P5['W1'], 1), W2='{W|2} = %s' % n(P5['W2'], 1), W3='{W|3} = %s' % n(P5['W3'], 1))

M = []
M.append(paso('m1', 'El coeficiente de empuje',
    'Trasdós vertical, terreno horizontal y sin rozamiento entre muro y relleno: empuje activo de Rankine.',
    campos=[F('Ka', 'K_A', '', Ka, 3,
              [(math.tan(math.radians(45 + 22.5)) ** 2, 'Ese es el coeficiente pasivo, con 45° + φ′/2. El activo lleva el signo menos.'),
               (math.tan(math.radians(22.5)), 'Falta elevar la tangente al cuadrado.'),
               (1 - math.sin(math.radians(45)), 'Ese es el coeficiente de empuje al reposo, 1 − sen φ′. El muro puede girar: se usa el activo.')])],
    op=OP('El DB SE-C no admite una presión de tierras menor que 0,25 veces la tensión efectiva vertical. ¿Con qué coeficiente se calcula?',
          ('Con 0,172', 0, 'Queda por debajo del mínimo del DB SE-C: se toma 0,25.'),
          ('Con 0,25', 1),
          ('Con la suma de los dos', 0, 'No se suman: se toma el mayor de los dos.'), chip='Se calcula con $K = 0{,}25$'),
    pista=r"$$K_A=\mathrm{tg}^2\left(45^{\circ}-\dfrac{\varphi'}{2}\right)$$",
    sol=[r"$$K_A=\mathrm{tg}^2\left(45^{\circ}-\dfrac{45^{\circ}}{2}\right)=%s$$" % t(Ka, 3),
         '0,172 es menor que 0,25: se toma $K = 0{,}25$ (DB SE-C, apartado 6.2.5).'],
    lect='Con φ′ = 45° el empuje activo sale muy pequeño. El mínimo del DB SE-C lo sube un %s %%.' % n(P5['inc_K'], 0),
    fa=mf(dims=True), fd=mf(dims=True, K='{K} = 0,25')))

M.append(paso('m2', 'Tensión vertical efectiva',
    'Por encima del agua las tierras pesan 23 kN/m³. Por debajo empujan con su peso sumergido: 23 − 10 = 13 kN/m³. El agua empieza a 1,00 m de la coronación y llega hasta la base de la zapata: 3,80 m.',
    campos=[F('sv1', r"\sigma'_v\ \text{(a 1,00 m)}", 'kPa', e5['sv1'], 1, [(13.0, 'Por encima del agua las tierras pesan con su peso total, 23 kN/m³.')], nom=r"\sigma'_v\,(1{,}00)"),
            F('sv2', r"\sigma'_v\ \text{(a 4,80 m)}", 'kPa', e5['sv2'], 1,
              [(23 * 4.8, 'Has usado el peso total en toda la altura. Bajo el agua, las tierras pesan 13 kN/m³.'),
               (13 * 4.8, 'El peso sumergido solo vale bajo el agua. El primer metro pesa 23 kN/m³.'),
               (13 * 3.8, 'Falta sumar el metro de tierras que hay sobre el agua: 23 kPa.'),
               (23 + 13 * 3.0, 'El agua llega hasta la base de la zapata: 3,00 + 0,80 = 3,80 m.')], nom=r"\sigma'_v\,(4{,}80)")],
    pista=r"Sobre el agua, $\sigma'_v=\gamma\,z$. Bajo el agua se añade el peso sumergido: $\sigma'_v=\gamma\,z_w+(\gamma-\gamma_w)\,h_w$, con $z_w = 1{,}00$ m y $h_w = 3{,}80$ m.",
    sol=[r"$$\sigma'_v\,(1{,}00)=23\cdot 1{,}00=%s\ \mathrm{kPa}$$" % t(e5['sv1'], 1),
         r"$$\sigma'_v\,(4{,}80)=%s+(23-10)\cdot 3{,}80=%s\ \mathrm{kPa}$$" % (t(e5['sv1'], 1), t(e5['sv2'], 1))],
    fa=mf(sv=['?', '?']), fd=mf(sv=['%s kPa' % n(e5['sv1'], 1), '%s kPa' % n(e5['sv2'], 1)])))

M.append(paso('m3', 'Presiones horizontales',
    'Las tierras empujan $K$ veces su tensión efectiva vertical. El agua empuja entera, sin coeficiente.',
    campos=[F('p1', r"\sigma'_h\ \text{(a 1,00 m)}", 'kPa', e5['p1'], 2, [(Ka * e5['sv1'], KA_MSG), (e5['sv1'], 'Esa es la tensión vertical. Falta multiplicar por $K = 0{,}25$.')], nom=r"\sigma'_h\,(1{,}00)"),
            F('p2', r"\sigma'_h\ \text{(a 4,80 m)}", 'kPa', e5['p2'], 1,
              [(Ka * e5['sv2'], KA_MSG), (0.25 * 23 * 4.8, 'Has usado el peso total en toda la altura. Bajo el agua, las tierras pesan 13 kN/m³.'),
               (e5['sv2'], 'Esa es la tensión vertical. Falta multiplicar por $K = 0{,}25$.')], nom=r"\sigma'_h\,(4{,}80)"),
            F('u', r'u\ \text{(en la base)}', 'kPa', e5['pw'], 1,
              [(10 * 4.8, 'El agua empieza a 1,00 m de la coronación: su altura es 3,80 m.'),
               (10 * 3.0, 'El agua llega hasta la base de la zapata: 3,00 + 0,80 = 3,80 m.'),
               (0.25 * e5['pw'], 'El agua no lleva coeficiente de empuje: empuja igual en todas las direcciones.')], nom='u')],
    pista=r"$$\sigma'_h=K\,\sigma'_v\qquad u=\gamma_w\,h_w$$",
    sol=[r'$$0{,}25\cdot %s=%s\ \mathrm{kPa}\qquad 0{,}25\cdot %s=%s\ \mathrm{kPa}$$' % (t(e5['sv1'], 1), t(e5['p1'], 2), t(e5['sv2'], 1), t(e5['p2'], 1)),
         r'$$u=\gamma_w\,h_w=10\cdot 3{,}80=%s\ \mathrm{kPa}$$' % t(e5['pw'], 1)],
    fa=mf(pres=dict(t=['?', '?'], w='?')), fd=mf(pres=PRV)))

M.append(paso('m4', 'Empujes',
    r'Cada ley se parte en triángulos y rectángulos: $E_1$, tierras sobre el agua; $E_2$ y $E_3$, tierras bajo el agua; $E_w$, agua. Todo, por metro de muro.',
    campos=[F('Et', r'E_1+E_2+E_3', 'kN/m', e5['Et'], 1,
              [(e5['E2'] + e5['E3'], 'Falta el triángulo de tierras que queda por encima del agua, $E_1$.'),
               (0.5 * e5['p2'] * H5, 'La ley de tierras no es un único triángulo: cambia de pendiente en el nivel del agua. Pártela en tres piezas.'),
               (e5['E1'] + e5['E2'], 'Falta el triángulo de tierras bajo el agua, $E_3$.')], nom='E_1+E_2+E_3'),
            F('Ew', 'E_w', 'kN/m', e5['Ew'], 1,
              [(e5['pw'] * hw, 'La ley del agua es un triángulo: falta el ½.'),
               (0.5 * 10 * 4.8 ** 2, 'El agua empieza a 1,00 m de la coronación: su altura es 3,80 m.'),
               (0.5 * 10 * 3.0 ** 2, 'El agua llega hasta la base de la zapata: 3,80 m.')])],
    pista=r'$$E_1=\tfrac{1}{2}\cdot %s\cdot 1{,}00\qquad E_2=%s\cdot 3{,}80\qquad E_3=\tfrac{1}{2}\,(%s-%s)\cdot 3{,}80\qquad E_w=\tfrac{1}{2}\cdot %s\cdot 3{,}80$$'
          % (t(e5['p1'], 2), t(e5['p1'], 2), t(e5['p2'], 1), t(e5['p1'], 2), t(e5['pw'], 1)),
    sol=[r'$$E_1=\tfrac{1}{2}\cdot %s\cdot 1{,}00=%s\qquad E_2=%s\cdot 3{,}80=%s$$' % (t(e5['p1'], 2), t(e5['E1'], 2), t(e5['p1'], 2), t(e5['E2'], 2)),
         r'$$E_3=\tfrac{1}{2}\,(%s-%s)\cdot 3{,}80=%s\qquad E_w=\tfrac{1}{2}\cdot %s\cdot 3{,}80=%s$$' % (t(e5['p2'], 1), t(e5['p1'], 2), t(e5['E3'], 2), t(e5['pw'], 1), t(e5['Ew'], 1)),
         r'$$\begin{aligned}E_1+E_2+E_3&=%s+%s+%s\\&=%s\ \mathrm{kN/m}\end{aligned}$$' % (t(e5['E1'], 2), t(e5['E2'], 2), t(e5['E3'], 2), t(e5['Et'], 1))],
    lect='El agua empuja %s de los %s kN/m: el %s %%.' % (n(e5['Ew'], 1), n(e5['T'], 1), n(100 * e5['Ew'] / e5['T'], 0)),
    fa=mf(pres=PRV, emp=dict(E1='{E|1}', E2='{E|2}', E3='{E|3}', Ew='{E|w}'), tot=['tierras: ?', 'agua: ?']),
    fd=mf(pres=PRV, emp=EMV, tot=['tierras: %s kN/m' % n(e5['Et'], 1), 'agua: %s kN/m' % n(e5['Ew'], 1)])))

M.append(paso('m5', 'Momento volcador',
    'Cada empuje actúa en el centro de gravedad de su pieza. Las alturas se miden desde la base de la zapata.',
    campos=[F('Md', r'M_{dst}', 'kN·m/m', e5['M'], 1,
              [(e5['T'] * H5 / 3, 'No todos los empujes actúan a un tercio de la altura total: cada pieza tiene su centro de gravedad.'),
               (e5['Mt'], 'Falta el momento del agua.'), (e5['Mw'], 'Falta el momento de las tierras.')])],
    pista='Alturas sobre la base: $E_1$, a 3,80 + 1,00/3 = %s m; $E_2$, a 3,80/2 = 1,90 m; $E_3$ y $E_w$, a 3,80/3 = %s m.' % (n(e5['y1'], 2), n(e5['y3'], 2)),
    sol=[r'$$\begin{aligned}M_{dst}&=%s\cdot %s+%s\cdot %s\\&\quad+%s\cdot %s+%s\cdot %s\\&=%s\ \mathrm{kN{\cdot}m/m}\end{aligned}$$'
         % (t(e5['E1'], 3), t(e5['y1'], 3), t(e5['E2'], 2), t(e5['y2'], 2), t(e5['E3'], 3), t(e5['y3'], 3), t(e5['Ew'], 1), t(e5['yw'], 3), t(e5['M'], 1))],
    lect='Más de la mitad del momento, %s de %s kN·m/m, es del agua.' % (n(e5['Mw'], 1), n(e5['M'], 1)),
    fa=mf(pres=PRV, emp=EMV, arms=True, Md='{M|dst} = ?'), fd=mf(pres=PRV, emp=EMV, arms=True, Md='{M|dst} = %s kN·m/m' % n(e5['M'], 1))))

M.append(paso('m6', 'Pesos y momento estabilizador',
    'Tres pesos por metro de muro: la zapata, el alzado y el relleno que descansa sobre el talón. Las distancias se miden a la arista exterior de la puntera, O.',
    campos=[F('N', 'N', 'kN/m', P5['N'], 1,
              [(P5['W1'] + P5['W2'], 'Falta el relleno que descansa sobre el talón: es el que más pesa.'),
               (P5['W1'] + P5['W2'] + 1.6 * 4.0 * 13, 'El relleno sobre el talón cuenta con su peso total, 23 kN/m³: el agua que tiene dentro también descansa sobre el talón.'),
               (P5['W1'] + P5['W2'] + 1.6 * 4.8 * 23, 'El relleno sobre el talón tiene la altura del alzado, 4,00 m.')]),
            F('Ms', r'M_{stb}', 'kN·m/m', P5['MN'], 1, [(P5['N'] * 1.5, 'Cada peso tiene su brazo: no están los tres en el centro de la base.')])],
    pista='Zapata: 3,00 · 0,80 · 25, a 1,50 m de O. Alzado: 0,40 · 4,00 · 25, a 1,20 m. Relleno sobre el talón: 1,60 · 4,00 · 23, a 2,20 m.',
    sol=[r'$$W_1=3{,}00\cdot 0{,}80\cdot 25=%s\qquad W_2=0{,}40\cdot 4{,}00\cdot 25=%s\qquad W_3=1{,}60\cdot 4{,}00\cdot 23=%s$$' % (t(P5['W1'], 1), t(P5['W2'], 1), t(P5['W3'], 1)),
         r'$$N=%s+%s+%s=%s\ \mathrm{kN/m}$$' % (t(P5['W1'], 1), t(P5['W2'], 1), t(P5['W3'], 1), t(P5['N'], 1)),
         r'$$\begin{aligned}M_{stb}&=%s\cdot 1{,}50+%s\cdot 1{,}20\\&\quad+%s\cdot 2{,}20\\&=%s\ \mathrm{kN{\cdot}m/m}\end{aligned}$$' % (t(P5['W1'], 1), t(P5['W2'], 1), t(P5['W3'], 1), t(P5['MN'], 1))],
    lect='El relleno sobre el talón pesa el %s %% del total: es el que sujeta al muro.' % n(100 * P5['W3'] / P5['N'], 0),
    fa=mf(pesos=dict(W1='{W|1}', W2='{W|2}', W3='{W|3}'), xs=True, tot=['{N} = ?', '{M|stb} = ?']),
    fd=mf(pesos=PSV, xs=True, tot=['{N} = %s kN/m' % n(P5['N'], 1), '{M|stb} = %s kN·m/m' % n(P5['MN'], 1)])))

M.append(paso('m7', 'Vuelco',
    'Como en la zapata: 1,8 veces el momento volcador no puede superar 0,9 veces el estabilizador. Los dos, respecto a O.',
    campos=[F('Mdd', r'1{,}8\,M_{dst}', 'kN·m/m', P5['Mdst'], 1,
              [(e5['M'], 'Falta el coeficiente 1,8 de las acciones desestabilizadoras.'), (0.9 * e5['M'], 'Los coeficientes están cambiados: 1,8 para lo que vuelca y 0,9 para lo que estabiliza.')], nom=r'1{,}8\,M_{dst}'),
            F('Msd', r'0{,}9\,M_{stb}', 'kN·m/m', P5['Mstb'], 1,
              [(P5['MN'], 'Falta el coeficiente 0,9 de las acciones estabilizadoras.'), (1.8 * P5['MN'], 'Los coeficientes están cambiados: 1,8 para lo que vuelca y 0,9 para lo que estabiliza.')], nom=r'0{,}9\,M_{stb}')],
    op=OP('¿Cumple el vuelco?', ('Sí', 1), ('No', 0, '%s es menor que %s: cumple.' % (n(P5['Mdst'], 1), n(P5['Mstb'], 1))), chip='Vuelco: cumple'),
    pista=r'$$1{,}8\,M_{dst}\ \leq\ 0{,}9\,M_{stb}$$',
    sol=[r'$$1{,}8\,M_{dst}=1{,}8\cdot %s=%s\ \mathrm{kN{\cdot}m/m}$$' % (t(e5['M'], 2), t(P5['Mdst'], 1)),
         r'$$0{,}9\,M_{stb}=0{,}9\cdot %s=%s\ \mathrm{kN{\cdot}m/m}$$' % (t(P5['MN'], 2), t(P5['Mstb'], 1)),
         '%s es menor que %s: cumple.' % (n(P5['Mdst'], 1), n(P5['Mstb'], 1))],
    lect='Cumple, al %s %%. Es lo mismo que pedir un coeficiente de seguridad de 2: aquí vale %s/%s = %s.' % (n(100 * P5['r_vuelco'], 0), n(P5['MN'], 2), n(e5['M'], 2), n(P5['cs'], 2)),
    fa=mf(pesos=PSV, emp=EMV, pres=PRV, piv=True), fd=mf(pesos=PSV, emp=EMV, pres=PRV, piv=True),
    xd=[dict(t='meter', nom='Vuelco del muro', val=P5['Mdst'], lim=P5['Mstb'], lv='%s kN·m/m' % n(P5['Mdst'], 1), ll='límite: %s kN·m/m' % n(P5['Mstb'], 1))]))

M.append(paso('m8', 'Presiones en la base',
    r'La resultante de pesos y empujes corta a la base a una distancia $x_R$ de O. Si cae en el tercio central ($e \le B/6 = 0{,}50$ m), toda la base comprime. Las presiones se calculan con las acciones sin mayorar.',
    campos=[F('xR', 'x_R', 'm', b5['xR'], 3,
              [(P5['xN'], 'Esa es la posición del peso solo. Falta restar el momento de los empujes.'),
               ((P5['Mstb'] - P5['Mdst']) / P5['N'], 'Las presiones se calculan con las acciones sin mayorar: sin el 1,8 ni el 0,9.')]),
            F('e', 'e', 'm', b5['e'], 3, [(1.5 - (P5['Mstb'] - P5['Mdst']) / P5['N'], 'Las presiones se calculan con las acciones sin mayorar: sin el 1,8 ni el 0,9.'),
                                          (b5['xR'], 'Esa es la distancia a O. La excentricidad se mide desde el centro de la base, que está a 1,50 m de O.')]),
            F('smax', r'\sigma_{max}', 'kPa', b5['smax'], 1,
              [(P5['N'] / 3.0, 'Esa es la presión media. Falta el término de la excentricidad.'),
               (b5['smin'], 'Esa es la presión en el talón. La máxima está en la puntera.'),
               (P5['N'] / 3.0 * (1 + b5['e'] / 3.0), 'Falta el 6: el término de la excentricidad es $6\\,e/B$.')])],
    pista=r'$$x_R=\dfrac{M_{stb}-M_{dst}}{N}\qquad e=\dfrac{B}{2}-x_R\qquad \sigma=\dfrac{N}{B}\left(1\pm\dfrac{6\,e}{B}\right)$$',
    sol=[r'$$x_R=\dfrac{%s-%s}{%s}=%s\ \mathrm{m}$$' % (t(P5['MN'], 2), t(e5['M'], 2), t(P5['N'], 1), t(b5['xR'], 3)),
         r'$$e=1{,}50-%s=%s\ \mathrm{m}\ \leq\ 0{,}50\ \mathrm{m}$$' % (t(b5['xR'], 3), t(b5['e'], 3)),
         r'$$\sigma_{max}=\dfrac{%s}{3{,}00}\left(1+\dfrac{6\cdot %s}{3{,}00}\right)=%s\ \mathrm{kPa}$$' % (t(P5['N'], 1), t(b5['e'], 3), t(b5['smax'], 1))],
    lect='%s kPa en la puntera: cumple los 200 kPa, al %s %%. En el talón quedan %s kPa. Sin la solera, en cambio, el muro deslizaría: el empuje es el %s %% de la carga vertical y haría falta un terreno con φ′ = %s°.'
         % (n(b5['smax'], 1), n(100 * b5['smax'] / P5['slim'], 0), n(b5['smin'], 1), n(P5['TN'], 0), n(1.5 * P5['delta_nec'], 0)),
    fa=mf(base=dict(s=[100, 40], real=False, l=['?', ''], xR=1.2, lx='{x|R} = ?')),
    fd=mf(base=dict(s=[b5['smax'], b5['smin']], real=True, l=['%s kPa' % n(b5['smax'], 1), '%s kPa' % n(b5['smin'], 1)], xR=b5['xR'], lx='{x|R} = %s m' % n(b5['xR'], 3))),
    xd=[dict(t='meter', nom='Presión en la puntera', val=b5['smax'], lim=P5['slim'], lv='%s kPa' % n(b5['smax'], 1), ll='límite: 200 kPa')]))

M.append(paso('m9', 'La sobrecarga límite',
    r'Una sobrecarga $q$ sobre el relleno añade un empuje uniforme, $K\,q$, en toda la altura: $E_q = K\,q\,H$, aplicado a media altura. Su peso sobre el talón no se cuenta, porque es una acción variable favorable. ¿Con qué $q$ se agota la comprobación de vuelco?',
    campos=[F('q', 'q', 'kPa', P5['q_db'], 1,
              [(P5['q_eq'], 'Con ese valor el momento volcador iguala al estabilizador, sin coeficientes: es cuando el muro vuelca de verdad. La comprobación del DB SE-C se agota antes, con el 1,8 y el 0,9.'),
               ((P5['Mstb'] / 1.8 - e5['M']) / (0.25 * H5 * H5 / 3), 'El empuje de la sobrecarga es uniforme: actúa a media altura, 2,40 m, y no a un tercio.'),
               ((P5['Mstb'] / 1.8 - e5['M']) / (Ka * H5 * H5 / 2), KA_MSG)])],
    pista=r'$$1{,}8\left(M_{dst}+K\,q\,H\cdot\dfrac{H}{2}\right)\leq 0{,}9\,M_{stb}$$',
    sol=[r'$$K\,H\cdot\dfrac{H}{2}=0{,}25\cdot 4{,}80\cdot 2{,}40=%s\ \mathrm{m^2}$$' % t(P5['kq'], 2),
         r'$$q\leq\dfrac{%s/1{,}8-%s}{%s}=%s\ \mathrm{kPa}$$' % (t(P5['Mstb'], 2), t(e5['M'], 2), t(P5['kq'], 2), t(P5['q_db'], 1))],
    lect='Antes, con %s kPa, la resultante ya sale del tercio central. Con %s kPa la presión en la puntera llega a 200 kPa. Y el muro perdería el equilibrio de verdad con %s kPa.' % (n(P5['q_nuc'], 1), n(P5['q_sig'], 1), n(P5['q_eq'], 1)),
    fa=mf(q='{q} = ?'), fd=mf(q='{q} = %s kPa' % n(P5['q_db'], 1))))

MUR = dict(id='muro', tipo='Muro', titulo='Un muro con agua en el trasdós', lema='¿Vuelca? ¿Cuánto aprieta en la base?',
    enun=['Muro de contención de un relleno de escorias. Alzado de 4,00 m de altura y 0,40 m de espesor, sobre una zapata de 3,00 × 0,80 m: puntera de 1,00 m y talón de 1,60 m.',
          'Relleno: γ = 23 kN/m³ y φ′ = 45°. Sus 3,00 m inferiores están saturados.',
          'La solera, a la cota superior de la zapata, impide el deslizamiento. Presión máxima en la base: 200 kPa.',
          'Hormigón: 25 kN/m³. Agua: 10 kN/m³.'],
    nota='Los empujes se calculan hasta la base de la zapata: 4,80 m, con el agua hasta la base. No se cuenta subpresión bajo la zapata.',
    pide='Empujes de tierras y de agua, vuelco, presiones en la base y la sobrecarga con la que se agota el vuelco.',
    fig=mf(dims=True),
    pasos=M,
    fin=dict(titulo='El muro vale. El agua y la solera lo deciden todo',
             filas=[['Empuje', '%s kN/m: %s de tierras y %s de agua' % (n(e5['T'], 1), n(e5['Et'], 1), n(e5['Ew'], 1))],
                    ['Vuelco', '%s frente a %s kN·m/m: al %s %%' % (n(P5['Mdst'], 1), n(P5['Mstb'], 1), n(100 * P5['r_vuelco'], 0))],
                    ['Presión en la puntera', '%s kPa: el %s %% del límite' % (n(b5['smax'], 1), n(100 * b5['smax'] / P5['slim'], 0))],
                    ['Sobrecarga admisible', '%s kPa, por vuelco' % n(P5['q_db'], 1)]],
             idea='El agua da %s de los %s kN/m de empuje: drenar el trasdós es parte del muro.' % (n(e5['Ew'], 1), n(e5['T'], 1)),
             fig=mf(pres=PRV, emp=EMV, pesos=PSV, base=dict(s=[b5['smax'], b5['smin']], real=True, l=['%s kPa' % n(b5['smax'], 1), '%s kPa' % n(b5['smin'], 1)], xR=b5['xR'], lx=None))))

import content_z2, content_pa
ARM = content_z2.ejercicio(n, t, F, OP, paso)
ANA = content_pa.ejercicio(n, t, F, OP, paso)
for _e in (ZAP, ARM, PIL, ANA, MUR): _e['grupo'] = 'cim'
import content_h
HORM = content_h.ejercicios(n, t, F, OP, paso)
import content_s
SEN = content_s.ejercicios(n, t, F, OP, paso)
GRUPOS = [dict(id='sen', titulo='Para empezar: tres ejercicios sencillos', pano='panoramaS', rot=['Zapata', 'Pilote', 'Muro'], pids=['zsen', 'psen', 'msen'],
               texto='Una idea en cada uno y cuatro pasos: las presiones bajo una zapata, la longitud de un pilote y la estabilidad de un muro. Datos redondos, para coger soltura antes de los ejercicios largos.'),
          dict(id='cim', titulo='Dos zapatas, un pilote y un muro', pano='panorama', rot=['Zapata', 'Pilote', 'Muro'], pids=['zapata', 'pilote', 'muro'],
               texto='Tú haces las cuentas, paso a paso. La página te dice si vas bien y, si no, qué suele fallar. Cada elemento se hormigona a medida que lo resuelves.'),
          dict(id='horm', titulo='Tres secciones de hormigón armado', pano='panoramaH', rot=['Dimensionar', 'Armadura de compresión', 'Comprobar'],
               texto='Las mismas cuentas de la clase de hormigón, ahora por tu cuenta: armar una sección, añadir armadura de compresión y comprobar una viga que ya está armada. HA-30 y B 500 S en las tres.')]
DOC = dict(titulo='Cimentaciones, muros y hormigón', sub='Práctica guiada', curso='Estructuras y Construcciones Industriales, 4.º de GITI. Universidad de Alcalá, curso 2026/27.',
           grupos=GRUPOS, ejercicios=SEN + [ZAP, ARM, PIL, ANA, MUR] + HORM)
if __name__ == '__main__':
    json.dump(DOC, open(os.path.join(HERE, 'content.json'), 'w'), ensure_ascii=False, indent=1)
    for ex in DOC['ejercicios']:
        nc = sum(len(p['campos']) for p in ex['pasos']); no = sum(1 for p in ex['pasos'] if p['op']); ne = sum(len(c['errs']) for p in ex['pasos'] for c in p['campos'])
        print('%-12s %d pasos, %d casillas, %d preguntas, %d errores típicos' % (ex['id'], len(ex['pasos']), nc, no, ne))
        for p in ex['pasos']:
            print('   ', p['id'], ' | '.join('%s=%s%s (±%s)' % (c['id'], n(c['v'], c['d']), (' ' + c['u']) if c['u'] else '', n(c['tol'], 3)) for c in p['campos']))
