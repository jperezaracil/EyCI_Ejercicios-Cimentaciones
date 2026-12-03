# Práctica guiada de cimentaciones, muros y secciones de hormigón (página web): notas de mantenimiento

Estado a 30/11/2026. Estructuras y Construcciones Industriales, 4.º de GITI (UAH), curso 2026/27.
La página publicada es `index.html`, en la raíz del repositorio; estas notas describen cómo se genera y qué se ha comprobado.

## Qué es
Un único `index.html` (≈1,8 MB; unos 350 KB comprimido) sin peticiones a internet. Seis ejercicios en dos bloques.
Cimentaciones y muros, de su clase práctica: P1 (zapata por fases, 8 pasos), P4 (pilote por SPT, 6 pasos) y P5 (muro con agua, 9 pasos):
47 casillas numéricas, 7 preguntas de opción y 120 errores típicos con su mensaje.
Secciones de hormigón, de la clase práctica de hormigón: P1 caso 1 (dimensionar con axil y momento, 8 pasos), P4 (armadura de compresión, 7 pasos)
y P6 (comprobar una viga armada en las dos caras, 6 pasos): 45 casillas, 14 preguntas de opción y 119 errores típicos.
Corrección: margen del 1 % (mínimo, 0,6 unidades de la última cifra); errores típicos con margen del 0,25 %; detección de unidades (×10ⁿ) y de signo.
Pista siempre; «Ver solución» tras dos intentos fallidos. Avance en localStorage (`eyci-cimentaciones-guiada-v1`).
Rutas: `#zapata`, `#pilote`, `#muro`, `#dimensionar`, `#compresion`, `#comprobar`; vista del profesor (todo resuelto, para proyectar): `#profesor`, `#profesor/zapata`…

## Archivos
- `content.py`: guion. Todos los números salen de `../prac/res_prac.json` (resultados auditados de la práctica). Comprueba que ningún error
  típico cae dentro del margen del valor correcto ni de otro error típico.
- `math.js`: fórmulas TeX → HTML con KaTeX al generar (una fórmula por línea: parte en `\qquad`).
- `chk_web.py`: rehace cada igualdad numérica escrita (fórmulas y texto) con los operandos tal como se leen.
- `figs.js`: dibujos SVG (zapata, fases, planta, sección del pilote, columna de terreno, muro, portada). `style.css`, `app.js`.
- `build_fonts.py` → `fonts.css`: TeX Gyre Adventor (la de las figuras del curso) y las fuentes de KaTeX, incrustadas.
- `gen.py`: lo ejecuta todo y monta `out/index.html`. `t.js`: prueba con Chromium (390 y 1280 px). `shot1.js`, `tools/cols.py`: capturas.
- `audit_web.py`: rehace cada resultado por otro camino. `gallery.py` y `rotulos.js`: todos los dibujos en una página y la revisión de sus rótulos.

## Regenerar
`python3 gen.py && python3 audit_web.py && python3 audit_h.py && node t.js && python3 gallery.py && node rotulos.js` (hace falta Node con playwright y katex, y Chrome).
La página sale en `out/index.html`: hay que copiarla a la raíz del repositorio como `index.html`. Si cambian las tipografías: `python3 build_fonts.py`.

## Estado de la última versión
`chk_web.py`: 58 igualdades en fórmulas y 11 en texto, 0 fallos. `t.js`: TODO BIEN (46 pasos, 240 errores típicos, 94 valores cualesquiera,
88 de unidades, 94 fuera de margen, 94 correctos, 20 opciones incorrectas; sin errores de consola, sin peticiones a la red, sin desbordes).
Errores encontrados por la prueba y corregidos: un estilo que deformaba las fórmulas de los resultados y ensanchaba la página en el móvil;
un botón oculto que se veía; fórmulas largas que no cabían a 390 px.

## Sin comprobar
Teléfonos reales (solo Chromium emulando 390 px), Safari, y el aspecto con un Chrome anterior a 2023 (`:has`, `text-wrap`).

## Auditoría del 30/11/2026
- `audit_web.py` (nuevo): las 47 casillas rehechas por otro camino (equilibrio resuelto numéricamente e integración; no usa res_prac.json
  ni las fórmulas del guion): 0 diferencias. 22 afirmaciones del texto, las 7 preguntas de opción y 21 constantes de los dibujos: correctas.
