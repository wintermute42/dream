// #316: the clip library of the panel and of Dream Control (static/library.js) – the filters of the tiles and the kinds
// of clips. Clips are never made from a page (only the dream workshop makes them, #326): the page offers no job.
// Run: node --test tests/js/library.test.mjs   (the CI runs it too)
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { test } from 'node:test';

const require = createRequire(import.meta.url);
const L = require('../../static/library.js');

test('the filters: every style, as the dream, one style; one kind', () => {
  const clips = [{ id: 1, style: '', method: 'scene' }, { id: 2, style: 'pixel', method: 'camera' }, { id: 3, style: 'pixel', method: 'journey' }];
  const ids = (s, m) => L.filter(clips, s, m).map(c => c.id);
  assert.deepEqual(ids('', ''), [1, 2, 3]);
  assert.deepEqual(ids('-', ''), [1]);
  assert.deepEqual(ids('pixel', ''), [2, 3]);
  assert.deepEqual(ids('pixel', 'journey'), [3]);
  assert.deepEqual(L.filter(null, '', ''), []);
});

test('the kinds: the dream workshop first, clips of earlier versions keep their sign', () => {
  assert.deepEqual(L.METHODS.map(m => m.key), ['scene', 'motion', 'camera', 'journey']);
  assert.equal(L.styleName('papercut'), 'Paper cut');
  assert.equal(L.styleName(''), 'As the dream');
  assert.equal(L.journeyWay({ prompt: 'sea', stations: ['sea', 'city', 'forest'] }), 'sea → city → forest');
  assert.equal(L.journeyWay({ prompt: 'sea' }), 'sea');
});

test('no page makes a clip: nothing of a queue or a job is left', () => {
  for (const name of ['why', 'jobText', 'batchCount']) assert.equal(L[name], undefined);
  const src = require('node:fs').readFileSync(new URL('../../static/library.js', import.meta.url), 'utf8');
  assert.doesNotMatch(src, /\/library\/(jobs|hold)|\/(replace|sharpen)`/);
});
