// Prueba del simulacro con un navegador de verdad (Chromium), a ancho de móvil y de portátil. Adaptada de fuentes/web/t.js:
// cada error típico da su mensaje, los valores fuera de margen no entran, los correctos sí, las preguntas de opción responden,
// el avance y la nota se guardan, la solución se abre tras dos intentos y no puntúa, y nada se sale de la pantalla.
const { chromium } = require('/opt/npm-tools/node_modules/playwright');
const URL = 'file://' + __dirname + '/out/simulacro.html';
const KEY = 'eyci-simulacro-cimentaciones-v1';
let fallos = 0, n = { typ: 0, gen: 0, uni: 0, borde: 0, ok: 0, op: 0, pasos: 0 };
const ok = (c, msg) => { if (!c) { fallos++; console.log('FALLO  ' + msg); } };
const fmt = (x, punto) => { let s = (Math.round(x * 1e6) / 1e6).toFixed(6).replace(/0+$/, '').replace(/\.$/, ''); return punto ? s : s.replace('.', ','); };

async function desborde(p, donde, ancho) {
  const r = await p.evaluate((w) => {
    const out = [];
    document.querySelectorAll('#app *').forEach((e) => {
      const b = e.getBoundingClientRect();
      if (b.width && b.right > w + 1 && !e.closest('.katex-display') && !e.closest('svg') && !e.closest('.sr')) out.push(e.tagName + '.' + String(e.className).slice(0, 30) + ' ' + Math.round(b.right));
    });
    const kd = [...document.querySelectorAll('.katex-display')].filter((e) => e.offsetParent && e.scrollWidth > e.clientWidth + 1).map((e) => e.textContent.slice(0, 40) + ' [' + e.scrollWidth + '>' + e.clientWidth + ']');
    return { sw: Math.max(document.documentElement.scrollWidth, window.innerWidth), w: w, out: out.slice(0, 6), kd: kd };
  }, ancho);
  ok(r.sw <= r.w + 1, donde + ': la página desborda a lo ancho (' + r.sw + ' > ' + r.w + ') ' + r.out.join(' | '));
  return r.kd;
}

