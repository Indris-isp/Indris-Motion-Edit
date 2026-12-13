// Renders the four design directions: out/options/<theme>/shot_1..9.png
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');
const themes = process.argv.slice(2).length ? process.argv.slice(2) : ['ink', 'electric', 'daylight', 'block'];
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on('pageerror', e => console.error('PAGE ERROR', e.message));
  for (const t of themes) {
    const out = path.join(__dirname, 'out', 'options', t); fs.mkdirSync(out, { recursive: true });
    for (let n = 1; n <= 9; n++) {
      await p.goto('file://' + path.join(__dirname, 'storyboard.html') + `?shot=${n}&theme=${t}`);
      await p.waitForFunction('window.READY === true');
      await p.screenshot({ path: path.join(out, `shot_${n}.png`) });
    }
  }
  await b.close();
})();
