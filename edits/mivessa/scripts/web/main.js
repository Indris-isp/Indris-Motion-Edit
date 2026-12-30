import * as THREE from 'three'; import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
const W=1080,H=1920,FPS=30,GX=150,GY=266,FOV=62,TF=Math.tan(FOV*Math.PI/360),AS=9/16;
const SH=[['s1',0,3],['s2',3,6],['s3',6,10],['s4',10,14],['s5',14,18],['s6',18,23],['end',23,25]];
const R=new THREE.WebGLRenderer({antialias:false,preserveDrawingBuffer:true}); R.setSize(W,H); R.autoClear=false; document.body.append(R.domElement);
THREE.ColorManagement.enabled=false; R.outputColorSpace=THREE.LinearSRGBColorSpace; // photo plates stay in display space; the 3D props tone-map themselves
const TL=new THREE.TextureLoader(), load=u=>new Promise((r,j)=>TL.load(u,t=>{t.wrapS=t.wrapT=THREE.MirroredRepeatWrapping;t.minFilter=THREE.LinearMipmapLinearFilter;t.anisotropy=4;r(t)},0,j)), bin=u=>fetch(u).then(r=>r.arrayBuffer()).then(b=>new Float32Array(b));
const rt=(w=W,h=H,o={})=>new THREE.WebGLRenderTarget(w,h,{type:THREE.HalfFloatType,samples:o.s||0,generateMipmaps:!!o.m,minFilter:o.m?THREE.LinearMipmapLinearFilter:THREE.LinearFilter});
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)), ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)}, mix=(a,b,k)=>a+(b-a)*k, pu=(t,c,s)=>Math.exp(-(((t-c)/s)**2));
const nz=(t,s,f)=>{let v=0;for(const [k,a] of [[1,1],[1.7,.55],[2.9,.3],[6.1,.1]])v+=a*Math.sin(6.2832*f*k*t+Math.sin(s*12.9898*k)*43758.5);return v/1.6};
const Z=d=>1/(.27+.95*d);                                                     // disparity -> metres
// ---------- a photo layer = depth mesh whose un-moved projection is exactly the photograph
class Layer{constructor(d,map,alpha,o={}){const n=(GX+1)*(GY+1);this.p0=new Float32Array(n*3);this.im=new Float32Array(n*2);const uv=new Float32Array(n*2);
  for(let j=0,i=0;j<=GY;j++)for(let k=0;k<=GX;k++,i++){const u=-.08+1.16*k/GX,v=-.08+1.16*j/GY,z=Z(d[i])*(o.zk||1);this.p0.set([(u*2-1)*TF*AS*z,(1-v*2)*TF*z,-z],i*3);this.im.set([u*941,v*1672],i*2);uv.set([u,1-v],i*2)}
  const ix=[];for(let j=0;j<GY;j++)for(let k=0;k<GX;k++){const a=j*(GX+1)+k,b=a+1,c=a+GX+1,e=c+1;ix.push(a,c,b,b,c,e)}
  const g=this.g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(this.p0.slice(),3));g.setAttribute('uv',new THREE.BufferAttribute(uv,2));g.setIndex(ix);
  this.m=new THREE.ShaderMaterial({transparent:!!alpha,depthWrite:true,side:THREE.DoubleSide,uniforms:{map:{value:map},al:{value:alpha},ha:{value:alpha?1:0},rf:{value:null},tm:{value:null},rk:{value:0},res:{value:new THREE.Vector2(W,H)},bl:{value:o.blur||0},clipN:{value:new THREE.Vector4(0,0,0,1)}},
   vertexShader:`varying vec2 u;varying vec3 w;void main(){u=uv;vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}`,
   fragmentShader:`uniform sampler2D map,al,rf,tm;uniform float ha,rk,bl;uniform vec2 res;uniform vec4 clipN;varying vec2 u;varying vec3 w;
   void main(){if(dot(clipN.xyz,w)+clipN.w<0.)discard;vec4 c=vec4(texture2D(map,u,bl).rgb,1.);if(ha>.5){c.a=texture2D(al,u).r;if(c.a<.02)discard;}
   if(rk>0.){float t=texture2D(tm,u).r;if(t>.01){vec2 s=gl_FragCoord.xy/res;vec4 q=vec4(0.);float W=0.;for(int i=-3;i<=3;i++)for(int j=-2;j<=2;j++){float k=exp(-float(i*i)*.16-float(j*j)*.3);q+=texture2D(rf,s+vec2(float(i)*.0022,float(j)*.0042),1.5)*k;W+=k;}q/=W;
     float g=clamp(1.-abs(normalize(w-cameraPosition).y)*1.6,.25,1.);c.rgb=mix(c.rgb,mix(c.rgb*.55,q.rgb/max(q.a,.01),.55),q.a*t*rk*g);}}
   gl_FragColor=c;}`});
  this.mesh=new THREE.Mesh(g,this.m);this.mesh.frustumCulled=false}
 warp(f){const a=this.g.attributes.position,p=a.array,v=[0,0,0];for(let i=0;i<p.length/3;i++){v[0]=this.p0[i*3];v[1]=this.p0[i*3+1];v[2]=this.p0[i*3+2];f(v,this.im[i*2],this.im[i*2+1]);p.set(v,i*3)}a.needsUpdate=true}}