async function recorre(p, ancho) {
  const largas = new Set();
  const DOC = await p.evaluate(() => window.DOC);
  for (const ex of DOC.ejercicios) {
    await p.goto(URL + '#' + ex.id); await p.waitForSelector('.steps');
    (await desborde(p, ex.id + ' inicio', ancho)).forEach((x) => largas.add(x));
    let k = 0;
    for (const paso of ex.pasos) {
      k++; n.pasos++;
      const li = '#p-' + paso.id, form = li + ' form';
      ok(await p.locator(li + '.act').count() === 1, paso.id + ': no es el paso activo');
      const enviar = async () => { await p.locator(form + ' button[type=submit]').click(); };
      const estado = async (c) => p.evaluate(([sel, id]) => { const r = document.querySelector(sel + ' .fld[data-f="' + id + '"]'); return { cls: r.className, msg: r.querySelector('.msg').hidden ? '' : r.querySelector('.msg').textContent }; }, [li, c.id]);
      const texto = async (html) => p.evaluate((h) => { const d = document.createElement('div'); d.innerHTML = h; return d.textContent; }, html);
      for (const c of paso.campos) {
        const inp = p.locator('#i-' + paso.id + '-' + c.id);
        ok(Math.abs(parseFloat(c.vs.replace(',', '.').replace('−', '-')) - c.v) <= c.tol, paso.id + '.' + c.id + ': el valor oficial redondeado no entraría en su propio margen');
        for (const e of c.errs) {
          await inp.fill(fmt(e.v, n.typ % 2)); await enviar(); const s = await estado(c);
          ok(/\btyp\b/.test(s.cls) && s.msg === await texto(e.m), paso.id + '.' + c.id + ': error típico ' + fmt(e.v) + ' → «' + s.msg.slice(0, 50) + '» [' + s.cls + ']'); n.typ++;
        }
        const libre = (x) => Math.abs(x - c.v) > c.tol * 1.01 && c.errs.every((e) => Math.abs(x - e.v) > e.t) && [10, 100, 1000, 0.1, 0.01, 0.001].every((f) => Math.abs(x * f - c.v) > c.tol) && Math.abs(-x - c.v) > c.tol;
        let g = c.v * 1.37 + 0.123; if (!libre(g)) g = c.v * 1.61 + 0.2; if (!libre(g)) g = c.v * 1.83 + 0.31;
        await inp.fill(fmt(g)); await enviar(); let s = await estado(c);
        ok(/\bbad\b/.test(s.cls) && s.msg === 'No coincide.', paso.id + '.' + c.id + ': valor cualquiera ' + fmt(g) + ' → [' + s.cls + '] ' + s.msg); n.gen++;
        if (c.u && c.errs.every((e) => Math.abs(c.v * 1000 - e.v) > e.t)) {
          await inp.fill(fmt(c.v * 1000)); await enviar(); s = await estado(c);
          ok(/\btyp\b/.test(s.cls) && /otras unidades/.test(s.msg), paso.id + '.' + c.id + ': unidades → ' + s.msg); n.uni++;
        }
        const fuera = c.v + 1.25 * c.tol;
        if (c.errs.every((e) => Math.abs(fuera - e.v) > e.t)) {
          await inp.fill(fmt(fuera)); await enviar(); s = await estado(c);
          ok(!/\bgood\b/.test(s.cls), paso.id + '.' + c.id + ': entra un valor fuera de margen (' + fmt(fuera) + ')'); n.borde++;
        }
        await inp.fill('doce'); await enviar(); s = await estado(c);
        ok(/solo el número/.test(s.msg), paso.id + '.' + c.id + ': texto no numérico → ' + s.msg);
      }
      ok(await p.locator(li + ' [data-a=sol]').isVisible(), paso.id + ': tras varios intentos no aparece «Ver solución»');
      await p.locator(li + ' [data-a=pista]').click(); ok(await p.locator(li + ' .hint').isVisible(), paso.id + ': la pista no se abre');
      (await desborde(p, paso.id + ' con pista', ancho)).forEach((x) => largas.add(x));
      let i = 0;
      for (const c of paso.campos) {
        const v = (i % 3 === 0) ? c.vs : fmt(c.v + (i % 2 ? 0.9 : -0.9) * c.tol, i % 2); i++;
        await p.locator('#i-' + paso.id + '-' + c.id).fill(v); n.ok++;
      }
      if (paso.op) {
        for (let j = 0; j < paso.op.ops.length; j++) {
          if (paso.op.ops[j].ok) continue;
          await p.locator(li + ' .op input').nth(j).check(); await enviar();
          const m = await p.locator(li + ' .op .msg').textContent();
          ok(m === await texto(paso.op.ops[j].m) && await p.locator(li + '.act').count() === 1, paso.id + ': opción incorrecta ' + j + ' → ' + m); n.op++;
        }
        await p.locator(li + ' .op input').nth(paso.op.ops.findIndex((o) => o.ok)).check();
      }
      await enviar();
      ok(await p.locator(li + '.done.ok').count() === 1, paso.id + ': con todo correcto no se da por resuelto');
      (await desborde(p, paso.id + ' resuelto', ancho)).forEach((x) => largas.add(x));
    }
    ok(await p.locator('#fin').count() === 1, ex.id + ': al terminar no aparece el cierre');
    await p.screenshot({ path: '/tmp/t_' + ex.id + '_fin_' + ancho + '.png', fullPage: true });
  }
  return [...largas];
}

