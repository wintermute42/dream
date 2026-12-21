// #365: the autopilot and the input (static/apinput.js): which input it leaves alone, what it does with an empty one.
// No browser. Run: node --test tests/js/apinput.test.mjs
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { test } from 'node:test';

const require = createRequire(import.meta.url);
const A = require('../../static/apinput.js');
const clip = (id, world = '', temp = false) => ({ id, url: `/library/file/${id}.mp4`, world, temp });

test('only an input the hand chose is kept for the pictures made by themselves', () => {
  assert.equal(A.keeps({ by: 'hand', makes: true }), true);
  assert.equal(A.keeps({ by: 'auto', makes: true }), false, 'the autopilot went there itself: it comes back');
  assert.equal(A.keeps({ by: '', makes: true }), false, 'left over from before the start: nobody chose it here');
  assert.equal(A.keeps({ by: 'hand', makes: false }), false, 'nothing is made by itself: the autopilot returns as before');
});

test('nothing is made by itself for the autopilot\'s own visit', () => {
  assert.equal(A.visiting({ by: 'auto', on: true }), true);
  assert.equal(A.visiting({ by: 'auto', on: false }), false, 'autopilot off: the input is the hand\'s again');
  assert.equal(A.visiting({ by: '', on: true }), true, 'left over from before the start: the autopilot leaves it at once');
  assert.equal(A.visiting({ by: '', on: false }), false, 'without the autopilot the input makes its pictures as before');
  assert.equal(A.visiting({ by: 'hand', on: true }), false);
});

test('empty: Video without a clip, Picture without a picture – never the dream or a camera', () => {
  assert.equal(A.empty({ mode: 'vid', clip: null, picture: null }), true);
  assert.equal(A.empty({ mode: 'vid', clip: clip('a') }), false);
  assert.equal(A.empty({ mode: 'img', picture: null }), true);
  assert.equal(A.empty({ mode: 'img', picture: {} }), false);
  for (const mode of ['dream', 'cam', 'flow']) assert.equal(A.empty({ mode, clip: null, picture: null }), false);
});

test('an empty Video: a clip of the shown world first, then any kept clip, else back to the dream', () => {
  const lib = { clips: [clip('sea1', 'deepsea'), clip('ink1', 'ink'), clip('ink2', 'ink'), clip('tmp', 'ink', true)] };
  for (const r of [0, 0.3, 0.6, 0.999]) {
    const got = A.rescue({ mode: 'vid', lib, world: 'ink', media: true, rnd: () => r });
    assert.ok(['ink1', 'ink2'].includes(got.play.id), 'of the shown world, never a temporary one');
    assert.equal(got.from, 'world:ink');
  }
  const other = A.rescue({ mode: 'vid', lib, world: 'aurora', media: true, rnd: () => 0.5 });
  assert.ok(other.play && !other.play.temp); assert.equal(other.from, 'all');
  assert.deepEqual(A.rescue({ mode: 'vid', lib: { clips: [clip('tmp', '', true)] }, world: 'ink', media: true }), { dream: true });
  assert.deepEqual(A.rescue({ mode: 'vid', lib: null, world: 'ink', media: true }), { dream: true });
  assert.deepEqual(A.rescue({ mode: 'vid', lib, world: 'ink', media: false }), { dream: true }, 'clips are not wanted: the dream');
  assert.deepEqual(A.rescue({ mode: 'img', lib, world: 'ink', media: true }), { dream: true }, 'an empty Picture: the dream');
});
