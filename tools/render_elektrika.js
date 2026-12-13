// plan/elektrika-1.svg, -2.svg -> plan/elektrika.pdf (A3, 2 листа) и plan/elektrika-1.png, -2.png
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const dir = path.join(__dirname, '..', 'plan');
  const svgs = [1, 2].map(i => fs.readFileSync(path.join(dir, `elektrika-${i}.svg`), 'utf8'));
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 2970, height: 2100 } });
  for (const [i, svg] of svgs.entries()) {
    await p.setContent(`<html><body style="margin:0">${svg.replace('width="420mm" height="297mm"', 'width="2970" height="2100"')}</body></html>`);
    await p.screenshot({ path: path.join(dir, `elektrika-${i + 1}.png`) });
  }
  const pages = svgs.map(s => `<div style="width:420mm;height:297mm;page-break-after:always;overflow:hidden">${s}</div>`).join('');
  await p.setContent(`<html><head><style>@page{size:A3 landscape;margin:0}body{margin:0}</style></head><body>${pages}</body></html>`);
  await p.pdf({ path: path.join(dir, 'elektrika.pdf'), format: 'A3', landscape: true, printBackground: true });
  await b.close();
})();
