// #297: the co-VJ in the panel and in Dream Control (static/covjcard.js) – the line (what it did, why it waits, why it
// pauses) and the lamp; both pages carry the switch, only the panel the pace.
// Run: node --test tests/js/covjcard.test.mjs   (the CI runs it too)
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { test } from 'node:test';

const require = createRequire(import.meta.url);
const C = require('../../static/covjcard.js');

test('the line', () => {
  assert.match(C.say({}), /^Off/);
  assert.match(C.say({ st: 'waits', why: 'hand' }), /your hand/);
  assert.match(C.say({ st: 'waits', why: 'clutch' }), /clutch/);
  assert.equal(C.say({ st: 'waits', why: '?' }), 'Waits.');
  assert.match(C.say({ st: 'paused', error: 'offline' }), /cannot be reached; tries again/);
  assert.match(C.say({ st: 'paused', error: 'budget' }), /budget is spent/);
  assert.equal(C.say({ st: 'on', said: 'the drop came', energy: 0.8, picture: true }), '👁 the drop came · energy 80 %');
  assert.equal(C.say({ st: 'on', said: 'calmer', energy: 0.2, picture: false }), '♪ calmer · energy 20 %');
  assert.equal(C.say({ st: 'asking', picture: true }), '👁 Looks …');
});

test('the lamp', () => {
  assert.deepEqual(['on', 'asking', 'waits', 'paused', 'off', undefined].map(st => C.lamp({ st })), ['on', 'wait', 'wait', 'bad', 'off', 'off']);
});

test('both pages carry the switch; the pace is the panel’s', () => {
  const html = readFileSync(new URL('../../static/index.html', import.meta.url), 'utf8');
  const remote = readFileSync(new URL('../../static/remote.html', import.meta.url), 'utf8');
  for (const page of [html, remote]) {
    assert.ok(page.includes('<script src="/static/covjcard.js">'));
    for (const id of ['covjcard', 'covj', 'covjlamp', 'covjstat']) assert.ok(page.includes(`id="${id}"`), id);
  }
  assert.ok(html.includes('id="covj_every"') && !remote.includes('id="covj_every"'));
  assert.ok(/covjLook = \$\('covj'\)\.checked && mode === 'dream'/.test(html));   // the stage sends only its own dream
});
