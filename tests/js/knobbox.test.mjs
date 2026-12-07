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
  assert.deepEqual(t[0], { key: 'box:k1', label: '1', what: 'Transformation', colour: '#ff28c8', target: 'strength', off: false });
  assert.equal(t[1].off, true); assert.equal(t[1].what, 'nothing'); assert.equal(t[1].colour, '');
  assert.equal(t[2].off, true);                                     // not in the map at all: nothing either
  assert.equal(t[8].what, 'next scene'); assert.equal(t[8].target, '');   // an action: no value bar
  assert.equal(K.tiles({ map: { 'box:k1': { target: 'odd' } } }, names)[0].what, 'odd');   // a name the list lacks: as it is
});
