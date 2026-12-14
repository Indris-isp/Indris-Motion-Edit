// Color Block cut: every frame is a pure function of t (seconds). Cuts sit on the music's beat grid.
const BEAT=0.4155, T0=0.3;                      // Megacity: ~144.4 bpm, drop placed at 0.3 s
const BI=[0,5,11,17,25,33,38,42,47], ENDB=56;
const START=BI.map((b,i)=>i===0?0:T0+b*BEAT), END=+(T0+ENDB*BEAT).toFixed(3);
const XF=0.5;                                    // transition length, centred on each cut
const stage=document.getElementById('stage');
const scenes=SHOTS.map(([cls,f])=>{const d=document.createElement('div');d.className='scene '+cls;d.innerHTML=f();stage.appendChild(d);return d;});
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const eo=x=>1-Math.pow(1-clamp(x),3), ex=x=>{x=clamp(x);return x>=1?1:1-Math.pow(2,-10*x)};
const eio=x=>{x=clamp(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2};
const back=(x,c=1.7)=>{x=clamp(x);return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
const prog=(t,a,d)=>clamp((t-a)/d);
const K=(sc,k)=>[...sc.querySelectorAll(`[data-k="${k}"]`)];
document.querySelectorAll('[style]').forEach(e=>e.dataset.bt=e.style.transform||'');
const set=(e,{x=0,y=0,s=1,r=0,o=1}={})=>{if(!e)return;e.style.transform=`translate(${x}px,${y}px) ${e.dataset.bt||''} rotate(${r}deg) scale(${s})`;e.style.opacity=o;};
const pop=(e,t,a,d=.42)=>{const p=prog(t,a,d);set(e,{s:.4+.6*back(p),o:clamp(p*4)});};
const tap=(e,t,a)=>{const p=prog(t,a,.5);set(e,{s:.4+.8*eo(p),o:p<=0?0:(1-clamp((p-.45)/.55))});};
const slide=(e,t,a,dx,dy=0,d=.55,r=0)=>{const p=ex(prog(t,a,d));set(e,{x:(1-p)*dx,y:(1-p)*dy,r:(1-p)*r,o:clamp(p*3)});};
// kinetic headline: each line rises out of its mask
const heads=(sc,t,a=.05)=>K(sc,'l').forEach((e,i)=>{const p=ex(prog(t,a+i*.09,.6));e.style.transform=`translateY(${(1-p)*125}%) rotate(${(1-p)*3}deg)`;});

const ANIM=[
 (sc,t)=>{K(sc,'w').forEach((e,i)=>{const p=ex(prog(t,.35+i*.13,.55));e.style.transform=`translateY(${(1-p)*115}%)`;e.style.opacity=clamp(p*2.5);});const tk=K(sc,'ticket')[0];const p=ex(prog(t,0,.75));
  tk.style.transform=`translate(${(1-p)*760}px,${(1-p)*-160+Math.sin(t*2.2)*8}px) perspective(2000px) rotateX(${14+Math.sin(t*1.7)*3}deg) rotateY(${-16+(1-p)*-30+Math.sin(t*1.3)*5}deg) rotateZ(${-8+(1-p)*16}deg) scale(${.9+.1*p})`;
  const n=K(sc,'notif')[0];const q=prog(t,.7,.45);set(n,{y:(1-back(q))*-140,o:clamp(q*4)});},
 (sc,t)=>{heads(sc,t,.04);const z=K(sc,'zero')[0];const p=ex(prog(t,0,.8));set(z,{s:1.6-.6*p+t*.02,o:p});
  {const g=Math.pow(Math.sin(Math.PI*prog(t,.9,1.3)),2);z.style.webkitTextStroke=`${4+3*g}px rgba(255,${255-60*g},${255-20*g},${.2+.75*g})`;z.style.filter=g>.02?`drop-shadow(0 0 ${18*g}px rgba(249,167,239,${.95*g})) drop-shadow(0 0 ${60*g}px rgba(214,58,249,${.7*g})) drop-shadow(0 0 ${120*g}px rgba(47,107,255,${.5*g}))`:'';}
  set(K(sc,'replies')[0],{o:ex(prog(t,.5,.4)),y:(1-ex(prog(t,.5,.4)))*30});
  const b=K(sc,'big')[0];const q=prog(t,.3,.45);set(b,{s:.4+.6*back(q),r:(1-ex(q))*-10,o:clamp(q*4),y:Math.sin(t*2)*6});
  const sn=K(sc,'seen')[0];if(sn)sn.style.opacity=ex(prog(t,.9,.3));
  const ph=sc.querySelector('.phone');const w=eo(prog(t,.1,2.2));set(ph,{y:(1-w)*520-t*14,o:clamp(prog(t,.1,.5))});},
 (sc,t)=>{const lg=K(sc,'logo')[0];const p=prog(t,0,.42);set(lg,{s:.3+.7*back(p),r:(1-ex(p))*-25,o:clamp(p*4)});tap(K(sc,'tap1')[0],t,.38);heads(sc,t,.2);
  const ph=sc.querySelector('.phone');const pi=ex(prog(t,.45,.6));set(ph,{y:(1-pi)*700,o:clamp(pi*3)});tap(K(sc,'tap2')[0],t,1.15);
  if(ph){const d=eo(prog(t,1.0,2.5));const M=START[3]-(START[2]-XF/2),g=t+START[2]-XF/2;
    if(t<M-.6){ph.style.translate=`0px ${-d*30}px`;const sw=Math.sin(t*1.1)*3;ph.style.transform=`translate(0px,${(1-pi)*700}px) perspective(2200px) rotateY(${-20-(1-pi)*18+sw}deg) rotateX(${16+(1-pi)*14}deg) rotateZ(2deg)`;
      ph.querySelector('[data-k=sB]').style.display='none';}
    else{const sp=SPIN(g);SPINSET(ph,sp,-170*sp.k,-d*30*(1-sp.k)-160*sp.k);}
    const off=eio(prog(t,M-.55,.45));[K(sc,'logo')[0],sc.querySelector('.H'),K(sc,'tap1')[0]].forEach(e=>{if(e){e.style.translate=`0 ${-420*off}px`;if(off>0)e.style.opacity=1-off;}});}},
 (sc,t)=>{heads(sc,t);const ph=sc.querySelector('.phone');const p=ex(prog(t,XF/2,.6));if(ph){ph.style.opacity=1;const g=t+START[3]-XF/2,L=t-.7;if(L<0){const sp=SPIN(g);SPINSET(ph,sp,170*(1-sp.k),160*(1-sp.k));}else{ph.style.translate='0px 0px';ph.style.transform=`perspective(2200px) rotateY(${18+Math.sin(L*.9)*4-L*1.2}deg) rotateX(${4+Math.sin(L*.7)*2}deg) rotateZ(-3deg)`;}}
  const cr=K(sc,'crop');slide(cr[0],t,.45,520,0,.55,6);slide(cr[1],t,.62,520,0,.55,-6);tap(sc.querySelector('.tap'),t,1.05);
  const on=prog(t,1.15,.8);K(sc,'hi').forEach((a,i)=>{const k=clamp((on*10-i*.6)/2);a.style.background=k>0?`rgba(249,167,239,${k})`:'transparent';a.style.borderColor=k>.2?'#F9A7EF':'#2A2D36';a.style.color=k>.3?'#0B0B0D':'#3A3E4A';a.style.transform=`scale(${1+.25*Math.sin(Math.PI*clamp(k))})`;});
  const sv=K(sc,'seventeen')[0];if(sv){sv.textContent=String(Math.round(17*ex(prog(t,1.15,.8))));pop(sv,t,1.1,.45);}
  const so=K(sc,'solotxt')[0];slide(so,t,1.3,0,40,.45);
  sc.style.setProperty('--push',1);},
 (sc,t)=>{heads(sc,t);const pl=K(sc,'plane')[0],rows=K(sc,'rrow');const DY=t=>-t*30+60;
  // measure each bar's resting centre once (scene-local px)
  if(!sc._rc){const tr=sc.style.transform,cp=sc.style.clipPath;sc.style.transform='none';sc.style.clipPath='';pl.style.transform=pl.dataset.bt;rows.forEach(r=>r.style.translate='0 0');
    const S=sc.getBoundingClientRect();sc._rc=rows.map(r=>{const b=r.getBoundingClientRect();return [b.left+b.width/2-S.left,b.top+b.height/2-S.top,b.width];});sc.style.transform=tr;sc.style.clipPath=cp;}
  set(pl,{y:DY(t),o:ex(prog(t,0,.3))});
  const N=rows.length,last=N-1;
  // cursor path: bottom bar -> up over every bar to the top -> back down to the 3rd -> click
  const up=eio(prog(t,.55,1.25)),down=eio(prog(t,1.85,.45));let pos=last*(1-up);pos=pos+(2-pos)*down;
  const lerpRow=k=>{const i=Math.floor(k),f=k-i,A=sc._rc[clamp(i,0,last)],B=sc._rc[clamp(i+1,0,last)];return [A[0]+(B[0]-A[0])*f,A[1]+(B[1]-A[1])*f];};
  const [cx,cy0]=lerpRow(clamp(pos,0,last));const cy=cy0+DY(t);const press=Math.exp(-Math.pow((t-2.38)/.09,2));
  const cur=K(sc,'cur')[0];const co=clamp(prog(t,.4,.3))*(1-clamp(prog(t,2.75,.35)));cur.style.opacity=co;cur.style.transform=`translate(${cx+20}px,${cy+10}px) scale(${1-.18*press})`;
  rows.forEach((r,i)=>{const sl=1-ex(prog(t,i*.07,.6));const near=Math.exp(-Math.pow((pos-i)/.8,2))*clamp(prog(t,.45,.3))*(1-clamp(prog(t,2.35,.3)));const lift=near;
    const popped=i===2&&t>2.42;r.style.translate=`${sl*900}px ${-lift*26}px`;r.style.opacity=popped?0:clamp(1-sl*1.5)*(1-.55*eio(prog(t,2.42,.7)));
    r.style.filter=lift>.05?`brightness(${1+.35*lift})`:'';r.style.boxShadow=`14px 14px 0 #0B0B0D${lift>.05?`,0 0 ${40*lift}px ${8*lift}px rgba(249,167,239,${.9*lift})`:''}`;});
  const tp=K(sc,'tap5')[0];const [tx,ty]=sc._rc[2];tp.style.left=(tx-55)+'px';tp.style.top=(ty+DY(2.38)-55)+'px';tap(tp,t,2.33);
  // the 3rd bar pops out of the plane and lands on screen
  const lf=K(sc,'lift')[0];const q=prog(t,2.42,.85);const [rx,ry]=sc._rc[2];const fx_=540,fy=900+110;
  const ox=(rx-fx_)*(1-eio(q)),oy=(ry+DY(2.42)-fy)*(1-eio(q));set(lf,{x:ox,y:oy-eo(prog(t,3.1,2))*14,s:.75+.38*eio(q),r:(1-eio(q))*-22,o:clamp(q*5)});
  const gb=K(sc,'gb')[0];if(gb)gb.style.backgroundPosition=`${(t*40)%300}% 0`;},
 (sc,t)=>{slide(K(sc,'sheet')[0],t,0,-500,0,.45);tap(sc.querySelector('.tap'),t,.32);
  const m=K(sc,'macro')[0];const p=eo(prog(t,.2,1.0));m.style.transform=`translate(${(1-p)*260-t*6}px,${(1-p)*120-t*4}px) perspective(2200px) rotateY(${-16-(1-p)*62+Math.sin(t*.6)*2}deg) rotateX(${(1-p)*14}deg) rotateZ(${3-(1-p)*6}deg) scale(${1.22*(.92+.08*p)+t*.006})`;m.style.opacity=clamp(p*3);
  const tt=K(sc,'tt')[0];if(tt){if(!tt.dataset.full)tt.dataset.full=tt.textContent;tt.textContent=tt.dataset.full.slice(0,Math.round(tt.dataset.full.length*clamp((t-.65)/.7)));}
  const ty=K(sc,'typed')[0];if(ty)ty.style.opacity=t>.65?1:0;pop(K(sc,'reply')[0],t,1.45,.4);heads(sc,t,.12);},
 (sc,t)=>{heads(sc,t);const c=K(sc,'pcard');
  c.forEach((e,i)=>{const p=prog(t,.08+i*.1,.5),lean=ex(prog(t,.55,.9))*(i?-12:12);set(e,{s:.35+.65*back(p),r:(1-ex(p))*(i?22:-22),x:lean,y:(1-ex(p))*60+Math.sin(t*2.4+i*2)*5,o:clamp(p*4)});});
  const arc=K(sc,'arc')[0];if(arc){const p=ex(prog(t,.4,.5));arc.style.clipPath=`inset(0 ${(1-p)*100}% 0 0)`;arc.style.strokeDashoffset=String(-t*60);}
  const m=K(sc,'meet')[0];const q=prog(t,.62,.45);set(m,{s:.5+.5*back(q),y:(1-ex(q))*-80,o:clamp(q*4)});
  const pg=K(sc,'ping')[0];if(pg){const w=prog(t,.75,.7);pg.style.opacity=w>0?(1-w)*.9:0;pg.style.transform=`scale(${.6+1.2*ex(w)})`;}},
 (sc,t)=>{heads(sc,t);const c=K(sc,'fanC')[0],l=K(sc,'fanL')[0],r=K(sc,'fanR')[0];const p=ex(prog(t,0,.55)),q=ex(prog(t,.18,.6));
  set(c,{y:(1-p)*600,o:clamp(p*3)});set(l,{x:(1-q)*390,r:(1-q)*14,o:clamp(q*3)});set(r,{x:(1-q)*-390,r:(1-q)*-14,o:clamp(q*3)});K(sc,'chip').forEach((e,i)=>pop(e,t,.5+i*.08,.4));},
 (sc,t)=>{const e=K(sc,'end')[0];const c=[...e.children];const p=prog(t,0,.5);set(c[0],{s:.3+.7*back(p),r:(1-ex(p))*-20,o:clamp(p*4)});
  slide(c[1],t,.25,0,70,.5);const ln=[...c[2].children];slide(ln[0],t,.45,0,50,.5);slide(ln[1],t,.58,0,50,.5);
  const b=prog(t,.8,.45);set(c[3],{s:.6+.4*back(b),o:clamp(b*4),y:(1-ex(b))*40});
  const ring=K(sc,'ring')[0];if(ring){const rp=ex(prog(t,0,.8));ring.style.transform=`rotate(${-40*(1-rp)+t*5}deg) scale(${.8+.2*rp})`;ring.style.opacity=clamp(rp*2);
   [...ring.children].forEach((a,i)=>{const q=prog(t,.15+i*.05,.4);a.style.transform=`rotate(${-(-40*(1-rp)+t*5)}deg) scale(${.3+.7*back(q)})`;a.style.opacity=clamp(q*4);});}}
];
// ---- premium transitions: a glowing light edge that travels along a curve and reveals the next panel ----
// 3>4 phone hand-off: one continuous spin (global time) shared by the shot-3 and shot-4 phones
const SPIN=g=>{const C=START[3],W0=C-.6,W1=C+.45,O3=START[2]-XF/2,a0=-20+Math.sin((W0-O3)*1.1)*3;
  const u=eio(prog(g,W0,W1-W0)),k=eio(prog(g,W0,.75));
  return {u,k,ang:a0+(378-a0)*u,rx:16-12*u,rz:2-5*u,pop:1+.1*Math.sin(Math.PI*u),hop:-140*Math.sin(Math.PI*k)};};
const SPINSET=(ph,sp,dx,dy)=>{ph.style.translate=`${dx}px ${dy+sp.hop}px`;ph.style.transform=`perspective(2200px) rotateY(${sp.ang}deg) rotateX(${sp.rx}deg) rotateZ(${sp.rz}deg) scale(${sp.pop})`;
  const b=sp.ang>180;const A=ph.querySelector('[data-k=sA]'),B=ph.querySelector('[data-k=sB]');if(A)A.style.display=b?'none':'block';if(B)B.style.display=b?'block':'none';};
const TR=[null,
 {k:'iris',path:[[250,1080],[820,420],[560,900]],r:2400},             // 1>2 glow iris out of the notification, arcing up
 {k:'sweep',d:[.55,-.83]},                                             // 2>3 curved light sweep, bottom-left to top-right
 {k:'match'},                                                         // 3>4 match cut: the phone travels into shot 4's phone pose, screen opens the event
 {k:'iris',path:[[930,700],[260,1500],[540,1050]],r:2400},            // 4>5 iris out of the "17", swinging down
 {k:'sweep',d:[-.6,-.8]},                                              // 5>6 sweep the other diagonal
 {k:'bloom'},                                                          // 6>7 light bloom push
 {k:'iris',path:[[540,1980],[80,1250],[540,980]],r:2400},             // 7>8 iris rising from below on a curve
 {k:'bloom',zoom:1}];                                                  // 8>9 bloom zoom into the end card
const fx=document.createElement('div');fx.style.cssText='position:absolute;inset:0;z-index:999;pointer-events:none;overflow:hidden';stage.appendChild(fx);
const bez=(P,u)=>{const [a,b,c]=P;const v=1-u;return [v*v*a[0]+2*v*u*b[0]+u*u*c[0],v*v*a[1]+2*v*u*b[1]+u*u*c[1]];};
const RING=(x,y,R,o)=>`<div style="position:absolute;left:${x-R}px;top:${y-R}px;width:${2*R}px;height:${2*R}px;border-radius:50%;border:5px solid rgba(255,255,255,${.95*o});box-shadow:0 0 30px 10px rgba(255,255,255,${.75*o}),0 0 110px 34px rgba(249,167,239,${.7*o}),0 0 220px 60px rgba(47,107,255,${.45*o}),inset 0 0 30px 10px rgba(255,255,255,${.6*o}),inset 0 0 120px 40px rgba(249,167,239,${.45*o})"></div>`;
const ORB=(x,y,S,o)=>`<div style="position:absolute;left:${x-S}px;top:${y-S}px;width:${2*S}px;height:${2*S}px;border-radius:50%;background:radial-gradient(circle,rgba(255,255,255,${o}) 0%,rgba(255,220,250,${.8*o}) 14%,rgba(249,167,239,${.45*o}) 34%,rgba(47,107,255,${.18*o}) 58%,transparent 72%)"></div>`;
const BEATS=Array.from({length:ENDB+2},(_,k)=>T0+k*BEAT);
const pulse=t=>{let v=0;for(let k=0;k<BEATS.length;k+=2){const d=t-BEATS[k];if(d>=0&&d<.4)v=Math.max(v,Math.exp(-d/.09));}return v;};
window.renderAt=t=>{let fxh='';
  scenes.forEach((sc,i)=>{const a=START[i],b=i<8?START[i+1]:END+1;const inA=i===0?-1:a-XF/2,outB=i<8?b+XF/2:END+1;
    const vis=t>=inA&&t<outB;sc.style.display=vis?'block':'none';if(!vis)return;
    let s=1,o=1,clip='',br=1;const lt=Math.max(0,t-(i===0?0:inA));
    // incoming
    if(i>0&&t<a+XF/2){const p=clamp((t-inA)/XF),q=eio(p),T=TR[i];
      if(T.k==='iris'){const [x,y]=bez(T.path,eo(p));const R=T.r*Math.pow(q,1.35);clip=`circle(${R}px at ${x}px ${y}px)`;s*=1.14-.14*ex(p);
        const g=Math.sin(Math.PI*clamp(p*1.1));fxh+=RING(x,y,R,g)+ORB(x,y,260+200*(1-p),g);}
      else if(T.k==='sweep'){const [dx,dy]=T.d,R0=2700,off=-1500+3100*q;const cx=540-dx*R0+dx*off,cy=960-dy*R0+dy*off;clip=`circle(${R0}px at ${cx}px ${cy}px)`;s*=1.1-.1*ex(p);
        const g=Math.sin(Math.PI*p);const ex_=540+dx*off,ey=960+dy*off;fxh+=RING(cx,cy,R0,g)+ORB(ex_,ey,380,g*.9);}
      else if(T.k==='match'){const R=2300*Math.pow(q,1.25);clip=`circle(${R}px at 370px 1250px)`;const g=Math.sin(Math.PI*clamp(p*1.1));fxh+=RING(370,1250,R,g);}
      else if(T.k==='zoom'){s*=1.35-.35*ex(p);o=clamp((p-.25)/.35);}
      else if(T.k==='bloom'){s*=(T.zoom?1.25:1.15)-(T.zoom?.25:.15)*ex(p);o=clamp((p-.42)/.2);}
      if(T.k==='zoom'||T.k==='bloom'){const g=Math.sin(Math.PI*p);fxh+=`<div style="position:absolute;inset:0;background:radial-gradient(circle at 50% 48%,rgba(255,255,255,${.95*g}) 0%,rgba(255,226,250,${.9*g}) ${18+30*g}%,rgba(249,167,239,${.75*g}) ${40+30*g}%,rgba(47,107,255,${.35*g}) ${70+20*g}%,rgba(47,107,255,0) 100%)"></div>`;}}
    // outgoing
    if(i<8&&t>b-XF/2){const p=clamp((t-(b-XF/2))/XF),T=TR[i+1];
      if(T.k==='match'){}else if(T.k==='zoom'){s*=1+.5*eio(p);}else if(T.k==='bloom'){s*=1+(T.zoom?.6:.18)*eio(p);br=1+1.2*Math.sin(Math.PI*clamp(p*1.2));}else s*=1+.08*eio(p);}
    s*=(1+.028*clamp(lt/((b-a)+XF)));const rot=.5*Math.sin(lt*.9+i*1.7);
    sc.style.transform=`scale(${s}) rotate(${rot}deg)`;sc.style.opacity=o;sc.style.clipPath=clip;sc.style.filter=br>1.02?`brightness(${br})`:'';sc.style.zIndex=10+i;
    ANIM[i](sc,lt);});
  fx.innerHTML=fxh;};
// frames that need dense motion-blur sampling (transitions, the zoom-through)
window.FAST=t=>START.some((a,i)=>i>0&&Math.abs(t-a)<XF/2+0.05)||(t>START[3]-.65&&t<START[3]+.5)||(t>START[4]+.5&&t<START[4]+2.9);
window.SHOT_T=START.map((a,i)=>+(i===2?START[2]+1.3:(i<8?START[i+1]:END)-(i<8?0.32:0.2)).toFixed(3));
Promise.all([document.fonts.ready,...[...document.images].map(i=>i.complete?1:new Promise(r=>i.onload=i.onerror=r))]).then(()=>{window.READY=true;});
