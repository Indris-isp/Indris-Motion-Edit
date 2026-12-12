// Renders each storyboard still to out/stills/shot_N.png (1080x1920).
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');
(async () => {
  const out = path.join(__dirname, 'frames'); fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  p.on('pageerror', e => console.error('ERR', e.message));
  for (const n of (process.argv[2] || '1,2,3,4,5,6,7,8,9,10').split(',')) {
    await p.goto('file://' + path.join(__dirname, 'frames.html') + '?f=' + n);
    await p.waitForFunction('window.READY === true'); await p.waitForTimeout(300);
    await p.screenshot({ path: path.join(out, `frame_${String(n).padStart(2,"0")}.png`) });
  }
  await b.close();
})();