const px=z=>z*TF/836;                                                         // one still-pixel in metres at depth z
const plat=(x,y,cx,cy,r0,r1)=>1-ss(r0,r1,Math.hypot(x-cx,y-cy));
const rotY=(v,c,a)=>{const x=v[0]-c[0],z=v[2]-c[2],C=Math.cos(a),S=Math.sin(a);v[0]=c[0]+x*C+z*S;v[2]=c[2]-x*S+z*C}, rotX=(v,c,a)=>{const y=v[1]-c[1],z=v[2]-c[2],C=Math.cos(a),S=Math.sin(a);v[1]=c[1]+y*C-z*S;v[2]=c[2]+y*S+z*C}, rotZ=(v,c,a)=>{const x=v[0]-c[0],y=v[1]-c[1],C=Math.cos(a),S=Math.sin(a);v[0]=c[0]+x*C-y*S;v[1]=c[1]+x*S+y*C};
const at=(x,y,z)=>[(x/941*2-1)*TF*AS*z,(1-y/1672*2)*TF*z,-z];
// ---------- procedural instancing: dust motes
function dust(n,col,box,sz){const g=new THREE.PlaneGeometry(1,1),m=new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,uniforms:{t:{value:0},col:{value:new THREE.Color(...col)},lp:{value:new THREE.Vector3(-1.2,.7,-1.4)},k:{value:1}},
  vertexShader:`attribute vec4 s;uniform float t;uniform vec3 lp;varying vec2 u;varying float a;void main(){u=uv*2.-1.;vec3 c=instanceMatrix[3].xyz;c+=vec3(sin(t*.5*s.x+s.w*6.)*.05,-mod(t*.02*s.y+s.w,.3)+.1,cos(t*.4*s.z+s.w*9.)*.05);float tw=.45+.55*sin(t*2.*s.y+s.w*40.);a=tw*exp(-length(c-lp)*.75);vec4 p=viewMatrix*vec4(c,1.);p.xy+=u*instanceMatrix[0].x;gl_Position=projectionMatrix*p;}`,
  fragmentShader:`uniform vec3 col;uniform float k;varying vec2 u;varying float a;void main(){float d=dot(u,u);gl_FragColor=vec4(col*a*k*exp(-d*3.5)*(1.-smoothstep(.7,1.,d)),1.);}`});
 const I=new THREE.InstancedMesh(g,m,n),M=new THREE.Matrix4(),s=new Float32Array(n*4);let q=7;const r=()=>(q=(q*16807)%2147483647)/2147483647;for(let i=0;i<n;i++){const z=sz*(.4+r()*r()*2);M.makeScale(z,z,z).setPosition(mix(box[0],box[1],r()),mix(box[2],box[3],r()),mix(box[4],box[5],r()));I.setMatrixAt(i,M);s.set([r()+.3,r()+.4,r()+.3,r()],i*4)}
 g.setAttribute('s',new THREE.InstancedBufferAttribute(s,4));I.frustumCulled=false;return I}
