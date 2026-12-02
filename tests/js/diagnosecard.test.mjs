// #305: "Why is it stuttering?" in the panel and in Dream Control (static/diagnosecard.js) – the line (what is wrong,
// what to do, whether rules answered) and the lamp; both pages carry the button.
// Run: node --test tests/js/diagnosecard.test.mjs   (the CI runs it too)
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { test } from 'node:test';

const require = createRequire(import.meta.url);
const D = require('../../static/diagnosecard.js');

test('the line', () => {
  assert.equal(D.say({}), '');
  assert.match(D.say({ st: 'asking' }), /looks at the numbers/);
  assert.equal(D.say({ st: 'idle', what: 'Swap at 3 GB.', do: 'Close the browser.', by: 'claude' }), 'Swap at 3 GB. → Close the browser.');
  assert.match(D.say({ st: 'idle', what: 'Few pictures.', do: 'Size 512.', by: 'rules' }), /^Few pictures\. → Size 512\. \(by rules/);
});

test('the lamp', () => {
  assert.deepEqual(['ok', 'tight', 'bad', '', undefined].map(level => D.lamp({ level })), ['on', 'wait', 'bad', 'off', 'off']);
});

test('the button asks once and waits', () => {
  const els = { diagnose: { disabled: false }, diaglamp: { dataset: {} }, diagsay: { textContent: '' } };
  const sent = [];
  const card = D.mount({ el: id => els[id], send: m => sent.push(m) });
  els.diagnose.onclick();
  assert.deepEqual(sent, [{ diagnose: true }]);
  assert.equal(els.diagnose.disabled, true);
  assert.equal(els.diaglamp.dataset.st, 'wait');
  card.show({ st: 'idle', level: 'bad', what: 'a', do: 'b', by: 'claude' });
  assert.equal(els.diagnose.disabled, false);
  assert.equal(els.diaglamp.dataset.st, 'bad');
  assert.equal(els.diagsay.textContent, 'a → b');
});

test('both pages carry the button', () => {
  for (const name of ['index.html', 'remote.html']) {
    const page = readFileSync(new URL(`../../static/${name}`, import.meta.url), 'utf8');
    assert.ok(page.includes('<script src="/static/diagnosecard.js">'), name);
    for (const id of ['diagnose', 'diaglamp', 'diagsay']) assert.ok(page.includes(`id="${id}"`), `${name} ${id}`);
  }
});
