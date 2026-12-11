# -*- coding: utf-8 -*-
"""Guion del simulacro de examen (10/12/2026): una zapata (dimensionar y armar), un pilote (comprobar el propuesto por el SPT y por el
método analítico) y un muro en ménsula con sobrecarga (estabilidad, presiones y armado del alzado). Siete pasos cada uno.
Los números salen de res_sim.json (calc_sim.py); la auditoría por otro camino es audit_sim.py. Salida: content.json (fórmulas en TeX).
Las funciones n, t, F, OP y paso son las de fuentes/web/content.py, sin cambios."""
import json, math, os
from decimal import Decimal, ROUND_HALF_UP
HERE = os.path.dirname(os.path.abspath(__file__))
RS = json.load(open(os.path.join(HERE, 'res_sim.json')))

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

fyd = 500 / 1.15
C_P, C_F1, C_F2 = '#C55A11', '#2f6fb5', '#7a4fb3'
EJ = []

# =====================================================================================================================
# 1 · ZAPATA: dimensionar y armar
# =====================================================================================================================
Z = RS['Z']; T1, T2 = Z['t1'], Z['t2']
N, Mo, qadm, ap = Z['N'], Z['M'], Z['qadm'], Z['ap']
a1, h1, a, h = T1['a'], T1['h'], T2['a'], T2['h']
LB, g = Z['LB'], Z['g']; sB, sBn, smn = Z['sB'], Z['sBn'], Z['smaxn']; R1, R2, MB = Z['R1'], Z['R2'], Z['MB']
d, zi, gE = Z['d'], Z['zi'], Z['gE']; A20 = math.pi * 100
assert (N, Mo, qadm, ap, a1, h1, a, h) == (1100.0, 300.0, 250.0, 0.4, 2.4, 0.5, 2.8, 0.6) and abs(LB - 1.26) < 1e-12 and abs(g - 15) < 1e-12 and abs(d - 0.55) < 1e-12
assert abs(Z['x1'] - 0.63) < 1e-12 and abs(Z['x2'] - 0.84) < 1e-12 and abs(zi - 0.495) < 1e-12 and Z['nb'] == 11 and Z['nb2'] == 8 and abs(Z['ffl'] - 2.9) < 1e-12 and Z['zmin'] == 480

def zf(**k):
    o = dict(t='zap'); o.update(k); return o
def im(src, alt, cap=None):
    return dict(t='img', src=src, alt=alt, cap=cap)
G1 = dict(a=2.4, h=0.5, ap=0.4, kp=0.2, la='2,40 m', lh='0,50 m')
G2 = dict(a=2.8, h=0.6, ap=0.4, kp=0.27, la='2,80 m', lh='0,60 m')
GQ = dict(a=2.8, h=0.6, ap=0.4, kp=0.27, la='{a} = ?', lh='{h} = ?')
NL, ML = '{N} = 1100 kN', '{M} = 300 kN·m'
AX = 'Has usado solo el axil del pilar. Al terreno le llega la carga total, con el peso de la zapata.'
MINF = im('p2_min', 'Una sección justo antes de fisurarse, con la tracción en el hormigón, y recién fisurada, con la tracción en el acero.',
          'El acero mínimo es el que aguanta el momento que fisura la sección.')
S = []

# ------------------------------------------------------------------------------------------------ 1 · primer tanteo
S.append(paso('z1', 'Primer tanteo: 2,40 × 2,40 × 0,50 m',
    r'Sin peso propio ni momento, el lado no podría bajar de ${\sqrt{N/q_{adm}} = \sqrt{1100/250} = 2{,}10}$ m. Con el momento hará falta más: prueba con 2,40 m. '
    r'El canto es la mitad del vuelo: ${(2{,}40 - 0{,}40)/4 = 0{,}50}$ m. Cuenta el peso propio y calcula la presión en el borde más cargado.',
    campos=[F('W', 'W', 'kN', T1['W'], 1, [(a1 * a1 * h1, 'Eso es el volumen de la zapata, en m³. Falta multiplicar por el peso específico del hormigón, 25 kN/m³.'),
                                           (a1 * a1 * 25, 'Falta el canto: el volumen es $a^2\\,h$.')]),
            F('V', 'V', 'kN', T1['V'], 1, [(N, 'Eso es solo el axil del pilar. Falta sumar el peso de la zapata.'),
                                           (T1['W'], 'Eso es solo el peso de la zapata. Falta sumar el axil del pilar.')]),
            F('smax', r'\sigma_{max}', 'kPa', T1['smax'], 1,
              [(N / a1 ** 2 + T1['dM'], AX),
               (T1['smed'], 'Esa es la presión media. Falta el efecto del momento.'),
               (T1['smed'] + Mo / a1 ** 3, 'Falta el 6 en el término del momento.'),
               (T1['smin'], 'Ese es el borde menos cargado. El máximo lleva el signo más.')])],
    op=OP('¿Cumple los 250 kPa admisibles?', ('Sí', 0, '%s kPa supera los 250 kPa admisibles: no cumple.' % n(T1['smax'], 1)), ('No', 1), chip='No cumple los 250 kPa'),
    pista=r'$$W=a^2\,h\,\gamma_h\qquad V=N+W\qquad \sigma_{max}=\dfrac{V}{a^2}+\dfrac{6\,M}{a^3}$$ En una zapata cuadrada, $b = a$: el área es $a^2$ y el módulo resistente, $a^3/6$.',
    sol=[r'$$W=2{,}40\cdot 2{,}40\cdot 0{,}50\cdot 25=%s\ \mathrm{kN}$$' % t(T1['W'], 1),
         r'$$V=1100+%s=%s\ \mathrm{kN}$$' % (t(T1['W'], 1), t(T1['V'], 1)),
         r'$$\dfrac{V}{a^2}=\dfrac{%s}{2{,}40^2}=%s\ \mathrm{kPa}\qquad \dfrac{6\,M}{a^3}=\dfrac{6\cdot 300}{2{,}40^3}=%s\ \mathrm{kPa}$$' % (t(T1['V'], 1), t(T1['smed'], 2), t(T1['dM'], 2)),
         r'$$\sigma_{max}=%s+%s=%s\ \mathrm{kPa}\ >\ 250\ \mathrm{kPa}$$' % (t(T1['smed'], 2), t(T1['dM'], 2), t(T1['smax'], 1))],
    lect='Se pasa un %s %%. Hace falta más base: al crecer el lado, el término del momento baja con el cubo.' % n(100 * T1['smax'] / qadm - 100, 0),
    fa=zf(g=G1, N=NL, M=ML, R=dict(e=T1['e'], lab='{V} = ?'), pres=dict(k='trap', s1=90, s2=300, x=a1, real=False, l2='{σ|max} = ?'), dims=True),
    fd=zf(g=G1, N=NL, M=ML, R=dict(e=T1['e'], lab='{V} = %s kN' % n(T1['V'], 0)),
          pres=dict(k='trap', s1=T1['smin'], s2=T1['smax'], x=a1, real=True, l1='%s kPa' % n(T1['smin'], 1), l2='%s kPa' % n(T1['smax'], 1)), dims=True),
    xd=[dict(t='meter', nom='Presión máxima frente a la admisible', val=T1['smax'], lim=qadm, lv='%s kPa' % n(T1['smax'], 1), ll='admisible: 250 kPa')]))

# ------------------------------------------------------------------------------------------------ 2 · segundo tanteo
S.append(paso('z2', 'Segundo tanteo: 2,80 × 2,80 × 0,60 m',
    r'Con 2,80 m de lado, el vuelo es 1,20 m y el canto, 0,60 m. Antes de mirar la presión, comprueba que no hay despegue: la resultante tiene que caer dentro del núcleo central, ${e \leq a/6}$.',
    campos=[F('W', 'W', 'kN', T2['W'], 1, [(a * a * h, 'Eso es el volumen de la zapata, en m³. Falta multiplicar por el peso específico del hormigón, 25 kN/m³.'),
                                           (a * a * 25, 'Falta el canto: el volumen es $a^2\\,h$.'),
                                           (T1['W'], 'Ese es el peso del primer tanteo. Ahora la zapata mide 2,80 × 2,80 × 0,60 m.')]),
            F('V', 'V', 'kN', T2['V'], 1, [(N, 'Eso es solo el axil del pilar. Falta sumar el peso de la zapata.'),
                                           (T1['V'], 'Esa es la carga del primer tanteo. Ahora la zapata pesa %s kN.' % n(T2['W'], 1))]),
            F('e', 'e', 'm', T2['e'], 3, [(Mo / N, 'Has dividido por el axil del pilar. La excentricidad se mide con la carga total en la base, $V$.'),
                                          (T1['e'], 'Esa es la excentricidad del primer tanteo. Con más peso, la resultante se acerca al centro.')]),
            F('a6', 'a/6', 'm', T2['a6'], 3, [(a / 4, 'Eso es $a/4$, el límite de vuelco. El del núcleo central es $a/6$.'),
                                              (a1 / 6, 'Ese es el del primer tanteo. Ahora $a = 2{,}80$ m.')])],
    op=OP('¿Queda toda la base comprimida, sin despegue?', ('Sí', 1), ('No', 0, '%s m es menos que %s m: la resultante cae dentro del núcleo central y no hay despegue.' % (n(T2['e'], 3), n(T2['a6'], 3))),
          chip='Sin despegue'),
    pista=r'$$W=a^2\,h\,\gamma_h\qquad V=N+W\qquad e=\dfrac{M}{V}\leq\dfrac{a}{6}$$',
    sol=[r'$$W=2{,}80\cdot 2{,}80\cdot 0{,}60\cdot 25=%s\ \mathrm{kN}$$' % t(T2['W'], 1),
         r'$$V=1100+%s=%s\ \mathrm{kN}$$' % (t(T2['W'], 1), t(T2['V'], 1)),
         r'$$e=\dfrac{300}{%s}=%s\ \mathrm{m}\ \leq\ \dfrac{2{,}80}{6}=%s\ \mathrm{m}$$' % (t(T2['V'], 1), t(T2['e'], 3), t(T2['a6'], 3))],
    lect='La resultante se queda a media distancia del borde del núcleo central: toda la base comprime y la ley de presiones es un trapecio.',
    fa=zf(g=G2, N=NL, M=ML, core=True, R=dict(e=T2['e'], lab='{V} = ?', dim='{e} = ?'), dims=True),
    fd=zf(g=G2, N=NL, M=ML, core=True, R=dict(e=T2['e'], lab='{V} = %s kN' % n(T2['V'], 0), dim='{e} = %s m' % n(T2['e'], 3)), dims=True)))

# ------------------------------------------------------------------------------------------------ 3 · presiones
PR2 = dict(k='trap', s1=T2['smin'], s2=T2['smax'], x=a, real=True, l1='%s kPa' % n(T2['smin'], 1), l2='%s kPa' % n(T2['smax'], 1))
S.append(paso('z3', 'Presiones sobre el terreno',
    'Con toda la base comprimida, la presión varía en línea recta entre los dos bordes. Calcula las dos y compara la mayor con la admisible.',
    campos=[F('smax', r'\sigma_{max}', 'kPa', T2['smax'], 1,
              [(N / a ** 2 + T2['dM'], AX),
               (T2['smed'], 'Esa es la presión media. Falta el efecto del momento.'),
               (T2['smed'] + Mo / a ** 3, 'Falta el 6 en el término del momento.'),
               (T2['smin'], 'Ese es el borde menos cargado. El máximo lleva el signo más.')]),
            F('smin', r'\sigma_{min}', 'kPa', T2['smin'], 1,
              [(N / a ** 2 - T2['dM'], AX),
               (T2['smed'] - Mo / a ** 3, 'Falta el 6 en el término del momento.'),
               (T2['smax'], 'Ese es el borde más cargado. El mínimo lleva el signo menos.')])],
    op=OP('¿Cumple los 250 kPa admisibles?', ('Sí', 1), ('No', 0, '%s kPa queda por debajo de 250 kPa: cumple.' % n(T2['smax'], 1)), chip='Cumple los 250 kPa'),
    pista=r'$$\sigma_{max,min}=\dfrac{V}{a^2}\pm\dfrac{6\,M}{a^3}$$',
    sol=[r'$$\dfrac{V}{a^2}=\dfrac{%s}{2{,}80^2}=%s\ \mathrm{kPa}\qquad \dfrac{6\,M}{a^3}=\dfrac{6\cdot 300}{2{,}80^3}=%s\ \mathrm{kPa}$$' % (t(T2['V'], 1), t(T2['smed'], 2), t(T2['dM'], 2)),
         r'$$\sigma=%s\pm %s=%s\ \mathrm{y}\ %s\ \mathrm{kPa}$$' % (t(T2['smed'], 2), t(T2['dM'], 2), t(T2['smax'], 1), t(T2['smin'], 1)),
         r'$$%s\ \mathrm{kPa}\ \leq\ 250\ \mathrm{kPa}$$' % t(T2['smax'], 1)],
    lect='El terreno trabaja al %s %%. La zapata queda dimensionada: 2,80 × 2,80 × 0,60 m. Falta armarla.' % n(100 * T2['smax'] / qadm, 0),
    fa=zf(g=G2, N=NL, M=ML, R=dict(e=T2['e'], lab='{V} = %s kN' % n(T2['V'], 0)), pres=dict(k='trap', s1=70, s2=220, x=a, real=False, l1='?', l2='?')),
    fd=zf(g=G2, N=NL, M=ML, R=dict(e=T2['e'], lab='{V} = %s kN' % n(T2['V'], 0)), pres=PR2),
    xd=[dict(t='meter', nom='Presión máxima frente a la admisible', val=T2['smax'], lim=qadm, lv='%s kPa' % n(T2['smax'], 1), ll='admisible: 250 kPa')]))