// ---------- procedural instancing: black knit, every stitch is an instance (13k)
function knitTex(){const sc=new THREE.Scene();sc.background=new THREE.Color(.010,.010,.012);const c=new THREE.OrthographicCamera(-.5,.5,.89,-.89,.1,10);c.position.z=3;
 class Loop extends THREE.Curve{getPoint(t){const a=t*2-1;return new THREE.Vector3(.44*Math.abs(a)**.8*Math.sign(a),.95*Math.abs(a)**1.5-.35,.22*Math.cos(a*2.6))}}
 const g=new THREE.TubeGeometry(new Loop,12,.2,6),nx=104,ny=292,I=new THREE.InstancedMesh(g,new THREE.MeshStandardMaterial({color:0x17171b,roughness:.82,metalness:0}),nx*ny),M=new THREE.Matrix4(),q=new THREE.Quaternion(),E=new THREE.Euler();let i=0;const s=1/nx;
 for(let y=0;y<ny;y++)for(let x=0;x<nx;x++,i++){E.set(0,0,Math.sin(x*12.9+y*78.2)*.05);M.compose(new THREE.Vector3((x+.5)/nx-.5+Math.sin(y*.21)*.0012,(y+.5)*s*.66-.92,0),q.setFromEuler(E),new THREE.Vector3(s,s*.8,s));I.setMatrixAt(i,M)}
 sc.add(I);const l=new THREE.DirectionalLight(0xfff1e0,6);l.position.set(-3,2.2,1.6);sc.add(l);const l2=new THREE.DirectionalLight(0xbfd0ff,2);l2.position.set(3,-1,1.5);sc.add(l2,new THREE.AmbientLight(0xffffff,.35));
 const t=new THREE.WebGLRenderTarget(1080,1920,{samples:4,type:THREE.HalfFloatType,generateMipmaps:true,minFilter:THREE.LinearMipmapLinearFilter,wrapS:THREE.MirroredRepeatWrapping,wrapT:THREE.MirroredRepeatWrapping});R.setRenderTarget(t);R.clear();R.render(sc,c);R.setRenderTarget(null);return t.texture}
