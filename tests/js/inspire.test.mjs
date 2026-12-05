// #291: the inspirations (static/inspire.js) – at most two words, woven strongly into the motif, then settled.
// Run: node --test tests/js/inspire.test.mjs   (the CI runs it too)
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { test } from 'node:test';

const require = createRequire(import.meta.url);
const I = require('../../static/inspire.js');
const S = I.STRONG_SECS * 1000;

test('at most two at once: a third pushes the oldest out, a second tap takes a word off', () => {
  let v = I.toggle('', 'leaves');
  v = I.toggle(v, 'rainbow');
  assert.equal(v, 'leaves|rainbow');
  v = I.toggle(v, 'flowers');
  assert.equal(v, 'rainbow|flowers');
  assert.equal(I.toggle(v, 'Rainbow'), 'flowers', 'the same word in other letters is the same word');
  assert.equal(I.toggle(v, '  '), v);
});

test('a word is cleaned: no separators, nothing that cuts the prompt, short', () => {
  assert.deepEqual(I.parse('a, b|<(c)>||c'), ['a b', 'c']);
  assert.equal(I.parse('w'.repeat(80))[0].length, 32);
  assert.equal(I.join(['one', 'two', 'three']), 'two|three');
});

test('a new word leads the prompt for a few seconds, then stays woven in at the end', () => {
  const motif = 'a lighthouse at night';
  let t = I.track(null, 'leaves', 1000, true);
  const strong = I.prompt(motif, t, 1000 + S - 1);
  assert.ok(strong.startsWith('leaves, leaves everywhere, ' + motif), strong);
  assert.ok(strong.endsWith(', leaves'));
  const settled = I.prompt(motif, t, 1000 + S);
  assert.equal(settled, motif + ', with leaves, leaves');
  // a second word: the first stays settled, the new one leads
  t = I.track(t, 'leaves|rainbow', 1000 + S, true);
  assert.equal(I.prompt(motif, t, 1000 + S + 10), 'rainbow, rainbow everywhere, ' + motif + ', rainbow, with leaves, leaves');
  assert.deepEqual(I.shown(t, 1000 + S + 10), [{ word: 'leaves', strong: false }, { word: 'rainbow', strong: true }]);
  // tapped off: gone from the prompt (the stage blends the change over)
  t = I.track(t, 'rainbow', 1000 + S + 20, true);
  assert.ok(!I.prompt(motif, t, 1000 + S + 20).includes('leaves'));
  assert.equal(I.prompt(motif, I.track(t, '', 0, true), 0), motif);
});

test('words that were there before (the stage starts, a look) are woven in at once', () => {
  const t = I.track(null, 'stars', 5000, false);
  assert.equal(I.prompt('sea', t, 5000), 'sea, with stars, stars');
});
