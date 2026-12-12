// Renders video.html to out/frames and encodes out/confcrew_silent.mp4. --still t1,t2 for previews.
const { chromium } = require('playwright'); const path=require('path'), fs=require('fs'); const {execFileSync}=require('child_process');
const FPS=30, DUR=26.3, W=4; const out=path.join(__dirname,'out'), fr=path.join(out,'frames'); fs.mkdirSync(fr,{recursive:true});
const args=process.argv.slice(2); const st=args.indexOf('--still');
(async()=>{const b=await chromium.launch();
 const open=async()=>{const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.error('PAGE ERROR',e.message));await p.goto('file://'+path.join(__dirname,'video.html'));await p.waitForFunction('window.READY===true');return p;};
 if(st>=0){const p=await open();for(const t of args[st+1].split(',').map(Number)){await p.evaluate(t=>renderAt(t),t);await p.screenshot({path:path.join(out,`v_${t.toFixed(2)}.png`)});}await b.close();return;}
 const pages=await Promise.all(Array.from({length:W},open));let next=0;const N=FPS*DUR;
 await Promise.all(pages.map(async p=>{while(next<N){const f=next++;await p.evaluate(t=>renderAt(t),f/FPS);await p.screenshot({path:path.join(fr,`f${String(f).padStart(4,'0')}.png`)});if(f%150===0)console.log(f);}}));
 await b.close();
 execFileSync('ffmpeg',['-y','-loglevel','error','-framerate',String(FPS),'-i',path.join(fr,'f%04d.png'),'-c:v','libx264','-preset','slow','-crf','16','-pix_fmt','yuv420p',path.join(out,'confcrew_silent.mp4')],{stdio:'inherit'});console.log('encoded');})();
