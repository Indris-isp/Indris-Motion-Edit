/* ConfCrew — 30 s launch video · Option D · Color Block (1080×1920 @ 30 fps)
 * Client-approved storyboard, animated in the motion language of the reference:
 * panel wipes / iris / push-ins with motion blur, slide-up + typed headlines, counters, pops, taps.
 * Every frame is a pure function of time: window.renderAt(seconds). Cue times come from timeline.js.
 */
'use strict';
const FPS = TL.FPS, DUR = TL.DUR, C = TL.c, HEAD = TL.head;
const W = 1080, H = 1920, UI = 1.7026, PINK = '#F6A8EE', BLACK = '#0B0B0E', BLUE = '#2F6BFF', MAG = '#D43BF8';

/* ---------- math & easing ---------- */
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const lerp = (a, b, p) => a + (b - a) * p;
const P = (t, a, b) => clamp((t - a) / (b - a));
function bez(x1, y1, x2, y2) {
  const B = (u, a, b) => 3 * a * u * (1 - u) * (1 - u) + 3 * b * u * u * (1 - u) + u * u * u;
  return p => { if (p <= 0) return 0; if (p >= 1) return 1; let lo = 0, hi = 1, u = p;
    for (let i = 0; i < 24; i++) { u = (lo + hi) / 2; if (B(u, x1, x2) < p) lo = u; else hi = u; } return B(u, y1, y2); };
}
const IO = bez(.7, 0, .3, 1), OUT = bez(.16, 1, .3, 1), IN = bez(.6, 0, .9, .4);
const backOut = p => { const s = 2.0; p = clamp(p) - 1; return p * p * ((s + 1) * p + s) + 1; };
const E = (t, a, b) => IO(P(t, a, b)), EO = (t, a, b) => OUT(P(t, a, b)), EI = (t, a, b) => IN(P(t, a, b));
const BK = (t, a, b) => (t <= a ? 0 : backOut(P(t, a, b)));
const bump = (t, a, b) => (t > a && t < b ? Math.sin(Math.PI * P(t, a, b)) : 0);
const hash = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const $ = id => document.getElementById(id);
const tf = (e, s) => { e.style.transform = s; };
const op = (e, v) => { e.style.opacity = v; };
function el(tag, parent, css, html, cls) {
  const e = document.createElement(tag);
  if (cls) e.className = cls; if (css) e.style.cssText = css; if (html != null) e.innerHTML = html;
  parent.appendChild(e); return e;
}
const A = n => `../assets/${n}`;

/* ---------- motion blur (anisotropic SVG blur per element) ---------- */
const defs = $('defs');
function mb(e, bx, by) {
  if (!e._mb) {
    const id = 'mb' + Math.random().toString(36).slice(2, 8);
    defs.insertAdjacentHTML('beforeend', `<filter id="${id}" x="-15%" y="-15%" width="130%" height="130%" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="0 0"/></filter>`);
    e._mb = defs.lastElementChild.firstElementChild; e._mbId = id;
  }
  if (bx < .4 && by < .4) { e.style.filter = ''; return; }
  e._mb.setAttribute('stdDeviation', `${bx.toFixed(1)} ${by.toFixed(1)}`); e.style.filter = `url(#${e._mbId})`;
}

/* ---------- typewriter ---------- */
function prepType(e, caretColor) {
  const chars = [];
  (function walk(n) {
    for (const c of [...n.childNodes]) {
      if (c.nodeType === 3) {
        const f = document.createDocumentFragment();
        for (const ch of c.textContent) { const s = document.createElement('span'); s.textContent = ch; f.appendChild(s); chars.push(s); }
        c.replaceWith(f);
      } else if (c.nodeType === 1 && c.tagName !== 'BR') walk(c);
    }
  })(e);
  const caret = document.createElement('span'); caret.className = 'caret'; caret.style.background = caretColor || BLUE; e.appendChild(caret);
  return { chars, caret };
}
function typeAt(T, t, t0, per, hideAt) {
  const n = clamp(Math.floor((t - t0) / per) + 1, 0, T.chars.length);
  T.chars.forEach((c, i) => { c.style.visibility = i < n ? '' : 'hidden'; });
  if (n > 0) T.chars[n - 1].after(T.caret); else T.chars[0].before(T.caret);
  const tEnd = t0 + per * T.chars.length;
  let o = t < t0 - .25 ? 0 : t < tEnd + .15 ? 1 : (Math.floor((t - tEnd) * 2.6) % 2 === 0 ? 1 : 0);
  if (hideAt != null && t >= hideAt) o = 0;
  T.caret.style.opacity = o;
}

/* ---------- two-line headline: line 1 slides up word by word, line 2 types on ---------- */
function makeHead(parent, key, o) {
  const [l1, l2, t1, t2, per] = HEAD[key];
  const h = el('div', parent, `top:${o.top}px;${o.align === 'center' ? 'left:0;right:0;text-align:center' : `left:${o.left || 70}px`};font-size:${o.size || 108}px;${o.css || ''}`, null, 'hd');
  const a = el('div', h, `color:${o.c1}`, null, 'ln');
  const words = l1.split(' ').map((w, i) => { if (i) a.appendChild(document.createTextNode(' ')); return el('span', a, '', w, 'w'); });
  const b = el('div', h, `color:${o.c2}`, l2, 'ln');
  const T = prepType(b, o.c2);
  return { h, update(t) {
    words.forEach((w, i) => { const p = EO(t, t1 + i * .07, t1 + i * .07 + .5); tf(w, `translateY(${(110 * (1 - p)).toFixed(1)}%)`); });
    typeAt(T, t, t2, per);
  } };
}

/* ---------- phones (real ConfCrew UI inside) ---------- */
function phone(parent, shadow, screens, z = 10) {
  const wrap = el('div', parent, `position:absolute;left:0;top:0;width:700px;height:1473px;transform-origin:350px 736px;z-index:${z}`);
  const ph = el('div', wrap, `box-shadow:0 0 0 2px #4A4D57 inset,26px 26px 0 ${shadow}`, null, 'phone');
  const scr = el('div', ph, '', null, 'screen');
  const uis = screens.map(s => el('div', scr, '', s, 'ui'));
  return { wrap, scr, uis, set(cx, cy, s, r = 0, extra = '') { tf(wrap, `translate(${(cx - 350).toFixed(1)}px,${(cy - 736).toFixed(1)}px) ${extra} rotate(${r}deg) scale(${s})`); } };
}
const SB = t => `<div class="island"></div><div class="sb"><span>${t}</span><span><i class="bars"></i> <i class="batt"></i></span></div>`;
const AVB = (img, s) => typeof img === 'string' ? `<div class="av" style="width:${s}px;height:${s}px;background-image:url(${A(img)})"></div>`
  : `<div class="av ini" style="width:${s}px;height:${s}px;background:linear-gradient(135deg,${img[0]},${img[1]});font-size:${s * .35}px">${img[2]}</div>`;
