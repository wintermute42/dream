// #294: the card "Claude" of the panel and of Dream Control (static/claudecard.js) – the sentence for every state, the
// lamp, what it cost against the budgets; both pages have the card, only the panel has the budgets.
// Run: node --test tests/js/claudecard.test.mjs   (the CI runs it too)
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { test } from 'node:test';

const require = createRequire(import.meta.url);
const C = require('../../static/claudecard.js');

test('a sentence for every state, and what to do when Claude cannot be asked', () => {
  assert.equal(C.say({ st: 'ready', what: 'check' }), 'Signed in – ready.');
  assert.equal(C.say({ st: 'ready', what: 'wish' }), 'Ready · last: the Claude field');
  assert.equal(C.say({ st: 'ready', what: '__proto__' }), 'Ready.');            // an odd word: the plain text
  assert.match(C.say({ st: 'noauth' }), /ant auth login/);
  assert.match(C.say({ st: 'nolib' }), /uv sync/);
  for (const st of ['offline', 'busy', 'budget', 'refused', 'error']) assert.match(C.say({ st }), /carries on/, st);
  assert.match(C.say({ st: 'off' }), /local model/);
  assert.equal(C.say({ st: 'something new' }), '');
});

test('the lamp: green when ready, yellow while it waits, red when it cannot, grey when off', () => {
  assert.equal(C.lamp({ st: 'ready' }), 'on');
  assert.equal(C.lamp({ st: 'busy' }), 'wait');
  assert.equal(C.lamp({ st: 'unknown' }), 'wait');
  assert.equal(C.lamp({ st: 'noauth' }), 'bad');
  assert.equal(C.lamp({ st: 'budget' }), 'bad');
  assert.equal(C.lamp({ st: 'off' }), 'off');
});

test('what it cost against the budgets', () => {
  const m = C.money({ month: 5, month_cap: 20, day: 0.5, day_cap: 5 });
  assert.equal(m.month, 0.25);
  assert.equal(m.day, 0.1);
  assert.equal(m.text, 'This month 5.00 $ of 20 $ · today 0.50 $ of 5.00 $');
  assert.equal(C.money({ month: 30, month_cap: 20 }).month, 1);                  // never past the end of the bar
  assert.equal(C.money({ month: 0, month_cap: 0 }).month, 1);                    // no budget: the bar is full
});

test('both pages have the card; only the panel sets the budgets', () => {
  const html = readFileSync(new URL('../../static/index.html', import.meta.url), 'utf8');
  const remote = readFileSync(new URL('../../static/remote.html', import.meta.url), 'utf8');
  for (const page of [html, remote]) {
    assert.ok(page.includes('<script src="/static/claudecard.js">'));
    for (const id of ['claudecard', 'claude', 'claudelamp', 'claudestat', 'claudemonthbar', 'claudedaybar', 'claudemoney', 'claudecheck'])
      assert.ok(page.includes(`id="${id}"`) || page.includes(`data-ui="${id}"`), id);   // #256: Dream Control draws the switch from the schema
  }
  for (const id of ['claude_month', 'claude_day']) {
    assert.ok(html.includes(`id="${id}"`), id);
    assert.ok(!remote.includes(`id="${id}"`), id);
  }
});
