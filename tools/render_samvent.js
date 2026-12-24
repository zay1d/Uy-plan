// plan/samvent.svg, samvent-2.svg -> plan/samvent.pdf (A3, 2 листа) и plan/samvent.png, samvent-2.png
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const dir = path.join(__dirname, '..', 'plan');
  const names = ['samvent', 'samvent-2'];
  const svgs = names.map(n => fs.readFileSync(path.join(dir, n + '.svg'), 'utf8'));
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 2970, height: 2100 } });
  for (const [i, svg] of svgs.entries()) {
    await p.setContent(`<html><body style="margin:0">${svg.replace('width="420mm" height="297mm"', 'width="2970" height="2100"')}</body></html>`);
    await p.screenshot({ path: path.join(dir, names[i] + '.png') });
  }
  const pages = svgs.map(s => `<div style="width:420mm;height:297mm;page-break-after:always;overflow:hidden">${s}</div>`).join('');
  await p.setContent(`<html><head><style>@page{size:A3 landscape;margin:0}body{margin:0}svg{display:block}</style></head><body>${pages}</body></html>`);
  await p.pdf({ path: path.join(dir, 'samvent.pdf'), format: 'A3', landscape: true, printBackground: true });
  await b.close();
})();
