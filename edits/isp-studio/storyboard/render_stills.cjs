// Renders every .fr frame in frames.html to stills/sNN.png (1920x1080).
const { chromium } = require('playwright');
const path = require('path'); const fs = require('fs');
(async () => {
  const out = path.join(__dirname, 'stills'); fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 2000, height: 1200 }, deviceScaleFactor: 1 });
  await p.goto('file://' + path.join(__dirname, 'frames.html'));
  await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(500);
  const ids = await p.$$eval('.fr', els => els.map(e => e.id));
  for (const id of ids) await (await p.$('#' + id)).screenshot({ path: path.join(out, id + '.png') });
  console.log('rendered', ids.length); await b.close();
})();
