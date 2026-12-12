/* ConfCrew — 30 s launch video, 9:16 (1080×1920 @ 30 fps)
 * Client storyboard, in the look of the Stan reference.
 * Every frame is a pure function of time: window.renderAt(seconds).
 * All shared cue times come from timeline.js (built by timeline.py).
 */
'use strict';
const FPS = TL.FPS, DUR = TL.DUR, C = TL.c, TY = TL.type;
const W = 1080, H = 1920, UI = 1.7026;

/* ---------- math & easing ---------- */
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const lerp = (a, b, p) => a + (b - a) * p;
const P = (t, a, b) => clamp((t - a) / (b - a));
function bez(x1, y1, x2, y2) {
  const B = (u, a, b) => 3 * a * u * (1 - u) * (1 - u) + 3 * b * u * u * (1 - u) + u * u * u;
  return p => { if (p <= 0) return 0; if (p >= 1) return 1; let lo = 0, hi = 1, u = p;
    for (let i = 0; i < 24; i++) { u = (lo + hi) / 2; if (B(u, x1, x2) < p) lo = u; else hi = u; } return B(u, y1, y2); };
}
const IO = bez(.65, 0, .35, 1), OUT = bez(.16, 1, .3, 1), IN = bez(.6, 0, .9, .4);
const backOut = p => { const s = 1.9; p = clamp(p) - 1; return p * p * ((s + 1) * p + s) + 1; };
const E = (t, a, b) => IO(P(t, a, b)), EO = (t, a, b) => OUT(P(t, a, b)), EI = (t, a, b) => IN(P(t, a, b));
const BK = (t, a, b) => (t <= a ? 0 : backOut(P(t, a, b)));
const bump = (t, a, b) => (t > a && t < b ? Math.sin(Math.PI * P(t, a, b)) : 0);
const hash = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const $ = id => document.getElementById(id);
const tf = (e, s) => { e.style.transform = s; };
const op = (e, v) => { e.style.opacity = v; };

/* ---------- motion blur (anisotropic SVG blur, one filter per element) ---------- */
const defs = $('defs');
function mb(el, bx, by) {
  if (!el._mb) {
    const id = 'mb' + Math.random().toString(36).slice(2, 8);
    defs.insertAdjacentHTML('beforeend', `<filter id="${id}" x="-20%" y="-20%" width="140%" height="140%" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="0 0"/></filter>`);
    el._mb = defs.lastElementChild.firstElementChild; el._mbId = id;
  }
  if (bx < .4 && by < .4) { el.style.filter = ''; return; }
  el._mb.setAttribute('stdDeviation', `${bx.toFixed(1)} ${by.toFixed(1)}`);
  el.style.filter = `url(#${el._mbId})`;
}

/* ---------- typewriter with caret ---------- */
function prepType(el, caretColor) {
  const chars = [];
  (function walk(n) {
    for (const c of [...n.childNodes]) {
      if (c.nodeType === 3) {
        const f = document.createDocumentFragment();
        for (const ch of c.textContent) { const s = document.createElement('span'); s.className = 'ch'; s.textContent = ch; f.appendChild(s); chars.push(s); }
        c.replaceWith(f);
      } else if (c.nodeType === 1 && c.tagName !== 'BR') walk(c);
    }
  })(el);
  const caret = document.createElement('span'); caret.className = 'caret';
  if (caretColor) caret.style.background = caretColor;
  el.appendChild(caret);
  return { chars, caret };
}
function typeAt(T, t, key, hideCaretAt) {
  const [t0, per] = TY[key];
  const n = clamp(Math.floor((t - t0) / per) + 1, 0, T.chars.length);
  T.chars.forEach((c, i) => { c.style.visibility = i < n ? '' : 'hidden'; });
  if (n > 0) T.chars[n - 1].after(T.caret); else T.chars[0].before(T.caret);
  const tEnd = t0 + per * T.chars.length;
  let o = t < t0 - .3 ? 0 : t < tEnd + .15 ? 1 : (Math.floor((t - tEnd) * 2.6) % 2 === 0 ? 1 : 0);
  if (hideCaretAt != null && t >= hideCaretAt) o = 0;
  T.caret.style.opacity = o;
  return n;
}

/* ---------- scenes ---------- */
const SC = {};
for (const id in TL.scenes) SC[id] = $(id);
const inScene = (id, t) => t >= TL.scenes[id][0] && t < TL.scenes[id][1];