const TABS = (on) => `<div style="position:absolute;bottom:0;left:0;right:0;height:78px;background:#0D0F15;border-top:1px solid var(--line);display:flex;justify-content:space-around;padding-top:12px;font-size:11px;color:var(--mut);text-align:center">${['🧭<br>Discover', '💬<br>Inbox', '👤<br>Profile'].map((s, i) => `<span style="${i === on ? 'color:#6E9BFF' : ''}">${s}</span>`).join('')}</div>`;
const SCR = {
  group: `${SB('9:43')}<div style="position:absolute;top:50px;left:0;right:0;height:62px;border-bottom:1px solid var(--line);display:flex;align-items:center;gap:12px;padding:0 16px;background:#191A20"><span style="color:#6E9BFF;font-size:26px">‹</span><div class="av ini" style="width:38px;height:38px;background:#2B2E38;font-size:18px">🎟️</div><div><div style="font-weight:600;font-size:16px">CES crew</div><div style="color:var(--mut);font-size:12.5px">1 member · you</div></div></div>
    <div style="position:absolute;top:136px;left:0;right:0;text-align:center;color:#6B6E78;font-size:12.5px">You created the group “CES crew”</div>
    <div style="position:absolute;right:16px;top:170px;background:#3A3F4C;border-radius:18px 18px 4px 18px;padding:10px 14px;font-size:15.5px">Who's coming to CES?? 👀</div>
    <div style="position:absolute;right:18px;top:218px;color:#7C808C;font-size:12.5px">Seen by no one</div>`,
  discover: `${SB('9:44')}<div style="position:absolute;top:62px;left:18px;color:var(--mut);font-size:13px;font-weight:600">Upcoming</div><div style="position:absolute;top:78px;left:18px;font-size:32px;font-weight:800">Discover</div>
    <div class="av" style="position:absolute;top:66px;right:18px;width:40px;height:40px;background-image:url(${A('maya.jpg')})"></div>
    <div style="position:absolute;top:130px;left:18px;right:18px;height:42px;border-radius:14px;background:#1A1C23;border:1px solid #2A2C34;color:#6B6E78;display:flex;align-items:center;padding-left:14px">Search conferences</div>
    <div style="position:absolute;top:186px;left:18px;display:flex;gap:8px"><span class="chip" style="background:var(--blue);border-color:var(--blue)">Any time</span><span class="chip">Next 30 days</span><span class="chip">Next 3 months</span></div>
    <div class="cesCard" style="position:absolute;top:238px;left:18px;right:18px;border-radius:18px;overflow:hidden;background:#181A21">
      <div style="height:118px;background:#F2F3F7;position:relative"><span style="position:absolute;left:10px;top:10px;background:#fff;color:#111;border-radius:999px;padding:4px 10px;font-size:12px;font-weight:600">Consumer Tech</span><span style="position:absolute;right:10px;top:10px;background:#6B6E78;color:#fff;border-radius:999px;padding:4px 10px;font-size:12px;font-weight:700">JAN</span>
      <div style="position:absolute;left:50%;top:14px;margin-left:-45px;width:90px;height:90px;background:url(${A('ces.jpg')}) center/cover"></div></div>
      <div style="padding:12px 14px"><div style="font-size:19px;font-weight:700">CES 2027</div><div style="color:var(--mut);font-size:13px;margin-top:4px">Jan 6–9 · Las Vegas, NV</div>
      <div style="display:flex;justify-content:space-between;margin-top:10px;font-size:13px;color:var(--mut)"><span>33 going</span><span style="background:var(--solo-bg);color:var(--solo-tx);border-radius:999px;padding:2px 10px;font-weight:600">● 17 solo</span></div></div></div>
    <div style="position:absolute;top:470px;left:18px;right:18px;border-radius:18px;overflow:hidden;background:#181A21"><div style="height:118px;background:#F2F3F7;position:relative"><span style="position:absolute;left:10px;top:10px;background:#fff;color:#111;border-radius:999px;padding:4px 10px;font-size:12px;font-weight:600">Creator Economy</span>
      <div style="position:absolute;left:50%;top:14px;margin-left:-45px;width:90px;height:90px;background:url(${A('creator.jpg')}) center/cover"></div></div>
      <div style="padding:12px 14px"><div style="font-size:19px;font-weight:700">Creator Economy Live West 2027</div><div style="color:var(--mut);font-size:13px;margin-top:4px">Jan 27–28 · Las Vegas, NV</div></div></div>${TABS(0)}`,
  event: null,   // built below (long list)
  profileJohn: `<div style="position:absolute;left:0;right:0;top:44px;bottom:0;background:#121318;border-radius:22px 22px 0 0;border-top:1px solid #2A2C34">
    <div style="position:absolute;left:50%;top:8px;width:70px;height:5px;margin-left:-35px;border-radius:3px;background:#3A3C44"></div><div style="position:absolute;right:18px;top:22px;color:#6E9BFF;font-weight:600;font-size:16px">Done</div>
    <div class="av" style="position:absolute;left:50%;top:48px;width:104px;height:104px;margin-left:-52px;background-image:url(${A('john.jpg')})"></div>
    <div style="position:absolute;left:0;right:0;top:166px;text-align:center;font-size:24px;font-weight:700">John Jones <span class="solo">SOLO</span></div>
    <div style="position:absolute;left:0;right:0;top:204px;text-align:center;color:var(--mut);font-size:14px">Program Manager · Data &amp; Analytics</div>
    <div style="position:absolute;left:0;right:0;top:226px;text-align:center;color:#6B6E78;font-size:12.5px">Chicago</div>
    <div style="position:absolute;left:28px;right:28px;top:252px;text-align:center;font-size:15px;line-height:1.4">I manage programs haha Always down for a coffee chat</div>
    <div style="position:absolute;left:18px;right:18px;top:312px;display:flex;flex-wrap:wrap;gap:7px;justify-content:center"><span class="chip">AI</span><span class="chip">Startups</span><span class="chip">Design</span><span class="chip">Creator Economy</span><span class="chip">Mobility</span></div>
    <div style="position:absolute;left:0;right:0;top:412px;text-align:center;color:var(--mut);font-size:12px;font-weight:700;letter-spacing:.08em">OPEN TO</div>
    <div style="position:absolute;left:18px;right:18px;top:434px;display:flex;gap:7px;justify-content:center"><span class="chip" style="background:var(--solo-bg);color:var(--solo-tx);border-color:transparent">Just meeting people</span><span class="chip" style="background:var(--solo-bg);color:var(--solo-tx);border-color:transparent">Cofounder</span></div>
    <div style="position:absolute;left:18px;right:18px;top:488px;border-radius:16px;border:1px solid #2A2C34;background:#181A21;padding:12px 14px"><div style="color:var(--mut);font-size:11.5px;font-weight:700;letter-spacing:.08em">ALSO GOING TO</div><div style="font-size:14px;margin-top:5px">Invest Fest 2027 · Aug 27</div></div>
    <div class="msgBtn" style="position:absolute;left:18px;right:18px;top:578px;height:52px;border-radius:26px;background:var(--blue);display:flex;align-items:center;justify-content:center;font-weight:600;font-size:18px">Message</div></div>${SB('9:45')}`,
  chat: `${SB('9:45')}<div style="position:absolute;top:50px;left:0;right:0;height:64px;border-bottom:1px solid var(--line);display:flex;align-items:center;gap:12px;padding:0 14px;background:#171A21"><span style="color:#6E9BFF;font-size:26px">‹</span><div class="av" style="width:38px;height:38px;background-image:url(${A('john.jpg')})"></div>
    <div><div style="font-weight:600;font-size:17px">John Jones <span class="solo" style="font-size:9.5px">SOLO</span></div><div style="color:var(--mut);font-size:12.5px">Program Manager · Data &amp; Analytics</div></div></div>
    <div style="position:absolute;top:132px;left:0;right:0;text-align:center;color:#6B6E78;font-size:12px">Both going solo to <b style="color:#C8CAD2">CES 2027</b></div>
    <div class="myB" style="position:absolute;right:14px;top:168px;width:262px;background:var(--bubble);border-radius:20px 20px 6px 20px;padding:12px 15px 8px;font-size:16px;line-height:1.35;transform-origin:100% 100%">Hey! Going solo to CES too — want to meet at the entrance?<div style="text-align:right;font-size:11.5px;color:rgba(255,255,255,.7);margin-top:4px">9:45 AM</div></div>
    <div class="heart" style="position:absolute;right:20px;top:262px;background:#1E2028;border:1px solid var(--line);border-radius:999px;padding:2px 8px;font-size:13px">❤️ 1</div>
    <div class="dots" style="position:absolute;left:14px;top:300px;background:#1C1D23;border:1px solid var(--line);border-radius:20px 20px 20px 6px;padding:14px 16px;display:flex;gap:5px"><i style="width:8px;height:8px;border-radius:50%;background:#8A8D96"></i><i style="width:8px;height:8px;border-radius:50%;background:#8A8D96"></i><i style="width:8px;height:8px;border-radius:50%;background:#8A8D96"></i></div>
    <div class="rpB" style="position:absolute;left:14px;top:300px;background:#1C1D23;border:1px solid var(--line);border-radius:20px 20px 20px 6px;padding:12px 15px 8px;font-size:16px;transform-origin:0 100%">Yes! 10am?<div style="text-align:right;font-size:11.5px;color:var(--mut);margin-top:4px">9:46 AM</div></div>
    <div style="position:absolute;bottom:0;left:0;right:0;height:92px;border-top:1px solid var(--line);background:#0E1016;display:flex;gap:10px;align-items:flex-start;padding:12px">
      <div style="width:44px;height:44px;border-radius:50%;background:#1A1C23;border:1px solid #2A2C34;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:12.5px;color:#C8CAD2;flex:none">GIF</div>
      <div style="flex:1;min-width:0;height:44px;border-radius:22px;background:#13151B;border:1px solid #2A2C34;display:flex;align-items:center;padding:0 14px;overflow:hidden"><span class="inTxt" style="white-space:nowrap;font-size:15px"></span><span class="inCur" style="flex:none;width:2px;height:20px;background:#6E9BFF;margin-left:1px"></span><span class="inPh" style="color:#6B6E78">Message</span></div>
      <div class="sendB" style="width:44px;height:44px;border-radius:50%;background:#2A2C34;display:flex;align-items:center;justify-content:center;font-size:19px;flex:none">↑</div></div>`,
  inbox: `${SB('11:54')}<div style="position:absolute;top:66px;left:18px;font-size:34px;font-weight:800">Inbox</div><div style="position:absolute;top:120px;left:18px;color:var(--mut);font-size:12px;font-weight:700;letter-spacing:.08em">CONVERSATIONS</div>
    <div style="position:absolute;top:146px;left:18px;right:18px">${[
      [AVB('john.jpg', 50), 'John Jones', 'Let’s meet in the lobby!', 'now', 0], [AVB('reginald.jpg', 50), 'Reginald Jones', '<b style="color:#fff">Hey</b>', '1d', 1],
      [`<div class="av" style="width:50px;height:50px;border-radius:12px;background:#E85D75;display:flex;align-items:center;justify-content:center;font-weight:800">IF</div>`, 'Invest Fest 2027', '<span style="color:#6E9BFF">Room</span> · I’m getting there a day before.', '3d', 0],
      [`<div class="av" style="width:50px;height:50px;border-radius:12px;background:#fff;color:#4285F4;display:flex;align-items:center;justify-content:center;font-weight:800">I/O</div>`, 'Google I/O 2027', '<span style="color:#6E9BFF">Room</span> · Be the first to post', '', 0],
      [`<div class="av" style="width:50px;height:50px;border-radius:12px;background:#fff;color:#111;display:flex;align-items:center;justify-content:center;font-weight:800">re:</div>`, 'AWS re:Invent 2026', '<span style="color:#6E9BFF">Room</span> · Be the first to post', '', 0],
      [`<div class="av" style="width:50px;height:50px;border-radius:12px;background:url(${A('ces.jpg')}) center/cover"></div>`, 'CES 2027', '<span style="color:#6E9BFF">Room</span> · Be the first to post', '', 0]]
      .map(([a, n, m, tm, b]) => `<div style="display:flex;gap:12px;align-items:center;height:62px;margin-bottom:6px">${a}<div style="flex:1;min-width:0"><div style="font-weight:600;font-size:16px">${n}</div><div style="color:var(--mut);font-size:13.5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">${m}</div></div><div style="text-align:right;font-size:12px;color:${b ? '#6E9BFF' : 'var(--mut)'}">${tm}${b ? '<div style="margin-top:4px;width:20px;height:20px;border-radius:50%;background:var(--blue);color:#fff;display:flex;align-items:center;justify-content:center;font-size:11px;margin-left:auto">1</div>' : ''}</div></div>`).join('')}</div>${TABS(1)}`,
  profileMaya: `${SB('11:54')}<div style="position:absolute;top:66px;left:18px;font-size:34px;font-weight:800">Profile</div><div style="position:absolute;top:76px;right:18px;color:#6E9BFF;font-size:17px">Edit</div>
    <div class="av" style="position:absolute;left:50%;top:118px;width:96px;height:96px;margin-left:-48px;background-image:url(${A('maya.jpg')})"></div>
    <div style="position:absolute;left:0;right:0;top:226px;text-align:center;font-size:23px;font-weight:700">Maya Johnson</div>
    <div style="position:absolute;left:0;right:0;top:260px;text-align:center;color:var(--mut);font-size:14px">Software Engineer · Technology · Chicago</div>
    <div style="position:absolute;left:24px;right:24px;top:288px;text-align:center;font-size:14.5px;line-height:1.4">PM by day, hackathon judge by weekend. Always down for a coffee walk.</div>
    <div style="position:absolute;left:12px;right:12px;top:346px;display:flex;gap:7px;justify-content:center"><span class="chip">AI</span><span class="chip">Product</span><span class="chip">Startups</span><span class="chip">Networking</span></div>
    <div style="position:absolute;left:18px;top:410px;font-size:20px;font-weight:700">My conferences</div><div style="position:absolute;right:18px;top:414px;color:#6E9BFF;font-size:15px">+ Add</div>
    ${[['CES 2027', 'Jan 6–9 · Las Vegas, NV', 1], ['Google I/O 2027', 'May 18–19 · Mountain View, CA', 0]].map(([n, d, on], i) => `<div style="position:absolute;left:18px;right:18px;top:${446 + i * 104}px;height:92px;border-radius:16px;background:#181A21;border:1px solid #2A2C34;padding:12px 14px">
      <div style="font-size:17px;font-weight:700">${n} <span style="color:#6E9BFF">›</span>${on ? '<span class="solo" style="float:right">SOLO</span>' : ''}</div><div style="color:var(--mut);font-size:12.5px;margin-top:4px">${d}</div>
      <div style="display:flex;align-items:center;gap:8px;margin-top:8px;font-size:13px"><span style="width:46px;height:26px;border-radius:999px;background:${on ? MAG : '#3A3C44'};position:relative"><span style="position:absolute;${on ? 'right' : 'left'}:3px;top:3px;width:20px;height:20px;border-radius:50%;background:#fff"></span></span>Going solo<span style="margin-left:auto;color:#F87171">Leave</span></div></div>`).join('')}${TABS(2)}`,
};
const PEOPLE = [['john.jpg', 'John Jones', 'Program Manager · Data & Analytics', 1], ['reginald.jpg', 'Reginald Jones', 'Founder of ConfCrew · Technology', 0],
  ['melissa.jpg', 'Melissa Chen', 'VP of Product · Smart Home & IoT', 0], ['daniel.jpg', 'Daniel Brooks', 'Director of Innovation · Consumer', 0],
  [['#F59E0B', '#EF4444', 'PS'], 'Priya Shah', 'UX Researcher · Fintech', 1], [['#22D3EE', '#3B82F6', 'ML'], 'Marcus Lee', 'Hardware Engineer · Wearables', 1],
  [['#A78BFA', '#EC4899', 'SA'], 'Sofia Alvarez', 'Content Creator · Smart Home', 1], [['#34D399', '#0EA5E9', 'JK'], 'Jordan Kim', 'Data Scientist · Mobility', 1],
  [['#FB7185', '#F97316', 'AO'], 'Amara Okafor', 'Founder · HealthTech', 0], [['#60A5FA', '#6366F1', 'TN'], 'Tom Nguyen', 'Product Designer · Gaming', 1]];
