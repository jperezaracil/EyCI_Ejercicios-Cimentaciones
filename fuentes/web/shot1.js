// Capturas sueltas de un estado concreto: node shot1.js <ejercicio> <pasos resueltos> <ancho> <salida> [profesor]
const { chromium } = require('/opt/npm-tools/node_modules/playwright');
const URL = 'file://' + __dirname + '/out/index.html';
(async () => {
  const [ex, k, w, out, extra] = process.argv.slice(2);
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  const ctx = await b.newContext({ viewport: { width: +w, height: 844 }, deviceScaleFactor: 2, isMobile: +w < 500, hasTouch: +w < 500, reducedMotion: 'reduce' });
  const p = await ctx.newPage();
  await p.goto(URL);
  await p.evaluate(([ex, k]) => { const D = window.DOC.ejercicios.filter((e) => e.id === ex)[0], m = {}; m[ex] = {}; D.pasos.slice(0, k).forEach((q) => { m[ex][q.id] = { st: 'ok', tries: 0 }; }); localStorage.setItem('eyci-cimentaciones-guiada-v1', JSON.stringify(m)); }, [ex, +k]);
  await p.goto(URL + '#' + ex); await p.reload(); await p.waitForSelector('.steps');
  if (extra === 'abre') { const bs = p.locator('.step.done .sh'); const n = await bs.count(); if (n) await bs.nth(n - 1).click(); }
  if (extra === 'pista') await p.locator('.step.act [data-a=pista]').click();
  const el = (extra === 'abre') ? p.locator('.step.done').last() : p.locator('.step.act');
  if (await el.count()) await el.screenshot({ path: out }); else await p.screenshot({ path: out, fullPage: true });
  await b.close();
})();
