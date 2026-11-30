// ACT 2 walkthrough (beats 09-14) and ACT 3 proof + close (15-17): the MediCare UI rebuilt on the Druti grid.
// UI fields and names are a proposal to confirm with the client (no public screens exist).

const fmt = s => '00:' + String(Math.floor(clamp(s, 0, 59))).padStart(2, '0');
function cursorEl(parent = S) {
  const c = el('div', { position: 'absolute', width: '48px', height: '48px', zIndex: 8, filter: 'drop-shadow(0 6px 10px rgba(0,123,255,.35))' }, parent,
    '<svg viewBox="0 0 24 24" width="48" height="48"><path d="M3 2l17 9-7.5 2L9 21z" fill="#007BFF" stroke="#fff" stroke-width="1.6" stroke-linejoin="round"/></svg>');
  const ring = el('div', { position: 'absolute', left: '-26px', top: '-26px', width: '52px', height: '52px', borderRadius: '50%', border: `3px solid ${BLUE}`, opacity: 0 }, c);
  // path: [[t, x, y], ...] eased between keys; clicks: [t, ...] -> ripple
  return (t, path, clicks = []) => {
    let k = 0; while (k < path.length - 1 && t > path[k + 1][0]) k++;
    const a = path[k], b = path[Math.min(k + 1, path.length - 1)], u = b[0] > a[0] ? eio((t - a[0]) / (b[0] - a[0])) : 1;
    c.style.left = lerp(a[1], b[1], u) + 'px'; c.style.top = lerp(a[2], b[2], u) + 'px';
    const ck = clicks.map(x => (t - x) / 0.35).find(x => x > 0 && x < 1);
    ring.style.opacity = ck ? 1 - ck : 0; ring.style.transform = `scale(${ck ? lerp(0.4, 1.6, eo(ck)) : 0.4})`;
  };
}
function hud(n, name, s0, prog = null) {
  const bar = el('div', { position: 'absolute', left: '64px', right: '64px', top: '26px', display: 'grid', gridTemplateColumns: 'repeat(6,1fr)', gap: '10px', zIndex: 6 });
  const segs = [1, 2, 3, 4, 5, 6].map(i => { const s = el('div', { height: '8px', borderRadius: '9999px', background: LINE, overflow: 'hidden' }, bar);
    const f = el('div', { height: '100%', width: i < n ? '100%' : '0%', background: 'linear-gradient(90deg,#007BFF,#00BFFF)' }, s); return f; });
  const pill = el('div', { left: '64px', top: '58px', font: '700 28px Inter', padding: '12px 28px', zIndex: 6 }, S, `STEP <b style="color:${BLUE}">${n}</b> / 6 · ${name}`, 'pillw');
  const sw = stopwatch(S, fmt(s0));
  return (t, dur) => { sw.tx.textContent = fmt(s0 + t); sw.ring.style.transform = `rotate(${(s0 + t) * 360 / 4}deg)`; segs[n - 1].style.width = (100 * clamp(t / dur)) + '%'; };
}
function typed(e, t, t0, text, cps = 12, caret = true) {
  const k = Math.max(0, Math.min(text.length, Math.floor((t - t0) * cps)));
  e.innerHTML = (t < t0 ? '' : text.slice(0, k)) + (caret ? `<span style="color:${BLUE};font-weight:400">|</span>` : '');
}
function slideIn(e, t, t0, dy = 40, d = 0.4) { const u = (t - t0) / d; e.style.opacity = clamp(u * 2); e.style.transform = `translateY(${dy * (1 - eo5(u))}px)`; }
function sigPath(sv, d, w = 9) {
  const p = document.createElementNS(SVGNS, 'path'); p.setAttribute('d', d); p.setAttribute('fill', 'none'); p.setAttribute('stroke', 'url(#gb)'); p.setAttribute('stroke-width', w);
  p.setAttribute('stroke-linecap', 'round'); p.setAttribute('stroke-linejoin', 'round'); sv.appendChild(p); const L = p.getTotalLength(); p.style.strokeDasharray = L;
  return u => { p.style.strokeDashoffset = L * (1 - clamp(u)); };
}
const SIG = 'M10 70c22-56 44-62 38-20s-28 36 8 8 48-42 64-6 28-8 48-14 42 10 120-8';

