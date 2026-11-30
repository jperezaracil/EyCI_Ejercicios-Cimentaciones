/* Práctica guiada: estado, pantallas y corrección. Sin dependencias: los datos (DOC), las imágenes (IMG) y los dibujos (FIG) van en la misma página. */
(function () {
  'use strict';
  const DOC = window.DOC, IMG = window.IMG, FIG = window.FIG;
  const KEY = 'eyci-cimentaciones-guiada-v1';
  const app = document.getElementById('app'), totEl = document.getElementById('tot'), homeLink = document.getElementById('home');
  const EX = {}; DOC.ejercicios.forEach((e, i) => { e.i = i; EX[e.id] = e; });
  let mem = {}, PROF = false, cur = null, open = {};

  function load() { try { const s = window.localStorage.getItem(KEY); mem = (s && JSON.parse(s)) || {}; } catch (e) { mem = {}; } }
  function save() { try { window.localStorage.setItem(KEY, JSON.stringify(mem)); } catch (e) { /* sin almacenamiento: se sigue en memoria */ } }
  const stOf = (ex, p) => (PROF ? { st: 'ok', tries: 0 } : ((mem[ex.id] || {})[p.id] || null));
  const isDone = (ex, p) => { const s = stOf(ex, p); return !!(s && s.st); };
  const nDone = (ex) => ex.pasos.filter((p) => isDone(ex, p)).length;
  const actIdx = (ex) => ex.pasos.findIndex((p) => !isDone(ex, p));
  const href = (id) => '#' + (PROF ? 'profesor' + (id ? '/' : '') : '') + (id || '');
  const attr = (s) => String(s).replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;');

  const IC = {
    ok: '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M4 10.5l4 4 8-9" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    no: '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M5 5l10 10M15 5L5 15" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg>',
    al: '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M10 3l8 14H2z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="M10 8v4.5M10 14.6v.4" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
    bk: '<svg viewBox="0 0 20 20" width="16" height="16" aria-hidden="true"><path d="M12 4l-6 6 6 6" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
  };

  /* ---------------------------------------------------------------- piezas */
  function figHTML(sp, cls) {
    if (!sp) return '';
    if (sp.t === 'img') return '<figure class="figbox ' + (cls || '') + '"><img src="' + IMG[sp.src] + '" alt="' + attr(sp.alt) + '" width="' + IMG[sp.src + '_w'] + '" height="' + IMG[sp.src + '_h'] + '">' + (sp.cap ? '<figcaption>' + sp.cap + '</figcaption>' : '') + '</figure>';
    return '<figure class="figbox ' + (cls || '') + '">' + FIG[sp.t](sp) + '</figure>';
  }
  function meter(m) {
    const r = m.val / m.lim, pct = Math.round(r * 100), over = r > 1.0005, cls = over ? 'over' : (r > 0.9 ? 'warn' : 'fine');
    const w = Math.min(100, r / 1.25 * 100).toFixed(1), est = over ? 'no cumple' : 'cumple';
    return '<div class="meter ' + cls + '" role="img" aria-label="' + attr(m.nom + ': ' + m.lv + ', ' + m.ll + '. ' + pct + ' %, ' + est) + '">' +
      '<div class="mt-h"><span>' + m.nom + '</span><b>' + pct + ' %</b></div>' +
      '<div class="mt-track"><div class="mt-fill" style="width:' + w + '%"></div><div class="mt-lim" style="left:80%"></div></div>' +
      '<div class="mt-f"><span>' + m.lv + '</span><span class="mt-s">' + (over ? IC.no : IC.ok) + est + '</span><span>' + m.ll + '</span></div></div>';
  }
  function seg(g) {
    let bar = g.parts.map((p) => '<div class="sg-p" style="flex:' + Math.round(p.v) + ' 1 0;background:' + p.c + '">' + p.vs + '</div>').join('');
    if (g.falta) bar += '<div class="sg-f" style="flex:' + Math.round(g.falta.v) + ' 1 0">faltan ' + g.falta.vs + '</div>';
    const leg = g.parts.map((p) => '<li><i style="background:' + p.c + '"></i>' + p.n + ': ' + p.vs + ' kN</li>').join('');
    const al = g.nom + ': ' + g.parts.map((p) => p.n + ' ' + p.vs + ' kN').join(', ') + (g.falta ? '; faltan ' + g.falta.vs + ' kN' : '') + '. ' + g.lo;
    return '<div class="seg" role="img" aria-label="' + attr(al) + '"><div class="sg-n">' + g.nom + '</div><div class="sg-bar">' + bar + '</div><div class="sg-o">' + g.lo + '</div><ul class="sg-leg">' + leg + '</ul></div>';
  }
  const extras = (l) => (l || []).map((x) => (x.t === 'meter' ? meter(x) : seg(x))).join('');
  function chips(p) {
    let h = p.campos.map((c) => '<span>' + c.nomh + ' = ' + c.vs + (c.u ? ' ' + c.u : '') + '</span>').join('');
    if (p.op) h += '<span>' + p.op.chip + '</span>';
    return h;
  }

  /* ---------------------------------------------------------------- portada */
  function viewHome() {
    let h = '<div class="wrap">';
    DOC.grupos.forEach((g, gi) => {
      const exs = DOC.ejercicios.filter((e) => e.grupo === g.id), tag = gi ? 'h2' : 'h1';
      const pr = (g.pids || exs.map((e) => e.id)).map((id) => { const e = exs.filter((q) => q.id === id)[0]; return e ? nDone(e) / e.pasos.length : 0; });   // el dibujo de cabecera sigue a los ejercicios que nombra el grupo
      h += '<section class="hero' + (gi ? ' otro' : '') + '"><' + tag + ' class="ht">' + g.titulo + '</' + tag + '><p>' + g.texto + '</p>' +
        '<figure class="pano">' + FIG[g.pano](pr) + '</figure><div class="pano-l" aria-hidden="true">' + g.rot.map((r) => '<span>' + r + '</span>').join('') + '</div></section>';
      h += '<ol class="exs">';
      exs.forEach((e) => {
        const d = nDone(e), n = e.pasos.length, lab = d === 0 ? 'Empezar' : (d === n ? 'Repasar' : 'Seguir');
        h += '<li><a href="' + href(e.id) + '"><h3>' + e.titulo + '</h3><p>' + e.lema + '</p>' +
          '<div class="pg"><span class="bar"><i style="width:' + Math.round(100 * d / n) + '%"></i></span><span>' + (d === n ? 'Terminado' : d + ' de ' + n + ' pasos') + '</span></div>' +
          '<span class="go' + (d === n ? ' done' : '') + '">' + lab + '</span></a></li>';
      });
      h += '</ol>';
    });
    h += '<section class="how"><h2>Cómo funciona</h2><ul>' +
      '<li>Escribe tu resultado en cada casilla y pulsa «Comprobar». Vale la coma o el punto decimal.</li>' +
      '<li>Si no coincide, la página intenta decirte en qué te has equivocado. Tienes una pista en cada paso y, tras dos intentos, la solución.</li>' +
      '<li>Cada paso resuelto te deja los valores con los que seguir. Tu avance se guarda en este navegador.</li></ul></section>' +
      '<footer class="foot">' + DOC.curso + '</footer></div>';
    app.innerHTML = h;
  }
  function activeCard(p, s) {
    const tries = (s && s.tries) || 0, pid = p.id;
    let h = '<div class="card"><p class="txt">' + p.texto + '</p><div class="cols"><div>' + figHTML(p.fig.a) + extras(p.xa) + '</div><div class="work"><form novalidate data-p="' + pid + '">';
    let hc = '', ho = '';
    p.campos.forEach((c) => {
      const id = 'i-' + pid + '-' + c.id;
      hc += '<div class="fld" data-f="' + c.id + '"><label for="' + id + '">' + c.labh + '<span aria-hidden="true">=</span></label><div class="in">' +
        '<input id="' + id + '" type="text" inputmode="decimal" autocomplete="off" autocapitalize="off" spellcheck="false" enterkeyhint="done" placeholder="0,00" aria-describedby="m-' + id + '">' +
        (c.u ? '<span class="u">' + c.u + '</span>' : '') + '<span class="mk"></span></div><div class="msg" id="m-' + id + '" hidden></div></div>';
    });
    if (p.op) {
      ho = '<fieldset class="op"><legend>' + p.op.q + '</legend><div class="os">' +
        p.op.ops.map((o, k) => '<label><input type="radio" name="o-' + pid + '" value="' + k + '">' + o.t + '</label>').join('') + '</div><div class="msg" hidden></div></fieldset>';
    }
    h += p.op1 ? ho + hc : hc + ho;                      /* op1: la pregunta va antes que las casillas (primero se elige, luego se calcula) */
    h += '<div class="acts"><button type="submit" class="btn pri">Comprobar</button><button type="button" class="btn" data-a="pista" aria-expanded="false">Pista</button>' +
      '<button type="button" class="btn txtb" data-a="sol"' + (tries >= 2 ? '' : ' hidden') + '>Ver solución</button></div></form>' +
      '<div class="fb" role="status" aria-live="polite"></div><div class="hint" hidden><b>Pista.</b> ' + p.pista + '</div></div></div></div>';
    return h;
  }
  function doneCard(p, s, fresh) {
    return '<div class="card"><div class="offi">' + chips(p) + '</div><div class="cols"><div>' + figHTML(p.fig.d, fresh ? 'swap' : '') + '</div><div class="work">' + extras(p.xd) +
      (p.lect ? '<p class="lect">' + p.lect + '</p>' : '') +
      '<details class="soln"' + (s.st === 'sol' || PROF ? ' open' : '') + '><summary>Desarrollo</summary><div class="dev">' + p.sol.join('') + '</div></details></div></div></div>';
  }
  function viewEx(ex, fresh) {
    cur = ex;
    const ai = actIdx(ex), n = ex.pasos.length;
    let h = '<div class="wrap wide"><a class="back" href="' + href('') + '">' + IC.bk + 'Todos los ejercicios</a>' +
      '<header class="exh"><h1>' + ex.titulo + '</h1><p class="lema">' + ex.lema + '</p></header>' +
      '<section class="enun" aria-label="Enunciado">' + figHTML(ex.fig) + '<div><ul>' + ex.enun.map((x) => '<li>' + x + '</li>').join('') + '</ul>' +
      '<p class="nota">' + ex.nota + '</p><p class="pide"><b>Se pide.</b> ' + ex.pide + '</p></div></section><ol class="steps">';
    ex.pasos.forEach((p, i) => {
      const s = stOf(ex, p), done = !!(s && s.st), act = i === ai, isOpen = act || (done && (PROF || !!open[p.id]));
      h += '<li class="step ' + (done ? 'done ' + s.st : (act ? 'act' : 'lock')) + '" id="p-' + p.id + '" data-p="' + p.id + '">' +
        '<div class="num" aria-hidden="true">' + (done && s.st === 'ok' ? IC.ok : (i + 1)) + '</div><div class="sb">';
      if (done) h += '<h3 class="st-t"><button type="button" class="sh" data-a="tog" aria-expanded="' + isOpen + '"><span class="sr">Paso ' + (i + 1) + (s.st === 'sol' ? ', solución vista: ' : ', resuelto: ') + '</span><span>' + p.titulo + '</span>' +
        (PROF ? '' : '<span class="chev">' + (isOpen ? 'Ocultar' : 'Ver') + '</span>') + '</button></h3>';
      else h += '<h3 class="st-t"><span class="sr">Paso ' + (i + 1) + (act ? ': ' : ', pendiente: ') + '</span>' + p.titulo + '</h3>';
      if (done && !isOpen) h += '<div class="res">' + chips(p) + '</div>';
      if (act) h += activeCard(p, s);
      else if (done && isOpen) h += doneCard(p, s, fresh === p.id);
      h += '</div></li>';
    });
    h += '</ol>';
    if (ai < 0) {
      const f = ex.fin, vist = PROF ? 0 : ex.pasos.filter((p) => stOf(ex, p).st === 'sol').length, nx = DOC.ejercicios[(ex.i + 1) % DOC.ejercicios.length];
      h += '<section class="fin" id="fin"><h2>' + f.titulo + '</h2>' +
        (PROF ? '' : '<p class="sc">' + (vist ? 'Has resuelto ' + (n - vist) + ' de ' + n + ' pasos por tu cuenta.' : 'Has resuelto los ' + n + ' pasos por tu cuenta.') + '</p>') +
        '<table>' + f.filas.map((r) => '<tr><th scope="row">' + r[0] + '</th><td>' + r[1] + '</td></tr>').join('') + '</table>' +
        '<p class="idea">' + f.idea + '</p>' + figHTML(f.fig) +
        '<div class="acts"><a class="btn" href="' + href(nx.id) + '">Siguiente: ' + nx.tipo.toLowerCase() + '</a><a class="btn ghost" href="' + href('') + '">Volver al inicio</a></div></section>';
    }
    if (!PROF) h += '<p class="reset"><button type="button" data-a="reset">Empezar de nuevo este ejercicio</button></p>';
    h += '</div>';
    app.innerHTML = h;
  }

  /* ---------------------------------------------------------------- corrección */
  /* Lo escrito, como número. Devuelve las lecturas posibles: «9.000» o «4,540» pueden ser nueve mil o nueve con tres decimales,
     y se prueban las dos; con coma y punto a la vez, el último es el decimal. Lista vacía si no es un número. */
  function parseNum(raw) {
    const s = String(raw).replace(/[\s  ]/g, '').replace(/−/g, '-'), out = [];
    const push = (t) => { if (/^-?(\d+\.?\d*|\.\d+)$/.test(t)) { const x = parseFloat(t); if (out.indexOf(x) < 0) out.push(x); } };
    if (s.indexOf(',') >= 0 && s.indexOf('.') >= 0) {
      const dec = s.lastIndexOf(',') > s.lastIndexOf('.') ? ',' : '.', mil = dec === ',' ? '.' : ',';
      push(s.split(mil).join('').replace(dec, '.'));
    } else {
      push(s.replace(',', '.'));
      if (/^-?\d{1,3}([.,]\d{3})+$/.test(s)) push(s.replace(/[.,]/g, ''));
    }
    return out;
  }
  function judge(c, xs) {
    for (let k = 0; k < xs.length; k++) if (Math.abs(xs[k] - c.v) <= c.tol) return { ok: true };
    for (let k = 0; k < xs.length; k++) for (let i = 0; i < c.errs.length; i++) if (Math.abs(xs[k] - c.errs[i].v) <= c.errs[i].t) return { ok: false, m: c.errs[i].m };
    if (xs.length === 1) {
      const x = xs[0];
      if (c.u) {
        const fs = [10, 100, 1000, 0.1, 0.01, 0.001];
        for (let i = 0; i < fs.length; i++) if (Math.abs(x * fs[i] - c.v) <= c.tol) return { ok: false, m: 'El número cuadra, pero en otras unidades. Aquí se pide en ' + c.u + '.' };
      }
      if (c.v !== 0 && Math.abs(-x - c.v) <= c.tol) return { ok: false, m: 'El valor es ese, pero con el signo cambiado.' };
    }
    return { ok: false, m: null };
  }
  function tries(ex, p, add) {
    const m = mem[ex.id] || (mem[ex.id] = {}), s = m[p.id] || (m[p.id] = { tries: 0 });
    if (add) { s.tries = (s.tries || 0) + 1; save(); }
    return s.tries || 0;
  }
  function check(form) {
    const ex = cur, p = ex.pasos.filter((q) => q.id === form.getAttribute('data-p'))[0];
    let all = true, wrong = 0, first = null;
    p.campos.forEach((c) => {
      const row = form.querySelector('.fld[data-f="' + c.id + '"]'), inp = row.querySelector('input'), msg = row.querySelector('.msg'), mk = row.querySelector('.mk');
      if (row.classList.contains('good')) return;
      row.classList.remove('bad', 'typ'); msg.hidden = true; msg.className = 'msg'; mk.innerHTML = ''; inp.removeAttribute('aria-invalid');
      const raw = inp.value.trim(), xs = parseNum(raw);
      if (raw === '' || !xs.length) {
        all = false; msg.textContent = raw === '' ? 'Escribe tu resultado.' : 'Escribe solo el número, por ejemplo 12,5.'; msg.classList.add('need'); msg.hidden = false; first = first || inp; return;
      }
      const j = judge(c, xs);
      if (j.ok) { row.classList.add('good'); inp.readOnly = true; mk.innerHTML = IC.ok; mk.style.color = 'var(--ok)'; }
      else {
        all = false; wrong++; first = first || inp; inp.setAttribute('aria-invalid', 'true');
        row.classList.add(j.m ? 'typ' : 'bad'); mk.innerHTML = j.m ? IC.al : IC.no; mk.style.color = j.m ? 'var(--warn)' : 'var(--bad)';
        msg.innerHTML = j.m || 'No coincide.'; msg.hidden = false;
      }
    });
    if (p.op) {
      const fs = form.querySelector('.op'), msg = fs.querySelector('.msg'), sel = fs.querySelector('input:checked');
      fs.classList.remove('good', 'bad'); msg.hidden = true; msg.className = 'msg';
      if (!sel) { all = false; msg.textContent = 'Elige una respuesta.'; msg.classList.add('need'); msg.hidden = false; }
      else {
        const o = p.op.ops[+sel.value];
        if (o.ok) fs.classList.add('good'); else { all = false; wrong++; fs.classList.add('bad'); msg.innerHTML = o.m || 'No es esa.'; msg.hidden = false; }
      }
    }
    const fb = form.parentNode.querySelector('.fb');
    if (all) { solved(ex, p, 'ok'); return; }
    if (wrong) {
      const t = tries(ex, p, true);
      fb.className = 'fb bad';
      fb.innerHTML = IC.no + '<span>' + (t < 2 ? 'Hay algo que no coincide. Mira lo que te dice cada casilla y vuelve a probar.'
        : 'Sigue sin coincidir. Abre la pista o mira la solución. Si has redondeado mucho algún dato intermedio, usa los valores que te ha ido dando la página.') + '</span>';
      if (t >= 2) form.querySelector('[data-a="sol"]').hidden = false;
    } else { fb.className = 'fb'; fb.innerHTML = ''; }
    if (first) first.focus({ preventScroll: true });
  }
  function solved(ex, p, how) {
    const m = mem[ex.id] || (mem[ex.id] = {}), t = (m[p.id] && m[p.id].tries) || 0;
    m[p.id] = { st: how, tries: t }; save();
    open = {}; open[p.id] = true;
    viewEx(ex, p.id); header();
    const li = document.getElementById('p-' + p.id);
    if (li) { li.scrollIntoView({ block: 'start' }); const b = li.querySelector('.sh'); if (b && b.focus) b.focus({ preventScroll: true }); }
  }

  /* ---------------------------------------------------------------- navegación y eventos */
  function header() {
    const d = DOC.ejercicios.reduce((a, e) => a + nDone(e), 0), n = DOC.ejercicios.reduce((a, e) => a + e.pasos.length, 0);
    totEl.textContent = PROF ? 'Vista del profesor' : d + ' de ' + n + ' pasos';
    homeLink.setAttribute('href', href(''));
  }
  function route() {
    const h = decodeURIComponent(window.location.hash.replace(/^#/, ''));
    PROF = /^profesor/.test(h);
    const id = h.replace(/^profesor\/?/, '');
    open = {};
    document.body.classList.toggle('is-prof', PROF);
    if (EX[id]) viewEx(EX[id]); else { cur = null; viewHome(); }
    header();
    window.scrollTo(0, 0);
  }
  app.addEventListener('submit', (e) => { e.preventDefault(); if (e.target.matches('form[data-p]')) check(e.target); });
  app.addEventListener('input', (e) => {
    const row = e.target.closest && e.target.closest('.fld');
    if (row && !row.classList.contains('good')) { const m = row.querySelector('.msg'); if (m.classList.contains('need')) m.hidden = true; }
  });
  app.addEventListener('click', (e) => {
    const b = e.target.closest && e.target.closest('[data-a]');
    if (!b || !cur) return;
    const a = b.getAttribute('data-a'), li = b.closest('.step'), p = li ? cur.pasos.filter((q) => q.id === li.getAttribute('data-p'))[0] : null;
    if (a === 'pista') { const hint = li.querySelector('.hint'); hint.hidden = !hint.hidden; b.setAttribute('aria-expanded', String(!hint.hidden)); }
    else if (a === 'sol') solved(cur, p, 'sol');
    else if (a === 'tog') { if (PROF) return; const was = !!open[p.id]; open[p.id] = !was; const y = window.scrollY; viewEx(cur); window.scrollTo(0, y); const nb = document.querySelector('#p-' + p.id + ' .sh'); if (nb) nb.focus({ preventScroll: true }); }
    else if (a === 'reset') {
      if (b.getAttribute('data-armed')) { delete mem[cur.id]; save(); open = {}; viewEx(cur); header(); window.scrollTo(0, 0); }
      else { b.setAttribute('data-armed', '1'); b.textContent = 'Pulsa otra vez para borrar tus respuestas de este ejercicio'; }
    }
  });
  window.addEventListener('hashchange', route);
  load(); route();
})();
