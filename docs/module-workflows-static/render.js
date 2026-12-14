// node render.js <svg> <png> : static PNG at 2x
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const [svgp,pngp]=process.argv.slice(2);const b=await chromium.launch();
const svg=fs.readFileSync(svgp,'utf8');const [,w,h]=svg.match(/width="([\d.]+)" height="([\d.]+)"/);
const p=await b.newPage({viewport:{width:Math.ceil(+w),height:Math.ceil(+h)},deviceScaleFactor:2});
await p.goto('file://'+svgp);await p.waitForTimeout(300);await p.screenshot({path:pngp});await b.close();})();
