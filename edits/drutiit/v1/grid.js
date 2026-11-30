// ACT 1 the Druti grid (beats 06-08): the scribble becomes the system, the reveal, the promise.

function gridBg(parent = S, glow = true) {
  const g = el('div', { position: 'absolute', inset: '0', background: BG,
    backgroundImage: 'linear-gradient(rgba(0,123,255,.085) 2px, transparent 2px), linear-gradient(90deg, rgba(0,123,255,.085) 2px, transparent 2px)',
    backgroundSize: '120px 120px', backgroundPosition: '-1px -1px' }, parent);
  if (glow) el('div', { position: 'absolute', inset: '0', background: 'radial-gradient(55% 65% at 50% 46%, rgba(0,191,255,.13), rgba(0,123,255,.04) 45%, transparent 75%)' }, parent);
  return g;
}
function stopwatch(parent, text, css = {}) {
  const w = el('div', Object.assign({ position: 'absolute', right: '64px', top: '58px', display: 'flex', alignItems: 'center', gap: '16px', background: '#fff', border: `2px solid ${LINE}`,
    borderRadius: '9999px', padding: '14px 32px 14px 18px', boxShadow: '0 16px 40px rgba(15,23,42,.14)', font: '800 40px Inter', fontVariantNumeric: 'tabular-nums', color: INK, zIndex: 5 }, css), parent);
  const ring = el('div', { width: '44px', height: '44px', borderRadius: '50%', border: `6px solid ${LINE}`, borderTopColor: BLUE, borderRightColor: BLUE, boxSizing: 'border-box' }, w);
  const tx = el('span', {}, w, text);
  return { w, ring, tx };
}
// resample a list of polylines into one N-point path (pen lifts joined)
function resample(strokes, N) {
  const pts = strokes.flat(), cum = [0];
  for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  const L = cum[cum.length - 1], out = []; let j = 1;
  for (let k = 0; k < N; k++) { const d = L * k / (N - 1); while (j < cum.length - 1 && cum[j] < d) j++; const u = (d - cum[j - 1]) / (cum[j] - cum[j - 1] || 1);
    out.push([lerp(pts[j - 1][0], pts[j][0], u), lerp(pts[j - 1][1], pts[j][1], u)]); }
  return out;
}
const pathD = pts => 'M' + pts.map(p => p[0].toFixed(1) + ' ' + p[1].toFixed(1)).join('L');
const SVGNS = 'http://www.w3.org/2000/svg';
function svgLayer(parent = S, css = {}) {
  const sv = document.createElementNS(SVGNS, 'svg'); sv.setAttribute('width', W); sv.setAttribute('height', H); sv.setAttribute('viewBox', `0 0 ${W} ${H}`);
  Object.assign(sv.style, { position: 'absolute', left: '0', top: '0', overflow: 'visible' }, css); parent.appendChild(sv);
  sv.innerHTML = `<defs><linearGradient id="gb" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="#007BFF"/><stop offset="1" stop-color="#00BFFF"/></linearGradient>
    <linearGradient id="gbu" gradientUnits="userSpaceOnUse" x1="300" x2="1620" y1="0" y2="0"><stop offset="0" stop-color="#007BFF"/><stop offset="1" stop-color="#00BFFF"/></linearGradient>
    <filter id="lift" filterUnits="userSpaceOnUse" x="0" y="0" width="1920" height="1080"><feDropShadow dx="0" dy="14" stdDeviation="10" flood-color="#0F172A" flood-opacity=".22"/></filter></defs>`;
  return sv;
}
const ROWS = ['Patient', 'Diagnosis', 'Medicines', 'Dose', 'Advice', 'Signature'];

