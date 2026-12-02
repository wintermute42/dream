// #296: a wish in words in the panel and in Dream Control (static/wishcard.js) – the status line (Claude did it,
// nothing fitted, undone, without Claude), a chip per changed setting with its direction; both pages carry the card,
// only the panel has the 🎙 (Dream Control dictates with the keyboard).
// Run: node --test tests/js/wishcard.test.mjs   (the CI runs it too)
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { test } from 'node:test';

const require = createRequire(import.meta.url);
const W = require('../../static/wishcard.js');

test('the status line', () => {
  assert.equal(W.say({}), '');
  assert.match(W.say({ st: 'working' }), /Claude is on it/);
  assert.equal(W.say({ st: 'done', said: 'Slower and bluer.' }), 'Slower and bluer.');
  assert.equal(W.say({ st: 'done' }), 'Done.');
  assert.equal(W.say({ st: 'nothing' }), 'Nothing changed.');
  assert.match(W.say({ st: 'undone' }), /Undone/);
  assert.equal(W.say({ st: 'fallback', error: 'noauth' }), 'Claude is not signed in – your words became the prompt.');
  assert.equal(W.say({ st: 'fallback', error: 'budget' }), 'The Claude budget is spent – your words became the prompt.');
  assert.equal(W.say({ st: 'fallback', error: 'error' }), 'Without Claude – your words became the prompt.');
});

test('a chip per change, which way it went', () => {
  const c = W.chips({ changes: [['zoom', 0.008, 0.0021234], ['hue', 6, 2], ['world', 'classic', 'ink'], ['fx_beat', true, false],
    ['prompt', '', 'a very long prompt about a misty lake at dawn with glass lilies'], ['odd'], 'x'] });
  assert.deepEqual(c.map(x => x.dir), ['down', 'down', 'set', 'set', 'set']);
  assert.equal(c[0].name, 'Zoom'); assert.equal(c[0].to, '0.002');
  assert.equal(c[2].name, 'Style world'); assert.equal(c[3].to, 'off');
  assert.equal(c[4].from, '–'); assert.ok(c[4].to.endsWith('…') && c[4].to.length === 40);
  assert.deepEqual(W.chips({}), []);
});

test('both pages carry the card; the 🎙 is the panel’s', () => {
  const html = readFileSync(new URL('../../static/index.html', import.meta.url), 'utf8');
  const remote = readFileSync(new URL('../../static/remote.html', import.meta.url), 'utf8');
  for (const page of [html, remote]) {
    assert.ok(page.includes('<script src="/static/wishcard.js">'));
    for (const id of ['wishcard', 'wishtext', 'wishgo', 'wishsay', 'wishchanges', 'wishundo']) assert.ok(page.includes(`id="${id}"`), id);
  }
  assert.ok(html.includes('id="wishvoice"') && !remote.includes('id="wishvoice"'));
});