SCR.event = `<div class="evScroll" style="position:absolute;left:0;top:0;width:390px">
  <div style="position:relative;height:150px;background:linear-gradient(180deg,#24489F,#181F32)"><div style="position:absolute;left:18px;top:62px;width:72px;height:72px;border-radius:10px;background:url(${A('ces.jpg')}) center/cover"></div>
  <div style="position:absolute;left:104px;top:68px;font-weight:800;font-size:24px">CES 2027</div><div style="position:absolute;left:104px;top:102px;color:rgba(255,255,255,.8);font-size:14px">Jan 6–9 · Las Vegas, NV</div></div>
  <div style="margin:14px 18px 0;display:flex;gap:10px"><div style="flex:1;height:46px;border-radius:23px;background:var(--blue);display:flex;align-items:center;justify-content:center;font-weight:600">Open conference room</div></div>
  <div style="margin:16px 18px 0;display:flex;justify-content:space-between;align-items:baseline"><div style="font-weight:700;font-size:21px">Who's going</div><div style="font-size:13.5px;color:#C8CAD2">33 going · <span style="color:var(--mag)">17 solo</span></div></div>
  <div style="margin:12px 18px 0">${PEOPLE.map(([i, n, r, s]) => `<div class="row">${AVB(i, 46)}<div style="flex:1;min-width:0"><div class="nm">${n}${s ? '<span class="solo">SOLO</span>' : ''}</div><div class="rl">${r}</div></div><div class="msgbtn">Message</div></div>`).join('')}</div></div>${SB('9:44')}`;

