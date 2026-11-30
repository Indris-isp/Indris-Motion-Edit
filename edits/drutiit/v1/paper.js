// ACT 1 paper world (beats 01-05): ink on paper on a real desk, lit 3D sets with depth of field (kit makeStudio).
// The scrawl is a seeded trochoid "cursive" so it looks like handwriting and stays illegible.

// strokes for one handwritten line: an array of polylines (pen lifts between words)
function scrawlLine(r, x0, x1, y, s) {
  const strokes = []; let x = x0;
  while (x < x1 - s) {
    const letters = 2 + Math.floor(r() * 5), pts = [];
    for (let k = 0; k < letters && x < x1; k++) {
      const a = s * (0.42 + 0.3 * r()), hg = s * (r() < 0.22 ? 1.25 : 0.45 + 0.35 * r()), d = a * (0.28 + 0.25 * r());
      for (let i = 0; i <= 14; i++) {
        const f = i / 14 * Math.PI * 2, yy = y - hg * (1 - Math.cos(f)) / 2 + (r() - 0.5) * s * 0.04;
        pts.push([x + a * f / (Math.PI * 2) - d * Math.sin(f) + (y - yy) * 0.28, yy]);
      }
      x += a;
    }
    strokes.push(pts); x += s * (0.5 + 0.5 * r());
  }
  return strokes;
}
function strokesLen(strokes) { let L = 0; for (const p of strokes) for (let i = 1; i < p.length; i++) L += Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]); return L; }
// draws the strokes up to `prog` (0..1) of their total length; returns the pen tip [x, y]
function drawStrokes(g, strokes, prog = 1, width = 5, color = '#1c2440') {
  const L = strokesLen(strokes) * prog; let acc = 0, tip = strokes[0][0];
  g.strokeStyle = color; g.lineWidth = width; g.lineCap = 'round'; g.lineJoin = 'round';
  for (const p of strokes) {
    g.beginPath(); g.moveTo(...p[0]);
    for (let i = 1; i < p.length; i++) {
      const sl = Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]);
      if (acc + sl > L) { const u = (L - acc) / sl; tip = [lerp(p[i - 1][0], p[i][0], u), lerp(p[i - 1][1], p[i][1], u)]; g.lineTo(...tip); g.stroke(); return tip; }
      acc += sl; g.lineTo(...p[i]); tip = p[i];
    }
    g.stroke();
  }
  return tip;
}

// a handwritten prescription pad sheet (canvas 1200 x 1650): printed letterhead + scrawled Rx
const PADW = 1200, PADH = 1650;
function padStrokes(seed) {
  const r = mulberry(seed), st = [];
  [[250, 1040, 560, 54], [250, 960, 700, 50], [250, 1080, 840, 50], [250, 900, 980, 50], [180, 760, 1130, 46]].forEach(([a, b, y, s]) => st.push(...scrawlLine(r, a, b + r() * 60, y, s)));
  st.push(...scrawlLine(r, 800, 1080, 1440, 62));                  // signature
  return st;
}
function drawPad(g, w, h, strokes, prog = 1, grain = null) {
  g.fillStyle = '#fbfaf6'; g.fillRect(0, 0, w, h);
  if (grain) { g.globalAlpha = 0.07; g.drawImage(grain, 0, 0, w, h); g.globalAlpha = 1; }
  // printed letterhead (slate ink, the clinic's own pad)
  g.fillStyle = '#334155'; g.font = '700 42px Inter'; g.fillText('CITY CARE CLINIC', 90, 120);
  g.fillStyle = '#64748B'; g.font = '500 26px Inter'; g.fillText('General Physician  ·  Chamber: 4th floor, Road 7, Dhanmondi', 90, 166);
  g.fillText('Patient ____________________   Age ____   Date ________', 90, 268);
  g.fillStyle = '#94A3B8'; g.fillRect(90, 200, w - 180, 3);
  g.fillStyle = '#334155'; g.font = 'italic 600 120px "Playfair Display"'; g.fillText('Rx', 90, 430);
  g.fillStyle = '#94A3B8'; g.fillRect(90, h - 130, w - 180, 2);
  g.fillStyle = '#64748B'; g.font = '500 24px Inter'; g.fillText('Signature', w - 330, h - 90);
  return drawStrokes(g, strokes, prog, 7.5);
}

