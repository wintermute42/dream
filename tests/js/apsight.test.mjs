// #367: the autopilot sees its own picture (static/apsight.js) – what a small picture measures, what the tracker makes
// of a sequence of them (standstill, repetition, darkness, mush) and what it advises. Painted pictures, no browser.
// Run: node --test tests/js/apsight.test.mjs
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { test } from 'node:test';

const require = createRequire(import.meta.url);
const A = require('../../static/apsight.js');
const W = 48, H = 48, S = 1000;

let seed = 7;
const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
function paint(f, w = W, h = H) {
  const a = new Uint8ClampedArray(w * h * 4);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const [r, g, b] = f(x, y), p = (y * w + x) * 4;
    a[p] = r; a[p + 1] = g; a[p + 2] = b; a[p + 3] = 255;
  }
  return a;
}
function hsv(h, s, v) {
  const f = n => { const k = (n + h * 6) % 6; return v * (1 - s * Math.max(0, Math.min(k, 4 - k, 1))) * 255; };
  return [f(5), f(3), f(1)];
}
const grey = v => () => [v, v, v];
const pictures = {
  black: () => paint(grey(0)),
  white: () => paint(grey(255)),
  single: () => paint(() => [200, 40, 50]),
  mush: () => paint(() => { const v = 118 + rnd() * 18; return [v, v - 3, v + 2]; }),
  noise: () => paint(() => [rnd() * 255, rnd() * 255, rnd() * 255]),
  motif: () => paint((x, y) => ((x - 20) ** 2 + (y - 22) ** 2 < 120) ? [240, 200, 60] : (y > 34 ? [30, 60, 140] : [20, 20, 30])),
  rainbow: () => paint(x => hsv(x / W, 0.9, 0.9)),
};
const m = name => A.measure(pictures[name](), W, H);
const KEYS = ['luma', 'contrast', 'sat', 'colours', 'structure', 'fine'];

// a scene: a light disc on a dark ground, wherever and in whatever hue
function scene(cx, cy, hue = 0.1) {
  const fg = hsv(hue % 1, 0.5, 0.95), bg = hsv((hue + 0.5) % 1, 0.6, 0.15);
  return paint((x, y) => ((x - cx) ** 2 + (y - cy) ** 2 < 100) ? fg : bg);
}
const sequences = {
  standing: () => scene(24, 24),
  slow: t => scene(10 + t * 0.15, 24),                                              // half a pixel every 3 s… along
  every20: t => { const a = 2 * Math.PI * t / 20; return scene(24 + 12 * Math.cos(a), 24 + 12 * Math.sin(a)); },
  drifting: t => scene(24 + 12 * Math.cos(t / 4), 24 + 12 * Math.sin(t / 5.5), t / 300),   // as lively as the live dream
};
/** plays a sequence: f(t s) → picture, every `step` s until `until` s; calls look(state, t) after each */
function play(f, until, { step = 0.5, tracker = A.create(), from = 0, look } = {}) {
  for (let t = from; t <= until + 1e-9; t += step) {
    tracker.add(A.measure(f(t), W, H), t * S);
    if (look) look(tracker.state(t * S), t);
  }
  return tracker;
}

test('measure: every value lies in 0..1, for any size', () => {
  for (const name of Object.keys(pictures)) {
    const r = m(name);
    for (const k of KEYS) assert.ok(r[k] >= 0 && r[k] <= 1, `${name}.${k} = ${r[k]}`);
    assert.equal(r.sig.length, A.SIG * A.SIG + A.HUES);
  }
  const wide = A.measure(paint((x, y) => hsv(x / 64, 0.8, y / 36), 64, 36), 64, 36);
  for (const k of KEYS) assert.ok(wide[k] >= 0 && wide[k] <= 1);
  const tiny = A.measure(paint(grey(90), 16, 16), 16, 16);
  assert.ok(Math.abs(tiny.luma - 90 / 255) < 0.01);
});

