const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:2310,height:860},deviceScaleFactor:2});
await p.goto('file://'+__dirname+'/Editorial_Triage_E2E_Workflow.svg');await p.screenshot({path:__dirname+'/Editorial_Triage_E2E_Workflow.png'});await b.close();})();