# ------------------------------------------------------------------------------------------------ 4 · presiones netas en B
NETA = zf(g=G2, N=NL, M=ML, note='presiones netas', B=dict(x=Z['xB'], lab='%s kPa' % n(sBn, 1)),
          pres=dict(k='trap', s1=Z['sminn'], s2=smn, x=a, real=True, l1='%s kPa' % n(Z['sminn'], 1), l2='%s kPa' % n(smn, 1)))
dS = T2['smax'] - T2['smin']
S.append(paso('z4', 'Presiones netas en la sección B',
    r'Para armar no cuenta el peso propio de la zapata: baja directo al terreno y no la flecta. Se resta su presión, ${25\cdot 0{,}60 = 15}$ kPa, y quedan las presiones netas. '
    r'La sección de cálculo, B, está ${0{,}15\cdot 0{,}40 = 0{,}06}$ m por dentro de la cara del pilar: a ${L = 1{,}20 + 0{,}06 = 1{,}26}$ m del borde más cargado.',
    campos=[F('sB', r'\sigma_B', 'kPa', sB, 1,
              [(T2['smax'] - dS * 1.20 / a, 'Has cortado por la cara del pilar. B está 0,06 m más adentro: $L = 1{,}26$ m.'),
               (T2['smed'], 'Has cortado por el eje del pilar. B está a 0,14 m del eje, hacia el borde más cargado: $L = 1{,}26$ m.'),
               (T2['smin'] + dS * LB / a, 'Has medido $L$ desde el borde menos cargado. B está a 1,26 m del borde de la presión máxima.')]),
            F('sBn', r'\sigma_{B,\mathrm{neta}}', 'kPa', sBn, 1,
              [(sB, 'Esa es la presión total en B. Falta restar el peso propio, 15 kPa.'),
               (sB - 25, 'El peso propio por metro cuadrado es $25\\cdot 0{,}60 = 15$ kPa, no 25.')]),
            F('smn', r'\sigma_{max,\mathrm{neta}}', 'kPa', smn, 1,
              [(T2['smax'], 'Esa es la presión total en el borde. Falta restar el peso propio, 15 kPa.'),
               (T2['smax'] - 25, 'El peso propio por metro cuadrado es $25\\cdot 0{,}60 = 15$ kPa, no 25.')])],
    pista=r'$$\sigma_B=\sigma_{max}-(\sigma_{max}-\sigma_{min})\,\dfrac{L}{a}\qquad \sigma_{\mathrm{neta}}=\sigma-\gamma_h\,h$$ La presión total en B se saca interpolando entre los dos bordes.',
    sol=[r'$$\begin{aligned}\sigma_B&=%s-(%s-%s)\cdot\dfrac{1{,}26}{2{,}80}\\&=%s\ \mathrm{kPa}\end{aligned}$$' % (t(T2['smax'], 2), t(T2['smax'], 2), t(T2['smin'], 2), t(sB, 1)),
         r'$$\sigma_{B,\mathrm{neta}}=%s-15=%s\ \mathrm{kPa}$$' % (t(sB, 2), t(sBn, 1)),
         r'$$\sigma_{max,\mathrm{neta}}=%s-15=%s\ \mathrm{kPa}$$' % (t(T2['smax'], 2), t(smn, 1))],
    lect='Restar el peso propio en todos los puntos es lo mismo que calcular las presiones solo con el axil del pilar: de media, 1100/(2,80 · 2,80) = %s kPa en lugar de %s.'
         % (n(N / (a * a), 1), n(T2['smed'], 1)),
    fa=zf(g=G2, N=NL, M=ML, B=dict(x=Z['xB'], lab='{σ|B} = ?'), pres=PR2),
    fd=NETA))

# ------------------------------------------------------------------------------------------------ 5 · momento respecto a B
S.append(paso('z5', 'Momento respecto a B, pieza a pieza',
    r'Entre B y el borde, el trapecio de presiones netas se parte en un rectángulo, de altura $\sigma_{B,\mathrm{neta}}$, y un triángulo con lo que falta hasta $\sigma_{max,\mathrm{neta}}$. '
    r'Cada pieza empuja la zapata hacia arriba con su resultante, y cada resultante tiene su brazo respecto a B. La zapata mide 2,80 m en la otra dirección.',
    campos=[F('R1', 'R_1', 'kN', R1, 1, [(sBn * LB, 'Falta el ancho de la zapata: la pieza mide 2,80 m en la otra dirección.'),
                                         (sB * a * LB, 'Has usado la presión total en B. Para armar van las presiones netas.')]),
            F('R2', 'R_2', 'kN', R2, 1, [((smn - sBn) * a * LB, 'Falta el ½: esa pieza es un triángulo.'),
                                         (0.5 * (smn - Z['sminn']) * a * LB, 'El triángulo va de la presión neta en B a la del borde más cargado, no desde el otro borde.')]),
            F('MB', 'M_B', 'kN·m', MB, 1, [((R1 + R2) * LB / 2, 'La resultante del triángulo no está a $L/2$ de B, sino a $2L/3$.'),
                                           (R1 * LB / 2 + R2 * LB / 3, 'El triángulo tiene su presión mayor en el borde: su resultante queda a $2L/3$ de B, no a $L/3$.'),
                                           (sB * a * LB * LB / 2 + R2 * 2 * LB / 3, 'Has usado la presión total en B. Para armar van las presiones netas.')])],
    pista=r'$$R_1=\sigma_{B,\mathrm{neta}}\,a\,L\qquad R_2=\tfrac{1}{2}\,(\sigma_{max,\mathrm{neta}}-\sigma_{B,\mathrm{neta}})\,a\,L\qquad M_B=R_1\,\dfrac{L}{2}+R_2\,\dfrac{2\,L}{3}$$',
    sol=[r'$$R_1=%s\cdot 2{,}80\cdot 1{,}26=%s\ \mathrm{kN}$$' % (t(sBn, 2), t(R1, 1)),
         r'$$R_2=\tfrac{1}{2}\cdot(%s-%s)\cdot 2{,}80\cdot 1{,}26=%s\ \mathrm{kN}$$' % (t(smn, 2), t(sBn, 2), t(R2, 1)),
         r'$$\begin{aligned}M_B&=%s\cdot 0{,}63+%s\cdot 0{,}84\\&=%s\ \mathrm{kN{\cdot}m}\end{aligned}$$' % (t(R1, 2), t(R2, 2), t(MB, 1))],
    lect='La reacción neta sobre el vuelo es %s kN y actúa a %s m de B. Este momento está sin mayorar.' % (n(R1 + R2, 1), n(MB / (R1 + R2), 3)),
    fa=NETA,
    fd=zf(g=G2, N=NL, M=ML, note='presiones netas', B=dict(x=Z['xB'], lab='{M|B} = %s kN·m' % n(MB, 1)),
          pres=dict(k='trap', s1=Z['sminn'], s2=smn, x=a, real=True, l1='%s kPa' % n(Z['sminn'], 1), l2='%s kPa' % n(smn, 1)))))

# ------------------------------------------------------------------------------------------------ 6 · tracción y armadura de cálculo
S.append(paso('z6', 'Tracción y armadura de cálculo',
    r'El momento se mayora con ${\gamma_E = 1{,}6}$ y se reparte entre la compresión del hormigón y la tracción de la armadura, separadas el brazo ${z_i = 0{,}9\,d}$. '
    r'Con 50 mm de recubrimiento mecánico, ${d = 0{,}60 - 0{,}05 = 0{,}55}$ m. Acero B 500 S: ${f_{yd} = 500/1{,}15 = 434{,}78}$ N/mm².',
    campos=[F('Fs', 'F_s', 'kN', Z['Fs'], 1, [(MB / zi, 'Falta mayorar el momento: $\\gamma_E = 1{,}6$.'),
                                              (gE * MB / d, 'El brazo interno es $z_i = 0{,}9\\,d$, no $d$.'),
                                              (gE * MB / (0.9 * h), 'El canto útil es $d = 0{,}55$ m, no el canto total.')]),
            F('As', 'A_s', 'mm²', Z['As'], 0, [(Z['Fs'] * 1e3 / 500, 'Has dividido por $f_{yk}$. La armadura trabaja a $f_{yd} = 434{,}78$ N/mm².'),
                                               (MB / zi * 1e3 / fyd, 'Falta mayorar el momento: $\\gamma_E = 1{,}6$.')])],
    pista=r'$$F_s=\dfrac{\gamma_E\,M_B}{z_i}\qquad z_i=0{,}9\,d\qquad A_s=\dfrac{F_s}{f_{yd}}$$ Pasa la fuerza a newtons para obtener milímetros cuadrados.',
    sol=[r'$$F_s=\dfrac{1{,}6\cdot %s}{0{,}9\cdot 0{,}55}=%s\ \mathrm{kN}$$' % (t(MB, 2), t(Z['Fs'], 1)),
         r'$$A_s=\dfrac{%s\cdot 10^3}{434{,}78}=%s\ \mathrm{mm^2}$$' % (t(Z['Fs'], 1), t(Z['As'], 0))],
    lect='Son %s mm² repartidos en los 2,80 m de ancho. Falta comprobar la cuantía mínima y elegir las barras.' % n(Z['As'], 0),
    fa=zf(g=G2, N=NL, M=ML, note='presiones netas', B=dict(x=Z['xB'], lab='{M|B} = %s kN·m' % n(MB, 1)),
          pres=dict(k='trap', s1=Z['sminn'], s2=smn, x=a, real=True, l1='%s kPa' % n(Z['sminn'], 1), l2='%s kPa' % n(smn, 1))),
    fd=zf(g=G2, N=NL, M=ML, note='{A|s} = %s mm²' % n(Z['As'], 0), B=dict(x=Z['xB'], lab='{M|B} = %s kN·m' % n(MB, 1)),
          pres=dict(k='trap', s1=Z['sminn'], s2=smn, x=a, real=True, l1='%s kPa' % n(Z['sminn'], 1), l2='%s kPa' % n(smn, 1)))))

