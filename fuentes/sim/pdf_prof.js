// Vista del profesor a PDF (A4): los tres problemas resueltos, con las fórmulas de cada paso y el desarrollo.
const { chromium } = require('/opt/npm-tools/node_modules/playwright');
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  const ctx = await b.newContext({ viewport: { width: 1000, height: 1400 } });
  const p = await ctx.newPage(); await p.emulateMedia({ media: 'screen' });
  const NOM = { zsim: 'Problema 1 · zapata', psim: 'Problema 2 · pilote', msim: 'Problema 3 · muro' };
  for (const id of ['zsim', 'psim', 'msim']) {
    await p.goto('file://' + __dirname + '/out/simulacro.html#profesor/' + id); await p.reload(); await p.waitForSelector('.steps'); await p.waitForTimeout(400);
    await p.addStyleTag({ content: '.back,.reset,.fin .acts,.chev{display:none!important} .top{position:static} .step,.fin,.enun,.card,.hint,.meter,.seg,.dev>*{break-inside:avoid} .steps{margin-top:14px} body{-webkit-print-color-adjust:exact;print-color-adjust:exact} .wrap.wide{max-width:none}' });
    await p.pdf({ path: '/tmp/prof_' + id + '.pdf', format: 'A4', scale: 0.72, printBackground: true, margin: { top: '11mm', bottom: '12mm', left: '10mm', right: '10mm' },
      displayHeaderFooter: true, headerTemplate: '<span></span>',
      footerTemplate: '<div style="font-size:7px;width:100%;padding:0 10mm;color:#586377;font-family:sans-serif;display:flex;justify-content:space-between"><span>EyCI · Simulacro de examen de cimentaciones y muros · resolución · curso 2026/27</span><span>' + NOM[id] + ' · página <span class="pageNumber"></span> de <span class="totalPages"></span></span></div>' });
  }
  await b.close();
})();
