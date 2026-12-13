// Renders concept storyboard sheets + rough frames: out/concept/<theme>/{storyboard_sheet.png,frame_N.png}
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');
const themes = process.argv.slice(2).length ? process.argv.slice(2) : ['ink', 'electric', 'daylight', 'block'];
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1600, height: 1000 }, deviceScaleFactor: 1.5 });
  const f = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 0.5 });
  const g = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  for (const pg of [p, f]) pg.on('pageerror', e => console.error('PAGE ERROR', e.message));
  const url = q => 'file://' + path.join(__dirname, 'concept.html') + q;
  for (const t of themes) {
    const out = path.join(__dirname, 'out', 'concept', t); fs.mkdirSync(out, { recursive: true });
    await p.goto(url(`?theme=${t}`)); await p.waitForFunction('window.READY === true');
    await (await p.$('#sheet')).screenshot({ path: path.join(out, 'storyboard_sheet.png') });
    for (let n = 1; n <= 9; n++) {
      await f.goto(url(`?theme=${t}&frame=${n}`)); await f.waitForFunction('window.READY === true');
      await f.screenshot({ path: path.join(out, `frame_${n}.png`) });
      await g.goto(url(`?theme=${t}&frame=${n}`)); await g.waitForFunction('window.READY === true');
      await g.screenshot({ path: path.join(out, `full_${n}.png`) });
    }
  }
  await b.close();
})();