# ------------------------------------------------------------------------------------------------ 7 · armadura mínima y barras
Wl = Z['Wsec'] / 1e6
S.append(paso('z7', 'Armadura mínima y elección de barras',
    r'Aunque el cálculo pida menos, hay que poner el acero que aguanta el momento que fisura la sección: ${A_{s,min} = W\,f_{ctm,fl}/(z\,f_{yd})}$, con ${z = 0{,}8\cdot 600 = 480}$ mm. '
    r'Las barras cruzan una sección de 2800 × 600 mm. Con ese canto, ${f_{ctm,fl} = f_{ctm} = 2{,}9}$ N/mm² en un HA-30.',
    campos=[F('Wm', 'W', '·10⁶ mm³', Wl, 1, [(2800 * 600 ** 2 / 12 / 1e6, 'El módulo resistente de un rectángulo es $b\\,h^2/6$, no entre 12.'),
                                             (600 * 2800 ** 2 / 6 / 1e6, 'Has cambiado $b$ y $h$: el canto, 600 mm, es el que va al cuadrado.')]),
            F('Asmin', 'A_{s,min}', 'mm²', Z['Asmin'], 0, [(Z['Wsec'] * Z['ffl'] / (600 * fyd), 'El brazo es $z = 0{,}8\\,h = 480$ mm, no el canto entero.'),
                                                           (Z['Wsec'] * Z['ffl'] / (Z['zmin'] * 500), 'Has dividido por $f_{yk}$. Va $f_{yd} = 434{,}78$ N/mm².')])],
    op=OP('¿Cuántas barras Ø 20 hacen falta en esa dirección? Cada una tiene 314 mm².',
          ('8 Ø 20', 0, 'Con 8 Ø 20 (%s mm²) se cubre la mínima, %s mm², pero no el cálculo: %s mm².' % (n(8 * A20, 0), n(Z['Asmin'], 0), n(Z['As'], 0))),
          ('10 Ø 20', 0, '10 Ø 20 son %s mm²: no llegan a los %s mm² de cálculo.' % (n(10 * A20, 0), n(Z['As'], 0))),
          ('11 Ø 20', 1), chip='11 Ø 20'),
    pista=r'$$W=\dfrac{b\,h^2}{6}\qquad A_{s,min}=\dfrac{W\,f_{ctm,fl}}{z\,f_{yd}}$$ $W$ es el módulo resistente de la sección sin fisurar, con $b = 2800$ mm y $h = 600$ mm. Se arma con el mayor de los dos valores: el de cálculo y el mínimo.',
    sol=[r'$$W=\dfrac{2800\cdot 600^2}{6}=%s\cdot 10^6\ \mathrm{mm^3}$$' % t(Wl, 1),
         r'$$A_{s,min}=\dfrac{%s\cdot 10^6\cdot 2{,}9}{480\cdot 434{,}78}=%s\ \mathrm{mm^2}$$' % (t(Wl, 1), t(Z['Asmin'], 0)),
         'El cálculo pide %s mm², más que la mínima: manda el cálculo. Con Ø 20 hacen falta 11 barras, que suman %s mm².' % (n(Z['As'], 0), n(Z['Asd'], 0))],
    lect='Aquí manda el cálculo: el momento mayorado, %s kN·m, supera al que fisura la sección, %s kN·m. Las 11 barras quedan a %s mm. '
         'En la otra dirección no hay momento: la presión neta es uniforme, %s kPa, el cálculo pide %s mm² y bastan %s Ø 20.'
         % (n(gE * MB, 0), n(Z['Mfis'], 0), n(Z['sep'], 0), n(Z['p2'], 1), n(Z['As2'], 0), Z['nb2']),
    fa=MINF, fd=MINF))

EJ.append(dict(id='zsim', tipo='Zapata', titulo='Problema 1 · Dimensionar y armar una zapata', lema='4 puntos · 30 minutos', pts=4,
    enun=['Una zapata cuadrada de hormigón HA-30 recibe de un pilar de 0,40 × 0,40 m un axil de 1100 kN y un momento de 300 kN·m, sin mayorar.',
          'Presión admisible del terreno: 250 kPa (0,25 MPa). No se permiten despegues.',
          'El canto de la zapata es la mitad del vuelo. Hormigón: 25 kN/m³.',
          r'Para armar: acero B 500 S, $\gamma_E = 1{,}6$ sobre los efectos, 50 mm de recubrimiento mecánico y barras Ø 20.'],
    nota='El momento ya está en la base de la zapata y actúa en una sola dirección. Los lados se tantean de 40 en 40 cm, para que el canto salga en múltiplos de 10 cm.',
    pide='Dimensiones de la zapata (lado y canto), contando su peso propio, y armadura en la dirección del momento.',
    fig=zf(g=GQ, N=NL, M=ML, dims=True),
    pasos=S,
    fin=dict(titulo='Zapata de 2,80 × 2,80 × 0,60 m con 11 Ø 20 en la dirección del momento',
             filas=[['Primer tanteo', '2,40 m: %s kPa, un %s %% por encima de la admisible' % (n(T1['smax'], 1), n(100 * T1['smax'] / qadm - 100, 0))],
                    ['Zapata adoptada', '2,80 × 2,80 × 0,60 m: sin despegue (e = %s m ≤ %s m) y %s kPa, el %s %% de la admisible' % (n(T2['e'], 3), n(T2['a6'], 3), n(T2['smax'], 1), n(100 * T2['smax'] / qadm, 0))],
                    ['Momento en B', '%s kN·m sin mayorar, con las presiones netas' % n(MB, 1)],
                    ['Dirección del momento', '%s mm² de cálculo y %s mm² de mínima: 11 Ø 20 a %s mm' % (n(Z['As'], 0), n(Z['Asmin'], 0), n(Z['sep'], 0))],
                    ['Dirección perpendicular', '%s mm² de cálculo: %s Ø 20. Al ser cuadrada, se suele armar igual en las dos direcciones' % (n(Z['As2'], 0), Z['nb2'])]],
             idea='El peso propio cuenta para el terreno y se descuenta para armar. En el examen: tantea, comprueba despegue y presión, y solo entonces arma.',
             fig=zf(g=G2, N=NL, M=ML, R=dict(e=T2['e'], lab='{V} = %s kN' % n(T2['V'], 0)), pres=PR2, dims=True)),
    grupo='sim'))

# =====================================================================================================================
# 2 · PILOTE: comprobar el propuesto, por el SPT y por el método analítico
# =====================================================================================================================
P = RS['P']; SP = P['spt']; AN = P['an']; cI, cII, cIII = P['capas']; dI, dII, dIII = AN['det']
Q, D0, D, A, per, A0 = P['Q'], P['D0'], P['D'], P['A'], P['per'], P['A0']
assert (Q, P['tope'], D0, P['L0'], D, P['NF']) == (2000.0, 5000.0, 0.65, 14.0, 0.75, -3.0) and [c['N'] for c in P['capas']] == [4.0, 14.0, 36.0]
assert [c['gam'] for c in P['capas']] == [17.0, 19.0, 20.0] and [c['phi'] for c in P['capas']] == [20.0, 26.0, 34.0] and [c['tau'] for c in P['capas']] == [10.0, 35.0, 90.0]
assert abs(P['L3'] - 5.0) < 1e-12 and abs(P['d6'] - 4.5) < 1e-12 and SP['L'] == 20.0 and SP['L3'] == 11.0 and SP['S9'] == 240.0 and SP['S'] == 690.0 and SP['Rck_nec'] == 6000.0
s3, s9, sp = AN['s3'], AN['s9'], AN['sp']
assert (s3, s9, sp) == (51.0, 105.0, 155.0) and dI['tau_max'] <= 100 and dII['tau_max'] <= 100 and dIII['tau_max'] <= 120

CAPN = [dict(nom='Estrato I', z0=0, z1=-3, c='s1', l=['{N|SPT} = 4']), dict(nom='Estrato II', z0=-3, z1=-9, c='s2', l=['{N|SPT} = 14']),
        dict(nom='Estrato III', z0=-9, z1=None, c='s4', l=['{N|SPT} = 36'])]
CAPA = [dict(nom='Estrato I', z0=0, z1=-3, c='s1', l=['γ = 17 · φ′ = 20°']), dict(nom='Estrato II', z0=-3, z1=-9, c='s2', l=['γ = 19 · φ′ = 26°']),
        dict(nom='Estrato III', z0=-9, z1=None, c='s4', l=['γ = 20 · φ′ = 34°'])]
def pf(**k):
    o = dict(t='pilG', capas=CAPN, Q='2000 kN', D='Ø 0,75 m', tip=-14, L='14,0 m', Lz=[0, -14], zb=-19.5); o.update(k); return o
def pa(**k):
    o = dict(t='pilG', capas=CAPA, Q='2000 kN', D='Ø 0,75 m', tip=-14, nf=-3, zb=-20.5); o.update(k); return o
TAUQ = [dict(lab='?', v=10), dict(lab='?', v=35), dict(lab='?', v=90)]
TAUR = [dict(lab='10 kPa', v=10), dict(lab='35 kPa', v=35), dict(lab='90 kPa', v=90)]
DIAM = 'Has usado el diámetro. El fuste roza en todo su contorno: el perímetro es $\\pi\\,\\varnothing = %s$ m.' % t(per, 3)
KF = 'Falta $K_f = 0{,}75$, el coeficiente de empuje de un pilote perforado.'
def segm(parts, falta=None, lo=''):
    for q in parts: q['vs'] = n(q['v'], 0)
    return dict(t='seg', nom='Lo que resiste el terreno, sin dividir por 3', obj=SP['Rck_nec'], parts=parts, falta=(dict(v=falta, vs=n(falta, 0)) if falta else None), lo=lo)
def kfs(x, dd=4):
    """0,75·tg φ′ con las cifras justas para que el producto escrito dé el resultado redondeado."""
    for k in (dd, dd + 1, dd + 2):
        if abs(round(round(x['kf'], k) * round(x['I'], 1), 1) - round(x['S'] + 1e-12, 1)) < 1e-9 and abs(round(x['kf'], k) * x['I'] - x['S']) < 0.04: return t(x['kf'], k)
    raise AssertionError(x['nom'])
S = []

# ------------------------------------------------------------------------------------------------ 1 · tope estructural
S.append(paso('p1', 'El pilote propuesto: ¿aguanta su hormigón?',
    'Lo primero es el pilote como pieza: la tensión media en su sección no puede pasar del tope estructural, 5 MPa. Calcula la tensión con el diámetro propuesto, Ø 0,65 m, y el diámetro mínimo que haría falta.',
    campos=[F('sig', r'\sigma', 'MPa', P['sig0'] / 1000, 2, [(Q / (math.pi * D0 ** 2) / 1000, 'Has usado el diámetro como si fuera el radio: $A = \\pi\\,\\varnothing^2/4$.'),
                                                           (Q / D0 ** 2 / 1000, 'Falta el factor $\\pi/4$: eso es el área de un cuadrado de 0,65 m de lado.')]),
            F('Dmin', r'\varnothing_{min}', 'm', P['Dmin'], 3, [(math.sqrt(P['Amin'] / math.pi), 'Eso es el radio. El diámetro es el doble.'),
                                                               (math.sqrt(P['Amin']), 'Eso sería el lado de un cuadrado con esa área. En un círculo, $A = \\pi\\,\\varnothing^2/4$.'),
                                                               (4 * P['Amin'] / math.pi, 'Falta la raíz cuadrada.')])],
    op=OP('¿Vale el diámetro propuesto, Ø 0,65 m?', ('Sí', 0, '%s MPa supera el tope de 5 MPa: no vale.' % n(P['sig0'] / 1000, 2)), ('No', 1), chip='Ø 0,65 m no vale: se pasa a Ø 0,75 m'),
    pista=r'$$\sigma=\dfrac{Q}{A}\qquad A=\dfrac{\pi\,\varnothing^2}{4}\qquad \varnothing_{min}=\sqrt{\dfrac{4\,Q}{\pi\,\sigma_{tope}}}$$ Cuidado con las unidades: 5 MPa son 5000 kPa = 5000 kN/m².',
    sol=[r'$$A=\dfrac{\pi\cdot 0{,}65^2}{4}=%s\ \mathrm{m^2}\qquad \sigma=\dfrac{2000}{%s}=%s\ \mathrm{kPa}=%s\ \mathrm{MPa}\ >\ 5\ \mathrm{MPa}$$' % (t(A0, 5), t(A0, 5), t(P['sig0'], 0), t(P['sig0'] / 1000, 2)),
         r'$$A_{min}=\dfrac{2000}{5000}=%s\ \mathrm{m^2}\qquad \varnothing_{min}=\sqrt{\dfrac{4\cdot %s}{\pi}}=%s\ \mathrm{m}$$' % (t(P['Amin'], 3), t(P['Amin'], 3), t(P['Dmin'], 3))],
    lect='Se pasa al diámetro siguiente de la serie, Ø 0,75 m: área %s m² y perímetro %s m. Con él la tensión baja a %s MPa. El resto del problema se hace con Ø 0,75 m.' % (n(A, 4), n(per, 3), n(P['sig'] / 1000, 2)),
    fa=pf(D='Ø 0,65 m'), fd=pf()))

