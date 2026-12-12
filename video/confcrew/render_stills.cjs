// Renders the 7 storyboard stills (1080x1920) and a contact sheet into out/.
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');
const out = path.join(__dirname, 'out'); fs.mkdirSync(out, { recursive: true });
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on('pageerror', e => console.error('PAGE ERROR', e.message));
  for (let n = 1; n <= 9; n++) {
    await p.goto('file://' + path.join(__dirname, 'storyboard.html') + '?shot=' + n);
    await p.waitForFunction('window.READY === true');
    await p.screenshot({ path: path.join(out, `shot_${n}.png`) });
  }
  await b.close();
})();