/* ---------- tap ripple + hand cursor ---------- */
function tapFx(parent, color = '#fff', z = 60) {
  const rings = [0, 1, 2].map(() => el('div', parent, `position:absolute;left:0;top:0;border-radius:50%;pointer-events:none;z-index:${z};opacity:0`));
  return (x, y, t, t0, size = 1) => rings.forEach((r, i) => {
    const p = P(t, t0 + i * .05 - .05, t0 + i * .05 + .5), d = (i === 2 ? 70 : 120 + i * 60) * size * (i === 2 ? 1 - .2 * bump(t, t0 - .1, t0 + .15) : .5 + .7 * OUT(p));
    r.style.cssText += `;left:${x - d / 2}px;top:${y - d / 2}px;width:${d}px;height:${d}px;` + (i === 2 ? `background:${color};opacity:${(p > 0 && p < 1 ? .45 * Math.sin(Math.PI * p) : 0).toFixed(3)}` : `border:4px solid ${color};opacity:${(p > 0 && p < 1 ? 1 - p : 0).toFixed(3)}`);
  });
}
function hand(parent, z = 80) {
  const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  s.setAttribute('width', 100); s.setAttribute('height', 120); s.innerHTML = '<use href="#hand"/>';
  s.style.cssText = `position:absolute;left:0;top:0;z-index:${z};transform-origin:32px 5px;filter:drop-shadow(8px 8px 0 ${BLACK})`;
  parent.appendChild(s);
  return (x, y, pr = 1, o = 1) => { s.style.left = (x - 32).toFixed(1) + 'px'; s.style.top = (y - 5).toFixed(1) + 'px'; tf(s, `scale(${pr.toFixed(3)})`); op(s, o); };
}
function path(keys, t) {   // keyframed 2D path [[t,x,y],...]
  if (t <= keys[0][0]) return keys[0].slice(1);
  for (let i = 0; i < keys.length - 1; i++) { const [a, x0, y0] = keys[i], [b, x1, y1] = keys[i + 1]; if (t < b) { const p = IO(P(t, a, b)); return [lerp(x0, x1, p), lerp(y0, y1, p)]; } }
  return keys[keys.length - 1].slice(1);
}
/* the ConfCrew mark as live strokes (so the arcs can draw on) */
function logoSVG(parent, size, css = '') {
  const d = el('div', parent, `position:absolute;width:${size}px;height:${size}px;${css}`);
  d.innerHTML = `<svg viewBox="180 130 700 760" width="${size}" height="${size}"><path d="M784.2 289.8 A313.5 313.5 0 1 0 784.2 733.2" stroke="#fff" stroke-width="94" stroke-linecap="round" fill="none" pathLength="1"/><path d="M665.7 408.3 A146 146 0 1 0 665.7 614.7" stroke="${PINK}" stroke-width="93" stroke-linecap="round" fill="none" pathLength="1"/></svg>`;
  const [w, p] = d.querySelectorAll('path');
  return { d, draw(a, b) { w.setAttribute('stroke-dasharray', `${a.toFixed(4)} 1.001`); w.style.visibility = a > .003 ? '' : 'hidden'; p.setAttribute('stroke-dasharray', `${b.toFixed(4)} 1.001`); p.style.visibility = b > .003 ? '' : 'hidden'; } };
}
function appIcon(parent, size, shadow = BLACK, border = 'none') {
  const box = el('div', parent, `position:absolute;left:0;top:0;width:${size}px;height:${size}px;border-radius:${size * .24}px;background:${BLUE};border:${border};box-shadow:${size * .07}px ${size * .07}px 0 ${shadow};box-sizing:border-box`);
  const L = logoSVG(box, size * .66, `left:50%;top:50%;margin:${-size * .33}px 0 0 ${-size * .33}px`);
  return { box, L, set(cx, cy, s, r = 0) { tf(box, `translate(${(cx - size / 2).toFixed(1)}px,${(cy - size / 2).toFixed(1)}px) rotate(${r}deg) scale(${s.toFixed(3)})`); } };
}

/* =====================================================================
   SHOTS
   ===================================================================== */
const SC = {}; TL.shots.forEach(([id]) => { SC[id] = $(id); });
const UPD = {};
// how long each scene stays on screen (incoming transitions overlap the previous shot)
const WIN = { s1: [0, 3.05], s2: [2.7, 7.15], s3: [6.7, 10.1], s4: [9.75, 14.1], s5: [13.75, 17.1], s6: [16.75, 21.15], s7: [20.7, 24.1], s8: [23.75, 27.1], s9: [26.75, 30.1] };

/* ---------- 1 · THE TICKET (pink) ---------- */
{
  const S = SC.s1;
  const bits = [...Array(12)].map((_, i) => {
    const k = i % 4, sz = 22 + hash(i) * 26, col = [BLACK, BLUE, '#fff', BLACK][i % 4];
    const e = el('div', S, `position:absolute;left:${(hash(i + 3) * 1000 + 20).toFixed(0)}px;top:${(((y => (y > 1250 && y < 1850 ? y - 800 : y))(hash(i + 9) * 1750 + 60)) % 1880).toFixed(0)}px;width:${sz}px;height:${sz}px;background:${k === 2 ? 'none' : col};border:${k === 2 ? `6px solid ${col}` : 'none'};border-radius:${k === 1 ? '4px' : '50%'};opacity:0`);
    return e;
  });
  const stage3d = el('div', S, 'position:absolute;left:0;top:0;width:1080px;height:1920px;perspective:1500px;perspective-origin:540px 780px');
  const tk = el('div', stage3d, `position:absolute;left:210px;top:600px;width:660px;height:390px;border-radius:36px;background:${BLUE};box-shadow:22px 22px 0 ${BLACK};overflow:hidden;transform-style:preserve-3d`, `
    <div style="position:absolute;left:48px;top:44px;font-size:22px;font-weight:700;letter-spacing:.24em;color:rgba(255,255,255,.75)">ADMIT ONE</div>
    <div style="position:absolute;left:40px;top:72px;font-size:200px;font-weight:800;letter-spacing:-.06em;color:#fff;line-height:1">CES</div>
    <div style="position:absolute;left:50px;top:300px;font-size:27px;font-weight:600;color:rgba(255,255,255,.85)">Ticket · Las Vegas · Jan 6–9</div>
    <div style="position:absolute;left:500px;top:0;bottom:0;width:0;border-left:5px dashed rgba(255,255,255,.45)"></div>
    <div style="position:absolute;left:474px;top:-26px;width:52px;height:52px;border-radius:50%;background:${PINK}"></div><div style="position:absolute;left:474px;bottom:-26px;width:52px;height:52px;border-radius:50%;background:${PINK}"></div>
    <div style="position:absolute;left:520px;top:195px;width:140px;transform:translateY(-50%) rotate(-90deg);text-align:center;font-size:30px;font-weight:800;letter-spacing:.08em;color:#fff;white-space:nowrap">CES 2027</div>
    <div class="sheen" style="position:absolute;top:-50%;left:0;width:180px;height:200%;background:linear-gradient(90deg,rgba(255,255,255,0),rgba(255,255,255,.45),rgba(255,255,255,0));transform:rotate(18deg)"></div>`);
  const sheen = tk.querySelector('.sheen');
  const nt = el('div', S, `position:absolute;left:150px;top:1100px;width:780px;height:132px;border-radius:30px;background:${BLACK};color:#fff;box-shadow:14px 14px 0 ${BLUE};display:flex;align-items:center;gap:24px;padding:0 30px;z-index:20`,
    `<div style="width:76px;height:76px;border-radius:20px;background:${BLUE};display:flex;align-items:center;justify-content:center;font-size:40px;font-weight:800">✓</div>
     <div style="flex:1"><div style="font-size:34px;font-weight:800;letter-spacing:-.02em">Ticket confirmed</div><div style="font-size:25px;color:#9A9CA5;margin-top:4px">Your CES badge is ready</div></div><div style="font-size:22px;color:#9A9CA5;align-self:flex-start;margin-top:30px">now</div>`);
  const hd = makeHead(S, 'h1', { top: 1400, c1: BLACK, c2: BLUE, size: 124 });
  UPD.s1 = t => {
    bits.forEach((b, i) => { const p = BK(t, .1 + i * .04, .5 + i * .04); tf(b, `translateY(${(-40 * t * (.5 + hash(i))).toFixed(1)}px) rotate(${(t * 60 * (hash(i + 1) - .5)).toFixed(1)}deg) scale(${p.toFixed(3)})`); op(b, clamp(p)); });
    const a = BK(t, C.ticket, C.ticket + .6);
    tf(tk, `translateY(${(-60 * (1 - a) + 16 * Math.sin(t * 1.6)).toFixed(1)}px) rotateX(${(14 + 6 * Math.sin(t * 1.1)).toFixed(2)}deg) rotateY(${(-20 + 12 * Math.sin(t * .9)).toFixed(2)}deg) rotateZ(${(-9 + 2 * Math.sin(t * .7)).toFixed(2)}deg) scale(${(.55 + .45 * a).toFixed(3)})`);
    op(tk, clamp(a * 3));
    tf(sheen, `translateX(${lerp(-300, 900, E(t, C.sheen[0], C.sheen[1])).toFixed(1)}px) rotate(18deg)`);
    const n = BK(t, C.notif, C.notif + .5);
    tf(nt, `translateY(${(-260 * (1 - n)).toFixed(1)}px) rotate(${(2 * (1 - clamp(n))).toFixed(2)}deg) scale(${(.85 + .15 * n).toFixed(3)})`); op(nt, clamp(n * 3));
    hd.update(t);
    // exit: content lifts as the black panel wipes up
    const x = EI(t, 2.72, 3.05); tf(S, `translateY(${(-260 * x).toFixed(1)}px)`); mb(S, 0, 40 * x);
  };
}