# ------------------------------------------------------------------------------------------------ 2 · SPT: fuste
S.append(paso('p2', 'Método del SPT: el fuste con 14,0 m',
    r'Con 14,0 m, la punta queda en la cota −14,0: 5,0 m dentro del estrato III. Con el SPT, el rozamiento unitario es ${\tau_f = 2{,}5\,N}$, en kPa. '
    r'Cada estrato aporta su $\tau_f$ por el espesor que atraviesa el pilote; la suma, por el perímetro, es la resistencia del fuste.',
    campos=[F('S', r'\sum\tau_f\,h', 'kN/m', SP['S'], 0,
              [(4 * 3 + 14 * 6 + 36 * 5, 'Has sumado $N$ por espesor. Falta el 2,5.'),
               (10 + 35 + 90, 'Has sumado los $\\tau_f$ sin multiplicar cada uno por su espesor: 3,0, 6,0 y 5,0 m.'),
               (10 * 3 + 35 * 9 + 90 * 14, 'Has multiplicado por la cota del fondo de cada tramo y no por su espesor: 3,0, 6,0 y 5,0 m.'),
               (SP['S9'], 'Falta el estrato III: el pilote entra 5,0 m en él, a 90 kPa.')]),
            F('Rfk', 'R_{fk}', 'kN', SP['Rfk'], 0, [(D * SP['S'], DIAM),
                                                   (A * SP['S'], 'Has multiplicado por el área de la punta. El fuste trabaja en su superficie lateral: va el perímetro, %s m.' % n(per, 3))])],
    pista=r'$$\tau_f=2{,}5\,N\ \ (\mathrm{kPa})\qquad R_{fk}=\pi\,\varnothing\,\sum\tau_f\,h$$ Espesores que atraviesa el pilote: 3,0 m del estrato I, 6,0 m del II y 5,0 m del III.',
    sol=[r'$$2{,}5\cdot 4=10\qquad 2{,}5\cdot 14=35\qquad 2{,}5\cdot 36=90\ \mathrm{kPa}$$',
         r'$$10\cdot 3{,}0+35\cdot 6{,}0+90\cdot 5{,}0=%s\ \mathrm{kN/m}$$' % t(SP['S'], 0),
         r'$$R_{fk}=%s\cdot %s=%s\ \mathrm{kN}$$' % (t(per, 4), t(SP['S'], 0), t(SP['Rfk'], 0))],
    lect='Los estratos I y II, juntos, aportan 240 kN/m; los 5,0 m del estrato III, 450 kN/m. El DB SE-C da $2{,}5\\,N$ para pilotes hincados; en el curso se aplica también a los perforados.',
    fa=pf(tau=TAUQ), fd=pf(tau=TAUR, real=True)))

# ------------------------------------------------------------------------------------------------ 3 · SPT: punta y comprobación
falta3 = SP['Rck_nec'] - SP['Rck']
S.append(paso('p3', 'Método del SPT: la punta y la comprobación',
    r'La resistencia unitaria de la punta es ${q_p = f_N\,N}$, en MPa, con ${f_N = 0{,}2}$ por ser hormigonado in situ. El golpeo que cuenta es el de $6\,\varnothing$ por encima de la punta y $3\,\varnothing$ por debajo: '
    r'si la punta entra más de $6\,\varnothing$ en el estrato III, todo es ${N = 36}$. La resistencia de cálculo es la suma de punta y fuste, dividida por ${\gamma_R = 3}$.',
    campos=[F('d6', r'6\,\varnothing', 'm', P['d6'], 1, [(P['d3'], '$3\\,\\varnothing$ es la zona por debajo de la punta. Por encima se cuentan $6\\,\\varnothing$.'),
                                                        (6 * D0, 'Ese es el del pilote propuesto. El diámetro adoptado es Ø 0,75 m.')], nom=r'6\,\varnothing'),
            F('qp', 'q_p', 'MPa', SP['qp'] / 1000, 1, [(0.4 * 36, '0,4 es el valor de los pilotes hincados. Este es hormigonado in situ: $f_N = 0{,}2$.'),
                                                      (2.5 * 36, 'Esa es la fórmula del fuste. La punta es $f_N\\,N$.')]),
            F('Rpk', 'R_{pk}', 'kN', SP['Rpk'], 0, [(SP['qp'] * A0, 'Has usado el área del pilote de Ø 0,65 m. El adoptado es de Ø 0,75 m: $A_p = %s$ m².' % t(A, 4)),
                                                   (2 * SP['qp'] * A, '0,4 es el valor de los pilotes hincados. Este es hormigonado in situ: $f_N = 0{,}2$.'),
                                                   (SP['qp'] * per, 'Has multiplicado por el perímetro. La punta trabaja con su área, $A_p = %s$ m².' % t(A, 4))]),
            F('Rcd', 'R_{cd}', 'kN', SP['Rcd'], 0, [(SP['Rck'], 'Esa es la resistencia característica. La de cálculo se divide por $\\gamma_R = 3$.'),
                                                   (SP['Rpk'] / 3, 'Falta sumar el fuste, %s kN.' % n(SP['Rfk'], 0)),
                                                   (SP['Rfk'] / 3, 'Falta sumar la punta.')])],
    op=OP('Según el SPT, ¿vale el pilote de Ø 0,75 m y 14,0 m?', ('Sí', 0, '%s kN es menos que los 2000 kN de carga: no vale.' % n(SP['Rcd'], 0)), ('No', 1), chip='Con 14,0 m no vale por el SPT'),
    pista=r'$$q_p=f_N\,N\ \ (\mathrm{MPa})\qquad R_{pk}=q_p\,A_p\qquad R_{cd}=\dfrac{R_{pk}+R_{fk}}{\gamma_R}$$ Cuidado con las unidades: 1 MPa son 1000 kPa. El área de la punta es ${A_p = %s}$ m².' % t(A, 4),
    sol=[r'$$6\,\varnothing=6\cdot 0{,}75=%s\ \mathrm{m}\ \leq\ 5{,}0\ \mathrm{m}$$' % t(P['d6'], 1),
         r'$$q_p=0{,}2\cdot 36=%s\ \mathrm{MPa}=%s\ \mathrm{kPa}$$' % (t(SP['qp'] / 1000, 1), t(SP['qp'], 0)),
         r'$$R_{pk}=%s\cdot %s=%s\ \mathrm{kN}$$' % (t(SP['qp'], 0), t(A, 5), t(SP['Rpk'], 0)),
         r'$$R_{cd}=\dfrac{%s+%s}{3}=%s\ \mathrm{kN}\ <\ 2000\ \mathrm{kN}$$' % (t(SP['Rpk'], 0), t(SP['Rfk'], 0), t(SP['Rcd'], 0))],
    lect='El terreno da %s kN y hacen falta 3 · 2000 = 6000 kN: faltan %s kN. Hay que alargar el pilote.' % (n(SP['Rck'], 0), n(falta3, 0)),
    fa=pf(tau=TAUR, real=True, qp='{R|pk} = ?', zonas=['6 Ø = ?', '3 Ø'], zon=[4.5, 2.25], zdy=14),
    fd=pf(tau=TAUR, real=True, qp='{R|pk} = %s kN' % n(SP['Rpk'], 0), zonas=['6 Ø = 4,5 m', '3 Ø'], zon=[4.5, 2.25], zdy=14),
    xd=[segm([dict(n='Punta', v=SP['Rpk'], c=C_P), dict(n='Fuste, estratos I y II', v=per * SP['S9'], c=C_F1), dict(n='Fuste, estrato III (5,0 m)', v=per * 450, c=C_F2)], falta=falta3, lo='hacen falta 6000 kN'),
        dict(t='meter', nom='Carga frente a resistencia de cálculo', val=Q, lim=SP['Rcd'], lv='carga: 2000 kN', ll='resiste: %s kN' % n(SP['Rcd'], 0))]))

# ------------------------------------------------------------------------------------------------ 4 · SPT: nueva longitud
S.append(paso('p4', 'Método del SPT: la longitud que hace falta',
    r'La punta ya trabaja con ${N = 36}$ y no mejora al alargar el pilote. Lo que falta lo tiene que dar el fuste: los estratos I y II aportan 240 kN/m, y cada metro dentro del estrato III, 90 kN/m.',
    campos=[F('Sn', r'\sum\tau_f\,h', 'kN/m', SP['S_nec'], 0,
              [(SP['Rfk_nec'] / D, DIAM),
               (SP['Rck_nec'] / per, 'Has repartido los 6000 kN enteros. La punta ya da %s kN: al fuste le quedan %s kN.' % (n(SP['Rpk'], 0), n(SP['Rfk_nec'], 0))),
               (SP['Rfk_nec'] / A, 'Has dividido por el área de la punta. El fuste trabaja en su superficie lateral: divide por el perímetro, %s m.' % n(per, 3))], nom=r'\sum\tau_f\,h'),
            F('L3', r'L_{III}', 'm', SP['L3_nec'], 1,
              [(SP['S_nec'] / 90, 'Falta descontar los 240 kN/m que ya dan los estratos I y II.'),
               (9 + SP['L3_nec'], 'Esa es la longitud total, desde la superficie. Aquí se pide solo el tramo dentro del estrato III.')])],
    pista=r'$$R_{fk}\geq\gamma_R\,Q-R_{pk}\qquad \sum\tau_f\,h\geq\dfrac{R_{fk}}{\pi\,\varnothing}\qquad L_{III}\geq\dfrac{\sum\tau_f\,h-240}{90}$$',
    sol=[r'$$R_{fk}\geq 3\cdot 2000-%s=%s\ \mathrm{kN}$$' % (t(SP['Rpk'], 0), t(SP['Rfk_nec'], 0)),
         r'$$\sum\tau_f\,h\geq\dfrac{%s}{%s}=%s\ \mathrm{kN/m}$$' % (t(SP['Rfk_nec'], 0), t(per, 4), t(SP['S_nec'], 0)),
         r'$$L_{III}\geq\dfrac{%s-240}{90}=%s\ \mathrm{m}$$' % (t(SP['S_nec'], 1), t(SP['L3_nec'], 1))],
    lect='La punta baja hasta la cota −%s. Se adopta un pilote de 20,0 m, con 11,0 m dentro del estrato III: $R_{cd} = %s$ kN, algo más que los 2000 kN.' % (n(SP['Lmin'], 1), t(SP['Rcd2'], 0)),
    fa=pf(tip=None, zq=-14, zb=-23.5, L='{L} = ?', tau=TAUR, real=True, qp='{R|pk} = %s kN' % n(SP['Rpk'], 0)),
    fd=pf(tip=-20, zb=-23.5, L='20,0 m', Lz=[0, -20], Lc=-14.5, tau=TAUR, real=True, qp='{R|pk} = %s kN' % n(SP['Rpk'], 0)),
    xd=[segm([dict(n='Punta', v=SP['Rpk'], c=C_P), dict(n='Fuste, estratos I y II', v=per * SP['S9'], c=C_F1), dict(n='Fuste, estrato III (11,0 m)', v=per * 990, c=C_F2)],
             lo='suma %s kN · hacen falta 6000 kN' % n(3 * SP['Rcd2'], 0)),
        dict(t='meter', nom='Carga frente a resistencia de cálculo, con 20,0 m', val=Q, lim=SP['Rcd2'], lv='carga: 2000 kN', ll='resiste: %s kN' % n(SP['Rcd2'], 0))]))