/* whip transitions: outgoing flies up, incoming arrives from below, both with vertical motion blur */
function whip(el, t, tc, dirIn) {
  if (dirIn) { const p = P(t, tc - .02, tc + .34); if (p >= 1) return { y: 0, b: 0 }; const q = OUT(p); return { y: 1950 * (1 - q), b: 80 * (1 - q) }; }
  const p = P(t, tc - .3, tc + .02); if (p <= 0) return { y: 0, b: 0 }; const q = IN(p); return { y: -1950 * q, b: 80 * q };
}
function applyWhip(el, t, outAt, inAt, extra = '') {
  let y = 0, b = 0;
  if (inAt != null && t < inAt + .4) { const w = whip(el, t, inAt, true); y += w.y; b = Math.max(b, w.b); }
  if (outAt != null && t > outAt - .35) { const w = whip(el, t, outAt, false); y += w.y; b = Math.max(b, w.b); }
  tf(el, `translateY(${y.toFixed(1)}px) ${extra}`); mb(el, 0, b);
}

/* ====== S1 ====== */
const T1 = prepType($('h1'));
function s1(t) {
  applyWhip(SC.s1, t, 4.0, null);
  tf($('s1w'), `scale(${1 + .035 * E(t, 0, 4)})`); $('s1w').style.transformOrigin = '540px 960px';
  tf($('s1b1'), `translate(${30 * Math.sin(t * .7)}px,${-20 * Math.sin(t * .5)}px)`);
  tf($('s1b2'), `translate(${-25 * Math.sin(t * .6)}px,${18 * Math.cos(t * .5)}px)`);
  const n = BK(t, C.notif, C.notif + .55);
  tf($('notif'), `translateY(${(-340 * (1 - n)).toFixed(1)}px)`); op($('notif'), E(t, C.notif, C.notif + .15));
  const d = EO(t, C.badge, C.badge + .8), ts = t - C.badge;
  const a = ts <= 0 ? 18 : 18 * Math.exp(-ts * 1.5) * Math.cos(ts * 5.0);
  $('badgeG').setAttribute('transform', `translate(0 ${(-1350 * (1 - d)).toFixed(1)}) rotate(${a.toFixed(2)} 550 -220)`);
  typeAt(T1, t, 'h1');
}

/* ====== S2 ====== */
const T2 = prepType($('h2'), '#9AA0B2');
function s2(t) {
  applyWhip(SC.s2, t, null, 4.0);
  const pop = (el, k, o = 'center') => { const p = BK(t, C[k], C[k] + .4); tf(el, `scale(${(.55 + .45 * p).toFixed(3)})`); op(el, clamp(p * 2)); };
  pop($('bb1'), 'b1'); pop($('bb2'), 'b2');
  op($('seen'), E(t, C.seen, C.seen + .3));
  op($('cur2'), Math.floor(t * 2.6) % 2 ? 0 : 1);
  tf($('dm1'), `translateY(${-14 * Math.sin(t * 1.3)}px)`); tf($('dm2'), `translateY(${12 * Math.sin(t * 1.1 + 1)}px)`);
  const z = BK(t, C.zero, C.zero + .45), sh = bump(t, C.zero + .35, C.zero + .75) * Math.sin((t - C.zero) * 60) * 4;
  tf($('zero'), `rotate(${-4 + sh}deg) scale(${z.toFixed(3)})`); op($('zero'), clamp(z * 3));
  typeAt(T2, t, 'h2');
  const k = E(t, C.dark[0], C.dark[1]);
  $('s2w').style.filter = k > .01 ? `grayscale(${k}) brightness(${1 - .35 * k})` : '';
  tf($('s2w'), `scale(${1 - .04 * k})`);
}