- Auditoría de la práctica completa (sus guiones no están en este repositorio): 164 comprobaciones, 0 diferencias. `chk_web.py`: 58 + 11, 0 fallos. `t.js` ampliado (formatos de número, ids repetidos): TODO BIEN.
- Norma releída en el PDF oficial del DB SE-C (WebFetch): tabla 2.1 (vuelco 0,9/1,8; pilotes 3,0), 2.3.2.2 (variables favorables: cero),
  5.3.4.1.2 (6 D sobre la punta y 3 D bajo ella), tabla 5.1 (perforados entubados 5 y 6 MPa), 6.2.3(3) K_A, 6.2.5(9c) 0,25 «en cualquier caso»,
  (6.12)-(6.13), 6.2.6(2) y (8), 6.3.3.2.3 (solo si T > 10 % de N; γR de la tabla 2.1; φ* ilegible en la extracción), 6.3.3.2.4 (arista exterior),
  F.2.2.1 (fN 0,4/0,2 en MPa; fuste 2,5·N en kPa para hincados; N ≤ 50; suelos granulares).
- Cambios: (1) números con punto o coma de millares («9.000», «4,540»): se prueban las dos lecturas; (2) fase III con el mismo redondeo en ficha,
  dibujo y comentario (16,25 y 69,58 kPa); (3) barra del pilote tras el paso 5 con el pilote adoptado (12,0 m; 9026 kN) en lugar de 11,9 m
  (las partes redondeadas sumaban 9001); (4) texto del vuelco de la zapata: separa los coeficientes del DB de la toma de momentos;
  (5) mensaje «falta el 6» sin referirse a una forma concreta de la fórmula.
- En el repositorio: `index.html`, `qr_practica_cimentaciones.png` y `fuentes/` (con `res_prac.json` reducido a los tres ejercicios de la página: P1, P4 y P5).

## Segunda pasada de la auditoría: los dibujos
- Al mirar las dos fichas cuyos dibujos cambiaron (fase III y reparto del pilote) apareció un defecto nuevo: «16,25 kPa», más largo que
  «16,3 kPa», quedaba cruzado por el canto inclinado del diagrama. De ahí salió `rotulos.js` (antes: `python3 gallery.py`): mide en el
  navegador, en los 50 dibujos y 515 rótulos, (1) rótulos pegados o solapados, (2) rótulos atravesados por un trazo, (3) rótulos fuera del lienzo.
  Sobre los dibujos anteriores avisa de 26 casos; sobre los actuales, de ninguno. No sustituye a mirarlos.
- Retoques (solo posición de rótulos; ningún número ni texto):
  zapata: «16,25 kPa» bajo el canto en toda su anchura (fase III); «Fase IV»/«120 kN·m» y «Fase VI»/«200 kN·m» se pisaban 1 px en las
  miniaturas de las seis fases (6 de vuelo a cada lado); la «O» del vuelco, pisada por el arco del giro, pasa bajo el terreno.
  muro: «solera» cruzada por la cota de 4,00 m; «E₂» cruzada por el trazo fino del diagrama (ahora con halo); «O» sobre la línea del terreno
  en los dibujos con presiones; «26,7 kPa» bajo el canto inclinado; «W₃ = 147,2» cruzaba el plano del trasdós en el dibujo de cierre (va encima de la flecha).
- Norma, lo que faltaba: tabla 2.1, deslizamiento γR = 1,5 (leído). En 6.3.3.2.3 el texto extraído del PDF da «' 3 2 *» junto a «(6.17)» y ninguna
  tangente en esa definición: encaja con φ* = 2/3 φ′, que es lo que usa el comentario del paso 8 del muro (φ′ necesario = 54°), pero la fracción
  no se lee limpia. Para cerrarlo hay que abrir el PDF por la página de 6.3.3.2.3.
- Tras los retoques: audit_web.py sin diferencias; chk_web.py 58 + 11, 0 fallos; t.js TODO BIEN; rotulos.js 0/0/0.

## Ejercicios de secciones de hormigón (añadidos el 30/11/2026)
- `content_h.py`: guion de los tres ejercicios. Los números salen de `../prac/res_horm.json`, que son los resultados auditados de la clase práctica
  de hormigón (P1 caso 1, P4 y P6). Lo llama `content.py`, que monta el documento con dos grupos (`grupos`): cimentaciones y hormigón.
- `figs.js`: `sec()` dibuja la sección con su armado y, a la derecha, un solo panel: plano de deformaciones (`eps`), fuerzas sobre el corte (`F`)
  o acciones (`ext`). `panoramaH()` es la portada del bloque: tres secciones que se hormigonan con el avance.