// ---------- end card: real 3D, planar-reflected table
function endCard(logo){const sc=new THREE.Scene();sc.background=new THREE.Color(.80,.72,.64);const pm=new THREE.PMREMGenerator(R);sc.environment=pm.fromScene(new RoomEnvironment(),.04).texture;sc.environmentIntensity=.55;
 const cv=document.createElement('canvas');cv.width=cv.height=1400;const x=cv.getContext('2d');x.fillStyle='#f4e6d6';x.fillRect(0,0,1400,1400);x.drawImage(logo.image,1400/2-1120/2,150,1120,1120*1080/1450);x.fillStyle='#1a1516';x.textAlign='center';x.font='92px Mar';x.fillText('Discover MIVÉSSA',700,1085);
 const T=new THREE.CanvasTexture(cv);T.anisotropy=8;T.generateMipmaps=true;const g=new THREE.Group(),r=.40;
 const rim=new THREE.Mesh(new THREE.TorusGeometry(r,.016,24,160),new THREE.MeshStandardMaterial({color:0xe8b498,metalness:.75,roughness:.34}));
 const disc=new THREE.Mesh(new THREE.CylinderGeometry(r,r,.03,128),new THREE.MeshStandardMaterial({color:0xe8d2bf,roughness:.6}));disc.rotation.x=Math.PI/2;disc.position.z=-.012;
 const face=new THREE.Mesh(new THREE.CircleGeometry(r-.006,128),new THREE.MeshStandardMaterial({map:T,roughness:.72}));face.position.z=.006;
 const foot=new THREE.Mesh(new THREE.BoxGeometry(.27,.045,.11),rim.material);foot.position.y=-r-.028;foot.castShadow=true;g.add(rim,disc,face,foot);[rim,disc].forEach(m=>m.castShadow=true);g.position.y=r+.05;sc.add(g);
 const wall=new THREE.Mesh(new THREE.PlaneGeometry(6,5),new THREE.MeshStandardMaterial({color:0xd9c5b2,roughness:.95}));wall.position.set(0,1.5,-1.1);wall.receiveShadow=true;sc.add(wall);
 const L=new THREE.SpotLight(0xfff0dc,20,8,.5,.85,2);L.position.set(-1.5,2.6,1.9);L.target=g;L.castShadow=true;L.shadow.mapSize.set(1024,1024);L.shadow.radius=9;L.shadow.bias=-.0006;L.shadow.normalBias=.02;sc.add(L);R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFSoftShadowMap;
 const cam=new THREE.PerspectiveCamera(36,AS,.05,20),mc=cam.clone(),mr=rt(540,960,{m:1});
 const tm=new THREE.ShaderMaterial({uniforms:{rf:{value:mr.texture},wood:{value:null},mv:{value:new THREE.Matrix4()}},vertexShader:`uniform mat4 mv;varying vec4 s;varying vec3 w;void main(){vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;s=mv*p;gl_Position=projectionMatrix*viewMatrix*p;}`,
  fragmentShader:`uniform sampler2D rf;varying vec4 s;varying vec3 w;float h(vec2 p){return fract(sin(dot(p,vec2(12.9,78.2)))*43758.5);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
  void main(){float g=n(vec2(w.x*3.,w.z*55.))*.6+n(vec2(w.x*9.,w.z*190.))*.4;vec3 c=mix(vec3(.80,.63,.47),vec3(.90,.75,.59),g);c*=mix(1.03,.80,smoothstep(.0,1.6,length(w.xz-vec2(-.2,.1))));float sh=smoothstep(.0,.34,length((w.xz-vec2(.06,-.03))*vec2(.9,2.2)));c*=mix(.62,1.,sh);
  vec2 u=s.xy/s.w*.5+.5;u.x+=(g-.5)*.004;vec3 q=vec3(0.);float W=0.;for(int i=-3;i<=3;i++){float k=exp(-float(i*i)*.2);q+=textureLod(rf,u+vec2(float(i)*.003,0.),1.6).rgb*k;W+=k;}float f=.10+.50*pow(1.-abs(normalize(cameraPosition-w).y),3.);gl_FragColor=vec4(mix(c,q/W,f),1.);}`});
 const table=new THREE.Mesh(new THREE.PlaneGeometry(6,3.2),tm);table.rotation.x=-Math.PI/2;table.position.z=.5;sc.add(table);const D=dust(260,[1,.86,.66],[-.8,.8,0,1.5,-.8,.8],.006);D.material.uniforms.lp.value.set(-.6,1.2,.3);sc.add(D);
 return{sc,cam,g,render(t,out){const a=ss(0,1.7,t);cam.position.set(mix(-.16,.0,a)+nz(t,2,.4)*.003,.66+nz(t,3,.4)*.003,mix(3.05,2.82,a));cam.lookAt(0,.50,0);cam.updateMatrixWorld();g.rotation.y=mix(-.42,-.03,1-Math.pow(1-cl(t/1.1),3));D.material.uniforms.t.value=t+5;
  mc.copy(cam);mc.position.y*=-1;mc.up.set(0,1,0);mc.lookAt(0,-.47,0);mc.updateMatrixWorld();mc.projectionMatrix.copy(cam.projectionMatrix);table.visible=false; // mirror camera below the table; image is flipped in v
  const F=new THREE.Matrix4().makeScale(1,-1,1);tm.uniforms.mv.value.copy(cam.projectionMatrix).multiply(cam.matrixWorldInverse).multiply(F); // point -> its mirror seen by the real camera
  g.scale.y=-1;const gy=g.position.y;g.position.y=-gy;wall.position.y=-1.5;R.setRenderTarget(mr);R.clear();sc.traverse(o=>{if(o.isMesh&&o.material.side!==undefined&&o!==table)o.material.side=THREE.DoubleSide});R.render(sc,cam);g.scale.y=1;g.position.y=gy;wall.position.y=1.5;tm.uniforms.mv.value.copy(cam.projectionMatrix).multiply(cam.matrixWorldInverse);
  table.visible=true;R.setRenderTarget(out);R.clear();R.render(sc,cam)}}}