test('measure: black, white and one colour', () => {
  const b = m('black'), w = m('white'), c = m('single');
  assert.equal(b.luma, 0); assert.equal(b.contrast, 0); assert.equal(b.sat, 0); assert.equal(b.colours, 0);
  assert.ok(w.luma > 0.999); assert.equal(w.sat, 0);
  for (const r of [b, w, c]) { assert.equal(r.structure, 0); assert.equal(r.fine, 0, 'nothing differs: no fine structure'); }
  assert.ok(c.sat > 0.7, 'one strong colour is saturated'); assert.ok(c.colours < 0.01, '… but only one hue');
  assert.ok(c.contrast < 0.01);
});

test('measure: grey mush and fine noise are fine, without coarse structure', () => {
  const mush = m('mush'), noise = m('noise');
  assert.ok(mush.contrast < 0.08, `mush contrast ${mush.contrast}`);
  assert.ok(mush.sat < 0.1 && mush.colours < 0.2, 'mush is grey');
  for (const r of [mush, noise]) {
    assert.ok(r.fine > 0.6, `fine ${r.fine}`);
    assert.ok(r.structure < 0.05, `structure ${r.structure}`);
  }
  assert.ok(noise.contrast > 0.3 && noise.colours > 0.9, 'coloured noise: contrast and all hues, still noise');
});

test('measure: a clear motif has large shapes, the rainbow every hue', () => {
  const motif = m('motif'), rainbow = m('rainbow'), noise = m('noise');
  assert.ok(motif.structure > 0.1, `motif structure ${motif.structure}`);
  assert.ok(motif.fine < 0.3, `motif fine ${motif.fine}`);
  assert.ok(motif.contrast > 0.3);
  assert.ok(motif.colours > 0.15 && motif.colours < 0.7, 'a few hues');
  assert.ok(rainbow.colours > 0.9, `rainbow colours ${rainbow.colours}`);
  assert.ok(rainbow.sat > 0.8 && rainbow.fine < 0.35);
  assert.ok(motif.fine < noise.fine - 0.3 && motif.structure > noise.structure + 0.1, 'shapes and noise are told apart');
});

test('measure: well under a millisecond at 48×48', () => {
  const pic = pictures.noise();
  for (let i = 0; i < 200; i++) A.measure(pic, W, H);
  const n = 1000, t0 = process.hrtime.bigint();
  for (let i = 0; i < n; i++) A.measure(pic, W, H);
  const ms = Number(process.hrtime.bigint() - t0) / n / 1e6;
  assert.ok(ms < 0.5, `${ms.toFixed(3)} ms per picture`);
});

test('shrink: k × k pixels become their average', () => {
  const px = new Uint8ClampedArray(4 * 4 * 4);
  for (let i = 0; i < 16; i++) px.set([(i % 4) < 2 ? 0 : 200, 100, i < 8 ? 40 : 80, 255], i * 4);
  const out = A.shrink(px, 4, 4, 2);
  assert.deepEqual([...out], [0, 100, 40, 255, 200, 100, 40, 255, 0, 100, 80, 255, 200, 100, 80, 255]);
  const lines = new Uint8ClampedArray(8 * 8 * 4);
  for (let i = 0; i < 64; i++) lines.set((i % 2) ? [255, 255, 255, 255] : [0, 0, 0, 255], i * 4);
  assert.ok([...A.shrink(lines, 8, 8, 4)].filter((_, i) => i % 4 === 0).every(v => v === 128 || v === 127), 'fine lines become an even grey');
});

