# Simulacro de examen de cimentaciones y muros: fuentes

La página que ven los alumnos es `simulacro.html`, en la raíz del repositorio: un único archivo que no pide nada a internet.
Tres problemas de siete pasos (58 casillas, 11 preguntas de opción, 141 errores típicos con su mensaje):

- `zsim` · Problema 1, zapata: dimensionar (dos tanteos, sin despegue, presión admisible) y armar (presiones netas, sección B, armadura de cálculo y mínima).
- `psim` · Problema 2, pilote: comprobar el pilote propuesto (tope estructural; hundimiento por el SPT y por el método analítico) y proponer otro.
- `msim` · Problema 3, muro en ménsula con sobrecarga: empujes, vuelco, deslizamiento, presiones en la base y armado del alzado.

Usa el motor de la práctica guiada sin tocarlo (`../web/app.js`, `figs.js`, `style.css`, `fonts.css`, `math.js`, `chk_web.py`). Lo propio del simulacro:

- `calc_sim.py`: los cálculos; escribe `res_sim.json`. `content_sim.py`: el guion (pasos, casillas, errores típicos, pistas y soluciones); escribe `content.json`.
- `figs_sim.js`: dibujos nuevos (`pilG`, pilote en una columna de terreno cualquiera; `muroG`, muro en ménsula con sobrecarga; `panoramaSim`, la portada).
- `gen_sim.py`: lo ejecuta todo y deja la página en `out/simulacro.html`. Aplica al vuelo cuatro retoques a `app.js`: clave de almacenamiento propia
  (`eyci-simulacro-cimentaciones-v1`), texto de «Cómo funciona», nota orientativa en la portada (4 + 3 + 3 puntos; cada paso resuelto sin ver la solución
  vale lo mismo dentro de su problema) y fórmulas de cada paso a la vista en la vista del profesor.
- `audit_sim.py`: rehace cada resultado por otro camino (integración numérica, equilibrio, bisección y polígonos; no lee `res_sim.json`).
- `t_sim.js`: prueba la página con un navegador, a 390 y 1280 px.
- `pdf_prof.js`: pasa la vista del profesor de los tres problemas a PDF (A4), uno por problema en `/tmp/prof_*.pdf`; juntos son el documento de resolución.

Regenerar: `python3 gen_sim.py && python3 audit_sim.py && node t_sim.js`, y copiar `out/simulacro.html` a la raíz del repositorio.
Hacen falta Python 3 con Pillow y numpy, Node con katex y playwright, y Chrome (mismas rutas que en `../web`).

Vista del profesor, con todo resuelto y las fórmulas de cada paso: añadir `#profesor` a la dirección (`#profesor/zsim`, `#profesor/psim`, `#profesor/msim`).

Estado a 10/12/2026: `_chk_web.py`, 90 igualdades en fórmulas y 5 en texto, 0 fallos; `audit_sim.py`, 98 comprobaciones, 0 diferencias;
`t_sim.js`, TODO BIEN (42 pasos recorridos entre los dos anchos, 282 errores típicos); rótulos de los 46 dibujos sin solapes ni cruces.
Sin comprobar: teléfonos reales y Safari (solo Chromium), y el tiempo que tardan los alumnos.
