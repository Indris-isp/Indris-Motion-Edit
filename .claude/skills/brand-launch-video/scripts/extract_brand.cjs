// Pull a brand's visual identity and messaging from its website.
//
// Usage: node extract_brand.cjs <url> <out_dir> [--pages /features,/pricing]
//
// Writes into <out_dir>:
//   brand.json            colours (ranked by visible area, split into bg / text / accent / button),
//                         CSS custom properties, fonts per role (display, heading, body, button, caption),
//                         type scale, radii, shadows, gradients, logo candidates, meta, copy
//   shot_desktop.png      1440x900 first screen          shot_desktop_full.png  full page
//   shot_mobile.png       390x844 first screen (dpr 2)  -> use for caption / safe-zone reference
//   logo_*.{svg,png}      every logo candidate found (inline SVGs are saved as files)
//   page_<slug>.png       first screen of each extra page passed with --pages
//
// Afterwards, LOOK at the screenshots with the Read tool. The numbers rank colours by area,
// but only the images tell you which colour is the brand accent and which is just a photo.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const [url, outDir] = process.argv.slice(2);
const pagesArg = process.argv.indexOf('--pages');
const extraPages = pagesArg > 0 ? process.argv[pagesArg + 1].split(',').filter(Boolean) : [];
if (!url || !outDir) { console.error('usage: node extract_brand.cjs <url> <out_dir> [--pages /a,/b]'); process.exit(1); }
fs.mkdirSync(outDir, { recursive: true });

async function settle(page) {
  await page.waitForLoadState('networkidle', { timeout: 20000 }).catch(() => {});
  // scroll through once so lazy content and scroll-triggered animations resolve
  await page.evaluate(async () => {
    for (let y = 0; y < document.body.scrollHeight; y += 600) { window.scrollTo(0, y); await new Promise(r => setTimeout(r, 120)); }
    window.scrollTo(0, 0);
  });
  await page.waitForTimeout(800);
}

