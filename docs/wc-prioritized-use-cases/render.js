// node render.js -> WC-TO-BE-Workflow.png (static, 2x) and a mid-animation check frame
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();
const svg=fs.readFileSync(__dirname+'/WC_TO_BE_Workflow.svg','utf8');const [,w,h]=svg.match(/width="(\d+)" height="(\d+)"/);
const p=await b.newPage({viewport:{width:+w,height:+h},deviceScaleFactor:2});
await p.goto('file://'+__dirname+'/WC_TO_BE_Workflow.svg');await p.screenshot({path:__dirname+'/WC-TO-BE-Workflow.png'});
const q=await b.newPage({viewport:{width:+w,height:+h},deviceScaleFactor:.5});
await q.setContent(`<body style="margin:0"><img src="file://${__dirname}/WC_TO_BE_Workflow_animated.svg"></body>`);
await q.goto('file://'+__dirname+'/WC_TO_BE_Workflow_animated.svg');await q.waitForTimeout(9000);await q.screenshot({path:'/tmp/wc_anim_mid.png'});
await b.close();})();
