const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ deviceScaleFactor: 2, viewport: { width: 1300, height: 900 } });
  for (const f of ['fig1', 'fig2', 'fig3']) {
    await p.goto('file:///tmp/cf/out/' + f + '.html');
    await (await p.$('#fig')).screenshot({ path: '/tmp/cf/out/' + f + '.png' });
  }
  await p.goto('file:///tmp/cf/out/icons.html');
  const ids = require('/tmp/cf/out/icons.json');
  for (const id of ids) await (await p.$('#' + id)).screenshot({ path: '/tmp/cf/out/icon-' + id + '.png' });
  await b.close();
})();
