// #282: the motion field the stage bends the shown picture along (static/motionfield.js) – no camera, no browser:
// simulated movements, frame by frame, as the movement detection reports them.
// Run: node --test tests/js/motionfield.test.mjs   (the CI runs it too)
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { test } from 'node:test';

const MF = createRequire(import.meta.url)('../../static/motionfield.js');
const CAM = 1000 / 30, FRAME = 1000 / 60;

// a hand moving from (x0, y0) at (vx, vy) shares per second for `ms`, seen by a camera at 30 frames a second and
// drawn at 60; then still for `rest` ms. Returns the fields of every screen frame.
function play(field, { x0 = 0.3, y0 = 0.5, vx = 1, vy = 0, ms = 400, rest = 0, id = 'r.wrist', start = 0 } = {}) {
  const out = [];
  let nextCam = start;
  for (let t = start; t <= start + ms + rest; t += FRAME) {
    if (t >= nextCam) {
      const k = Math.min(t - start, ms) / 1000;
      field.feed([{ x: x0 + vx * k, y: y0 + vy * k, ...(id ? { id } : {}) }], t);
      nextCam += CAM;
    }
    out.push({ t, ...copy(field.step(t)) });
  }
  return out;
}
const copy = f => ({ ...f, data: Float32Array.from(f.data), vel: Float32Array.from(f.vel) });

test('a moving hand pushes the picture around it the way it goes – and nothing far away', () => {
  const f = MF.create();
  const frames = play(f, { vx: 1, vy: 0 });
  const last = frames.at(-1);
  const [dx, dy] = f.sample(0.3 + 0.4, 0.5);                       // where the hand is now
  assert.ok(dx > 0.03, `pushed to the right (${dx})`);
  assert.ok(Math.abs(dy) < dx * 0.1, 'and not up or down');
  const [fx, fy] = f.sample(0.05, 0.05);
  assert.ok(Math.hypot(fx, fy) < 1e-3, 'a corner far away stays where it is');
  assert.ok(last.energy > 0.4 && last.energy <= 1);
  assert.ok(last.vel.some(v => v > 0.5), 'the velocity per cell is there for #245');
});

test('no shift is longer than max, however fast the movement', () => {
  const f = MF.create({ max: 0.08 });
  play(f, { x0: 0.1, vx: 3, ms: 250 });
  const { data, cols, rows } = f.field(), aspect = 16 / 9;
  let most = 0;
  for (let c = 0; c < cols * rows * 2; c += 2) most = Math.max(most, Math.hypot(data[c] * aspect, data[c + 1]));
  assert.ok(most <= 0.08 + 1e-6, `at most max (${most})`);
  assert.ok(most > 0.05, 'and a fast movement comes close to it');
});

test('the field follows at once and lets go slowly: after the movement it settles back to nothing', () => {
  const f = MF.create();
  const frames = play(f, { vx: 1, ms: 300, rest: 2500 });
  const first = frames.findIndex(fr => fr.energy > 0.2);
  assert.ok(first >= 0 && frames[first].t <= 150, `there within the first camera frames (${frames[first]?.t} ms)`);
  const end = frames.findIndex(fr => fr.t >= 300);
  const half = frames.findIndex((fr, i) => i > end && fr.energy < frames[end].energy / 2);
  assert.ok(frames[half].t - frames[end].t > 150, 'a short wake, not an instant stop');
  assert.equal(frames.at(-1).energy, 0, 'still again');
  assert.ok(frames.at(-1).data.every(v => v === 0), 'exactly nothing: the stage stops drawing');
});

test('a still body moves nothing – the detection’s jitter is no movement', () => {
  const f = MF.create();
  let s = 7;
  const rnd = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296 - 0.5);
  for (let t = 0; t < 2000; t += CAM) {
    f.feed([{ x: 0.5 + rnd() * 0.002, y: 0.5 + rnd() * 0.002, id: 'nose' }], t);
    f.step(t);
  }
  assert.ok(f.energy < 0.05, `jitter stays below a hint (${f.energy})`);
});

test('a point that jumps (another light, a lost hand found elsewhere) is a new one, not a fast movement', () => {
  const f = MF.create();
  f.feed([{ x: 0.2, y: 0.5 }], 0); f.step(0);
  f.feed([{ x: 0.8, y: 0.5 }], CAM); f.step(CAM);
  assert.equal(f.energy, 0);
});

test('points without an id are matched to the nearest one of the frame before', () => {
  const f = MF.create();
  play(f, { id: null, vx: -1, x0: 0.7 });
  const [dx] = f.sample(0.3, 0.5);
  assert.ok(dx < -0.03, `pushed to the left (${dx})`);
});

test('two joints of one arm do not add up to more than one', () => {
  const one = MF.create(), two = MF.create();
  for (let t = 0; t <= 300; t += CAM) {
    const x = 0.3 + t / 1000;
    one.feed([{ x, y: 0.5, id: 'w' }], t);
    two.feed([{ x, y: 0.5, id: 'w' }, { x: x + 0.01, y: 0.5, id: 'e' }], t);
    one.step(t); two.step(t);
  }
  const a = one.sample(0.6, 0.5)[0], b = two.sample(0.6, 0.5)[0];
  assert.ok(b < a * 1.1, `the mean, not the sum (${a} vs ${b})`);
});

test('the grid takes the picture’s format', () => {
  const f = MF.create();
  assert.deepEqual([f.field().cols, f.field().rows], [32, 18]);
  f.aspect(1);
  assert.deepEqual([f.field().cols, f.field().rows], [32, 32]);
  f.aspect(9 / 16);
  assert.equal(f.field().rows, 57);
});

test('packed for the output windows: small, and the same field comes out', () => {
  const f = MF.create();
  play(f, { vx: 1.2, vy: -0.4 });
  const msg = MF.pack(f.field(), 0.7), text = JSON.stringify({ warp: msg });
  assert.ok(text.length < 6000, `fits the relay of /out (${text.length})`);
  const back = MF.unpack(JSON.parse(text).warp);
  assert.equal(back.k, 0.7);
  assert.equal(back.data.length, f.field().data.length);
  f.field().data.forEach((v, i) => assert.ok(Math.abs(back.data[i] - v) <= 0.5 / MF.UNIT + 1e-6, `cell ${i}`));
  for (const bad of [null, {}, { cols: 32, rows: 18, data: 'xx' }, { cols: 1, rows: 18, data: '' }, { cols: 500, rows: 500, data: 'AA' }, { ...msg, data: '%%%' }])
    assert.equal(MF.unpack(bad), null);
});

test('reset leaves nothing behind', () => {
  const f = MF.create();
  play(f);
  f.reset();
  assert.equal(f.step(10000).energy, 0);
  assert.ok(f.field().data.every(v => v === 0));
});