(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  for (const [ancho, alto, esc] of [[390, 844, 2], [1280, 900, 1]]) {
    const ctx = await b.newContext({ viewport: { width: ancho, height: alto }, deviceScaleFactor: esc, isMobile: ancho < 500, hasTouch: ancho < 500 });
    const p = await ctx.newPage(); const errs = [];
    p.on('console', (m) => { if (m.type() === 'error') errs.push(m.text()); }); p.on('pageerror', (e) => errs.push(String(e)));
    const pet = []; p.on('request', (r) => { if (!/^(file|data):/.test(r.url())) pet.push(r.url()); });
    await p.goto(URL); await p.waitForSelector('.exs');
    ok(await p.locator('.exs li').count() === 3, 'portada: no están los tres problemas');
    ok(/^0,0/.test(await p.locator('#nota .nt b').textContent()), 'portada: la nota no empieza en 0,0');
    await desborde(p, 'portada ' + ancho, ancho);
    const largas = await recorre(p, ancho);
    // el avance y la nota se guardan y se ven en la portada
    await p.goto(URL); await p.reload(); await p.waitForSelector('.exs');
    ok(await p.locator('.exs .go.done').count() === 3, 'portada: tras recargar no constan los tres problemas terminados');
    ok(/^\d+ de \d+ pasos$/.test(await p.locator('#tot').textContent()), 'cabecera: contador');
    ok((await p.locator('#nota .nt').textContent()).replace(/\s+/g, ' ').trim() === '10,0 de 10 puntos', 'portada: con todo resuelto la nota no es 10,0 → ' + await p.locator('#nota .nt').textContent());
    await p.screenshot({ path: '/tmp/t_home1_' + ancho + '.png', fullPage: true });
    // empezar de nuevo, fallar dos veces y ver la solución: ese paso no puntúa
    await p.goto(URL + '#zsim'); await p.waitForSelector('.steps');
    await p.locator('[data-a=reset]').click(); await p.locator('[data-a=reset]').click();
    ok(await p.locator('#p-z1.act').count() === 1, 'reinicio: el primer paso no vuelve a estar activo');
    ok(!(await p.locator('#p-z1 [data-a=sol]').isVisible()), 'reinicio: «Ver solución» visible sin intentos');
    for (let i = 0; i < 2; i++) { await p.locator('#i-z1-W').fill('1'); await p.locator('#i-z1-V').fill('2'); await p.locator('#i-z1-smax').fill('3'); await p.locator('#p-z1 button[type=submit]').click(); }
    await p.locator('#p-z1 [data-a=sol]').click();
    ok(await p.locator('#p-z1.done.sol').count() === 1 && await p.locator('#p-z1 details[open]').count() === 1, 'solución: el paso no queda como «solución vista» con el desarrollo abierto');
    ok(await p.locator('#p-z2.act').count() === 1, 'solución: no se abre el paso siguiente');
    await p.goto(URL); await p.reload(); await p.waitForSelector('#nota');
    ok((await p.locator('#nota .nt').textContent()).replace(/\s+/g, ' ').trim() === '6,0 de 10 puntos', 'nota: con la zapata reiniciada y un paso con la solución vista debería dar 6,0 → ' + await p.locator('#nota .nt').textContent());
    ok(/1 con la solución vista/.test(await p.locator('#nota .nd').textContent()), 'nota: no cuenta el paso con la solución vista');
    // formatos de número
    await p.evaluate((k) => localStorage.setItem(k, JSON.stringify({ psim: { p1: { st: 'ok' }, p2: { st: 'ok' } } })), KEY);
    await p.goto(URL + '#psim'); await p.reload(); await p.waitForSelector('#p-p3.act');
    for (const mal of ['1e3', '12,5 kN', '9.00.0', '--9', '9,0,0']) {
      await p.locator('#i-p3-Rpk').fill(mal); await p.locator('#p-p3 button[type=submit]').click();
      ok(/solo el número/.test(await p.locator('#m-i-p3-Rpk').textContent()), 'formato: «' + mal + '» debería rechazarse como no numérico');
    }
    await p.locator('#i-p3-d6').fill('4,50'); await p.locator('#i-p3-qp').fill(' 7.2 '); await p.locator('#i-p3-Rpk').fill('3.181'); await p.locator('#i-p3-Rcd').fill('1 602'); await p.locator('#p-p3 .op input').nth(1).check(); await p.locator('#p-p3 button[type=submit]').click();
    ok(await p.locator('#p-p3.done.ok').count() === 1, 'formato: «4,50», « 7.2 », «3.181» y «1 602» deberían entrar');
    // identificadores repetidos
    for (const h of ['', '#zsim', '#profesor/msim']) {
      await p.goto(URL + h); await p.reload(); await p.waitForSelector('#app > *');
      const dup = await p.evaluate(() => { const s = {}, d = []; document.querySelectorAll('[id]').forEach((e) => { if (s[e.id]) d.push(e.id); s[e.id] = 1; }); return d; });
      ok(dup.length === 0, 'identificadores repetidos en «' + h + '»: ' + dup.slice(0, 5).join(', '));
    }
    // vista del profesor: todo resuelto, con las fórmulas de cada paso a la vista y sin nota
    for (const id of ['', 'zsim', 'psim', 'msim']) {
      await p.goto(URL + '#profesor' + (id ? '/' + id : '')); await p.waitForSelector(id ? '.steps' : '.exs');
      if (id) {
        ok(await p.locator('form').count() === 0 && await p.locator('.step.done').count() === await p.locator('.step').count(), 'profesor/' + id + ': hay pasos sin resolver');
        ok(await p.locator('.profh').count() === 7, 'profesor/' + id + ': faltan fórmulas a la vista');
        (await desborde(p, 'profesor/' + id, ancho)).forEach((x) => largas.push(x));
        await p.screenshot({ path: '/tmp/t_prof_' + id + '_' + ancho + '.png', fullPage: true });
      } else ok(await p.locator('#nota').count() === 0, 'profesor: la portada no debería llevar nota');
    }
    ok(errs.length === 0, 'errores de consola: ' + errs.slice(0, 4).join(' | '));
    ok(pet.length === 0, 'peticiones a la red: ' + pet.slice(0, 4).join(' | '));
    console.log('ancho ' + ancho + ': fórmulas que necesitan desplazarse a lo ancho: ' + largas.length); largas.forEach((x) => console.log('    ' + x));
    await ctx.close();
  }
  await b.close();
  console.log('pasos recorridos: ' + n.pasos + ' · errores típicos: ' + n.typ + ' · valores cualesquiera: ' + n.gen + ' · unidades: ' + n.uni + ' · fuera de margen: ' + n.borde + ' · correctos: ' + n.ok + ' · opciones incorrectas: ' + n.op);
  console.log(fallos ? 'FALLOS: ' + fallos : 'TODO BIEN');
  process.exit(fallos ? 1 : 0);
})();