Object.assign(SCENES, {
  // ------------------------------------------------------------------ 09 · 15.00-20.00  STEP 1 open patient
  s1_patient() {
    gridBg(); const H1 = hud(1, 'Open patient', 0);
    const f = el('div', { position: 'absolute', left: '180px', top: '250px', width: '820px' }, S, null, 'field on'); const ft = el('span', {}, f);
    el('span', { position: 'absolute', right: '26px', top: '20px', color: '#94A3B8' }, f, '⌕');
    const dd = el('div', { left: '180px', top: '360px', width: '820px', padding: '12px 0', font: '500 32px Inter' }, S, null, 'card');
    const res = [['Rahim Uddin', '42 · M', 1], ['Rahima Khatun', '35 · F', 0], ['Rahim Ahmed', '61 · M', 0]].map(([n, a, on]) =>
      el('div', { padding: '20px 30px', display: 'flex', justifyContent: 'space-between', background: on ? '#EFF6FF' : 'transparent', fontWeight: on ? 700 : 500, color: on ? INK : '#94A3B8' }, dd, `<span>${n}</span><span style="font-weight:500;color:#64748B">${a}</span>`));
    const pc = el('div', { left: '1080px', top: '250px', width: '660px', padding: '44px', display: 'grid', gap: '22px' }, S, null, 'card');
    el('div', { font: '800 54px Inter', letterSpacing: '-.02em' }, pc, 'Rahim Uddin');
    el('div', {}, pc, '42 y · Male · Last visit 12 Oct', 'label');
    const vit = el('div', { display: 'flex', gap: '14px' }, pc); el('span', {}, vit, 'BP 128/82', 'chip ink'); el('span', {}, vit, '72 kg', 'chip ink'); el('span', {}, vit, '37.9 °C', 'chip ink');
    el('div', { height: '2px', background: LINE }, pc);
    el('div', {}, pc, 'History', 'label');
    el('div', { font: '500 30px Inter', color: MUTED }, pc, 'Seasonal allergy · 3 visits this year');
    const al = el('span', { justifySelf: 'start' }, pc, '⚠&nbsp; Allergy: Penicillin', 'chip');
    const cur = cursorEl();
    return t => {
      H1(t, 5); typed(ft, t, 0.35, 'Rahim', 10, t < 1.9);
      slideIn(dd, t, 1.0, 20, 0.3); res.forEach((r, i) => slideIn(r, t, 1.05 + i * 0.1, 14, 0.25));
      slideIn(pc, t, 2.0, 40, 0.45); pop(al, t, 3.0);
      cur(t, [[0, 900, 700], [0.3, 640, 290], [1.4, 640, 290], [1.8, 520, 420], [2.6, 520, 420], [4.2, 1500, 760]], [0.3, 1.8]);
    };
  },

  // ------------------------------------------------------------------ 10 · 20.00-25.00  STEP 2 symptoms & diagnosis
  s2_diag() {
    gridBg(); const H2 = hud(2, 'Symptoms &amp; diagnosis', 5);
    const c = el('div', { left: '180px', top: '250px', width: '1560px', height: '520px', padding: '56px 64px' }, S, null, 'card');
    el('div', { position: 'absolute', left: '64px', top: '56px' }, c, 'Complaints', 'label');
    const row = el('div', { position: 'absolute', left: '64px', top: '110px', display: 'flex', gap: '16px', alignItems: 'center' }, c);
    const ch1 = el('span', {}, row, 'Fever · 3 days', 'chip'), ch2 = el('span', {}, row, 'Dry cough', 'chip');
    el('div', { position: 'absolute', left: '64px', top: '330px' }, c, 'Diagnosis', 'label');
    const df = el('div', { position: 'absolute', left: '64px', top: '384px', width: '620px' }, c, null, 'field on'); const dft = el('span', {}, df);
    const sug = el('div', { left: '64px', top: '490px', width: '620px', padding: '10px 0', font: '500 32px Inter' }, c, null, 'card');
    sug.style.position = 'absolute';
    const s1 = el('div', { padding: '18px 28px', background: '#EFF6FF', fontWeight: 700 }, sug, 'Viral fever'); el('div', { padding: '18px 28px', color: '#94A3B8' }, sug, 'Viral pharyngitis');
    const ch3 = el('span', { position: 'absolute', left: '64px', top: '390px' }, c, 'Viral fever', 'chip');
    el('div', { position: 'absolute', right: '64px', top: '56px', width: '520px', font: '500 30px/1.45 Inter', color: MUTED }, c,
      '<div class="label" style="margin-bottom:18px">Just start typing</div>Suggestions come from your own past prescriptions and a standard list.');
    const cur = cursorEl();
    return t => {
      H2(t, 5); pop(ch1, t, 1.0); pop(ch2, t, 2.0);
      typed(dft, t, 2.6, 'vir', 8, t < 3.5); df.style.display = t < 3.5 ? 'block' : 'none';
      slideIn(sug, t, 2.9, 12, 0.25); sug.style.display = t > 2.85 && t < 3.5 ? 'block' : 'none'; pop(ch3, t, 3.5);
      cur(t, [[0, 1500, 800], [0.6, 560, 330], [2.4, 560, 330], [2.7, 420, 600], [3.4, 420, 720], [4.4, 1500, 860]], [3.4]);
    };
  },

  // ------------------------------------------------------------------ 11 · 25.00-32.00  STEP 3 medicines & dose (the core)
  s3_dose() {
    gridBg(); const H3 = hud(3, 'Medicines &amp; dose', 10);
    const L = el('div', { left: '120px', top: '190px', width: '760px', padding: '40px', display: 'grid', gap: '22px' }, S, null, 'card');
    const sf = el('div', {}, L, null, 'field'); const sft = el('span', {}, sf);
    const r1 = el('div', { borderRadius: '16px', padding: '22px 26px', font: '700 34px Inter', background: '#EFF6FF' }, L, 'Paracetamol 500 mg <span class="label" style="font-size:18px">Tablet</span>');
    const r2 = el('div', { padding: '0 26px', font: '500 32px Inter', color: '#94A3B8' }, L, 'Paracetamol 120 mg/5 ml <span class="label" style="font-size:18px;color:#94A3B8">Syrup</span>');
    const r3 = el('div', { padding: '0 26px', font: '500 32px Inter', color: '#94A3B8' }, L, 'Paracetamol 665 mg ER <span class="label" style="font-size:18px;color:#94A3B8">Tablet</span>');
    const D = el('div', { left: '940px', top: '190px', width: '860px', padding: '44px', display: 'grid', gap: '28px', boxShadow: '0 0 0 12px rgba(0,123,255,.12), 0 24px 60px rgba(15,23,42,.10)' }, S, null, 'card');
    el('div', { display: 'flex', justifyContent: 'space-between' }, D, '<span class="label">Dose · Paracetamol 500 mg</span><span class="label" style="color:#007BFF">1 tablet</span>');
    const tg = el('div', { display: 'grid', gridTemplateColumns: 'repeat(3,1fr)', gap: '20px', textAlign: 'center' }, D);
    const TG = [['Morning', '1', 3.0], ['Noon', '0', 3.5], ['Night', '1', 4.0]].map(([l, v, tt]) => {
      const b = el('div', { borderRadius: '20px', padding: '22px 0', border: `3px solid ${LINE}`, background: '#fff' }, tg);
      const n = el('div', { font: '800 76px Inter' }, b, '–'); el('div', { font: '600 24px Inter', opacity: .85 }, b, l); return [b, n, v, tt];
    });
    const sum = el('div', { font: '800 58px Inter', textAlign: 'center', fontVariantNumeric: 'tabular-nums', letterSpacing: '-.02em' }, D, '');
    const ex = el('div', { display: 'flex', gap: '16px', justifyContent: 'center' }, D);
    const meal = el('span', {}, ex, 'After meal', 'chip'), days = el('span', {}, ex, '5 days&nbsp; − +', 'chip ink');
    const taps = el('div', { left: '1250px', top: '112px', color: BLUE, font: '800 34px Inter' }, S, '3 taps ✓', 'pillw');
    const list = el('div', { left: '120px', top: '620px', width: '760px', padding: '28px 40px', display: 'grid', gap: '18px', font: '600 30px Inter' }, S, null, 'card');
    el('div', {}, list, 'Rx', 'label');
    const li1 = el('div', {}, list, '<b>Paracetamol 500 mg</b> · 1 + 0 + 1 · after meal · 5 days');
    const li2 = el('div', {}, list, '<b>Cetirizine 10 mg</b> · 0 + 0 + 1 · 7 days');
    const cur = cursorEl();
    return t => {
      H3(t, 7); typed(sft, t, 0.2, '⌕&nbsp; para'.replace('&nbsp;', ' '), 10, t < 1.3);
      slideIn(r1, t, 0.75, 14, 0.25); slideIn(r2, t, 0.85, 14, 0.25); slideIn(r3, t, 0.95, 14, 0.25);
      slideIn(D, t, 1.5, 40, 0.45);
      let s = [];
      TG.forEach(([b, n, v, tt]) => { const on = t >= tt; const u = (t - tt) / 0.12; b.style.background = on ? BLUE : '#fff'; b.style.color = on ? '#fff' : INK; b.style.borderColor = on ? BLUE : LINE;
        b.style.transform = `scale(${on && u < 1 ? 1 - 0.05 * Math.sin(u * Math.PI) : 1})`; n.textContent = on ? v : '–'; if (on) s.push(v); });
      sum.textContent = s.length ? s.join(' + ') : '· + · + ·'; sum.style.color = s.length === 3 ? INK : '#94A3B8';
      pop(meal, t, 4.4); pop(days, t, 4.6); pop(taps, t, 4.25);
      slideIn(list, t, 5.4, 30, 0.4); slideIn(li1, t, 5.6, 16, 0.3); slideIn(li2, t, 6.1, 16, 0.3);
      cur(t, [[0, 600, 700], [0.4, 520, 270], [1.1, 520, 270], [1.3, 420, 360], [2.4, 1180, 470], [3.0, 1180, 470], [3.5, 1430, 470], [4.0, 1700, 470], [4.5, 1310, 640], [5.4, 1310, 640], [6.6, 820, 900]], [1.3, 3.0, 3.5, 4.0, 4.5]);
    };
  },

  // ------------------------------------------------------------------ 12 · 32.00-37.00  STEP 4 tests, advice, follow-up
  s4_advice() {
    gridBg(); const H4 = hud(4, 'Tests · advice · follow-up', 17);
    const mk = (i, title, body) => { const c = el('div', { left: (150 + i * 560) + 'px', top: (250 + i * 22) + 'px', width: '500px', height: '440px', padding: '44px', display: 'grid', gap: '26px', alignContent: 'start' }, S, null, 'card');
      el('div', {}, c, title, 'label'); const b = el('div', { display: 'flex', flexWrap: 'wrap', gap: '14px', alignItems: 'baseline' }, c, body); return c; };
    const A = mk(0, 'Tests', '<span class="chip">CBC</span><span class="chip ink">+ Add test</span>');
    const B = mk(1, 'Advice', '<span class="chip ink">Rest</span><span class="chip ink">Drink plenty of water</span><span class="chip ink">Avoid cold drinks</span>');
    const C = mk(2, 'Follow-up', '');
    const date = el('div', { font: '800 120px/1 Inter', letterSpacing: '-.04em', fontVariantNumeric: 'tabular-nums' }, C, '30 Nov');
    el('div', {}, C, '+7 days · Saturday', 'label');
    const cal = el('div', { display: 'grid', gridTemplateColumns: 'repeat(7,1fr)', gap: '8px', font: '600 22px Inter', textAlign: 'center', color: '#94A3B8' }, C);
    for (let d = 1; d <= 14; d++) el('div', { padding: '8px 0', borderRadius: '10px', background: d === 7 ? BLUE : 'transparent', color: d === 7 ? '#fff' : '#94A3B8' }, cal, String(d));
    const cur = cursorEl();
    return t => {
      H4(t, 5); slideIn(A, t, 0.5, 60, 0.4); slideIn(B, t, 1.0, 60, 0.4); slideIn(C, t, 1.5, 60, 0.4);
      const f = (t - 2.4) / 0.3; date.textContent = f > 0.5 ? '7 Dec' : '30 Nov'; date.style.transform = `rotateX(${f > 0 && f < 1 ? Math.sin(f * Math.PI) * 70 : 0}deg)`; date.style.color = f > 0.5 ? BLUE : INK;
      cur(t, [[0, 960, 900], [1.0, 980, 520], [2.2, 1460, 960], [2.4, 1460, 960], [4.4, 1700, 980]], [2.4]);
    };
  },

  // ------------------------------------------------------------------ 13 · 37.00-42.00  STEP 5 preview & sign (before / after with beat 01)
  s5_sign() {
    gridBg(); const H5 = hud(5, 'Preview &amp; sign', 22);
    const pg = el('div', { position: 'absolute', left: '600px', top: '150px', width: '700px', height: '860px', background: '#fff', borderRadius: '10px', boxShadow: '0 30px 80px rgba(15,23,42,.16), 0 2px 6px rgba(15,23,42,.06)',
      padding: '52px 60px', boxSizing: 'border-box', display: 'grid', gap: '18px', alignContent: 'start', font: '500 24px/1.4 Inter', color: INK });
    el('div', { display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', borderBottom: `2px solid ${LINE}`, paddingBottom: '18px' }, pg,
      '<b style="font-size:32px">City Care Clinic</b><span class="label" style="font-size:16px">Dr. A. Rahman · MBBS · Reg. ——</span>');
    el('div', {}, pg, 'Rahim Uddin · 42 · M · 30 Nov 2026', 'label').style.fontSize = '17px';
    el('div', { font: 'italic 600 64px "Playfair Display"', margin: '10px 0 0' }, pg, 'Rx');
    el('div', {}, pg, '<b>Paracetamol 500 mg</b> · 1 + 0 + 1 · after meal · 5 days');
    el('div', {}, pg, '<b>Cetirizine 10 mg</b> · 0 + 0 + 1 · 7 days');
    el('div', { color: MUTED, marginTop: '14px' }, pg, 'Tests: CBC<br>Advice: rest, drink plenty of water<br>Follow-up: 7 Dec 2026');
    const sigBox = el('div', { position: 'absolute', right: '60px', bottom: '70px', width: '300px', height: '120px', borderBottom: `2px solid ${LINE}` }, pg);
    el('div', { position: 'absolute', right: '0', bottom: '-38px', fontSize: '18px' }, sigBox, 'Signature', 'label');
    const sv = svgLayer(sigBox, { width: '300px', height: '120px' }); sv.setAttribute('viewBox', '0 0 300 120'); sv.setAttribute('width', 300); sv.setAttribute('height', 120);
    const sig = sigPath(sv, SIG, 7);
    const stamp = el('div', { left: '1120px', top: '960px', color: BLUE, font: '700 28px Inter' }, S, '✓ Digitally signed · 30 Nov 2026 · 10:42', 'pillw');
    const btn = el('div', { position: 'absolute', left: '1440px', top: '880px' }, S, 'Send', 'btn');
    const cur = cursorEl();
    return t => {
      H5(t, 5); slideIn(pg, t, 0.0, 120, 0.5);
      sig(eio((t - 1.6) / 0.7)); pop(stamp, t, 3.0); slideIn(btn, t, 3.4, 20, 0.3);
      pg.style.transformOrigin = '50% 30%'; const k = lerp(1, 1.03, eio((t - 1.3) / 1.2)); pg.style.transform += ` scale(${k})`;
      cur(t, [[0, 1400, 600], [1.5, 1180, 960], [2.4, 1290, 940], [3.6, 1290, 940], [4.4, 1540, 910]], [4.4]);
    };
  },

  // ------------------------------------------------------------------ 14 · 42.00-47.00  STEP 6 send · the stopwatch stops
  s6_send() {
    gridBg(); const H6 = hud(6, 'Send', 27);
    const sv = svgLayer();
    const mkPath = d => { const p = document.createElementNS(SVGNS, 'path'); p.setAttribute('d', d); p.setAttribute('fill', 'none'); p.setAttribute('stroke', 'url(#gbu)'); p.setAttribute('stroke-width', '6');
      p.setAttribute('stroke-linecap', 'round'); sv.appendChild(p); const L = p.getTotalLength(); p.style.strokeDasharray = L; return u => p.style.strokeDashoffset = L * (1 - clamp(u)); };
    const pL = mkPath('M840 600 C 720 600, 700 520, 560 520'), pR = mkPath('M1080 600 C 1200 600, 1220 520, 1380 520');
    const tok = el('div', { position: 'absolute', left: '840px', top: '470px', width: '240px', height: '300px', background: '#fff', borderRadius: '16px', border: `3px solid ${BLUE}`,
      boxShadow: '0 0 0 14px rgba(0,123,255,.12), 0 30px 70px rgba(15,23,42,.14)', display: 'grid', placeItems: 'center', font: 'italic 600 96px "Playfair Display"', color: BLUE }, S, 'Rx');
    const ph = el('div', { left: '130px', top: '400px', width: '430px', padding: '36px', display: 'grid', gap: '14px' }, S, null, 'card');
    el('div', {}, ph, 'Pharmacy dispensary', 'label'); el('div', { font: '800 46px Inter' }, ph, 'Received ✓'); el('div', { font: '500 28px Inter', color: MUTED }, ph, 'Queue #12 · ready to dispense');
    const phone = el('div', { position: 'absolute', left: '1380px', top: '250px', width: '330px', height: '640px', borderRadius: '52px', background: '#0F172A', padding: '18px', boxSizing: 'border-box', boxShadow: '0 30px 70px rgba(15,23,42,.25)' });
    const scr = el('div', { background: '#fff', borderRadius: '38px', height: '100%', padding: '56px 24px', boxSizing: 'border-box', display: 'grid', gap: '14px', alignContent: 'start' }, phone);
    el('div', { fontSize: '16px' }, scr, 'SMS · now', 'label');
    el('div', { font: '500 24px/1.4 Inter', background: '#EFF6FF', borderRadius: '22px', padding: '20px' }, scr, 'Your prescription from Dr. A. Rahman is ready. <b style="color:#007BFF">View PDF</b>');
    const cap = el('div', { position: 'absolute', left: '0', width: W + 'px', top: '880px', textAlign: 'center', font: '800 64px Inter', letterSpacing: '-.03em' });
    const cw = words(cap, [['Straight', 0.6], ['to', 0.8], ['the', 0.9], ['<span class="kwg">pharmacy</span>', 1.0], ['and', 1.6], ['the', 1.75], ['<span class="kwg">phone.</span>', 1.9]]);
    const sw = S.querySelector('div[style*="right: 64px"]');
    return t => {
      H6(Math.min(t, 4.5), 4.5);
      const s = eo5(t / 0.45); tok.style.transform = `scale(${lerp(1.9, 1, s)})`; tok.style.opacity = clamp(t / 0.15);
      pL(eo((t - 0.55) / 0.5)); pR(eo((t - 0.7) / 0.5)); slideIn(ph, t, 1.05, 30, 0.35); slideIn(phone, t, 1.2, 30, 0.35); cw(t);
      if (sw) { const f = (t - 4.5) / 0.2; sw.style.transform = `scale(${f > 0 && f < 1 ? 1 + 0.08 * Math.sin(f * Math.PI) : 1})`; sw.style.boxShadow = t > 4.5 ? '0 0 0 10px rgba(0,123,255,.18), 0 16px 40px rgba(15,23,42,.14)' : ''; }
    };
  },

  // ------------------------------------------------------------------ 15 · 47.00-50.00  "Readable. Signed. Synced."
  proof() {
    gridBg();
    const box = el('div', { position: 'absolute', left: '660px', top: '250px', display: 'grid', gap: '34px' });
    const items = ['Readable.', 'Signed.', 'Synced.'].map((w, i) => {
      const r = el('div', { display: 'flex', alignItems: 'center', gap: '36px', font: '800 140px/1 Inter', letterSpacing: '-.045em' }, box);
      el('span', { width: '100px', height: '100px', borderRadius: '50%', background: 'linear-gradient(135deg,#007BFF,#00BFFF)', display: 'grid', placeItems: 'center', color: '#fff', font: '800 54px Inter', boxShadow: '0 14px 30px rgba(0,123,255,.3)' }, r, '✓');
      el('span', {}, r, w, 'kwg'); return [r, 0.5 + i * 0.5];
    });
    return t => items.forEach(([r, t0]) => { const u = (t - t0) / 0.3; r.style.opacity = clamp(u * 2); r.style.transform = `translateY(${50 * (1 - eo5(u))}px)`; r.style.filter = `blur(${8 * (1 - eo(u))}px)`; });
  },

  // ------------------------------------------------------------------ 16 · 50.00-52.50  "Even inside a video consultation."
  tele() {
    gridBg();
    const call = el('div', { position: 'absolute', left: '120px', top: '150px', width: '1120px', height: '700px', borderRadius: '28px', background: INK, padding: '22px', boxSizing: 'border-box',
      display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '18px', boxShadow: '0 30px 80px rgba(15,23,42,.25)' });
    const person = (name, c1, c2, skin) => { const t = el('div', { borderRadius: '18px', background: `linear-gradient(160deg, ${c1}, ${c2})`, position: 'relative', overflow: 'hidden' }, call);
      el('div', { position: 'absolute', left: '50%', top: '30%', width: '170px', height: '170px', marginLeft: '-85px', borderRadius: '50%', background: skin, opacity: .9 }, t);
      el('div', { position: 'absolute', left: '50%', top: '62%', width: '330px', height: '300px', marginLeft: '-165px', borderRadius: '160px 160px 0 0', background: 'rgba(248,250,252,.9)' }, t);
      el('div', { position: 'absolute', left: '22px', bottom: '20px', color: '#E2E8F0', fontSize: '18px' }, t, name, 'label'); return t; };
    person('Dr. A. Rahman', '#334155', '#1E293B', '#8d6b55'); person('Rahim Uddin', '#475569', '#334155', '#a07a60');
    const ctl = el('div', { position: 'absolute', left: '480px', top: '800px', display: 'flex', gap: '18px' });
    ['#EF4444', '#1E293B', '#1E293B'].forEach((c, i) => el('div', { width: '74px', height: '74px', borderRadius: '50%', background: i ? '#fff' : '#0F172A', border: `2px solid ${LINE}`, boxShadow: '0 10px 24px rgba(15,23,42,.18)' }, ctl));
    const rx = el('div', { left: '1290px', top: '150px', width: '510px', height: '700px', padding: '40px', display: 'grid', gap: '20px', alignContent: 'start' }, S, null, 'card');
    el('div', {}, rx, 'Prescription', 'label');
    for (let i = 0; i < 5; i++) el('div', { height: '12px', borderRadius: '6px', background: 'linear-gradient(90deg,#007BFF,#00BFFF)', opacity: 1 - i * 0.08, width: (100 - i * 6) + '%' }, rx);
    const sv = svgLayer(rx, { position: 'relative', width: '300px', height: '120px' }); sv.setAttribute('viewBox', '0 0 300 120'); sv.setAttribute('width', 300); sv.setAttribute('height', 120); sigPath(sv, SIG, 7)(1);
    el('div', { marginTop: 'auto' }, rx, 'Live · shared with the patient', 'chip');
    const p1 = el('div', { left: '140px', top: '900px', color: BLUE }, S, '🔒&nbsp; HIPAA-compliant', 'pillw'), p2 = el('div', { left: '520px', top: '900px' }, S, 'Encrypted video', 'pillw');
    const cap = el('div', { position: 'absolute', right: '120px', top: '920px', font: '800 52px Inter', letterSpacing: '-.03em' });
    const cw = words(cap, [['Even', 0.1], ['inside', 0.3], ['a', 0.5], ['<span class="kwg">video consultation.</span>', 0.6]]);
    return t => { slideIn(call, t, 0, 30, 0.4); slideIn(rx, t, 0.2, 30, 0.4); pop(p1, t, 0.9); pop(p2, t, 1.4); cw(t); };
  },

  // ------------------------------------------------------------------ 17-18 · 52.50-60.00  lock-up + CTA, hold
  lockup() {
    gridBg();
    const pill = el('div', { left: '50%', top: '150px', color: BLUE, font: '700 30px Inter' }, S, 'MediCare Telehealth &amp; EHR', 'pillw'); pill.dataset.base = 'translateX(-50%)';
    const row = el('div', { position: 'absolute', left: '0', width: W + 'px', top: '270px', display: 'flex', justifyContent: 'center', alignItems: 'center', gap: '44px' });
    const logo = el('img', { width: '210px', height: '210px', borderRadius: '50%', boxShadow: '0 24px 50px rgba(15,23,42,.28)' }, row); logo.src = 'logo.png';
    const wm = el('div', { position: 'relative', font: '800 190px/1 Inter', letterSpacing: '-.05em' }, row, '<span class="kwg">Druti IT</span>');
    const sv = svgLayer(wm, { left: '0', top: '196px', width: '100%', height: '40px' }); sv.setAttribute('viewBox', '0 0 300 20'); sv.setAttribute('preserveAspectRatio', 'none'); sv.setAttribute('width', '100%'); sv.setAttribute('height', 40);
    const und = document.createElementNS(SVGNS, 'path'); und.setAttribute('d', 'M4 12c60-8 140-10 292-4'); und.setAttribute('stroke', 'url(#gb)'); und.setAttribute('stroke-width', '5'); und.setAttribute('fill', 'none'); und.setAttribute('stroke-linecap', 'round'); sv.appendChild(und);
    const UL = und.getTotalLength(); und.style.strokeDasharray = UL;
    const tag = el('div', { position: 'absolute', left: '0', width: W + 'px', top: '600px', textAlign: 'center', font: '700 58px Inter', letterSpacing: '-.025em' }, S, 'Engineering <span class="kwg">High Velocity</span> Digital Solutions');
    const cta = el('div', { position: 'absolute', left: '0', width: W + 'px', top: '730px', display: 'grid', justifyItems: 'center', gap: '22px' });
    const btn = el('span', { font: '700 40px Inter', padding: '26px 56px' }, cta, 'Free Consultation', 'btn'); el('span', { font: '600 36px Inter', color: MUTED }, cta, 'drutiit.com');
    const cur = cursorEl();
    return t => {
      const k = lerp(1, 1.03, clamp((t - 4.5) / 3));
      S.style.transform = `scale(${k})`;
      pop(pill, t, 0.2); const u = (t - 0.4) / 0.4; logo.style.opacity = clamp(u * 2); logo.style.transform = `scale(${lerp(0.9, 1, eo5(u))})`;
      reveal(wm, t, 0.55, 40, 0.35); und.style.strokeDashoffset = UL * (1 - eio((t - 0.7) / 0.5));
      reveal(tag, t, 1.2, 24, 0.35); slideIn(cta, t, 2.0, 24, 0.4);
      const ck = (t - 3.5) / 0.2; btn.style.transform = `scale(${ck > 0 && ck < 1 ? 1 - 0.04 * Math.sin(ck * Math.PI) : 1})`;
      cur(t, [[0, 1500, 1000], [2.6, 1500, 1000], [3.5, 1010, 790], [7.5, 1010, 790]], [3.5]);
    };
  },
});
