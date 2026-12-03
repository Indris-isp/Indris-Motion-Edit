// Renders video.html frame by frame.
//   node render.cjs                      full film -> out/frames/f00000.png (30 fps x SUB sub-frames)
//   node render.cjs --times 1,2.5,...    stills -> out/check/t_<time>.png
//   --sub N   render N sub-frames per frame (motion blur, blended later by encode.sh)
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const FPS = 30, SUB = +arg('--sub', 1), WORKERS = +arg('--workers', 6), times = arg('--times', null), SCALE = +arg('--scale', 1), JPEG = process.argv.includes('--jpeg'), OUTDIR = arg('--out', 'frames');
(async () => {
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const dir = path.join(__dirname, 'out', times ? 'check' : OUTDIR); if (!times) fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const jobs = [];
  if (times) times.split(',').forEach(t => jobs.push([+t, `t_${(+t).toFixed(2)}.${JPEG ? 'jpg' : 'png'}`]));
  else { const n = Math.round(41.15 * FPS); for (let f = 0; f < n; f++) for (let s = 0; s < SUB; s++) jobs.push([(f + s / SUB * 0.5) / FPS, `f${String(f * SUB + s).padStart(6, '0')}.${JPEG ? 'jpg' : 'png'}`]); }
  const t0 = Date.now(); let next = 0, done = 0;
  await Promise.all(Array.from({ length: WORKERS }, async () => {
    const p = await b.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: SCALE });
    p.on('pageerror', e => console.error('PAGE ERROR', e.message));
    await p.goto('file://' + path.join(__dirname, 'video.html')); await p.waitForFunction('window.READY === true', null, { timeout: 120000 });
    while (next < jobs.length) { const [t, name] = jobs[next++]; await p.evaluate(t => window.renderAt(t), t); await p.screenshot(JPEG ? { path: path.join(dir, name), type: 'jpeg', quality: 96 } : { path: path.join(dir, name), type: 'png' });
      if (++done % 300 === 0) console.log(done, '/', jobs.length, ((Date.now() - t0) / 1000).toFixed(0) + 's'); }
    await p.close();
  }));
  console.log('rendered', jobs.length, 'in', ((Date.now() - t0) / 1000).toFixed(0), 's'); await b.close();
})();