/* ====== S3 · logo reveal ====== */
const stars = $('stars');
for (let i = 0; i < 70; i++) stars.insertAdjacentHTML('beforeend', `<circle cx="${(hash(i) * 1080).toFixed(0)}" cy="${(hash(i + 99) * 1920).toFixed(0)}" r="${(.8 + hash(i + 7) * 1.8).toFixed(1)}"/>`);
const arcW = $('arcW'), arcP = $('arcP'), LW = arcW.getTotalLength(), LP = arcP.getTotalLength();
const toStage = p => [540 + (p.x - 562) * .62, 940 + (p.y - 512) * .62];
function s3(t) {
  op(SC.s3, E(t, 6.55, 7.0));
  [...stars.children].forEach((s, i) => s.setAttribute('opacity', (.25 + .5 * Math.abs(Math.sin(t * (1 + hash(i) * 2) + i))).toFixed(2)));
  const w = E(t, C.arcW[0], C.arcW[1]), pk = E(t, C.arcP[0], C.arcP[1]);
  arcW.setAttribute('stroke-dasharray', `${w.toFixed(4)} 1.001`); arcW.style.visibility = w > .003 ? '' : 'hidden';
  arcP.setAttribute('stroke-dasharray', `${pk.toFixed(4)} 1.001`); arcP.style.visibility = pk > .003 ? '' : 'hidden';
  let xy, sc, so;
  if (t < C.arcP[0] + .2) { xy = toStage(arcW.getPointAtLength(LW * w)); sc = .3 + .7 * E(t, C.spark, C.spark + .4); so = E(t, C.spark, C.spark + .2); }
  else { xy = toStage(arcP.getPointAtLength(LP * pk)); sc = 1; so = 1; }
  if (t > C.icon) { const c = E(t, C.icon, C.flash); xy = [lerp(xy[0], 540, c), lerp(xy[1], 940, c)]; sc = 1 + 1.6 * c; so = 1; }
  $('spark').setAttribute('transform', `translate(${xy[0].toFixed(1)} ${xy[1].toFixed(1)}) scale(${sc.toFixed(3)})`);
  $('spark').setAttribute('opacity', so.toFixed(3));
  const q = BK(t, C.icon, C.icon + .45);
  $('sq3').setAttribute('transform', `translate(540 940) scale(${(.6 + .4 * q).toFixed(3)}) translate(-540 -940)`);
  $('sq3').setAttribute('opacity', clamp(q * 1.5).toFixed(3));
  tf(SC.s3, `scale(${1 + .06 * E(t, 7, 9)})`); SC.s3.style.transformOrigin = '540px 940px';
}

/* ====== S4 · open ConfCrew ====== */
const T4 = prepType($('h4'));
function s4(t) {
  const k = EO(t, 8.95, 9.65), press = 1 - .1 * bump(t, C.tapIcon, C.tapIcon + .22);
  tf($('icon4'), `translateY(${lerp(220, 0, k).toFixed(1)}px) scale(${(lerp(2.5, 1, k) * press).toFixed(3)})`);
  op($('icon4'), 1 - E(t, C.open[0] + .05, C.open[0] + .25));
  [['t4a', .0], ['t4b', .06]].forEach(([id, dl]) => {
    const p = P(t, C.tapIcon + dl, C.tapIcon + dl + .55);
    tf($(id), `translate(-50%,-50%) scale(${(.5 + .7 * OUT(p)).toFixed(3)})`); op($(id), p > 0 && p < 1 ? 1 - p : 0);
  });
  typeAt(T4, t, 'h4');
  document.querySelectorAll('.chip4').forEach((c, i) => { const p = BK(t, C.chips[i], C.chips[i] + .4); tf(c, `translateY(${(1 - p) * 30}px) scale(${.7 + .3 * p})`); op(c, clamp(p * 2)); });
  const o = E(t, C.open[0], C.open[0] + .3);
  op($('s4txt'), 1 - o); $('s4txt').style.filter = o > .02 ? `blur(${(o * 12).toFixed(1)}px)` : '';
}

/* ====== S5/S6 · discover → event list (one phone) ====== */
const T5 = prepType($('h5')), T6 = prepType($('h6'));
const PEOPLE = [['john.jpg', 'John Jones', 'Program Manager · Data & Analytics', 1], ['reginald.jpg', 'Reginald Jones', 'Founder of ConfCrew · Technology', 0],
  ['melissa.jpg', 'Melissa Chen', 'VP of Product · Smart Home & IoT', 0], ['daniel.jpg', 'Daniel Brooks', 'Director of Innovation · Consumer', 0],
  [['#F59E0B', '#EF4444', 'PS'], 'Priya Shah', 'UX Researcher · Fintech', 1], [['#22D3EE', '#3B82F6', 'ML'], 'Marcus Lee', 'Hardware Engineer · Wearables', 1],
  [['#A78BFA', '#EC4899', 'SA'], 'Sofia Alvarez', 'Content Creator · Smart Home', 1], [['#34D399', '#0EA5E9', 'JK'], 'Jordan Kim', 'Data Scientist · Mobility', 1],
  [['#FB7185', '#F97316', 'AO'], 'Amara Okafor', 'Founder · HealthTech', 0], [['#60A5FA', '#6366F1', 'TN'], 'Tom Nguyen', 'Product Designer · Gaming', 1],
  [['#FBBF24', '#F43F5E', 'LR'], 'Lucia Rossi', 'Marketing Lead · Audio', 0], [['#2DD4BF', '#8B5CF6', 'DW'], 'Dev Wilson', 'Engineer · Robotics', 1],
  [['#F472B6', '#A855F7', 'HB'], 'Hana Brooks', 'Analyst · Mobility', 1], [['#4ADE80', '#06B6D4', 'EK'], 'Eli Kaplan', 'CTO · Smart Home', 0],
  [['#F97316', '#EAB308', 'NM'], 'Nia Moore', 'Creator · Tech reviews', 1], [['#818CF8', '#EC4899', 'RG'], 'Ravi Gupta', 'PM · Wearables', 1]];