test('distance: the same picture is 0, a moved disc a little, black against white far', () => {
  const a = A.measure(scene(20, 24), W, H).sig;
  assert.equal(A.distance(a, A.measure(scene(20, 24), W, H).sig), 0);
  const near = A.distance(a, A.measure(scene(22, 24), W, H).sig), far = A.distance(a, A.measure(scene(36, 30), W, H).sig);
  assert.ok(near > 0 && near < far, `${near} < ${far}`);
  assert.ok(A.distance(m('black').sig, m('white').sig) > 0.6);
  assert.ok(A.distance(A.measure(scene(20, 24, 0.1), W, H).sig, A.measure(scene(20, 24, 0.6), W, H).sig) > 0.1, 'another hue differs');
  assert.equal(A.distance(null, a), 1);
});

test('a standing picture: still after a while, not a loop', () => {
  let stillAt = null;
  const tr = play(sequences.standing, 120, { look: (s, t) => { if (s.flags.still && stillAt === null) stillAt = t; } });
  const s = tr.state(120 * S);
  assert.ok(stillAt >= A.FLAGS.still.minOn && stillAt < 30, `still from ${stillAt} s`);
  assert.ok(s.motion < 0.01); assert.ok(s.same > 0.95, 'it resembles itself');
  assert.equal(s.flags.loop, false, 'standing is no loop');
  assert.ok(Math.abs(s.since.still - (120 - stillAt + A.FLAGS.still.minOn)) < 1.5, `since ${s.since.still}`);
  assert.deepEqual(A.advise(s).map(a => a.do), ['new_chapter', 'more_move'], 'long still: a new chapter first');
});

test('barely creeping: that is standing for the live dream (it only shimmers in place), but no loop', () => {
  const tr = play(sequences.slow, 180);
  const s = tr.state(180 * S);
  assert.ok(s.motion > 0.01 && s.motion < A.FLAGS.still.on, `motion ${s.motion}`);
  assert.equal(s.flags.still, true);
  assert.equal(s.flags.loop, false); assert.ok(s.same < 0.6, `same ${s.same}`);
});

test('the same picture every 20 s: a loop', () => {
  let loopAt = null;
  const tr = play(sequences.every20, 150, { look: (s, t) => { if (s.flags.loop && loopAt === null) loopAt = t; } });
  const s = tr.state(150 * S);
  assert.ok(loopAt !== null && loopAt < 70, `loop from ${loopAt} s`);
  assert.ok(s.flags.loop && s.same > 0.8 && s.motion > 0.5);
  assert.equal(s.flags.still, false);
  assert.deepEqual(A.advise(s).map(a => a.do), ['new_chapter', 'key']);
});

test('steadily drifting: moving, nothing comes back, nothing to advise', () => {
  const tr = play(sequences.drifting, 280, { look: (s, t) => { if (t > 5) { assert.equal(s.flags.loop, false, `loop at ${t}`); assert.equal(s.flags.still, false); } } });
  const s = tr.state(280 * S);
  assert.ok(s.same < 0.5, `same ${s.same}`);
  assert.deepEqual(A.advise(s), []);
});

test('dark, washed out, flat and busy sequences raise their flag – after their minimum time', () => {
  const cases = { black: 'dark', white: 'blown', mush: 'flat', noise: 'busy' };
  for (const [pic, flag] of Object.entries(cases)) {
    let at = null;
    play(() => pictures[pic](), 30, { look: (s, t) => { if (s.flags[flag] && at === null) at = t; } });
    assert.ok(at !== null, `${pic}: ${flag}`);
    assert.ok(at >= A.FLAGS[flag].minOn, `${pic}: ${flag} only after ${A.FLAGS[flag].minOn} s (was ${at})`);
  }
  const busy = play(() => pictures.noise(), 30).state(30 * S);
  assert.equal(busy.flags.flat, false, 'noise with contrast is busy, not flat');
  assert.deepEqual(A.advise(busy).map(a => a.do).slice(0, 2), ['less_strength', 'less_layer']);
});

