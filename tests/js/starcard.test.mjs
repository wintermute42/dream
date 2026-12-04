// #271: the star projectors in the panel's Output card (static/starcard.js) – what the status line says at each step,
// what "Find" heard, the list of projectors with their switches and how each answers; the card is the panel's alone.
// Run: node --test tests/js/starcard.test.mjs   (the CI runs it too)
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { test } from 'node:test';

const require = createRequire(import.meta.url);
const S = require('../../static/starcard.js');
const A = 'bf00000000000000gal1', B = 'bf00000000000000moe2';
const devices = [{ id: A, name: 'Ceiling', product: 'Star projector', ip: '192.0.2.11', state: 'live' },
  { id: B, name: 'Shelf', product: 'Star projector', ip: '', state: 'noip' }];

test('the status line says what to do next, step by step', () => {
  assert.match(S.say({ st: 'nokeys' }), /run the setup once: uv run python tuya\.py/);
  assert.match(S.say({ st: 'ready', devices }, false, ''), /Tick the projectors/);
  assert.match(S.say({ st: 'ready', devices }, false, A), /Switch on/);
  assert.match(S.say({ st: 'ready', devices }, true, A), /Connecting/);
  assert.match(S.say({ st: 'ready', devices }, true, 'bf00000000000000gone'), /Tick the projectors/);   // chosen, but not in the file
  assert.match(S.say({ st: 'wait', devices }, true, A), /Waiting for the picture/);
  assert.match(S.say({ st: 'trouble', devices }, true, A), /None of the chosen projectors answers/);
  assert.equal(S.say({ st: 'live', n: 1 }), 'Live: one projector dreams along');
  assert.equal(S.say({ st: 'live', n: 2 }), 'Live: 2 projectors dream along');
  assert.equal(S.say({ st: 'something new' }), '');
});

test('"Find" says while it listens and what it heard', () => {
  assert.match(S.heardText({ finding: true, devices }), /Listening/);
  assert.equal(S.heardText({ heard: 1, devices }), 'Heard 1 of 2 projectors – their addresses are kept.');
  assert.match(S.heardText({ heard: 0, devices }), /No projector answered.*2\.4 GHz/);
  assert.equal(S.heardText({ devices }), '');
});

test('the list: each projector with its switch and how it answers', () => {
  const rows = S.rows({ devices: [...devices, { id: 'bf00000000000000off3', name: 'Desk', ip: '192.0.2.13', state: 'off' },
    { id: 'bf00000000000000odd4', name: 'Odd', ip: '', state: '__proto__' }] }, A);
  assert.deepEqual(rows.map(r => [r.name, r.checked, r.note]), [['Ceiling', true, '✨ dreams along'],
    ['Shelf', false, 'no address – 🔍 Find'], ['Desk', false, '192.0.2.13'], ['Odd', false, '']]);
  for (const [state, note] of [['down', /does not answer/], ['nodps', /DP mapping/], ['public', /not in the home network/], ['joining', /connecting/]])
    assert.match(S.rows({ devices: [{ id: A, name: 'x', state }] }, '')[0].note, note);
  assert.deepEqual(S.rows({}, ''), []);
});

test('the panel has the card, its script and every element it needs; Dream Control has none of it', () => {
  const html = readFileSync(new URL('../../static/index.html', import.meta.url), 'utf8');
  assert.ok(html.indexOf('<script src="/static/huecard.js">') < html.indexOf('<script src="/static/starcard.js">'));   // it borrows the Hue card's choice
  for (const id of ['starrow', 'stars', 'starglow', 'starlist', 'starfind', 'starfound', 'star_laser', 'stars_amt', 'v-stars_amt', 'starstat'])
    assert.ok(html.includes(`id="${id}"`), id);
  const remote = readFileSync(new URL('../../static/remote.html', import.meta.url), 'utf8');
  assert.ok(!remote.includes('starcard') && !remote.includes('stars_find') && !remote.includes('stars_sel'));
});
