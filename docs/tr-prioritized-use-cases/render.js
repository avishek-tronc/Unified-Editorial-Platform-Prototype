const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:2480,height:1000},deviceScaleFactor:2});
await p.goto('file://'+__dirname+'/TR_TO_BE_E2E_Workflow.svg');await p.screenshot({path:__dirname+'/TR_TO_BE_E2E_Workflow.png'});await b.close();})();
