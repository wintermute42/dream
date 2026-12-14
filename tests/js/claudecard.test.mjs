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

test('#207: which way wrote the words – Claude, the local model or none, and what Ollama lacks', () => {
  assert.deepEqual(C.way({ way: 'claude', what: 'voice' }), { lamp: 'on', text: 'Words by: Claude · spoken prompt' });
  assert.deepEqual(C.way({ way: 'local', what: 'playlist' }), { lamp: 'on', text: 'Words by: the local model (Ollama) · AI playlist' });
  assert.equal(C.way({ way: 'none', what: 'energy' }).lamp, 'bad');
  assert.match(C.way({ way: 'none', ollama: 'nomodel', model: 'llama3.2:3b' }).text, /ollama pull llama3\.2:3b/);
  assert.match(C.way({ way: 'none', ollama: 'noinstall' }).text, /brew install ollama/);
  assert.deepEqual(C.way({ way: 'local', ollama: 'starting' }), { lamp: 'wait', text: 'Language model starting …' });
  assert.match(C.way({}).text, /Claude, else the local model/);                   // nothing asked yet
  assert.match(C.way({ local: true }).text, /^Words by: the local model/);        // the switch: only the local way
  assert.equal(C.way({ way: 'claude', what: '__proto__' }).text, 'Words by: Claude');   // an odd word: no label
});

test('#207: both pages have the switch "Words only on this Mac" and the line of the way', () => {
  const html = readFileSync(new URL('../../static/index.html', import.meta.url), 'utf8');
  const remote = readFileSync(new URL('../../static/remote.html', import.meta.url), 'utf8');
  for (const page of [html, remote]) {
    assert.ok(page.includes('id="words_local"') || page.includes('data-ui="words_local"'));
    for (const id of ['wordslamp', 'wordsway']) assert.ok(page.includes(`id="${id}"`), id);
  }
});