// UI of the MediCare prescription screen, drawn into a canvas (used on the laptop screen)
function drawRxScreen(g, w, h, sweep = -1) {
  g.fillStyle = BG; g.fillRect(0, 0, w, h);
  g.strokeStyle = 'rgba(0,123,255,.07)'; g.lineWidth = 2; for (let x = 0; x < w; x += 80) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); } for (let y = 0; y < h; y += 80) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); }
  g.fillStyle = '#fff'; g.fillRect(0, 0, w, 92); g.fillStyle = LINE; g.fillRect(0, 92, w, 2);
  g.fillStyle = INK; g.font = '800 40px Inter'; g.fillText('MediCare', 48, 60);
  g.fillStyle = MUTED; g.font = '600 24px Inter'; g.fillText('by Druti IT', 252, 60);
  g.fillStyle = '#EFF6FF'; g.beginPath(); g.roundRect(w - 380, 24, 220, 46, 23); g.fill(); g.fillStyle = BLUE; g.font = '700 22px Inter'; g.fillText('New prescription', w - 360, 55);
  g.fillStyle = '#CBD5E1'; g.beginPath(); g.arc(w - 90, 47, 24, 0, 7); g.fill();
  // the card
  const cx = 300, cy = 150, cw = w - 600, ch = h - 210;
  g.save(); g.shadowColor = 'rgba(15,23,42,.12)'; g.shadowBlur = 40; g.shadowOffsetY = 16; g.fillStyle = '#fff'; g.beginPath(); g.roundRect(cx, cy, cw, ch, 26); g.fill(); g.restore();
  g.strokeStyle = LINE; g.lineWidth = 2; g.beginPath(); g.roundRect(cx, cy, cw, ch, 26); g.stroke();
  ROWS.forEach((l, i) => {
    const y = cy + 90 + i * ((ch - 140) / 5);
    g.fillStyle = MUTED; g.font = '600 22px Inter'; g.fillText(l.toUpperCase(), cx + 60, y + 8);
    const gr = g.createLinearGradient(cx + 300, 0, cx + cw - 60, 0); gr.addColorStop(0, BLUE); gr.addColorStop(1, CYAN);
    g.fillStyle = gr; g.globalAlpha = 1 - i * 0.07; g.beginPath(); g.roundRect(cx + 300, y - 4, cw - 360, 10, 5); g.fill(); g.globalAlpha = 1;
  });
  if (sweep > -0.5 && sweep < 1.5) {
    const x = lerp(-0.4, 1.4, sweep) * w, gr = g.createLinearGradient(x - 260, 0, x + 260, 0);
    gr.addColorStop(0, 'rgba(255,255,255,0)'); gr.addColorStop(0.5, 'rgba(255,255,255,.42)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
    g.save(); g.globalCompositeOperation = 'lighter'; g.fillStyle = gr; g.transform(1, 0, -0.35, 1, 0, 0); g.fillRect(x - 400, 0, 800 + h, h); g.restore();
  }
}
// 3D laptop on the grid floor
function laptopSet(st) {
  const sc = new THREE.Scene(); sc.environment = st.envMap; sc.background = new THREE.Color(BG); sc.fog = new THREE.Fog(0xf8fafc, 18, 40);
  sc.add(new THREE.HemisphereLight(0xffffff, 0xe6edf5, 0.95));
  const key = new THREE.DirectionalLight(0xffffff, 0.35); key.position.set(-4, 12, 5); key.castShadow = true; key.shadow.mapSize.set(2048, 2048);
  Object.assign(key.shadow.camera, { left: -10, right: 10, top: 10, bottom: -10, near: 1, far: 40 }); key.shadow.radius = 18; key.shadow.blurSamples = 24; sc.add(key);
  const grid = canvasTex(1024, 1024, (g, w, h) => { g.fillStyle = '#f8fafc'; g.fillRect(0, 0, w, h); g.strokeStyle = 'rgba(0,123,255,.16)'; g.lineWidth = 3;
    for (let k = 0; k <= 4; k++) { g.beginPath(); g.moveTo(k * 256, 0); g.lineTo(k * 256, h); g.stroke(); g.beginPath(); g.moveTo(0, k * 256); g.lineTo(w, k * 256); g.stroke(); } });
  grid.t.wrapS = grid.t.wrapT = THREE.RepeatWrapping; grid.t.repeat.set(60 / 3.2, 60 / 3.2);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), new THREE.MeshStandardMaterial({ map: grid.t, roughness: 0.9 })); floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; sc.add(floor);
  const alu = new THREE.MeshStandardMaterial({ color: 0xe8ebef, metalness: 0.2, roughness: 0.4 });
  const deck = canvasTex(1200, 840, (g, w, h) => { g.fillStyle = '#e2e6eb'; g.fillRect(0, 0, w, h);
    g.fillStyle = '#64748b'; for (let r = 0; r < 6; r++) for (let c = 0; c < 14; c++) { g.beginPath(); g.roundRect(150 + c * 65, 90 + r * 62, 56, 54, 8); g.fill(); }
    g.fillStyle = '#d5dae0'; g.beginPath(); g.roundRect(410, 500, 380, 250, 16); g.fill(); });
  deck.t.repeat.set(1 / 6, 1 / 4.2); deck.t.offset.set(0.5, 0.5);
  const lap = new THREE.Group(); sc.add(lap);
  const baseG = new THREE.ExtrudeGeometry(roundedRect(6, 4.2, 0.28), { depth: 0.16, bevelEnabled: true, bevelThickness: 0.04, bevelSize: 0.04, bevelSegments: 4 }); baseG.rotateX(-Math.PI / 2);
  const base = new THREE.Mesh(baseG, [new THREE.MeshStandardMaterial({ map: deck.t, metalness: 0.6, roughness: 0.35 }), alu]); base.position.y = 0.04; base.castShadow = base.receiveShadow = true; lap.add(base);
  const hinge = new THREE.Group(); hinge.position.set(0, 0.22, -2.06); lap.add(hinge);
  const lid = new THREE.Mesh(new THREE.ExtrudeGeometry(roundedRect(6, 3.95, 0.28), { depth: 0.1, bevelEnabled: true, bevelThickness: 0.03, bevelSize: 0.03, bevelSegments: 3 }), alu);
  lid.position.set(0, 1.975, -0.12); lid.castShadow = true; hinge.add(lid);
  const bezel = new THREE.Mesh(new THREE.PlaneGeometry(5.86, 3.82), new THREE.MeshBasicMaterial({ color: 0x0b1120 })); bezel.position.set(0, 1.975, 0.012); hinge.add(bezel);
  const scr = canvasTex(1600, 1000, (g, w, h, sweep = -1) => drawRxScreen(g, w, h, sweep));
  const screen = new THREE.Mesh(new THREE.PlaneGeometry(5.56, 3.475), new THREE.MeshBasicMaterial({ map: scr.t, toneMapped: false })); screen.position.set(0, 2.02, 0.016); hinge.add(screen);
  hinge.rotation.x = -0.2;
  return { sc, lap, hinge, screen, scr };
}

