// Revisión automática de los rótulos de todos los dibujos (antes: python3 gallery.py).
//   1. rótulos pegados o solapados entre sí
//   2. rótulos atravesados por un trazo o por una punta de flecha
//   3. rótulos que se salen del lienzo
// No sustituye a mirar los dibujos: avisa de lo que se puede medir.
const { chromium } = require('/opt/npm-tools/node_modules/playwright');
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  const p = await b.newPage({ viewport: { width: 1200, height: 900 } });
  await p.goto('file://' + __dirname + '/gallery.html'); await p.waitForTimeout(700);
  const r = await p.evaluate(() => {
    const pegados = [], cruces = [], fuera = []; let nt = 0, nd = 0;
    document.querySelectorAll('.c').forEach((c) => {
      const name = c.querySelector('b').textContent, svg = c.querySelector('svg'); if (!svg) return; nd++;
      const S = svg.getBoundingClientRect(), tx = [...svg.querySelectorAll('text')];
      const box = tx.map((t) => { const q = t.getBoundingClientRect(); return { s: t.textContent, halo: t.classList.contains('hp'), l: q.left, r: q.right, t: q.top, b: q.bottom }; });
      nt += box.length;
      box.forEach((q) => { if (q.l < S.left - 0.5 || q.r > S.right + 0.5 || q.t < S.top - 0.5 || q.b > S.bottom + 0.5) fuera.push(name + ' :: «' + q.s + '»'); });
      for (let i = 0; i < box.length; i++) for (let j = i + 1; j < box.length; j++) {
        const a = box[i], q = box[j], ox = Math.min(a.r, q.r) - Math.max(a.l, q.l), oy = Math.min(a.b, q.b) - Math.max(a.t, q.t);
        if (ox > -3 && oy > 2) pegados.push(name + ' :: «' + a.s + '» / «' + q.s + '» (hueco ' + (-ox).toFixed(1) + ')');
      }
      const seen = {};
      svg.querySelectorAll('line,polygon,polyline,path,rect,circle').forEach((g) => {
        if (g.closest('clipPath') || g.closest('defs')) return;
        const st = getComputedStyle(g); if (st.display === 'none') return;
        if (st.stroke === 'none' || parseFloat(st.strokeWidth) === 0) { let bb; try { bb = g.getBBox(); } catch (e) { return; } if (st.fill === 'none' || bb.width * bb.height > 150) return; }
        let len = 0; try { len = g.getTotalLength(); } catch (e) { return; }
        const m = g.getScreenCTM(); if (!m) return;
        for (let d = 0; d <= len; d += 0.8) {
          const q = g.getPointAtLength(d), x = q.x * m.a + q.y * m.c + m.e, y = q.x * m.b + q.y * m.d + m.f;
          box.forEach((t) => { if (t.halo) return; if (x > t.l + 1.2 && x < t.r - 1.2 && y > t.t + 1.0 && y < t.b - 2.0) { const k = t.s + '|' + g.tagName + (g.getAttribute('class') || ''); if (!seen[k]) { seen[k] = 1; cruces.push(name + ' :: «' + t.s + '» con <' + g.tagName + ' class="' + (g.getAttribute('class') || '') + '">'); } } });
        }
      });
    });
    return { nd: nd, nt: nt, pegados: pegados, cruces: cruces, fuera: fuera };
  });
  console.log(r.nd + ' dibujos, ' + r.nt + ' rótulos · pegados o solapados: ' + r.pegados.length + ' · atravesados por un trazo: ' + r.cruces.length + ' · fuera del lienzo: ' + r.fuera.length);
  [].concat(r.pegados, r.cruces, r.fuera).forEach((x) => console.log('  ' + x));
  await b.close();
  process.exit(r.pegados.length + r.cruces.length + r.fuera.length ? 1 : 0);
})();