- `app.js`: la portada recorre los grupos; un paso con `op1` pone la pregunta de opción antes de las casillas (elegir barras y después calcular).
- `math.js`: espacios que no se parten en «91 %», «2,17 ‰» y «3 Ø 20».
- `audit_h.py`: auditoría por otro camino. Equilibrio de la sección con el plano de deformaciones (3,5 ‰ arriba, acero elástico hasta f_yd, bloque
  rectangular sumado fibra a fibra), resuelto por bisección. 45 casillas sin diferencias, 14 preguntas de opción bien marcadas y 829 números escritos
  (textos, mensajes, soluciones y dibujos) que salen todos de ese cálculo o de los datos. Encontró un redondeo: 318,3 por 318,25 mm² en la solución
  del paso 4 de la armadura de compresión.
- `audit_web.py` queda limitada a los tres ejercicios de cimentaciones.
- Norma, leída en el Anejo 19 del Código Estructural: tabla A19.2.1 (γc = 1,5; γs = 1,15), 3.1.6 (αcc = 1,00 con carácter general), 3.1.7(3)
  (λ = 0,8 y η = 1,0 hasta 50 N/mm²), tabla A19.3.1 (f_ctm = 2,9 para f_ck = 30; ε_cu3 = 3,5 ‰), 3.1.8 (flexotracción), 3.2.7 (rama horizontal sin
  límite de deformación; E_s = 200 000), 8.2(2) (distancia libre: Ø, d_g + 5 mm y 20 mm), 9.2.1.1 ((9.1) con z = 0,8 h; A_s,max = 0,04 A_c),
  9.2.1.2(3) (armadura comprimida sujeta cada 15 Ø) y 9.2.2 (s_l,max = 0,75 d). El límite x ≤ 0,617 d es criterio del curso, y así se dice en la página.
- Estado: `chk_web.py` 116 igualdades en fórmulas y 13 en texto, 0 fallos; `t.js` TODO BIEN (88 pasos recorridos entre los dos anchos, 478 errores
  típicos); `rotulos.js` 98 dibujos y 756 rótulos, 0/0/0.
- Sin comprobar: teléfonos reales y Safari, igual que el resto de la página. El dibujo de la viga plana es pequeño (62 unidades de alto).

## 30/11/2026, tarde · Explicación de la presión máxima y séptimo ejercicio
- Zapata por fases: el paso 5 (planteamiento y pista) y el paso 8 dicen ahora por dónde entra el momento. En la fórmula de la presión máxima solo se ve la
  carga vertical porque sale del equilibrio vertical; el momento está dentro de la longitud que apoya (paso 5) o del coeficiente del ábaco (paso 8).
- Ejercicio nuevo, `#armar`: «Dimensionar y armar una zapata», el P2 de la clase práctica (cinco hipótesis de carga). 9 pasos, 25 casillas, 4 preguntas de
  opción y 59 errores típicos: dos tanteos por vuelco, presión con despegue, presiones de la hipótesis que más flecta, presiones netas en la sección B
  (aquí se descuenta el peso propio), momento respecto a B pieza a pieza, tracción y armadura de cálculo, armadura mínima y dirección corta.
  Guion en `content_z2.py`; números de `../prac/res_prac.json` (P2). La cara superior queda solo en el cierre.
- La página pasa a siete ejercicios (53 pasos) y unos 2,3 MB. El primer grupo de la portada se titula «Dos zapatas, un pilote y un muro»; el dibujo de
  cabecera sigue a los tres ejercicios que nombra el grupo (`pids`).
- `figs.js`: el dibujo de la zapata admite otra geometría (`g`: longitud, canto, pilar, escala de presiones y rótulos), la marca del límite a/4 (`lim`),
  la sección B (`B`) y una nota (`note`). Con los valores por defecto, los 98 dibujos anteriores salen idénticos (comparados uno a uno).
- `gen.py` incrusta todas las imágenes que cita el guion (seis figuras de las diapositivas del P2). `chk_web.py` evalúa también las fórmulas escritas entre
  llaves, que se usan para que una fórmula corta no se parta entre dos líneas.
- Controles: `chk_web.py`, 153 igualdades en fórmulas y 17 en texto, 0 fallos. `audit_z2.py` (nuevo: equilibrio de la base sin tracciones por integración
  numérica y bisección, momento respecto a B por integración de la presión neta; no lee `res_prac.json`): 57 comprobaciones, 0 diferencias; además confirma
  que la hipótesis 4 es la que más flecta. `audit_web.py` y `audit_h.py`: sin diferencias. `t.js`: TODO BIEN (106 pasos recorridos, 596 errores típicos).
  `rotulos.js`: 110 dibujos y 832 rótulos, 0 pegados, 0 atravesados y 0 fuera del lienzo.
