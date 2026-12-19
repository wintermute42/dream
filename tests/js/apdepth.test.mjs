// #349: the autopilot and the depth effects (static/apdepth.js), and the music on the patterns (static/depthlight.js).
// Run: node --test tests/js/apdepth.test.mjs   (the CI runs it too)
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { test } from 'node:test';

const require = createRequire(import.meta.url);
const AD = require('../../static/apdepth.js'), DL = require('../../static/depthlight.js');
const seq = list => { let i = 0; return () => list[i++ % list.length]; };

test('light and patterns glide with the mood: little when calm, much when wild, never all the way', () => {
  const calm = AD.targets(0.1, 0.1), mid = AD.targets(0.5, 0.5), wild = AD.targets(1, 1);
  for (const k of ['depth_light', 'depth_lines']) {
    assert.ok(calm[k] < 0.2 && calm[k] > 0, k); assert.ok(mid[k] > calm[k] + 0.1 && wild[k] > mid[k] + 0.2, k); assert.ok(wild[k] <= 0.9, k);
  }
  assert.deepEqual(AD.targets(-3, -3), AD.targets(0, 0));
});

test('the looks fit the style world: its own, the rings, and the cards made for it', () => {
  assert.deepEqual(AD.looksFor('deepsea', DL.BODIES), ['', 'rings', 'deepsea']);
  assert.deepEqual(AD.looksFor('yantra', DL.BODIES), ['', 'rings', 'gold']);
  assert.deepEqual(AD.looksFor('smoke', DL.BODIES), ['', 'rings'], 'the dream as material is the hand\'s choice');
});

test('the transformation comes for a phrase or two, goes again and pauses', () => {
  const st = AD.create(), looks = ['', 'rings'], o = { mood: 0.5, level: 0.5, looks, r: seq([0.1, 0.9, 0.9]) };
  assert.equal(AD.phrase(st, { ...o, phrase: 1 }), null, 'not right at the start');
  const on = AD.phrase(st, { ...o, phrase: 2 });
  assert.ok(on.body_amt >= 0.4 && on.body_amt <= 0.85 && looks.includes(on.body_look));
  assert.equal(Math.round(on.body_amt * 20), on.body_amt * 20 | 0, 'in the slider\'s steps');
  assert.equal(AD.phrase(st, { ...o, phrase: 3 }), null, 'it stays');
  assert.deepEqual(AD.phrase(st, { ...o, phrase: st.until }), { body_amt: 0 });
  assert.equal(AD.phrase(st, { ...o, phrase: st.until + 1, r: () => 0 }), null, 'a pause of two phrases at least');
  assert.equal(AD.phrase(AD.create(), { ...o, phrase: 9, r: () => 0.99 }), null, 'not every time');
  let calm = 0, wild = 0;
  for (let i = 0; i < 100; i++) { const r = () => i / 100; if (AD.phrase(AD.create(), { ...o, phrase: 9, level: 0, r })) calm++; if (AD.phrase(AD.create(), { ...o, phrase: 9, level: 1, r })) wild++; }
  assert.ok(wild > 2 * calm && calm > 10);
});

test('a drop transforms the motif strongly – not for a calm autopilot – and a hand takes it', () => {
  const st = AD.create(), d = AD.drop(st, { phrase: 5, calm: 0, looks: [''], r: () => 0 });
  assert.deepEqual(d, { body_amt: 0.95, body_look: '' }); assert.ok(st.on && st.until === 7);
  assert.equal(AD.drop(AD.create(), { phrase: 5, calm: 1, looks: [''] }), null);
  AD.taken(st, 6); assert.equal(st.on, false);
  assert.equal(AD.phrase(st, { phrase: 8, mood: 1, level: 1, looks: [''], r: () => 0 }), null, 'it waits');
  assert.ok(AD.phrase(st, { phrase: 10, mood: 1, level: 1, looks: [''], r: () => 0 }));
});

// ---------- the music on the patterns ----------
const run = (o, s = 2) => { const l = DL.create(), out = []; for (let t = 0; t < s; t += 1 / 60) out.push(l.step({ dt: 1 / 60, p: 1, world: 'classic', ...(typeof o === 'function' ? o(t) : o) })); return out; };
const way = list => { let w = 0; for (let i = 1; i < list.length; i++) w += (list[i].pat[2] - list[i - 1].pat[2] + 2) % 2; return w; };

test('without music the patterns are as before; loud passages let them flow faster', () => {
  const still = run({}), same = run({ beat: 0, bass: 0, level: 0 });
  assert.deepEqual(still.at(-1).pat, same.at(-1).pat);
  const loud = run({ level: 1 });
  assert.ok(way(loud) > 1.9 * way(still) && way(loud) < 2.6 * way(still), `${way(still)} → ${way(loud)}`);
});

test('every beat pushes the pattern on, and the bass makes it broader – softly', () => {
  const beat = t => ({ beat: Math.exp(-(t % 0.5) / 0.12) }), hit = run(beat), still = run({});
  assert.ok(way(hit) - way(still) > 0.5, 'about a quarter of a line a beat');
  const steps = hit.map((x, i) => (i ? (x.pat[2] - hit[i - 1].pat[2] + 2) % 2 : 0));
  assert.ok(Math.max(...steps) < 0.06, 'no jump');
  const low = run({ bass: 1 }), b0 = still.at(-1).pat[1];
  assert.ok(low.at(-1).pat[1] > 1.5 * b0 && low.at(-1).pat[1] <= 1);
  assert.ok(low[3].pat[1] < 1.3 * b0, 'it swells, it does not snap');
  assert.equal(run({ bass: 99, level: 99, beat: 99 }).at(-1).pat[1], low.at(-1).pat[1]);
});

// #350: the autopilot chooses how the light moves
test('the light moves in a way that fits the mood, another one every two to four phrases', () => {
  const st = AD.create(), first = AD.way(st, { phrase: 1, mood: 0.1, level: 0.1, now: 'circle', r: () => 0.1 });
  assert.deepEqual(first, { depth_move: 'breathe' }, 'calm: it breathes');
  assert.equal(AD.way(st, { phrase: 2, mood: 0.1, level: 0.1, now: 'breathe' }), null, 'not every phrase');
  const wild = AD.way(st, { phrase: 9, mood: 1, level: 1, now: 'breathe', r: () => 0.1 });
  assert.ok(['rings', 'grid', 'scan', 'waves'].includes(wild.depth_move), 'lively: rings, the grid, the sheets or the waves');
  for (const list of AD.WAYS_BY) for (const w of list) assert.ok(DL.WAYS.includes(w));
  for (let i = 0; i < 50; i++) { const s = AD.create(), r = Math.random; const got = AD.way(s, { phrase: 5, mood: r(), level: r(), now: 'rings' }); assert.ok(!got || got.depth_move !== 'rings', 'never the way that is on'); }
});

test('a drop sets the rings running, not for a calm autopilot; a hand\'s way stays a while', () => {
  const st = AD.create();
  assert.deepEqual(AD.wayDrop(st, { phrase: 3, calm: 0.2, now: 'circle' }), { depth_move: 'rings' });
  assert.equal(AD.way(st, { phrase: 4, mood: 1, level: 1, now: 'rings' }), null, 'they run a while');
  assert.equal(AD.wayDrop(AD.create(), { phrase: 3, calm: 0.9, now: 'circle' }), null);
  const held = AD.create(); AD.held(held, 10);
  assert.equal(AD.way(held, { phrase: 12, mood: 0.5, level: 0.5, now: 'water' }), null);
  assert.ok(AD.way(held, { phrase: 14, mood: 0.5, level: 0.5, now: 'water' }));
});
