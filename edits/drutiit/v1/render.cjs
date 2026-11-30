// Renders every frame of the animatic (30 fps, 1920x1080) into out/frames/<scene>/f00000.png.
//   node render.cjs              all scenes
//   node render.cjs desk,morph   only these
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

const FPS = 30, WORKERS = 4;
// scene, global start (s), duration (s): storyboard.md timings
const TIMELINE = [
  ['hook_pen', 0.0, 1.5], ['pharm', 1.5, 1.5], ['desk', 3.0, 5.4], ['stroke', 8.4, 0.6], ['morph', 9.0, 2.0], ['reveal', 11.0, 1.8], ['promise', 12.8, 2.2],
  ['s1_patient', 15.0, 5.0], ['s2_diag', 20.0, 5.0], ['s3_dose', 25.0, 7.0], ['s4_advice', 32.0, 5.0], ['s5_sign', 37.0, 5.0], ['s6_send', 42.0, 5.0],
  ['proof', 47.0, 3.0], ['tele', 50.0, 2.5], ['lockup', 52.5, 7.5],
];
fs.writeFileSync(path.join(__dirname, 'out', 'timeline.json'), JSON.stringify({ fps: FPS, scenes: TIMELINE.map(([name, start, dur]) => ({ name, start, dur, frames: Math.round(dur * FPS) })) }, null, 1));
const only = process.argv[2] ? process.argv[2].split(',') : null;

(async () => {
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  for (const [name, , dur] of TIMELINE) {
    if (only && !only.includes(name)) continue;
    const dir = path.join(__dirname, 'out', 'frames', name);
    fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
    const n = Math.round(dur * FPS), t0 = Date.now();
    const pages = await Promise.all(Array.from({ length: WORKERS }, async () => {
      const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
      page.setDefaultTimeout(240000);
      page.on('pageerror', e => console.error('PAGE ERROR', name, e.message));
      await page.goto('file://' + path.join(__dirname, 'scenes.html') + `?name=${name}`);
      await page.waitForFunction('window.READY === true', null, { timeout: 120000 });
      return page;
    }));
    let next = 0;
    await Promise.all(pages.map(async page => {
      while (next < n) {
        const f = next++;
        await page.evaluate(t => window.renderAt(t), f / FPS);
        await page.screenshot({ path: path.join(dir, `f${String(f).padStart(5, '0')}.png`) });
      }
    }));
    await Promise.all(pages.map(p => p.close()));
    console.log(`${name}: ${n} frames in ${((Date.now() - t0) / 1000).toFixed(0)} s`);
  }
  await browser.close();
})();