const avatar = (img, s) => typeof img === 'string' ? `<div class="av" style="width:${s}px;height:${s}px;background-image:url(../assets/${img})"></div>`
  : `<div class="av ini" style="width:${s}px;height:${s}px;background:linear-gradient(135deg,${img[0]},${img[1]});font-size:${s * .35}px">${img[2]}</div>`;
$('list6').innerHTML = PEOPLE.map(([i, n, r, s]) => `<div class="row">${avatar(i, 46)}<div style="flex:1;min-width:0"><div class="nm">${n}${s ? '<span class="solo">SOLO</span>' : ''}</div><div class="rl">${r}</div></div><div class="msgbtn">Message</div></div>`).join('');
const blobs5 = [...SC.s5.querySelectorAll('.blob')];
const CARD = [195, 332];                       // CES card centre, in app (ui) units
const scrollPos = t => 560 * IO(P(t, C.scroll[0], C.scroll[1]));
function s5(t) {
  applyWhip(SC.s5, t, 14.0, null);
  blobs5.forEach(b => op(b, E(t, C.open[0], C.open[1])));
  // phone grows out of the app icon
  const k = EO(t, C.open[0], C.open[1] + .05), s = lerp(.343, .9, k), cx = 540, cy = lerp(720, 1093, k);
  const pw = $('pw5');
  tf(pw, `translate(${(cx - 225 - 350 * s).toFixed(1)}px,${(cy - 430 - 736.5 * s).toFixed(1)}px) scale(${s.toFixed(4)})`);
  op(pw, E(t, C.open[0], C.open[0] + .15));
  // discover → event: cross-zoom into the CES card
  const z = E(t, C.zoomCes[0], C.zoomCes[1]), Sd = UI * (1 + .6 * z), Se = UI * (.85 + .15 * z);
  tf($('scrD'), `translate(${UI * CARD[0] - Sd * CARD[0]}px,${UI * CARD[1] - Sd * CARD[1]}px) scale(${Sd})`);
  op($('scrD'), 1 - E(t, C.zoomCes[0] + .05, C.zoomCes[0] + .35));
  tf($('scrE'), `translate(${UI * CARD[0] - Se * CARD[0]}px,${UI * CARD[1] - Se * CARD[1]}px) scale(${Se})`);
  op($('scrE'), E(t, C.zoomCes[0] + .2, C.zoomCes[1]));
  const g = bump(t, C.tapCes - .05, C.tapCes + .6);
  $('cesCard').style.boxShadow = `0 0 0 ${2 * g}px #6E9BFF,0 0 ${30 * g}px rgba(47,107,255,${.6 * g})`;
  [['t5a', .06], ['t5b', .03], ['t5c', 0]].forEach(([id, dl]) => {
    const p = P(t, C.tapCes + dl - .12, C.tapCes + dl + .45), e = $(id);
    e.style.left = '332px'; e.style.top = '562px';
    tf(e, `translate(-50%,-50%) scale(${(id === 't5c' ? 1 - .2 * bump(t, C.tapCes - .1, C.tapCes + .15) : .5 + .7 * OUT(p)).toFixed(3)})`);
    op(e, p > 0 && p < 1 ? (id === 't5c' ? Math.sin(Math.PI * p) : 1 - p) : 0);
  });
  // list scroll with motion blur
  const y = scrollPos(t), v = (scrollPos(t + .02) - scrollPos(t - .02)) / .04;
  tf($('evScroll'), `translateY(${-y.toFixed(1)}px)`); mb($('evScroll'), 0, Math.min(10, Math.abs(v) * .012));
  // headlines
  typeAt(T5, t, 'h5', 11.85);
  const ho = E(t, 11.85, 12.05); op($('h5'), 1 - ho); tf($('h5'), `translateY(${-40 * ho}px)`);
  typeAt(T6, t, 'h6'); op($('h6'), t >= 12.0 ? 1 : 0);
}