# ------------------------------------------------------------------------------------------------ 5 · analítico: tensión efectiva
SV = [[0, 0], [-3, s3], [-9, s9], [-14, sp]]
SVL = [[-3, s3, n(s3, 1), 12], [-9, s9, n(s9, 1), -2], [-14, sp, '%s kPa' % n(sp, 1), -2]]
DSV = dict(pts=SV, k=0.3, cls='pr', labs=SVL)
S.append(paso('p5', 'Método analítico: tensión vertical efectiva',
    r"Ahora el mismo pilote, Ø 0,75 m y 14,0 m, con los parámetros del terreno. El fuste y la punta dependen de la tensión vertical efectiva, $\sigma'_v$: el peso de las tierras que hay encima. "
    r"Sobre el nivel freático cuenta el peso específico entero; por debajo, el sumergido, ${\gamma - 10}$.",
    campos=[F('s3', r"\sigma'_v(-3)", 'kPa', s3, 1, [(3 * (17 - 10), 'El nivel freático está en la cota −3. Por encima cuenta el peso entero, 17 kN/m³.')]),
            F('s9', r"\sigma'_v(-9)", 'kPa', s9, 1, [(s3 + 19 * 6, 'Bajo el nivel freático cuenta el peso sumergido: 19 − 10 = 9 kN/m³.'),
                                                    ((17 - 10) * 3 + 9 * 6, 'El estrato I está sobre el nivel freático: cuenta su peso entero, 17 kN/m³.'),
                                                    (9 * 9, 'Los 3 primeros metros son del estrato I, sobre el agua: 17 kN/m³ enteros.')]),
            F('sp', r"\sigma'_{vp}\ \text{(punta)}", 'kPa', sp, 1, [(s9 + 20 * 5, 'Bajo el nivel freático cuenta el peso sumergido: 20 − 10 = 10 kN/m³.'),
                                                                   (s9 + 10 * 14, 'Dentro del estrato III solo hay 5,0 m de pilote, de la cota −9 a la −14.')], nom=r"\sigma'_{vp}")],
    pista=r"$$\sigma'_v(z)=\sigma'_v(z_0)+\gamma\,\Delta z\qquad \sigma'_v(z)=\sigma'_v(z_0)+(\gamma-\gamma_w)\,\Delta z$$ La primera, sobre el nivel freático; la segunda, por debajo. Avanza estrato a estrato.",
    sol=[r"$$\sigma'_v(-3)=17\cdot 3{,}0=%s\ \mathrm{kPa}$$" % t(s3, 1),
         r"$$\sigma'_v(-9)=%s+(19-10)\cdot 6{,}0=%s\ \mathrm{kPa}$$" % (t(s3, 1), t(s9, 1)),
         r"$$\sigma'_{vp}=%s+(20-10)\cdot 5{,}0=%s\ \mathrm{kPa}$$" % (t(s9, 1), t(sp, 1))],
    lect='Bajo el agua la tensión efectiva crece unos 9 o 10 kPa por metro, la mitad que en seco.',
    fa=pa(dia=dict(pts=[[0, 0], [-3, 45], [-9, 100], [-14, 150]], k=0.3, cls='sk', labs=[[-3, 45, '?', 12], [-9, 100, '?', -2], [-14, 150, '?', -2]])),
    fd=pa(dia=DSV)))

# ------------------------------------------------------------------------------------------------ 6 · analítico: fuste
TA = [[0, 0], [-3, dI['tau_max']], [-3, dII['tau_top']], [-9, dII['tau_max']], [-9, dIII['tau_top']], [-14, dIII['tau_max']]]
TAL = [[-1.9, 0.55 * dI['tau_max'] + 4, '%s kN/m' % n(dI['S'], 1)], [-6.0, 0.5 * (dII['tau_top'] + dII['tau_max']), '%s kN/m' % n(dII['S'], 1)], [-11.5, 0.5 * (dIII['tau_top'] + dIII['tau_max']), '%s kN/m' % n(dIII['S'], 1)]]
DTA = dict(pts=TA, k=0.55, cls='tau', labs=TAL)
DTAs = dict(pts=TA, k=0.55, cls='tau')
S.append(paso('p6', 'Método analítico: rozamiento por fuste',
    r"En cada punto del fuste, ${\tau_f = \sigma'_v\,K_f\,f\,\mathrm{tg}\,\varphi'}$. Con ${K_f = 0{,}75}$, por ser perforado, y ${f = 1}$, por ser de hormigón in situ, "
    r"cada estrato aporta $0{,}75\,\mathrm{tg}\,\varphi'$ por el área de su diagrama de $\sigma'_v$. La suma, por el perímetro, ${\pi\,\varnothing = %s}$ m, es la resistencia del fuste." % t(per, 3),
    campos=[F('SI', r'\sum\tau_f\,\Delta z\ \text{(I)}', 'kN/m', dI['S'], 1, [(dI['kf'] * s3 * 3, 'El diagrama del estrato I es un triángulo: su área es la mitad de 51,0 · 3,0.'),
                                                                            (dI['S'] / 0.75, KF)], nom=r'\sum\tau_f\,\Delta z\,(\mathrm{I})'),
            F('SII', r'\sum\tau_f\,\Delta z\ \text{(II)}', 'kN/m', dII['S'], 1, [(dII['kf'] * s9 * 6, 'Es un trapecio: la media de 51,0 y 105,0 kPa por los 6,0 m.'),
                                                                               (dII['S'] / 0.75, KF),
                                                                               (math.tan(math.radians(20)) * 0.75 * dII['I'], 'Has usado el ángulo del estrato I. En el II, φ′ = 26°.')], nom=r'\sum\tau_f\,\Delta z\,(\mathrm{II})'),
            F('SIII', r'\sum\tau_f\,\Delta z\ \text{(III)}', 'kN/m', dIII['S'], 1, [(dIII['kf'] * sp * 5, 'Es un trapecio: la media de 105,0 y 155,0 kPa por los 5,0 m.'),
                                                                                  (dIII['S'] / 0.75, KF)], nom=r'\sum\tau_f\,\Delta z\,(\mathrm{III})'),
            F('Rfk', 'R_{fk}', 'kN', AN['Rfk'], 0, [(D * AN['S'], DIAM),
                                                   (per * (dI['S'] + dII['S']), 'Falta lo que aporta el estrato III.'),
                                                   (SP['Rfk'], 'Ese es el fuste del método del SPT. Aquí va el del método analítico.')])],
    pista=r"$$\sum\tau_f\,\Delta z=0{,}75\,\mathrm{tg}\,\varphi'\cdot A\qquad R_{fk}=\pi\,\varnothing\,\sum\tau_f\,\Delta z$$ $A$ es el área del diagrama de $\sigma'_v$ dentro del estrato: un triángulo o un trapecio, es decir, la media de las dos tensiones por el espesor.",
    sol=[r"$$\text{I: }\ 0{,}75\,\mathrm{tg}\,20^\circ=%s\qquad \tfrac{1}{2}\cdot %s\cdot 3{,}0=%s\qquad %s\cdot %s=%s\ \mathrm{kN/m}$$" % (kfs(dI), t(s3, 1), t(dI['I'], 1), kfs(dI), t(dI['I'], 1), t(dI['S'], 1)),
         r"$$\text{II: }\ 0{,}75\,\mathrm{tg}\,26^\circ=%s\qquad \tfrac{%s+%s}{2}\cdot 6{,}0=%s\qquad %s\cdot %s=%s\ \mathrm{kN/m}$$" % (kfs(dII), t(s3, 1), t(s9, 1), t(dII['I'], 1), kfs(dII), t(dII['I'], 1), t(dII['S'], 1)),
         r"$$\text{III: }\ 0{,}75\,\mathrm{tg}\,34^\circ=%s\qquad \tfrac{%s+%s}{2}\cdot 5{,}0=%s\qquad %s\cdot %s=%s\ \mathrm{kN/m}$$" % (kfs(dIII), t(s9, 1), t(sp, 1), t(dIII['I'], 1), kfs(dIII), t(dIII['I'], 1), t(dIII['S'], 1)),
         r"$$R_{fk}=%s\cdot(%s+%s+%s)=%s\ \mathrm{kN}$$" % (t(per, 4), t(dI['S'], 1), t(dII['S'], 1), t(dIII['S'], 1), t(AN['Rfk'], 0))],
    lect='El rozamiento llega a %s kPa en la punta, por debajo del tope de 120 kPa de los suelos granulares, y a %s kPa al pie del estrato II, lejos del tope de 100 kPa de los suelos finos. El fuste da %s kN; con el SPT eran %s kN.' % (n(dIII['tau_max'], 1), n(dII['tau_max'], 1), n(AN['Rfk'], 0), n(SP['Rfk'], 0)),
    fa=pa(dia=DSV), fd=pa(dia=DTA)))

# ------------------------------------------------------------------------------------------------ 7 · analítico: punta y comprobación
Nq, qpa = AN['Nq'], AN['qp']; s34 = math.sin(math.radians(34)); tg34 = math.tan(math.radians(34)); NqII = cII['Nq']
S.append(paso('p7', 'Método analítico: la punta y la comprobación',
    r"La resistencia unitaria de la punta es ${q_p = f_p\,\sigma'_{vp}\,N_q}$, con ${f_p = 2{,}5}$ por ser hormigonado in situ y "
    r"${N_q = \dfrac{1+\mathrm{sen}\,\varphi'}{1-\mathrm{sen}\,\varphi'}\,e^{\pi\,\mathrm{tg}\,\varphi'}}$. La punta entra más de $6\,\varnothing$ en el estrato III: vale su $\varphi' = 34^\circ$, sin promediar.",
    campos=[F('Nq', 'N_q', '', Nq, 2, [(NqII, 'Ese es el del estrato II. La punta está en el III: φ′ = 34°.'),
                                      ((1 + s34) / (1 - s34), 'Falta el factor $e^{\\pi\\,\\mathrm{tg}\\,\\varphi\'}$.'),
                                      ((1 + s34) / (1 - s34) * math.exp(tg34), 'Falta $\\pi$ en el exponente: es $e^{\\pi\\,\\mathrm{tg}\\,\\varphi\'}$.')]),
            F('qp', 'q_p', 'MPa', qpa / 1000, 2, [(sp * Nq / 1000, 'Falta $f_p = 2{,}5$.'),
                                                 (2.5 * s9 * Nq / 1000, 'La tensión efectiva es la de la punta, %s kPa, no la de la cota −9.' % n(sp, 1)),
                                                 (3 * sp * Nq / 1000, '$f_p = 3$ es el de los pilotes hincados. Este es hormigonado in situ: 2,5.')]),
            F('Rpk', 'R_{pk}', 'kN', AN['Rpk'], 0, [(qpa * per, 'Has usado el perímetro. La punta es un círculo de área $A_p = %s$ m².' % t(A, 4)),
                                                   (qpa * A0, 'Has usado el área del pilote de Ø 0,65 m. El adoptado es de Ø 0,75 m.')]),
            F('Rcd', 'R_{cd}', 'kN', AN['Rcd'], 0, [(AN['Rck'], 'Esa es la resistencia característica. La de cálculo se divide por $\\gamma_R = 3$.'),
                                                   (AN['Rpk'] / 3, 'Falta sumar el fuste, %s kN.' % n(AN['Rfk'], 0)),
                                                   ((AN['Rpk'] + SP['Rfk']) / 3, 'Has sumado el fuste del SPT. Con el método analítico, el fuste da %s kN.' % n(AN['Rfk'], 0))])],
    op=OP('Según el método analítico, ¿vale el pilote de Ø 0,75 m y 14,0 m?', ('Sí', 1), ('No', 0, '%s kN es más que los 2000 kN de carga: vale.' % n(AN['Rcd'], 0)), chip='Con 14,0 m vale por el analítico'),
    pista=r"$$q_p=f_p\,\sigma'_{vp}\,N_q\qquad R_{pk}=q_p\,A_p\qquad R_{cd}=\dfrac{R_{pk}+R_{fk}}{\gamma_R}$$ Cuidado con las unidades: 1 MPa son 1000 kPa. El área de la punta es ${A_p = %s}$ m² y el fuste, ${R_{fk} = %s}$ kN." % (t(A, 4), t(AN['Rfk'], 0)),
    sol=[r"$$N_q=\dfrac{1+\mathrm{sen}\,34^\circ}{1-\mathrm{sen}\,34^\circ}\,e^{\pi\,\mathrm{tg}\,34^\circ}=%s\cdot %s=%s$$" % (t((1 + s34) / (1 - s34), 4), t(math.exp(math.pi * tg34), 4), t(Nq, 2)),
         r"$$q_p=2{,}5\cdot %s\cdot %s=%s\ \mathrm{kPa}\ \leq\ 20\ \mathrm{MPa}$$" % (t(sp, 1), t(Nq, 3), t(qpa, 0)),
         r"$$R_{pk}=%s\cdot %s=%s\ \mathrm{kN}$$" % (t(qpa, 0), t(A, 5), t(AN['Rpk'], 0)),
         r"$$R_{cd}=\dfrac{%s+%s}{3}=%s\ \mathrm{kN}\ \geq\ 2000\ \mathrm{kN}$$" % (t(AN['Rpk'], 0), t(AN['Rfk'], 0), t(AN['Rcd'], 0))],
    lect='Los dos métodos no dicen lo mismo: con el SPT hacen falta 20,0 m y con el analítico bastan los 14,0 m. El fuste sale mayor con el SPT (%s frente a %s kN) y la punta, mucho mayor con el analítico (%s frente a %s MPa). '
         'En el examen, da el resultado de los dos y razona cuál adoptas: del lado de la seguridad, 20,0 m.' % (n(SP['Rfk'], 0), n(AN['Rfk'], 0), n(qpa / 1000, 1), n(SP['qp'] / 1000, 1)),
    fa=pa(dia=DTAs, qp='{R|pk} = ?', zonas=['6 Ø = 4,5 m', '3 Ø'], zon=[4.5, 2.25], zdy=14),
    fd=pa(dia=DTAs, qp='{R|pk} = %s kN' % n(AN['Rpk'], 0), zonas=['6 Ø = 4,5 m', '3 Ø'], zon=[4.5, 2.25], zdy=14),
    xd=[segm([dict(n='Punta', v=AN['Rpk'], c=C_P), dict(n='Fuste, estratos I y II', v=per * (dI['S'] + dII['S']), c=C_F1), dict(n='Fuste, estrato III (5,0 m)', v=per * dIII['S'], c=C_F2)],
             lo='suma %s kN · hacen falta 6000 kN' % n(AN['Rck'], 0)),
        dict(t='meter', nom='Carga frente a resistencia de cálculo', val=Q, lim=AN['Rcd'], lv='carga: 2000 kN', ll='resiste: %s kN' % n(AN['Rcd'], 0))]))

