// usage: node render.js in.svg out.png width height   -> PNG at 2x
let pw; try { pw = require('playwright'); } catch (e) { pw = require('/opt/node_modules/playwright'); }
const [,, inp, out, w, h] = process.argv;
(async () => { const b = await pw.chromium.launch(); const p = await b.newPage({viewport: {width: +w, height: +h}, deviceScaleFactor: 2});
  await p.goto('file://' + require('path').resolve(inp)); await p.waitForTimeout(300); await p.screenshot({path: out}); await b.close(); })();
