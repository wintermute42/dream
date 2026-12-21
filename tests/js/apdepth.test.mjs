// #349: the autopilot and the depth effects (static/apdepth.js), and the music on the patterns (static/depthlight.js).
// Run: node --test tests/js/apdepth.test.mjs   (the CI runs it too)
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { test } from 'node:test';

const require = createRequire(import.meta.url);
const AD = require('../../static/apdepth.js'), DL = require('../../static/depthlight.js');

test('the looks fit the style world: its own, the rings, and the cards made for it', () => {
  assert.deepEqual(AD.looksFor('deepsea', DL.BODIES), ['', 'rings', 'deepsea']);
  assert.deepEqual(AD.looksFor('yantra', DL.BODIES), ['', 'rings', 'gold']);
  assert.deepEqual(AD.looksFor('smoke', DL.BODIES), ['', 'rings'], 'the dream as material is the hand\'s choice');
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