Object.assign(SCENES, {
  // ------------------------------------------------------------------ 06 · 9.00-11.00  HERO: the scribble becomes the system (T7 morph)
  morph() {
    gridBg();
    const world = el('div', { position: 'absolute', inset: '-60px', transformOrigin: '50% 50%' });
    const paper = el('canvas', { position: 'absolute', inset: '0', width: W + 'px', height: H + 'px' }, world); paper.width = W; paper.height = H; paper.style.left = '60px'; paper.style.top = '60px'; paper.style.transform = 'scale(1.12)';
    const pg = paper.getContext('2d'); pg.fillStyle = '#fbfaf6'; pg.fillRect(0, 0, W, H); pg.globalAlpha = 0.09; pg.drawImage(noiseCanvas(480, 270, 0.55, 8), 0, 0, W, H); pg.globalAlpha = 1;
    const card = el('div', { left: '560px', top: '210px', width: '920px', height: '790px', opacity: 0 }, world, null, 'card');
    const labels = ROWS.map((l, i) => el('div', { position: 'absolute', left: '620px', top: (292 + i * 118) + 'px', opacity: 0 }, world, l, 'label'));
    const sv = svgLayer(world, { left: '60px', top: '60px' });
    const N = 240, src = resample(scrawlLine(mulberry(77), 520, 1400, 640, 210), N);
    const dst = src.map((_, k) => [lerp(330, 1590, k / (N - 1)), 540]);
    const ink = document.createElementNS(SVGNS, 'path'), blue = document.createElementNS(SVGNS, 'path');
    for (const [p, c] of [[ink, INK], [blue, 'url(#gbu)']]) { p.setAttribute('fill', 'none'); p.setAttribute('stroke', c); p.setAttribute('stroke-width', '16'); p.setAttribute('stroke-linecap', 'round'); p.setAttribute('stroke-linejoin', 'round'); sv.appendChild(p); }
    blue.setAttribute('filter', 'url(#lift)'); ink.setAttribute('filter', 'url(#lift)');
    const rows = ROWS.map(() => { const r = document.createElementNS(SVGNS, 'rect'); r.setAttribute('height', '12'); r.setAttribute('rx', '6'); r.setAttribute('fill', 'url(#gb)'); sv.appendChild(r); return r; });
    return t => {
      world.style.transform = `rotate(${lerp(-4, 0, eio(t / 1.6))}deg)`;
      const R = lerp(0, 1500, eo((t - 0.1) / 0.85));                                   // the paper dissolves into the grid from the centre
      const m = `radial-gradient(circle at 50% 52%, transparent ${R}px, black ${R + 260}px)`; paper.style.maskImage = m; paper.style.webkitMaskImage = m;
      const u = eio((t - 0.18) / 0.62), c = clamp((t - 0.05) / 0.4);
      const lift = Math.sin(clamp(t / 0.5) * Math.PI / 2) * 14;
      let pts = src.map((p, k) => [lerp(p[0], dst[k][0], u), lerp(p[1], dst[k][1], u) - lift * (1 - u)]);
      // after it is straight, the line travels into row 1 of the card
      const v = eo5((t - 0.8) / 0.3);
      pts = pts.map(([x, y]) => [lerp(x, lerp(860, 1350, (x - 330) / 1260), v), lerp(y, 240, v)]);
      const d = pathD(pts); ink.setAttribute('d', d); blue.setAttribute('d', d);
      ink.style.opacity = 1 - c; blue.style.opacity = c; ink.style.display = blue.style.display = t > 1.05 ? 'none' : 'block';
      rows.forEach((r, i) => {
        const tr = 0.92 + i * 0.18, s = eo5((t - tr) / 0.22), y0 = 228 + i * 118;
        r.style.display = t > tr || (i === 0 && t > 1.05) ? 'block' : 'none';
        r.setAttribute('x', 860); r.setAttribute('transform', 'translate(0,0)'); r.setAttribute('y', lerp(i ? y0 - 118 : y0, y0, i ? s : 1)); r.setAttribute('width', 490 * (i ? lerp(0.7, 1, s) : 1)); r.style.opacity = (i ? s : 1) * (1 - i * 0.07);
        labels[i].style.opacity = eo((t - tr - 0.05) / 0.25); labels[i].style.transform = `translateX(${-16 * (1 - eo((t - tr) / 0.3))}px)`;
      });
      card.style.opacity = eo((t - 0.95) / 0.5); card.style.transform = `scale(${lerp(0.97, 1, eo((t - 0.95) / 0.6))})`;
    };
  },

  // ------------------------------------------------------------------ 07 · 11.00-12.80  REVEAL "Meet MediCare, by Druti IT."
  reveal() {
    const st = makeStudio({ dof: { focus: 9, aperture: 6, maxR: 16, bgCoc: 4 }, env: 'cool', exposure: 1, tone: false });
    const L = laptopSet(st), cam = new THREE.PerspectiveCamera(30, W / H, 0.1, 100);
    const pill = el('div', { left: '50%', top: '66px', color: BLUE, opacity: 0 }, S, 'MediCare Telehealth &amp; EHR', 'pillw'); pill.dataset.base = 'translateX(-50%)';
    const by = el('div', { position: 'absolute', left: '0', width: W + 'px', bottom: '58px', display: 'flex', justifyContent: 'center', alignItems: 'center', gap: '18px', font: '800 46px Inter', letterSpacing: '-.02em', opacity: 0 });
    el('img', { width: '66px', height: '66px', borderRadius: '50%', boxShadow: '0 8px 20px rgba(15,23,42,.25)' }, by).src = 'logo.png';
    el('span', {}, by, 'by <span class="kwg">Druti IT</span>');
    const look = new THREE.Vector3();
    return t => {
      L.scr.redraw(eo(t / 0.32));
      const u = eo5((t - 0.12) / 0.8);                                 // pull-back 100 -> 62%
      look.set(0, lerp(2.2, 1.75, u), lerp(-2.45, -1.2, u));
      cam.position.set(lerp(0, 1.0, u), lerp(3.47, 4.7, u), lerp(3.82, 10.8, u)); cam.lookAt(look);
      st.dofU.focus.value = cam.position.distanceTo(look); st.render(L.sc, cam);
      pop(pill, t, 0.5); by.style.opacity = eo((t - 0.85) / 0.3); by.style.transform = `translateY(${20 * (1 - eo((t - 0.85) / 0.3))}px)`;
    };
  },

  // ------------------------------------------------------------------ 08 · 12.80-15.00  "Under a minute. Watch the clock."
  promise() {
    const st = makeStudio({ dof: { focus: 11, aperture: 6, maxR: 16, bgCoc: 4 }, env: 'cool', exposure: 1, tone: false });
    const L = laptopSet(st), cam = new THREE.PerspectiveCamera(30, W / H, 0.1, 100);
    const cap = el('div', { position: 'absolute', left: '1010px', top: '330px', font: '800 104px/1.06 Inter', letterSpacing: '-.035em', color: INK });
    const l1 = el('div', {}, cap), l2 = el('div', {}, cap);
    const c1 = words(l1, [['One', 0.1], ['prescription.', 0.28]]), c2 = words(l2, [['<span class="kwg">Under</span>', 0.5], ['<span class="kwg">a</span>', 0.64], ['<span class="kwg">minute.</span>', 0.74]]);
    const sw = stopwatch(S, '00:00'), look = new THREE.Vector3(), scrP = new THREE.Vector3();
    return t => {
      L.scr.redraw(-1);
      const dive = Math.pow(clamp((t - 1.7) / 0.3), 4);                // ease-in into the screen at the end
      L.lap.position.x = -2.7;
      scrP.set(-2.7, 2.2, -2.45);
      look.set(lerp(0.4, scrP.x, dive), lerp(1.6, scrP.y, dive), lerp(-1.0, scrP.z, dive));
      cam.position.set(lerp(0.4, scrP.x, dive), lerp(5.0, 2.6, dive), lerp(12.8, -0.5, dive)); cam.lookAt(look);
      st.dofU.focus.value = cam.position.distanceTo(look); st.render(L.sc, cam);
      c1(t); c2(t); cap.style.opacity = 1 - clamp((t - 1.7) / 0.15);
      const p = (t - 1.0) / 0.3; sw.w.style.opacity = clamp(p * 3); sw.w.style.transform = `translateY(${-40 * (1 - eo(p))}px) scale(${1 + 0.06 * Math.max(0, Math.sin(clamp((t - 1.2) / 0.3) * Math.PI))})`;
    };
  },
});
