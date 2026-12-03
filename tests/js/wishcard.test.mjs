// #296, #307: the Claude field in the panel and in Dream Control (static/wishcard.js) – the status line (Claude did it,
// a fresh picture comes, nothing fitted, undone, a problem answered, without Claude), a chip per changed setting with
// its direction, the lamp of an answer to a problem; both pages carry the card, only the panel has the 🎙 (Dream
// Control dictates with the keyboard); nothing of the co-VJ, the night's plan or the review is left.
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
  assert.equal(W.say({ st: 'done', said: 'Film noir.', picture: true }), 'Film noir. A fresh picture is being painted …');
  assert.equal(W.say({ st: 'diagnose', said: 'Two stages are open.', do: 'Close one.' }), 'Two stages are open. → Close one.');
  assert.match(W.say({ st: 'rules', said: 'Few pictures.', do: 'Size 512.' }), /^Few pictures\. → Size 512\. \(by rules/);
});

test('the lamp only for an answer to a problem', () => {
  assert.deepEqual(['ok', 'tight', 'bad', '', undefined].map(level => W.lamp({ level })), ['on', 'wait', 'bad', 'off', 'off']);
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
    for (const id of ['wishcard', 'wishtext', 'wishgo', 'wishsay', 'wishlamp', 'wishchanges', 'wishundo']) assert.ok(page.includes(`id="${id}"`), id);
    for (const gone of ['covj', 'nightcard', 'showlogcard', 'diagnose"', 'room_now']) assert.ok(!page.includes(gone), gone);
  }
  assert.ok(html.includes('id="wishvoice"') && !remote.includes('id="wishvoice"'));
});

// #308: a question answered from the manual – the section's name, what "Do that" offers, and the way without Claude
test('an answer from the manual and its offer', () => {
  const a = { st: 'answer', said: 'Open the output window.', section: 'Output on a projector', offer: { changes: [['master', 1, 0.8]], open: 'output' } };
  assert.equal(W.say(a), 'Open the output window. More in the manual: “Output on a projector”.');
  assert.equal(W.say({ ...a, section: '' }), 'Open the output window.');
  assert.deepEqual(W.chips(a).map(c => [c.key, c.dir]), [['master', 'down']]);
  assert.deepEqual(W.offer(a, true), { changes: true, page: 'output' });
  assert.deepEqual(W.offer(a, false), { changes: true, page: '' });                 // Dream Control opens no page
  assert.equal(W.offer({ ...a, offer: { changes: [], open: 'output' } }, false), null);
  assert.equal(W.offer({ st: 'done', offer: a.offer }, true), null);
  assert.equal(W.say({ st: 'hint', error: 'off', section: 'One · Two' }), 'Claude is switched off – perhaps in the manual: “One · Two”.');
  assert.equal(W.say({ st: 'hint', error: 'error', section: '' }), 'Without Claude – the manual has no section that fits.');
});

test('both pages have "Do that"; only the panel opens a page with it', () => {
  const html = readFileSync(new URL('../../static/index.html', import.meta.url), 'utf8');
  const remote = readFileSync(new URL('../../static/remote.html', import.meta.url), 'utf8');
  for (const page of [html, remote]) assert.ok(page.includes('id="wishdo"'));
  assert.match(html, /WishCard\.mount\(\{ el: \$, send: sendCtl, open:/);
  assert.ok(!/WishCard\.mount\([^)]*open:/.test(remote));
});

// what words may not change is shown, so the sentence never claims more than was done (acceptance 2026-12-03)
test('what words may not change', () => {
  assert.equal(W.say({ st: 'nothing', said: 'Switched to the camera.', refused: ['mode_x'] }), 'Switched to the camera. Not possible by words: mode_x.');
  assert.equal(W.say({ st: 'done', said: 'Paused.', refused: ['backend', 'running'] }), 'Paused. Not possible by words: backend, Running.');
  assert.equal(W.chips({ changes: [['mode', 'dream', 'cam']] })[0].name, 'Input');
});

test('the Claude field’s 🎙 shows its own recording and can be tapped', () => {
  const html = readFileSync(new URL('../../static/index.html', import.meta.url), 'utf8');
  assert.match(html, /const voiceBtn = \(\) => \$\(\{ wish: 'wishvoice'/);
  assert.ok(!html.includes("$('voice').classList.add('rec')"));
  assert.match(html, /voiceTarget === 'wish' && \$\('wishsay'\)/);
});

test('what was left as it is (a blackout is never Claude’s)', () => {
  assert.equal(W.say({ st: 'nothing', held: ['master'] }), 'Nothing changed. Left as it is: Master brightness – pause and blackout stay your buttons.');
});
