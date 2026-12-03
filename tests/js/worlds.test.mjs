// #222: the style worlds besides today's look (static/world-<name>.js). What the owner's rules ask of every one of them:
// it draws the whole vocabulary itself (eyes, living things, faces of light, window motifs, the night behind the eyes,
// a window's sky, fire, trance, "you in the dream"); of a face only what the face rule lets through – a nose only in the rare moment;
// none of today's signs – hearts, stars, letters – but a form of its own; and it never talks to anyone.
// The files as text in Node; the drawing in a headless Chrome (tests/js/worlds.html).
// Run: node --test tests/js/worlds.test.mjs   (CHROME_BIN names the browser; KEEP=1 leaves the page open to look at)
import test from 'node:test';
import assert from 'node:assert/strict';
import path from 'node:path';
import { createRequire } from 'node:module';
import { readFileSync, readdirSync } from 'node:fs';
import { ROOT, findChrome, runPage } from './browser.mjs';

const require = createRequire(import.meta.url);
const chrome = findChrome();
const read = name => readFileSync(path.join(ROOT, name), 'utf8');
const FILES = readdirSync(path.join(ROOT, 'static')).filter(f => /^world-.*\.js$/.test(f));
const OTHERS = FILES.map(f => f.slice(6, -3)).filter(w => w !== 'classic');
const code = src => src.replace(/\/\*[\s\S]*?\*\//g, '').replace(/(^|[^:'"`\\])\/\/.*$/gm, '$1');   // without its comments

test('a world only draws: no network, no export of a picture, no storage – it is handed the camera\'s picture for "you in the dream"', () => {
  for (const f of FILES) {
    const src = read(`static/${f}`);
    for (const word of ['fetch', 'WebSocket', 'XMLHttpRequest', 'sendBeacon', 'toBlob', 'toDataURL', '.send(', 'postMessage', 'localStorage', 'indexedDB', 'captureStream', 'import(', 'getUserMedia', 'document.cookie']) {
      assert.ok(!src.includes(word), `${f} must not use ${word}`);
    }
  }
});

test('the worlds besides today\'s look: a nose only by the face rule, no letters, nothing an old phone cannot draw every frame', () => {
  const vis = require('../../static/dreamvis.js');
  assert.ok(OTHERS.length > 0);
  for (const w of OTHERS) {
    const src = code(read(`static/world-${w}.js`));
    assert.ok(/DreamVis\.of\(\s*\w+\s*,\s*'nose'\)/.test(src), `world-${w}.js asks the face rule for the nose`);
    assert.ok(!/nostril|grin|teeth/i.test(src), `world-${w}.js draws no nostrils, no grin`);
    assert.ok(!/fillText|strokeText|\.font\s*=/.test(src), `world-${w}.js writes no letters`);
    assert.ok(!/shadowBlur|shadowColor/.test(src), `world-${w}.js casts no shadows (old phones)`);
    for (const part of [...src.matchAll(/DreamVis\.of\(\s*\w+\s*,\s*'([^']*)'/g)].map(m => m[1])) assert.ok(part in vis.PARTS, `world-${w}.js asks the face rule for '${part}', which it does not know`);
  }
});

test('the test pages load every world', () => {
  for (const page of ['tests/js/worlds.html', 'tests/js/style.html', 'tests/js/you.html']) {
    for (const f of FILES) assert.ok(read(page).includes(`<script src="/static/${f}"></script>`), `${page} loads ${f}`);
  }
});

function apart(a, b) {                                 // two small pictures: how far apart on average
  const x = Buffer.from(a, 'base64'), y = Buffer.from(b, 'base64');
  let sum = 0;
  for (let i = 0; i < x.length; i++) sum += Math.abs(x[i] - y[i]);
  return sum / x.length;
}
const lit = a => { const x = Buffer.from(a, 'base64'); let n = 0; for (const v of x) if (v > 40) n++; return n / x.length; };

test('the worlds, drawn in a browser', { skip: chrome ? false : 'no Chrome or Chromium found (CHROME_BIN names one)' }, async t => {
  const r = await runPage(chrome, 'worlds.html', { gl: false });   // Canvas 2D only: the software WebGL made the page run close to the 90 s limit in CI
  assert.equal(r.error, '');
  assert.deepEqual(Object.keys(r.worlds).sort(), [...OTHERS].sort());
  for (const [name, w] of Object.entries(r.worlds)) {
    await t.test(`${name}: every scene is drawn without an error, in a look of its own`, () => {
      assert.equal(w.error, '');
      for (const [scene, pic] of Object.entries(w.scenes)) {
        // (a face is little by the rule: a sign on the forehead, the rest only in the rare moment)
        assert.ok(lit(pic) > (scene.startsWith('faces') ? 0.0002 : 0.004), `${name}, ${scene}: something is drawn (${(lit(pic) * 100).toFixed(2)} % lit)`);
        const d = apart(pic, r.classic[scene]);
        t.diagnostic(`${name}, ${scene}: ${d.toFixed(1)} away from today's look`);
        assert.ok(d > 1.5, `${name}, ${scene}: looks like today's look (${d.toFixed(2)} apart)`);
      }
      t.diagnostic(`${name}: all scenes in ${w.ms} ms (software rendering)`);
    });
    await t.test(`${name}: the full vocabulary – every part and every window motif is its own`, () => {
      assert.deepEqual(w.own, ['eye', 'life', 'face', 'back', 'sky', 'fire', 'trance', 'you']);
      assert.deepEqual(w.ownMotifs.sort(), ['cube', 'fork', 'mandala', 'penrose', 'stairs', 'third']);
      assert.ok(w.modes.length >= 3 && new Set(w.modes).size === w.modes.length, `${w.modes.length} faces of light`);
      assert.ok(w.frames.length >= 2, 'frames around "you in the dream"');
    });
    await t.test(`${name}: the face rule – mostly only the eyes, a nose only in the rare moment`, () => {
      for (const part of w.parts) assert.ok(['eyes', 'lids', 'lashes', 'shadow', 'brows', 'crease', 'mark', 'mouth', 'nose', 'outline', 'hair'].includes(part), `asks the rule for '${part}'`);
      for (const [mode, f] of Object.entries(w.faces)) {
        assert.equal(f.eyesOnly, 0, `${mode}: nothing of a face while only the eyes show`);
        assert.ok(f.nose <= 6, `${mode}: with the hints alone the place of the nose stays empty (${f.nose})`);
        assert.ok(f.noseRare > 60, `${mode}: in the rare moment the nose shows (${f.noseRare})`);
        assert.ok(f.hints > 150, `${mode}: the hints show (${f.hints} pixels)`);
        assert.ok(f.rare > f.hints * 1.3, `${mode}: the rare moment adds mouth and outline (${f.hints} → ${f.rare} pixels)`);
      }
      assert.ok(w.browShows > 50, `the eye's brow comes with the hints (${w.browShows})`);
    });
    if (w.weak) await t.test(`${name}: lighter on a weak device, and all of it again on one that keeps up`, () => {
      const { calls, motif, back } = w.weak;
      t.diagnostic(`${name}: drawings by tier – scenes ${calls[2]} / ${calls[1]} / ${calls[0]}, a window's motif ${motif[2].calls} / ${motif[1].calls} / ${motif[0].calls}`);
      assert.ok(calls[1] < calls[2] * 0.9 && calls[0] < calls[1] * 0.9 && calls[0] < calls[2] * 0.65, `fewer drawings the weaker the device: ${calls[2]}, ${calls[1]}, ${calls[0]}`);
      assert.ok(motif[1].calls < motif[2].calls * 0.5 && motif[0].calls < motif[2].calls * 0.5, `a window's motif: ${motif[2].calls}, ${motif[1].calls}, ${motif[0].calls}`);
      for (const tier of [1, 0]) assert.ok(motif[tier].lit > motif[2].lit * 0.6 && motif[tier].lit < motif[2].lit * 1.4, `the motif is as large at tier ${tier}: ${motif[tier].lit} lit pixels (all of it: ${motif[2].lit})`);
      assert.deepEqual(back, [], 'told that the device keeps up, every scene is the picture it was');
    });
    if (w.lighter) await t.test(`${name}: fewer lines on a weak device, and all of them again on one that keeps up`, () => {
      const L = w.lighter;
      t.diagnostic(`${name}: points drawn by tier – ${L[2]} / ${L[1]} / ${L[0]}; a window's third eye ${L.third2} / ${L.third1} / ${L.third0}, its mandala ${L.mandala2} / ${L.mandala1} / ${L.mandala0}`);
      assert.ok(L[1] < L[2] * 0.95 && L[0] < L[1] * 0.95 && L[0] < L[2] * 0.8, `fewer points the weaker the device: ${L[2]}, ${L[1]}, ${L[0]}`);
      for (const kind of ['third', 'mandala']) assert.ok(L[kind + 0] < L[kind + 2] * 0.8, `a window's ${kind}: ${L[kind + 2]}, ${L[kind + 1]}, ${L[kind + 0]}`);
      assert.deepEqual(w.lighterBack, [], 'told that the device keeps up, every scene is the picture it was');
    });
    await t.test(`${name}: none of today's signs – a form of its own for each, no letters`, () => {
      assert.deepEqual(w.borrowed, { life: [], pupils: [] }, 'nothing drawn by today\'s look where it draws a heart, a star, a letter');
      assert.equal(w.letters, 0);
      for (const [sign, n] of Object.entries(w.signs)) assert.ok(n > 40, `${sign}: its own form shows (${n} pixels)`);
    });
  }
});
