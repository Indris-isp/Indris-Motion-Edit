// Renders the neuform animatic from the storyboard page's master player (?render mode), then encodes with ffmpeg.
// Usage: node render.cjs [--from N --to M] [--still t1,t2,...]
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');
const { execFileSync } = require('child_process');

const FPS = 30, WORKERS = 4, DURATION = 45.13;
const TOTAL = Math.round(DURATION * FPS);
const args = process.argv.slice(2);
const get = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const outDir = path.resolve(__dirname, 'out');
const framesDir = path.join(outDir, 'frames');

// The storyboard page is a body fragment: wrap it in a full document so it renders in standards mode.
fs.mkdirSync(framesDir, { recursive: true });
const page = fs.readFileSync(path.resolve(__dirname, '../storyboard/storyboard_page.html'), 'utf8');
const wrapper = path.join(outDir, 'render.html');
fs.writeFileSync(wrapper, '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=1080"></head><body>' + page + '</body></html>');
const url = 'file://' + wrapper + '?render=1';

async function openPage(browser) {
  const p = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  p.on('pageerror', e => console.error('PAGE ERROR', e.message));
  await p.goto(url);
  await p.waitForFunction('window.READY === true', null, { timeout: 60000 });
  return p;
}

(async () => {
  const browser = await chromium.launch();
  const stills = get('--still', null);
  if (stills) {
    const p = await openPage(browser);
    for (const t of stills.split(',').map(Number)) {
      await p.evaluate(t => window.renderAt(t), t);
      await p.screenshot({ path: path.join(outDir, `still_${t.toFixed(2)}.png`) });
    }
    await browser.close(); return;
  }
  const from = +get('--from', 0), to = +get('--to', TOTAL);
  const pages = await Promise.all(Array.from({ length: WORKERS }, () => openPage(browser)));
  let next = from, done = 0; const t0 = Date.now();
  await Promise.all(pages.map(async p => {
    while (next < to) {
      const f = next++;
      await p.evaluate(t => window.renderAt(t), f / FPS);
      await p.screenshot({ path: path.join(framesDir, `f${String(f).padStart(4, '0')}.png`) });
      if (++done % 120 === 0) console.log(`${done}/${to - from} frames · ${((Date.now() - t0) / 1000).toFixed(0)}s`);
    }
  }));
  await browser.close();
  if (from === 0 && to === TOTAL) {
    execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', path.join(framesDir, 'f%04d.png'),
      '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-pix_fmt', 'yuv420p', '-tune', 'animation', path.join(outDir, 'video_silent.mp4')], { stdio: 'inherit' });
    console.log('wrote out/video_silent.mp4');
  }
})();
