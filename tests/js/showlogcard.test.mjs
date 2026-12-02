// #299: the show log and the review in the panel (static/showlogcard.js) – the status line, a night in the list; the
// card is the panel's alone.
// Run: node --test tests/js/showlogcard.test.mjs   (the CI runs it too)
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { test } from 'node:test';

const require = createRequire(import.meta.url);
const S = require('../../static/showlogcard.js');
const nights = [{ night: '20261205', notes: 185, stills: 37, review: true }, { night: '20261128', notes: 42, stills: 0, review: false }];

test('a night in the list', () => {
  assert.equal(S.label(nights[0]), '05.12.2026 · 3 h 5 min · 37 stills · ✓ review');
  assert.equal(S.label(nights[1]), '28.11.2026 · 42 min · 0 stills');
});

test('the status line', () => {
  assert.match(S.say({ nights }, false), /^Off/);
  assert.equal(S.say({ nights, tonight: '20261205' }, true), 'Tonight: 3 h 5 min logged, 37 stills.');
  assert.match(S.say({ nights, tonight: '20261212' }, true), /nothing yet tonight/);
  assert.match(S.say({ st: 'writing', night: '20261205' }, true), /review of 05\.12\.2026/);
  assert.match(S.say({ nights, tonight: '20261205', error: 'offline' }, true), /^Claude cannot be reached – try the review later\. Tonight/);
});

test('the panel has the card, Dream Control does not', () => {
  const html = readFileSync(new URL('../../static/index.html', import.meta.url), 'utf8');
  const remote = readFileSync(new URL('../../static/remote.html', import.meta.url), 'utf8');
  assert.ok(html.includes('<script src="/static/showlogcard.js">'));
  for (const id of ['showlogcard', 'showlog', 'showlogstat', 'shownight', 'showreview', 'showopen', 'showdelete']) {
    assert.ok(html.includes(`id="${id}"`), id);
    assert.ok(!remote.includes(`id="${id}"`), id);
  }
});