// ---------- full-screen passes
const fq=new THREE.Mesh(new THREE.PlaneGeometry(2,2)),fs=new THREE.Scene().add(fq),fc=new THREE.OrthographicCamera(-1,1,1,-1,0,1),V=`varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}`;
const pass=(m,o)=>{fq.material=m;R.setRenderTarget(o);R.render(fs,fc)}, mat=(u,f)=>new THREE.ShaderMaterial({uniforms:Object.fromEntries(Object.entries(u).map(([k,v])=>[k,{value:v}])),vertexShader:V,fragmentShader:f,depthTest:false,depthWrite:false});
const RAY=mat({a:null,lp:new THREE.Vector2,th:.8,t:0,line:0},`uniform sampler2D a;uniform vec2 lp;uniform float th,t,line;varying vec2 u;float h(vec2 p){return fract(sin(dot(p,vec2(12.9,78.2)))*43758.5);}
 void main(){vec2 L=lp;if(line>0.)L.x=mix(u.x,lp.x,.35);vec2 d=(L-u)/34.;vec2 p=u+d*h(gl_FragCoord.xy);float s=0.,k=1.;for(int i=0;i<34;i++){vec2 q=clamp(p,0.,1.);vec3 c=texture2D(a,q).rgb;float l=dot(c,vec3(.3,.59,.11));s+=smoothstep(th,1.,l)*k;k*=.972;p+=d;}
 s/=20.;float an=atan(u.y-L.y,u.x-L.x);float st=.72+.28*sin(an*31.+t*.25)*sin(an*13.-t*.17);gl_FragColor=vec4(vec3(s*st),1.);}`);
const GRADE=mat({a:null,b:null,r:null,kn:null,sl:0,vb:0,rk:0,rc:new THREE.Color,kk:0,kz:1,ky:0,edge:0,ex:1,wb:new THREE.Color(1,1,1),fr:0,xf:0},`uniform sampler2D a,b,r,kn;uniform float sl,vb,rk,kk,kz,ky,edge,ex,fr,xf;uniform vec3 rc,wb;varying vec2 u;
 float h(vec2 p){p=fract(p*vec2(123.34,456.21)+fr*.137);p+=dot(p,p+45.32);return fract(p.x*p.y);}
 vec3 S(vec2 p){float x=p.x+sl;if(sl<=0.)return texture2D(a,p).rgb+texture2D(r,p).rgb*rc*rk;float w=.07;vec3 A=texture2D(a,vec2(min(x,1.),p.y)).rgb,B=texture2D(b,vec2(max(x-1.,0.),p.y)).rgb;return mix(A,B,smoothstep(1.-w,1.+w,x));}
 void main(){vec3 c=vec3(0.);if(vb>.0005){float j=h(gl_FragCoord.xy);for(int i=0;i<28;i++)c+=S(u+vec2((float(i)+j)/28.-.5,0.)*vb);c/=28.;}else c=S(u);
 if(xf>0.)c=mix(c,texture2D(b,u).rgb,xf);
 if(kk>0.){vec2 q=(u-.5)*kz+.5;float wv=sin(q.x*7.+ky*5.)*.03+sin(q.x*15.+1.)*.012;vec3 k=texture2D(kn,vec2(q.x,q.y-ky*.6)).rgb;float fold=.75+.35*sin(q.x*5.5+q.y*2.2+ky*4.)*.6;k*=fold*1.5;float e=edge>0.?1.-smoothstep(-.09,.09,u.y-(1.12-ky*1.35)-wv):1.;c=mix(c,k,kk*e);}
 c*=ex*wb;                                                                   // colour grade: gentle S-curve, warm highs / cool lows, roll-off, saturation
 c=max(c,0.);float l=dot(c,vec3(.2126,.7152,.0722));c=mix(c,c*c*(3.-2.*min(c,1.)),.16*(1.-smoothstep(.75,1.,l)));c+=mix(vec3(-.006,.0,.008),vec3(.010,.003,-.010),smoothstep(.15,.8,l))*smoothstep(0.,.08,l);c=mix(vec3(l),c,1.05);c=mix(c,1.-exp(-(c-.82)/.18)*.18,step(.82,c));
 vec2 v=u-.5;c*=1.-dot(v,v)*.16;float g=(h(gl_FragCoord.xy)+h(gl_FragCoord.xy+17.3)-1.);c+=g*.020*(1.-.55*l);gl_FragColor=vec4(c,1.);}`);