/* ---------- 2 · THE EMPTY CHAT (black) ---------- */
{
  const S = SC.s2;
  const zero = el('div', S, `position:absolute;left:0;right:0;top:470px;text-align:center;font-size:1000px;font-weight:800;line-height:1;letter-spacing:-.06em;color:transparent;-webkit-text-stroke:5px rgba(255,255,255,.24)`, '0');
  const rep = el('div', S, 'position:absolute;left:0;right:0;top:1430px;text-align:center;font-size:32px;font-weight:700;letter-spacing:.6em;color:rgba(255,255,255,.55);padding-left:.6em', 'REPLIES');
  const bub = el('div', S, `position:absolute;left:150px;top:930px;z-index:20;background:${BLUE};color:#fff;font-size:40px;font-weight:700;letter-spacing:-.02em;padding:30px 40px;border-radius:40px 40px 40px 12px;box-shadow:14px 14px 0 ${PINK};transform-origin:0 100%`, 'Anyone else heading to CES?');
  const seen = el('div', S, 'position:absolute;right:150px;top:1080px;z-index:20;font-size:26px;font-weight:600;color:rgba(255,255,255,.6)', 'Seen by no one');
  const ph = phone(S, BLUE, [SCR.group]);
  const hd = makeHead(S, 'h2', { top: 150, c1: '#fff', c2: PINK, size: 112 });
  UPD.s2 = t => {
    const w = E(t, 2.7, 3.05);   // hard-edged wipe up from the bottom, slight slant
    const y = 1920 * (1 - w);
    S.style.clipPath = w >= 1 ? '' : `polygon(0 ${y + 90}px,100% ${y - 90}px,100% 100%,0 100%)`;
    // slot-roll to 0
    const [r0, r1] = C.roll, p = P(t, r0, r1);
    const seq = [9, 8, 7, 6, 5, 4, 3, 2, 1, 0], k = Math.min(9, Math.floor(OUT(p) * 10));
    zero.textContent = String(t < r0 ? 9 : seq[k]);
    const settle = BK(t, r1, r1 + .45);
    const frac = (OUT(p) * 10) % 1;
    tf(zero, `translateY(${(t < r1 ? -40 * (1 - frac) : 0).toFixed(1)}px) scale(${(t < r1 ? 1 : 1.18 - .18 * settle + .02 * Math.sin(t)).toFixed(3)})`);
    mb(zero, 0, t < r1 ? 14 * (1 - p) : 0);
    op(zero, E(t, 3.0, 3.3)); op(rep, E(t, r1 - .1, r1 + .3));
    const b = BK(t, C.bubble, C.bubble + .5);
    tf(bub, `rotate(${(-4 - 6 * (1 - clamp(b))).toFixed(2)}deg) scale(${b.toFixed(3)})`); op(bub, clamp(b * 3));
    op(seen, E(t, C.seen, C.seen + .3));
    const pp = EO(t, C.phone2, C.phone2 + .6);
    ph.set(540, lerp(2700, 2160, pp) + 10 * Math.sin(t * 1.2), .78, 3);
    hd.update(t);
    // the bubble drifts, the camera pushes in on the empty chat
    tf(S, `scale(${(1 + .035 * E(t, 3.5, 7)).toFixed(4)})`); S.style.transformOrigin = '540px 1000px';
  };
}

/* ---------- 3 · OPEN CONFCREW (blue) ---------- */
{
  const S = SC.s3;
  const icon = appIcon(S, 250, BLACK, '8px solid #fff');
  const tapI = tapFx(S, '#fff');
  const hd = makeHead(S, 'h3', { top: 650, c1: '#fff', c2: PINK, size: 150, align: 'center' });
  const ph = phone(S, BLACK, [SCR.discover]);
  const card = ph.uis[0].querySelector('.cesCard');
  const tapC = tapFx(ph.scr, '#fff');
  UPD.s3 = t => {
    const r = EI(t, C.iris3[0], C.iris3[1]) * 2300;   // iris out of the chat bubble
    S.style.clipPath = t >= C.iris3[1] ? '' : `circle(${r.toFixed(0)}px at 540px 1010px)`;
    const ip = BK(t, C.icon3, C.icon3 + .55), press = 1 - .1 * bump(t, C.tapIcon - .05, C.tapIcon + .2);
    icon.set(540, 420 + 8 * Math.sin(t * 2), ip * press, -14 * (1 - clamp(ip)));
    icon.L.draw(E(t, C.icon3 + .1, C.icon3 + .6), E(t, C.icon3 + .35, C.icon3 + .8));
    tapI(540, 420, t, C.tapIcon, 1.6);
    hd.update(t);
    const pp = EO(t, C.phone3[0], C.phone3[1]);
    ph.set(540, lerp(2600, 1760, pp), .85, -2 * (1 - pp));
    const g = bump(t, C.tapCes - .05, C.tapCes + .6);
    card.style.boxShadow = `0 0 0 ${2.5 * g}px #fff,0 0 ${30 * g}px rgba(255,255,255,${.5 * g})`;
    tapC(332, 562, t, C.tapCes);
    // push into the app: zoom into the CES card
    const z = EI(t, C.push[0], C.push[1] + .05);
    S.style.transformOrigin = '540px 1650px';
    tf(S, `scale(${(1 + 3.2 * z).toFixed(3)})`); mb(S, 0, 0);
    S.style.filter = z > .05 ? `blur(${(8 * z).toFixed(1)}px)` : (t >= C.iris3[1] ? '' : S.style.filter);
  };
}