/* ====== S7 · avatar wall + going-solo toggle ====== */
const T7 = prepType($('h7'), '#D43BF8');
const INI = ['KS', 'LB', 'RT', 'JH', 'VD', 'MA', 'PS', 'DB', 'MC', 'AL', 'NW', 'TO', 'SG', 'EF'];
const COL = [['#F59E0B', '#EF4444'], ['#22D3EE', '#3B82F6'], ['#A78BFA', '#EC4899'], ['#34D399', '#0EA5E9'], ['#FB7185', '#F97316'], ['#60A5FA', '#6366F1']];
const PHOTOS = ['john.jpg', 'melissa.jpg', 'daniel.jpg', 'reginald.jpg', 'maya.jpg'];
const AV = [];
{
  let n = 0; const wall = $('wall');
  for (let r = 0; r < 15; r++) for (let c = -1; c < 9; c++) {
    const x = c * 124 + (r % 2 ? 62 : 0) + 40, y = r * 128 + 40; n++;
    const h = Math.abs(Math.sin(n * 12.9898) * 43758.5) % 1, solo = h < .28;
    const d = document.createElement('div');
    d.style.cssText = `position:absolute;left:${x}px;top:${y}px;width:96px;height:96px`;
    d.innerHTML = `<div style="position:absolute;inset:0;border-radius:50%;background:#E4E6EE;color:#A9AEBD;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:30px">${INI[n % INI.length]}</div>`;
    let colr = null;
    if (solo) {
      const pic = h < .07 ? PHOTOS[n % PHOTOS.length] : null, cc = COL[n % COL.length];
      colr = document.createElement('div');
      colr.style.cssText = `position:absolute;inset:0;border-radius:50%;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:30px;color:#fff;background:${pic ? `url(../assets/${pic}) center/cover` : `linear-gradient(135deg,${cc[0]},${cc[1]})`};box-shadow:0 0 0 5px #F8F9FD,0 0 0 9px #D43BF8,0 12px 26px rgba(212,59,248,.35)`;
      colr.innerHTML = (pic ? '' : INI[n % INI.length]) + '<span style="position:absolute;bottom:-12px;left:50%;transform:translateX(-50%);font-size:13px;letter-spacing:.06em;background:#D43BF8;color:#fff;padding:3px 9px;border-radius:999px">SOLO</span>';
      d.appendChild(colr);
    }
    wall.appendChild(d);
    const dist = Math.hypot(x + 48 - 540, y + 48 - 960);
    AV.push({ d, colr, grey: d.firstChild, dist, solo });
  }
}
function s7(t) {
  applyWhip(SC.s7, t, 17.0, 14.0);
  tf($('wall'), `scale(${1 + .06 * E(t, 14, 17.2)})`); $('wall').style.transformOrigin = '540px 960px';
  for (const a of AV) {
    const t0 = C.wall + .05 + a.dist / 1100 * .45, p = BK(t, t0, t0 + .4);
    let s = .4 + .6 * p;
    if (a.solo) {
      const c0 = C.toggle + .06 + a.dist / 1100 * .7, q = E(t, c0, c0 + .25);
      op(a.colr, q); s *= 1 + .14 * bump(t, c0, c0 + .4);
    } else op(a.grey, 1 - .45 * E(t, C.toggle + .1, C.toggle + .8));
    tf(a.d, `scale(${s.toFixed(3)})`); op(a.d, clamp(p * 2));
  }
  typeAt(T7, t, 'h7');
  const tp = BK(t, C.toggleIn, C.toggleIn + .4); tf($('tog'), `scale(${(.6 + .4 * tp).toFixed(3)})`); op($('tog'), clamp(tp * 2));
  const sw = E(t, C.toggle, C.toggle + .18);
  $('togK').style.left = (5 + 42 * sw).toFixed(1) + 'px';
  $('togT').style.background = `rgb(${lerp(213, 212, sw) | 0},${lerp(216, 59, sw) | 0},${lerp(226, 248, sw) | 0})`;
  $('togT').style.boxShadow = `0 0 ${20 * sw}px rgba(212,59,248,${.55 * sw})`;
  $('cntN').textContent = Math.round(17 * EO(t, C.count[0], C.count[1]));
  op($('cnt'), E(t, C.count[0] - .1, C.count[0] + .15));
}

/* ====== S8 · message, make a plan ====== */
const T8a = prepType($('h8a')), T8b = prepType($('h8b'));
const MSG = TL.text.msg;
const curPath = [ // cursor keyframes (stage coords of the fingertip)
  [17.3, 940, 1980], [17.85, 540, 1442], [18.25, 560, 1470], [18.4, 640, 1560], [19.15, 650, 1580], [19.55, 787, 1652], [19.85, 800, 1665], [20.4, 1000, 2050]];
