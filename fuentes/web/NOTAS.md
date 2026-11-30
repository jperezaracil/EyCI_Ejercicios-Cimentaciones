# Práctica guiada de cimentaciones y muros (página web): notas de mantenimiento

Estado a 30/11/2026. Estructuras y Construcciones Industriales, 4.º de GITI (UAH), curso 2026/27.
La página publicada es `index.html`, en la raíz del repositorio; estas notas describen cómo se genera y qué se ha comprobado.

## Qué es
Un único `index.html` (≈1 MB) sin peticiones a internet. Tres ejercicios de la clase práctica: P1 (zapata por fases, 8 pasos),
P4 (pilote por SPT, 6 pasos) y P5 (muro con agua, 9 pasos). 47 casillas numéricas, 7 preguntas de opción y 120 errores típicos con su mensaje.
Corrección: margen del 1 % (mínimo, 0,6 unidades de la última cifra); errores típicos con margen del 0,25 %; detección de unidades (×10ⁿ) y de signo.
Pista siempre; «Ver solución» tras dos intentos fallidos. Avance en localStorage (`eyci-cimentaciones-guiada-v1`).
Rutas: `#zapata`, `#pilote`, `#muro`; vista del profesor (todo resuelto, para proyectar): `#profesor`, `#profesor/zapata`…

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
`python3 gen.py && python3 audit_web.py && node t.js && python3 gallery.py && node rotulos.js` (hace falta Node con playwright y katex, y Chrome).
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