- Sin comprobar: las figuras tomadas de las diapositivas tienen la letra pequeña en un móvil (se leen ampliando). El anclaje y el cortante de la zapata no
  se comprueban, como en la clase práctica.

## 30/11/2026, 17:15 · Octavo ejercicio: el mismo pilote, por el método analítico
- Ejercicio nuevo, `#analitico`, justo después del pilote por el SPT: el mismo pilote (3000 kN, Ø 0,85 m) con el método analítico del DB SE-C
  (anejo F, apdo. F.2.1) y los parámetros del terreno del P3 de la clase práctica (γ = 18 / 18,5 / 19 / 21 kN/m³; φ′ = 15° / 20° / 25° / 35°; nivel freático en −5).
  5 pasos, 17 casillas, 1 pregunta y 33 errores típicos: tensión vertical efectiva, fuste hasta el estrato IV, estrato IV con la punta en −17,0, punta y comprobación.
- Resultado: 17,0 m (mínimo exacto, 16,74 m) frente a los 27,0 m del SPT. El fuste casi coincide (486,4 frente a 480 kN/m hasta la cota −15); la diferencia
  está en la punta: 13,24 MPa frente a 8,0 MPa. R_pk = 7514 kN, R_fk = 1830 kN, R_cd = 3115 kN.
- Criterios, los de la clase práctica: f_p = 2,5 (hormigonado in situ), K_f = 0,75 (perforado), f = 1, N_q como media de las zonas pasiva (6 Ø) y activa (3 Ø),
  suelos finos a largo plazo con φ′ y sin cohesión, γ_R = 3. La punta en −17,0 es una elección para trabajar con un número redondo.
- Guion en `content_pa.py`; números de `../prac/res_prac.json`, clave `P4a` (la calcula el guion de la clase práctica con las mismas funciones del P3).
- `figs.js`: el dibujo del pilote admite rótulos de estrato propios (`capl`), el nivel freático (`nf`), un diagrama a lo largo del fuste (`dia`: tensión efectiva
  o rozamiento, con sus rótulos) y el fondo del lienzo (`zb`). Los 110 dibujos anteriores salen idénticos.
- Controles: `chk_web.py`, 174 igualdades en fórmulas y 20 en texto, 0 fallos. `audit_pa.py` (nuevo: integra numéricamente la tensión efectiva, el rozamiento
  y las medias de N_q con malla de 1 mm, y barre la cota de la punta; no lee `res_prac.json`): 35 comprobaciones, 0 diferencias. `audit_z2.py`, `audit_web.py`
  y `audit_h.py`: sin diferencias. `t.js`: TODO BIEN (116 pasos recorridos, 662 errores típicos). `rotulos.js`: 122 dibujos y 1054 rótulos, sin avisos.
- La página pasa a ocho ejercicios (58 pasos) y unos 2,5 MB.


## 3/12/2026 · Tres ejercicios sencillos
Grupo nuevo, «Para empezar: tres ejercicios sencillos», delante de los otros dos (once ejercicios en total). Cuatro pasos cada uno, datos redondos:
- `zsen`: zapata de 2,00 × 2,00 × 0,60 m, N = 600 kN, M = 60 kN·m: V = 660 kN, e = 0,091 m < a/6, σ = 210,0 y 120,0 kPa, a* = 1,818 m, q_b = 181,5 kPa ≤ 250.
- `psen`: pilote perforado entubado, 1200 kN, arena con N = 30: Ø mínimo 0,553 m → 0,60 m; q_p = 6 MPa, R_pk = 1696 kN; 141,4 kN por metro de fuste; L mínima 13,46 m → 13,5 m; R_cd = 1202 kN.
- `msen`: muro en ménsula de 4,00 m, base 2,90 m (puntera 0,60, alzado 0,30, talón 2,00), relleno γ = 18 y φ′ = 30°, apoyo φ′ = 33°: K_A = 1/3, E = 48,0 kN/m,
  M_dst = 64,0; N = 188,5 kN/m, M_stb = 311,65; vuelco al 41 %; δ* = 22°, R_d = 50,8 kN/m (deslizamiento al 95 %).
Dibujos nuevos en `figs.js`: `pilS` (un solo estrato), `muroS` (ménsula sin agua) y `panoramaS` (la portada con otros identificadores).
Controles: `audit_s.py` 28 correctas, 0 diferencias; las otras cuatro auditorías sin diferencias; `chk_web.py` 202 + 21 igualdades, 0 fallos; `t.js` TODO BIEN; `rotulos.js` 0/0/0.