function cursorAt(t) {
  if (t <= curPath[0][0]) return curPath[0].slice(1);
  for (let i = 0; i < curPath.length - 1; i++) {
    const [a, x0, y0] = curPath[i], [b, x1, y1] = curPath[i + 1];
    if (t < b) { const p = IO(P(t, a, b)); return [lerp(x0, x1, p), lerp(y0, y1, p)]; }
  }
  return curPath[curPath.length - 1].slice(1);
}
function s8(t) {
  applyWhip(SC.s8, t, null, 17.0);
  typeAt(T8a, t, 'h8a', TY.h8b[0] - .05); typeAt(T8b, t, 'h8b');
  // push profile → chat
  const k = E(t, C.push[0], C.push[1]);
  tf($('scrP'), `scale(${UI}) translateX(${(-120 * k).toFixed(1)}px)`); op($('scrP'), 1 - .6 * k);
  tf($('scrC'), `scale(${UI}) translateX(${(390 * (1 - k)).toFixed(1)}px)`); op($('scrC'), t >= C.push[0] ? 1 : 0);
  $('msgBtn').style.transform = `scale(${1 - .05 * bump(t, C.tapMsg - .05, C.tapMsg + .2)})`;
  $('msgBtn').style.filter = `brightness(${1 + .4 * bump(t, C.tapMsg - .05, C.tapMsg + .25)})`;
  // typing in the input
  const [t0, per] = TY.msg, n = t < C.send ? clamp(Math.floor((t - t0) / per) + 1, 0, MSG.length) : 0;
  const txt = MSG.slice(0, n);
  $('inTxt').textContent = txt.length > 25 ? '…' + txt.slice(-24) : txt;
  op($('inPh'), n > 0 || t > C.send ? 0 : 1); $('inPh').style.display = n > 0 ? 'none' : '';
  op($('inCur'), Math.floor(t * 2.6) % 2 && (t < t0 || t > t0 + per * MSG.length) ? 0 : 1);
  $('sendB').style.background = n > 0 ? '#1861FB' : '#2A2C34';
  $('sendB').style.transform = `scale(${1 - .15 * bump(t, C.send - .05, C.send + .2)})`;
  // bubbles
  const b = BK(t, C.send + .05, C.send + .5);
  tf($('myB'), `translateY(${(480 * (1 - EO(t, C.send + .05, C.send + .4))).toFixed(1)}px) scale(${(.7 + .3 * b).toFixed(3)})`); op($('myB'), clamp(b * 3));
  op($('seen8'), E(t, C.send + .45, C.send + .7));
  const dv = E(t, C.dots[0], C.dots[0] + .15) * (1 - E(t, C.dots[1] - .05, C.dots[1] + .05));
  op($('dots'), dv);
  [...$('dots').children].forEach((d, i) => tf(d, `translateY(${(-5 * Math.max(0, Math.sin(t * 9 - i * .9))).toFixed(1)}px)`));
  const r = BK(t, C.reply, C.reply + .4); tf($('rpB'), `scale(${(.6 + .4 * r).toFixed(3)})`); op($('rpB'), clamp(r * 3));
  // plan card flips out
  const pl = BK(t, C.plan, C.plan + .55);
  tf($('plan'), `perspective(900px) rotateY(${(80 * (1 - clamp(pl))).toFixed(1)}deg) rotate(${(5 * pl).toFixed(2)}deg) scale(${(.75 + .25 * pl).toFixed(3)})`);
  op($('plan'), clamp(pl * 2));
  // hand cursor
  const [cx, cy] = cursorAt(t), pr = 1 - .12 * (bump(t, C.tapMsg - .08, C.tapMsg + .15) + bump(t, C.send - .08, C.send + .15));
  const cur = $('cur8'); cur.style.left = (cx - 30).toFixed(1) + 'px'; cur.style.top = (cy - 5).toFixed(1) + 'px';
  tf(cur, `scale(${pr.toFixed(3)})`); cur.style.transformOrigin = '30px 5px';
  // exit: zoom into the chat
  const zx = E(t, 22.0, 22.5);
  tf($('pw8'), `translate(${(-470 * zx).toFixed(1)}px,${(-900 * zx).toFixed(1)}px) scale(${(.9 * (1 + 1.6 * zx)).toFixed(3)})`);
  op(SC.s8, 1 - E(t, 22.15, 22.5));
}

