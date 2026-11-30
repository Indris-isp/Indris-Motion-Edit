// Helpers copied from the reviewed kit (edits/income-first/v2: scenes.js, scenes2.js, scenes3.js),
// re-sized for a 16:9 1920x1080 frame. Every scene is a pure function of time: init once, then renderAt(t).
const W = 1920, H = 1080;
const S = document.getElementById('stage');
const P = new URLSearchParams(location.search);
const NAME = P.get('name');

// Druti IT brand tokens (edits/drutiit/brand/brand_kit.md)
const BG = '#F8FAFC', INK = '#0F172A', MUTED = '#475569', LINE = '#E2E8F0', BLUE = '#007BFF', CYAN = '#00BFFF';

const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const eo = u => 1 - Math.pow(1 - clamp(u), 3);                 // ease-out
const eo5 = u => 1 - Math.pow(1 - clamp(u), 5);                // ease-out-quint (brand UI default)
const eio = u => { u = clamp(u); return u < .5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2; };
const back = (u, s = 1.7) => { u = clamp(u) - 1; return 1 + u * u * ((s + 1) * u + s); };
const lerp = (a, b, u) => a + (b - a) * u;
function mulberry(a) { return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

function el(tag, css = {}, parent = S, html = null, cls = '') {
  const e = document.createElement(tag); if (cls) e.className = cls; Object.assign(e.style, css);
  if (html != null) e.innerHTML = html; parent.appendChild(e); return e;
}
// word-by-word rise-in (house caption animation): opacity, blur, rise
function reveal(e, t, t0, rise = 28, d = 0.24) {
  const u = (t - t0) / d;
  e.style.opacity = clamp(u * 1.6);
  e.style.filter = `blur(${(10 * (1 - eo(u))).toFixed(2)}px)`;
  e.style.transform = `translateY(${(rise * (1 - eo(u))).toFixed(2)}px)`;
}
// pop with overshoot (chips, pills: 0 -> 104 -> 100%)
function pop(e, t, t0, d = 0.3) {
  const u = (t - t0) / d;
  e.style.opacity = clamp(u * 3);
  e.style.transform = (e.dataset.base || '') + ` scale(${u <= 0 ? 0.6 : back(u, 1.4)})`;
}
// a caption line: [[word, t0, cls]] -> spans inside box; returns update(t)
function words(box, items) {
  const spans = items.map(([w, t0, cls], i) => [el('span', { display: 'inline-block', whiteSpace: 'pre' }, box, (i ? ' ' : '') + w, cls || ''), t0]);
  return t => spans.forEach(([s, t0]) => reveal(s, t, t0, 22));
}

// ------------------------------------------------------------------ 3D: renderer + depth-of-field post pass (kit makeStudio, 16:9)
function makeStudio({ dof = null, env = 'studio', exposure = 0.62, tone = true } = {}) {
  const cv = el('canvas', { position: 'absolute', left: '0', top: '0', width: W + 'px', height: H + 'px' });
  cv.width = W; cv.height = H;
  const R = new THREE.WebGLRenderer({ canvas: cv, antialias: true, alpha: false, preserveDrawingBuffer: true });
  R.setPixelRatio(1); R.setSize(W, H, false);
  R.outputEncoding = THREE.sRGBEncoding; R.toneMapping = tone ? THREE.ACESFilmicToneMapping : THREE.NoToneMapping; R.toneMappingExposure = exposure;
  R.shadowMap.enabled = true; R.shadowMap.type = THREE.VSMShadowMap;
  const pm = new THREE.PMREMGenerator(R), es = new THREE.Scene();
  es.background = new THREE.Color(env === 'cool' ? 0x2a2e33 : 0x2c2926);
  const boxes = env === 'cool'
    ? [[0, 7, 0, 10, 1, 0xffffff, 0.8], [-7, 2, 2, 1, 6, 0xe8f3ff, 0.6], [7, 2, -2, 1, 5, 0xffffff, 0.5], [0, -6, 0, 16, 1, 0x30363c, 1]]
    : [[0, 7, 0, 10, 1, 0xffffff, 0.7], [-7, 2, 2, 1, 6, 0xfff3e2, 0.6], [7, 2, -2, 1, 5, 0xffffff, 0.5], [0, -6, 0, 16, 1, 0x3a342e, 1]];
  for (const [x, y, z, w, h, c, k] of boxes) {
    const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, 3), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k) }));
    m.position.set(x, y, z); es.add(m);
  }
  const envMap = pm.fromScene(es, 0.04).texture;
  if (P.get('nodof')) dof = null;
  const out = { R, cv, envMap };
  if (!dof) { out.render = (sc, cam) => R.render(sc, cam); return out; }
  const rtC = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 });
  const rtD = new THREE.WebGLRenderTarget(W, H);
  rtD.depthTexture = new THREE.DepthTexture(W, H); rtD.depthTexture.type = THREE.UnsignedIntType;
  const depthOnly = new THREE.MeshBasicMaterial({ colorWrite: false });
  const U = { tC: { value: rtC.texture }, tD: { value: rtD.depthTexture }, near: { value: 0.1 }, far: { value: 100 },
    focus: { value: dof.focus }, aperture: { value: dof.aperture }, maxR: { value: dof.maxR || 36 }, bgCoc: { value: dof.bgCoc == null ? 6 : dof.bgCoc }, res: { value: new THREE.Vector2(W, H) } };
  const q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ uniforms: U, depthTest: false, depthWrite: false, toneMapped: true,
    vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }',
    fragmentShader: `#include <packing>
      uniform sampler2D tC; uniform sampler2D tD; uniform float near, far, focus, aperture, maxR, bgCoc; uniform vec2 res; varying vec2 vUv;
      float vz(vec2 uv){ return -perspectiveDepthToViewZ(texture2D(tD, uv).x, near, far); }
      float coc(float z){ return z > far * 0.995 ? bgCoc : clamp(abs(z - focus) / z * aperture, 0., maxR); }
      void main(){
        float zc = vz(vUv), cc = coc(zc);
        vec3 acc = texture2D(tC, vUv).rgb; float ws = 1.;
        for (int i = 1; i < 64; i++) {
          float fi = float(i), r = sqrt(fi / 64.) * maxR, a = fi * 2.39996323;
          vec2 uv = vUv + vec2(cos(a), sin(a)) * r / res;
          float zs = vz(uv), cs = coc(zs);
          float eff = zs > zc + 0.05 ? min(cs, cc) : cs;
          float w = smoothstep(r - 1.5, r + 0.5, eff);
          acc += texture2D(tC, uv).rgb * w; ws += w;
        }
        gl_FragColor = vec4(acc / ws, 1.);
        #include <tonemapping_fragment>
        #include <encodings_fragment>
      }` }));
  const qs = new THREE.Scene(); qs.add(q); const qc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  out.dofU = U;
  out.render = (sc, cam) => {
    U.near.value = cam.near; U.far.value = cam.far;
    R.setRenderTarget(rtC); R.render(sc, cam);
    const bgc = sc.background; sc.overrideMaterial = depthOnly; sc.background = null;
    R.setRenderTarget(rtD); R.render(sc, cam);
    sc.overrideMaterial = null; sc.background = bgc;
    R.setRenderTarget(null); R.render(qs, qc);
  };
  return out;
}
function canvasTex(w, h, draw) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d');
  const t = new THREE.CanvasTexture(c); t.encoding = THREE.sRGBEncoding; t.anisotropy = 8;
  const redraw = (...a) => { draw(g, w, h, ...a); t.needsUpdate = true; };
  redraw(); return { c, g, t, redraw };
}
function noiseCanvas(w, h, amt, seed = 3) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d');
  const d = g.createImageData(w, h), r = mulberry(seed);
  for (let i = 0; i < d.data.length; i += 4) { const v = 128 + (r() - 0.5) * 255 * amt; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; }
  g.putImageData(d, 0, 0); return c;
}
function roundedRect(w, h, r) {
  const s = new THREE.Shape(), x = -w / 2, y = -h / 2;
  s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.quadraticCurveTo(x + w, y, x + w, y + r); s.lineTo(x + w, y + h - r);
  s.quadraticCurveTo(x + w, y + h, x + w - r, y + h); s.lineTo(x + r, y + h); s.quadraticCurveTo(x, y + h, x, y + h - r);
  s.lineTo(x, y + r); s.quadraticCurveTo(x, y, x + r, y); return s;
}