(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } });
  const page = await ctx.newPage();
  await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 45000 });
  await settle(page);
  await page.screenshot({ path: path.join(outDir, 'shot_desktop.png') });
  await page.screenshot({ path: path.join(outDir, 'shot_desktop_full.png'), fullPage: true }).catch(() => {});

  const data = await page.evaluate(() => {
    const toHex = (c) => {
      const m = c && c.match(/rgba?\(([\d.]+)[ ,]+([\d.]+)[ ,]+([\d.]+)(?:[ ,/]+([\d.]+))?/);
      if (!m) return null;
      if (m[4] !== undefined && parseFloat(m[4]) < 0.15) return null;
      return '#' + [m[1], m[2], m[3]].map(v => (+v | 0).toString(16).padStart(2, '0')).join('');
    };
    const sat = (hex) => {
      const [r, g, b] = [1, 3, 5].map(i => parseInt(hex.slice(i, i + 2), 16) / 255);
      const mx = Math.max(r, g, b), mn = Math.min(r, g, b);
      return mx === 0 ? 0 : (mx - mn) / mx;
    };
    const tally = {}; const add = (k, hex, w) => { if (!hex) return; tally[k] = tally[k] || {}; tally[k][hex] = (tally[k][hex] || 0) + w; };
    const fonts = {}; const addFont = (role, cs, el) => {
      const key = `${cs.fontFamily.split(',')[0].replace(/["']/g, '').trim()}|${cs.fontWeight}`;
      fonts[role] = fonts[role] || {};
      const f = fonts[role][key] = fonts[role][key] || { family: cs.fontFamily, weight: cs.fontWeight, sizes: {}, letterSpacing: cs.letterSpacing, textTransform: cs.textTransform, lineHeight: cs.lineHeight, count: 0, sample: '' };
      f.count++; f.sizes[cs.fontSize] = (f.sizes[cs.fontSize] || 0) + 1;
      if (!f.sample) f.sample = (el.innerText || '').trim().slice(0, 80);
    };
    const radii = {}, shadows = {}, gradients = new Set();
    const vh = innerHeight;
    for (const el of document.querySelectorAll('body *')) {
      const r = el.getBoundingClientRect();
      if (r.width < 2 || r.height < 2) continue;
      const cs = getComputedStyle(el);
      if (cs.visibility === 'hidden' || cs.display === 'none' || +cs.opacity < 0.1) continue;
      const area = r.width * r.height;
      const aboveFold = r.top < vh ? 2 : 1; // the hero is the brand's own summary of itself
      add('background', toHex(cs.backgroundColor), area * aboveFold);
      if (cs.backgroundImage.includes('gradient')) gradients.add(cs.backgroundImage.slice(0, 300));
      const direct = [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim().length > 1);
      const tag = el.tagName.toLowerCase();
      const isBtn = tag === 'button' || el.getAttribute('role') === 'button' || (tag === 'a' && /btn|button|cta/i.test(el.className + ''));
      if (direct) {
        add('text', toHex(cs.color), (el.innerText || '').length * parseFloat(cs.fontSize));
        const fs_ = parseFloat(cs.fontSize);
        const role = isBtn ? 'button' : /^h1$/.test(tag) || fs_ >= 44 ? 'display' : /^h[2-3]$/.test(tag) || fs_ >= 24 ? 'heading'
          : fs_ <= 13 || cs.textTransform === 'uppercase' ? 'caption' : 'body';
        addFont(role, cs, el);
      }
      if (isBtn) { add('button_bg', toHex(cs.backgroundColor), area); add('button_text', toHex(cs.color), area); }
      if (tag === 'a') add('link', toHex(cs.color), 1);
      for (const k of ['borderTopColor']) if (parseFloat(cs.borderTopWidth) > 0) add('border', toHex(cs[k]), r.width);
      if (cs.borderRadius !== '0px') radii[cs.borderRadius] = (radii[cs.borderRadius] || 0) + 1;
      if (cs.boxShadow !== 'none') shadows[cs.boxShadow] = (shadows[cs.boxShadow] || 0) + 1;
      if (tag === 'svg') { const fill = toHex(cs.fill) || toHex(cs.color); add('icon', fill, 1); }
    }
    const rank = (o, n = 8) => Object.entries(o || {}).sort((a, b) => b[1] - a[1]).slice(0, n);
    const tot = (o) => Object.values(o || {}).reduce((a, b) => a + b, 0) || 1;
    const colours = {};
    for (const k of Object.keys(tally)) colours[k] = rank(tally[k]).map(([hex, w]) => ({ hex, share: +(w / tot(tally[k])).toFixed(3), saturation: +sat(hex).toFixed(2) }));
    // accent = most-used saturated colour across buttons, links, icons and text
    const pool = {};
    for (const k of ['button_bg', 'link', 'icon', 'text', 'border', 'background']) for (const [hex, w] of Object.entries(tally[k] || {})) if (sat(hex) > 0.35) pool[hex] = (pool[hex] || 0) + w / tot(tally[k]) * (k === 'button_bg' ? 3 : 1);
    colours.accent_candidates = rank(pool, 5).map(([hex, w]) => ({ hex, score: +w.toFixed(3) }));

    const vars = {};
    for (const sh of [...document.styleSheets]) {
      let rules; try { rules = sh.cssRules; } catch { continue; }
      for (const rule of rules || []) {
        if (!rule.style || !/^(:root|html|body|\[data-theme)/.test(rule.selectorText || '')) continue;
        for (const p of rule.style) if (p.startsWith('--')) vars[p] = rule.style.getPropertyValue(p).trim();
      }
    }
    const fontFaces = [...document.fonts].map(f => `${f.family.replace(/["']/g, '')} ${f.weight} ${f.style}`).filter((v, i, a) => a.indexOf(v) === i);
    const fontLinks = [...document.querySelectorAll('link[href*="fonts"], link[href*="typekit"]')].map(l => l.href);

    const logos = [];
    document.querySelectorAll('header img, header svg, nav img, nav svg, a[href="/"] img, a[href="/"] svg, [class*="logo" i], [id*="logo" i], img[alt*="logo" i]').forEach((el, i) => {
      const r = el.getBoundingClientRect(); if (r.width < 8 || r.top > 400) return;
      const node = el.tagName.toLowerCase() === 'svg' || el.tagName.toLowerCase() === 'img' ? el : el.querySelector('svg, img');
      if (!node) return;
      logos.push(node.tagName.toLowerCase() === 'img' ? { type: 'img', src: node.currentSrc || node.src, alt: node.alt, w: r.width, h: r.height } : { type: 'svg', markup: node.outerHTML.slice(0, 60000), w: r.width, h: r.height });
    });
    const meta = (n) => document.querySelector(`meta[name="${n}"], meta[property="${n}"]`)?.content || null;
    const txt = (sel, n) => [...document.querySelectorAll(sel)].map(e => e.innerText.trim().replace(/\s+/g, ' ')).filter(t => t && t.length < 200).slice(0, n);
    return {
      url: location.href, title: document.title,
      meta: { description: meta('description'), og_title: meta('og:title'), og_description: meta('og:description'), og_image: meta('og:image'), theme_color: meta('theme-color') },
      favicon: document.querySelector('link[rel*="icon"]')?.href || null,
      colours, css_variables: vars, gradients: [...gradients].slice(0, 10),
      fonts: Object.fromEntries(Object.entries(fonts).map(([role, o]) => [role, Object.values(o).sort((a, b) => b.count - a.count).slice(0, 3)])),
      font_faces_loaded: fontFaces, font_links: fontLinks,
      radii: rank(radii, 6), shadows: rank(shadows, 4),
      logos: logos.slice(0, 6),
      copy: { h1: txt('h1', 5), h2: txt('h2', 15), h3: txt('h3', 20), buttons: txt('button, a[class*="btn" i], a[class*="button" i], [role=button]', 15), nav: txt('nav a', 15), paragraphs_hero: txt('main p, section p', 12) },
    };
  });

  // save logo files
  let li = 0;
  for (const l of data.logos) {
    li++;
    try {
      if (l.type === 'svg') { fs.writeFileSync(path.join(outDir, `logo_${li}.svg`), l.markup); l.file = `logo_${li}.svg`; delete l.markup; }
      else if (l.src) {
        const res = await page.request.get(l.src); const ext = (l.src.split('?')[0].match(/\.(svg|png|webp|jpg|jpeg)$/i) || [, 'png'])[1];
        fs.writeFileSync(path.join(outDir, `logo_${li}.${ext}`), await res.body()); l.file = `logo_${li}.${ext}`;
      }
    } catch (e) { l.error = String(e).slice(0, 120); }
  }

  for (const p of extraPages) {
    try {
      await page.goto(new URL(p, url).href, { waitUntil: 'domcontentloaded', timeout: 45000 }); await settle(page);
      await page.screenshot({ path: path.join(outDir, `page_${p.replace(/[^a-z0-9]+/gi, '_').replace(/^_|_$/g, '') || 'root'}.png`) });
    } catch (e) { console.error('page failed', p, String(e).slice(0, 120)); }
  }

  const m = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true });
  const mp = await m.newPage();
  await mp.goto(url, { waitUntil: 'domcontentloaded', timeout: 45000 }); await settle(mp);
  await mp.screenshot({ path: path.join(outDir, 'shot_mobile.png') });

  fs.writeFileSync(path.join(outDir, 'brand.json'), JSON.stringify(data, null, 1));
  console.log(JSON.stringify({ title: data.title, accent_candidates: data.colours.accent_candidates, background: data.colours.background?.slice(0, 3), text: data.colours.text?.slice(0, 3), fonts: Object.fromEntries(Object.entries(data.fonts).map(([k, v]) => [k, v[0] && `${v[0].family.split(',')[0]} ${v[0].weight}`])), logos: data.logos.map(l => l.file || l.error) }, null, 1));
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