/* ====== S9 · meet up IRL ====== */
const T9 = prepType($('h9'), '#F9A7EF');
function walker(t) {           // 0..1 how much the pair is walking
  return E(t, C.meet[0] - .1, C.meet[0] + .15);
}
function s9(t) {
  op(SC.s9, E(t, 22.05, 22.4));
  const z = EO(t, 22.0, 22.8);
  tf($('s9w'), `scale(${lerp(1.25, 1, z).toFixed(4)}) translateX(${(-30 * E(t, 25.2, 26.1)).toFixed(1)}px)`); $('s9w').style.transformOrigin = '540px 1200px';
  // floating chat bubbles drift out of the phone
  const fb = EO(t, 22.1, 22.75);
  tf($('fb1'), `translate(${(200 * (1 - fb)).toFixed(1)}px,${(400 * (1 - fb) - 10 * Math.sin(t * 1.4)).toFixed(1)}px) rotate(-4deg) scale(${(.6 + .4 * fb).toFixed(3)})`); op($('fb1'), fb);
  tf($('fb2'), `translate(${(-200 * (1 - fb)).toFixed(1)}px,${(300 * (1 - fb) + 10 * Math.sin(t * 1.2 + 1)).toFixed(1)}px) rotate(3deg) scale(${(.6 + .4 * fb).toFixed(3)})`); op($('fb2'), fb * (1 - .0));
  typeAt(T9, t, 'h9'); op($('k9'), E(t, 22.45, 22.8));
  // "!" when they spot each other
  const b = BK(t, C.bang, C.bang + .4), bo = 1 - E(t, C.meet[0], C.meet[0] + .3);
  $('bang').setAttribute('transform', `translate(540 ${1010 - 10 * Math.sin(t * 4)}) scale(${(b * bo).toFixed(3)})`);
  // waves
  const wv = Math.sin(2 * Math.PI * 1.9 * (t - 22.6));
  $('mArm').setAttribute('transform', `rotate(${(14 * wv).toFixed(2)} 30 200)`);
  $('jArm').setAttribute('transform', `rotate(${(-14 * wv).toFixed(2)} 168 210)`);
  $('mLines').setAttribute('opacity', (.9 * Math.abs(wv)).toFixed(2)); $('jLines').setAttribute('opacity', (.9 * Math.abs(wv)).toFixed(2));
  // walk toward each other, then together
  const w = walker(t), ph = 2 * Math.PI * 2.3 * (t - C.meet[0]);
  const m1 = E(t, C.meet[0], C.meet[1]), tg = EI(t, C.together[0], C.together[1] + .3);
  const bob = -10 * w * Math.abs(Math.sin(ph)), leg = 15 * w * Math.sin(ph);
  const mx = 60 * m1 + 300 * tg, jx = -60 * m1 + 300 * tg, dy = -40 * tg, sc = 1 - .05 * tg;
  $('maya').setAttribute('transform', `translate(${mx.toFixed(1)} ${(bob + dy).toFixed(1)}) translate(345 1760) scale(${sc}) translate(-345 -1760)`);
  $('john').setAttribute('transform', `translate(${jx.toFixed(1)} ${(-10 * w * Math.abs(Math.sin(ph + 1.4)) + dy).toFixed(1)}) translate(740 1760) scale(${sc}) translate(-740 -1760)`);
  $('mLegL').setAttribute('transform', `rotate(${leg.toFixed(2)} 58 380)`); $('mLegR').setAttribute('transform', `rotate(${(-leg).toFixed(2)} 118 380)`);
  const lj = 15 * w * Math.sin(ph + 1.4);
  $('jLegL').setAttribute('transform', `rotate(${lj.toFixed(2)} 62 400)`); $('jLegR').setAttribute('transform', `rotate(${(-lj).toFixed(2)} 128 400)`);
  $('shadowL').setAttribute('transform', `translate(${mx.toFixed(1)} ${dy.toFixed(1)})`); $('shadowR').setAttribute('transform', `translate(${jx.toFixed(1)} ${dy.toFixed(1)})`);
  // venue life
  [...$('crowd').children].forEach((g, i) => { const base = g.getAttribute('data-b') || g.getAttribute('transform'); g.setAttribute('data-b', base); g.setAttribute('transform', `${base} translate(${(8 * Math.sin(t * .9 + i * 1.7)).toFixed(1)} 0)`); });
  $('spots').setAttribute('opacity', (.85 + .15 * Math.sin(t * 3.1)).toFixed(2));
}

