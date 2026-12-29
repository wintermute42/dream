// #204: the WebGL 2 chain of the stage and the output windows (static/gl-stage.js) against the Canvas 2D drawing
// (static/fx.js): tests/js/gl-stage.html draws every effect and every step of the chain both ways in a headless Chrome
// (software WebGL is enough) and this test reads how far the pictures are apart.
// Run: node --test tests/js/gl-stage.test.mjs   (CHROME_BIN names the browser; KEEP=1 leaves the page open to look at)
import test from 'node:test';
import assert from 'node:assert/strict';
import path from 'node:path';
import { readFileSync } from 'node:fs';
import { ROOT, findChrome, runPage } from './browser.mjs';

// how far the two drawings may be apart: the mean per colour channel (of 255) and the share of pixels that differ
// clearly (edges of wedges, slices and dots, where the two draw their antialiasing differently)
const MEAN = 4, FAR = 2.5;
// these must change the picture at all, so a shader that does nothing cannot pass
const UNCHANGED_OK = ['cross-fade', 'square picture covers'];

const chrome = findChrome();
test('WebGL 2 chain against the Canvas 2D drawing', { skip: !chrome && !process.env.CI ? 'no Chrome or Chromium found (set CHROME_BIN)' : false }, async t => {
  assert.ok(chrome, 'no Chrome or Chromium found (set CHROME_BIN)');
  const report = await runPage(chrome, 'gl-stage.html');
  assert.equal(report.error, '', report.error);
  assert.equal(report.renderer, 'webgl2', 'the browser gave no WebGL 2 context');
  assert.equal(report.forced, 'canvas', 'the Canvas 2D drawing can be asked for');
  for (const c of report.cases) {
    await t.test(c.name, st => {
      st.diagnostic(`mean difference ${c.mean}, clearly different pixels ${c.far} %`);
      assert.ok(c.mean <= MEAN && c.far <= FAR, `${c.name}: mean difference ${c.mean} (≤ ${MEAN}), clearly different pixels ${c.far} % (≤ ${FAR})`);
      if (!UNCHANGED_OK.includes(c.name)) assert.ok(c.changed > 1, `${c.name}: the picture did not change (${c.changed})`);
    });
  }
  await t.test('#380: the persons stay as the input shows them, around them the dream', st => {
    const p = report.people, near = (c, want, d = 10) => c.every((v, i) => Math.abs(v - want[i]) <= d);
    st.diagnostic(JSON.stringify(p));
    assert.ok(near(p.none, [64, 64, 64]), 'without persons the picture is the dream');
    assert.ok(near(p.kept, [32, 192, 64]), 'inside the outline: the input itself');
    assert.ok(near(p.around, [64, 64, 64]), 'far from the person: the dream');
    const b = p.beside;                                    // green from just inside the outline to beyond it
    assert.ok(b[0] > 180 && b[b.length - 1] < 75 && b.every((v, i) => !i || v <= b[i - 1] + 2), 'from the person to the dream, never back');
    assert.ok(b.findIndex(v => v < 180) > 5, 'a little wider than the outline');
    assert.ok(b.some(v => v > 80 && v < 170), 'it runs out softly: no hard rim');
    assert.ok(near(p.half, [48, 128, 64], 14), 'half way: half of each');
    assert.ok(near(p.dim, [16, 96, 32], 14), 'the master dims the persons too');
    assert.ok(near(p.fx, [32, 192, 64]), 'an effect (a colour rotation) lies on the dream, never on the persons');
  });
  await t.test('every effect of fx.js is compared', () => {
    const fx = readFileSync(path.join(ROOT, 'static', 'fx.js'), 'utf8');
    const names = [...fx.match(/const ORDER = \[(.*?)\]/)[1].matchAll(/'(\w+)'/g), ...fx.match(/const FILTERS = \[(.*?)\]/)[1].matchAll(/'(\w+)'/g)].map(m => m[1]);
    assert.ok(names.length >= 12);
    for (const n of names) assert.ok(report.cases.some(c => c.name === n), `no comparison for the effect ${n}`);
  });
  await t.test('a new picture under the smoothing: what is shown does not jump back (#215)', st => {
    st.diagnostic(`difference to the frame before: Canvas 2D ${report.kept.canvas}, WebGL 2 ${report.kept.webgl}`);
    for (const k of ['canvas', 'webgl']) assert.ok(report.kept[k] <= MEAN, `${k}: the smoothed picture moved when the new one took over (${report.kept[k]} > ${MEAN})`);
  });
  await t.test('the chain draws sparingly (#210)', () => {
    const s = report.sparing;
    assert.equal(s.still, 0, 'a still picture is not drawn again');
    assert.equal(s.changed, 1, 'a change is drawn');
    assert.ok(s.settling >= 5 && s.settling <= 25, `the smoothing draws while it catches up, then rests (${s.settling} of 60 frames)`);
    assert.equal(s.settled, 0, 'the smoothing at rest draws nothing');
    assert.ok(s.caughtUp <= MEAN, `at rest the smoothed picture is the newest one (${s.caughtUp})`);
    assert.ok(s.woken >= 4, `a new picture wakes the smoothing (${s.woken})`);
    assert.ok(s.limited >= 13 && s.limited <= 17, `a preview at 30 frames per second draws every other frame (${s.limited} of 30)`);
    assert.deepEqual(s.square, [256, 144], 'the canvas is as fine as the picture covering it');
    assert.deepEqual(s.effects, [320, 180], 'with effects it is as fine as their buffer');
    assert.deepEqual(s.large, [320, 180], 'and never finer than the screen');
  });
  await t.test('flow morph: shapes travel instead of appearing twice', st => {
    st.diagnostic(JSON.stringify(report.morph));
    const m = report.morph;
    assert.ok(m, 'no report on the morph');
    assert.ok(m.flow.mean <= MEAN, `half-way along the field the picture is the one half-way (mean difference ${m.flow.mean})`);
    assert.ok(m.flow.far <= FAR, `the morph leaves no dark edge where the field points out of the picture (${m.flow.far} % of the pixels differ clearly)`);
    assert.ok(m.fade.mean > 3 * m.flow.mean, `without the field the two pictures only cross-fade (${m.fade.mean} against ${m.flow.mean})`);
    assert.ok(m.broken <= 0.01, `a broken field is not used (${m.broken})`);
    assert.ok(m.camera.flow.mean <= MEAN && m.camera.fade.mean > 3 * m.camera.flow.mean,
      `within the camera's motion (#215) the field leads to the half-way picture too (${m.camera.flow.mean}, cross-fade ${m.camera.fade.mean})`);
  });
  await t.test('a turned or zoomed-out picture fills its frame: no black corners (#356)', st => {
    st.diagnostic(JSON.stringify(report.corners));
    assert.ok(report.corners, 'no report on the corners');
    for (const k of ['canvas', 'webgl']) for (const d of report.corners[k]) assert.ok(d <= 0.05, `${k}: ${d} % of the frame is black`);
  });
  await t.test('the movement bends the shown picture at once (#282)', st => {
    st.diagnostic(JSON.stringify(report.warp));
    const w = report.warp;
    assert.ok(w, 'no report on the warp');
    assert.ok(w.moved.mean <= MEAN, `a field 8 pixels to the right shows the picture moved 8 pixels (${w.moved.mean})`);
    assert.ok(w.unmoved > 3 * w.moved.mean, `without the field it is not moved (${w.unmoved})`);
    assert.ok(w.rest <= 0.01, `a field at rest bends nothing (${w.rest})`);
    assert.equal(w.again, 0, 'the same field again is a still picture: not drawn again');
  });
  await t.test('the stage sharpens the picture it enlarges (#282)', st => {
    st.diagnostic(JSON.stringify(report.sharp));
    assert.ok(report.sharp.changed > 0.3, `sharpened, the picture changes (${report.sharp.changed})`);
    assert.ok(report.sharp.flat <= 0.01, `a flat picture stays as it is – no halos, no shift (${report.sharp.flat})`);
  });
  await t.test('the depth light lies in the room of the picture (#344)', st => {
    st.diagnostic(JSON.stringify(report.depth));
    const d = report.depth, sum = c => c[0] + c[1] + c[2];
    assert.ok(d, 'no report on the depth light');
    assert.ok(sum(d.around) > sum(d.off) + 60, 'a light behind the figure shines around it');
    assert.ok(sum(d.figure) < sum(d.off), 'and the figure stands before it, darker');
    assert.ok(d.around[0] > d.around[2] && d.blue[2] > d.blue[0], 'each light has its colour');
    assert.ok(sum(d.far) < sum(d.around) - 60, 'it fades with the distance');
    assert.ok(d.without <= 0.6, `without a depth map nothing is lit (${d.without})`);
    assert.ok(d.folded < d.lit * 0.5, `under an effect that folds the picture it steps back (${d.folded} against ${d.lit})`);
    assert.ok(d.edges >= 10 && d.same, 'nothing in the picture moves: every edge stays where it is');
    assert.equal(d.still, 0, 'lights at rest over a still picture are not drawn again');
  });
  await t.test('towards 100 % the depth light gets bolder than the slider alone would make it (#354)', st => {
    st.diagnostic(String(report.bolder));
    assert.ok(report.bolder > 2.3, `at 100 % it changes far more than 1.8 times what it does at 55 % (${report.bolder})`);
  });
  await t.test('the patterns follow the contours of the form (#344)', st => {
    st.diagnostic(JSON.stringify(report.lines));
    const l = report.lines;
    assert.ok(l && l.turns >= 4, 'several lines from the middle of a round form outwards');
    assert.ok(l.mean > 1.5 && l.moved > 1, 'they are seen, and they wander');
    assert.ok(l.bare <= 0.6, 'without depth there are none');
    assert.ok(l.seen > 0.3 && l.apart > 0.3, 'every motif is drawn, and no two are alike');
    assert.ok(l.face < 0.6 * l.mean, 'a face gets hardly any');
    assert.ok(l.wall < 0.2, `the room behind stays nearly free of every motif (${l.wall})`);
    assert.ok(l.kept, 'every edge of the picture is still where it was');
  });
  await t.test('the patterns take their colours, and run from one into the next (#352)', st => {
    st.diagnostic(JSON.stringify(report.tones));
    const c = report.tones;
    assert.ok(c && c.red > 3 && c.blue < -3, 'a red pattern is red, a blue one blue');
    assert.ok(Math.min(c.reds, c.greens, c.blues) > 20, 'three colours along the depth: each is seen');
  });
  await t.test('the light moves in rings, sheets, water, a grid or waves, with a soft shadow, and the patterns light up where it passes (#350)', st => {
    st.diagnostic(JSON.stringify(report.ways));
    const w = report.ways;
    assert.ok(w, 'no report on the ways of the light');
    assert.ok(w.ring > 2 && w.green > 15, `a ring lights the room in its colour (${w.ring}, green +${w.green})`);
    assert.ok(w.on > 1, 'further out it lights other places');
    assert.ok(w.above > w.below + 20, `behind the near square its shadow – the ring is darker there (${w.above} against ${w.below})`);
    for (const n of ['sheet', 'water', 'grid', 'waves']) assert.ok(w[n] > 1, `${n} lights the room (${w[n]})`);
    for (const n of ['waterOn', 'gridOn', 'wavesOn']) assert.ok(w[n] > 1, `${n.slice(0, -2)} moves: later it lights other places (${w[n]})`);
    assert.ok(w.unlike > 1, `no two of them look alike (${w.unlike})`);
    assert.ok(w.kept, 'nothing in the picture moves: every edge stays where it is');
    assert.ok(w.passing > w.dark * 1.3, `the patterns light up where a ring passes (${w.passing} against ${w.dark})`);
  });
  await t.test('a material lies on who stands there, not on the floor, hardly on a face (#343)', st => {
    st.diagnostic(JSON.stringify(report.body));
    const b = report.body;
    assert.ok(b && b.gold > 1 && b.apart > 0.2, 'the materials are seen, and no two are alike');
    assert.ok(b.full > 1.4 * b.some, `the slider at its end transforms the whole body, dark cloth as well (${b.full} against ${b.some})`);
    assert.ok(b.floor < 0.1, 'a floor as near as the figure gets none');
    assert.ok(b.face < 0.25 * b.gold, 'a face gets hardly any');
    assert.ok(b.wall > 40 && Math.abs(b.front) < 6, 'the room behind gets dark, the figure does not');
  });
  await t.test('a picture of the dream is the material: on the figure alone, grown as far as it says, never on a face (#345)', st => {
    st.diagnostic(JSON.stringify(report.dream));
    const d = report.dream;
    assert.ok(d && d.painted > 40 && d.light > 20 && d.apart > 0.5, 'painted and as light, and the two differ');
    assert.ok(Math.abs(d.none) < 12 && Math.abs(d.less) < 12, 'nothing before the dream has painted, nothing before it has grown');
    assert.ok(d.half > 0.1 * d.all && d.half < 0.9 * d.all, 'half grown: a part of it');
    assert.ok(d.floor < 0.2, 'the floor gets none');
    assert.ok(d.face < 0.1 * d.all, 'a face stays as it is');
  });
  await t.test('the room light reads the picture without the master (#212)', st => {
    st.diagnostic(JSON.stringify(report.light));
    const l = report.light;
    assert.ok(l && l.light != null, 'no copy of the picture for the room light');
    assert.ok(Math.abs(l.seen - l.full * 0.25) < 6, `what the audience sees is dimmed by the master (${l.seen} against ${l.full})`);
    assert.ok(Math.abs(l.light - l.full) < 12, `the room light's copy is not (${l.light} against ${l.full})`);
    assert.ok(Math.abs(l.canvas - l.full) < 12 && l.canvasLen === 16 * 16 * 4, `Canvas 2D: the same (${l.canvas})`);
  });
  await t.test('smoothing arrives at the new picture', st => {
    st.diagnostic(JSON.stringify(report.arrive));
    const a = report.arrive;
    assert.ok(a, 'no report on the smoothing');
    assert.ok(a.precise, 'the browser keeps the smoothed picture as floating-point numbers');
    assert.ok(a.webgl <= 2, `WebGL 2: at most ${a.webgl} brightness levels of the old picture are left (≤ 2)`);
    assert.ok(a.canvas <= 6, `Canvas 2D: at most ${a.canvas} brightness levels of the old picture are left (≤ 6)`);
  });
  await t.test('context lost: Canvas 2D takes over, restored: WebGL 2 again', () => {
    assert.ok(report.lost && report.restored, 'the browser cannot lose a context on purpose');
    assert.equal(report.lost.renderer, 'canvas');
    assert.equal(report.lost.shown, 'visible');
    assert.ok(report.lost.mean <= 0.01, `after the loss the Canvas 2D drawing shows the same picture (${report.lost.mean})`);
    assert.equal(report.restored.renderer, 'webgl2');
    assert.ok(report.restored.mean <= MEAN && report.restored.far <= FAR, `restored: ${report.restored.mean} / ${report.restored.far} %`);
  });
});