const COPY=mat({a:null},`uniform sampler2D a;varying vec2 u;void main(){gl_FragColor=texture2D(a,u);}`);
// ---------- scenes
const A={},SC={},cam=new THREE.PerspectiveCamera(FOV,AS,.02,30),RA=rt(W,H,{s:4,m:1}),RB=rt(W,H,{s:4}),RR=rt(270,480),RF=rt(540,960,{m:1}),RAY2=rt(270,480);let knit,end;
for(const s of ['s1','s2','s3','s4','s5','s6']){const [fm,bm,am,fd,bd]=await Promise.all([load(`a/${s}_fg.jpg`),load(`a/${s}_bg.jpg`),load(`a/${s}_a.png`),bin(`a/${s}_fg.bin`),bin(`a/${s}_bg.bin`)]);
 const sc=new THREE.Scene(),bg=new Layer(bd,bm,null,{blur:s=='s2'?0:.35}),fg=new Layer(fd,fm,am);bg.mesh.renderOrder=0;fg.mesh.renderOrder=1;sc.add(bg.mesh,fg.mesh);const o=SC[s]={sc,bg,fg};
 if(s=='s3'){const [m,a,d]=await Promise.all([load('a/s3_gar.jpg'),load('a/s3_gar_a.png'),bin('a/s3_gar.bin')]);o.gar=new Layer(d,m,a,{zk:.985});o.gar.mesh.renderOrder=2;sc.add(o.gar.mesh)}
 if(s=='s6'){const [m,a]=await Promise.all([load('a/s6_hand.jpg'),load('a/s6_hand_a.png')]);o.hand=new Layer(fd,m,a,{zk:.985});o.hand.mesh.renderOrder=2;o.hand.m.depthTest=false;sc.add(o.hand.mesh)}
 o.dust=dust(s<'s3'?120:340,s<'s3'?[1,.85,.62]:[1,.95,.86],[-1.1,.7,-.9,.9,-2.6,s=='s2'?-1.5:-.45],.0042);if(s>='s3')o.dust.material.uniforms.k.value=.42;if(s<'s3')o.dust.material.uniforms.lp.value.set(.1,.9,-1.2),o.dust.material.uniforms.k.value=.45;o.dust.renderOrder=3;sc.add(o.dust);
 if(s=='s2'){bg.m.uniforms.tm.value=await load('a/s2_table.png');bg.m.uniforms.rf.value=RF.texture;
  let pts=[];for(let i=0;i<bg.im.length/2;i++){const x=bg.im[i*2],y=bg.im[i*2+1];if((x>30&&x<540&&y>1225&&y<1330&&y<1240+x*.2))pts.push([bg.p0[i*3],bg.p0[i*3+1],bg.p0[i*3+2]])}
  let m=new THREE.Matrix3(),b=new THREE.Vector3(),e=Array(9).fill(0);for(const [x,y,z] of pts){const r=[x,z,1];for(let i=0;i<3;i++){for(let j=0;j<3;j++)e[i*3+j]+=r[i]*r[j];b.setComponent(i,b.getComponent(i)+r[i]*y)}}m.set(...e);b.applyMatrix3(m.invert());o.pl=new THREE.Plane(new THREE.Vector3(-b.x,1,-b.y).normalize(),0);o.pl.constant=-o.pl.normal.y*b.z;console.log('table plane',o.pl.normal.toArray().map(v=>v.toFixed(3)).join(),o.pl.constant.toFixed(3),pts.length)}}
