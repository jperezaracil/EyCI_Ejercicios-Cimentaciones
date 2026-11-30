// Fórmulas: de TeX a HTML con KaTeX, al generar la página. La página no lleva ningún intérprete de fórmulas.
const fs = require('fs'), katex = require('/opt/npm-tools/node_modules/katex');
const D = JSON.parse(fs.readFileSync(__dirname + '/content.json', 'utf8'));
const eqs = [];
const kt = (tex, disp) => katex.renderToString(tex, { displayMode: disp, throwOnError: true, strict: 'ignore', output: 'htmlAndMathml' });
function conv(s) {
  if (s.indexOf('$') < 0) return s;
  // una fórmula por línea: las que van separadas por \qquad se parten, para que quepan en un móvil
  return s.replace(/\$\$([\s\S]+?)\$\$|\$([^$]+?)\$/g, (m, d, i) => { if (d) eqs.push(d); else eqs.push(i); return d ? d.split('\\qquad').map((x) => kt(x.trim(), true)).join('') : kt(i, false); });
}
// espacios que no se parten: «91 %», «2,17 ‰», «3 Ø 20»
const tipo = (s) => s.replace(/ (%|‰)/g, '\u00a0$1').replace(/Ø (\d)/g, 'Ø\u00a0$1').replace(/(\d) Ø/g, '$1\u00a0Ø');
function walk(o, key) {
  if (typeof o === 'string') return (key === 'lab' || key === 'nom') ? o : tipo(conv(o));
  if (Array.isArray(o)) return o.map((x) => walk(x, key));
  if (o && typeof o === 'object') {
    const r = {};
    for (const k of Object.keys(o)) {
      if (k === 'fig' || k === 'xa' || k === 'xd') { r[k] = o[k]; continue; }      // los dibujos llevan su propio marcado
      r[k] = walk(o[k], k);
    }
    if (typeof o.lab === 'string' && typeof o.nom === 'string') { r.labh = kt(o.lab, false); r.nomh = kt(o.nom, false); delete r.lab; delete r.nom; }
    if (Array.isArray(o.sol)) r.sol = r.sol.map((x) => (x.indexOf('katex-display') >= 0 ? x : '<p>' + x + '</p>'));
    return r;
  }
  return o;
}
const out = walk(D);
fs.writeFileSync(__dirname + '/content.h.json', JSON.stringify(out));
fs.writeFileSync(__dirname + '/eqs.json', JSON.stringify(eqs));
console.log('fórmulas convertidas:', eqs.length, '· content.h.json', Math.round(fs.statSync(__dirname + '/content.h.json').size / 1024), 'KB');