EJ.append(dict(id='psim', tipo='Pilote', titulo='Problema 2 · Comprobar un pilote', lema='3 puntos · 30 minutos', pts=3,
    enun=['Pilote perforado, entubado y hormigonado in situ, con una carga de 2000 kN sin mayorar. Tope estructural: 5 MPa.',
          'Se propone un pilote de Ø 0,65 m y 14,0 m de longitud. Diámetros disponibles: 0,65, 0,75, 0,85 y 1,00 m.',
          r"Terreno. Estrato I, de 0 a −3: ${N_{SPT} = 4}$, ${\gamma = 17}$ kN/m³ y ${\varphi' = 20^\circ}$. II, de −3 a −9: 14, 19 kN/m³ y 26°. III, bajo −9: 36, 20 kN/m³ y 34°. Nivel freático en la cota −3. Agua: 10 kN/m³.",
          r'Método del SPT. Punta: ${q_p = f_N\,N}$ en MPa, con ${f_N = 0{,}2}$. Fuste: ${\tau_f = 2{,}5\,N}$ en kPa.',
          r"Método analítico. Punta: ${q_p = f_p\,\sigma'_{vp}\,N_q}$, con ${f_p = 2{,}5}$. Fuste: ${\tau_f = \sigma'_v\,K_f\,f\,\mathrm{tg}\,\varphi'}$, con ${K_f = 0{,}75}$ y ${f = 1}$.",
          r'Coeficiente de seguridad frente al hundimiento: ${\gamma_R = 3}$.'],
    nota='Los estratos I y II son suelos finos: en el método analítico se calculan a largo plazo, con φ′ y sin contar la cohesión. El III es una arena densa.',
    pide='Comprobar el pilote propuesto: tope estructural y hundimiento, por el método del SPT y por el analítico. Si no vale, proponer otro.',
    fig=pf(D='Ø 0,65 m'),
    pasos=S,
    fin=dict(titulo='Ø 0,75 m. Con el SPT, 20,0 m; con el método analítico bastan 14,0 m',
             filas=[['Tope estructural', 'Ø 0,65 m no vale (%s MPa); con Ø 0,75 m, %s MPa' % (n(P['sig0'] / 1000, 2), n(P['sig'] / 1000, 2))],
                    ['SPT, con 14,0 m', 'punta %s kN y fuste %s kN: %s kN de cálculo, no llega a 2000' % (n(SP['Rpk'], 0), n(SP['Rfk'], 0), n(SP['Rcd'], 0))],
                    ['SPT, longitud necesaria', '%s m dentro del estrato III: pilote de 20,0 m, con %s kN' % (n(SP['L3_nec'], 1), n(SP['Rcd2'], 0))],
                    ['Analítico, con 14,0 m', 'punta %s kN y fuste %s kN: %s kN de cálculo, vale' % (n(AN['Rpk'], 0), n(AN['Rfk'], 0), n(AN['Rcd'], 0))]],
             idea='Primero el pilote como pieza (el tope fija el diámetro); después el terreno. Cuando los dos métodos discrepan, hay que decirlo y justificar la longitud que se adopta.',
             fig=pf(tip=-20, zb=-23.5, L='20,0 m', Lz=[0, -20], Lc=-14.5, tau=TAUR, real=True, qp='{R|pk} = %s kN' % n(SP['Rpk'], 0), ghost=dict(z=-14, lab='−14: no basta con el SPT'))),
    grupo='sim'))

# =====================================================================================================================
# 3 · MURO en ménsula con sobrecarga
# =====================================================================================================================
M = RS['M']; W1, W2, W3 = M['pesos']; KA = M['KA']
assert (M['H'], M['ha'], M['hz'], M['ea'], M['pun'], M['tal'], M['g'], M['phi'], M['q'], M['phib'], M['qadm']) == (5.0, 4.4, 0.6, 0.4, 0.8, 2.6, 19.0, 32.0, 10.0, 36.0, 150.0)
assert [w['n'] for w in M['pesos']] == ['zapata', 'alzado', 'tierras'] and abs(M['B'] - 3.8) < 1e-12 and abs(M['dstar'] - 24) < 1e-9 and abs(M['d'] - 350) < 1e-9
GM = dict(H=5.0, ha=4.4, hz=0.6, ea=0.4, pun=0.8, tal=2.6, sc=38, lH='5,00 m', lha='4,40 m', lhz='0,60 m', lpun='0,80', lea='0,40', ltal='2,60 m',
          suelo=['relleno', 'γ = 19 kN/m³', 'φ′ = 32°'], apoyo='apoyo: φ′ = 36°')
def mf(**k):
    o = dict(t='muroG', g=GM, q='{q} = 10 kPa'); o.update(k); return o
EMP = dict(real=True, pt='%s kPa' % n(KA * 19 * 5, 1), pq='%s kPa' % n(KA * 10, 1), Et='{E|t}', Eq='{E|q}')
EMPQ = dict(real=False, pt='?', pq='?', Et='{E|t}', Eq='{E|q}')
PES = dict(W1=n(W1['W'], 1), W2=n(W2['W'], 1), W3=n(W3['W'], 1))
TE = ['{E|t} = %s kN/m, a 1,67 m de la base' % n(M['Et'], 1), '{E|q} = %s kN/m, a 2,50 m de la base' % n(M['Eq'], 1)]
tgd = math.tan(math.radians(24)); phi = math.radians(32)
S = []

# ------------------------------------------------------------------------------------------------ 1 · empujes
S.append(paso('m1', 'Los empujes: tierras y sobrecarga',
    r"El muro puede ceder un poco: empuje activo. Con el trasdós vertical y el relleno horizontal, ${K_A = \mathrm{tg}^2(45^\circ - \varphi'/2)}$. "
    r'Las tierras dan una ley triangular, de cero arriba a $K_A\,\gamma\,H$ en la base. La sobrecarga da una ley uniforme, $K_A\,q$, en toda la altura. Los dos empujes se calculan hasta la base de la zapata: ${H = 5{,}00}$ m.',
    campos=[F('KA', 'K_A', '', KA, 3, [(1 - math.sin(phi), 'Ese es $K_0$, el empuje al reposo. El muro en ménsula puede ceder: activo.'),
                                      (math.tan(math.radians(61)) ** 2, 'Ese es $K_P$, el pasivo. El que empuja contra el muro es el activo.'),
                                      (math.tan(math.radians(13)) ** 2, "El ángulo es $45^\\circ - \\varphi'/2 = 29^\\circ$, no $45^\\circ - \\varphi'$.")]),
            F('Et', 'E_t', 'kN/m', M['Et'], 1, [(KA * 19 * 25, 'Falta el ½: el empuje de tierras es el área de un triángulo.'),
                                                (0.5 * KA * 19 * 4.4 ** 2, 'Las tierras empujan hasta la base de la zapata: $H = 5{,}00$ m.')]),
            F('Eq', 'E_q', 'kN/m', M['Eq'], 1, [(0.5 * KA * 10 * 5, 'La sobrecarga da una ley uniforme: su empuje es $K_A\\,q\\,H$, sin el ½.'),
                                                (KA * 10 * 4.4, 'El empuje se calcula hasta la base de la zapata: $H = 5{,}00$ m.'),
                                                (10 * 5, 'Falta $K_A$: al muro le llega la parte horizontal de la sobrecarga.')])],
    pista=r"$$K_A=\mathrm{tg}^2\!\left(45^\circ-\dfrac{\varphi'}{2}\right)\qquad E_t=\tfrac{1}{2}\,K_A\,\gamma\,H^2\qquad E_q=K_A\,q\,H$$",
    sol=[r'$$K_A=\mathrm{tg}^2\,29^\circ=%s$$' % t(KA, 4),
         r'$$E_t=\tfrac{1}{2}\cdot %s\cdot 19\cdot 5{,}00^2=%s\ \mathrm{kN/m}$$' % (t(KA, 4), t(M['Et'], 1)),
         r'$$E_q=%s\cdot 10\cdot 5{,}00=%s\ \mathrm{kN/m}$$' % (t(KA, 4), t(M['Eq'], 1))],
    lect='$K_A = %s$ supera el mínimo de 0,25 del DB SE-C. La sobrecarga añade un %s %% al empuje de las tierras.' % (t(KA, 3), n(100 * M['Eq'] / M['Et'], 0)),
    fa=mf(emp=EMPQ), fd=mf(emp=EMP, tot=TE)))

# ------------------------------------------------------------------------------------------------ 2 · momento volcador
S.append(paso('m2', 'El empuje total y el momento volcador',
    r'Cada empuje actúa en el centro de gravedad de su ley: el de tierras, a $H/3$ de la base; el de la sobrecarga, a $H/2$. Toma momentos respecto a O, la arista inferior de la puntera, que es por donde volcaría el muro.',
    campos=[F('T', 'T', 'kN/m', M['T'], 1, [(M['Et'], 'Ese es solo el empuje de tierras. Falta el de la sobrecarga.')]),
            F('Md', 'M_{dst}', 'kN·m/m', M['Mdst'], 1, [(M['T'] * 5 / 3, 'Cada empuje tiene su brazo: el de la sobrecarga actúa a $H/2$, no a $H/3$.'),
                                                       (M['T'] * 2.5, 'Cada empuje tiene su brazo: el de tierras actúa a $H/3$, no a $H/2$.'),
                                                       (M['Mt'], 'Falta el momento del empuje de la sobrecarga.'),
                                                       (M['Et'] * 2.5 + M['Eq'] * 5 / 3, 'Has cruzado los brazos: el de tierras es $H/3$ y el de la sobrecarga, $H/2$.')])],
    pista=r'$$T=E_t+E_q\qquad M_{dst}=E_t\,\dfrac{H}{3}+E_q\,\dfrac{H}{2}$$',
    sol=[r'$$T=%s+%s=%s\ \mathrm{kN/m}$$' % (t(M['Et'], 2), t(M['Eq'], 2), t(M['T'], 1)),
         r'$$M_{dst}=%s\cdot\dfrac{5{,}00}{3}+%s\cdot\dfrac{5{,}00}{2}=%s\ \mathrm{kN\cdot m/m}$$' % (t(M['Et'], 2), t(M['Eq'], 2), t(M['Mdst'], 1))],
    lect='La sobrecarga es el %s %% del empuje, pero el %s %% del momento volcador: actúa más arriba.' % (n(100 * M['Eq'] / M['T'], 0), n(100 * M['Mq'] / M['Mdst'], 0)),
    fa=mf(emp=EMP, O=dict(), tot=TE),
    fd=mf(emp=EMP, O=dict(), tot=['{T} = %s kN/m · {M|dst} = %s kN·m/m' % (n(M['T'], 1), n(M['Mdst'], 1))])))