/* ---------- 4 · SEE WHO'S ATTENDING (black) ---------- */
{
  const S = SC.s4;
  const grid = el('div', S, 'position:absolute;inset:0');
  const PH = ['john.jpg', 'melissa.jpg', 'daniel.jpg', 'reginald.jpg', 'maya.jpg'];
  const COL = [['#F59E0B', '#EF4444'], ['#22D3EE', '#3B82F6'], ['#A78BFA', '#EC4899'], ['#34D399', '#0EA5E9'], ['#FB7185', '#F97316']];
  const dots = [];
  for (let r = 0; r < 11; r++) for (let c = 0; c < 8; c++) {
    const x = c * 140 + (r % 2 ? 70 : 0) + 10, y = r * 140 + 430, n = r * 8 + c, solo = hash(n * 3.1) < .3;
    const d = el('div', grid, `position:absolute;left:${x}px;top:${y}px;width:104px;height:104px;border-radius:50%;border:3px solid #26262E`);
    let f = null;
    if (solo) {
      const pic = hash(n + 50) < .35 ? PH[n % PH.length] : null, cc = COL[n % COL.length];
      f = el('div', d, `position:absolute;inset:-3px;border-radius:50%;background:${pic ? `url(${A(pic)}) center/cover` : `linear-gradient(135deg,${cc[0]},${cc[1]})`};box-shadow:0 0 0 5px ${BLACK},0 0 0 10px ${PINK};opacity:0`);
    }
    dots.push({ d, f, dist: Math.hypot(x + 52 - 540, y + 52 - 1100) });
  }
  const ph = phone(S, BLUE, [SCR.event]);
  const scroll = ph.uis[0].querySelector('.evScroll');
  const big = el('div', S, `position:absolute;left:610px;top:640px;z-index:30;font-size:360px;font-weight:800;letter-spacing:-.07em;line-height:1;color:${PINK};text-shadow:16px 16px 0 ${BLUE}`, '0');
  const bigL = el('div', S, 'position:absolute;left:640px;top:1000px;z-index:30;font-size:34px;font-weight:800;letter-spacing:.3em;color:#fff', 'GOING SOLO');
  const tog = el('div', S, `position:absolute;left:0;top:0;z-index:35;width:460px;height:120px;border-radius:28px;background:${BLACK};border:4px solid #fff;box-shadow:14px 14px 0 ${BLUE};display:flex;align-items:center;justify-content:space-between;padding:0 28px;color:#fff;font-size:38px;font-weight:700`,
    `Going solo<span class="tt" style="width:110px;height:62px;border-radius:999px;background:#3A3C44;position:relative"><span class="tk" style="position:absolute;left:6px;top:6px;width:50px;height:50px;border-radius:50%;background:#fff"></span></span>`);
  const tt = tog.querySelector('.tt'), tk = tog.querySelector('.tk');
  const att = el('div', S, `position:absolute;left:0;top:0;z-index:36;width:600px;height:130px;border-radius:28px;background:${BLACK};border:4px solid #fff;box-shadow:14px 14px 0 ${BLUE};display:flex;align-items:center;gap:22px;padding:0 24px;color:#fff`,
    `${AVB('john.jpg', 84)}<div style="flex:1"><div style="font-size:34px;font-weight:800;letter-spacing:-.02em">John Jones <span style="font-size:18px;letter-spacing:.06em;background:${PINK};color:${BLACK};padding:4px 12px;border-radius:999px;vertical-align:middle">SOLO</span></div><div style="font-size:22px;color:#9A9CA5;margin-top:4px">Program Manager · Chicago</div></div><span style="font-size:22px;font-weight:700;border:3px solid #fff;border-radius:999px;padding:10px 18px">Message</span>`);
  const tapT = tapFx(S, '#fff', 70);
  const hd = makeHead(S, 'h4', { top: 150, c1: '#fff', c2: PINK, size: 100 });
  UPD.s4 = t => {
    op(S, E(t, 9.78, 10.02));
    const ins = EO(t, 9.8, 10.5);
    tf(S, `scale(${lerp(1.25, 1, ins).toFixed(4)})`); S.style.transformOrigin = '540px 1100px';
    const lift = EO(t, 10.0, 10.6);
    ph.set(330, lerp(1600, 1320, lift), .74, -7, `perspective(2000px) rotateY(${(16 - 4 * Math.sin(t)).toFixed(2)}deg)`);
    tf(scroll, `translateY(${(-150 * E(t, 10.3, 13.6)).toFixed(1)}px)`);
    // faces light up
    for (const o of dots) {
      op(o.d, .4 + .6 * E(t, 9.9 + o.dist / 2000, 10.4 + o.dist / 2000));
      if (o.f) { const t0 = C.faces + o.dist / 1300 * .7, q = BK(t, t0, t0 + .35); op(o.f, clamp(q * 2)); tf(o.f, `scale(${(.5 + .5 * q).toFixed(3)})`); }
    }
    // breakout cards
    const tg = BK(t, C.togCard, C.togCard + .55);
    tf(tog, `translate(${lerp(250, 520, tg).toFixed(1)}px,${lerp(1250, 1190, tg).toFixed(1)}px) rotate(${(-6 * (1 - clamp(tg)) + 3).toFixed(2)}deg) scale(${(.5 + .5 * tg).toFixed(3)})`); op(tog, clamp(tg * 3));
    const sw = E(t, C.toggle, C.toggle + .18);
    tk.style.left = (6 + 48 * sw).toFixed(1) + 'px'; tt.style.background = sw > .5 ? MAG : '#3A3C44';
    tt.style.boxShadow = `0 0 ${24 * sw}px rgba(212,59,248,${.7 * sw})`;
    tapT(520 + 380, 1190 + 60, t, C.toggle);
    const ac = BK(t, C.attCard, C.attCard + .55);
    tf(att, `translate(${lerp(180, 420, ac).toFixed(1)}px,${lerp(1480, 1400, ac).toFixed(1)}px) rotate(${(-2 + 4 * (1 - clamp(ac))).toFixed(2)}deg) scale(${(.5 + .5 * ac).toFixed(3)})`); op(att, clamp(ac * 3));
    // 17 going solo
    const cp = EO(t, C.count[0], C.count[1]);
    big.textContent = Math.round(17 * cp); op(big, E(t, C.count[0] - .15, C.count[0] + .05)); op(bigL, E(t, C.count[0], C.count[0] + .25));
    tf(big, `scale(${(1 + .12 * bump(t, C.count[1] - .05, C.count[1] + .3)).toFixed(3)})`); big.style.transformOrigin = '30% 70%';
    hd.update(t);
    const x = EI(t, 13.78, 14.08); if (x > 0) { tf(S, `translateX(${(-480 * x).toFixed(1)}px)`); mb(S, 60 * x, 0); } else mb(S, 0, 0);
  };
}

/* ---------- 5 · ROOMS (pink) ---------- */
{
  const S = SC.s5;
  const ROOMS = [['💬', 'Main chat', 'Everyone attending · 33'], ['🙋', 'Solo Dolo & First Timer Club', '12 here now'], ['🍽️', 'Food Recommendations', 'Best tacos near the LVCC?'], ['🎨', 'Creatives & Content Creators', '5 new posts'],
    ['👗', 'Fashion Talk', 'Badge fits only'], ['🌃', 'Night Life / Side Quests / Link Ups', 'Who’s out tonight?'], ['🔗', 'Plug Your Socials Here', '21 new'], ['🚪', 'The Side Room', 'Be the first to post'], ['💬', 'Main chat', 'Everyone attending · 33'], ['🍽️', 'Food Recommendations', 'Coffee at 8?']];
  const world = el('div', S, 'position:absolute;inset:0;perspective:1800px;perspective-origin:540px 1000px');
  const plane = el('div', world, 'position:absolute;left:160px;top:560px;width:760px;transform-style:preserve-3d');
  const cards = ROOMS.map(([e, n, s]) => el('div', plane, '', `<div class="em">${e}</div><div style="min-width:0"><b>${n}</b><span>${s}</span></div>`, 'room'));
  const solo = el('div', S, `position:absolute;left:0;top:0;z-index:30;width:840px;height:200px;border-radius:34px;background:${BLACK};border:6px solid ${PINK};box-shadow:20px 20px 0 ${BLUE};display:flex;align-items:center;gap:30px;padding:0 34px;color:#fff`,
    `<div style="width:120px;height:120px;border-radius:28px;background:${MAG};display:flex;align-items:center;justify-content:center;font-size:66px;flex:none">🙋</div>
     <div style="flex:1;min-width:0"><div style="font-size:42px;font-weight:800;letter-spacing:-.03em;line-height:1.05">Solo Dolo &amp;<br>First Timer Club</div>
     <div style="display:flex;align-items:center;gap:10px;margin-top:12px;font-size:24px;color:#C8CAD2"><span style="display:flex">${['john.jpg', 'melissa.jpg', 'daniel.jpg', 'maya.jpg'].map((a, i) => `<span class="av" style="width:40px;height:40px;margin-left:${i ? -12 : 0}px;border:3px solid ${BLACK};background-image:url(${A(a)})"></span>`).join('')}</span>12 here now</div></div>
     <div class="join" style="font-size:28px;font-weight:800;background:${PINK};color:${BLACK};border-radius:999px;padding:16px 26px;white-space:nowrap">Join →</div>`);
  const join = solo.querySelector('.join');
  const hd = makeHead(S, 'h5', { top: 150, c1: BLACK, c2: BLUE, size: 100 });
  UPD.s5 = t => {
    const w = E(t, 13.78, 14.08);
    tf(S, `translateX(${(1080 * (1 - w)).toFixed(1)}px)`); mb(S, w < 1 ? 60 * (1 - w) : 0, 0);
    const drift = -90 * (t - 14) - 60;
    tf(plane, `rotateX(52deg) rotateZ(-28deg) translateY(${drift.toFixed(1)}px)`);
    cards.forEach((c, i) => { const p = EO(t, 14.0 + i * .05, 14.5 + i * .05); tf(c, `translateZ(${(160 * (1 - p)).toFixed(1)}px)`); op(c, i === 1 ? 1 - E(t, C.lift[0], C.lift[0] + .1) : clamp(p * 2)); });
    // the Solo Dolo card lifts out of the plane toward camera
    const l = BK(t, C.lift[0], C.lift[1]);
    const lx = lerp(250, 120, clamp(l)), ly = lerp(830, 1150, clamp(l));
    tf(solo, `translate(${lx.toFixed(1)}px,${ly.toFixed(1)}px) perspective(1400px) rotateX(${(40 * (1 - clamp(l))).toFixed(2)}deg) rotateZ(${(-24 * (1 - clamp(l)) - 2 + 1.5 * Math.sin(t * 2)).toFixed(2)}deg) scale(${(.75 + .25 * l).toFixed(3)})`);
    op(solo, t >= C.lift[0] ? 1 : 0);
    tf(join, `scale(${(1 + .1 * bump(t, C.lift[1] + .3, C.lift[1] + .7)).toFixed(3)})`);
    hd.update(t);
    const x = EI(t, 16.75, 17.08); if (x > 0) { tf(S, `translateY(${(-300 * x).toFixed(1)}px)`); mb(S, 0, 40 * x); }
  };
}

