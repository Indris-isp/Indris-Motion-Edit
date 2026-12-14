// ---- motion for the approved 9-shot storyboard: every frame is a pure function of t ----
const ORDER_V=[1,2,3,4,'r',5,6,'f',7];
const START=[0, 2.8, 5.6, 8.6, 12.0, 15.15, 17.9, 20.5, 22.9], END=26.3, XF=0.5, SP=1.28;
const stage=document.getElementById('stage');
const scenes=ORDER_V.map(k=>{const d=document.createElement('div');d.className='scene';d.innerHTML=SHOTS[k]()+'<div class="vig"></div>';stage.appendChild(d);return d;});
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const eo=x=>1-Math.pow(1-clamp(x),3), eio=x=>{x=clamp(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2};
const back=x=>{x=clamp(x);const c=1.6;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
const prog=(t,a,d)=>clamp((t-a)/d);
const K=(sc,k)=>[...sc.querySelectorAll(`[data-k="${k}"]`)], Q=(sc,q)=>[...sc.querySelectorAll(q)];
document.querySelectorAll('[style]').forEach(e=>e.dataset.bt=e.style.transform||'');
const set=(e,{x=0,y=0,s=1,r=0,o=1,blur=0}={})=>{if(!e)return;e.style.transform=`translate(${x}px,${y}px) ${e.dataset.bt||''} rotate(${r}deg) scale(${s})`;e.style.opacity=o;e.style.filter=blur>0.3?`blur(${blur}px)`:''};
const rise=(e,t,a,d=.55,dy=70)=>{const p=eo(prog(t,a,d));set(e,{y:(1-p)*dy,o:p,blur:(1-p)*8});};
const pop=(e,t,a,d=.45)=>{const p=prog(t,a,d);set(e,{s:.5+.5*back(p),o:clamp(p*3)});};
const tap=(e,t,a)=>{const p=prog(t,a,.6);set(e,{s:.5+.7*eo(p),o:p<=0?0:(1-clamp((p-.5)/.5))});};
const slide=(e,t,a,dx,dy=0,d=.7)=>{const p=eo(prog(t,a,d));set(e,{x:(1-p)*dx,y:(1-p)*dy,o:clamp(p*2)});};
// split .ed / .hl headlines into two lines once, then rise them in
function lines(sc,t,a=.05){const h=sc.querySelector('.ed,.hl');if(!h)return;
  if(!h.dataset.w){if(h.classList.contains('ed')){const [l1,l2]=h.innerHTML.split('<br>');h.innerHTML=`<div>${l1}</div><div>${l2}</div>`;}
   else{const sp=h.querySelector('span');const d=document.createElement('div');while(h.firstChild&&h.firstChild!==sp)d.appendChild(h.firstChild);h.insertBefore(d,sp);} h.dataset.w=1;}
  rise(h.children[0],t,a,.55,60);rise(h.children[1],t,a+.25,.55,60);}
const drift=(sc,t)=>K(sc,'dust').forEach((d,i)=>{d.style.transform=`translateY(${-t*(8+i%5*6)}px)`;});

const ANIM=[
 (sc,t)=>{lines(sc,t,.35);const tk=K(sc,'ticket')[0];const p=eo(prog(t,0,1.1));set(tk,{x:(1-p)*500,y:(1-p)*-120+Math.sin(t*1.4)*6,r:(1-p)*10,o:clamp(p*2),s:.92+.08*p});
  const n=K(sc,'notif')[0];const q=prog(t,1.0,.5);set(n,{y:(1-back(q))*-80,o:clamp(q*3)});},
 (sc,t)=>{lines(sc,t);const z=K(sc,'zero')[0];const p=eo(prog(t,.1,1.2));set(z,{s:1.35-.35*p,o:p});
  pop(K(sc,'big')[0],t,.55);const ph=sc.querySelector('.phone');const q=eo(prog(t,.4,.8));set(ph,{y:(1-q)*300,o:clamp(q*2)});},
 (sc,t)=>{const lg=K(sc,'logo')[0];const p=prog(t,0,.5);set(lg,{s:.4+.6*back(p),o:clamp(p*3)});tap(K(sc,'tap1')[0],t,.6);lines(sc,t,.3);
  const ph=sc.querySelector('.phone');const pi=eo(prog(t,.9,.8)),z=eio(prog(t,2.6,1.1));if(ph){ph.style.transformOrigin='50% 33%';set(ph,{y:(1-pi)*600,o:clamp(pi*2),s:1+z*1.6});}
  tap(K(sc,'tap2')[0],t,2.1);},
 (sc,t)=>{lines(sc,t);const ph=sc.querySelector('.phone');const p=eo(prog(t,0,.8));set(ph,{x:(1-p)*-200,s:1.25-.25*p,o:clamp(p*2)});
  const cr=K(sc,'crop');slide(cr[0],t,.9,300);slide(cr[1],t,1.15,300);tap(sc.querySelector('.tap'),t,1.6);
  const on=prog(t,1.75,.9);K(sc,'hi').forEach((a,i)=>{const k=clamp((on*10-i*.6)/2);a.style.background=k>0?`rgba(214,58,249,${.25+.75*k})`:'#1C1F28';a.style.color=k>.3?'#fff':'#4A4E5C';a.style.boxShadow=k>0?`0 0 ${30*k}px rgba(214,58,249,.7)`:'none';});
  const sv=K(sc,'seventeen')[0];if(sv){sv.textContent=String(Math.round(17*eo(prog(t,1.75,.9))));pop(sv,t,1.7,.5);}rise(K(sc,'solotxt')[0],t,1.9,.5,30);},
 (sc,t)=>{lines(sc,t);const pl=K(sc,'plane')[0];set(pl,{y:-t*40+60,o:eo(prog(t,0,.5))});K(sc,'rrow').forEach((r,i)=>{if(r.style.opacity!=='0')r.style.translate=`0 ${(1-eo(prog(t,i*.08,.6)))*80}px`;});
  const lf=K(sc,'lift')[0];const p=prog(t,1.0,.6);set(lf,{s:.7+.3*back(p),o:clamp(p*3),y:(1-eo(p))*120});tap(sc.querySelector('.tap'),t,1.7);},
 (sc,t)=>{const sh=sc.querySelector('.phone').parentElement;slide(sh,t,0,-400);tap(sc.querySelector('.tap'),t,.6);
  const m=K(sc,'macro')[0];const p=eo(prog(t,.75,.8));set(m,{x:(1-p)*600,o:clamp(p*2),s:1+t*.02});
  const tt=K(sc,'tt')[0];if(tt){if(!tt.dataset.full)tt.dataset.full=tt.textContent;tt.textContent=tt.dataset.full.slice(0,Math.round(tt.dataset.full.length*clamp((t-1.2)/1.3)));}
  const ty=K(sc,'typed')[0];if(ty)ty.style.opacity=t>1.2?1:0;pop(K(sc,'reply')[0],t,2.75);lines(sc,t,.2);},
 (sc,t)=>{lines(sc,t);const c=K(sc,'pcard');slide(c[0],t,.15,-600,0,.8);slide(c[1],t,.3,600,0,.8);
  const arc=K(sc,'arc')[0];if(arc){const p=prog(t,.9,.8);arc.style.opacity=p;arc.style.strokeDashoffset=String(-t*40);}pop(K(sc,'meet')[0],t,1.5,.5);},
 (sc,t)=>{lines(sc,t);const c=K(sc,'fanC')[0],l=K(sc,'fanL')[0],r=K(sc,'fanR')[0];const p=eo(prog(t,0,.7)),q=eo(prog(t,.35,.8));
  set(c,{y:(1-p)*400,o:clamp(p*2)});set(l,{x:(1-q)*390,r:(1-q)*14,o:clamp(q*2)});set(r,{x:(1-q)*-390,r:(1-q)*-14,o:clamp(q*2)});K(sc,'chip').forEach((e,i)=>pop(e,t,1.0+i*.14));},
 (sc,t)=>{const e=K(sc,'end')[0];const c=[...e.children];const p=prog(t,0,.55);set(c[0],{s:.4+.6*back(p),o:clamp(p*3)});rise(c[1],t,.35,.55,50);
  const ln=c[2];if(!ln.dataset.w){ln.innerHTML='<div>Never go solo again.</div>'+ln.innerHTML.split('<br>')[1];ln.dataset.w=1;}rise(ln.children[0],t,.7,.5,40);rise(ln.children[1],t,1.0,.5,40);
  const b=prog(t,1.4,.5);set(c[3],{y:(1-eo(b))*60,o:clamp(b*2)});
  const ring=K(sc,'ring')[0];if(ring){ring.style.transform=`rotate(${t*6}deg)`;[...ring.children].forEach((a,i)=>{const q=prog(t,.25+i*.07,.4);a.style.transform=`rotate(${-t*6}deg) scale(${.4+.6*back(q)})`;a.style.opacity=clamp(q*3);});}
  slide(K(sc,'peekL')[0],t,.5,0,400,.9);slide(K(sc,'peekR')[0],t,.6,0,400,.9);}
];
window.renderAt=t=>{
  scenes.forEach((sc,i)=>{const a=START[i],b=i<8?START[i+1]:END+1;const inA=i===0?-1:a-XF/2,outB=i<8?b+XF/2:END+1;
    const vis=t>=inA&&t<outB;sc.style.display=vis?'block':'none';if(!vis)return;
    const pin=i===0?1:eio(clamp((t-inA)/XF)),pout=i<8?eio(clamp((t-(b-XF/2))/XF)):0;
    // connected zoom-through: the camera keeps travelling forward through every cut
    const s=(1.12-0.12*pin)*(1+0.25*pout), bl=(1-pin)*8+pout*18, o=i<8?1-eio(clamp((t-(b-XF/2))/(XF*.65))):1;
    sc.style.opacity=o;sc.style.transform=`scale(${s})`;sc.style.filter=bl>0.4?`blur(${bl}px)`:'';sc.style.zIndex=100-i;
    const lt=Math.max(0,(t-(i===0?0:inA))*SP);ANIM[i](sc,lt);drift(sc,lt);
    const sh=sc.querySelectorAll('.sheen i');sh.forEach(e=>e.style.setProperty('--sx',`${-60+((lt*45)%220)}%`));});
  const f=document.getElementById('fade');if(f)f.style.opacity=clamp((t-(END-0.4))/0.4);};
Promise.all([document.fonts.ready,...[...document.images].map(i=>i.complete?1:new Promise(r=>i.onload=i.onerror=r))]).then(()=>{window.READY=true;});
