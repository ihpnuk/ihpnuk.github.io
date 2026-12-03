// node monitor.cjs "<query>" DUR OUT.mp4  -> renders the animated monitor at 30fps
const {chromium}=require('playwright');const {spawn}=require('child_process');
(async()=>{const [qs,dur,out]=process.argv.slice(2);const D=+dur,N=Math.round(D*30);
const b=await chromium.launch({proxy:{server:process.env.HTTPS_PROXY}});
const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+__dirname+'/'+(process.env.PAGE||'monitor.html')+'?dur='+D+'&'+qs);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
const ff=spawn('ffmpeg',['-nostdin','-v','error','-y','-f','image2pipe','-framerate','30','-i','-','-c:v','libx264','-crf','16','-pix_fmt','yuv420p',out]);
for(let i=0;i<N;i++){await p.evaluate(t=>draw(t),i/30);const buf=await p.screenshot({type:'jpeg',quality:92});ff.stdin.write(buf);}
ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close()})();