# ------------------------------------------------------------------------------------------------ 3 · pesos
S.append(paso('m3', 'Lo que sujeta el muro: los pesos',
    'Tres pesos por metro de muro: la zapata, el alzado y las tierras que hay sobre el talón. La sobrecarga sobre el talón no se cuenta: es una acción variable y aquí sería favorable. Toma momentos respecto a O.',
    campos=[F('N', 'N', 'kN/m', M['Nv'], 1, [(W1['W'] + W2['W'], 'Faltan las tierras sobre el talón: también son peso que sujeta el muro.'),
                                             (W1['W'] + W2['W'] + 2.6 * 5 * 19, 'Las tierras sobre el talón tienen 4,40 m: los 0,60 m de abajo son la zapata.'),
                                             (M['Nv'] + 10 * 2.6, 'La sobrecarga sobre el talón no se cuenta: es variable y favorable.')]),
            F('Ms', 'M_{stb}', 'kN·m/m', M['Mstb'], 1, [(W1['M'] + W2['M'] + W3['W'] * 1.3, 'Los brazos se miden desde O. Las tierras están a 0,80 + 0,40 + 1,30 = 2,50 m.'),
                                                       (M['Nv'] * M['B'] / 2, 'Cada peso tiene su brazo: no todos están en el centro de la base.')])],
    pista=r'$$W=\text{volumen}\cdot\gamma\qquad N=\sum W_i\qquad M_{stb}=\sum W_i\,x_i$$ Zapata: 3,80 × 0,60 m. Alzado: 0,40 × 4,40 m. Tierras: 2,60 × 4,40 m, con 19 kN/m³.',
    sol=[r'$$W_1=3{,}80\cdot 0{,}60\cdot 25=%s\qquad W_2=0{,}40\cdot 4{,}40\cdot 25=%s\qquad W_3=2{,}60\cdot 4{,}40\cdot 19=%s\ \mathrm{kN/m}$$' % (t(W1['W'], 1), t(W2['W'], 1), t(W3['W'], 2)),
         r'$$N=%s+%s+%s=%s\ \mathrm{kN/m}$$' % (t(W1['W'], 1), t(W2['W'], 1), t(W3['W'], 2), t(M['Nv'], 1)),
         r'$$%s\cdot 1{,}90=%s\qquad %s\cdot 1{,}00=%s\qquad %s\cdot 2{,}50=%s$$' % (t(W1['W'], 1), t(W1['M'], 1), t(W2['W'], 1), t(W2['M'], 1), t(W3['W'], 2), t(W3['M'], 1)),
         r'$$M_{stb}=%s+%s+%s=%s\ \mathrm{kN\cdot m/m}$$' % (t(W1['M'], 1), t(W2['M'], 1), t(W3['M'], 1), t(M['Mstb'], 1))],
    lect='Las tierras sobre el talón son el %s %% del peso y el %s %% del momento que sujeta: por eso los muros en ménsula llevan el talón largo.' % (n(100 * W3['W'] / M['Nv'], 0), n(100 * W3['M'] / M['Mstb'], 0)),
    fa=mf(dims=True, O=dict()),
    fd=mf(pesos=PES, O=dict(), tot=['{N} = %s kN/m · {M|stb} = %s kN·m/m' % (n(M['Nv'], 1), n(M['Mstb'], 1))])))

# ------------------------------------------------------------------------------------------------ 4 · vuelco
S.append(paso('m4', 'Vuelco',
    r'El DB SE-C aumenta lo que vuelca y rebaja lo que sujeta: ${1{,}8\,M_{dst}\leq 0{,}9\,M_{stb}}$.',
    campos=[F('v1', r'1{,}8\,M_{dst}', 'kN·m/m', 1.8 * M['Mdst'], 1, [(M['Mdst'], 'Falta el coeficiente 1,8 de lo que desestabiliza.')]),
            F('v2', r'0{,}9\,M_{stb}', 'kN·m/m', 0.9 * M['Mstb'], 1, [(M['Mstb'], 'Falta el coeficiente 0,9 de lo que estabiliza.')])],
    op=OP('¿Vuelca el muro?', ('No', 1), ('Sí', 0, '%s es menos que %s: no vuelca.' % (n(1.8 * M['Mdst'], 1), n(0.9 * M['Mstb'], 1))), chip='No vuelca'),
    pista=r'$$1{,}8\,M_{dst}\leq 0{,}9\,M_{stb}$$',
    sol=[r'$$1{,}8\cdot %s=%s\ \leq\ 0{,}9\cdot %s=%s\ \mathrm{kN\cdot m/m}$$' % (t(M['Mdst'], 2), t(1.8 * M['Mdst'], 1), t(M['Mstb'], 1), t(0.9 * M['Mstb'], 1))],
    lect='El vuelco está al %s %%: hay margen de sobra.' % n(100 * M['r_vuelco'], 0),
    fa=mf(emp=EMP, pesos=PES, O=dict()), fd=mf(emp=EMP, pesos=PES, O=dict()),
    xd=[dict(t='meter', nom='Vuelco', val=1.8 * M['Mdst'], lim=0.9 * M['Mstb'], lv='vuelca: %s' % n(1.8 * M['Mdst'], 1), ll='sujeta: %s kN·m/m' % n(0.9 * M['Mstb'], 1))]))

# ------------------------------------------------------------------------------------------------ 5 · deslizamiento
S.append(paso('m5', 'Deslizamiento',
    r"El empuje intenta arrastrar el muro; lo sujeta el rozamiento de la base con el terreno de apoyo. El ángulo de rozamiento base-terreno es ${\delta^* = \tfrac{2}{3}\,\varphi'}$, "
    r"con el $\varphi'$ del terreno de apoyo, y la resistencia se divide por ${\gamma_R = 1{,}5}$. No se cuenta el empuje pasivo delante de la puntera.",
    campos=[F('ds', r'\delta^*', '°', M['dstar'], 1, [(0.75 * 36, 'Ese $3/4$ es el de las zapatas. En muros, el DB SE-C toma $2/3$.'),
                                                     (2 / 3 * 32, 'El rozamiento es con el terreno de apoyo, φ′ = 36°, no con el relleno.')]),
            F('Rd', 'R_d', 'kN/m', M['Rd'], 1, [(M['Nv'] * tgd, 'Falta dividir por $\\gamma_R = 1{,}5$.'),
                                                (M['Nv'] * math.tan(math.radians(36)) / 1.5, 'Has usado $\\mathrm{tg}\\,36^\\circ$. El ángulo de la base es $\\delta^* = 24^\\circ$.'),
                                                (M['Nv'] * math.tan(math.radians(2 / 3 * 32)) / 1.5, 'El rozamiento es con el terreno de apoyo: $\\delta^* = \\tfrac{2}{3}\\cdot 36^\\circ = 24^\\circ$.')])],
    op=OP('¿Desliza el muro?', ('No', 1), ('Sí', 0, 'El empuje, %s kN/m, es menor que la resistencia, %s kN/m: no desliza.' % (n(M['T'], 1), n(M['Rd'], 1))), chip='No desliza, por poco'),
    pista=r"$$\delta^*=\tfrac{2}{3}\,\varphi'\qquad R_d=\dfrac{N\,\mathrm{tg}\,\delta^*}{\gamma_R}\geq T$$",
    sol=[r'$$\delta^*=\tfrac{2}{3}\cdot 36^\circ=%s^\circ$$' % t(M['dstar'], 1),
         r'$$R_d=\dfrac{%s\cdot\mathrm{tg}\,24^\circ}{1{,}5}=%s\ \mathrm{kN/m}\ \geq\ %s\ \mathrm{kN/m}$$' % (t(M['Nv'], 1), t(M['Rd'], 1), t(M['T'], 1))],
    lect='El deslizamiento está al %s %%: es lo que manda en este muro. El empuje es el %s %% de la carga vertical; por encima del 10 %% hay que comprobarlo.' % (n(100 * M['r_desl'], 0), n(100 * M['T'] / M['Nv'], 0)),
    fa=mf(emp=EMP, pesos=PES, O=dict(), desl='{R|d} = ?'),
    fd=mf(emp=EMP, pesos=PES, O=dict(), desl='{R|d} = %s kN/m' % n(M['Rd'], 1)),
    xd=[dict(t='meter', nom='Deslizamiento', val=M['T'], lim=M['Rd'], lv='empuje: %s kN/m' % n(M['T'], 1), ll='resiste: %s kN/m' % n(M['Rd'], 1))]))

# ------------------------------------------------------------------------------------------------ 6 · presiones en la base
S.append(paso('m6', 'Presiones en la base',
    r'La resultante vertical, $N$, pasa a una distancia $x_R$ de O: la que equilibra los momentos. Su excentricidad respecto al centro de la base, ${B/2 = 1{,}90}$ m, da la ley de presiones, como en una zapata de ancho ${B = 3{,}80}$ m.',
    campos=[F('xR', 'x_R', 'm', M['xR'], 3, [(M['Mstb'] / M['Nv'], 'Falta restar el momento volcador: la resultante se acerca a la puntera.'),
                                             ((M['Mstb'] - M['Mdst']) / M['T'], 'Se divide por la carga vertical, $N$, no por el empuje.')]),
            F('e', 'e', 'm', M['e'], 3, [(M['xR'], 'Esa es la distancia a O. La excentricidad se mide desde el centro de la base: $B/2 - x_R$.'),
                                         (M['Mdst'] / M['Nv'], 'Los pesos tampoco están centrados: la excentricidad es $B/2 - x_R$.')], rel=0.02),   # resta de números parecidos: con x_R = 1,68 sale 0,22, y vale
            F('smax', r'\sigma_{max}', 'kPa', M['smax'], 1, [(M['smed'], 'Esa es la presión media. Falta el efecto de la excentricidad.'),
                                                            (M['smed'] * (1 + M['e'] / M['B']), 'Falta el 6: es $1 + 6\\,e/B$.'),
                                                            (M['smin'], 'Esa es la del talón. La máxima está en la puntera y lleva el signo más.')]),
            F('smin', r'\sigma_{min}', 'kPa', M['smin'], 1, [(M['smed'] * (1 - M['e'] / M['B']), 'Falta el 6: es $1 - 6\\,e/B$.'),
                                                            (M['smax'], 'Esa es la de la puntera. La mínima está en el talón y lleva el signo menos.')])],
    op=OP('¿Cumple el terreno, con 150 kPa admisibles y sin despegue?', ('Sí', 1), ('No', 0, '%s kPa es menos que 150 kPa, y $e = %s$ m es menos que $B/6 = %s$ m: cumple.' % (n(M['smax'], 1), t(M['e'], 3), t(M['B6'], 3))),
          chip='El terreno cumple'),
    pista=r'$$x_R=\dfrac{M_{stb}-M_{dst}}{N}\qquad e=\dfrac{B}{2}-x_R\qquad \sigma_{max,min}=\dfrac{N}{B}\left(1\pm\dfrac{6\,e}{B}\right)$$ Aquí los momentos van sin los coeficientes 1,8 y 0,9: son los de la comprobación de vuelco.',
    sol=[r'$$x_R=\dfrac{%s-%s}{%s}=%s\ \mathrm{m}$$' % (t(M['Mstb'], 1), t(M['Mdst'], 2), t(M['Nv'], 2), t(M['xR'], 3)),
         r'$$e=1{,}90-%s=%s\ \mathrm{m}\ \leq\ \dfrac{3{,}80}{6}=%s\ \mathrm{m}$$' % (t(M['xR'], 4), t(M['e'], 3), t(M['B6'], 3)),
         r'$$\dfrac{N}{B}=\dfrac{%s}{3{,}80}=%s\ \mathrm{kPa}\qquad \dfrac{6\,e}{B}=\dfrac{6\cdot %s}{3{,}80}=%s$$' % (t(M['Nv'], 2), t(M['smed'], 2), t(M['e'], 4), t(6 * M['e'] / M['B'], 4)),
         r'$$\sigma_{max}=%s\cdot(1+%s)=%s\ \mathrm{kPa}\qquad \sigma_{min}=%s\cdot(1-%s)=%s\ \mathrm{kPa}$$' % (t(M['smed'], 2), t(6 * M['e'] / M['B'], 4), t(M['smax'], 1), t(M['smed'], 2), t(6 * M['e'] / M['B'], 4), t(M['smin'], 1))],
    lect='%s kPa en la puntera, el %s %% de la admisible, y %s kPa en el talón. La resultante cae dentro del tercio central: toda la base comprime.' % (n(M['smax'], 1), n(100 * M['smax'] / M['qadm'], 0), n(M['smin'], 1)),
    fa=mf(base=dict(s=[100, 45], real=False, l=['?', '?'], xR=1.5, lx='{x|R} = ?')),
    fd=mf(base=dict(s=[M['smax'], M['smin']], real=True, l=['%s kPa' % n(M['smax'], 1), '%s kPa' % n(M['smin'], 1)], xR=M['xR'], lx='{x|R} = %s m' % n(M['xR'], 3))),
    xd=[dict(t='meter', nom='Presión en la puntera', val=M['smax'], lim=M['qadm'], lv='%s kPa' % n(M['smax'], 1), ll='admisible: 150 kPa')]))