const logo=await load('a/logo.png');await document.fonts.load('90px Mar');knit=knitTex();end=endCard(logo);
// ---------- per-shot acting + camera
const breathe=(v,x,y,t,cx,cy,k=1)=>{const w=plat(x,y,cx,cy,60,330),b=Math.sin(t*1.75)*k;v[2]+=.0035*b*w;v[1]+=.0016*b*w};
function pose(s,t,g){const o=SC[s],f=o.fg;let c=[0,0,-.025],r=[0,0,0],amp=1;
 if(s=='s1'){amp=1.5;const k=ss(.35,1.1,t),w=ss(2.15,2.75,t);r[1]=.010-.021*k-.004*w;c[0]=.004*k;c[2]=-.05;f.warp((v,x,y)=>{breathe(v,x,y,t,420,1100);rotY(v,at(420,1500,.9),(-.03*(1-k)+nz(t,9,.3)*.006)*ss(1600,900,y))})}
 if(s=='s2'){const k=ss(-.25,3.1,t);c=[mix(-.012,.014,k),mix(.0,-.012,k),-mix(.03,.15,k)];r[1]=mix(-.004,-.030,k)-.05*Math.exp(-t*7)*Math.cos(t*16)*(g<3?0:1);r[0]=-.01*k;amp=.8}
 if(s=='s3'){const w=ss(2.45,3.62,t),q=w*w*(1.6-.6*w),lift=ss(.05,.55,t),bob=nz(t,5,.45);f.warp((v,x,y)=>{breathe(v,x,y,t,480,800);rotY(v,at(470,1400,1),nz(t,4,.3)*.012)});
  o.gar.warp((v,x,y)=>{const arm=((x<300||x>742)?ss(985,600,y):1)*(x<215&&y>700?mix(.3,1,ss(150,215,x)):1),edge=(x<300?ss(120,300,x):x>742?ss(830,742,x):1),k=Math.max(arm*.97,.12)*mix(1,edge,.15);const z=-v[2];v[1]+=(-.02*(1-lift)+bob*.0035)*arm;v[0]+=nz(t,6,.4)*.003*arm;rotY(v,at(515,600,.8),nz(t,8,.5)*.02*arm);v[2]+=Math.sin(x*.012+t*2.4)*.004*ss(700,1500,y);const a=q*k;v[0]+=-.028*a;v[1]+=.145*a*(1-.25*q);v[2]+=(z-.105)*a*.985});c[2]-=.03*ss(0,3,t)}
 if(s=='s4'){const a=.17*Math.sin(cl((t-.55)/2.9)*6.2832)*ss(.5,.9,t)*(1-ss(3.3,3.6,t)),h=Math.sin(cl((t-1.15)/1.5)*9.42)*ss(1.05,1.3,t)*(1-ss(2.5,2.8,t)),pv=at(485,1300,1.02);f.warp((v,x,y)=>{const w=plat(x,y,712,1320,95,300)*ss(610,680,x)*(y>820?1:ss(700,820,y));v[1]+=(h*17-6*Math.abs(h))*px(-v[2])*w;v[0]-=Math.abs(h)*5*px(-v[2])*w;breathe(v,x,y,t,480,850);rotY(v,pv,a+nz(t,7,.3)*.012);rotZ(v,at(485,1650,1.02),nz(t,8,.22)*.006)});c[2]-=.05*ss(0,4,t)}
 if(s=='s5'){const e=ss(1.05,1.6,t)*(1-ss(2.35,2.62,t))+.12*pu(t,2.72,.1),pv=at(500,1600,.95);f.warp((v,x,y)=>{const hand=plat(x,y,272,1262,125,330),band=Math.exp(-(((x-420)/250)**2))*(1-ss(35,150,Math.abs(y-1318))),w=Math.max(hand,band),p=px(-v[2]);v[1]-=24*e*p*w;v[0]-=9*e*p*w;v[2]+=.022*e*w;breathe(v,x,y,t,520,880);rotY(v,pv,nz(t,3,.27)*.018+.02*Math.sin(t*1.1));rotZ(v,pv,nz(t,12,.2)*.005)});c[2]-=.04*ss(0,4,t)+.0}
 if(s=='s6'){const l=ss(2.55,3.35,t),b=.13*(pu(t,1.35,.16)-.5*pu(t,1.62,.13)+.7*pu(t,1.9,.15))-.18*(1-ss(.0,.42,t)),el=at(172,1050,.9),hp=at(500,1420,1),la=ss(1.45,1.6,t)*(1-ss(2.1,2.5,t))*Math.sin(t*31)*.0022+ss(3.1,3.3,t)*(1-ss(3.9,4.3,t))*Math.sin(t*28)*.0015;
  const body=(v,x,y)=>{breathe(v,x,y,t,500,980);v[1]+=la*ss(1300,800,y);const k=ss(1480,700,y);rotX(v,hp,.17*l*k);v[2]+=.05*l*k;rotY(v,hp,nz(t,4,.3)*.014)};f.warp(body);
  const ez=at(150,1045,-0+1/(.27+.95*.62));o.hand.warp((v,x,y)=>{const e=[ez[0],ez[1],v[2]];rotZ(v,e,b*ss(1075,985,y));v[2]+=.022*pu(t,1.35,.4)*ss(1050,900,y);body(v,x,y)})}
 for(let i=0;i<3;i++){c[i]+=nz(g,i*3+1,.42)*.0042*amp*(i==2?.6:1);r[i]+=nz(g,i*5+2,.5)*[.0045,.0045,.004][i]*amp}
 cam.zoom=s=='s1'?1.075:s=='s2'?1.01:1.022;cam.updateProjectionMatrix();cam.position.set(...c);cam.rotation.set(...r,'YXZ');cam.updateMatrixWorld();o.dust.material.uniforms.t.value=g;return o}
