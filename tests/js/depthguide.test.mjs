// #348: the input's depth on its way to the AI (static/depthguide.js) – no browser.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const G = createRequire(import.meta.url)('../../static/depthguide.js');
const page = readFileSync(new URL('../../static/index.html', import.meta.url), 'utf8');

function stage(pair, opts = {}) {
  const drawn = [], canvas = () => ({ width: 0, height: 0, getContext: () => ({ drawImage: (...a) => drawn.push(a) }), toBlob(r) { r(`jpeg ${this.width}x${this.height}`); } });
  let now = 0;
  const g = G.create({ feed: { pair }, canvas, now: () => now, bitmap: async () => ({ width: 100, height: 200 }), wait: 20, ...opts });
  return { g, drawn, go: ms => { now += ms; } };
}
const cam = { id: 'cam', el: 'video', w: 1280, h: 720 };

test('the map is made of the input as it is, cut as the stage cuts it', async () => {
  const asked = [], { g, drawn } = stage(async (blob, ref) => { asked.push([await blob(), ref]); return { blob: 'map' }; });
  assert.equal(await g.map({ ...cam, w: 720, h: 1280 }, 896, 512), 'map');
  assert.deepEqual(asked, [['jpeg 640x366', null]]);
  const [el, x, y, w, h] = drawn[0];
  assert.equal(el, 'video'); assert.equal(x, 0); assert.equal(w, 640); assert.ok(y < 0 && Math.abs(h - 640 * 1280 / 720) < 1e-6);
});

test("a clip's own map has the clip's shape: it is cut like the clip", async () => {
  const ref = { key: 'k', i: 3 }, { g, drawn } = stage(async (blob, r) => { assert.equal(r, ref); return { blob: 'own', own: true }; });
  assert.equal(await g.map({ id: 'clip', el: 'v', w: 100, h: 200 }, 896, 512, ref), 'jpeg 384x219');
  assert.ok(Math.abs(drawn[1][4] - 768) < 1e-6, 'a tall map fills the width');
});

test('a late map holds nothing up: the one before counts for a second, of the same input only', async () => {
  let late = false;
  const { g, go } = stage(() => (late ? new Promise(() => {}) : Promise.resolve({ blob: 'first' })));
  assert.equal(await g.map(cam, 896, 512), 'first'); assert.ok(g.on);
  late = true; go(500);
  assert.equal(await g.map(cam, 896, 512), 'first');
  assert.equal(await g.map({ ...cam, id: 'clip' }, 896, 512), null);
  go(600); assert.equal(await g.map(cam, 896, 512), null);
  go(2500); assert.ok(!g.on);
  assert.equal(await stage(async () => null).g.map(cam, 896, 512), null);
  assert.equal(await stage(async () => { throw new Error('gone'); }).g.map(cam, 896, 512), null);
});

test('frame, skeleton and map in one message', async () => {
  const read = async b => Buffer.from(await b.arrayBuffer());
  const f = new Blob(['frame']), p = new Blob(['pose']), m = new Blob(['map']);
  const all = await read(G.pack(f, p, m)), none = await read(G.pack(f, null, m));
  assert.equal(all.subarray(0, 4).toString(), 'DRM3'); assert.deepEqual([all.readUInt32BE(4), all.readUInt32BE(8)], [5, 4]);
  assert.equal(all.subarray(12).toString(), 'frameposemap');
  assert.equal(none.readUInt32BE(8), 0); assert.equal(none.subarray(12).toString(), 'framemap');
});

test('the line says what is missing, the most basic thing first', () => {
  const ok = { on: true, input: true, rests: false, model: 'ready', shape: 'ready', strength: 1, has: true };
  const says = o => G.says({ ...ok, ...o });
  assert.equal(says({}), 'works'); assert.equal(says({ on: false }), '');
  assert.equal(says({ input: false, model: 'none' }), 'input'); assert.equal(says({ rests: true }), 'rests');
  assert.equal(says({ model: 'none', shape: 'loading' }), 'none');
  assert.equal(says({ shape: 'failed' }), 'failed'); assert.equal(says({ shape: 'loading' }), 'loading');
  assert.equal(says({ has: false }), 'wait'); assert.equal(says({ has: false, model: 'failed' }), 'nodepth');
  assert.equal(says({ strength: 0.5 }), 'weak'); assert.equal(says({ strength: 0.69 }), 'weak');
});

test('the stage: never for the material, the line and its count stay in order, only the hand goes to 1', () => {
  const layer = page.slice(page.indexOf('const layer = {'), page.indexOf('  function tick() {'));
  assert.ok(!/guideMap/.test(layer));
  assert.match(page, /const map = mapped && b \? await mapped : null;\s+busy = false;/, 'the next picture waits until this one is sent');
  assert.match(page, /Math\.max\(STRENGTH_MOST, slider\)/);
  assert.match(page, /\(led \? 1 : damp\(0\.8\)\)/, 'who stands still keeps the figure');
});
