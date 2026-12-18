// #336: the knob box in the panel (static/knobbox.js) – the line whether it is plugged in, and a tile per knob and one
// for the switch: what it moves, the colour of its LED, unassigned ones marked.
// Run: node --test tests/js/knobbox.test.mjs   (the CI runs it too)
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { test } from 'node:test';

const require = createRequire(import.meta.url);
const K = require('../../static/knobbox.js');
const names = { strength: 'Transformation', master: 'Master brightness', next: 'next scene' };
const map = { 'box:k1': { target: 'strength', colour: '#ff28c8' }, 'box:k2': null, 'box:k8': { target: 'master', colour: '#ffffff' },
  'box:sw': { action: 'next', colour: '#50ffc8' } };

test('the line says whether the box is plugged in and how its switch stands', () => {
  assert.match(K.stateText(null), /not connected – plug it into the receiver’s Grove port/);
  assert.match(K.stateText({ there: false }), /not connected/);
  assert.equal(K.stateText({ there: true, switch: false }), 'Knob box: connected');
  assert.equal(K.stateText({ there: true, switch: true }), 'Knob box: connected · switch on');
});

test('eight knobs and the switch, each with what it moves in its LED colour; unassigned ones say so', () => {
  const t = K.tiles({ there: true, map }, names);
  assert.equal(t.length, 9);
  assert.deepEqual(t.map(x => x.label), ['1', '2', '3', '4', '5', '6', '7', '8', 'Switch']);
  assert.deepEqual(t[0], { key: 'box:k1', label: '1', what: 'Transformation', colour: '#ff28c8', target: 'strength', off: false, alt: null, live: 'main' });
  assert.equal(t[1].off, true); assert.equal(t[1].what, 'nothing'); assert.equal(t[1].colour, '');
  assert.equal(t[2].off, true);                                     // not in the map at all: nothing either
  assert.equal(t[8].what, 'next scene'); assert.equal(t[8].target, '');   // an action: no value bar
  assert.equal(K.tiles({ map: { 'box:k1': { target: 'odd' } } }, names)[0].what, 'odd');   // a name the list lacks: as it is
});

test('a knob with a second job shows both, and which one counts follows the switch', () => {
  const two = { ...map, 'box:k1+': { target: 'master', colour: '#ffffff' }, 'box:k2+': null };
  const off = K.tiles({ there: true, switch: false, map: two }, names), on = K.tiles({ there: true, switch: true, map: two }, names);
  assert.deepEqual(off[0].alt, { key: 'box:k1+', what: 'Master brightness', colour: '#ffffff', target: 'master' });
  assert.equal(off[0].live, 'main'); assert.equal(on[0].live, 'alt');
  assert.equal(on[0].what, 'Transformation', 'the first job stays on its line');
  assert.equal(on[1].alt, null); assert.equal(on[1].live, 'main'); assert.equal(on[7].live, 'main', 'no second job: the same either way');
  assert.equal('alt' in on[8], false, 'the switch has one job');
  assert.equal(K.stateText({ there: true, switch: true, map: two }), 'Knob box: connected · switch on · second layer');
  assert.equal(K.stateText({ there: true, switch: false, map: two }), 'Knob box: connected · first layer');
  assert.equal(K.stateText({ there: true, switch: true, map }), 'Knob box: connected · switch on', 'no second layer in use: as before');
});