/* ====== S10 · end card ====== */
const TW = prepType($('word')), TT = prepType($('tag'));
let BTN = [600, 1063];
function s10(t) {
  const i = BK(t, C.icon10, C.icon10 + .5);
  tf($('icon10'), `scale(${i.toFixed(3)}) rotate(${(-12 * (1 - clamp(i))).toFixed(2)}deg)`);
  typeAt(TW, t, 'word', TY.tag[0] - .05); typeAt(TT, t, 'tag');
  [['btn1', 0], ['btn2', 1]].forEach(([id, k]) => {
    const p = BK(t, C.btn[k], C.btn[k] + .45), pr = id === 'btn1' ? 1 - .06 * bump(t, C.tapCta - .08, C.tapCta + .2) : 1;
    tf($(id), `translateY(${(40 * (1 - clamp(p))).toFixed(1)}px) scale(${((.7 + .3 * p) * pr).toFixed(3)})`); op($(id), clamp(p * 2));
  });
  $('btn1').style.boxShadow = `0 20px 40px rgba(47,107,255,.35),0 0 0 ${(18 * bump(t, C.tapCta, C.tapCta + .6)).toFixed(1)}px rgba(47,107,255,${(.25 * (1 - P(t, C.tapCta, C.tapCta + .6))).toFixed(2)})`;
  [['conf1', 0], ['conf2', .15]].forEach(([id, d]) => { const p = EO(t, C.conf + d, C.conf + d + .5); tf($(id), `translateY(${20 * (1 - p)}px)`); op($(id), p); });
  // cursor taps "Join the waitlist"
  const p = EO(t, 28.35, 28.85), out = EI(t, 29.3, 29.9);
  const cx = lerp(980, BTN[0], p) + 300 * out, cy = lerp(1900, BTN[1], p) + 500 * out;
  const cur = $('cur10'); cur.style.left = (cx - 30).toFixed(1) + 'px'; cur.style.top = (cy - 5).toFixed(1) + 'px';
  tf(cur, `scale(${(1 - .12 * bump(t, C.tapCta - .08, C.tapCta + .15)).toFixed(3)})`); cur.style.transformOrigin = '30px 5px';
  op(cur, t > 28.3 ? 1 : 0);
  // living waveform
  let d = 'M0 420 ';
  for (let x = 0; x <= 1080; x += 12) {
    const a = Math.exp(-(((x - 540) / 300) ** 2)) * (110 + 90 * Math.abs(Math.sin(x * .05 + t * 3) * Math.cos(x * .013 - t * 1.7)));
    d += `L${x} ${(380 - a * EO(t, 26.1, 26.9)).toFixed(1)} `;
  }
  $('wave').innerHTML = `<defs><linearGradient id="wg" x1="0" x2="1"><stop offset="0" stop-color="#8FA8FF"/><stop offset=".5" stop-color="#2F6BFF"/><stop offset="1" stop-color="#F9A7EF"/></linearGradient></defs><path d="${d} L1080 420 Z" fill="url(#wg)" opacity=".55"/>`;
}

/* =====================================================================
   RENDER
   ===================================================================== */
const UPD = { s1, s2, s3, s4, s5, s7, s8, s9, s10 };
function renderAt(t) {
  for (const id in UPD) {
    const v = inScene(id, t);
    SC[id].style.visibility = v ? 'visible' : 'hidden';
    if (v) UPD[id](t);
  }
  // white flashes: logo reveal → app, IRL → end card
  op($('flash'), Math.max(E(t, C.flash - .02, C.flash + .1) * (1 - E(t, C.flash + .1, C.flash + .45)),
    E(t, C.flash2 - .05, 26.0) * (1 - E(t, 26.0, 26.35))));
}
window.renderAt = renderAt;

(async function init() {
  await document.fonts.ready;
  await Promise.all([...document.fonts].map(f => f.load().catch(() => {})));
  await Promise.all([...document.images].map(i => i.decode().catch(() => {})));
  { const r = $('btn1').getBoundingClientRect(), s = $('stage').getBoundingClientRect(); BTN = [r.left - s.left + r.width * .42, r.top - s.top + r.height * .55]; }
  const render = /render/.test(location.search);
  if (render) { document.body.classList.add('render'); renderAt(0); window.READY = true; return; }
  const vp = $('viewport'), aud = $('aud'), scrub = $('scrub'), tc = $('tc'), btn = $('play');
  const fit = () => { const k = Math.min((innerHeight - 44) / H, innerWidth / W); vp.style.transform = `translateX(${-W * k / 2}px) scale(${k})`; };
  fit(); addEventListener('resize', fit);
  let playing = true, t0 = performance.now(), cur = 0;
  const startAudio = () => { try { aud.currentTime = cur; aud.play().catch(() => {}); } catch (e) {} };
  btn.onclick = () => { playing = !playing; btn.textContent = playing ? 'Pause' : 'Play'; if (playing) { t0 = performance.now() - cur * 1000; startAudio(); } else aud.pause(); };
  scrub.oninput = () => { cur = scrub.value / FPS; t0 = performance.now() - cur * 1000; if (playing) startAudio(); };
  document.addEventListener('click', e => { if (e.target.closest('#viewport')) startAudio(); }, { once: true });
  (function loop() {
    if (playing) { cur = (performance.now() - t0) / 1000; if (cur >= DUR) { cur = 0; t0 = performance.now(); startAudio(); } }
    renderAt(cur); scrub.value = Math.floor(cur * FPS); tc.textContent = cur.toFixed(2) + 's';
    requestAnimationFrame(loop);
  })();
})();
