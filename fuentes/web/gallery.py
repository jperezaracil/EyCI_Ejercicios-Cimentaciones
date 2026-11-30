# Galería de dibujos para revisarlos antes de montar la página: cada paso, antes y después.
import json
D = json.load(open('content.json'))
css = open('fonts.css').read() + open('style.css').read()
h = ['<!doctype html><meta charset="utf-8"><style>%s body{padding:10px;width:1180px} .g{display:grid;grid-template-columns:repeat(3,380px);gap:10px 14px} .c{border:1px solid #ccc;padding:6px} .c b{font-size:12px}</style><div class="g" id="g"></div>' % css]
h.append('<script>%s</script>' % open('figs.js').read())
h.append('<script>const D=%s;const g=document.getElementById("g");function add(t,sp){if(!sp||sp.t==="img")return;const d=document.createElement("div");d.className="c";d.innerHTML="<b>"+t+"</b>"+FIG[sp.t](sp);g.appendChild(d);}' % json.dumps(D, ensure_ascii=False))
h.append('const only=location.hash.slice(1);D.ejercicios.forEach(e=>{if(only&&e.id!==only)return;add(e.id+" enunciado",e.fig);e.pasos.forEach(p=>{add(p.id+" antes",p.fig.a);add(p.id+" después",p.fig.d);});add(e.id+" fin",e.fin.fig);});</script>')
open('gallery.html', 'w').write('\n'.join(h))
