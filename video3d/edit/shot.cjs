const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const list=JSON.parse(fs.readFileSync(process.argv[2]));const b=await chromium.launch({proxy:{server:process.env.HTTPS_PROXY}});
const p=await b.newPage({viewport:{width:1080,height:1920}});
for(const [name,qs] of list){await p.goto('file://'+process.cwd()+'/ov.html?'+qs);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(150);await p.screenshot({path:(process.argv[3]||'ov')+'/'+name+'.png',omitBackground:true});}
await b.close()})();
