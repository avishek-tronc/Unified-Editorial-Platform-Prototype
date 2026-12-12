const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1600,height:1464},deviceScaleFactor:2});
await p.goto('file://'+__dirname+'/RD_TO_BE_Workflow.svg');await p.screenshot({path:__dirname+'/RD-TO-BE-Workflow.png'});await b.close();})();
