// #352: pictures and clips made by themselves (static/automake.js) – when making starts, when the new one is shown
// (its time, the camera's arrival in its spot), a choice by hand, a failure, switching off.
// Run: node --test tests/js/automake.test.mjs
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { test } from 'node:test';

const require = createRequire(import.meta.url);
const A = require('../../static/automake.js');
const S = 1000;

test('off: nothing is made, whatever the input', () => {
  const a = A.create();
  a.settings({ auto_img: 0, auto_clip: 0 }, 0);
  for (const mode of ['dream', 'img', 'vid', 'cam']) assert.equal(a.due({ mode, now: 0 }), null);
  assert.equal(a.kindOf('img'), null);
});

test('a picture only for the input "Picture", a clip only for "Video"', () => {
  const a = A.create();
  a.settings({ auto_img: 60, auto_clip: 0 }, 0);
  assert.equal(a.kindOf('img'), 'img');
  assert.equal(a.kindOf('vid'), null);
  assert.equal(a.due({ mode: 'dream', now: 0 }), null);
  assert.equal(a.due({ mode: 'img', now: 0 }), 'img');           // switched on: the first one at once
  a.settings({ auto_clip: 120 }, 0);
  assert.equal(a.due({ mode: 'vid', now: 0 }), 'clip');
});

test('the pace: made ahead, shown when its time comes, then the next pace', () => {
  const a = A.create();
  a.settings({ auto_img: 60 }, 0);
  assert.equal(a.due({ mode: 'img', now: 0 }), 'img');
  a.started('img', 0);
  assert.equal(a.due({ mode: 'img', now: 1 * S }), null);        // one at a time
  a.made('img', { url: '/a.jpg' }, 10 * S);
  const item = a.swap({ mode: 'img', now: 10 * S });
  assert.deepEqual(item, { url: '/a.jpg' });
  a.shown('img', 10 * S);
  assert.equal(a.swap({ mode: 'img', now: 11 * S }), null);       // nothing ready
  // it took 10 s: the next is started 10 s before its time (60 s after the first was shown), with the measure halved in
  const took = a.state().took.img;
  assert.ok(took > 10 && took < 12, String(took));
  assert.equal(a.due({ mode: 'img', now: 10 * S + 60 * S - took * S - 100 }), null);
  assert.equal(a.due({ mode: 'img', now: 10 * S + 60 * S - took * S + 100 }), 'img');
  a.started('img', 60 * S); a.made('img', { url: '/b.jpg' }, 65 * S);
  assert.equal(a.swap({ mode: 'img', now: 65 * S }), null);        // ready early: it waits for its time
  assert.deepEqual(a.swap({ mode: 'img', now: 70 * S }), { url: '/b.jpg' });
});

test('busy elsewhere (a picture made by hand, the autopilot): nothing starts', () => {
  const a = A.create();
  a.settings({ auto_img: 20 }, 0);
  assert.equal(a.due({ mode: 'img', now: 0, busy: true }), null);
  assert.equal(a.due({ mode: 'img', now: 0 }), 'img');
});

test('never more often than the minimum', () => {
  const a = A.create();
  a.settings({ auto_img: 5 }, 0);
  a.started('img', 0); a.made('img', { url: '/a.jpg' }, 1 * S); a.swap({ mode: 'img', now: 1 * S }); a.shown('img', 1 * S);
  a.started('img', 2 * S); a.made('img', { url: '/b.jpg' }, 3 * S);
  assert.equal(a.swap({ mode: 'img', now: 1 * S + A.MIN.img * S - 10 }), null);
  assert.ok(a.swap({ mode: 'img', now: 1 * S + A.MIN.img * S }));
});

test('with the camera travelling: the new picture waits until the camera has arrived in its spot', () => {
  const a = A.create();
  a.settings({ auto_img: 20 }, 0);
  a.started('img', 0); a.made('img', { url: '/a.jpg' }, 5 * S);
  assert.equal(a.swap({ mode: 'img', now: 5 * S, travel: { deep: 0.6 } }), null);
  assert.equal(a.swap({ mode: 'img', now: 8 * S, travel: { deep: 0.9 } }), null);
  assert.deepEqual(a.swap({ mode: 'img', now: 9 * S, travel: { deep: 0.98 } }), { url: '/a.jpg' });
});

test('… but not for ever: a camera that does not arrive is passed after one and a half paces', () => {
  const a = A.create();
  a.settings({ auto_img: 20 }, 0);
  a.shown('img', 0);
  a.started('img', 10 * S); a.made('img', { url: '/a.jpg' }, 15 * S);
  assert.equal(a.swap({ mode: 'img', now: 40 * S, travel: { deep: 0.2 } }), null);
  assert.ok(a.swap({ mode: 'img', now: 51 * S, travel: { deep: 0.2 } }));
});

test('a choice by hand stays at least two minutes', () => {
  const a = A.create();
  a.settings({ auto_img: 20 }, 0);
  a.shown('img', 0);
  a.hand(10 * S);
  assert.equal(a.due({ mode: 'img', now: 30 * S }), null);
  a.started('img', 115 * S); a.made('img', { url: '/a.jpg' }, 120 * S);
  assert.equal(a.swap({ mode: 'img', now: 125 * S }), null);
  assert.ok(a.swap({ mode: 'img', now: 130 * S }));
});

test('a failure: tried again later, not at once', () => {
  const a = A.create();
  a.settings({ auto_clip: 60 }, 0);
  a.started('clip', 0); a.failed('clip', 2 * S);
  assert.equal(a.due({ mode: 'vid', now: 3 * S }), null);
  assert.equal(a.due({ mode: 'vid', now: 40 * S }), 'clip');
});

test('switched off: what was ready is dropped, what is being made is not shown', () => {
  const a = A.create();
  a.settings({ auto_img: 20 }, 0);
  a.started('img', 0); a.made('img', { url: '/a.jpg' }, 5 * S);
  a.settings({ auto_img: 0 }, 6 * S);
  assert.equal(a.swap({ mode: 'img', now: 30 * S }), null);
  a.settings({ auto_img: 20 }, 31 * S);
  a.started('img', 31 * S);
  a.settings({ auto_img: 0 }, 32 * S);
  a.made('img', { url: '/b.jpg' }, 35 * S);
  a.settings({ auto_img: 20 }, 36 * S);
  assert.equal(a.state().img.ready, false);
});

test('the camera travel counts only while it moves', () => {
  const travel = { last: { deep: 0.5 }, spot: { x: 0.3, y: 0.4, w: 0.2 }, reset: s => { travel.got = s; } };
  const t = A.travelling(0, travel);
  assert.equal(t.deep, 0.5);
  t.reset(t.spot);
  assert.deepEqual(travel.got, { x: 0.3, y: 0.4, w: 0.2 });
  assert.ok(A.travelling(900, travel));
  assert.equal(A.travelling(1200, travel), null);                 // no new step for a second: it stands
  travel.last = { deep: 0.6 };
  assert.equal(A.travelling(1300, travel).deep, 0.6);
  assert.equal(A.travelling(0, null), null);
});
