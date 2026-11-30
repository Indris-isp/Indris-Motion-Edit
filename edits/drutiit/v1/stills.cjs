// Renders the approval stills for every designed beat (kit pattern: scenes.html + renderAt(t), headless Chromium).
//   node stills.cjs            all beats
//   node stills.cjs desk,morph only these scenes
// Writes out/stills/<beat>_<scene>_<t>.png (1920x1080) and out/stills/index.json for the board.
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

// beat, scene, global start (s), stills (scene-local s), VO, what the still shows
const BEATS = [
  ['01', 'hook_pen', 0.0, [0.12, 0.75, 1.42], '“Can you read this?”', ['macro: nib mid-stroke', 'pull-back', 'whole pad + question']],
  ['02', 'pharm', 1.5, [0.4, 1.35], '“Neither can your pharmacist.”', ['slip vs pharmacy shelves', '“?” on the dose']],
  ['03', 'desk', 3.0, [0.12, 2.6], '“Misread doses. Lost slips. Notes rewritten. Again.”', ['pill 1 dropping', 'three pains landed · counter']],
  ['04', 'desk', 3.0, [4.75, 5.3], '“And the queue keeps growing.”', ['slips fly in', 'push-in fills the frame']],
  ['05', 'stroke', 8.4, [0.3], '(silence)', ['one stroke, held']],
  ['06', 'morph', 9.0, [0.12, 0.74, 1.95], '“Now imagine it… crystal clear.”', ['ink lifts, paper dissolves', 'the line is straight', 'six rows + card']],
  ['07', 'reveal', 11.0, [0.1, 1.6], '“Meet MediCare, by Druti IT.”', ['light sweep on the screen', 'pull-back: the laptop']],
  ['08', 'promise', 12.8, [1.3, 1.96], '“Under a minute. Watch the clock.”', ['promise + stopwatch', 'dive into the screen']],
  ['09', 's1_patient', 15.0, [1.4, 3.6], '“Step one: open your patient…”', ['typing + results', 'patient card + allergy']],
  ['10', 's2_diag', 20.0, [3.1, 4.3], '“Two: add symptoms and diagnosis…”', ['typing “vir” + suggestions', 'diagnosis chip added']],
  ['11', 's3_dose', 25.0, [3.7, 4.9, 6.7], '“Three: pick medicines… dose in three taps.”', ['two taps in', '1 + 0 + 1 · 3 taps', 'rows in the list']],
  ['12', 's4_advice', 32.0, [1.2, 3.4], '“Four: tests, advice, and a follow-up date.”', ['cards rise', 'follow-up 7 Dec']],
  ['13', 's5_sign', 37.0, [1.0, 3.6], '“Five: preview, and sign it digitally.”', ['the clean page', 'signed']],
  ['14', 's6_send', 42.0, [1.9, 4.8], '“Six: send. Straight to the pharmacy…”', ['paths to pharmacy + phone', 'clock stops 00:31']],
  ['15', 'proof', 47.0, [0.9, 2.6], '“Readable. Signed. Synced.”', ['word 2', 'all three']],
  ['16', 'tele', 50.0, [1.9], '“Even inside a video consultation.”', ['telehealth + claims']],
  ['17', 'lockup', 52.5, [1.3, 4.2], '“MediCare, by Druti IT. Book your free consultation…”', ['logo + tagline', 'CTA clicked, hold']],
];

const only = process.argv[2] ? process.argv[2].split(',') : null;
const out = path.join(__dirname, 'out', 'stills');
fs.mkdirSync(out, { recursive: true });

(async () => {
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const index = fs.existsSync(path.join(out, 'index.json')) ? JSON.parse(fs.readFileSync(path.join(out, 'index.json'))) : {};
  for (const [beat, scene, g0, ts, vo, notes] of BEATS) {
    if (only && !only.includes(scene) && !only.includes(beat)) continue;
    const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
    page.setDefaultTimeout(240000);
    page.on('pageerror', e => console.error('PAGE ERROR', scene, e.message));
    await page.goto('file://' + path.join(__dirname, 'scenes.html') + `?name=${scene}`);
    await page.waitForFunction('window.READY === true', null, { timeout: 90000 });
    index[beat] = { scene, vo, stills: [] };
    for (let i = 0; i < ts.length; i++) {
      await page.evaluate(t => window.renderAt(t), ts[i]);
      const f = `${beat}_${scene}_${ts[i].toFixed(2)}.png`;
      await page.screenshot({ path: path.join(out, f) });
      index[beat].stills.push({ file: f, t: +(g0 + ts[i]).toFixed(2), note: notes[i] });
      console.log(f);
    }
    await page.close();
  }
  fs.writeFileSync(path.join(out, 'index.json'), JSON.stringify(index, null, 1));
  await browser.close();
})();