/* ---------- 6 · SEND A MESSAGE (blue) ---------- */
{
  const S = SC.s6;
  const pP = phone(S, BLACK, [SCR.profileJohn], 12);
  const pC = phone(S, BLACK, [SCR.chat], 14);
  const q = s => pC.uis[0].querySelector(s);
  const [myB, rpB, dots, heart, inTxt, inCur, inPh, sendB] = ['.myB', '.rpB', '.dots', '.heart', '.inTxt', '.inCur', '.inPh', '.sendB'].map(q);
  const msgBtn = pP.uis[0].querySelector('.msgBtn');
  const cur = hand(S);
  const MSG = TL.extra.msg[0], [m0, mper] = TL.extra.msg.slice(1);
  const MX = 405, MY = 1088, SX = 748, SY = 1360;
  const hd = makeHead(S, 'h6', { top: 1530, c1: '#fff', c2: PINK, size: 124 });
  UPD.s6 = t => {
    const w = E(t, 16.75, 17.08), y = 2120 * (1 - w);   // diagonal wipe up
    S.style.clipPath = w >= 1 ? '' : `polygon(0 ${y + 200}px,100% ${y - 200}px,100% 2200px,0 2200px)`;
    // profile phone in the corner, then the camera pushes into the chat
    const pin = EO(t, C.profile6, C.profile6 + .5), push = E(t, C.chat6[0], C.chat6[1]);
    pP.set(lerp(380, -60, push), lerp(900, 1100, push) + (1 - pin) * 1300, lerp(.62, .5, push), -8);
    op(pP.wrap, 1 - E(t, C.chat6[0] + .2, C.chat6[1] + .1));
    msgBtn.style.filter = `brightness(${1 + .5 * bump(t, C.tapMsg - .05, C.tapMsg + .25)})`;
    pC.set(lerp(380, 560, push), lerp(900, 820, push), lerp(.62, .82, push), lerp(-8, 4, push));
    op(pC.wrap, E(t, C.chat6[0], C.chat6[0] + .08));
    // typing, send, reply
    const n = t < C.send ? clamp(Math.floor((t - m0) / mper) + 1, 0, MSG.length) : 0, tx = MSG.slice(0, n);
    inTxt.textContent = tx.length > 25 ? '…' + tx.slice(-24) : tx; inPh.style.display = n > 0 || t > C.send ? 'none' : '';
    op(inCur, Math.floor(t * 2.6) % 2 && (t < m0 || t > m0 + mper * MSG.length) ? 0 : 1);
    sendB.style.background = n > 0 ? '#1861FB' : '#2A2C34';
    const b = BK(t, C.send + .05, C.send + .5);
    tf(myB, `translateY(${(480 * (1 - EO(t, C.send + .05, C.send + .4))).toFixed(1)}px) scale(${(.7 + .3 * b).toFixed(3)})`); op(myB, clamp(b * 3));
    op(dots, E(t, C.dots[0], C.dots[0] + .12) * (1 - E(t, C.dots[1] - .05, C.dots[1] + .05)));
    [...dots.children].forEach((d, i) => tf(d, `translateY(${(-5 * Math.max(0, Math.sin(t * 9 - i * .9))).toFixed(1)}px)`));
    const r = BK(t, C.reply, C.reply + .4); tf(rpB, `scale(${(.6 + .4 * r).toFixed(3)})`); op(rpB, clamp(r * 3));
    const h = BK(t, C.heart, C.heart + .4); tf(heart, `scale(${h.toFixed(3)})`); op(heart, clamp(h * 3));
    // hand: tap "Message" on the profile, then "send"
    const [cx, cy] = path([[17.15, 900, 1500], [17.55, MX, MY], [17.85, MX + 40, MY + 60], [18.3, 820, 1500], [19.0, SX - 10, SY + 20], [19.12, SX, SY], [19.5, SX + 60, SY + 120], [19.9, 1150, 1900]], t);
    const pr = 1 - .14 * (bump(t, C.tapMsg - .08, C.tapMsg + .15) + bump(t, C.send - .08, C.send + .15));
    cur(cx, cy, pr, t > 17.1 && t < 19.95 ? 1 : 0);
    hd.update(t);
  };
}

/* ---------- 7 · MEET IN REAL LIFE (pink) ---------- */
{
  const S = SC.s7;
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  svg.setAttribute('width', 1080); svg.setAttribute('height', 1920); svg.style.cssText = 'position:absolute;inset:0;z-index:5'; S.appendChild(svg);
  const dotsL = [...Array(16)].map(() => { const c = document.createElementNS(svg.namespaceURI, 'circle'); c.setAttribute('r', 7); c.setAttribute('fill', BLACK); svg.appendChild(c); return c; });
  const dotsR = [...Array(16)].map(() => { const c = document.createElementNS(svg.namespaceURI, 'circle'); c.setAttribute('r', 7); c.setAttribute('fill', BLACK); svg.appendChild(c); return c; });
  const mc = el('div', S, `position:absolute;left:0;top:0;z-index:20;width:680px;height:370px;border-radius:34px;background:#fff;border:6px solid ${BLACK};box-shadow:20px 20px 0 ${BLACK};text-align:center;color:${BLACK}`,
    `<div style="margin-top:44px;font-size:26px;font-weight:800;letter-spacing:.3em">CENTRAL HALL</div><div style="font-size:128px;font-weight:800;letter-spacing:-.05em;line-height:1.08;white-space:nowrap">10:00 AM</div><div style="font-size:28px;font-weight:600;color:#5B6070">Meet at the entrance · Jan 6</div>`);
  const pc = (img, name) => el('div', S, `position:absolute;left:0;top:0;z-index:22;width:440px;height:170px;border-radius:30px;background:${BLACK};box-shadow:16px 16px 0 ${BLUE};display:flex;align-items:center;gap:22px;padding:0 26px;color:#fff`,
    `${AVB(img, 100)}<div><div style="font-size:36px;font-weight:800;letter-spacing:-.03em">${name}</div><span style="display:inline-block;margin-top:8px;font-size:20px;font-weight:800;letter-spacing:.08em;background:${PINK};color:${BLACK};padding:5px 14px;border-radius:999px">SOLO</span></div>`);
  const cL = pc('john.jpg', 'John Jones'), cR = pc('maya.jpg', 'You');
  const burst = [...Array(12)].map((_, i) => el('div', S, `position:absolute;left:0;top:0;z-index:25;width:${16 + (i % 3) * 8}px;height:${16 + (i % 3) * 8}px;background:${[BLUE, BLACK, '#fff'][i % 3]};border-radius:${i % 2 ? '4px' : '50%'};opacity:0`));
  const hd = makeHead(S, 'h7', { top: 150, c1: BLACK, c2: BLUE, size: 116 });
  UPD.s7 = t => {
    const r = EI(t, C.iris6[0], C.iris6[1]) * 2400;
    S.style.clipPath = t >= C.iris6[1] ? '' : `circle(${r.toFixed(0)}px at 380px 672px)`;
    const m = BK(t, C.meetCard, C.meetCard + .6);
    tf(mc, `translate(200px,${lerp(-500, 720, clamp(m, 0, 1.2)).toFixed(1)}px) rotate(${(10 * (1 - m)).toFixed(2)}deg)`);
    const ci = EO(t, C.cardsIn[0], C.cardsIn[1]), tg = BK(t, C.together[0], C.together[1]);
    const lx = lerp(-500, 30, ci) + 45 * tg, rx = lerp(1300, 610, ci) - 45 * tg;
    const ly = 1420 + 20 * Math.sin(t * 1.5), ry = 1500 + 20 * Math.sin(t * 1.3 + 1);
    tf(cL, `translate(${lx.toFixed(1)}px,${ly.toFixed(1)}px) rotate(${(-6 * (1 - tg)).toFixed(2)}deg)`);
    tf(cR, `translate(${rx.toFixed(1)}px,${(ry - 80 * tg).toFixed(1)}px) rotate(${(5 * (1 - tg)).toFixed(2)}deg)`);
    // dotted lines link both cards to the meet-up card
    const lp = E(t, C.line7[0], C.line7[1]);
    const link = (dts, x0, y0, x1, y1, bend) => dts.forEach((c, i) => {
      const u = i / (dts.length - 1), mx = (x0 + x1) / 2 + bend, my = (y0 + y1) / 2;
      const x = (1 - u) * (1 - u) * x0 + 2 * u * (1 - u) * mx + u * u * x1, y = (1 - u) * (1 - u) * y0 + 2 * u * (1 - u) * my + u * u * y1;
      c.setAttribute('cx', x.toFixed(1)); c.setAttribute('cy', y.toFixed(1)); c.setAttribute('opacity', u <= lp ? 1 : 0);
    });
    const my = lerp(-500, 720, clamp(m, 0, 1.2)) + 370;
    link(dotsL, lx + 210, ly, 400, my, -50); link(dotsR, rx + 210, ry - 80 * tg, 680, my, 50);
    burst.forEach((b, i) => {
      const p = P(t, C.burst, C.burst + .7), a = i / 12 * Math.PI * 2, d = 40 + 260 * OUT(p);
      tf(b, `translate(${(540 + Math.cos(a) * d).toFixed(1)}px,${(1500 + Math.sin(a) * d).toFixed(1)}px) rotate(${(p * 200).toFixed(0)}deg) scale(${(1 - p).toFixed(3)})`);
      op(b, p > 0 && p < 1 ? 1 : 0);
    });
    hd.update(t);
    const x = EI(t, 23.76, 24.08); if (x > 0) { tf(S, `translateY(${(320 * x).toFixed(1)}px)`); mb(S, 0, 40 * x); } else mb(S, 0, 0);
  };
}

