# Práctica guiada de cimentaciones, muros y secciones de hormigón: fuentes

La página que ven los alumnos es `index.html`, en la raíz del repositorio. Es un único archivo y no pide nada a internet.
Esta carpeta guarda lo necesario para regenerarla.

- `web/content.py`: el guion de la zapata, el pilote y el muro (pasos, casillas, errores típicos, pistas y soluciones). Los números salen de `prac/res_prac.json`.
- `web/content_z2.py`: el guion de la segunda zapata, «Dimensionar y armar una zapata» (P2 de la clase práctica). Los números salen de `prac/res_prac.json`.
- `web/content_pa.py`: el guion del pilote por el método analítico (el mismo pilote del SPT, con los parámetros del terreno). Los números salen de `prac/res_prac.json` (clave `P4a`).
- `web/content_s.py`: el guion de los tres ejercicios sencillos (zapata con un momento pequeño, pilote por el SPT en un solo estrato y muro en ménsula sin agua), que van primero en la página. Los números salen de `prac/res_sen.json`, que escribe `prac/calc_sen.py`.
- `web/content_h.py`: el guion de los tres ejercicios de secciones de hormigón. Los números salen de `prac/res_horm.json`.
- `web/math.js`: convierte las fórmulas a HTML con KaTeX. `web/figs.js`: los dibujos. `web/app.js` y `web/style.css`: la página.
- `web/gen.py`: lo ejecuta todo y deja la página en `web/out/index.html`.
- `web/gallery.py` y `web/rotulos.js`: todos los dibujos en una página y la revisión automática de sus rótulos (solapes, cruces con trazos, salidas del lienzo).
- `web/chk_web.py`: rehace cada operación escrita. `web/audit_web.py` (zapata por fases, pilote y muro), `web/audit_z2.py` (dimensionar y armar una zapata), `web/audit_pa.py` (pilote por el método analítico) y `web/audit_h.py` (hormigón) y `web/audit_s.py` (ejercicios sencillos): rehacen cada resultado por otro camino. `web/t.js`: prueba la página con un navegador.
- `prac/res_prac.json`: resultados auditados de las dos zapatas, el pilote y el muro (P1, P2, P4 y P5 de su clase práctica, más `P4a`: el pilote del P4 resuelto por el método analítico). `prac/res_sen.json`: los de los tres ejercicios sencillos (`prac/calc_sen.py`). `prac/res_horm.json`: los de las
  secciones de hormigón (P1 caso 1, P4 y P6 de la clase práctica de hormigón). `prac/fig/`: ocho figuras de las diapositivas (el ábaco y la planta de la primera zapata, y seis de la segunda).

Regenerar: `cd web && python3 gen.py && python3 audit_web.py && python3 audit_z2.py && python3 audit_pa.py && python3 audit_h.py && python3 audit_s.py && node t.js && python3 gallery.py && node rotulos.js`. Después, copiar `web/out/index.html` a la raíz del repositorio como `index.html`. Hacen falta Python 3 con Pillow y numpy, Node con katex
y playwright, y Chrome. Las rutas a esos módulos (`/opt/npm-tools/…`, `/usr/bin/google-chrome`) son las del entorno en que se generó:
en otro equipo hay que ajustarlas en `math.js`, `t.js` y `shot1.js`.

Vista del profesor, con todo resuelto: añadir `#profesor` a la dirección de la página.
