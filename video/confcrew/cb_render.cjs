// Renders cb.html. --stills: one still per shot (out/cb_shot_N.png). --at t1,t2: preview stills.
// Default: full video with real motion blur: each frame averages sub-frames across a 180° shutter
// (dense sampling on whips and the zoom-through, lighter elsewhere), then encodes out/cb_silent.mp4.
const { chromium } = require('playwright'); const path=require('path'), fs=require('fs'); const {execFileSync}=require('child_process');
const FPS=30, SHUT=0.5, W=4; const out=path.join(__dirname,'out'), fr=path.join(out,'cb_frames');
const args=process.argv.slice(2);
(async()=>{const b=await chromium.launch();
 const open=async()=>{const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.error('PAGE ERROR',e.message));
  await p.goto('file://'+path.join(__dirname,'cb.html'));await p.waitForFunction('window.READY===true');return p;};
 if(args[0]==='--stills'||args[0]==='--at'){const p=await open();
  const ts=args[0]==='--stills'?await p.evaluate(()=>window.SHOT_T):args[1].split(',').map(Number);
  for(const [i,t] of ts.entries()){await p.evaluate(t=>renderAt(t),t);await p.screenshot({path:path.join(out,args[0]==='--stills'?`cb_shot_${i+1}.png`:`cb_t${t.toFixed(2)}.png`)});}
  await b.close();return;}
 fs.rmSync(fr,{recursive:true,force:true});fs.mkdirSync(fr,{recursive:true});
 const pages=await Promise.all(Array.from({length:W},open));const END=await pages[0].evaluate(()=>END);
 const NF=Math.round(END*FPS);const jobs=[];
 for(let f=0;f<NF;f++){const fast=await pages[0].evaluate(t=>FAST(t),f/FPS);const S=fast?24:8;for(let j=0;j<S;j++)jobs.push([f,j,S]);}
 fs.writeFileSync(path.join(fr,'plan.json'),JSON.stringify(Array.from({length:NF},(_,f)=>jobs.filter(x=>x[0]===f).length)));
 let next=0;
 await Promise.all(pages.map(async p=>{while(next<jobs.length){const [f,j,S]=jobs[next++];const t=(f+(j-(S-1)/2)*SHUT/S)/FPS;
  await p.evaluate(t=>renderAt(t),Math.max(0,t));await p.screenshot({path:path.join(fr,`f${String(f).padStart(4,'0')}_${String(j).padStart(2,'0')}.jpg`),type:'jpeg',quality:92});if(next%800===0)console.log(next,'/',jobs.length);}}));
 await b.close();
 execFileSync('python3',[path.join(__dirname,'cb_blend.py'),fr,path.join(out,'cb_silent.mp4'),String(FPS)],{stdio:'inherit'});
 console.log('encoded');})();