/* ---------- 8 · ANY CONFERENCE (black) ---------- */
{
  const S = SC.s8;
  const pL = phone(S, BLUE, [SCR.inbox], 10), pR = phone(S, BLUE, [SCR.profileMaya], 11), pM = phone(S, BLUE, [SCR.discover], 12);
  const CH = [['CES 2027', 250, 700, -6], ['Google I/O 2027', 800, 760, 5], ['AWS re:Invent 2026', 230, 1700, 4], ['Invest Fest 2027', 840, 1640, -5], ['Creator Economy Live', 540, 1840, -2]];
  const chips = CH.map(([n, x, y, r]) => { const c = el('div', S, `z-index:30;box-shadow:10px 10px 0 ${PINK}`, n, 'cpill'); c._p = [x, y, r]; return c; });
  const hd = makeHead(S, 'h8', { top: 150, c1: '#fff', c2: PINK, size: 112 });
  UPD.s8 = t => {
    const w = E(t, 23.76, 24.08);
    tf(S, `translateY(${(-1920 * (1 - w)).toFixed(1)}px)`); mb(S, 0, w < 1 ? 60 * (1 - w) : 0);
    const f = BK(t, C.fan[0], C.fan[1]), bob = k => 12 * Math.sin(t * 1.5 + k);
    pL.set(540 - 330 * f, 1230 + 60 * f + bob(1), .55, -14 * f);
    pR.set(540 + 330 * f, 1230 + 60 * f + bob(2), .55, 14 * f);
    pM.set(540, 1200 + bob(0), .6, 0);
    op(pL.wrap, clamp(f * 4)); op(pR.wrap, clamp(f * 4)); op(pM.wrap, E(t, 24.0, 24.2));
    chips.forEach((c, i) => {
      const p = BK(t, C.chips[i], C.chips[i] + .45), [x, y, r] = c._p;
      tf(c, `translate(-50%,-50%) translate(${x}px,${(y + 10 * Math.sin(t * 2 + i)).toFixed(1)}px) rotate(${r}deg) scale(${p.toFixed(3)})`); c.style.left = '0'; c.style.top = '0'; op(c, clamp(p * 3));
    });
    hd.update(t);
    const x = EI(t, 26.76, 27.08); if (x > 0) { tf(S, `translateX(${(480 * x).toFixed(1)}px)`); mb(S, 60 * x, 0); }
  };
}

/* ---------- 9 · END CARD (pink) ---------- */
{
  const S = SC.s9;
  const ring = el('div', S, `position:absolute;left:190px;top:280px;width:700px;height:700px;border-radius:50%;border:3px solid rgba(11,11,14,.12)`);
  const ORB = [['john.jpg'], [BLACK], ['melissa.jpg'], ['#fff'], ['daniel.jpg'], [BLUE], ['maya.jpg'], [MAG], ['reginald.jpg'], ['#fff']];
  const orb = ORB.map(([v], i) => { const img = v.endsWith('.jpg'); const s = img ? 104 : 46;
    return el('div', S, `width:${s}px;height:${s}px;${img ? `background-image:url(${A(v)});border:5px solid ${BLACK}` : `background:${v};border:${v === '#fff' ? `5px solid ${BLACK}` : 'none'}`};box-sizing:border-box;z-index:12`, null, 'dot9'); });
  const icon = appIcon(S, 290, BLACK);
  const word = el('div', S, `position:absolute;left:0;right:0;top:1010px;text-align:center;font-size:170px;font-weight:800;letter-spacing:-.055em;color:${BLACK};overflow:hidden;line-height:1.1`, '<span style="display:inline-block">ConfCrew</span>');
  const wordIn = word.firstChild;
  const hd = makeHead(S, 'h9', { top: 1235, c1: BLACK, c2: BLUE, size: 72, align: 'center', css: 'text-transform:none;letter-spacing:-.035em;line-height:1.08' });
  const btn = el('div', S, `position:absolute;left:0;top:0;z-index:30;white-space:nowrap;background:${BLACK};color:#fff;font-size:50px;font-weight:800;letter-spacing:-.02em;padding:36px 66px;border-radius:999px`, 'Join the waitlist →');
  const cur = hand(S), tapB = tapFx(S, BLACK, 29);
  let BW = 560;
  UPD.s9 = t => {
    const w = E(t, 26.76, 27.08);
    tf(S, `translateX(${(-1080 * (1 - w)).toFixed(1)}px)`); mb(S, w < 1 ? 60 * (1 - w) : 0, 0);
    const ip = BK(t, C.logo9, C.logo9 + .6);
    icon.set(540, 630 + 10 * Math.sin(t * 2), ip, -16 * (1 - clamp(ip)));
    icon.L.draw(E(t, C.logo9 + .1, C.logo9 + .6), E(t, C.logo9 + .3, C.logo9 + .8));
    op(ring, E(t, C.orbit, C.orbit + .5)); tf(ring, `scale(${(.6 + .4 * EO(t, C.orbit, C.orbit + .7)).toFixed(3)})`);
    orb.forEach((o, i) => {
      const a = i / ORB.length * Math.PI * 2 + (t - 27) * .55, p = BK(t, C.orbit + i * .05, C.orbit + i * .05 + .45);
      const R = 350 * (.6 + .4 * EO(t, C.orbit, C.orbit + .7)), s = parseFloat(o.style.width);
      tf(o, `translate(${(540 + Math.cos(a) * R - s / 2).toFixed(1)}px,${(630 + Math.sin(a) * R - s / 2).toFixed(1)}px) scale(${p.toFixed(3)})`); op(o, clamp(p * 3));
    });
    const wp = EO(t, C.word9, C.word9 + .55); tf(wordIn, `translateY(${(110 * (1 - wp)).toFixed(1)}%)`);
    hd.update(t);
    // button rises; the press squashes its hard shadow
    const bp = BK(t, C.btn9, C.btn9 + .55), press = bump(t, C.tapCta - .06, C.tapCta + .22);
    const sh = 14 * (1 - press);
    tf(btn, `translate(${(540 - BW / 2 + 14 * press).toFixed(1)}px,${(lerp(1700, 1500, clamp(bp)) + 14 * press).toFixed(1)}px) scale(${(.6 + .4 * bp).toFixed(3)})`);
    btn.style.boxShadow = `${sh.toFixed(1)}px ${sh.toFixed(1)}px 0 ${BLUE}`; op(btn, clamp(bp * 3));
    const [cx, cy] = path([[28.95, 1000, 2100], [29.35, 640, 1600], [29.75, 700, 1680], [30, 720, 1700]], t);
    cur(cx, cy, 1 - .14 * bump(t, C.tapCta - .08, C.tapCta + .15), t > 28.95 ? 1 : 0);
    tapB(640, 1580, t, C.tapCta, 1.1);
  };
  UPD._measure9 = () => { BW = btn.getBoundingClientRect().width; };
}

/* =====================================================================
   RENDER
   ===================================================================== */
function renderAt(t) {
  for (const id in WIN) {
    const v = t >= WIN[id][0] && t < WIN[id][1];
    SC[id].style.visibility = v ? 'visible' : 'hidden';
    if (v) UPD[id](t);
  }
}
window.renderAt = renderAt;

(async function init() {
  await document.fonts.ready;
  await Promise.all([...document.fonts].map(f => f.load().catch(() => {})));
  await Promise.all([...document.images].map(i => i.decode().catch(() => {})));
  UPD._measure9();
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