// common desk set: light oak top, soft key light from the window side
function deskSet(st, { tone = '#c9ad8a' } = {}) {
  const sc = new THREE.Scene(); sc.environment = st.envMap;
  const wood = canvasTex(2048, 2048, (g, w, h) => {
    g.fillStyle = tone; g.fillRect(0, 0, w, h); const r = mulberry(5);
    for (let i = 0; i < 260; i++) { const y = r() * h, a = 0.03 + r() * 0.06; g.strokeStyle = r() < 0.5 ? `rgba(90,60,30,${a})` : `rgba(255,240,220,${a})`; g.lineWidth = 1 + r() * 5;
      g.beginPath(); g.moveTo(0, y); for (let x = 0; x <= w; x += 64) g.lineTo(x, y + Math.sin(x / 300 + i) * 10 * r()); g.stroke(); }
    g.globalAlpha = 0.08; g.drawImage(noiseCanvas(512, 512, 1, 11), 0, 0, w, h); g.globalAlpha = 1;
  });
  wood.t.wrapS = wood.t.wrapT = THREE.RepeatWrapping; wood.t.repeat.set(2, 2);
  const desk = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), new THREE.MeshStandardMaterial({ map: wood.t, roughness: 0.62, metalness: 0 }));
  desk.rotation.x = -Math.PI / 2; desk.receiveShadow = true; sc.add(desk);
  sc.add(new THREE.HemisphereLight(0xfff6ea, 0x8a7358, 0.45));
  const key = new THREE.DirectionalLight(0xfff3e4, 1.1); key.position.set(-7, 13, -4); key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048); Object.assign(key.shadow.camera, { left: -14, right: 14, top: 14, bottom: -14, near: 1, far: 50 });
  key.shadow.radius = 12; key.shadow.blurSamples = 20; key.shadow.bias = -0.0005; sc.add(key);
  return sc;
}
// a sheet of paper as a gently curled plane
function sheetMesh(tex, PW, PH, curl = 0.25, seed = 1) {
  const g = new THREE.PlaneGeometry(PW, PH, 30, 40); g.rotateX(-Math.PI / 2);
  const p = g.attributes.position, r = mulberry(seed), cx = r() - 0.5;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i) / PW, z = p.getZ(i) / PH; p.setY(i, curl * (Math.pow(x + cx * 0.3, 2) * 0.6 + Math.pow(Math.max(0, z + x - 0.7), 2) * 1.6)); }
  g.computeVertexNormals();
  const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ map: tex, roughness: 0.9, side: THREE.DoubleSide }));
  m.castShadow = m.receiveShadow = true; return m;
}
function fountainPen() {
  const pen = new THREE.Group(), ink = new THREE.MeshPhysicalMaterial({ color: 0x0f172a, roughness: 0.22, clearcoat: 1, clearcoatRoughness: 0.12 });
  const steel = new THREE.MeshStandardMaterial({ color: 0xd6dbe1, metalness: 1, roughness: 0.22 });
  const add = (geo, m, x) => { const o = new THREE.Mesh(geo, m); o.rotation.z = -Math.PI / 2; o.position.x = x; o.castShadow = true; pen.add(o); return o; };
  add(new THREE.ConeGeometry(0.07, 0.42, 32), steel, 0.21).rotation.z = Math.PI / 2;     // nib (tip at x = 0)
  add(new THREE.CylinderGeometry(0.11, 0.075, 0.5, 40), ink, 0.66);                         // grip
  add(new THREE.CylinderGeometry(0.13, 0.13, 0.08, 40), steel, 0.94);                        // ring
  add(new THREE.CylinderGeometry(0.135, 0.12, 3.1, 40), ink, 2.52);                          // barrel
  const clip = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.03, 0.06), steel); clip.position.set(3.4, 0.15, 0); clip.castShadow = true; pen.add(clip);
  return pen;
}

