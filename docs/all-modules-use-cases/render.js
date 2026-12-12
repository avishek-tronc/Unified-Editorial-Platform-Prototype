// node render.js -> UEP-Overall-Functional-Workflow.png (static, 2x) and /tmp/all_anim_mid.png (animation check frame)
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();
const svg=fs.readFileSync(__dirname+'/UEP_Overall_Functional_Workflow.svg','utf8');const [,w,h]=svg.match(/width="(\d+)" height="(\d+)"/);
const p=await b.newPage({viewport:{width:+w,height:+h},deviceScaleFactor:2});
await p.goto('file://'+__dirname+'/UEP_Overall_Functional_Workflow.svg');await p.screenshot({path:__dirname+'/UEP-Overall-Functional-Workflow.png'});
const q=await b.newPage({viewport:{width:+w,height:+h},deviceScaleFactor:.5});
await q.goto('file://'+__dirname+'/UEP_Overall_Functional_Workflow_animated.svg');await q.waitForTimeout(9000);await q.screenshot({path:'/tmp/all_anim_mid.png'});
const r=await b.newPage({viewport:{width:+w,height:+h},deviceScaleFactor:1});
await r.goto('file://'+__dirname+'/UEP_Overall_Functional_Workflow.svg');await r.screenshot({path:'/tmp/all_static_1x.png'});
await b.close();})();