function draw(s,t,g,out){if(s=='end'){end.render(t,out);return}
 const o=pose(s,t,g);
 if(o.pl){const M=new THREE.Matrix4(),n=o.pl.normal,d=o.pl.constant;M.set(1-2*n.x*n.x,-2*n.x*n.y,-2*n.x*n.z,-2*n.x*d,-2*n.x*n.y,1-2*n.y*n.y,-2*n.y*n.z,-2*n.y*d,-2*n.x*n.z,-2*n.y*n.z,1-2*n.z*n.z,-2*n.z*d,0,0,0,1); // reflect the scene in the shelf plane
  for(const L of [o.fg,o.bg]){L.mesh.matrixAutoUpdate=false;L.mesh.matrix.copy(M);L.m.uniforms.clipN.value.set(-n.x,-n.y,-n.z,-d-.004)}o.bg.m.uniforms.rk.value=0;o.bg.m.uniforms.rf.value=null;o.dust.visible=false;R.setClearColor(0,0);R.setRenderTarget(RF);R.clear();R.render(o.sc,cam);R.setClearColor(0,1);
  for(const L of [o.fg,o.bg]){L.mesh.matrix.identity();L.m.uniforms.clipN.value.set(0,0,0,1)}o.bg.m.uniforms.rk.value=.85;o.bg.m.uniforms.rf.value=RF.texture;o.dust.visible=true}
 R.setRenderTarget(out);R.clear();R.render(o.sc,cam)}
const cache={};async function face(s,t){if(s=='s2'||s=='end')return;const o=SC[s],i=String(Math.min(Math.round(t*FPS),window.NF?.[s]??1e9)).padStart(4,'0');if(o.fi===i)return;try{const x=await load(`f/${s}/${i}.jpg`);if(o.ft)o.ft.dispose();o.ft=x;o.fg.m.uniforms.map.value=x;o.fi=i}catch(e){window.MISS=(window.MISS||0)+1}}
window.renderAt=async g=>{let [s,a,b]=SH.find(x=>g>=x[1]-1e-6&&g<x[2]-1e-6)||SH[6],t=g-a,U=GRADE.uniforms;
 const w=x=>ss(2.52,3.18,x)**1.25,off=g>2.4&&g<3.2?w(g):0;U.sl.value=0;U.vb.value=0;U.kk.value=0;U.edge.value=0;U.xf.value=0;U.kz.value=1;U.ky.value=0;
 if(off>0){await face('s1',Math.min(g,2.96));draw('s1',Math.min(g,2.96),g,RA);draw('s2',Math.max(g-3,0),g,RB);U.sl.value=off;U.vb.value=Math.abs(w(g+.5/FPS)-w(g-.5/FPS))*.95;s='s1'}else{await face(s,t);draw(s,t,g,RA)}
 if(g>=22.83&&g<23){draw('end',0,g,RB);U.xf.value=ss(22.83,23,g)}
 const bed=s>='s3'&&s<='s6';RAY.uniforms.a.value=RA.texture;RAY.uniforms.lp.value.set(bed?-.22:.55,bed?.86:1.05);RAY.uniforms.th.value=bed?.80:.86;RAY.uniforms.t.value=g;RAY.uniforms.line.value=bed?0:1;pass(RAY,RR);
 U.a.value=RA.texture;U.b.value=RB.texture;U.r.value=RR.texture;U.rk.value=s=='end'?.0:bed?.30:.16;U.rc.value.setRGB(...(bed?[1,.95,.86]:[1,.84,.62]));U.kn.value=knit;
 if(s=='s3'){U.kk.value=ss(3.32,3.62,t);U.kz.value=mix(.98,.8,ss(3.3,4,t))}
 if(s=='s4'&&t<.75){U.kk.value=1;U.edge.value=1;const q=ss(.08,.72,t);U.ky.value=q*1.02;U.kz.value=mix(.8,.95,q);if(t<.08)U.edge.value=0}
 U.ex.value=(bed?1.02:1)*(1+nz(g,30,.12)*.008)*(s=='s4'?mix(1.10,1,ss(.3,1.1,t)):1);U.wb.value.setRGB(...(bed?[1.012,1,.985]:[1.0,1,1]));U.fr.value=Math.round(g*FPS)%97;pass(GRADE,null);return s};
window.READY=true;