Object.assign(SCENES, {
  // ------------------------------------------------------------------ 01 · 0.00-1.50  "Can you read this?"
  hook_pen() {
    const st = makeStudio({ dof: { focus: 4, aperture: 55, maxR: 30, bgCoc: 18 }, exposure: 0.8 });
    const sc = deskSet(st);
    const grain = noiseCanvas(300, 412, 0.5, 4), strokes = padStrokes(7);
    const PW = 4.4, PH = PW * PADH / PADW;
    let tip = [0, 0];
    const pad = canvasTex(PADW, PADH, (g, w, h, prog = 0.6) => { tip = drawPad(g, w, h, strokes, prog, grain); });
    const sheet = sheetMesh(pad.t, PW, PH, 0.12, 3); sheet.position.y = 0.09; sheet.castShadow = false; sc.add(sheet);
    const block = new THREE.Mesh(new THREE.BoxGeometry(PW, 0.06, PH), new THREE.MeshStandardMaterial({ color: 0xf1eee6, roughness: 0.95 }));
    block.position.y = 0.03; block.castShadow = block.receiveShadow = true; sc.add(block);
    const padG = new THREE.Group(); padG.add(sheet, block); padG.rotation.y = 0.06; sc.add(padG);
    const pen = fountainPen(); sc.add(pen);
    const cam = new THREE.PerspectiveCamera(32, W / H, 0.6, 60);   // near 0.6: the 4x-MSAA target has a 16-bit depth buffer
    // caption
    const cap = el('div', { position: 'absolute', left: '118px', top: '842px', font: '800 92px/1.05 Inter, sans-serif', letterSpacing: '-.03em', color: INK,
      textShadow: '0 2px 24px rgba(251,250,246,.75)' });
    const cw = words(cap, [['Can', 0.10], ['you', 0.30], ['<span class="kwp">read</span>', 0.50], ['this?', 0.78]]);
    const v = new THREE.Vector3();
    return t => {
      pad.redraw(lerp(0.64, 0.86, clamp(t / 1.5)));
      // pen tip on the page (canvas -> world), pen leaning back to the right
      v.set((tip[0] / PADW - 0.5) * PW, 0.085, (tip[1] / PADH - 0.5) * PH).applyAxisAngle(new THREE.Vector3(0, 1, 0), padG.rotation.y);
      pen.position.copy(v); pen.rotation.set(0.3, -0.55, 0.62);
      // camera: macro on the nib, then a fast pull-back to the whole pad (ease-out-quint)
      const u = eo5((t - 0.3) / 0.85);
      const look = new THREE.Vector3(lerp(v.x, -1.05, u), 0, lerp(v.z, -0.1, u));
      cam.position.set(look.x + lerp(1.1, 0.8, u), lerp(1.9, 10.6, u), look.z + lerp(2.0, 4.4, u));
      cam.lookAt(look);
      if (st.dofU) { st.dofU.focus.value = cam.position.distanceTo(look); st.dofU.aperture.value = lerp(70, 0.3, u); }
      st.render(sc, cam);
      cw(t);
    };
  },

  // ------------------------------------------------------------------ 02 · 1.50-3.00  "Neither can your pharmacist."
  pharm() {
    const st = makeStudio({ dof: { focus: 3.2, aperture: 34, maxR: 34, bgCoc: 20 }, env: 'cool', exposure: 0.66 });
    const sc = new THREE.Scene(); sc.environment = st.envMap; sc.background = new THREE.Color(0xe9edf2);
    sc.add(new THREE.HemisphereLight(0xffffff, 0xb9c2cc, 0.55));
    const key = new THREE.DirectionalLight(0xffffff, 0.9); key.position.set(-3, 8, 6); key.castShadow = true; key.shadow.mapSize.set(2048, 2048);
    Object.assign(key.shadow.camera, { left: -10, right: 10, top: 10, bottom: -10, near: 1, far: 40 }); key.shadow.radius = 10; sc.add(key);
    // back shelves with medicine boxes (soft, far)
    const wall = new THREE.Mesh(new THREE.PlaneGeometry(40, 20), new THREE.MeshStandardMaterial({ color: 0xf1f4f8, roughness: 0.9 })); wall.position.set(0, 4, -9); sc.add(wall);
    const r = mulberry(12), boxCols = ['#ffffff', '#e2e8f0', '#dbeafe', '#cbd5e1', '#f8fafc', '#bfdbfe'], stripes = ['#007BFF', '#0F172A', '#475569', '#00BFFF', '#94A3B8'];
    const labels = stripes.map((s, i) => canvasTex(256, 256, (g, w, h) => { g.fillStyle = boxCols[i % boxCols.length]; g.fillRect(0, 0, w, h); g.fillStyle = s; g.fillRect(0, h * 0.18, w, h * 0.16);
      g.fillStyle = 'rgba(15,23,42,.35)'; for (let k = 0; k < 3; k++) g.fillRect(24, h * 0.5 + k * 30, w * (0.4 + 0.4 * r()), 12); }).t);
    for (let row = 0; row < 4; row++) {
      const y = -0.6 + row * 2.3;
      const board = new THREE.Mesh(new THREE.BoxGeometry(30, 0.12, 1.6), new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.5 })); board.position.set(0, y, -8.2); board.receiveShadow = true; sc.add(board);
      for (let x = -14; x < 14;) {
        const bw = 0.6 + r() * 0.9, bh = 0.9 + r() * 1.0;
        const b = new THREE.Mesh(new THREE.BoxGeometry(bw, bh, 0.9), new THREE.MeshStandardMaterial({ map: labels[Math.floor(r() * labels.length)], roughness: 0.6 }));
        b.position.set(x + bw / 2, y + 0.06 + bh / 2, -8.2 + (r() - 0.5) * 0.3); b.castShadow = true; sc.add(b); x += bw + 0.06;
      }
    }
    // counter edge in the foreground (glossy white)
    const counter = new THREE.Mesh(new THREE.BoxGeometry(20, 0.5, 3), new THREE.MeshPhysicalMaterial({ color: 0xf8fafc, roughness: 0.25, clearcoat: 0.6 }));
    counter.position.set(0, -2.6, 0.8); counter.receiveShadow = true; sc.add(counter);
    // the prescription held up, sharp
    const pad = canvasTex(PADW, PADH, (g, w, h) => drawPad(g, w, h, padStrokes(7), 0.86, noiseCanvas(300, 412, 0.5, 4)));
    const slip = sheetMesh(pad.t, 2.2, 2.2 * PADH / PADW, 0.18, 5); slip.rotation.x = Math.PI / 2 - 0.08;
    const slipG = new THREE.Group(); slipG.add(slip); slipG.position.set(1.5, 0.15, 0.2); slipG.rotation.set(0.05, -0.32, -0.08); sc.add(slipG);
    const cam = new THREE.PerspectiveCamera(34, W / H, 0.1, 100); cam.position.set(0, 0.4, 4.6);
    const cap = el('div', { position: 'absolute', left: '118px', top: '760px', font: '800 92px/1.08 Inter, sans-serif', letterSpacing: '-.03em', color: INK });
    const l1 = el('div', {}, cap), l2 = el('div', {}, cap);
    const c1 = words(l1, [['Neither', 0.05], ['can', 0.3], ['your', 0.5]]), c2 = words(l2, [['<span class="kwp">pharmacist.</span>', 0.8]]);
    const q = el('div', { position: 'absolute', font: '800 44px Inter', color: BLUE, background: '#fff', border: `2px solid ${LINE}`, borderRadius: '9999px', width: '74px', height: '74px',
      display: 'grid', placeItems: 'center', boxShadow: '0 12px 30px rgba(15,23,42,.18)' }, S, '?');
    const pdose = new THREE.Vector3();
    return t => {
      const k = lerp(1, 1.06, t / 1.5);                                         // slow push-in
      cam.position.set(0, 0.4, 4.6 / k); cam.lookAt(0.5, 0.1, 0);
      st.dofU.focus.value = cam.position.distanceTo(slipG.position);
      st.render(sc, cam);
      c1(t); c2(t);
      slip.localToWorld(pdose.set(0.25, 0.05, -0.33)); pdose.project(cam);
      q.style.left = ((pdose.x + 1) / 2 * W - 37) + 'px'; q.style.top = ((1 - pdose.y) / 2 * H - 37) + 'px'; pop(q, t, 1.0);
    };
  },

  // ------------------------------------------------------------------ 03-04 · 3.00-8.40  three pains land, then the queue keeps growing
  desk() {
    const st = makeStudio({ dof: { focus: 14, aperture: 10, maxR: 18, bgCoc: 8 }, exposure: 0.78 });
    const sc = deskSet(st, { tone: '#c3a582' });
    const grain = noiseCanvas(300, 412, 0.5, 4), PW = 3.2, PH = PW * PADH / PADW;
    const padTex = [3, 7, 9, 13, 17, 21].map(s => canvasTex(PADW, PADH, (g, w, h) => drawPad(g, w, h, padStrokes(s), 1, grain)).t);
    const r = mulberry(31);
    // the pile
    for (let i = 0; i < 9; i++) {
      const m = sheetMesh(padTex[i % padTex.length], PW, PH, 0.14, i + 2);
      m.position.set(-1.6 + (r() - 0.5) * 1.6, 0.02 + i * 0.022, 0.3 + (r() - 0.5) * 1.2); m.rotation.y = (r() - 0.5) * 0.9; sc.add(m);
    }
    // stethoscope: rubber tube + steel chest piece
    const tubeM = new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.45 }), steel = new THREE.MeshStandardMaterial({ color: 0xd6dbe1, metalness: 1, roughness: 0.2 });
    const curve = new THREE.CatmullRomCurve3([[6.5, 0.1, -3.8], [5.2, 0.1, -2.4], [5.8, 0.1, -0.6], [7.4, 0.1, 0.4], [7.9, 0.1, 2.2], [6.6, 0.1, 3.4]].map(p => new THREE.Vector3(...p)));
    const tube = new THREE.Mesh(new THREE.TubeGeometry(curve, 120, 0.1, 16), tubeM); tube.castShadow = true; sc.add(tube);
    const chest = new THREE.Mesh(new THREE.CylinderGeometry(0.62, 0.62, 0.22, 48), steel); chest.position.set(6.5, 0.12, -4.4); chest.castShadow = true; sc.add(chest);
    const pen = fountainPen(); pen.position.set(2.4, 0.14, 2.8); pen.rotation.set(0, 0.5, 0); sc.add(pen);
    // the three pains as capsule pills
    const pill = (text, w) => {
      const tex = canvasTex(1024, 256, (g, cw, ch) => { g.fillStyle = '#ffffff'; g.fillRect(0, 0, cw, ch); g.fillStyle = INK; g.font = '700 92px Inter'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, cw / 2, ch / 2 + 4); });
      tex.t.repeat.set(1 / w, 1 / 1.0); tex.t.offset.set(0.5, 0.5);
      const geo = new THREE.ExtrudeGeometry(roundedRect(w, 1.0, 0.5), { depth: 0.26, bevelEnabled: true, bevelThickness: 0.08, bevelSize: 0.08, bevelSegments: 6, curveSegments: 24 });
      geo.rotateX(-Math.PI / 2);
      const m = new THREE.Mesh(geo, [new THREE.MeshPhysicalMaterial({ map: tex.t, roughness: 0.35, clearcoat: 0.5 }), new THREE.MeshPhysicalMaterial({ color: 0xf8fafc, roughness: 0.35, clearcoat: 0.5 })]);
      m.castShadow = true; m.receiveShadow = true; sc.add(m); return m;
    };
    const P3 = [[pill('Misread doses.', 4.3), 0.25, [-2.0, 0.4, -1.5], 0.10], [pill('Lost slips.', 3.3), 1.25, [1.2, 0.5, 0.6], -0.12], [pill('Notes rewritten. Again.', 6.0), 2.25, [-1.4, 0.62, 2.3], 0.05]];
    // the queue: slips that fly in from every edge
    const fly = Array.from({ length: 14 }, (_, i) => {
      const m = sheetMesh(padTex[i % padTex.length], PW, PH, 0.16, 40 + i); sc.add(m);
      const a = r() * Math.PI * 2;
      return { m, t0: 3.95 + i * 0.1, from: [Math.cos(a) * 16, 3 + r() * 3, Math.sin(a) * 10], to: [(r() - 0.5) * 7, 0.7 + i * 0.03, (r() - 0.5) * 4], ry: (r() - 0.5) * 1.4 };
    });
    const cam = new THREE.PerspectiveCamera(34, W / H, 2.0, 60); cam.up.set(0, 0, -1);
    // counter (UI chrome) + the agitation caption
    const ctr = el('div', { position: 'absolute', right: '72px', top: '64px', display: 'flex', alignItems: 'center', gap: '18px', background: '#fff', border: `2px solid ${LINE}`, borderRadius: '9999px',
      padding: '16px 30px', boxShadow: '0 16px 40px rgba(15,23,42,.18)' });
    el('span', { font: '600 22px Inter', letterSpacing: '.08em', color: MUTED }, ctr, 'PATIENTS WAITING');
    const num = el('span', { font: '800 50px Inter', color: INK, fontVariantNumeric: 'tabular-nums', minWidth: '62px', textAlign: 'right' }, ctr, '12');
    const ag = el('div', { position: 'absolute', left: '96px', bottom: '84px', font: '800 78px/1 Inter', letterSpacing: '-.03em', color: INK, background: 'rgba(255,255,255,.94)',
      padding: '20px 40px 26px', borderRadius: '9999px', boxShadow: '0 18px 50px rgba(15,23,42,.22)' });
    const agw = words(ag, [['the', 4.0], ['queue', 4.15], ['keeps', 4.35], ['<span style="color:#007BFF">growing</span>', 4.55]]);
    return t => {
      for (const [m, t0, p, ry] of P3) {
        const u = (t - (t0 - 0.32)) / 0.32, land = (t - t0) / 0.28;
        m.visible = u > 0; m.position.set(p[0], u < 1 ? lerp(9, p[1], u * u) : p[1], p[2]); m.rotation.set(0, ry, 0);
        const sq = land > 0 && land < 1 ? 1 - 0.08 * Math.sin(land * Math.PI) : 1; m.scale.set(1 / Math.sqrt(sq), sq, 1 / Math.sqrt(sq));
      }
      for (const f of fly) { const u = eo((t - f.t0) / 0.38); f.m.visible = t > f.t0;
        f.m.position.set(lerp(f.from[0], f.to[0], u), lerp(f.from[1], f.to[1], u), lerp(f.from[2], f.to[2], u)); f.m.rotation.set(0.4 * (1 - u), f.ry + 1.5 * (1 - u), 0); }
      // camera: locked overhead with a slow push, then an accelerating push-in (ease-in-quint) into the pile
      const push = Math.pow(clamp((t - 4.0) / 1.4), 5);
      const y = lerp(14.2, 13.6, clamp(t / 4)) - 7.8 * push;
      cam.position.set(lerp(0.2, -1.2, push), y, lerp(0.4, 0.8, push)); cam.lookAt(lerp(0.2, -1.2, push), 0, lerp(0.4, 0.8, push) - 0.001);
      st.dofU.focus.value = y - 0.6;
      st.render(sc, cam);
      num.textContent = String(Math.min(27, 12 + Math.floor(clamp(t / 4) * 8) + Math.floor(clamp((t - 4) / 1.3) * 7)));
      agw(t); ag.style.display = t > 3.9 ? 'block' : 'none';
    };
  },

  // ------------------------------------------------------------------ 05 · 8.40-9.00  breath: one ink stroke, still
  stroke() {
    const st = makeStudio({ dof: { focus: 3.4, aperture: 48, maxR: 30, bgCoc: 14 }, exposure: 0.82 });
    const sc = deskSet(st);
    const grain = noiseCanvas(512, 288, 0.55, 8);
    const tex = canvasTex(2048, 1152, (g, w, h) => {
      g.fillStyle = '#fbfaf6'; g.fillRect(0, 0, w, h); g.globalAlpha = 0.09; g.drawImage(grain, 0, 0, w, h); g.globalAlpha = 1;
      drawStrokes(g, scrawlLine(mulberry(77), 640, 1420, 640, 190), 1, 16);
    });
    const paper = sheetMesh(tex.t, 9, 5.06, 0.1, 2); sc.add(paper);
    const cam = new THREE.PerspectiveCamera(30, W / H, 0.1, 100);
    return t => { cam.position.set(0.3, 2.9, 2.2 - 0.05 * t); cam.lookAt(0, 0, -0.15); st.render(sc, cam); };
  },
});
