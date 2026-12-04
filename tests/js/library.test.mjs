// #316: the clip library of the panel and of Dream Control (static/library.js) – why the queue waits, the words of a job,
// the size of a batch, the filters of the tiles.
// Run: node --test tests/js/library.test.mjs   (the CI runs it too)
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { test } from 'node:test';

const require = createRequire(import.meta.url);
const L = require('../../static/library.js');

test('why the queue waits – the live dream first, then hold and memory', () => {
  assert.match(L.why({ why: 'dream', jobs: [{}] }), /pause it/);
  assert.match(L.why({ why: 'hold', jobs: [{}] }), /Go on/);
  assert.match(L.why({ why: 'memory', jobs: [{}] }), /memory/);
  assert.match(L.why({ running: 'a1', jobs: [{}] }), /priority/);
  assert.match(L.why({ jobs: [] }), /Empty/);
  assert.match(L.why({ jobs: [{ state: 'failed' }] }), /✕/);
  assert.equal(L.why({ why: '__proto__', jobs: [{}] }), '');          // an odd word from the line: nothing
  assert.match(L.why(null), /Empty/);
});

test('a job in words: method and style, how far, why it failed', () => {
  assert.deepEqual(L.jobText({ method: 'camera', style: 'watercolour', prompt: 'a whale', state: 'running', progress: 0.42 }),
    { what: 'Camera ride · Watercolour', motif: 'a whale', state: '42 %' });
  assert.equal(L.jobText({ method: 'camera', style: '', state: 'waiting' }).what, 'Camera ride · As the dream');
  assert.equal(L.jobText({ method: 'camera', style: 'neon glow' }).what, 'Camera ride · neon glow');
  assert.equal(L.jobText({ method: 'sharpen' }).what, 'Sharpen to 1080p');
  assert.equal(L.jobText({ method: 'camera', state: 'failed', error: 'RuntimeError: oom' }).state, 'failed');   // the reason: on hover
  assert.equal(L.jobText({}).state, 'waits');
});

test('a batch is motif × styles × count', () => {
  assert.equal(L.batchCount([''], 1), 1);
  assert.equal(L.batchCount(['', 'watercolour', 'neon glow'], 2), 6);
  assert.equal(L.batchCount([], 3), 3);
  assert.equal(L.batchCount(['a'], 99), 10);                          // at most 10 per style
});

test('the filters: every style, as the dream, one style; one method', () => {
  const clips = [{ id: 1, style: '', method: 'camera' }, { id: 2, style: 'pixel', method: 'camera' }, { id: 3, style: 'pixel', method: 'journey' }];
  const ids = (s, m) => L.filter(clips, s, m).map(c => c.id);
  assert.deepEqual(ids('', ''), [1, 2, 3]);
  assert.deepEqual(ids('-', ''), [1]);
  assert.deepEqual(ids('pixel', ''), [2, 3]);
  assert.deepEqual(ids('pixel', 'journey'), [3]);
  assert.deepEqual(L.filter(null, '', ''), []);
});

test('three methods, in the order of the tiles', () => {
  assert.deepEqual(L.METHODS.map(m => m.key), ['camera', 'journey', 'motion']);
  assert.equal(L.styleName('papercut'), 'Paper cut');
  assert.equal(L.styleName(''), 'As the dream');
});

test('#317: a dream journey shows its way through the motifs', () => {
  assert.equal(L.journeyWay({ prompt: 'sea', stations: ['sea', 'city', 'forest'] }), 'sea → city → forest');
  assert.equal(L.journeyWay({ prompt: 'sea' }), 'sea');
  assert.equal(L.jobText({ method: 'journey', style: '', prompt: 'sea', stations: ['sea', 'city'] }).motif, 'sea → city');
  assert.equal(L.jobText({ method: 'journey', style: '' }).what, 'Dream journey · As the dream');
});

test('#320: the filter by style world, and the scene book at a glance', () => {
  const clips = [{ id: 1, world: 'ink' }, { id: 2, world: 'aurora' }, { id: 3 }];
  assert.deepEqual(L.filter(clips, '', '', 'ink').map(c => c.id), [1]);
  assert.deepEqual(L.filter(clips, '', '', '-').map(c => c.id), [3]);
  assert.deepEqual(L.filter(clips, '', '').map(c => c.id), [1, 2, 3]);
  assert.deepEqual(L.sceneSum([{ clip: {} }, { queued: true }, {}, { clip: {}, queued: true }]), { total: 4, made: 2, queued: 1, missing: 1 });
  assert.deepEqual(L.sceneSum(null), { total: 0, made: 0, queued: 0, missing: 0 });
});
