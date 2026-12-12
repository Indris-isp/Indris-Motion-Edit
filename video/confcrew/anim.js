// ---- motion: every frame is a pure function of t (seconds) ----
const START=[0,3.3,6.6,10.1,14.1,17.9,21.1], END=25, XF=0.5, SP=1.2;  // XF: transition length centred on each cut; SP: motion speed-up
const stage=document.getElementById('stage');
const scenes=START.map((s,i)=>{const d=document.createElement('div');d.className='scene';d.innerHTML=SHOTS[i+1]();stage.appendChild(d);return d;});
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const eo=x=>1-Math.pow(1-clamp(x),3);              // ease out cubic
const eio=x=>{x=clamp(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2};
const back=x=>{x=clamp(x);const c=1.7;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
const prog=(t,a,d)=>clamp((t-a)/d);
const K=(sc,k)=>[...sc.querySelectorAll(`[data-k="${k}"]`)];
const Q=(sc,q)=>[...sc.querySelectorAll(q)];
// cache base transforms written in the markup
document.querySelectorAll('[style]').forEach(e=>e.dataset.bt=e.style.transform||'');
const set=(e,{x=0,y=0,s=1,r=0,o=1,blur=0}={})=>{if(!e)return;e.style.transform=`translate(${x}px,${y}px) ${e.dataset.bt||''} rotate(${r}deg) scale(${s})`;e.style.opacity=o;e.style.filter=blur>0.3?`blur(${blur}px)`:''};
const rise=(e,t,a,d=.55,dy=80)=>{const p=eo(prog(t,a,d));set(e,{y:(1-p)*dy,o:p,blur:(1-p)*10});};
const pop=(e,t,a,d=.45)=>{const p=prog(t,a,d);set(e,{s:.4+.6*back(p),o:clamp(p*3)});};
const tap=(e,t,a)=>{const p=prog(t,a,.6);set(e,{s:.5+.7*eo(p),o:p<=0?0:(1-clamp((p-.55)/.45))});};
function headline(sc,lt){const h=sc.querySelector('.hl');if(!h)return;const sp=h.querySelector('span');
  // first line = the text node(s) before the span; wrap once
  if(!h.dataset.w){const l1=document.createElement('div');while(h.firstChild&&h.firstChild!==sp)l1.appendChild(h.firstChild);h.insertBefore(l1,sp);h.dataset.w=1;}
  rise(h.firstChild,lt,.1,.6,70); if(sp) rise(sp,lt,.38,.6,70);}
function phoneIn(e,lt,a=.35,from=260){if(!e)return;const p=eo(prog(lt,a,.8));set(e,{y:(1-p)*from,o:clamp(p*2),s:1+.025*clamp(lt/4)});}

const ANIM=[
 (sc,lt)=>{headline(sc,lt);phoneIn(sc.querySelector('.phone'),lt,.3);
  const p=eo(prog(lt,1.0,.5));set(K(sc,'notif')[0],{x:(1-p)*-700,o:clamp(p*2)});set(K(sc,'ghost')[0],{x:(1-p)*-500,o:p>0&&p<1?.6*(1-p):0});
  const b=prog(lt,1.6,1.4);set(K(sc,'badge')[0],{y:(1-eo(b))*-900,r:Math.sin(b*9)*14*(1-b)*(b>0),o:b>0?1:0});},
 (sc,lt)=>{headline(sc,lt);phoneIn(sc.querySelector('.phone'),lt,.25);
  pop(K(sc,'b1')[0],lt,.9);const c=K(sc,'cursor')[0];if(c)c.style.opacity=(Math.floor(lt*2.2)%2)?0:1;
  pop(K(sc,'seen')[0],lt,2.3);},
 (sc,lt)=>{const lg=K(sc,'logo')[0];const p=prog(lt,.05,.5);set(lg,{s:.3+.7*back(p),o:clamp(p*3)});
  tap(K(sc,'tap1')[0],lt,.75);headline(sc,lt-.6);
  const ph=sc.querySelector('.phone');const pi=eo(prog(lt,1.2,.8));const z=eio(prog(lt,3.1,.9));
  if(ph){ph.style.transformOrigin='50% 40%';set(ph,{y:(1-pi)*500,o:clamp(pi*2),s:1+z*.9});}
  tap(K(sc,'tap2')[0],lt,2.5);const f=document.getElementById('fade');},
 (sc,lt)=>{headline(sc,lt);const ph=sc.querySelector('.phone');phoneIn(ph,lt,.25);
  const im=ph&&ph.querySelector('img.shot');if(im)im.style.transform=`translateY(${-eio(prog(lt,1,1.2))*30}px)`;
  tap(K(sc,'tap')[0],lt,2.0);pop(sc.querySelector('.callout'),lt,2.45);},
 (sc,lt)=>{headline(sc,lt);const sh=K(sc,'sheet')[0];const p=eo(prog(lt,.15,.7));set(sh,{x:(1-p)*-400,o:clamp(p*2)});
  tap(K(sc,'tap')[0],lt,.9);
  const ph=Q(sc,'.phone').find(e=>e.style.left==='380px');const q=eo(prog(lt,1.15,.7));set(ph,{x:(1-q)*700,o:clamp(q*2)});
  const tt=K(sc,'tt')[0];if(tt){if(!tt.dataset.full)tt.dataset.full=tt.textContent;const n=Math.round(tt.dataset.full.length*clamp((lt-1.6)/1.5));tt.textContent=tt.dataset.full.slice(0,n);}
  const ty=K(sc,'typed')[0];set(ty,{o:lt>1.6?1:0});pop(K(sc,'reply')[0],lt,3.5);},
 (sc,lt)=>{headline(sc,lt);K(sc,'booth').forEach((b,i)=>rise(b,lt,.1+i*.08,.6,40));
  const d=eo(prog(lt,0,.8));set(K(sc,'dome')[0],{y:(1-d)*500});
  K(sc,'person').forEach((e,i)=>{const w=eo(prog(lt,.2,2));const f=+e.dataset.flip;e.style.transform=`translateX(${(1-w)*(i?420:-420)}px) translateY(${Math.abs(Math.sin(lt*7))*(w<1?-10:0)}px) scaleX(${f})`;});
  K(sc,'arm').forEach(a=>{a.style.transform=`rotate(${26+Math.sin(lt*9)*18*(lt>2.1)}deg)`;});
  pop(K(sc,'p1')[0],lt,2.2);pop(K(sc,'p2')[0],lt,2.35);pop(K(sc,'meet')[0],lt,2.8);},
 (sc,lt)=>{const e=K(sc,'end')[0];if(!e)return;const c=[...e.children];
  const p=prog(lt,.05,.55);set(c[0],{s:.3+.7*back(p),o:clamp(p*3)});rise(c[1],lt,.45,.6,50);
  const ln=c[2];if(ln){if(!ln.dataset.w){ln.innerHTML='<div>Never go solo again.</div>'+ln.innerHTML.split('<br>')[1];ln.dataset.w=1;}rise(ln.children[0],lt,.9,.6,40);rise(ln.children[1],lt,1.35,.6,40);}
  const b=prog(lt,1.9,.5);set(c[3],{y:(1-eo(b))*60,o:clamp(b*2),s:1+Math.max(0,Math.sin((lt-2.6)*4))*.03*(lt>2.6&&lt<3.4)});}
];
window.renderAt=t=>{
  // zoom-through transition: outgoing pushes in + blurs out, incoming settles from slightly small + sharpens; centred on each cut
  scenes.forEach((sc,i)=>{const a=START[i],b=i<6?START[i+1]:END+1;
    const inA=i===0?-1:a-XF/2, outB=i<6?b+XF/2:END+1;
    const vis=t>=inA&&t<outB; sc.style.display=vis?'block':'none'; if(!vis)return;
    const pin=i===0?1:eio(clamp((t-inA)/XF)), pout=i<6?eio(clamp((t-(b-XF/2))/XF)):0;
    // incoming sits underneath, fully opaque, settling from a slight zoom; outgoing on top zooms past the camera and dissolves
    const s=(1.10-0.10*pin)*(1+0.22*pout), o=i<6?1-eio(clamp((t-(b-XF/2))/(XF*.6))):1, bl=(1-pin)*10+pout*16;
    sc.style.opacity=o; sc.style.transform=`scale(${s})`; sc.style.filter=bl>0.4?`blur(${bl}px)`:'';
    sc.style.zIndex=100-i;
    ANIM[i](sc,Math.max(0,(t-(i===0?0:inA))*SP));});
};
Promise.all([document.fonts.ready,...[...document.images].map(i=>i.complete?1:new Promise(r=>i.onload=i.onerror=r))]).then(()=>{if(location.search.includes('t=')){renderAt(+new URLSearchParams(location.search).get('t'))}window.READY=true;});
