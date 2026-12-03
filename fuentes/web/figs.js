/* Dibujos de la práctica guiada. Cada función recibe la especificación del paso (content.py) y devuelve un SVG.
   Marcado de rótulos: {V} variable en cursiva; {σ|max} variable con subíndice. Un rótulo con «?» se pinta como incógnita. */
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
  function ARC(cx, cy, rad, a0, a1, c) {            /* flecha curva, en el sentido de las agujas (ángulos en grados, eje y hacia abajo) */
    const p = (a) => [cx + rad * Math.cos(a * Math.PI / 180), cy + rad * Math.sin(a * Math.PI / 180)];
    const s = p(a0), e = p(a1 - 9), f = p(a1), big = Math.abs(a1 - a0) > 180 ? 1 : 0;
    return '<g class="ar ' + (c || '') + '"><path d="M' + r1(s[0]) + ' ' + r1(s[1]) + ' A' + rad + ' ' + rad + ' 0 ' + big + ' 1 ' + r1(e[0]) + ' ' + r1(e[1]) + '" class="st"/>' +
      head(f[0], f[1], -Math.sin(a1 * Math.PI / 180), Math.cos(a1 * Math.PI / 180), 7) + '</g>';
  }
  function DH(x1, x2, y, s, o) {                    /* cota horizontal */
    o = o || {};
    return '<g class="dm">' + L(x1, y, x2, y, 'dl') + L(x1, y - 4, x1, y + 4, 'dl') + L(x2, y - 4, x2, y + 4, 'dl') + '</g>' +
      T((x1 + x2) / 2, y + (o.up ? -5 : 13), s, { a: 'm', c: 'dt' + (o.c ? ' ' + o.c : '') });
  }
  function DV(x, y1, y2, s, o) {                    /* cota vertical, con el texto girado */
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

  /* ------------------------------------------------------------------ zapata: alzado y ley de presiones */
  function presShape(p, x0, xb, yp, sc, k, cls) {
    let pts, xs = x0;
    if (p.k === 'tri') { xs = xb - p.x * sc; pts = [[xs, yp], [xb, yp], [xb, yp + p.s2 * k]]; }
    else pts = [[x0, yp], [xb, yp], [xb, yp + p.s2 * k], [x0, yp + p.s1 * k]];
    let s = PG(pts, cls);
    const yedge = (x) => (p.k === 'tri' ? yp + p.s2 * k * (x - xs) / (xb - xs) : yp + (p.s1 + (p.s2 - p.s1) * (x - x0) / (xb - x0)) * k);
    for (let x = xs + (p.k === 'tri' ? 12 : 10); x < xb - 4; x += 16) { const ye = yedge(x); if (ye - yp > 7) s += L(x, yp + 1, x, ye - 1, 'hair'); }
    return { s: s, xs: xs, h: Math.max(p.s1 || 0, p.s2) * k };
  }
  function zap(o) {
    // geometría: por defecto, la zapata de 3,00 × 0,75 m del primer ejercicio; o.g = {a, h, ap, kp, la, lh, la2} dibuja otra a la misma anchura (240 px)
    const g = o.g || {}, W = 360, sc = 240 / (g.a || 3), x0 = 60, xb = 300, yt = 72, yb = yt + (g.h || 0.75) * sc, cx = 180, yp = yb + 8, k = g.kp || 0.6, pw = (g.ap || 0.35) * sc / 2;
    let s = '', ymax = yb + 14;
    s += hatchGround(18, x0, yb) + hatchGround(xb, 342, yb);
    s += R(x0, yt, xb - x0, yb - yt, 'conc') + R(cx - pw, 24, 2 * pw, yt - 24, 'conc');
    s += L(cx, 16, cx, yb + 4, 'axis');
    if (o.N) s += AR(cx, 2, cx, 23) + T(cx + 9, 13, o.N);
    if (o.M) s += ARC(cx + 12, 46, 27, -62, 34, 'o') + T(cx + 46, 42, o.M, { c: 'o' });
    if (o.W) s += AR(cx, yt + 12, cx, yb - 12) + T(cx + 9, (yt + yb) / 2 + 4, o.W);
    if (o.core) {
      s += L(cx - 40, yb, cx + 40, yb, 'core') + T(cx - 40 - 8, yb + 17, 'núcleo central', { a: 'e', c: 'g' });   // a/6 a cada lado: 40 px con cualquier zapata
    }
    let ph = 0;
    if (o.pres) {
      const p = o.pres, sh = presShape(p, x0, xb, yp, sc, k, p.real ? 'pr' : 'sk'); ph = sh.h;
      s += sh.s;
      if (p.k === 'tri') s += L(x0, yb + 3.5, sh.xs, yb + 3.5, 'lift') + (sh.xs - x0 >= 56 ? T((x0 + sh.xs) / 2, yp + 14, 'no apoya', { a: 'm', c: 'r' }) : T(sh.xs - 2, yp + 14, 'no apoya', { a: 'e', c: 'r' }));   // tramo corto: el rótulo va a su izquierda
      let yl = yp + ph + 15;
      if (p.l1) {   // el rótulo va por debajo del canto inclinado en toda su anchura, no solo en la esquina
        const wl = Math.min(xb - x0, String(p.l1).replace(/[{}|]/g, '').length * 7);
        s += T(x0, yp + (p.s1 + (p.s2 - p.s1) * wl / (xb - x0)) * k + 13, p.l1, { a: 's' });
      }
      if (p.l2) s += T(xb, yl, p.l2, { a: 'e' });
      ymax = yl + 6;
      if (p.lx) { s += DH(sh.xs, xb, yl + 14, p.lx); ymax = yl + 34; }
    }
    if (o.R) {
      const xr = cx + o.R.e * sc, yr = o.pres ? yp + Math.max(26, Math.min(ph, 40)) : yb + 40;
      s += L(xr, yb - 22, xr, yb + 2, 'res') + AR(xr, yr, xr, yb + 2, 'b');
      if (o.R.lab) s += (o.pres ? T(xr + 6, yb - 27, o.R.lab, { c: 'b' }) : T(xr + 8, yr - 2, o.R.lab, { c: 'b' }));
      if (o.R.dim) s += '<g class="dm">' + L(cx, yb - 12, xr, yb - 12, 'dl') + L(cx, yb - 16, cx, yb - 8, 'dl') + L(xr, yb - 16, xr, yb - 8, 'dl') + '</g>' + T(cx - 7, yb - 8, o.R.dim, { a: 'e' });
      ymax = Math.max(ymax, yr + 8);
    }
    if (o.piv) {
      s += AR(cx, yt + 10, cx, yb - 4, 'b') + T(cx - 8, yt + 26, o.piv.lv, { a: 'e', c: 'b' });
      s += CI(xb, yb, 4.5, 'pv') + T(xb + 8, yb + 19, 'O', { c: 'bd' });   // bajo el terreno, a la derecha: dentro de la zapata lo pisaba el arco del giro
      s += DH(cx, xb, yb + 22, g.la2 || '{a}/2 = 1,50 m');
      s += T(8, 22, o.piv.lm, { c: 'o' }) + T(8, 42, o.piv.ls, { c: 'b' });
      s += ARC(xb, yb, 24, -150, -30, 'o');
      ymax = Math.max(ymax, yb + 44);
    }
    if (o.dims) {
      const yd = Math.max(ymax + 6, yb + 26);
      s += DH(x0, xb, yd, g.la || '3,00 m') + DV(x0 - 18, yt, yb, g.lh || '0,75 m'); ymax = yd + 22;
    }
    if (o.lim) {   // límite de la excentricidad (a/4) sobre la base; el rótulo va al lado contrario de la resultante
      const xl = cx + o.lim.e * sc, izq = o.R && cx + o.R.e * sc > xl;
      s += L(xl, yb - 7, xl, yb + 7, 'tk') + T(xl + (izq ? -5 : 5), yb + 19, o.lim.lab, { a: izq ? 'e' : 's', c: 'g' });
      ymax = Math.max(ymax, yb + 26);
    }
    if (o.B) {     // sección de cálculo de la armadura, a o.B.x del eje del pilar
      const xB = cx + o.B.x * sc, p = o.pres, yB = p ? yp + (p.s1 + (p.s2 - p.s1) * (xB - x0) / (xb - x0)) * k : yb + 20;
      s += L(xB, yt + 1, xB, yB + 3, 'plane') + T(xB + 5, yt + 14, 'B', { c: 'r' });   // dentro de la zapata: más arriba lo pisa el pilar
      if (o.B.lab) { s += T(xB - 6, yB + 16, o.B.lab, { a: 'e', c: 'r' }); ymax = Math.max(ymax, yB + 24); }
    }
    if (o.note) s += T(8, 22, o.note, { c: 'b' });
    return svg(W, ymax + 4, s, 'Alzado de la zapata con sus cargas y la ley de presiones sobre el terreno');
  }

  /* ------------------------------------------------------------------ zapata: las seis fases */
  function fases(o) {
    const W = 360, cw = 120, ch = 104, sc = 30, k = 0.34;
    let s = '';
    o.f.forEach((u, i) => {
      const cx0 = (i % 3) * cw, y0 = Math.floor(i / 3) * ch, x0 = cx0 + 15, xb = x0 + o.a * sc, yb = y0 + 34, yp = yb + 3;
      s += T(x0 - 6, y0 + 14, 'Fase ' + u.nom, { c: 'bd' }) + T(xb + 6, y0 + 14, u.M + ' kN·m', { a: 'e', c: 'sm' });   // 6 de vuelo a cada lado: «Fase IV» y «120 kN·m» no caben en los 90 de la zapata
      s += R(x0, y0 + 22, xb - x0, 12, 'conc');
      const sh = presShape(u, x0, xb, yp, sc, k, 'pr');
      s += sh.s;
      if (u.k === 'tri') s += L(x0, yb + 1.5, sh.xs, yb + 1.5, 'lift');
      s += T(xb, yp + sh.h + 13, u.lab, { a: 'e', c: 'sm' });
    });
    s += L(15, 2 * ch + 8, 45, 2 * ch + 8, 'lift') + T(52, 2 * ch + 12, 'tramo que no apoya', { c: 'sm r' });
    return svg(W, 2 * ch + 22, s, 'Ley de presiones en las seis fases: en la V y la VI la base despega');
  }

  /* ------------------------------------------------------------------ zapata: planta y núcleo central */
  function planta(o) {
    const W = 360, sc = 86, cx = 180, cy = 112, hw = o.a * sc / 2, hh = o.b * sc / 2;
    let s = R(cx - hw, cy - hh, 2 * hw, 2 * hh, 'conc');
    s += L(cx - hw - 14, cy, cx + hw + 20, cy, 'axis') + L(cx, cy + hh + 12, cx, cy - hh - 16, 'axis');
    s += T(cx + hw + 24, cy + 4, '{x}') + T(cx + 5, cy - hh - 10, '{y}');
    s += PG([[cx - hw / 3, cy], [cx, cy - hh / 3], [cx + hw / 3, cy], [cx, cy + hh / 3]], 'nuc');
    s += T(cx - hw / 3 - 4, cy + hh / 3 + 16, 'núcleo central', { a: 'm', c: 'g' });
    if (o.pt) {
      const px = cx + o.pt[0] * sc, py = cy - o.pt[1] * sc;
      s += L(px, cy, px, py, 'res') + L(cx, py, px, py, 'res') + CI(px, py, 5, 'pt') + T(px + 9, py - 6, o.lab || '{V}', { c: 'b' });
      s += T(px, cy + 14, '{e|x}', { a: 'm', c: 'sm' }) + T(cx - 6, py + 4, '{e|y}', { a: 'e', c: 'sm' });
    } else {
      s += T(cx + hw * 0.55, cy - hh * 0.5, '¿dónde cae {V}?', { a: 'm' });
    }
    s += DH(cx - hw, cx + hw, cy + hh + 22, '3,00 m') + DV(cx - hw - 20, cy - hh, cy + hh, '2,00 m');
    return svg(W, cy + hh + 44, s, 'Planta de la zapata con el núcleo central y el punto por donde pasa la resultante');
  }

  /* ------------------------------------------------------------------ pilote: sección circular */
  function circ(o) {
    const cx = 104, cy = 98, r = 64;
    let s = CI(cx, cy, r, 'conc') + '<g class="dm">' + L(cx - r, cy, cx + r, cy, 'dl') + '</g>' + AR(cx, cy, cx + r, cy, 'thin', 6) + AR(cx, cy, cx - r, cy, 'thin', 6);
    s += T(cx, cy - 8, o.D, { a: 'm' }) + T(cx, cy + 30, o.A, { a: 'm' });
    s += '<path d="M' + r1(cx + r * Math.cos(-0.9)) + ' ' + r1(cy + r * Math.sin(-0.9)) + ' A' + (r + 9) + ' ' + (r + 9) + ' 0 0 1 ' + r1(cx + (r + 9) * Math.cos(0.9)) + ' ' + r1(cy + (r + 9) * Math.sin(0.9)) + '" class="per"/>';
    s += T(cx + r + 20, cy + 4, o.P);
    return svg(360, 2 * cy - 20, s, 'Sección circular del pilote: diámetro, área de la punta y perímetro del fuste');
  }

  /* ------------------------------------------------------------------ pilote: columna de terreno */
  const CAPAS = [{ nom: 'Estrato I', z0: 0, z1: -4, N: 5, c: 's1' }, { nom: 'Estrato II', z0: -4, z1: -9, N: 20, c: 's2' },
                 { nom: 'Estrato III', z0: -9, z1: -15, N: 12, c: 's3' }, { nom: 'Estrato IV', z0: -15, z1: -31.5, N: 40, c: 's4' }];
  const TAUV = [12.5, 50, 30, 100];
  function pil(o) {
    const W = 360, m = 11.5, y0 = 34, Y = (z) => y0 - z * m, xs0 = 42, xs1 = 352, px = 92, pw = 26, xl = px - pw / 2, xr = px + pw / 2;
    let s = '';
    const zb = o.zb || (o.tip ? -30.6 : -28);
    CAPAS.forEach((c) => { s += R(xs0, Y(c.z0), xs1 - xs0, Y(Math.max(c.z1, zb)) - Y(c.z0), c.c); });
    CAPAS.forEach((c, i) => {
      if (i) s += L(xs0, Y(c.z0), xs1, Y(c.z0), 'cap');
      s += T(xs0 - 6, Y(c.z0) + 4, i ? String(c.z0).replace('-', '−') : '0', { a: 'e', c: 'sm' }) + L(xs0 - 3, Y(c.z0), xs0, Y(c.z0), 'dl');
      s += T(236, Y(c.z0) + 19, c.nom, { c: 'bd' }) + T(236, Y(c.z0) + 35, o.capl ? o.capl[i] : '{N|SPT} = ' + c.N, { c: 'sm' });
    });
    s += L(xs0, y0, xs1, y0, 'gl');
    const tip = o.tip, yend = tip ? Y(tip) : Y(-20);
    s += R(xl, y0, pw, yend - y0, 'conc');
    if (!tip) s += L(xl, yend, xl, Y(-24), 'unkl') + L(xr, yend, xr, Y(-24), 'unkl') + T(xr + 12, Y(-22) + 4, o.L);
    else {
      s += T(xs0 - 6, yend + 4, String(tip).replace('.', ',').replace('-', '−'), { a: 'e', c: 'sm bd' }) + L(xs0 - 3, yend, xs0, yend, 'dl');
      if (o.L) s += DV(xl - 12, Y(-15), yend, o.L);
    }
    s += AR(px, 3, px, y0 - 1) + T(px + 10, 15, '3000 kN') + T(px + 76, 15, o.D);
    if (o.tau) {
      o.tau.forEach((tl, i) => {
        const c = CAPAS[i], ya = Y(c.z0), yb2 = (i === 3 ? yend : Y(c.z1)), w = o.real ? TAUV[i] * 0.5 : 26;
        s += R(xr, ya + 1, w, yb2 - ya - 2, o.real ? 'tau' : 'sk');
        for (let y = ya + 10; y < yb2 - 4; y += 14) s += AR(xr + w - 1, y + 5, xr + w - 1, y - 4, 'thin o', 5);
        s += T(xr + w + 7, (i === 3 ? ya + 17 : (ya + yb2) / 2 + 4), tl, { c: 'sm' });
      });
    }
    if (o.nf !== undefined) {   // nivel freático, a la izquierda del pilote
      const yn = Y(o.nf);
      s += L(xs0, yn, xl, yn, 'nf') + '<polygon points="' + r1(xs0 + 8) + ',' + r1(yn - 9) + ' ' + r1(xs0 + 18) + ',' + r1(yn - 9) + ' ' + r1(xs0 + 13) + ',' + r1(yn - 1) + '" class="nft"/>';
    }
    if (o.dia) {                // diagrama a lo largo del fuste (tensión efectiva o rozamiento): pts = [[cota, valor], …]; labs = [[cota, valor, rótulo, dy], …]
      const d = o.dia, P = d.pts, pts = [[xr, Y(P[0][0])]].concat(P.map((q) => [xr + q[1] * d.k, Y(q[0])])).concat([[xr, Y(P[P.length - 1][0])]]);
      s += PG(pts, d.cls || 'tau');
      (d.labs || []).forEach((q) => { s += T(xr + q[1] * d.k + 7, Y(q[0]) + (q[3] === undefined ? 4 : q[3]), q[2], { c: 'sm' }); });
    }
    if (o.qp) {
      const yq = tip ? yend : Y(-24);
      s += AR(px, yq + 30, px, yq + 3, 'o') + T(px + 12, yq + 17, o.qp);
    }
    if (o.zonas && tip) {
      const xz = 204, ya = Y(tip + 5.1), yc = Y(tip - 2.55);
      s += '<g class="dm">' + L(xz, ya, xz, yc, 'dl') + L(xz - 4, ya, xz + 4, ya, 'dl') + L(xz - 4, yend, xz + 4, yend, 'dl') + L(xz - 4, yc, xz + 4, yc, 'dl') + '</g>';
      s += L(xr, ya, xz, ya, 'hair') + L(xr, yc, xz, yc, 'hair');
      s += T(xz + 7, (ya + yend) / 2 + 4 + (o.zdy || 0), o.zonas[0], { c: 'sm' }) + T(xz + 7, (yend + yc) / 2 + 4, o.zonas[1], { c: 'sm' });
    }
    return svg(W, Y(zb) + 2, s, 'Columna de terreno con los cuatro estratos, el pilote, el rozamiento por fuste y la punta');
  }

  /* ------------------------------------------------------------------ muro con agua */
  function muro(o) {
    const W = 360, sc = 46, ox = 40, oy = 262, yb = oy - 0.8 * sc, top = yb - 4 * sc, xs0 = ox + sc, xs1 = xs0 + 0.4 * sc, xh = ox + 3 * sc, ynf = top + sc;
    const diag = !!(o.pres || o.emp || o.q), xe0 = 206, xw0 = 268, kp = 2.2, lite = !!o.piv;
    let s = '', ymax = oy + 12;
    const xt = diag ? xh : 352;
    s += R(xs1, top, xt - xs1, ynf - top, 's1') + R(xs1, ynf, xt - xs1, oy - ynf, 'wat');
    s += R(0, yb, ox, oy - yb, 's2') + R(0, yb - 8, xs0, 8, 'sol');
    s += hatchGround(0, diag ? xh + 14 : 352, oy);
    s += '<path d="M' + r1(ox) + ' ' + r1(yb) + ' H' + r1(xs0) + ' V' + r1(top) + ' H' + r1(xs1) + ' V' + r1(yb) + ' H' + r1(xh) + ' V' + r1(oy) + ' H' + r1(ox) + ' Z" class="conc"/>';
    s += L(xs1, top, xt, top, 'gl');
    s += L(xs1, ynf, xt, ynf, 'nf') + '<polygon points="' + r1(xt - 20) + ',' + r1(ynf - 9) + ' ' + r1(xt - 10) + ',' + r1(ynf - 9) + ' ' + r1(xt - 15) + ',' + r1(ynf - 1) + '" class="nft"/>';
    if (diag || o.sv || o.arms) s += L(xh, top - 6, xh, oy, 'plane');
    if (o.dims) {
      s += T(226, top + 26, 'escorias', { c: 'bd' }) + T(226, ynf + 30, 'γ = 23 kN/m³', { c: 'sm' }) + T(226, ynf + 46, 'φ′ = 45°', { c: 'sm' }) + T(226, ynf + 78, 'con agua', { c: 'sm bl' });
      s += T(30, yb - 15, 'solera', { c: 'sm' });   // a la derecha de la cota de 4,00 m, que baja por x = 22
      s += DV(22, top, yb, '4,00 m') + DV(310, top, ynf, '1,00 m') + DV(310, ynf, yb, '3,00 m');
      s += '<g class="dm">' + L(ox, oy + 16, xh, oy + 16, 'dl') + [ox, xs0, xs1, xh].map((x) => L(x, oy + 12, x, oy + 20, 'dl')).join('') + '</g>';
      s += T((ox + xs0) / 2, oy + 30, '1,00', { a: 'm', c: 'dt' }) + T((xs0 + xs1) / 2, oy + 30, '0,40', { a: 'm', c: 'dt' }) + T((xs1 + xh) / 2, oy + 30, '1,60 m', { a: 'm', c: 'dt' });
      s += T(xh + 8, (yb + oy) / 2 + 4, '0,80 m', { c: 'dt' });
      ymax = oy + 36;
      if (o.K) s += T(226, ynf + 112, o.K, { c: 'bd' });
    }
    if (o.sv) {
      s += L(xh - 5, ynf, xh + 8, ynf, 'ln') + L(xh - 5, oy, xh + 8, oy, 'ln');
      s += T(xh + 12, ynf - 7, "{σ′|v} = " + o.sv[0]) + T(xh + 12, oy - 7, "{σ′|v} = " + o.sv[1]);
      s += DV(334, top, ynf, '1,00 m') + DV(334, ynf, oy, '3,80 m');
    }
    if (o.pres) {
      const real = !/\?/.test(o.pres.t[0] + o.pres.t[1] + o.pres.w), p1 = real ? 5.75 * kp : 9, p2 = real ? 18.1 * kp : 30, pw = real ? 38 * kp : 62, ce = real ? 'pe' : 'sk', cw = real ? 'pw' : 'sk';
      s += PG([[xe0, top], [xe0 + p1, ynf], [xe0 + p2, oy], [xe0, oy]], ce) + PG([[xw0, ynf], [xw0 + pw, oy], [xw0, oy]], cw);
      s += T(xe0, top - 10, 'Tierras', { c: 'bd o' }) + T(xw0 + 18, ynf - 10, 'Agua', { c: 'bd bl' });
      if (!lite) {
        if (!o.emp) s += T(xe0 + p1 + 5, ynf - 3, o.pres.t[0], { c: 'sm' });
        s += T(xe0, oy + 14, o.pres.t[1], { c: 'sm' }) + T(xw0 + pw, oy + 14, o.pres.w, { a: 'e', c: 'sm' });
      }
      if (o.emp) {
        s += L(xe0, ynf, xe0 + p1, ynf, 'hair') + L(xe0 + p1, ynf, xe0 + p1, oy, 'hair');
        if (!lite) s += T(xe0 + p1 + 6, ynf - 8, '{E|1}', { c: 'sm' }) + T(xe0 + 3, (ynf + oy) / 2, '{E|2}', { c: 'sm hp' }) + T(xe0 + p1 + 3, oy - 12, '{E|3}', { c: 'sm' }) + T(xw0 + 6, oy - 16, '{E|w}', { c: 'sm' });
      }
      ymax = Math.max(ymax, oy + 20);
    }
    if (o.arms || o.piv) {
      const ys = [oy - 4.1333 * sc, oy - 1.9 * sc, oy - 1.2667 * sc - 5, oy - 1.2667 * sc + 5], cl = ['o', 'o', 'o', 'bl'];
      ys.forEach((y, i) => { s += AR(xe0 - 3, y, xh + 2, y, cl[i], 6); });
      if (o.arms) {
        s += L(xs1, ys[0], xh, ys[0], 'hair') + L(xs1, ys[1], xh, ys[1], 'hair') + L(xs1, oy - 1.2667 * sc, xh, oy - 1.2667 * sc, 'hair');
        s += T(xh - 5, ys[0] - 4, '4,13 m', { a: 'e', c: 'sm' }) + T(xh - 5, ys[1] - 4, '1,90 m', { a: 'e', c: 'sm' }) + T(xh - 5, oy - 1.2667 * sc - 4, '1,27 m', { a: 'e', c: 'sm' });
      }
    }
    if (o.pesos) {
      const x1 = ox + 1.5 * sc, x2 = ox + 1.2 * sc, x3 = ox + 2.2 * sc;
      s += AR(x1, yb + 5, x1, oy - 4, 'b', 6) + AR(x2, top + 70, x2, top + 108, 'b', 6) + AR(x3, top + 88, x3, top + 126, 'b', 6);
      if (!lite) s += T(x1 + 8, oy - 12, o.pesos.W1, { c: 'sm' }) + T(xs0 - 8, top + 92, o.pesos.W2, { a: 'e', c: 'sm' }) + (diag ? T(x3, top + 82, o.pesos.W3, { a: 'm', c: 'sm' }) : T(x3 + 8, top + 110, o.pesos.W3, { c: 'sm' }));   // con los diagramas al lado no cabe a la derecha de la flecha: va encima
      if (o.xs) {
        s += CI(ox, oy, 4.5, 'pv') + T(ox - 8, oy + 15, 'O', { a: 'e', c: 'bd' });
        s += '<g class="dm">' + L(ox, oy + 18, x3, oy + 18, 'dl') + [ox, x2, x1, x3].map((x) => L(x, oy + 14, x, oy + 22, 'dl')).join('') + '</g>';
        s += T(x2 + 2, oy + 34, '1,20', { a: 'e', c: 'dt' }) + T(x1, oy + 47, '1,50', { a: 'm', c: 'dt' }) + T(x3 - 6, oy + 34, '2,20 m', { a: 's', c: 'dt' });
        ymax = oy + 52;
      }
    }
    if (o.piv) {
      s += CI(ox, oy, 4.5, 'pv') + T(ox - 8, oy + 15, 'O', { a: 'e', c: 'bd' });
      s += T(4, ymax + 14, 'vuelcan: los empujes', { c: 'o' }) + T(150, ymax + 14, 'sujetan: los pesos', { c: 'b' }); ymax += 18;
    }
    if (o.base) {
      const kb = 0.22, yq = oy + 7, sL = o.base.s[0] * kb, sR = o.base.s[1] * kb;
      s += PG([[ox, yq], [xh, yq], [xh, yq + sR], [ox, yq + sL]], o.base.real ? 'pr' : 'sk');
      const xr = ox + o.base.xR * sc;
      s += AR(xr, yq + Math.max(sL, 26) + 4, xr, oy + 2, 'b') + CI(ox, oy, 4.5, 'pv') + T(ox - 8, oy + 15, 'O', { a: 'e', c: 'bd' });
      const wr = Math.min(xh - ox, String(o.base.l[1]).length * 6.2);   // el rótulo del talón queda por debajo del canto inclinado en toda su anchura
      s += T(ox, yq + sL + 14, o.base.l[0], { c: 'sm' }) + T(xh, yq + Math.max(sR, sR + (sL - sR) * wr / (xh - ox)) + 12, o.base.l[1], { a: 'e', c: 'sm' });
      if (o.base.lx) s += DH(ox, xr, yq + sL + 26, o.base.lx);
      ymax = yq + sL + (o.base.lx ? 46 : 22);
    }
    if (o.q) {
      for (let x = xs1 + 8; x < xh + 20; x += 15) s += AR(x, top - 20, x, top - 2, 'o', 5);
      s += L(xs1 + 8, top - 20, xh + 23, top - 20, 'ost') + T(xh + 30, top - 14, o.q);
      s += R(xe0, top, 18, oy - top, 'sk') + AR(xe0 - 3, (top + oy) / 2, xh + 2, (top + oy) / 2, 'o', 6);
      s += T(xe0 + 26, (top + oy) / 2 - 8, '{E|q} = {K} · {q} · {H}') + T(xe0 + 26, (top + oy) / 2 + 10, 'a 2,40 m de la base', { c: 'sm' }) + T(xe0 + 26, top + 16, '{K} · {q}', { c: 'sm' });
    }
    if (o.tot) { const xq = o.pres ? xe0 - 6 : 4; s += T(xq, ymax + 13, o.tot[0]) + T(xq, ymax + 31, o.tot[1]); ymax += 35; }
    if (o.emp && !lite && /=/.test(o.emp.E1)) { s += T(4, ymax + 14, o.emp.E1 + '\u2003' + o.emp.E2 + '\u2003' + o.emp.E3 + '\u2003' + o.emp.Ew + '\u2003kN/m', { c: 'sm' }); ymax += 18; }
    if (o.Md) { s += T(4, ymax + 16, o.Md); ymax += 20; }
    return svg(W, ymax + 6, s, 'Sección del muro con el relleno, el agua y las fuerzas del paso');
  }

  /* ------------------------------------------------------------------ portada: los tres elementos en un mismo terreno */
  function panorama(pr, px) {
    px = px || '';
    const W = 720, H = 290, yg = 112, yb = yg + 26;
    const fill = (id, x, y, w, h, p, fromTop) => '<clipPath id="cp-' + px + id + '"><rect x="' + x + '" y="' + r1(fromTop ? y : y + h * (1 - p)) + '" width="' + w + '" height="' + r1(h * p) + '"/></clipPath>';
    let s = '<defs>' + fill('zapata', 50, 30, 170, yg + 26, pr[0], false) + fill('pilote', 320, 40, 80, H - 40, pr[1], true) + fill('muro', 520, 8, 150, yg + 50, pr[2], false) + '</defs>';
    s += R(0, yg, W, 50, 's1') + R(0, yg + 50, W, 56, 's2') + R(0, yg + 106, W, 40, 's3') + R(0, yg + 146, W, H - yg - 146, 's4');
    s += R(586, 30, W - 586, yg - 30, 's1') + R(586, 64, W - 586, yb + 28 - 64, 'wat');
    const zp = 'M60 ' + (yg + 18) + ' h140 v34 h-140 z M116 ' + (yg + 18) + ' v-' + (yg - 20) + ' h28 v' + (yg - 20) + ' z';
    const pp = 'M326 ' + (yg + 4) + ' h68 v20 h-68 z M348 ' + (yg + 24) + ' h24 v' + (H - yg - 38) + ' h-24 z M346 ' + (yg + 4) + ' v-' + (yg - 40) + ' h28 v' + (yg - 40) + ' z';
    const mp = 'M530 ' + yb + ' H566 V14 H586 V' + yb + ' H660 V' + (yb + 28) + ' H530 Z';
    [['zapata', zp], ['pilote', pp], ['muro', mp]].forEach((e) => {
      s += '<path d="' + e[1] + '" class="ghost"/>' + '<path d="' + e[1] + '" class="conc" clip-path="url(#cp-' + px + e[0] + ')"/>';
    });
    s += L(0, yg, 566, yg, 'gl') + L(586, 30, W, 30, 'gl') + L(586, 64, W, 64, 'nf');
    return svg(W, H, s, 'Sección de un terreno con una zapata, un pilote y un muro de contención');
  }

  /* ------------------------------------------------------------------ sección de hormigón: armado y, a su derecha, deformaciones, fuerzas o acciones */
  function barsRow(xa, bw, y, nb, phi, sc, cls) {     /* nb barras entre los recubrimientos laterales (50 mm al centro de la barra) */
    let s = ''; const rr = Math.max(2.3, phi * sc / 2), x0 = xa + 50 * sc, x1 = xa + bw - 50 * sc;
    for (let i = 0; i < nb; i++) s += CI(nb === 1 ? (x0 + x1) / 2 : x0 + (x1 - x0) * i / (nb - 1), y, r1(rr), cls);
    return s;
  }
  function sec(o) {
    const W = 360, y0 = 40, pan = o.eps ? 'eps' : (o.F ? 'F' : (o.ext ? 'ext' : ''));
    const sc = Math.min((pan ? 104 : 150) / o.b, 118 / o.h), bw = o.b * sc, hw = o.h * sc;
    const xa = pan ? 34 : (W - bw) / 2, xb = xa + bw, yh = y0 + hw, yd = y0 + o.d * sc, yd2 = o.d2 ? y0 + o.d2 * sc : 0;
    const yx = o.x ? y0 + o.x * sc : 0, yb = o.x ? y0 + 0.8 * o.x * sc : 0, mid = xa + bw / 2;
    let s = '', ymax = yh + 8;
    /* --- la sección */
    s += R(xa, y0, bw, hw, 'conc');
    if (o.blk && o.x) s += R(xa, y0, bw, yb - y0, 'blk');
    s += '<rect x="' + r1(xa + 30 * sc) + '" y="' + r1(y0 + 30 * sc) + '" width="' + r1(bw - 60 * sc) + '" height="' + r1(hw - 60 * sc) + '" rx="3" class="cer' + (o.cerco ? ' hi' : '') + '"/>';
    s += R(xa, y0, bw, hw, 'out');
    if (o.n1) s += barsRow(xa, bw, yd, o.n1, o.f1, sc, 'bar');
    else s += L(xa + 50 * sc, yd, xb - 50 * sc, yd, 'unkl');
    if (o.l1 || o.u1) { s += T(mid, yh + 14, o.l1 || o.u1, { a: 'm', c: 'sm' }); ymax = yh + 20; }
    if (o.n2) s += barsRow(xa, bw, yd2, o.n2, o.f2, sc, o.ghost2 ? 'bar gh' : 'bar');
    else if (o.u2) s += L(xa + 50 * sc, yd2, xb - 50 * sc, yd2, 'unkl');
    if (o.l2 || o.u2) s += T(mid, y0 - 7, o.n2 ? o.l2 + (o.ghost2 ? ', sin contar' : '') : o.u2, { a: 'm', c: 'sm' });
    if (o.a && o.n1 > 1) {
      const rr = Math.max(2.3, o.f1 * sc / 2), p1 = xa + 50 * sc, p2 = p1 + (bw - 100 * sc) / (o.n1 - 1), ya = yd - rr - 9;
      s += L(p1 + rr, ya, p2 - rr, ya, 'dl') + L(p1 + rr, ya - 4, p1 + rr, ya + 4, 'dl') + L(p2 - rr, ya - 4, p2 - rr, ya + 4, 'dl') + T((p1 + p2) / 2 + 12, ya - 6, o.a, { a: 'm', c: 'sm' });
    }
    if (o.dims) {
      const yq = yh + (o.l1 || o.u1 ? 28 : 14);
      s += DH(xa, xb, yq, o.b + ' mm') + DV(xa - 13, y0, yh, o.h + ' mm'); ymax = yq + 19;
    }
    if (o.dd) s += DV(xb + 21, y0, yd, o.dd) + L(xb + 2, yd, xb + 26, yd, 'gd');
    if (o.cerco) { s += T(mid, ymax + 12, o.cerco, { a: 'm', c: 'sm o' }); ymax += 18; }
    /* --- fibra neutra y su límite, de lado a lado */
    if (o.x && pan === 'eps') s += L(xa - 6, yx, 352, yx, 'axis');
    if (o.xl && pan === 'eps') s += L(xa - 6, y0 + o.xl * sc, 352, y0 + o.xl * sc, 'plane');
    /* --- plano de deformaciones */
    if (pan === 'eps') {
      const xz = 246, eb = 3.5 * (o.h - o.x) / o.x, ke = Math.min(8, 56 / eb), e1 = 3.5 * (o.d - o.x) / o.x, e2 = o.d2 ? 3.5 * (o.x - o.d2) / o.x : 0;
      s += PG([[xz, y0], [xz + 3.5 * ke, y0], [xz, yx]], 'pr') + PG([[xz, yx], [xz - eb * ke, yh], [xz, yh]], 'pe') + L(xz, y0 - 3, xz, yh + 3, 'dl');
      s += T(xz + 3, y0 - 7, o.eps.c, { c: 'sm' });
      if (o.eps.s1) s += L(xb, yd, xz - e1 * ke, yd, 'gd') + CI(xz - e1 * ke, yd, 2.6, 'pt2') + T(xz - e1 * ke - 7, yd - 5, o.eps.s1, { a: 'e', c: 'sm' });
      if (o.eps.s2) s += L(xb, yd2, xz + e2 * ke, yd2, 'gd') + CI(xz + e2 * ke, yd2, 2.6, 'pt2') + T(xz - 7, yd2 - 5, o.eps.s2, { a: 'e', c: 'sm' });   /* a la izquierda, como el de tracción: la derecha queda para x y su límite */
      const yl = o.xl ? y0 + o.xl * sc : 0, deep = o.xl && o.x > o.xl;      /* el rótulo de la línea más profunda va por debajo; el de la otra, por encima */
      if (o.lx) s += T(352, o.xl ? (deep ? yx + 11 : yx - 4) : yx - 4, o.lx, { a: 'e', c: 'sm' });
      if (o.lxl) s += T(352, deep ? yl - 4 : yl + 11, o.lxl, { a: 'e', c: 'sm r' });
    }
    /* --- fuerzas sobre el corte */
    if (pan === 'F') {
      const xc = 180, yc = (y0 + yb) / 2;
      s += R(xc, y0, 30, yb - y0, 'pr') + L(xc, y0 - 3, xc, yh + 3, 'ln');
      if (o.blk) s += T(xc + 35, yb + 11, o.blk, { c: 'sm' });          /* profundidad del bloque, junto a su esquina inferior */
      if (o.F.c) s += AR(xc + 62, yc, xc + 32, yc, 'b') + T(xc + 66, yc + 4, o.F.c);
      if (o.F.s2) s += AR(xc + 27, yd2, xc + 2, yd2, '') + T(xc + 1, y0 - 7, o.F.s2);
      if (o.F.N) { const yn = y0 + hw / 2; s += AR(xc + 44, yn, xc + 2, yn, '') + T(xc + 48, yn + 4, o.F.N); }
      if (o.F.s1) s += AR(xc + 2, yd, xc + 44, yd, '') + T(xc + 48, yd + 4, o.F.s1);
      if (o.note) { s += T(xc, yh + 16, o.note, { c: 'bd' }); ymax = Math.max(ymax, yh + 22); }
    }
    /* --- acciones exteriores */
    if (pan === 'ext') {
      const xc = 186, yn = y0 + hw / 2;
      s += L(xc, y0 - 3, xc, yh + 3, 'ln');
      if (o.ext.M) s += ARC(xc + 34, y0 + 24, 15, -165, -15, 'o') + T(xc + 56, y0 + 22, o.ext.M, { c: 'o' });
      if (o.ext.N) s += AR(xc + 46, yn, xc + 2, yn, '') + T(xc + 50, yn + 4, o.ext.N);
      if (o.ext.e) s += CI(xc, yd, 3, 'bar') + L(xb, yd, xc, yd, 'gd') + DV(xc - 15, yn, yd, o.ext.e);
      if (o.ext.Ms) s += T(xc + 9, yd + 5, o.ext.Ms, { c: 'b' });
    }
    if (!pan && o.note) { s += T(mid, ymax + 12, o.note, { a: 'm', c: 'bd' }); ymax += 18; }
    return svg(W, ymax, s, 'Sección de hormigón de ' + o.b + ' por ' + o.h + ' milímetros' + (pan === 'eps' ? ', con su plano de deformaciones' : (pan === 'F' ? ', con las fuerzas sobre la sección' : '')));
  }

  /* ------------------------------------------------------------------ portada de hormigón: tres secciones que se hormigonan con el avance */
  function panoramaH(pr) {
    const W = 720, H = 206, k = 0.36, yb = H - 1;
    const S = [{ id: 'dimensionar', cx: 120, b: 250, h: 350, d: 300, n1: 3, f1: 20, fin: 1 }, { id: 'compresion', cx: 360, b: 500, h: 300, d: 250, n1: 7, f1: 25, n2: 3, f2: 16, fin: 1 },
               { id: 'comprobar', cx: 600, b: 300, h: 450, d: 400, n1: 4, f1: 32, n2: 2, f2: 20 }];
    let defs = '', s = '';
    S.forEach((q, i) => {
      const bw = q.b * k, hw = q.h * k, x = q.cx - bw / 2, y = yb - hw, p = pr[i], on = !q.fin || p >= 0.999;
      defs += '<clipPath id="ch-' + q.id + '"><rect x="' + r1(x - 2) + '" y="' + r1(y + hw * (1 - p)) + '" width="' + r1(bw + 4) + '" height="' + r1(hw * p + 2) + '"/></clipPath>';
      s += R(x, y, bw, hw, 'ghost') + '<g clip-path="url(#ch-' + q.id + ')">' + R(x, y, bw, hw, 'conc') + '</g>';
      s += '<rect x="' + r1(x + 30 * k) + '" y="' + r1(y + 30 * k) + '" width="' + r1(bw - 60 * k) + '" height="' + r1(hw - 60 * k) + '" rx="4" class="cer"/>';
      if (on) s += barsRow(x, bw, y + q.d * k, q.n1, q.f1, k, 'bar') + (q.n2 ? barsRow(x, bw, y + 50 * k, q.n2, q.f2, k, 'bar') : '');
    });
    return svg(W, H, '<defs>' + defs + '</defs>' + s, 'Tres secciones de hormigón armado: una de 250 por 350, una viga plana de 500 por 300 y una viga de 300 por 450');
  }

  /* ------------------------------------------------------------------ pilote sencillo: un solo estrato (ejercicios sencillos) */
  function pilS(o) {
    const W = 360, m = 13, y0 = 34, Y = (z) => y0 - z * m, zb = o.zb || -19, xs0 = 42, xs1 = 352, px = 96, pw = 26, xl = px - pw / 2, xr = px + pw / 2;
    let s = R(xs0, y0, xs1 - xs0, Y(zb) - y0, 's3') + L(xs0, y0, xs1, y0, 'gl');
    s += T(226, y0 + 26, o.suelo || 'Arena densa', { c: 'bd' }) + T(226, y0 + 44, o.capl || '{N|SPT} = 30', { c: 'sm' }) + T(226, y0 + 60, 'en toda la altura', { c: 'sm' });
    s += T(xs0 - 6, y0 + 4, '0', { a: 'e', c: 'sm' }) + L(xs0 - 3, y0, xs0, y0, 'dl');
    const tip = o.tip, yend = tip ? Y(tip) : Y(-11);
    s += R(xl, y0, pw, yend - y0, 'conc');
    if (!tip) s += L(xl, yend, xl, Y(-15), 'unkl') + L(xr, yend, xr, Y(-15), 'unkl') + T(xr + 12, Y(-13) + 4, o.L || '{L} = ?');
    else {
      s += T(xs0 - 6, yend + 4, String(tip).replace('.', ',').replace('-', '−'), { a: 'e', c: 'sm bd' }) + L(xs0 - 3, yend, xs0, yend, 'dl');
      if (o.L) s += DV(xl - 14, y0, yend, o.L);
    }
    s += AR(px, 3, px, y0 - 1) + T(px + 10, 15, o.N || '1200 kN') + T(px + 76, 15, o.D || '');
    if (o.tau) {
      const w = o.tau.real ? 30 : 24, yt = y0 + 1, ye = yend - 1;
      s += R(xr, yt, w, ye - yt, o.tau.real ? 'tau' : 'sk');
      for (let y = yt + 12; y < ye - 4; y += 15) s += AR(xr + w - 1, y + 5, xr + w - 1, y - 4, 'thin o', 5);
      const yl = Math.min(ye - 24, Y(-7));
      s += T(xr + w + 8, yl, o.tau.lab, { c: 'sm' });
      if (o.tau.lab2) s += T(xr + w + 8, yl + 17, o.tau.lab2, { c: 'sm' });
    }
    if (o.qp) { const yq = tip ? yend : Y(-15); s += AR(px, yq + 30, px, yq + 3, 'o') + T(px + 12, yq + 14, o.qp); }
    if (o.zonas && tip) {
      const xz = 196, ya = Y(tip + 6 * 0.6), yc = Y(tip - 3 * 0.6);
      s += '<g class="dm">' + L(xz, ya, xz, yc, 'dl') + L(xz - 4, ya, xz + 4, ya, 'dl') + L(xz - 4, yend, xz + 4, yend, 'dl') + L(xz - 4, yc, xz + 4, yc, 'dl') + '</g>';
      s += L(xr, ya, xz, ya, 'hair') + L(xr, yc, xz, yc, 'hair');
      s += T(xz + 7, (ya + yend) / 2 + 4, o.zonas[0], { c: 'sm' }) + T(xz + 7, (yend + yc) / 2 + 5, o.zonas[1], { c: 'sm' });
    }
    return svg(W, Y(zb) + 2, s, 'Pilote en un terreno de un solo estrato, con la carga, el rozamiento por fuste y la punta');
  }

  /* ------------------------------------------------------------------ muro sencillo: en ménsula, relleno seco (ejercicios sencillos) */
  function muroS(o) {
    const W = 360, sc = 46, ox = 40, oy = 252, yb = oy - 0.5 * sc, top = yb - 3.5 * sc, xs0 = ox + 0.6 * sc, xs1 = xs0 + 0.3 * sc, xh = ox + 2.9 * sc;
    const diag = !!o.emp, xe0 = 214, kp = 2.6;
    let s = '', ymax = oy + 12;
    const xt = diag ? xh : 352;
    s += R(xs1, top, xt - xs1, oy - top, 's1') + R(0, yb, ox, oy - yb, 's2');
    s += hatchGround(0, xs0, yb) + hatchGround(0, diag ? xh + 14 : 352, oy);
    s += '<path d="M' + r1(ox) + ' ' + r1(yb) + ' H' + r1(xs0) + ' V' + r1(top) + ' H' + r1(xs1) + ' V' + r1(yb) + ' H' + r1(xh) + ' V' + r1(oy) + ' H' + r1(ox) + ' Z" class="conc"/>';
    s += L(xs1, top, xt, top, 'gl');
    if (diag) s += L(xh, top - 6, xh, oy, 'plane');
    if (o.dims) {
      s += T(226, top + 30, 'relleno', { c: 'bd' }) + T(226, top + 48, 'γ = 18 kN/m³', { c: 'sm' }) + T(226, top + 64, 'φ′ = 30°', { c: 'sm' }) + T(226, top + 80, 'seco, sin sobrecarga', { c: 'sm' });
      s += DV(22, top, oy, '4,00 m') + DV(xh + 22, top, yb, '3,50 m') + T(xh + 8, (yb + oy) / 2 + 4, '0,50 m', { c: 'dt' });
      s += '<g class="dm">' + L(ox, oy + 16, xh, oy + 16, 'dl') + [ox, xs0, xs1, xh].map((x) => L(x, oy + 12, x, oy + 20, 'dl')).join('') + '</g>';
      s += T((ox + xs0) / 2, oy + 30, '0,60', { a: 'm', c: 'dt' }) + T((xs0 + xs1) / 2, oy + 42, '0,30', { a: 'm', c: 'dt' }) + T((xs1 + xh) / 2, oy + 30, '2,00 m', { a: 'm', c: 'dt' });
      s += T(xh + 30, oy + 30, 'apoyo: φ′ = 33°', { c: 'sm' });
      ymax = oy + 48;
    }
    if (diag) {
      const real = !!o.emp.real, pb = real ? 24 * kp : 52;
      s += PG([[xe0, top], [xe0 + pb, oy], [xe0, oy]], real ? 'pe' : 'sk');
      s += T(xe0, top - 10, 'Empuje de tierras', { c: 'bd o' }) + T(xe0 + pb, oy + 14, o.emp.p, { a: 'e', c: 'sm' });
      const yE = oy - sc * 4 / 3;
      s += AR(xe0 - 3, yE, xh + 2, yE, 'o', 7) + T(xe0 + pb * (4 - 4 / 3) / 4 + 8, yE + 4, o.emp.E, { c: 'o' });
      if (o.emp.y) s += DV(xe0 - 12, yE, oy, o.emp.y);
      ymax = Math.max(ymax, oy + 20);
    }
    if (o.pesos) {
      const x1 = ox + 1.45 * sc, x2 = ox + 0.75 * sc, x3 = ox + 1.9 * sc;
      s += AR(x1, yb + 4, x1, oy - 3, 'b', 6) + AR(x2, top + 60, x2, top + 98, 'b', 6) + AR(x3, top + 70, x3, top + 108, 'b', 6);
      s += T(x1 + 7, oy - 7, o.pesos.W1, { c: 'sm' }) + T(xs0 - 7, top + 84, o.pesos.W2, { a: 'e', c: 'sm' }) + T(x3, top + 62, o.pesos.W3, { a: 'm', c: 'sm' });
    }
    if (o.O) {
      s += CI(ox, oy, 4.5, 'pv') + T(ox - 8, oy + 15, 'O', { a: 'e', c: 'bd' });
      ymax = Math.max(ymax, oy + 22);
    }
    if (o.desl) {
      for (let x = ox + 14; x < xh - 6; x += 22) s += AR(x + 14, oy + 7, x, oy + 7, 'b', 5);
      s += T(ox, oy + 24, o.desl, { c: 'b' }); ymax = Math.max(ymax, oy + 30);
    }
    if (o.tot) { s += T(4, ymax + 14, o.tot[0]) + (o.tot[1] ? T(4, ymax + 32, o.tot[1]) : ''); ymax += o.tot[1] ? 36 : 18; }
    return svg(W, ymax + 6, s, 'Sección del muro en ménsula con el relleno y las fuerzas del paso');
  }

  G.FIG = { zap: zap, fases: fases, planta: planta, circ: circ, pil: pil, muro: muro, panorama: panorama, sec: sec, panoramaH: panoramaH, pilS: pilS, muroS: muroS, panoramaS: (pr) => panorama(pr, 's-') };
})(typeof window !== 'undefined' ? window : globalThis);