# ------------------------------------------------------------------------------------------------ 7 · armado del alzado
fcd = 20.0; A16 = math.pi * 64; A12 = math.pi * 36
EMA = dict(real=True, h=4.4, pt='%s kPa' % n(M['pa_t'], 1), pq='%s kPa' % n(M['pa_q'], 1), Et='', Eq='')
S.append(paso('m7', 'El armado del alzado',
    r'El alzado es una ménsula empotrada en la zapata. En su arranque, 4,40 m por debajo de la coronación, el momento es máximo: el del triángulo de tierras, ${K_A\,\gamma\,h^3/6}$, más el de la sobrecarga, ${K_A\,q\,h^2/2}$, con ${h = 4{,}40}$ m. '
    r'Se mayora con ${\gamma_E = 1{,}6}$. La sección, por metro de muro, es de 1000 × 400 mm, con ${d = 400 - 50 = 350}$ mm. HA-30, ${f_{cd} = 20}$ N/mm²; B 500 S, ${f_{yd} = 434{,}78}$ N/mm².',
    campos=[F('MEd', 'M_{Ed}', 'kN·m/m', M['MEd'], 1, [(M['Mk'], 'Falta mayorar: $\\gamma_E = 1{,}6$.'),
                                                      (1.6 * M['Mdst'], 'Ese es el momento respecto a la base de la zapata. El alzado mide 4,40 m: arranca en la cara superior de la zapata.'),
                                                      (1.6 * M['Mk_t'], 'Falta el momento de la sobrecarga, $K_A\\,q\\,h^2/2$.'),
                                                      (1.6 * (KA * 19 * 4.4 ** 3 / 3 + M['Mk_q']), 'El triángulo de tierras da $K_A\\,\\gamma\\,h^3/6$: su resultante, $\\tfrac{1}{2}\\,K_A\\,\\gamma\\,h^2$, por su brazo, $h/3$.')]),
            F('x', 'x', 'mm', M['x'], 1, [(0.8 * M['x'], 'Esa es la profundidad del bloque de compresiones, $0{,}8\\,x$. La fibra neutra está en $x$.')]),
            F('As', 'A_s', 'mm²/m', M['As'], 0, [(0.8 * M['x'] * 1000 * fcd / 500, 'Has dividido por $f_{yk}$. La armadura trabaja a $f_{yd} = 434{,}78$ N/mm².'),
                                                 (M['MEd'] * 1e6 / (0.9 * M['d'] * fyd), 'Has usado el brazo aproximado $0{,}9\\,d$, el del modelo de las zapatas. Aquí se pide con el bloque rectangular: equilibrio de fuerzas con la $x$ calculada.')])],
    op=OP('¿Qué armadura vertical va en la cara del trasdós, la de las tierras?',
          ('Ø 12 a 100 mm (%s mm²/m)' % n(A12 / 0.10, 0), 0, 'Ø 12 a 100 mm son %s mm²/m: no llegan a los %s mm²/m de cálculo.' % (n(A12 / 0.10, 0), n(M['As'], 0))),
          ('Ø 16 a 200 mm (%s mm²/m)' % n(A16 / 0.20, 0), 0, 'Ø 16 a 200 mm son %s mm²/m: no llegan a los %s mm²/m de cálculo.' % (n(A16 / 0.20, 0), n(M['As'], 0))),
          ('Ø 16 a 150 mm (%s mm²/m)' % n(A16 / 0.15, 0), 1), chip='Ø 16 a 150 mm en el trasdós'),
    pista=r'$$M_{Ed}=\gamma_E\left(\dfrac{K_A\,\gamma\,h^3}{6}+\dfrac{K_A\,q\,h^2}{2}\right)\qquad \mu=\dfrac{M_{Ed}}{b\,d^2\,f_{cd}}\qquad x=\dfrac{d}{0{,}8}\left(1-\sqrt{1-2\,\mu}\right)\qquad A_s=\dfrac{0{,}8\,x\,b\,f_{cd}}{f_{yd}}$$ Es la misma cuenta de las secciones de hormigón, con $b = 1000$ mm. Pasa el momento a N·mm.',
    sol=[r'$$\dfrac{K_A\,\gamma\,h^3}{6}=\dfrac{%s\cdot 19\cdot 4{,}40^3}{6}=%s\qquad \dfrac{K_A\,q\,h^2}{2}=\dfrac{%s\cdot 10\cdot 4{,}40^2}{2}=%s\ \mathrm{kN\cdot m/m}$$' % (t(KA, 5), t(M['Mk_t'], 2), t(KA, 5), t(M['Mk_q'], 2)),
         r'$$M_{Ed}=1{,}6\cdot(%s+%s)=%s\ \mathrm{kN\cdot m/m}$$' % (t(M['Mk_t'], 2), t(M['Mk_q'], 2), t(M['MEd'], 1)),
         r'$$\mu=\dfrac{%s\cdot 10^6}{1000\cdot 350^2\cdot 20}=%s$$' % (t(M['MEd'], 1), t(M['mu'], 4)),
         r'$$x=\dfrac{350}{0{,}8}\left(1-\sqrt{1-2\cdot %s}\right)=%s\ \mathrm{mm}$$' % (t(M['mu'], 5), t(M['x'], 1)),
         r'$$A_s=\dfrac{0{,}8\cdot %s\cdot 1000\cdot 20}{434{,}78}=%s\ \mathrm{mm^2/m}$$' % (t(M['x'], 2), t(M['As'], 0))],
    lect='Con Ø 16 a 150 mm, el momento resistente es %s kN·m/m: la sección trabaja al %s %%. La mínima, %s mm²/m, queda por debajo, y la fibra neutra, muy lejos del límite, 0,617 · 350 = 216 mm. '
         'Esta armadura va en la cara de las tierras, que es la que tracciona.' % (n(M['MRd'], 1), n(100 * M['MEd'] / M['MRd'], 0), n(M['Asmin'], 0)),
    fa=mf(emp=dict(real=False, h=4.4, pt='?', pq='?', Et='', Eq=''), alz=True, tot=['{M|Ed} = ?']),
    fd=mf(emp=EMA, alz=True, tot=['{M|Ed} = %s kN·m/m · {A|s} = %s mm²/m' % (n(M['MEd'], 1), n(M['As'], 0)), 'Ø 16 a 150 mm en el trasdós'])))

EJ.append(dict(id='msim', tipo='Muro', titulo='Problema 3 · Un muro en ménsula con sobrecarga', lema='3 puntos · 30 minutos', pts=3,
    enun=['Muro en ménsula de 5,00 m de altura total: alzado de 4,40 × 0,40 m sobre una zapata de 3,80 × 0,60 m, con 0,80 m de puntera y 2,60 m de talón.',
          'Relleno seco, con una sobrecarga de 10 kPa en coronación: γ = 19 kN/m³ y φ′ = 32°.',
          'Terreno de apoyo: φ′ = 36°, sin cohesión. Presión admisible: 150 kPa (0,15 MPa). No se permiten despegues.',
          r'Hormigón HA-30, de 25 kN/m³, y acero B 500 S. Coeficientes del DB SE-C: vuelco 0,9 y 1,8; deslizamiento 1,5; efectos para armar, $\gamma_E = 1{,}6$. Recubrimiento mecánico: 50 mm.'],
    nota='Los empujes se calculan en la vertical del final del talón, hasta la base de la zapata. No se cuenta el empuje pasivo delante de la puntera ni el peso de la sobrecarga sobre el talón.',
    pide='Empujes, vuelco, deslizamiento, presiones en la base y armadura del alzado en su arranque.',
    fig=mf(dims=True),
    pasos=S,
    fin=dict(titulo='El muro vale: manda el deslizamiento, al %s %%' % n(100 * M['r_desl'], 0),
             filas=[['Empuje', '%s kN/m: %s de tierras y %s de la sobrecarga' % (n(M['T'], 1), n(M['Et'], 1), n(M['Eq'], 1))],
                    ['Vuelco', '%s frente a %s kN·m/m: al %s %%' % (n(1.8 * M['Mdst'], 1), n(0.9 * M['Mstb'], 1), n(100 * M['r_vuelco'], 0))],
                    ['Deslizamiento', '%s frente a %s kN/m: al %s %%' % (n(M['T'], 1), n(M['Rd'], 1), n(100 * M['r_desl'], 0))],
                    ['Presiones en la base', '%s y %s kPa: el %s %% de la admisible, sin despegue' % (n(M['smax'], 1), n(M['smin'], 1), n(100 * M['smax'] / M['qadm'], 0))],
                    ['Alzado', '%s kN·m/m en el arranque: %s mm²/m, Ø 16 a 150 mm en el trasdós' % (n(M['MEd'], 1), n(M['As'], 0))]],
             idea='Un muro son tres problemas seguidos: el equilibrio (vuelco y deslizamiento), el terreno (presiones) y el hormigón (armado). En el examen, en ese orden.',
             fig=mf(emp=EMP, pesos=PES, base=dict(s=[M['smax'], M['smin']], real=True, l=['%s kPa' % n(M['smax'], 1), '%s kPa' % n(M['smin'], 1)], xR=M['xR'], lx=None))),
    grupo='sim'))

# =====================================================================================================================
GRUPOS = [dict(id='sim', titulo='Simulacro de examen: una zapata, un pilote y un muro', pano='panoramaSim', rot=['Zapata', 'Pilote', 'Muro'], pids=['zsim', 'psim', 'msim'],
               texto='Tres problemas como los del examen, de 30 minutos cada uno. Resuélvelos en papel, con calculadora, y usa la página para comprobar cada resultado antes de seguir. '
                     'Cada paso que resuelvas por tu cuenta suma; los que necesiten ver la solución no puntúan.')]
HOW = ['Trabaja como en el examen: enunciado, papel y calculadora. Escribe cada resultado en su casilla y pulsa «Comprobar». Vale la coma o el punto decimal.',
       'Si no coincide, la página intenta decirte en qué te has equivocado. Tienes una pista con las fórmulas en cada paso y, tras dos intentos, la solución.',
       'Un paso resuelto por tu cuenta puntúa, aunque hayas necesitado varios intentos o la pista. Si miras la solución, ese paso no puntúa.',
       'Cada paso resuelto te deja los valores con los que seguir: un error no se arrastra. Tu avance se guarda en este navegador.']
DOC = dict(titulo='Simulacro de examen', sub='Cimentaciones y muros', curso='Estructuras y Construcciones Industriales, 4.º de GITI. Universidad de Alcalá, curso 2026/27. Simulacro del 10 de diciembre de 2026.',
           grupos=GRUPOS, ejercicios=EJ, how=HOW, nota=True)
if __name__ == '__main__':
    json.dump(DOC, open(os.path.join(HERE, 'content.json'), 'w'), ensure_ascii=False, indent=1)
    for ex in DOC['ejercicios']:
        nc = sum(len(p['campos']) for p in ex['pasos']); no = sum(1 for p in ex['pasos'] if p['op']); ne = sum(len(c['errs']) for p in ex['pasos'] for c in p['campos'])
        print('%-6s %d pasos, %d casillas, %d preguntas, %d errores típicos' % (ex['id'], len(ex['pasos']), nc, no, ne))
        for p in ex['pasos']:
            print('   ', p['id'], ' | '.join('%s=%s%s (±%s)' % (c['id'], n(c['v'], c['d']), (' ' + c['u']) if c['u'] else '', n(c['tol'], 3)) for c in p['campos']))
