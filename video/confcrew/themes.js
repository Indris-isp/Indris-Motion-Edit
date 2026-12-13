// Four client-approval design directions layered over the approved v7 storyboard.
// Same shots, same layouts, same real app screens; only the visual treatment changes.
// Usage: storyboard.html?shot=N&theme=ink|electric|daylight|block   (no theme = approved v7)
(function () {
  const T = new URLSearchParams(location.search).get('theme');
  const BG = { dark: '#0A0A0B', blue: '#2F6BFF', light: '#F2F3F7', pink: '#F9A8EE' };
  const INK = '#0E1020';
  const rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16)).join(',');
  // shot order is [1,2,3,4,'r',5,6,'f',7]; one background mode per shot
  const THEMES = {
    ink: { modes: Array(9).fill('dark') },
    electric: { modes: Array(9).fill('blue') },
    daylight: { modes: ['light', 'light', 'light', 'light', 'light', 'light', 'light', 'blue', 'light'] },
    block: { modes: ['pink', 'dark', 'blue', 'dark', 'pink', 'blue', 'pink', 'dark', 'pink'] },
  };
  if (!THEMES[T]) return;
  const mode = n => THEMES[T].modes[n - 1];

  // Shared: flat finish. No glow, bloom, dust, flares, bokeh or vignette.
  const BASE = `
  .phone:before,.sheen,.vig,.glow,.dust,.flare{display:none!important}
  .phone{box-shadow:0 0 0 2px #2A2D36,0 50px 100px rgba(0,0,0,.45)!important}
  .hl,.hl span,.ed em{text-shadow:none!important}
  .tap{box-shadow:none!important;background:rgba(249,167,239,.28)!important}
  .m-light .ed,.m-light .hl,.m-pink .ed,.m-pink .hl{color:${INK}!important}
  .m-light .ed em,.m-light .hl span,.m-pink .ed em,.m-pink .hl span{color:#2F6BFF!important}
  .m-light .tag,.m-pink .tag{color:rgba(14,16,32,.45)}.m-light .tag b,.m-pink .tag b{color:rgba(14,16,32,.8)}
  .m-light .ph:not(.warn),.m-pink .ph:not(.warn){background:rgba(14,16,32,.08);color:${INK}}
  .m-light .note,.m-pink .note{color:rgba(14,16,32,.5)!important;background:none!important}
  .m-light [data-k=zero],.m-pink [data-k=zero]{-webkit-text-stroke-color:rgba(14,16,32,.16)!important}
  .m-light [data-k=solotxt],.m-pink [data-k=solotxt]{color:${INK}!important}
  .m-light .tap{border-color:#2F6BFF!important;background:rgba(47,107,255,.18)!important}
  .m-pink .tap{border-color:${INK}!important;background:rgba(14,16,32,.12)!important}
  .m-light [data-k=end],.m-pink [data-k=end]{color:${INK}}.m-light [data-k=end] span,.m-pink [data-k=end] span{color:#2F6BFF!important}
  .m-pink [data-k=end] div[style*="background:#fff"]{background:#0E1020!important;color:#fff!important}
  .m-light [data-k=end] div[style*="background:#fff"]{background:#2F6BFF!important;color:#fff!important}
  .m-blue .note{color:rgba(255,255,255,.7)!important}`;

  const CSS = {
    // 1. Ink & Signal: black, quiet, editorial. Smaller type, hairline grid, frame index.
    ink: `.ed{transform:scale(.74);transform-origin:0 0;right:-273px!important}
      .phone{box-shadow:0 0 0 1.5px rgba(255,255,255,.22),0 40px 90px rgba(0,0,0,.6)!important}
      .tap{width:70px!important;height:70px!important;background:#F9A8EE!important;border:none!important;opacity:.9}`,
    // 2. Electric: every frame on solid brand blue, pink marker highlight on line two.
    electric: `.ed{line-height:1.06!important;transform:scale(.88);transform-origin:0 0;right:-69px!important}
      .ed em,.hl span{color:#0A1640!important;background:#F9A8EE;padding:0 .12em;margin-left:-.12em;-webkit-box-decoration-break:clone;box-decoration-break:clone}
      .hl span{display:table;margin:10px auto 0}
      .phone{box-shadow:0 0 0 3px rgba(255,255,255,.4),0 50px 110px rgba(5,15,70,.5)!important}
      [data-k=big] .bo{background:#0A1640!important}
      .tap{border-color:#fff!important;background:rgba(255,255,255,.22)!important}`,
    // 3. Daylight: light editorial pages, dark app phones pop off the page, pink underline.
    daylight: `.m-light .ed em{box-shadow:inset 0 -.16em 0 #F9A8EE}
      .m-light .phone{box-shadow:0 0 0 2px rgba(14,16,32,.1),0 50px 100px rgba(20,30,70,.25)!important}
      .m-light [data-k=pcard]{box-shadow:0 30px 60px rgba(20,30,70,.25)!important}
      .m-light [data-k=notif]{box-shadow:0 30px 60px rgba(20,30,70,.25)!important}`,
    // 4. Color Block: pink / black / blue panels, uppercase headlines, hard offset shadows.
    block: `.ed,.hl{text-transform:uppercase;letter-spacing:-.04em!important}
      .ed{transform:scale(.78);transform-origin:0 0;line-height:.94!important;right:-207px!important}
      .m-pink .phone,.m-blue .phone{box-shadow:0 0 0 3px #0B0C10,24px 24px 0 #0B0C10!important}
      .m-dark .phone{box-shadow:0 0 0 3px #2A2D36,24px 24px 0 #2F6BFF!important}
      .m-dark .ed em{color:#F9A8EE}.m-blue .ed em{color:#F9A8EE}
      [data-k=pcard]{box-shadow:16px 16px 0 #0B0C10!important;border:3px solid #0B0C10!important}
      [data-k=notif]{box-shadow:14px 14px 0 #0B0C10!important}
      [data-k=crop] img{box-shadow:14px 14px 0 #0B0C10!important}
      .m-dark [data-k=crop] img{box-shadow:14px 14px 0 #2F6BFF!important}`,
  };

  const st = document.createElement('style');
  st.textContent = BASE + CSS[T];
  document.head.appendChild(st);

  // String-level edits before the shot is inserted.
  window.themeHTML = (h, n) => {
    const m = mode(n), bg = BG[m];
    h = h.replace(/#0B0C10/g, bg).replace(/rgba\(11,12,16,/g, `rgba(${rgb(bg)},`);
    // strip glow shadows (0 0 Npx rgba(...)) from inline styles, keep rings and drop shadows
    h = h.replace(/,\s*0 0 [1-9]\d*px rgba\([^)]*\)/g, '').replace(/(:\s*)0 0 [1-9]\d*px rgba\([^)]*\),?/g, '$1');
    if (m !== 'dark') { // attendee grid on a coloured page
      const g = { light: ['#E2E4EA', '#A2A6B2'], pink: ['rgba(14,16,32,.10)', 'rgba(14,16,32,.35)'], blue: ['rgba(255,255,255,.14)', 'rgba(255,255,255,.55)'] }[m];
      h = h.replace(/#1C1F28/g, g[0]).replace(/#4A4E5C/g, g[1]);
    }
    if (m === 'light' || m === 'pink') h = h.replace(/color:rgba\(255,255,255,\.4\)/g, 'color:rgba(14,16,32,.4)');
    if (T === 'electric') h = h.replace('linear-gradient(135deg,#2F6BFF 0%,#1A3FC4 55%,#0E1F6E 100%)', '#0A1640');
    return h;
  };

  // DOM-level edits after insertion.
  window.themeDOM = (stage, n) => {
    const m = mode(n), bg = BG[m];
    stage.classList.add('m-' + m);
    stage.style.background = bg;
    const first = stage.firstElementChild;
    if (first && /^inset:0/.test(first.getAttribute('style') || '')) first.style.background = bg;
    stage.querySelectorAll('[style*="filter:blur"]').forEach(e => e.remove()); // bokeh / bloom discs
    const add = s => stage.insertAdjacentHTML('beforeend', s);
    const dim = m === 'light' || m === 'pink' ? 'rgba(14,16,32,' : 'rgba(255,255,255,';
    if (T === 'ink') {
      add(`<div class="abs" style="left:72px;width:1px;top:0;bottom:0;background:${dim}.07);z-index:1"></div>
        <div class="abs" style="right:72px;width:1px;top:0;bottom:0;background:${dim}.07);z-index:1"></div>
        <div class="abs" style="left:72px;right:72px;top:118px;height:1px;background:${dim}.22);z-index:41"></div>
        <div class="abs row" style="left:72px;right:72px;bottom:96px;justify-content:space-between;font:700 22px Inter;letter-spacing:.18em;color:${dim}.55);z-index:41"><span>${String(n).padStart(2, '0')} / 09</span><span>CONFCREW · CES 2027</span></div>`);
    }
    if (T === 'block') {
      const next = BG[mode(Math.min(n + 1, 9))];
      if (n < 9) add(`<div class="abs" style="left:0;right:0;bottom:0;height:22px;background:${next};z-index:60"></div>`);
    }
  };
})();