test('a short dark moment raises nothing; a clear motif raises nothing', () => {
  const f = t => (t >= 10 && t < 11.5 ? pictures.black() : scene(24 + Math.sin(t) * 8, 24));
  play(f, 40, { look: (s, t) => assert.equal(s.flags.dark, false, `dark at ${t}`) });
  const s = play(() => pictures.motif(), 15, { look: s => { for (const k of ['dark', 'blown', 'flat', 'busy']) assert.equal(s.flags[k], false, k); } }).state(15 * S);
  assert.equal(s.flags.loop, false);
});

test('flags do not flicker at their threshold', () => {
  // brightness wandering around the dark threshold, frame by frame
  const th = A.FLAGS.dark.on * 255;
  let changes = 0, was = false;
  play(t => paint(grey(th + (rnd() - 0.5) * 14 + Math.sin(t * 3) * 4)), 120, { step: 0.25, look: s => { if (s.flags.dark !== was) { changes++; was = s.flags.dark; } } });
  assert.ok(changes <= 1, `dark changed ${changes} times`);
  // contrast around the flat threshold
  changes = 0; was = false;
  const c = A.FLAGS.flat.on * 0.5 * 255;           // contrast = sd / 0.5: half the picture ±c
  play(t => { const k = c * (1 + 0.25 * Math.sin(t * 2.3) + 0.15 * (rnd() - 0.5)); return paint(x => grey(128 + (x < W / 2 ? k : -k))()); }, 120,
    { step: 0.25, look: s => { if (s.flags.flat !== was) { changes++; was = s.flags.flat; } } });
  assert.ok(changes <= 1, `flat changed ${changes} times`);
  // motion near the still threshold: a disc that creeps and stops by turns
  changes = 0; was = false;
  play(t => scene(10 + Math.floor(t / 4) * 0.4, 24), 200, { look: s => { if (s.flags.still !== was) { changes++; was = s.flags.still; } } });
  assert.ok(changes <= 1, `still changed ${changes} times`);
});

test('a flag goes again once its cause is gone; since counts from when it came', () => {
  const tr = play(() => pictures.black(), 20);
  let s = tr.state(20 * S);
  assert.ok(s.flags.dark); assert.ok(Math.abs(s.since.dark - 20) < 1, `since ${s.since.dark}`);
  play(t => scene(24 + Math.sin(t) * 8, 24), 40, { tracker: tr, from: 20.5 });
  s = tr.state(40 * S);
  assert.equal(s.flags.dark, false); assert.equal(s.since.dark, 0);
});

test('the history stays small; empty and odd input are harmless', () => {
  const tr = play(sequences.drifting, 900, { step: 0.25 });
  assert.ok(tr.size() < A.SAME_AGE[1] + 40, `${tr.size()} pictures kept`);
  const e = A.create();
  const s = e.state(0);
  assert.equal(s.motion, 0); assert.deepEqual(Object.values(s.flags), [false, false, false, false, false, false]);
  e.add(null, 0); e.add({}, 1); e.add(m('motif'), 5 * S); e.add(m('motif'), 5 * S);  // the same time twice: ignored
  assert.equal(e.size(), 1);
  assert.deepEqual(A.advise(null), []); assert.deepEqual(A.advise({}), []);
});

test('advise: most urgent first, each action once', () => {
  const all = { dark: true, blown: false, flat: true, busy: true, loop: true, still: true };
  const out = A.advise({ flags: all, since: { still: 5 } });
  assert.deepEqual(out.map(a => a.do), ['brighter', 'more_strength', 'key', 'less_strength', 'less_layer', 'new_chapter', 'more_move']);
  for (const a of out) assert.ok(typeof a.why === 'string' && a.why.length > 5);
  const DO = new Set(['key', 'less_layer', 'less_strength', 'more_strength', 'more_move', 'brighter', 'new_chapter']);
  for (const f of Object.keys(all)) for (const a of A.advise({ flags: { [f]: true }, since: { [f]: 100 } })) assert.ok(DO.has(a.do), a.do);
  assert.deepEqual(A.advise({ flags: { still: true }, since: { still: 10 } }).map(a => a.do), ['more_move'], 'briefly still: only more movement');
});
