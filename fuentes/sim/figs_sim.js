/* Dibujos del simulacro (10/12/2026): un pilote en una columna de terreno cualquiera (pilG) y un muro en ménsula con sobrecarga (muroG).
   Se cargan detrás de figs.js y usan su mismo marcado de rótulos: {V} variable en cursiva; {σ|max} con subíndice; «?» incógnita. */
(function (G) {
  'use strict';
  const r1 = (x) => Math.round(x * 10) / 10;
  const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  function lab(s) {
    return esc(s).replace(/\{([^|}]+)(?:\|([^}]+))?\}/g, (m, v, sub) =>
      '<tspan class="mv">' + v + '</tspan>' + (sub ? '<tspan class="ms' + (/^[A-Za-z]$/.test(sub) ? ' mv' : '') + '" dy="3">' + sub + '</tspan><tspan dy="-3">​</tspan>' : ''));
  }
  const ANC = { s: 'start', m: 'middle', e: 'end' };
  function T(x, y, s, o) {
    o = o || {};
    if (s === null || s === undefined || s === '') return '';
    const unk = /\?/.test(s);
    return '<text x="' + r1(x) + '" y="' + r1(y) + '" text-anchor="' + ANC[o.a || 's'] + '" class="ft' + (o.c ? ' ' + o.c : '') + (unk ? ' unk' : '') + '"' +
      (o.rot ? ' transform="rotate(' + o.rot + ' ' + r1(x) + ' ' + r1(y) + ')"' : '') + '>' + lab(s) + '</text>';
  }
  const L = (x1, y1, x2, y2, c) => '<line x1="' + r1(x1) + '" y1="' + r1(y1) + '" x2="' + r1(x2) + '" y2="' + r1(y2) + '" class="' + (c || 'ln') + '"/>';
  const R = (x, y, w, h, c) => '<rect x="' + r1(x) + '" y="' + r1(y) + '" width="' + r1(w) + '" height="' + r1(h) + '" class="' + c + '"/>';
  const PG = (pts, c) => '<polygon points="' + pts.map((p) => r1(p[0]) + ',' + r1(p[1])).join(' ') + '" class="' + c + '"/>';
  const CI = (x, y, r, c) => '<circle cx="' + r1(x) + '" cy="' + r1(y) + '" r="' + r + '" class="' + c + '"/>';
  function head(x, y, ux, uy, s) {
    const n = Math.hypot(ux, uy) || 1; ux /= n; uy /= n; s = s || 7;
    const bx = x - ux * s, by = y - uy * s, px = -uy * s * 0.42, py = ux * s * 0.42;
    return '<polygon points="' + r1(x) + ',' + r1(y) + ' ' + r1(bx + px) + ',' + r1(by + py) + ' ' + r1(bx - px) + ',' + r1(by - py) + '"/>';
  }
  function AR(x1, y1, x2, y2, c, s) {
    const n = Math.hypot(x2 - x1, y2 - y1) || 1, k = (s || 7) * 0.8;
    return '<g class="ar ' + (c || '') + '">' + L(x1, y1, x2 - (x2 - x1) / n * k, y2 - (y2 - y1) / n * k, 'st') + head(x2, y2, x2 - x1, y2 - y1, s) + '</g>';
  }
  function ARC(cx, cy, rad, a0, a1, c) {
    const p = (a) => [cx + rad * Math.cos(a * Math.PI / 180), cy + rad * Math.sin(a * Math.PI / 180)];
    const s = p(a0), e = p(a1 - 9), f = p(a1), big = Math.abs(a1 - a0) > 180 ? 1 : 0;
    return '<g class="ar ' + (c || '') + '"><path d="M' + r1(s[0]) + ' ' + r1(s[1]) + ' A' + rad + ' ' + rad + ' 0 ' + big + ' 1 ' + r1(e[0]) + ' ' + r1(e[1]) + '" class="st"/>' +
      head(f[0], f[1], -Math.sin(a1 * Math.PI / 180), Math.cos(a1 * Math.PI / 180), 7) + '</g>';
  }
  function DH(x1, x2, y, s, o) {
    o = o || {};
    return '<g class="dm">' + L(x1, y, x2, y, 'dl') + L(x1, y - 4, x1, y + 4, 'dl') + L(x2, y - 4, x2, y + 4, 'dl') + '</g>' +
      T((x1 + x2) / 2, y + (o.up ? -5 : 13), s, { a: 'm', c: 'dt' + (o.c ? ' ' + o.c : '') });
  }
  function DV(x, y1, y2, s, o) {
    o = o || {};
    return '<g class="dm">' + L(x, y1, x, y2, 'dl') + L(x - 4, y1, x + 4, y1, 'dl') + L(x - 4, y2, x + 4, y2, 'dl') + '</g>' +
      T(x - 5, (y1 + y2) / 2, s, { a: 'm', c: 'dt' + (o.c ? ' ' + o.c : ''), rot: -90 });
  }
  function hatchGround(x1, x2, y) {
    let s = L(x1, y, x2, y, 'gl');
    for (let x = x1 + 3; x < x2 - 2; x += 7) s += L(x, y + 6, x + 5, y, 'gh');
    return s;
  }
  function svg(w, h, body, alt) {
    return '<svg class="fig" viewBox="0 0 ' + w + ' ' + Math.ceil(h) + '" role="img" aria-label="' + esc(alt).replace(/"/g, '&quot;') + '" xmlns="http://www.w3.org/2000/svg">' + body + '</svg>';
  }
  const cota = (z) => (z === 0 ? '0' : String(z).replace('.', ',').replace('-', '−'));

  /* ------------------------------------------------------------------ pilote en una columna de terreno cualquiera
     o.capas = [{nom, z0, z1 (o null: sigue hacia abajo), c: clase de relleno, l: [línea 1, línea 2]}]; o.Q, o.D: carga y diámetro (rótulos);
     o.tip: cota de la punta (o nada: pilote sin longitud); o.L: rótulo de la longitud; o.Lz: [cota alta, cota baja] de esa cota;
     o.tau = [{lab, v}] rozamiento por estrato (o.real: anchura proporcional a v); o.nf: nivel freático; o.dia: diagrama a lo largo del fuste;
     o.qp: rótulo de la punta; o.zonas = [rótulo 6 Ø, rótulo 3 Ø] con o.zon = [metros arriba, metros abajo]; o.zb: fondo del dibujo; o.ghost: cota de una punta anterior. */
  function pilG(o) {
    const W = 360, m = o.m || 12, y0 = 34, Y = (z) => y0 - z * m, xs0 = 42, xs1 = 352, px = 92, pw = 26, xl = px - pw / 2, xr = px + pw / 2;
    const C = o.capas, zb = o.zb || -24, xt = o.xt || 236;
    let s = '';
    C.forEach((c) => { const z1 = (c.z1 === null || c.z1 === undefined) ? zb : Math.max(c.z1, zb); s += R(xs0, Y(c.z0), xs1 - xs0, Y(z1) - Y(c.z0), c.c); });
    C.forEach((c, i) => {
      if (i) s += L(xs0, Y(c.z0), xs1, Y(c.z0), 'cap');
      s += T(xs0 - 6, Y(c.z0) + 4, cota(c.z0), { a: 'e', c: 'sm' }) + L(xs0 - 3, Y(c.z0), xs0, Y(c.z0), 'dl');
      s += T(xt, Y(c.z0) + 16, c.nom, { c: 'bd' });
      (c.l || []).forEach((tx, k) => { s += T(xt, Y(c.z0) + 31 + 14 * k, tx, { c: 'sm' }); });
    });
    s += L(xs0, y0, xs1, y0, 'gl');
    const tip = o.tip, zq = o.zq || -17, yend = (tip !== undefined && tip !== null) ? Y(tip) : Y(zq);
    const hasTip = tip !== undefined && tip !== null;
    s += R(xl, y0, pw, yend - y0, 'conc');
    if (!hasTip) s += L(xl, yend, xl, Y(zq - 4), 'unkl') + L(xr, yend, xr, Y(zq - 4), 'unkl') + T(xr + 12, Y(zq - 2) + 4, o.L);
    else {
      s += T(xs0 - 6, yend + 4, cota(tip), { a: 'e', c: 'sm bd' }) + L(xs0 - 3, yend, xs0, yend, 'dl');
      if (o.L) {   // cota de la longitud; o.Lc: cota a la que va el rótulo, para que no lo cruce el límite de un estrato
        const lz = o.Lz || [0, tip], xd = xl - 12, ya = Y(lz[0]), yz = Y(lz[1]), yc = (o.Lc !== undefined) ? Y(o.Lc) : (ya + yz) / 2;
        s += '<g class="dm">' + L(xd, ya, xd, yz, 'dl') + L(xd - 4, ya, xd + 4, ya, 'dl') + L(xd - 4, yz, xd + 4, yz, 'dl') + '</g>' + T(xd - 5, yc, o.L, { a: 'm', c: 'dt', rot: -90 });
      }
    }
    s += AR(px, 3, px, y0 - 1) + T(px + 10, 15, o.Q) + T(px + 76, 15, o.D);
    if (o.tau) {
      o.tau.forEach((tl, i) => {
        const c = C[i], ya = Y(c.z0), last = (c.z1 === null || c.z1 === undefined), yb2 = last ? yend : Y(c.z1), w = o.real ? Math.max(4, tl.v * (o.tk || 0.5)) : 26;
        s += R(xr, ya + 1, w, yb2 - ya - 2, o.real ? 'tau' : 'sk');
        for (let y = ya + 10; y < yb2 - 4; y += 14) s += AR(xr + w - 1, y + 5, xr + w - 1, y - 4, 'thin o', 5);
        s += T(xr + w + 7, (last ? Math.min(ya + 17, yb2 - 4) : (ya + yb2) / 2 + 4), tl.lab, { c: 'sm' });
      });
    }
    if (o.ghost) { const yg = Y(o.ghost.z); s += L(xl - 4, yg, xr + 4, yg, 'plane') + T(xr + (o.ghost.dx || 54), yg + 4, o.ghost.lab, { c: 'sm r' }); }
    if (o.nf !== undefined) {
      const yn = Y(o.nf);
      s += L(xs0, yn, xl, yn, 'nf') + '<polygon points="' + r1(xs0 + 8) + ',' + r1(yn - 9) + ' ' + r1(xs0 + 18) + ',' + r1(yn - 9) + ' ' + r1(xs0 + 13) + ',' + r1(yn - 1) + '" class="nft"/>';
    }
    if (o.dia) {
      const d = o.dia, P = d.pts, pts = [[xr, Y(P[0][0])]].concat(P.map((q) => [xr + q[1] * d.k, Y(q[0])])).concat([[xr, Y(P[P.length - 1][0])]]);
      s += PG(pts, d.cls || 'tau');
      (d.labs || []).forEach((q) => { s += T(xr + q[1] * d.k + 7, Y(q[0]) + (q[3] === undefined ? 4 : q[3]), q[2], { c: 'sm' }); });
    }
    if (o.qp) { const yq = hasTip ? yend : Y(zq - 4); s += AR(px, yq + 30, px, yq + 3, 'o') + T(px + 12, yq + 19, o.qp); }
    if (o.zonas && hasTip) {
      const xz = o.xz || 204, ya = Y(tip + o.zon[0]), yc = Y(tip - o.zon[1]);
      s += '<g class="dm">' + L(xz, ya, xz, yc, 'dl') + L(xz - 4, ya, xz + 4, ya, 'dl') + L(xz - 4, yend, xz + 4, yend, 'dl') + L(xz - 4, yc, xz + 4, yc, 'dl') + '</g>';
      s += L(xr, ya, xz, ya, 'hair') + L(xr, yc, xz, yc, 'hair');
      s += T(xz + 7, (ya + yend) / 2 + 4 + (o.zdy || 0), o.zonas[0], { c: 'sm' }) + T(xz + 7, (yend + yc) / 2 + 4, o.zonas[1], { c: 'sm' });
    }
    return svg(W, Y(zb) + 2, s, 'Columna de terreno con sus estratos, el pilote, el rozamiento por fuste y la punta');
  }

  /* ------------------------------------------------------------------ muro en ménsula con sobrecarga
     o.g = {H, ha, hz, ea, pun, tal} en metros, más los rótulos de cotas (lH, lha, lhz, lpun, lea, ltal) y del terreno (suelo: [..], apoyo);
     o.q: rótulo de la sobrecarga; o.emp = {real, h: altura de los diagramas (por defecto H), pt, pq, Et, Eq, yt, yq}; o.pesos = {W1, W2, W3};
     o.O: arista de vuelco; o.desl: rótulo del rozamiento en la base; o.base = {s: [puntera, talón], real, l: [..], xR, lx}; o.tot: líneas de texto al pie;
     o.alz: rótulo del momento en el arranque del alzado. */
  function muroG(o) {
    const g = o.g, W = 360, sc = g.sc || 38, ox = 40, top = 34, oy = top + g.H * sc, yb = oy - g.hz * sc;
    const xs0 = ox + g.pun * sc, xs1 = xs0 + g.ea * sc, xh = ox + (g.pun + g.ea + g.tal) * sc;
    const diag = !!o.emp, xe0 = xh + 22, xq0 = xe0 + 82;
    let s = '', ymax = oy + 12;
    const xt = diag ? xh : 352;
    s += R(xs1, top, xt - xs1, oy - top, 's1') + R(0, yb, ox, oy - yb, 's2');
    s += hatchGround(0, xs0, yb) + hatchGround(0, diag ? xh + 14 : 352, oy);
    s += '<path d="M' + r1(ox) + ' ' + r1(yb) + ' H' + r1(xs0) + ' V' + r1(top) + ' H' + r1(xs1) + ' V' + r1(yb) + ' H' + r1(xh) + ' V' + r1(oy) + ' H' + r1(ox) + ' Z" class="conc"/>';
    s += L(xs1, top, xt, top, 'gl');
    if (o.q) {
      for (let x = xs1 + 9; x < xt - 4; x += 15) s += AR(x, top - 17, x, top - 2, 'o', 5);
      s += L(xs1 + 9, top - 17, xt - 6 - ((xt - 6 - xs1 - 9) % 15), top - 17, 'ost') + T(xs1 + 9, top - 22, o.q, { c: 'o' });
    }
    if (diag) s += L(xh, top - 6, xh, oy, 'plane');
    if (o.dims) {
      const xs = xs1 + 14;
      (g.suelo || []).forEach((tx, k) => { s += T(xs, top + 24 + 16 * k, tx, { c: k ? 'sm' : 'bd' }); });
      s += DV(22, top, oy, g.lH) + DV(xh + 22, top, yb, g.lha) + T(xh + 8, (yb + oy) / 2 + 4, g.lhz, { c: 'dt' });
      s += '<g class="dm">' + L(ox, oy + 16, xh, oy + 16, 'dl') + [ox, xs0, xs1, xh].map((x) => L(x, oy + 12, x, oy + 20, 'dl')).join('') + '</g>';
      s += T((ox + xs0) / 2, oy + 30, g.lpun, { a: 'm', c: 'dt' }) + T((xs0 + xs1) / 2, oy + 42, g.lea, { a: 'm', c: 'dt' }) + T((xs1 + xh) / 2, oy + 30, g.ltal, { a: 'm', c: 'dt' });
      if (g.apoyo) s += T(xh + 30, oy + 30, g.apoyo, { c: 'sm' });
      ymax = oy + 48;
    }
    if (diag) {
      const e = o.emp, real = !!e.real, hE = e.h || g.H, ye = top + hE * sc, pb = (real ? 54 : 46) * hE / g.H, wq = real ? 15 : 13;
      s += PG([[xe0, top], [xe0 + pb, ye], [xe0, ye]], real ? 'pe' : 'sk') + R(xq0, top, wq, ye - top, real ? 'pe' : 'sk');
      s += T(xe0, top - 10, 'Tierras', { c: 'bd o' }) + T(xq0 - 12, top - 10, 'Sobrecarga', { c: 'bd o' });
      if (e.pt) s += T(xe0 + pb + 4, ye + 14, e.pt, { a: 'e', c: 'sm' });
      if (e.pq) s += T(xq0 + wq + 14, ye + 14, e.pq, { a: 'e', c: 'sm' });
      const yEt = ye - hE * sc / 3, yEq = ye - hE * sc / 2;
      s += AR(xe0 + pb * 2 / 3 + 22, yEt, xe0 + pb * 2 / 3 + 1, yEt, 'o', 6) + T(xe0 + pb * 2 / 3 + 26, yEt + 4, e.Et, { c: 'o' });
      s += AR(xq0 + wq + 22, yEq, xq0 + wq + 1, yEq, 'o', 6) + T(xq0 + wq + 4, yEq - 8, e.Eq, { c: 'o' });
      if (e.yt) s += DV(xe0 - 9, yEt, ye, e.yt);
      if (e.yq) s += DV(xq0 - 9, yEq, ye, e.yq);
      if (hE < g.H) s += L(xh - 4, ye, xq0 + wq + 6, ye, 'hair');
      ymax = Math.max(ymax, ye + 20);
    }
    if (o.alz) {
      s += L(xs0 - 8, yb, xs1 + 8, yb, 'plane') + ARC(xs0 - 14, yb - 4, 15, 100, 250, 'o') + (typeof o.alz === 'string' ? T(4, yb - 26, o.alz, { c: 'o' }) : '');
    }
    if (o.pesos) {
      const x1 = ox + (g.pun + g.ea + g.tal) * sc / 2, x2 = (xs0 + xs1) / 2, x3 = (xs1 + xh) / 2;
      s += AR(x1, yb + 4, x1, oy - 3, 'b', 6) + AR(x2, top + 66, x2, top + 104, 'b', 6) + AR(x3, top + 76, x3, top + 114, 'b', 6);
      s += T(x1 + 7, oy - 7, o.pesos.W1, { c: 'sm' }) + T(xs0 - 6, top + 90, o.pesos.W2, { a: 'e', c: 'sm' }) + T(x3, top + 68, o.pesos.W3, { a: 'm', c: 'sm' });
    }
    if (o.O) {
      s += CI(ox, oy, 4.5, 'pv') + T(ox - 8, oy + 15, 'O', { a: 'e', c: 'bd' });
      ymax = Math.max(ymax, oy + 22);
    }
    if (o.desl) {
      for (let x = ox + 14; x < xh - 6; x += 22) s += AR(x + 14, oy + 7, x, oy + 7, 'b', 5);
      s += T(ox, oy + 24, o.desl, { c: 'b' }); ymax = Math.max(ymax, oy + 30);
    }
    if (o.base) {
      const kb = o.base.k || 0.2, yq = oy + 7, sL = o.base.s[0] * kb, sR = o.base.s[1] * kb;
      s += PG([[ox, yq], [xh, yq], [xh, yq + sR], [ox, yq + sL]], o.base.real ? 'pr' : 'sk');
      const xr = ox + o.base.xR * sc;
      s += AR(xr, yq + Math.max(sL, 26) + 4, xr, oy + 2, 'b') + CI(ox, oy, 4.5, 'pv') + T(ox - 8, oy + 15, 'O', { a: 'e', c: 'bd' });
      const wr = Math.min(xh - ox, String(o.base.l[1]).length * 6.2);
      s += T(ox, yq + sL + 14, o.base.l[0], { c: 'sm' }) + T(xh, yq + Math.max(sR, sR + (sL - sR) * wr / (xh - ox)) + 12, o.base.l[1], { a: 'e', c: 'sm' });
      if (o.base.lx) s += DH(ox, xr, yq + sL + 26, o.base.lx);
      ymax = yq + sL + (o.base.lx ? 46 : 22);
    }
    if (o.tot) { o.tot.forEach((tx, k) => { s += T(4, ymax + 14 + 18 * k, tx); }); ymax += 18 * o.tot.length; }
    return svg(W, ymax + 6, s, 'Sección del muro en ménsula con el relleno, la sobrecarga y las fuerzas del paso');
  }

  /* ------------------------------------------------------------------ portada: como la de figs.js, con el relleno del muro seco */
  function panoramaSim(pr) {
    const W = 720, H = 290, yg = 112, yb = yg + 26;
    const fill = (id, x, y, w, h, p, fromTop) => '<clipPath id="cx-' + id + '"><rect x="' + x + '" y="' + r1(fromTop ? y : y + h * (1 - p)) + '" width="' + w + '" height="' + r1(h * p) + '"/></clipPath>';
    let s = '<defs>' + fill('zapata', 50, 30, 170, yg + 26, pr[0], false) + fill('pilote', 320, 40, 80, H - 40, pr[1], true) + fill('muro', 520, 8, 150, yg + 50, pr[2], false) + '</defs>';
    s += R(0, yg, W, 36, 's1') + R(0, yg + 36, W, 72, 's2') + R(0, yg + 108, W, H - yg - 108, 's4');
    s += R(586, 30, W - 586, yb - 30, 's1');
    const zp = 'M60 ' + (yg + 18) + ' h140 v34 h-140 z M116 ' + (yg + 18) + ' v-' + (yg - 20) + ' h28 v' + (yg - 20) + ' z';
    const pp = 'M326 ' + (yg + 4) + ' h68 v20 h-68 z M348 ' + (yg + 24) + ' h24 v' + (H - yg - 38) + ' h-24 z M346 ' + (yg + 4) + ' v-' + (yg - 40) + ' h28 v' + (yg - 40) + ' z';
    const mp = 'M530 ' + yb + ' H566 V14 H586 V' + yb + ' H664 V' + (yb + 26) + ' H530 Z';
    [['zapata', zp], ['pilote', pp], ['muro', mp]].forEach((e) => {
      s += '<path d="' + e[1] + '" class="ghost"/>' + '<path d="' + e[1] + '" class="conc" clip-path="url(#cx-' + e[0] + ')"/>';
    });
    s += L(0, yg, 566, yg, 'gl') + L(586, 30, W, 30, 'gl');
    for (let x = 596; x < W - 6; x += 18) s += AR(x, 14, x, 28, 'o', 5);
    s += L(596, 14, 596 + 18 * Math.floor((W - 6 - 596 - 1) / 18), 14, 'ost');
    return svg(W, H, s, 'Sección de un terreno con una zapata, un pilote y un muro de contención con sobrecarga');
  }

  G.FIG.pilG = pilG; G.FIG.muroG = muroG; G.FIG.panoramaSim = panoramaSim;
})(typeof window !== 'undefined' ? window : globalThis);
