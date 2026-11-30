# -*- coding: utf-8 -*-
"""Guion de los tres ejercicios de secciones de hormigón (dimensionar, armadura de compresión y comprobar).
Todos los números salen de prac/res_horm.json: son los resultados auditados de la clase práctica de hormigón
(P1 caso 1, P4 y P6). Aquí no se teclea ningún resultado. Lo llama content.py, que le pasa sus ayudas."""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
RH = json.load(open(os.path.join(HERE, '..', 'prac', 'res_horm.json')))
MAT, D, C, K = RH['mat'], RH['D'], RH['C'], RH['K']
fcd, fyd, fck, fyk = MAT['fcd'], MAT['fyd'], MAT['fck'], MAT['fyk']
XI, MULIM, EYD = MAT['xi_lim'], MAT['mu_lim'], MAT['eyd_pm']
A = lambda phi, k=1: k * math.pi * phi ** 2 / 4


def ejercicios(n, t, F, OP, paso):
    def sf(**k):
        d = dict(t='sec'); d.update(k); return d
    def meter(nom, val, lim, lv, ll):
        return dict(t='meter', nom=nom, val=val, lim=lim, lv=lv, ll=ll)
    PM = r'\ \text{‰}'

    # =================================================================================================================
    # 1 · DIMENSIONAR (P1, caso 1): sección de 250 × 350 con axil y momento
    # =================================================================================================================
    b, h, d, r = D['b'], D['h'], D['d'], D['r']; N, M = D['N'], D['M']; Ms, mu = D['Ms'], D['mu']
    y, x, es = D['y'], D['x'], D['es_pm']; Fc, As = D['Fc_kN'], D['As']; Asr = D['As_real']
    xr, MRd = D['x_r'], D['MRd']; Fcr, Fsr = D['Fc_r'], D['Fs_r']
    B1 = dict(b=b, h=h, d=d)
    EXT1 = dict(N='{N|Ed} = 10 kN', M='{M|Ed} = 100 kN·m')
    S = []
    S.append(paso('d1', 'Resistencias de cálculo y canto útil',
        'Antes de nada, los tres números que se usan en todo el ejercicio: las resistencias de cálculo de los dos materiales y el canto útil.',
        campos=[F('fcd', 'f_{cd}', 'N/mm²', fcd, 1, [(fck, r'Esa es la resistencia característica. La de cálculo se obtiene dividiendo por $\gamma_c = 1{,}5$.'),
                                                     (fck / 1.15, r'Has dividido por 1,15, que es el coeficiente del acero. El del hormigón es $\gamma_c = 1{,}5$.'),
                                                     (0.85 * fck / 1.5, r'¿Has aplicado 0,85? En el Código Estructural, $\alpha_{cc} = 1$ con carácter general.')]),
                F('fyd', 'f_{yd}', 'N/mm²', fyd, 1, [(fyk, r'Ese es el límite elástico característico. El de cálculo se obtiene dividiendo por $\gamma_s = 1{,}15$.'),
                                                     (fyk / 1.5, r'Has dividido por 1,5, que es el coeficiente del hormigón. El del acero es $\gamma_s = 1{,}15$.'),
                                                     (fyk / 1.10, r'Has dividido por 1,10. En el Código Estructural, $\gamma_s = 1{,}15$.')]),
                F('d', 'd', 'mm', d, 0, [(h, 'Ese es el canto total. El canto útil llega solo hasta el centro de la armadura: hay que restar el recubrimiento mecánico.'),
                                         (b - r, r'Has restado el recubrimiento del ancho. El canto útil se mide en el canto: $h$ menos el recubrimiento mecánico.'),
                                         (h - 2 * r, 'Has restado el recubrimiento dos veces. Solo hay armadura en la cara inferior: se resta una vez.')])],
        pista=r'$$f_{cd}=\dfrac{f_{ck}}{\gamma_c}\qquad f_{yd}=\dfrac{f_{yk}}{\gamma_s}\qquad d=h-r$$ HA-30: $f_{ck} = 30$ N/mm². B 500 S: $f_{yk} = 500$ N/mm². Coeficientes: 1,5 y 1,15.',
        sol=[r'$$f_{cd}=\dfrac{30}{1{,}5}=%s\ \mathrm{N/mm^2}$$' % t(fcd, 1),
             r'$$f_{yd}=\dfrac{500}{1{,}15}=%s\ \mathrm{N/mm^2}$$' % t(fyd, 1),
             r'$$d=350-50=%s\ \mathrm{mm}$$' % t(d, 0)],
        lect='El acero empieza a ceder cuando se alarga un %s ‰. Ese número decide más adelante si la armadura trabaja a tope.' % n(EYD, 2),
        fa=sf(dims=True, dd='{d} = ?', u1='{A|s}', **B1),
        fd=sf(dims=True, dd='{d} = %s mm' % n(d, 0), u1='{A|s}', **B1)))

    S.append(paso('d2', 'El momento se lleva a la armadura',
        'El axil actúa en el centro de la sección. Para que la única incógnita sea el bloque comprimido, los momentos se toman en la armadura de tracción.',
        campos=[F('Ms', 'M_s', 'kN·m', Ms, 2, [(M, r'Ese es $M_{Ed}$. Falta sumar el momento del axil respecto a la armadura.'),
                                                (M - N * (d - h / 2) / 1e3, 'El axil es de compresión: respecto a la armadura, su momento se suma al de cálculo.'),
                                                (M + N * d / 1e3, r'Has usado $d$ como brazo del axil. El axil está en el centro de la sección: hasta la armadura hay $d - h/2$.')], rel=0.003)],
        pista=r'$$M_s=M_{Ed}+N_{Ed}\left(d-\dfrac{h}{2}\right)$$ Con el brazo en metros, el resultado sale en kN·m.',
        sol=[r'$$d-\dfrac{h}{2}=300-\dfrac{350}{2}=%s\ \mathrm{mm}$$' % t(d - h / 2, 0),
             r'$$M_s=100+10\cdot 0{,}125=%s\ \mathrm{kN{\cdot}m}$$' % t(Ms, 2)],
        lect='Aquí el axil apenas cambia el momento: poco más de un 1 %. Con axiles grandes, este paso es el que más pesa.',
        fa=sf(u1='{A|s}', ext=dict(e='?', Ms='{M|s} = ?', **EXT1), **B1),
        fd=sf(u1='{A|s}', ext=dict(e='%s mm' % n(d - h / 2, 0), Ms='{M|s} = %s kN·m' % n(Ms, 2), **EXT1), **B1)))

    S.append(paso('d3', '¿Basta con armadura de tracción?',
        r'El momento reducido compara lo que se pide a la sección con lo que puede dar el hormigón. Si no pasa de $\mu_{lim} = 0{,}372$, basta con armadura de tracción.',
        campos=[F('mu', r'\mu', '', mu, 3, [(M * 1e6 / (b * d ** 2 * fcd), r'Has usado $M_{Ed}$. El momento que cuenta es el llevado a la armadura, $M_s$.'),
                                            (Ms * 1e6 / (b * h ** 2 * fcd), r'Has usado el canto total $h$. En el momento reducido va el canto útil $d$.'),
                                            (Ms * 1e6 / (b * d ** 2 * fck), r'Has usado $f_{ck}$. Va la resistencia de cálculo, $f_{cd} = 20$ N/mm².'),
                                            (0.23, 'Da un decimal más. Con dos, el redondeo se arrastra al resto del ejercicio.'),
                                            (0.22, 'Da un decimal más. Con dos, el redondeo se arrastra al resto del ejercicio.')], rel=0.005)],
        op=OP('¿Hace falta armadura de compresión?',
              (r'No: $\mu \le \mu_{lim}$', True),
              (r'Sí: $\mu > \mu_{lim}$', False, 'Compara los dos números: 0,225 es menor que 0,372.'),
              chip='Basta con armadura de tracción'),
        pista=r'$$\mu=\dfrac{M_s}{b\,d^2 f_{cd}}$$ Con $M_s$ en N·mm (kN·m por $10^6$) y las longitudes en mm.',
        sol=[r'$$\mu=\dfrac{101{,}25\cdot 10^{6}}{250\cdot 300^{2}\cdot 20}=%s$$' % t(mu, 3),
             '0,225 no pasa de 0,372: la fibra neutra quedará por encima de su límite y el acero plastificará. No hace falta armadura de compresión.'],
        lect='La sección usa el %s %% del momento que el hormigón puede dar con la fibra neutra en su límite.' % n(100 * mu / MULIM, 0),
        fa=sf(u1='{A|s}', ext=dict(e='%s mm' % n(d - h / 2, 0), Ms='{M|s} = %s kN·m' % n(Ms, 2), **EXT1), **B1),
        fd=sf(u1='{A|s}', ext=dict(e='%s mm' % n(d - h / 2, 0), Ms='{M|s} = %s kN·m' % n(Ms, 2), **EXT1), **B1),
        xd=[meter('Momento reducido frente a su límite', mu, MULIM, 'μ = %s' % n(mu, 3), 'límite: %s' % n(MULIM, 3))]))

    S.append(paso('d4', 'El bloque comprimido y la fibra neutra',
        r'Del equilibrio de momentos en la armadura sale la profundidad del bloque de compresiones, $\lambda x$. La fibra neutra está más abajo: el bloque solo ocupa el 80 % de la zona comprimida.',
        campos=[F('y', r'\lambda x', 'mm', y, 1, [(d * (1 - math.sqrt(1 - mu)), r'Falta el 2 dentro de la raíz: $\sqrt{1-2\mu}$.'),
                                                 (x, r'Esa es la fibra neutra, $x$. Aquí se pide la profundidad del bloque, $\lambda x = 0{,}8\,x$.'),
                                                 (h * (1 - math.sqrt(1 - 2 * mu)), r'Has usado el canto total $h$. Va el canto útil $d$.')]),
                F('x', 'x', 'mm', x, 1, [(y * 0.8, r'Has multiplicado por 0,8. La fibra neutra es más profunda que el bloque: $x = \lambda x/0{,}8$.'),
                                         (y, r'Esa es la profundidad del bloque. La fibra neutra es $x = \lambda x/0{,}8$.')]),
                F('es', r'\varepsilon_s', '‰', es, 2, [(3.5 * x / (d - x), r'Está al revés. El 3,5 ‰ está en la fibra superior, a $x$ de la fibra neutra; el acero está a $d - x$.'),
                                                        (3.5 * (h - x) / x, r'Has medido hasta el fondo de la sección. El acero está a $d$, no a $h$.'),
                                                        (3.5 * d / x, r'Esa proporción da la deformación a una distancia $d$ de la fibra neutra. El acero está a $d - x$.')])],
        op=OP('¿Plastifica el acero?',
              ('Sí: se alarga más del 2,17 ‰', True),
              ('No: se alarga menos del 2,17 ‰', False, 'Compara: 7,34 ‰ es más del triple del 2,17 ‰ del límite elástico.'),
              ('No se puede saber sin las barras', False, 'El alargamiento sale del plano de deformaciones, y el plano ya está fijado por la fibra neutra.'),
              chip='El acero plastifica'),
        pista=r'$$\lambda x=d\left(1-\sqrt{1-2\mu}\right)\qquad x=\dfrac{\lambda x}{0{,}8}\qquad \varepsilon_s=3{,}5\,\dfrac{d-x}{x}$$',
        sol=[r'$$\lambda x=300\cdot\left(1-\sqrt{1-2\cdot 0{,}225}\right)=%s\ \mathrm{mm}$$' % t(y, 2),
             r'$$x=\dfrac{77{,}51}{0{,}8}=%s\ \mathrm{mm}$$' % t(x, 2),
             r'$$\varepsilon_s=3{,}5\cdot\dfrac{300-96{,}89}{96{,}89}=%s%s$$' % (t(es, 2), PM),
             r'También vale comparar profundidades: $x/d = %s \le 0{,}617$.' % t(D['x_d'], 3)],
        lect='La fibra neutra queda al %s %% del canto útil. Mientras no pase del 61,7 %%, el acero plastifica.' % n(100 * D['x_d'], 0),
        fa=sf(u1='{A|s}', x=x, lx='{x} = ?', eps=dict(c='3,5 ‰', s1='{ε|s} = ?'), **B1),
        fd=sf(u1='{A|s}', x=x, lx='{x} = %s mm' % n(x, 1), eps=dict(c='3,5 ‰', s1='{ε|s} = %s ‰' % n(es, 2)), **B1)))

    S.append(paso('d5', 'Fuerzas y armadura',
        r'El hormigón empuja con $F_c$. La armadura tiene que equilibrarlo, descontando el axil que ya comprime la sección.',
        campos=[F('Fc', 'F_c', 'kN', Fc, 1, [(fcd * b * x / 1e3, r'Has usado la fibra neutra $x$. El bloque de compresiones solo llega hasta $\lambda x = 77{,}5$ mm.'),
                                             (fck * b * y / 1e3, r'Has usado $f_{ck}$. Va $f_{cd} = 20$ N/mm².'),
                                             (fcd * b * y * 0.8 / 1e3, r'Has aplicado 0,8 dos veces: $\lambda x$ ya es la profundidad del bloque.')]),
                F('As', 'A_s', 'mm²', As, 0, [(Fc * 1e3 / fyd, r'Falta descontar el axil: la armadura solo equilibra $F_c - N_{Ed}$.'),
                                              ((Fc + N) * 1e3 / fyd, 'El axil de compresión ayuda a la armadura: se resta, no se suma.'),
                                              ((Fc - N) * 1e3 / fyk, r'Has usado $f_{yk}$. Va $f_{yd} = 434{,}8$ N/mm².')])],
        pista=r'$$F_c=f_{cd}\,b\,\lambda x\qquad A_s=\dfrac{F_c-N_{Ed}}{f_{yd}}$$ Con las fuerzas en N, el área sale en mm².',
        sol=[r'$$F_c=20\cdot 250\cdot 77{,}514\cdot 10^{-3}=%s\ \mathrm{kN}$$' % t(Fc, 1),
             r'$$A_s=\dfrac{(387{,}57-10)\cdot 10^{3}}{434{,}78}=%s\ \mathrm{mm^2}$$' % t(As, 0)],
        lect='Sin el axil harían falta %s mm². Los 10 kN de compresión ahorran un %s %% de acero.' % (n(Fc * 1e3 / fyd, 0), n(100 * (1 - As / (Fc * 1e3 / fyd)), 0)),
        fa=sf(u1='{A|s} = ?', x=x, blk='{λx} = %s mm' % n(y, 1), F=dict(c='{F|c} = ?', s1='{F|s} = ?', N='{N|Ed} = 10 kN'), **B1),
        fd=sf(u1='{A|s} = %s mm²' % n(As, 0), x=x, blk='{λx} = %s mm' % n(y, 1),
              F=dict(c='{F|c} = %s kN' % n(Fc, 1), s1='{F|s} = %s kN' % n(Fc - N, 1), N='{N|Ed} = 10 kN'), **B1)))

    a3 = D['libre']; cl = r - 10
    S.append(paso('d6', 'Barras',
        'El área de cálculo se convierte en barras: Ø 16 = 201,1 mm², Ø 20 = 314,2 mm² y Ø 25 = 490,9 mm². Tienen que cubrirla y caber en una capa. '
        'Entre dos barras debe quedar libre, como mínimo, el mayor de tres valores: el diámetro, el árido más 5 mm y 20 mm.',
        campos=[F('Asr', 'A_{s,real}', 'mm²', Asr, 1, [(A(20), 'Esa es el área de una barra. Son tres.'),
                                                      (A(16, 3), 'Eso son 3 Ø 16. Se colocan barras de 20 mm.'),
                                                      (3 * math.pi * 20 ** 2, r'Falta dividir por 4: el área de una barra es $\pi\,\phi^2/4$.')]),
                F('a', 'a', 'mm', a3, 1, [((b - 3 * 20) / 2, 'Faltan los recubrimientos laterales: de cada borde a la cara de la barra hay 40 mm.'),
                                          ((b - 2 * cl - 3 * 20) / 3, 'Entre tres barras hay dos huecos, no tres.'),
                                          ((b - 2 * r - 3 * 20) / 2, 'Los 50 mm van hasta el centro de la barra. Hasta su cara hay 50 − 10 = 40 mm.')])],
        op=OP('¿Qué barras colocas en la cara inferior?',
              ('2 Ø 20', False, 'No llega: 2 Ø 20 son 628 mm², menos que los 868 mm² necesarios.'),
              ('3 Ø 20', True),
              ('4 Ø 16', False, 'No llega: 4 Ø 16 son 804 mm², menos que los 868 mm² necesarios.'),
              ('5 Ø 16', False, 'Cubren el área, pero no caben en una capa: entre barras quedarían %s mm y hacen falta 25 mm.' % n((b - 2 * (r - 8) - 5 * 16) / 4, 1)),
              chip='3 Ø 20'),
        pista=r'El área de una barra es $\pi\,\phi^2/4$. Distancia libre entre barras: $$a=\dfrac{b-2\,c_{lat}-n\,\phi}{n-1}$$ $c_{lat}$ va del borde a la cara de la barra de esquina: con Ø 20, 50 − 10 = 40 mm.',
        sol=[r'$$A_{s,real}=3\cdot\dfrac{\pi\cdot 20^{2}}{4}=%s\ \mathrm{mm^2}\geq 868\ \mathrm{mm^2}$$' % t(Asr, 1),
             r'$$a=\dfrac{250-2\cdot 40-3\cdot 20}{3-1}=%s\ \mathrm{mm}\geq 25\ \mathrm{mm}$$' % t(a3, 0),
             'Hacen falta 25 mm: el mayor entre el diámetro (20 mm), el árido más 5 mm (25 mm) y el mínimo de 20 mm.'],
        lect='Se coloca un %s %% más de acero del necesario. Con barras, el área nunca sale justa.' % n(100 * D['exceso'], 0),
        fa=sf(u1='{A|s} = %s mm²' % n(As, 0), **B1),
        fd=sf(n1=3, f1=20, l1='3 Ø 20', a='{a} = %s mm' % n(a3, 0), **B1)))

    S[-1]['op1'] = True                                  # primero se eligen las barras; después, su área y la distancia libre
    W, z, ffl, Amin = D['W'], D['z'], D['fctm_fl'], D['As_min']; Amax = 0.04 * b * h
    S.append(paso('d7', 'Armadura mínima y máxima',
        'La armadura tiene dos límites. Uno por abajo, para que la sección no rompa de golpe al fisurarse. Otro por arriba. El Código Estructural fija los dos.',
        campos=[F('ffl', 'f_{ctm,fl}', 'N/mm²', ffl, 3, [(MAT['fctm'], r'Esa es $f_{ctm}$. En flexión se usa la resistencia a flexotracción, que depende del canto: $(1{,}6 - h/1000)\,f_{ctm}$.'),
                                                        ((1.6 - d / 1000) * MAT['fctm'], r'Has usado el canto útil. En esta fórmula va el canto total $h$.'),
                                                        ((1.6 - h / 1e6) * MAT['fctm'], r'El canto va en mm: $h/1000 = 0{,}35$.')]),
                F('Amin', 'A_{s,min}', 'mm²', Amin, 0, [(W / z * MAT['fctm'] / fyd, r'Has usado $f_{ctm}$. Va la resistencia a flexotracción, $f_{ctm,fl} = 3{,}625$ N/mm².'),
                                                       (W / d * ffl / fyd, r'Has usado $d$ como brazo. El Código toma $z = 0{,}8\,h = 280$ mm.'),
                                                       (b * h ** 2 / 12 / z * ffl / fyd, r'El módulo resistente de un rectángulo es $b\,h^2/6$.')]),
                F('Amax', 'A_{s,max}', 'mm²', Amax, 0, [(0.04 * b * d, r'Has usado el canto útil. El área de hormigón es la de la sección completa: $b\,h$.'),
                                                       (0.004 * b * h, 'El límite es el 4 % del área de hormigón, no el 4 ‰.')])],
        pista=r'$$f_{ctm,fl}=\left(1{,}6-\dfrac{h}{1000}\right)f_{ctm}\qquad A_{s,min}=\dfrac{W}{z}\,\dfrac{f_{ctm,fl}}{f_{yd}}\qquad A_{s,max}=0{,}04\,A_c$$ Con $h$ en mm, $W = b\,h^2/6$, $z = 0{,}8\,h$ y $f_{ctm} = 2{,}9$ N/mm² para HA-30.',
        sol=[r'$$f_{ctm,fl}=\left(1{,}6-\dfrac{350}{1000}\right)\cdot 2{,}9=%s\ \mathrm{N/mm^2}$$' % t(ffl, 3),
             r'$$W=\dfrac{250\cdot 350^{2}}{6}=5{,}104\cdot 10^{6}\ \mathrm{mm^3}\qquad z=0{,}8\cdot 350=%s\ \mathrm{mm}$$' % t(z, 0),
             r'$$A_{s,min}=\dfrac{5{,}104\cdot 10^{6}}{280}\cdot\dfrac{3{,}625}{434{,}78}=%s\ \mathrm{mm^2}$$' % t(Amin, 0),
             r'$$A_{s,max}=0{,}04\cdot 250\cdot 350=%s\ \mathrm{mm^2}$$' % t(Amax, 0),
             'Los 942,5 mm² colocados quedan entre los dos límites.'],
        lect='La mínima es la que resiste el momento que fisura la sección. Con menos acero, la viga rompería al aparecer la primera fisura.',
        fa=sf(n1=3, f1=20, l1='3 Ø 20', dims=True, **B1),
        fd=sf(n1=3, f1=20, l1='3 Ø 20', dims=True, **B1),
        xd=[meter('Armadura colocada frente a la máxima', Asr, Amax, '%s mm²' % n(Asr, 1), 'máximo: %s mm²' % n(Amax, 0))]))

    yr = 0.8 * xr
    S.append(paso('d8', 'Comprobación con las barras colocadas',
        'Con 3 Ø 20 hay más acero del calculado y el equilibrio cambia: la fibra neutra baja un poco. Se rehace con el área real y se toman momentos en el centro de la sección, que es donde actúa el axil.',
        campos=[F('xr', 'x', 'mm', xr, 1, [(x, 'Esa es la fibra neutra del dimensionamiento. Con 942,5 mm² en lugar de 868 mm², el bloque tiene que crecer.'),
                                           (Asr * fyd / (0.8 * fcd * b), r'Falta el axil: el hormigón equilibra $N_{Ed} + F_s$.'),
                                           ((N * 1e3 + Asr * fyd) / (fcd * b), r'Eso es $\lambda x$, la profundidad del bloque. La fibra neutra es $x = \lambda x/0{,}8$.')]),
                F('MRd', 'M_{Rd}', 'kN·m', MRd, 1, [(Fcr * (d - yr / 2) / 1e3, r'Ese es el momento respecto a la armadura. Para compararlo con $M_{Ed}$ hay que tomarlo en el centro de la sección: réstale $N_{Ed}\,(d - h/2)$.'),
                                                    (Fsr * (d - yr / 2) / 1e3, r'Has tomado $F_s$ por el brazo hasta el bloque, como si no hubiera axil. Con axil, $F_c$ y $F_s$ no son iguales.'),
                                                    (Fcr * (h / 2 - xr / 2) / 1e3 + Fsr * (d - h / 2) / 1e3, r'El centro del bloque está a $\lambda x/2$ de la fibra superior, no a $x/2$.')], rel=0.005)],
        op=OP('¿Vale la sección con 3 Ø 20?',
              (r'Sí: $M_{Rd} \ge M_{Ed}$', True),
              (r'No: $M_{Rd} < M_{Ed}$', False, 'Compara: 107,1 kN·m es más que los 100 kN·m de cálculo.'),
              chip='Vale: 107,1 ≥ 100 kN·m'),
        pista=r'$$F_s=A_{s,real}\,f_{yd}\qquad F_c=N_{Ed}+F_s\qquad x=\dfrac{F_c}{\lambda\,f_{cd}\,b}$$ $$M_{Rd}=F_c\left(\dfrac{h}{2}-\dfrac{\lambda x}{2}\right)+F_s\left(d-\dfrac{h}{2}\right)$$',
        sol=[r'$$F_s=942{,}48\cdot 434{,}78\cdot 10^{-3}=%s\ \mathrm{kN}\qquad F_c=10+409{,}8=%s\ \mathrm{kN}$$' % (t(Fsr, 1), t(Fcr, 1)),
             r'$$x=\dfrac{419{,}77\cdot 10^{3}}{0{,}8\cdot 20\cdot 250}=%s\ \mathrm{mm}$$' % t(xr, 1),
             r'$$\dfrac{h}{2}-\dfrac{\lambda x}{2}=175-\dfrac{0{,}8\cdot 104{,}94}{2}=%s\ \mathrm{mm}$$' % t(h / 2 - yr / 2, 2),
             r'$$\begin{aligned}M_{Rd}&=419{,}77\cdot 133{,}02\cdot 10^{-3}\\&\quad+409{,}77\cdot 125\cdot 10^{-3}\\&=%s\ \mathrm{kN{\cdot}m}\end{aligned}$$' % t(MRd, 1),
             r'$M_{Ed}/M_{Rd} = 100/107{,}1 = %s$: la sección trabaja al %s %%.' % (t(D['aprov'], 2), n(100 * D['aprov'], 0))],
        lect='Y el acero sigue plastificando: con la fibra neutra en 104,9 mm se alarga un %s ‰.' % n(D['es_r_pm'], 2),
        fa=sf(n1=3, f1=20, l1='3 Ø 20', x=xr, blk='{λx} = ?', F=dict(c='{F|c} = ?', s1='{F|s} = ?', N='{N|Ed} = 10 kN'), **B1),
        fd=sf(n1=3, f1=20, l1='3 Ø 20', x=xr, blk='{λx} = %s mm' % n(yr, 1),
              F=dict(c='{F|c} = %s kN' % n(Fcr, 1), s1='{F|s} = %s kN' % n(Fsr, 1), N='{N|Ed} = 10 kN'), **B1),
        xd=[meter('Momento de cálculo frente al resistente', M, MRd, '100 kN·m', 'resiste: %s kN·m' % n(MRd, 1))]))

    DIM = dict(id='dimensionar', grupo='horm', tipo='Dimensionar', titulo='Una sección con axil y momento', lema='¿Cuánta armadura necesita y con qué barras se arma?',
        enun=['Sección rectangular de 250 × 350 mm. Recubrimiento mecánico de 50 mm: de la cara inferior al centro de la armadura.',
              r'Esfuerzos de cálculo: $N_{Ed} = 10$ kN de compresión y $M_{Ed} = 100$ kN·m.',
              'Hormigón HA-30 y acero B 500 S. Árido de 20 mm.',
              r'Bloque rectangular de compresiones, con $\lambda = 0{,}8$, y acero con rama horizontal.'],
        nota='Los esfuerzos ya son de cálculo: no hay que mayorar nada.',
        pide='Armadura de tracción, barras que caben en el ancho y comprobación de la sección con las barras colocadas.',
        fig=sf(dims=True, u1='{A|s} = ?', ext=dict(**EXT1), **B1),
        pasos=S,
        fin=dict(titulo='3 Ø 20, y la sección trabaja al %s %%' % n(100 * D['aprov'], 0),
                 filas=[['Armadura de cálculo', '%s mm²' % n(As, 0)],
                        ['Barras', '3 Ø 20: %s mm², con %s mm libres entre barras' % (n(Asr, 1), n(a3, 0))],
                        ['Límites', 'Entre %s y %s mm²' % (n(Amin, 0), n(Amax, 0))],
                        ['Momento resistente', '%s kN·m frente a 100: al %s %%' % (n(MRd, 1), n(100 * D['aprov'], 0))]],
                 idea='Se dimensiona con el área de cálculo, pero se comprueba con las barras que de verdad se colocan.',
                 fig=S[7]['fig']['d']))

    # =================================================================================================================
    # 2 · ARMADURA DE COMPRESIÓN (P4): viga plana de 500 × 300 con 260 kN·m
    # =================================================================================================================
    b, h, d, d2 = C['b'], C['h'], C['d'], C['d2']; M = C['MEd']; mu = M * 1e6 / (b * d ** 2 * fcd)
    xl, Fl, Ml, dM = C['x_lim'], C['Fc_lim'], C['M_lim'], C['dM']; e2 = C['es2_pm']; A2, A1, A1l = C['As2'], C['As1'], C['As1_lim']
    A1r, A2r = C['As1_r'], C['As2_r']; T1, T2 = C['t1'], C['t2']; xc = T2['x']; MRd = T2['MRd']; SOLO = C['solo']
    B2 = dict(b=b, h=h, d=d, d2=d2)
    BR = dict(n1=7, f1=25, l1='7 Ø 25', n2=3, f2=16, l2='3 Ø 16')
    V = []
    V.append(paso('c1', '¿Basta con armadura de tracción?',
        'Se empieza como siempre: el momento reducido dice si el hormigón puede con el momento sin que la fibra neutra pase de su límite.',
        campos=[F('mu', r'\mu', '', mu, 3, [(M * 1e6 / (b * h ** 2 * fcd), r'Has usado el canto total $h$. Va el canto útil $d = 250$ mm.'),
                                            (M * 1e6 / (b * d ** 2 * fck), r'Has usado $f_{ck}$. Va $f_{cd} = 20$ N/mm².'),
                                            (M * 1e6 / (h * d ** 2 * fcd), r'Has puesto el canto como ancho. En esta viga, $b = 500$ mm.')])],
        op=OP('¿Hace falta armadura de compresión?',
              (r'Sí: $\mu > \mu_{lim} = 0{,}372$', True),
              (r'No: $\mu \le \mu_{lim} = 0{,}372$', False, 'Compara los dos números: 0,416 es mayor que 0,372.'),
              chip='Hace falta armadura de compresión'),
        pista=r'$$\mu=\dfrac{M_{Ed}}{b\,d^2 f_{cd}}$$ Sin axil, el momento no cambia al llevarlo a la armadura. Con $M_{Ed}$ en N·mm.',
        sol=[r'$$\mu=\dfrac{260\cdot 10^{6}}{500\cdot 250^{2}\cdot 20}=%s$$' % t(mu, 3),
             '0,416 pasa de 0,372. Armando solo a tracción, la fibra neutra bajaría de su límite y el acero no llegaría a plastificar.'],
        lect='Solo con armadura de tracción harían falta %s mm² de acero trabajando a %s N/mm²: mucho acero mal aprovechado y una rotura sin aviso.' % (n(SOLO['As'], 0), n(SOLO['ss'], 0)),
        fa=sf(dims=True, u1='{A|s1} = ?', u2='{A|s2} = ?', ext=dict(M='{M|Ed} = 260 kN·m'), **B2),
        fd=sf(dims=True, u1='{A|s1} = ?', u2='{A|s2} = ?', ext=dict(M='{M|Ed} = 260 kN·m'), **B2),
        xd=[meter('Momento reducido frente a su límite', mu, MULIM, 'μ = %s' % n(mu, 3), 'límite: %s' % n(MULIM, 3))]))

    yl = 0.8 * xl
    V.append(paso('c2', 'Lo que da el hormigón',
        r'Se fija la fibra neutra en su límite. Con ella, el hormigón da su fuerza máxima y un momento, $M_{lim}$, respecto a la armadura de tracción.',
        campos=[F('xl', 'x_{lim}', 'mm', xl, 1, [(XI * h, r'Has usado el canto total. El límite se mide sobre el canto útil: $0{,}617\,d$.'),
                                                 (yl, r'Eso es la profundidad del bloque, $\lambda\,x_{lim}$. La fibra neutra límite es $0{,}617\,d$.')]),
                F('Fl', 'F_{c,lim}', 'kN', Fl, 1, [(fcd * b * xl / 1e3, r'Falta el 0,8: el bloque de compresiones llega hasta $\lambda\,x_{lim}$, no hasta $x_{lim}$.'),
                                                   (fck * b * yl / 1e3, r'Has usado $f_{ck}$. Va $f_{cd} = 20$ N/mm².'),
                                                   (fcd * h * yl / 1e3, r'Has usado el canto como ancho. El bloque ocupa todo el ancho: $b = 500$ mm.')]),
                F('Ml', 'M_{lim}', 'kN·m', Ml, 1, [(Fl * (d - xl / 2) / 1e3, r'El centro del bloque está a $\lambda\,x_{lim}/2$ de la fibra superior, no a $x_{lim}/2$.'),
                                                   (Fl * d / 1e3, r'Falta restar la mitad del bloque: el brazo es $d - \lambda\,x_{lim}/2$.'),
                                                   (Fl * (h - yl / 2) / 1e3, r'Has medido el brazo desde el fondo de la sección. Va desde la armadura: $d - \lambda\,x_{lim}/2$.')])],
        pista=r'$$x_{lim}=0{,}617\,d\qquad F_{c,lim}=f_{cd}\,b\,\lambda\,x_{lim}\qquad M_{lim}=F_{c,lim}\left(d-\dfrac{\lambda\,x_{lim}}{2}\right)$$',
        sol=[r'$$x_{lim}=0{,}61686\cdot 250=%s\ \mathrm{mm}$$' % t(xl, 1),
             r'$$F_{c,lim}=20\cdot 500\cdot 0{,}8\cdot 154{,}21\cdot 10^{-3}=%s\ \mathrm{kN}$$' % t(Fl, 1),
             r'$$\begin{aligned}M_{lim}&=1233{,}7\cdot\left(250-\dfrac{0{,}8\cdot 154{,}21}{2}\right)\cdot 10^{-3}\\&=%s\ \mathrm{kN{\cdot}m}\end{aligned}$$' % t(Ml, 1),
             r'Es lo mismo que $\mu_{lim}\,b\,d^2 f_{cd}$, con $\mu_{lim} = 0{,}372$.'],
        lect='El hormigón da %s de los 260 kN·m. Faltan %s, y esos ya no pueden salir del hormigón.' % (n(Ml, 1), n(dM, 1)),
        fa=sf(u1='{A|s1} = ?', u2='{A|s2} = ?', x=xl, blk='{λx|lim} = ?', F=dict(c='{F|c,lim} = ?'), note='{M|lim} = ?', **B2),
        fd=sf(u1='{A|s1} = ?', u2='{A|s2} = ?', x=xl, blk='{λx|lim} = %s mm' % n(yl, 1), F=dict(c='{F|c,lim} = %s kN' % n(Fl, 1)), note='{M|lim} = %s kN·m' % n(Ml, 1), **B2)))

    V.append(paso('c3', 'El momento que falta: armadura de compresión',
        'El resto del momento lo da un par de fuerzas iguales y opuestas: la armadura comprimida, arriba, y esa misma cantidad de acero añadida abajo. Su brazo es la distancia entre las dos armaduras.',
        campos=[F('dM', r'\Delta M', 'kN·m', dM, 1, [(M, r'Ese es el momento total. El par de armaduras solo da lo que falta: $M_{Ed} - M_{lim}$.'),
                                                    (Ml, r'Ese es $M_{lim}$, lo que da el hormigón. Aquí se pide lo que falta hasta $M_{Ed}$.')]),
                F('e2', r'\varepsilon_{s2}', '‰', e2, 2, [(3.5 * (d - xl) / xl, r'Ese es el alargamiento de la armadura de tracción. La de compresión está a $x_{lim} - d_2$ de la fibra neutra.'),
                                                          (3.5 * d2 / xl, r'Has medido desde la fibra superior. La deformación crece con la distancia a la fibra neutra: $x_{lim} - d_2$.'),
                                                          (3.5, 'El 3,5 ‰ es el acortamiento de la fibra superior. La armadura está 50 mm más abajo y se acorta menos.')]),
                F('A2', 'A_{s2}', 'mm²', A2, 0, [(dM * 1e6 / (fyd * d), r'Has usado $d$ como brazo. El par actúa entre las dos armaduras: $d - d_2 = 200$ mm.'),
                                                 (dM * 1e6 / (fyd * C['zc_lim']), r'Has usado el brazo del bloque de hormigón. El par de armaduras tiene el suyo: $d - d_2 = 200$ mm.'),
                                                 (M * 1e6 / (fyd * (d - d2)), r'Has usado todo el momento. La armadura de compresión solo cubre $\Delta M = 27{,}7$ kN·m.')])],
        op=OP(r'¿Trabaja a $f_{yd}$ la armadura de compresión?',
              ('Sí: se acorta más del 2,17 ‰', True),
              ('No: se acorta menos del 2,17 ‰', False, 'Compara: 2,37 ‰ es más que el 2,17 ‰ del límite elástico.'),
              chip='La armadura de compresión plastifica'),
        pista=r'$$\Delta M=M_{Ed}-M_{lim}\qquad \varepsilon_{s2}=3{,}5\,\dfrac{x_{lim}-d_2}{x_{lim}}\qquad A_{s2}=\dfrac{\Delta M}{f_{yd}\,(d-d_2)}$$',
        sol=[r'$$\Delta M=260-232{,}33=%s\ \mathrm{kN{\cdot}m}$$' % t(dM, 2),
             r'$$\varepsilon_{s2}=3{,}5\cdot\dfrac{154{,}21-50}{154{,}21}=%s%s\geq 2{,}17%s$$' % (t(e2, 2), PM, PM),
             r'$$A_{s2}=\dfrac{27{,}67\cdot 10^{6}}{434{,}78\cdot (250-50)}=%s\ \mathrm{mm^2}$$' % t(A2, 0)],
        lect='Por 5 cm de canto que faltan hay que armar también la cara comprimida. Con $h = 350$ mm bastarían %s mm² de tracción y ninguna de compresión.' % n(C['alt']['As'], 0),
        fa=sf(u1='{A|s1} = ?', u2='{A|s2} = ?', x=xl, lx='{x|lim} = %s mm' % n(xl, 1), eps=dict(c='3,5 ‰', s1='{ε|s1} = %s ‰' % n(EYD, 2), s2='{ε|s2} = ?'), **B2),
        fd=sf(u1='{A|s1} = ?', u2='{A|s2} = %s mm²' % n(A2, 0), x=xl, lx='{x|lim} = %s mm' % n(xl, 1),
              eps=dict(c='3,5 ‰', s1='{ε|s1} = %s ‰' % n(EYD, 2), s2='{ε|s2} = %s ‰' % n(e2, 2)), **B2)))

    V.append(paso('c4', 'Armadura de tracción',
        'La armadura de tracción equilibra dos fuerzas: la del hormigón y la de la armadura de compresión.',
        campos=[F('A1', 'A_{s1}', 'mm²', A1, 0, [(A1l, r'Eso equilibra solo al hormigón. Falta la parte que hace pareja con la armadura de compresión: $A_{s2}$.'),
                                                 (A1l - A2, 'La armadura de compresión se suma: empuja en el mismo sentido que el hormigón, y la de tracción equilibra a los dos.')])],
        pista=r'$$A_{s1}=\dfrac{F_{c,lim}}{f_{yd}}+A_{s2}$$',
        sol=[r'$$A_{s1}=\dfrac{1233{,}72\cdot 10^{3}}{434{,}78}+318{,}25=%s\ \mathrm{mm^2}$$' % t(A1, 1),
             'De ellos, %s mm² equilibran al hormigón y %s mm² hacen pareja con la armadura de compresión.' % (n(A1l, 0), n(A2, 0))],
        lect='En total, %s mm² de acero: un %s %% menos que los %s mm² que harían falta armando solo a tracción.' % (n(C['As_tot'], 0), n(100 * (1 - C['As_tot'] / SOLO['As']), 0), n(SOLO['As'], 0)),
        fa=sf(u1='{A|s1} = ?', u2='{A|s2} = %s mm²' % n(A2, 0), x=xl, blk='{λx|lim} = %s mm' % n(yl, 1),
              F=dict(c='{F|c,lim} = %s kN' % n(Fl, 1), s2='{F|s2} = %s kN' % n(A2 * fyd / 1e3, 1), s1='{F|s1} = ?'), **B2),
        fd=sf(u1='{A|s1} = %s mm²' % n(A1, 0), u2='{A|s2} = %s mm²' % n(A2, 0), x=xl, blk='{λx|lim} = %s mm' % n(yl, 1),
              F=dict(c='{F|c,lim} = %s kN' % n(Fl, 1), s2='{F|s2} = %s kN' % n(A2 * fyd / 1e3, 1), s1='{F|s1} = %s kN' % n(A1 * fyd / 1e3, 1)), **B2)))

    x2 = T1['x']
    V.append(paso('c5', 'Barras: el primer tanteo no vale',
        'Abajo se colocan 7 Ø 25, que son 3436,1 mm²: cubren los 3156 mm² de cálculo y caben en una capa. Arriba, 2 Ø 16 son 402,1 mm² y cubren los 318 mm² necesarios. '
        'Pero abajo se ha puesto más acero del calculado, y eso baja la fibra neutra. Hay que ver dónde queda con 2 Ø 16 y con 3 Ø 16, que son 603,2 mm².',
        campos=[F('x2', r'x_{\text{con 2 Ø 16}}', 'mm', x2, 1, [(A1r * fyd / (0.8 * fcd * b), r'Falta restar la armadura de compresión: el hormigón equilibra $(A_{s1} - A_{s2})\,f_{yd}$.'),
                                                                 ((A1 - A(16, 2)) * fyd / (0.8 * fcd * b), 'Has usado el área de cálculo de tracción. Ya hay barras: 7 Ø 25 son 3436,1 mm².')], nom=r'x_{\text{2 Ø 16}}'),
                F('x3', r'x_{\text{con 3 Ø 16}}', 'mm', xc, 1, [(x2, 'Esa es la fibra neutra con 2 Ø 16. Con 3 Ø 16 hay más acero comprimido: 603,2 mm².'),
                                                                 ((A1 - A2r) * fyd / (0.8 * fcd * b), 'Has usado el área de cálculo de tracción. Ya hay barras: 7 Ø 25 son 3436,1 mm².')], nom=r'x_{\text{3 Ø 16}}')],
        op=OP('¿Qué se coloca en la cara superior?',
              ('2 Ø 16', False, r'Con 2 Ø 16 el equilibrio pide la fibra neutra en 164,9 mm, más abajo que $x_{lim} = 154{,}2$ mm: el acero de tracción no llegaría a plastificar.'),
              ('3 Ø 16', True),
              ('Nada: bastan las 7 Ø 25', False, 'Sin armadura de compresión la fibra neutra bajaría todavía más: el hormigón tendría que equilibrar él solo a las 7 Ø 25.'),
              chip='7 Ø 25 abajo y 3 Ø 16 arriba'),
        pista=r'Con las dos armaduras a $f_{yd}$, el hormigón equilibra la diferencia: $$x=\dfrac{(A_{s1}-A_{s2})\,f_{yd}}{\lambda\,f_{cd}\,b}$$ La fibra neutra no debe pasar de $x_{lim} = 154{,}2$ mm.',
        sol=[r'$$\begin{aligned}x_{\text{con 2 Ø 16}}&=\dfrac{(3436{,}1-402{,}1)\cdot 434{,}78}{0{,}8\cdot 20\cdot 500}\\&=%s\ \mathrm{mm}>154{,}2\ \mathrm{mm}\end{aligned}$$' % t(x2, 1),
             r'$$\begin{aligned}x_{\text{con 3 Ø 16}}&=\dfrac{(3436{,}1-603{,}2)\cdot 434{,}78}{0{,}8\cdot 20\cdot 500}\\&=%s\ \mathrm{mm}\leq 154{,}2\ \mathrm{mm}\end{aligned}$$' % t(xc, 1),
             r'Las 7 Ø 25 caben en una capa: quedan $(500 - 2\cdot 38 - 7\cdot 25)/6 = %s$ mm libres entre barras, más que los 25 mm necesarios. Los 38 mm son 30 de recubrimiento más 8 del cerco.' % t(C['libre1'], 1)],
        lect='El margen es mínimo: 154,0 frente a 154,2 mm. Al pasar del área de cálculo a las barras, el reparto entre las dos armaduras hay que volver a mirarlo.',
        fa=sf(n1=7, f1=25, l1='7 Ø 25', u2='¿2 Ø 16 o 3 Ø 16?', x=x2, lx='{x} = ?', xl=xl, lxl='{x|lim} = %s mm' % n(xl, 1), eps=dict(c='3,5 ‰'), **B2),
        fd=sf(x=xc, lx='{x} = %s mm' % n(xc, 1), xl=xl, lxl='{x|lim} = %s mm' % n(xl, 1), eps=dict(c='3,5 ‰'), **BR, **B2)))

    e1c, e2c = T2['e1_pm'], T2['e2_pm']
    V.append(paso('c6', '¿Plastifican los dos aceros?',
        r'Con 7 Ø 25 y 3 Ø 16 la fibra neutra está en $x = 153{,}96$ mm. Antes de calcular el momento hay que confirmar que las dos armaduras trabajan a $f_{yd}$.',
        campos=[F('e1', r'\varepsilon_{s1}', '‰', e1c, 2, [(e2c, r'Ese es el acortamiento de la armadura de compresión. La de tracción está a $d - x$ de la fibra neutra.'),
                                                           (3.5 * (h - xc) / xc, r'Has medido hasta el fondo de la sección. La armadura está a $d = 250$ mm.')]),
                F('e2', r'\varepsilon_{s2}', '‰', e2c, 2, [(e1c, r'Ese es el alargamiento de la armadura de tracción. La de compresión está a $x - d_2$ de la fibra neutra.'),
                                                           (3.5 * d2 / xc, r'Has medido desde la fibra superior. Cuenta la distancia a la fibra neutra: $x - d_2$.')])],
        op=OP(r'¿Trabajan a $f_{yd}$ las dos armaduras?',
              ('Sí, las dos', True),
              ('Solo la de tracción', False, 'La de compresión se acorta un 2,36 ‰, más que el 2,17 ‰ del límite elástico.'),
              ('Solo la de compresión', False, 'La de tracción se alarga un 2,18 ‰: por poco, pero más que el 2,17 ‰.'),
              chip='Las dos armaduras plastifican'),
        pista=r'$$\varepsilon_{s1}=3{,}5\,\dfrac{d-x}{x}\qquad \varepsilon_{s2}=3{,}5\,\dfrac{x-d_2}{x}$$ Plastifican si pasan del 2,17 ‰.',
        sol=[r'$$\varepsilon_{s1}=3{,}5\cdot\dfrac{250-153{,}96}{153{,}96}=%s%s$$' % (t(e1c, 2), PM),
             r'$$\varepsilon_{s2}=3{,}5\cdot\dfrac{153{,}96-50}{153{,}96}=%s%s$$' % (t(e2c, 2), PM),
             r'Las dos pasan del 2,17 ‰: las dos armaduras trabajan a $f_{yd}$.'],
        lect='La de tracción pasa por muy poco: 2,18 frente a 2,17 ‰. Es lo que significa tener la fibra neutra casi en su límite.',
        fa=sf(x=xc, lx='{x} = %s mm' % n(xc, 1), eps=dict(c='3,5 ‰', s1='{ε|s1} = ?', s2='{ε|s2} = ?'), **BR, **B2),
        fd=sf(x=xc, lx='{x} = %s mm' % n(xc, 1), eps=dict(c='3,5 ‰', s1='{ε|s1} = %s ‰' % n(e1c, 2), s2='{ε|s2} = %s ‰' % n(e2c, 2)), **BR, **B2)))

    Fcc, Fs2c = T2['Fc'], T2['Fs2']; yc = 0.8 * xc; Fs1c = A1r * fyd / 1e3
    V.append(paso('c7', 'Momento resistente',
        'Hay dos fuerzas de compresión, cada una con su brazo hasta la armadura de tracción: el bloque de hormigón y la armadura superior.',
        campos=[F('Fc', 'F_c', 'kN', Fcc, 1, [(fcd * b * xc / 1e3, r'Falta el 0,8: el bloque llega hasta $\lambda x$.'),
                                              (Fs1c, r'Esa es la fuerza de las 7 Ø 25. El hormigón da $f_{cd}\,b\,\lambda x$.')]),
                F('Fs2', 'F_{s2}', 'kN', Fs2c, 1, [(A(16, 2) * fyd / 1e3, 'Eso son 2 Ø 16. Se colocan 3 Ø 16: 603,2 mm².'),
                                                   (A2 * fyd / 1e3, 'Has usado el área de cálculo. Arriba hay 3 Ø 16: 603,2 mm².')]),
                F('MRd', 'M_{Rd}', 'kN·m', MRd, 1, [(Fcc * (d - yc / 2) / 1e3, r'Ese es solo el momento del hormigón. Falta el de la armadura de compresión: $F_{s2}\,(d - d_2)$.'),
                                                    (Fs1c * (d - yc / 2) / 1e3, r'Has llevado toda la armadura de tracción al brazo del bloque. La parte que hace pareja con la de compresión tiene más brazo: $d - d_2$.'),
                                                    (Fcc * (d - yc / 2) / 1e3 + Fs2c * d / 1e3, r'El brazo de la armadura de compresión es $d - d_2 = 200$ mm, no $d$.')], rel=0.005)],
        op=OP('¿Resiste la viga el momento de cálculo?',
              (r'Sí: $M_{Rd} \ge M_{Ed}$', True),
              (r'No: $M_{Rd} < M_{Ed}$', False, 'Compara: 284,5 kN·m es más que los 260 kN·m de cálculo.'),
              chip='Resiste: 284,5 ≥ 260 kN·m'),
        pista=r'$$F_c=f_{cd}\,b\,\lambda x\qquad F_{s2}=A_{s2}\,f_{yd}$$ $$M_{Rd}=F_c\left(d-\dfrac{\lambda x}{2}\right)+F_{s2}\,(d-d_2)$$',
        sol=[r'$$F_c=20\cdot 500\cdot 0{,}8\cdot 153{,}96\cdot 10^{-3}=%s\ \mathrm{kN}$$' % t(Fcc, 1),
             r'$$F_{s2}=603{,}19\cdot 434{,}78\cdot 10^{-3}=%s\ \mathrm{kN}$$' % t(Fs2c, 1),
             r'$$d-\dfrac{\lambda x}{2}=250-\dfrac{0{,}8\cdot 153{,}96}{2}=%s\ \mathrm{mm}$$' % t(d - yc / 2, 1),
             r'$$\begin{aligned}M_{Rd}&=1231{,}7\cdot %s\cdot 10^{-3}\\&\quad+262{,}25\cdot 200\cdot 10^{-3}\\&=%s\ \mathrm{kN{\cdot}m}\end{aligned}$$' % (t(d - yc / 2, 2), t(MRd, 1)),
             r'$M_{Ed}/M_{Rd} = 260/284{,}5 = %s$: la sección trabaja al %s %%.' % (t(C['aprov'], 2), n(100 * C['aprov'], 0))],
        lect=r'Para contar con las 3 Ø 16 comprimidas, los cercos tienen que sujetarlas: separados no más de 15 diámetros, $15\cdot 16 = 240$ mm.',
        fa=sf(x=xc, blk='{λx} = %s mm' % n(yc, 1), F=dict(c='{F|c} = ?', s2='{F|s2} = ?', s1='{F|s1} = %s kN' % n(Fs1c, 1)), **BR, **B2),
        fd=sf(x=xc, blk='{λx} = %s mm' % n(yc, 1), F=dict(c='{F|c} = %s kN' % n(Fcc, 1), s2='{F|s2} = %s kN' % n(Fs2c, 1), s1='{F|s1} = %s kN' % n(Fs1c, 1)), **BR, **B2),
        xd=[meter('Momento de cálculo frente al resistente', M, MRd, '260 kN·m', 'resiste: %s kN·m' % n(MRd, 1))]))

    COM = dict(id='compresion', grupo='horm', tipo='Armadura de compresión', titulo='Una viga plana con demasiado momento', lema='¿Qué se hace cuando el hormigón no alcanza?',
        enun=[r'Viga plana embebida en un forjado de 30 cm: $b = 500$ mm y $h = 300$ mm. El canto no se puede aumentar.',
              r'Recubrimiento mecánico de 50 mm en las dos caras: $d = 250$ mm y $d_2 = 50$ mm.',
              r'Momento de cálculo: $M_{Ed} = 260$ kN·m, sin axil.',
              r'HA-30 y B 500 S: $f_{cd} = 20$ N/mm² y $f_{yd} = 434{,}8$ N/mm². Cercos Ø 8 con 30 mm de recubrimiento. Árido de 20 mm.'],
        nota=r'Criterio del curso: la fibra neutra no debe pasar de $x_{lim} = 0{,}617\,d$, para que el acero de tracción plastifique.',
        pide='Armaduras de tracción y de compresión, barras y comprobación de la sección con las barras colocadas.',
        fig=sf(dims=True, u1='{A|s1} = ?', u2='{A|s2} = ?', ext=dict(M='{M|Ed} = 260 kN·m'), **B2),
        pasos=V,
        fin=dict(titulo='7 Ø 25 abajo y 3 Ø 16 arriba',
                 filas=[['Lo que da el hormigón', '%s de los 260 kN·m' % n(Ml, 1)],
                        ['Armadura de cálculo', '%s mm² de tracción y %s mm² de compresión' % (n(A1, 0), n(A2, 0))],
                        ['Barras', '7 Ø 25 abajo y 3 Ø 16 arriba. Con 2 Ø 16 no vale'],
                        ['Momento resistente', '%s kN·m frente a 260: al %s %%' % (n(MRd, 1), n(100 * C['aprov'], 0))]],
                 idea='Si el canto no alcanza, armadura de compresión. Y la comprobación se hace con las barras colocadas, no con las áreas de cálculo.',
                 fig=V[6]['fig']['d']))

    # =================================================================================================================
    # 3 · COMPROBAR (P6): viga de 300 × 450 con 4 Ø 32 abajo y 2 Ø 20 arriba
    # =================================================================================================================
    b, h, d, d2 = K['b'], K['h'], K['d'], K['d2']; M = K['MEd']; A1, A2 = K['As1'], K['As2']; xl = K['x_lim']
    SN, CN = K['sin'], K['con']; kk = SN['k']; xs, xn = SN['x_sup'], SN['x']; xc = CN['x']
    B3 = dict(b=b, h=h, d=d, d2=d2, n1=4, f1=32, l1='4 Ø 32', n2=2, f2=20, l2='2 Ø 20')
    LXL = '{x|lim} = %s mm' % n(xl, 1)
    Q = []
    Q.append(paso('k1', 'Sin la armadura superior: ¿plastifica el acero?',
        r'Se empieza por lo más sencillo: suponer que el acero de tracción trabaja a $f_{yd}$ y ver dónde queda la fibra neutra.',
        campos=[F('xs', 'x', 'mm', xs, 1, [(A1 * fyd / (fcd * b), r'Eso es la profundidad del bloque, $\lambda x$. La fibra neutra es $x = \lambda x/0{,}8$.'),
                                           (A1 * fyk / (0.8 * fcd * b), r'Has usado $f_{yk}$. Va $f_{yd} = 434{,}8$ N/mm².'),
                                           (xc, 'En este paso no se cuenta la armadura superior: el hormigón equilibra él solo a las 4 Ø 32.')]),
                F('xl', 'x_{lim}', 'mm', xl, 1, [(XI * h, r'Has usado el canto total. El límite se mide sobre el canto útil: $0{,}617\,d$.'),
                                                 (0.8 * xl, r'Eso es $\lambda\,x_{lim}$. La fibra neutra límite es $0{,}617\,d$.')])],
        op=OP('¿Plastifica el acero de tracción?',
              (r'No: $x > x_{lim}$', True),
              (r'Sí: $x \le x_{lim}$', False, 'Compara: 291,4 mm es más que 246,7 mm. La fibra neutra queda por debajo de su límite.'),
              chip='El acero no plastifica: el supuesto no vale'),
        pista=r'Con el acero a $f_{yd}$, el equilibrio es $F_c = F_s$: $$x=\dfrac{A_{s1}\,f_{yd}}{\lambda\,f_{cd}\,b}\qquad x_{lim}=0{,}617\,d$$',
        sol=[r'$$x=\dfrac{3217\cdot 434{,}78}{0{,}8\cdot 20\cdot 300}=%s\ \mathrm{mm}$$' % t(xs, 1),
             r'$$x_{lim}=0{,}61686\cdot 400=%s\ \mathrm{mm}$$' % t(xl, 1),
             '291,4 mm pasa de 246,7 mm: el acero no llega a plastificar. Los 291,4 mm no son la fibra neutra real: salen de un supuesto que no se cumple.'],
        lect='Hay más armadura de tracción de la que el hormigón puede equilibrar con la fibra neutra en su límite: %s mm² como mucho.' % n(K['As1_lim'], 0),
        fa=sf(ghost2=True, x=xs, lx='{x} = ?', xl=xl, lxl='{x|lim} = ?', eps=dict(c='3,5 ‰'), **B3),
        fd=sf(ghost2=True, x=xs, lx='{x} = %s mm' % n(xs, 1), xl=xl, lxl=LXL, eps=dict(c='3,5 ‰'), **B3)))

    Q.append(paso('k2', 'El equilibrio, sin plastificar',
        r'Si el acero no plastifica, su tensión depende de su alargamiento, y este de la fibra neutra: $\sigma_s = E_s\,\varepsilon_s = 700\,(d - x)/x$, en N/mm². '
        r'El equilibrio $F_c = F_s$ pasa a ser una ecuación de segundo grado en $x$.',
        campos=[F('x', 'x', 'mm', xn, 1, [(xs, r'Esa es la fibra neutra suponiendo el acero a $f_{yd}$, y ese supuesto no se cumple.'),
                                          (xl, r'Ese es $x_{lim}$. La fibra neutra real sale del equilibrio, con el acero a $\sigma_s = 700\,(d - x)/x$.'),
                                          (kk / 2 + math.sqrt((kk / 2) ** 2 + kk * d), r'Esa es la otra raíz, cambiada de signo. La fibra neutra es la raíz positiva: $-k/2 + \sqrt{(k/2)^2 + k\,d}$.')]),
                F('ss', r'\sigma_s', 'N/mm²', SN['ss'], 1, [(fyd, r'Ese es $f_{yd}$. El acero no llega: su tensión es $700\,(d - x)/x$ con la fibra neutra real.'),
                                                           (700 * (h - xn) / xn, r'Has medido hasta el fondo de la sección. La armadura está a $d = 400$ mm.'),
                                                           (700 * (d - xs) / xs, r'Has usado la fibra neutra del supuesto que no vale. La real es $x = 258{,}1$ mm.')])],
        pista=r'Con $F_c = \lambda\,f_{cd}\,b\,x$ y $F_s = A_{s1}\cdot 700\,(d - x)/x$: $$x^2+k\,x-k\,d=0\qquad k=\dfrac{700\,A_{s1}}{\lambda\,f_{cd}\,b}\qquad x=-\dfrac{k}{2}+\sqrt{\left(\dfrac{k}{2}\right)^2+k\,d}$$',
        sol=[r'$$k=\dfrac{700\cdot 3216{,}99}{0{,}8\cdot 20\cdot 300}=%s\ \mathrm{mm}$$' % t(kk, 2),
             r'$$\begin{aligned}x&=-\dfrac{469{,}14}{2}+\sqrt{\left(\dfrac{469{,}14}{2}\right)^{2}+469{,}14\cdot 400}\\&=%s\ \mathrm{mm}\end{aligned}$$' % t(xn, 1),
             r'$$\sigma_s=700\cdot\dfrac{400-258{,}06}{258{,}06}=%s\ \mathrm{N/mm^2}$$' % t(SN['ss'], 1),
             '258,1 mm sigue pasando de 246,7 mm: se confirma que el acero no plastifica. Se alarga un %s ‰.' % n(SN['es_pm'], 2)],
        lect='Cuando el hormigón se agota, el acero trabaja al %s %% de su capacidad. La rotura llegaría sin aviso: el acero no ha empezado a ceder.' % n(100 * SN['ss'] / fyd, 0),
        fa=sf(ghost2=True, x=xn, lx='{x} = ?', xl=xl, lxl=LXL, eps=dict(c='3,5 ‰', s1='{ε|s1} = ?'), **B3),
        fd=sf(ghost2=True, x=xn, lx='{x} = %s mm' % n(xn, 1), xl=xl, lxl=LXL, eps=dict(c='3,5 ‰', s1='{ε|s1} = %s ‰' % n(SN['es_pm'], 2)), **B3)))

    yn = 0.8 * xn
    Q.append(paso('k3', 'Momento sin la armadura superior',
        'Con la fibra neutra real ya se conocen las fuerzas. El momento resistente es la fuerza del hormigón por su brazo hasta la armadura.',
        campos=[F('Fc', 'F_c', 'kN', SN['Fc'], 1, [(fcd * b * xn / 1e3, r'Falta el 0,8: el bloque llega hasta $\lambda x$.'),
                                                   (A1 * fyd / 1e3, r'Eso sería el acero a $f_{yd}$. No plastifica: tira con $A_{s1}\,\sigma_s$, que es igual a $F_c$.')]),
                F('MRd', 'M_{Rd}', 'kN·m', SN['MRd'], 1, [(SN['Fc'] * (d - xn / 2) / 1e3, r'El centro del bloque está a $\lambda x/2$ de la fibra superior, no a $x/2$.'),
                                                          (A1 * fyd / 1e3 * (d - 0.4 * xs) / 1e3, r'Ese sería el momento con el acero a $f_{yd}$, pero no plastifica.'),
                                                          (SN['Fc'] * (h - yn / 2) / 1e3, r'Has medido el brazo desde el fondo de la sección. Va desde la armadura: $d - \lambda x/2$.')])],
        op=OP('¿Resiste los 400 kN·m sin contar la armadura superior?',
              (r'No: $M_{Rd} < M_{Ed}$', True),
              (r'Sí: $M_{Rd} \ge M_{Ed}$', False, 'Compara: 367,6 kN·m es menos que los 400 kN·m que se piden.'),
              chip='Sin la armadura superior no resiste'),
        pista=r'$$F_c=f_{cd}\,b\,\lambda x\qquad M_{Rd}=F_c\left(d-\dfrac{\lambda x}{2}\right)$$',
        sol=[r'$$F_c=20\cdot 300\cdot 0{,}8\cdot 258{,}06\cdot 10^{-3}=%s\ \mathrm{kN}$$' % t(SN['Fc'], 1),
             r'$$\begin{aligned}M_{Rd}&=1238{,}7\cdot\left(400-\dfrac{0{,}8\cdot 258{,}06}{2}\right)\cdot 10^{-3}\\&=%s\ \mathrm{kN{\cdot}m}\end{aligned}$$' % t(SN['MRd'], 1),
             '367,6 kN·m es menos que 400 kN·m: no resiste.'],
        lect='Faltan %s kN·m. Y aunque no faltaran, esta sección rompería sin avisar.' % n(M - SN['MRd'], 1),
        fa=sf(ghost2=True, x=xn, blk='{λx} = %s mm' % n(yn, 1), F=dict(c='{F|c} = ?', s1='{F|s1} = ?'), **B3),
        fd=sf(ghost2=True, x=xn, blk='{λx} = %s mm' % n(yn, 1), F=dict(c='{F|c} = %s kN' % n(SN['Fc'], 1), s1='{F|s1} = %s kN' % n(SN['Fs'], 1)), **B3),
        xd=[meter('Momento de cálculo frente al resistente', M, SN['MRd'], '400 kN·m', 'resiste: %s kN·m' % n(SN['MRd'], 1))]))

    Q.append(paso('k4', 'Contando la armadura superior: la fibra neutra',
        'La armadura comprimida ayuda al hormigón: hace falta menos bloque y la fibra neutra sube. Se supone que las dos armaduras plastifican y después se comprueba.',
        campos=[F('x', 'x', 'mm', xc, 1, [(xs, r'Esa es la fibra neutra sin la armadura superior. Ahora el hormigón solo equilibra $(A_{s1} - A_{s2})\,f_{yd}$.'),
                                          ((A1 + A2) * fyd / (0.8 * fcd * b), 'La armadura superior está comprimida: ayuda al hormigón, así que se resta de la de tracción.'),
                                          ((A1 - A2) * fyd / (fcd * b), r'Eso es $\lambda x$. La fibra neutra es $x = \lambda x/0{,}8$.')]),
                F('e1', r'\varepsilon_{s1}', '‰', CN['e1_pm'], 2, [(CN['e2_pm'], r'Ese es el acortamiento de la armadura superior. La inferior está a $d - x$ de la fibra neutra.'),
                                                                   (3.5 * (h - xc) / xc, r'Has medido hasta el fondo de la sección. La armadura está a $d = 400$ mm.')]),
                F('e2', r'\varepsilon_{s2}', '‰', CN['e2_pm'], 2, [(CN['e1_pm'], r'Ese es el alargamiento de la armadura inferior. La superior está a $x - d_2$ de la fibra neutra.'),
                                                                   (3.5 * d2 / xc, r'Has medido desde la fibra superior. Cuenta la distancia a la fibra neutra: $x - d_2$.')])],
        op=OP('¿Vale el supuesto?',
              ('Sí: las dos pasan del 2,17 ‰', True),
              ('No: la inferior no plastifica', False, 'La inferior se alarga un 2,47 ‰, más que el 2,17 ‰ del límite elástico.'),
              ('No: la superior no plastifica', False, 'La superior se acorta un 2,75 ‰, más que el 2,17 ‰ del límite elástico.'),
              chip='Las dos armaduras plastifican'),
        pista=r'De $F_c + F_{s2} = F_{s1}$, con las dos armaduras a $f_{yd}$: $$x=\dfrac{(A_{s1}-A_{s2})\,f_{yd}}{\lambda\,f_{cd}\,b}\qquad \varepsilon_{s1}=3{,}5\,\dfrac{d-x}{x}\qquad \varepsilon_{s2}=3{,}5\,\dfrac{x-d_2}{x}$$',
        sol=[r'$$x=\dfrac{(3217-628{,}3)\cdot 434{,}78}{0{,}8\cdot 20\cdot 300}=%s\ \mathrm{mm}\leq 246{,}7\ \mathrm{mm}$$' % t(xc, 1),
             r'$$\varepsilon_{s1}=3{,}5\cdot\dfrac{400-234{,}48}{234{,}48}=%s%s$$' % (t(CN['e1_pm'], 2), PM),
             r'$$\varepsilon_{s2}=3{,}5\cdot\dfrac{234{,}48-50}{234{,}48}=%s%s$$' % (t(CN['e2_pm'], 2), PM)],
        lect='La fibra neutra sube de 258,1 a 234,5 mm y queda por encima de su límite: ahora el acero de tracción sí plastifica.',
        fa=sf(x=xc, lx='{x} = ?', xl=xl, lxl=LXL, eps=dict(c='3,5 ‰', s1='{ε|s1} = ?', s2='{ε|s2} = ?'), **B3),
        fd=sf(x=xc, lx='{x} = %s mm' % n(xc, 1), xl=xl, lxl=LXL, eps=dict(c='3,5 ‰', s1='{ε|s1} = %s ‰' % n(CN['e1_pm'], 2), s2='{ε|s2} = %s ‰' % n(CN['e2_pm'], 2)), **B3)))

    yc = 0.8 * xc; zc = d - yc / 2
    Q.append(paso('k5', 'Momento contando la armadura superior',
        'Ahora hay dos fuerzas de compresión, cada una con su brazo hasta la armadura de tracción: el bloque de hormigón y la armadura superior.',
        campos=[F('Fc', 'F_c', 'kN', CN['Fc'], 1, [(fcd * b * xc / 1e3, r'Falta el 0,8: el bloque llega hasta $\lambda x$.'),
                                                   (CN['Fs1'], r'Esa es la fuerza de la armadura de tracción. El hormigón da $f_{cd}\,b\,\lambda x$: lo que falta después de contar la armadura superior.')]),
                F('Fs2', 'F_{s2}', 'kN', CN['Fs2'], 1, [(A2 * fyk / 1e3, r'Has usado $f_{yk}$. Va $f_{yd} = 434{,}8$ N/mm².'),
                                                        (A2 * 200 * CN['e2_pm'] / 1e3, r'Has usado $E_s\,\varepsilon_{s2}$, pero el acero ya ha plastificado: su tensión no pasa de $f_{yd}$.')]),
                F('MRd', 'M_{Rd}', 'kN·m', CN['MRd'], 1, [(CN['Mc'], r'Ese es solo el momento del hormigón. Falta el de la armadura superior: $F_{s2}\,(d - d_2)$.'),
                                                          (CN['Mc'] + CN['Fs2'] * d / 1e3, r'El brazo de la armadura superior es $d - d_2 = 350$ mm, no $d$.'),
                                                          (CN['Fs1'] * zc / 1e3, r'Has llevado toda la armadura de tracción al brazo del bloque. La parte que hace pareja con la superior tiene más brazo: $d - d_2$.')])],
        op=OP('¿Aguanta el momento nuevo?',
              (r'Sí: $M_{Rd} \ge M_{Ed}$', True),
              (r'No: $M_{Rd} < M_{Ed}$', False, 'Compara: 440,3 kN·m es más que los 400 kN·m que se piden.'),
              chip='Con la armadura superior, resiste'),
        pista=r'$$F_c=f_{cd}\,b\,\lambda x\qquad F_{s2}=A_{s2}\,f_{yd}$$ $$M_{Rd}=F_c\left(d-\dfrac{\lambda x}{2}\right)+F_{s2}\,(d-d_2)$$',
        sol=[r'$$F_c=20\cdot 300\cdot 0{,}8\cdot 234{,}48\cdot 10^{-3}=%s\ \mathrm{kN}$$' % t(CN['Fc'], 1),
             r'$$F_{s2}=628{,}32\cdot 434{,}78\cdot 10^{-3}=%s\ \mathrm{kN}$$' % t(CN['Fs2'], 1),
             r'$$d-\dfrac{\lambda x}{2}=400-\dfrac{0{,}8\cdot 234{,}48}{2}=%s\ \mathrm{mm}$$' % t(zc, 2),
             r'$$\begin{aligned}M_{Rd}&=1125{,}5\cdot 306{,}21\cdot 10^{-3}\\&\quad+273{,}18\cdot 350\cdot 10^{-3}\\&=344{,}64+95{,}61=%s\ \mathrm{kN{\cdot}m}\end{aligned}$$' % t(CN['MRd'], 2),
             r'$M_{Ed}/M_{Rd} = 400/440{,}25 = %s$: la sección trabaja al %s %%.' % (t(CN['aprov'], 2), n(100 * CN['aprov'], 0))],
        lect='Las 2 Ø 20 añaden un %s %% de momento. Y lo más importante: con ellas el acero de tracción plastifica, y la rotura avisa.' % n(100 * K['gan'], 0),
        fa=sf(x=xc, blk='{λx} = %s mm' % n(yc, 1), F=dict(c='{F|c} = ?', s2='{F|s2} = ?', s1='{F|s1} = %s kN' % n(CN['Fs1'], 1)), **B3),
        fd=sf(x=xc, blk='{λx} = %s mm' % n(yc, 1), F=dict(c='{F|c} = %s kN' % n(CN['Fc'], 1), s2='{F|s2} = %s kN' % n(CN['Fs2'], 1), s1='{F|s1} = %s kN' % n(CN['Fs1'], 1)), **B3),
        xd=[meter('Momento de cálculo frente al resistente', M, CN['MRd'], '400 kN·m', 'resiste: %s kN·m' % n(CN['MRd'], 1))]))

    Q.append(paso('k6', '¿Se puede contar con ella?',
        'Una barra comprimida solo cuenta si no puede pandear: los cercos tienen que sujetarla. El Código Estructural pide que no se separen más de 15 veces el diámetro de la barra comprimida.',
        campos=[F('sm', 's_{max}', 'mm', K['s_15phi'], 0, [(15 * 32, 'Has usado el diámetro de las barras de tracción. Las que pueden pandear son las comprimidas: Ø 20.'),
                                                          (15 * 8, 'Has usado el diámetro del cerco. Cuenta el de la barra comprimida: Ø 20.')])],
        op=OP('Los cercos están cada 200 mm. ¿Se puede contar con la armadura superior?',
              ('Sí: están más juntos que el máximo', True),
              ('No: están demasiado separados', False, 'Compara: están cada 200 mm y el máximo son 300 mm.'),
              chip='Se puede contar con la armadura superior'),
        pista=r'$$s_{max}=15\,\phi$$ con el diámetro de la armadura comprimida.',
        sol=[r'$$s_{max}=15\cdot 20=%s\ \mathrm{mm}\geq 200\ \mathrm{mm}$$' % t(K['s_15phi'], 0),
             'Cumple: la armadura superior se puede incluir en el cálculo (Código Estructural, Anejo 19, apartado 9.2.1.2).'],
        lect=r'Como armadura de cortante, los cercos tampoco pueden separarse más de $0{,}75\,d = %s$ mm.' % t(K['s_075d'], 0),
        fa=sf(cerco='cercos Ø 8 cada 200 mm', note='{s|max} = ?', **B3),
        fd=sf(cerco='cercos Ø 8 cada 200 mm', note='{s|max} = %s mm' % n(K['s_15phi'], 0), **B3)))

    CHK = dict(id='comprobar', grupo='horm', tipo='Comprobar', titulo='Una viga que ya está armada', lema='¿Aguanta el momento nuevo?',
        enun=[r'Viga de 300 × 450 mm de una nave en servicio. HA-30 y B 500 S: $f_{cd} = 20$ N/mm² y $f_{yd} = 434{,}8$ N/mm².',
              r'Armadura: 4 Ø 32 en la cara inferior, $A_{s1} = 3217$ mm², y 2 Ø 20 en la superior, $A_{s2} = 628{,}3$ mm².',
              r'Recubrimiento mecánico de 50 mm en las dos caras: $d = 400$ mm y $d_2 = 50$ mm. Cercos Ø 8 cada 200 mm.',
              r'Se va a colgar un equipo nuevo y el momento de cálculo pasa a ser $M_{Ed} = 400$ kN·m, que tracciona la cara inferior.'],
        nota='Es el problema inverso al de dimensionar: las armaduras están puestas y la incógnita es la fibra neutra.',
        pide='Momento que resiste la sección sin contar la armadura superior, momento que resiste contándola y si aguanta el momento nuevo.',
        fig=sf(dims=True, ext=dict(M='{M|Ed} = 400 kN·m'), **B3),
        pasos=Q,
        fin=dict(titulo='La armadura superior decide',
                 filas=[['Sin contar la armadura superior', '%s kN·m: no resiste, y el acero no plastifica' % n(SN['MRd'], 1)],
                        ['Contándola', '%s kN·m: resiste, al %s %%' % (n(CN['MRd'], 1), n(100 * CN['aprov'], 0))],
                        ['Fibra neutra', 'Sube de %s a %s mm. Su límite son %s mm' % (n(xn, 1), n(xc, 1), n(xl, 1))],
                        ['¿Se puede contar con ella?', 'Sí: los cercos están cada 200 mm y el máximo son %s mm' % n(K['s_15phi'], 0)]],
                 idea='La armadura comprimida sube la fibra neutra: más momento y, sobre todo, una rotura que avisa.',
                 fig=Q[4]['fig']['d']))

    return [DIM, COM, CHK]
