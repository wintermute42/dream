// #352: the automatic – pictures and clips made by themselves (static/automake.js): when making starts, how long it
// rests, which picture the camera goes to next. No browser.
// Run: node --test tests/js/automake.test.mjs
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { test } from 'node:test';

const require = createRequire(import.meta.url);
const A = require('../../static/automake.js');
const S = 1000, on = (now = 0) => { const a = A.create(); a.settings({ auto_make: true }, now); return a; };
const pic = id => ({ id, kind: 'img', url: `/media/${id}.jpg` });

test('off: nothing is made, nothing is shown; one switch serves both inputs', () => {
  const a = A.create();
  assert.equal(a.kindOf('img'), null); assert.equal(a.due({ mode: 'img', now: 0 }), null);
  assert.equal(a.swap({ mode: 'img', now: 99 * S, travel: { deep: 1 }, pool: [pic('a'), pic('b')], current: 'a' }), null, 'off: the camera does not change pictures');
  a.settings({ auto_make: true }, 0);
  assert.deepEqual(['img', 'vid', 'dream', 'cam', 'flow'].map(a.kindOf), ['img', 'clip', null, null, null]);
  a.settings({ nonsense: 1 }, 0); assert.equal(a.kindOf('img'), 'img', 'another setting leaves it');
  a.settings({ auto_make: false }, 0); assert.equal(a.kindOf('vid'), null);
});

test('switched on: the first one at once, never two at a time, not while something else is computed', () => {
  const a = on(5 * S);
  assert.equal(a.due({ mode: 'img', now: 5 * S, busy: true }), null, 'something else is being made');
  assert.equal(a.due({ mode: 'img', now: 5 * S }), 'img');
  a.started('img', 5 * S);
  assert.equal(a.due({ mode: 'img', now: 6 * S }), null, 'one at a time');
  a.made('img', pic('n1'), 9 * S);
  assert.equal(a.due({ mode: 'img', now: 200 * S }), null, 'the ready one is not shown yet: no more are made');
});

test('it rests after each one: longer when the dream ran slower meanwhile, shorter when it did not', () => {
  const rests = pace => { const a = on(); let t = 0; const out = [];
    for (let i = 0; i < 8; i++) { a.started('img', t); t += 20 * S; a.made('img', pic('p' + i), t, pace); a.swap({ mode: 'img', now: t + 999 * S });
      let w = 0; while (!a.due({ mode: 'img', now: t + w }) && w < 999 * S) w += 100; out.push(w / S); t += w; }
    return out; };
  const calm = rests({ idle: 4.6, busy: 4.5 }), slowed = rests({ idle: 4.6, busy: 3.2 }), unknown = rests(null);
  assert.ok(calm.at(-1) < calm[0] && calm.at(-1) >= A.REST_S.img[0], `fluid: the rest shrinks to its least – ${calm}`);
  assert.ok(slowed.at(-1) > slowed[0] && slowed.at(-1) <= Math.min(20 * A.REST.max, A.REST_S.img[1]) + 0.2, `slowed: the rest grows, with an end – ${slowed}`);
  assert.ok(slowed.at(-1) > 3 * calm.at(-1));
  assert.ok(unknown.every(v => Math.abs(v - 20 * A.REST.first) < 0.2), `not measured: it stays as it started – ${unknown}`);
  assert.ok(Math.abs(calm.at(-1) - 20 * A.REST.min) < 0.2, 'never without a rest: half the making time at least');
  const quick = on(); quick.started('img', 0); quick.made('img', pic('q'), 2 * S, { idle: 5, busy: 5 }); quick.swap({ mode: 'img', now: 99 * S });
  assert.equal(quick.due({ mode: 'img', now: 5 * S }), null); assert.equal(quick.due({ mode: 'img', now: 6.1 * S }), 'img', 'and never sooner than 4 s');
});

test('a failure: the next try after half a minute', () => {
  const a = on(); a.started('img', 0); a.failed('img', 2 * S);
  assert.equal(a.due({ mode: 'img', now: 20 * S }), null);
  assert.equal(a.due({ mode: 'img', now: 33 * S }), 'img');
});

test('without the zoom pull a new picture takes over once the last one was there for a while', () => {
  const a = on(); a.shown('img', 0, 'old');
  a.started('img', 0); a.made('img', pic('n1'), 5 * S);
  assert.equal(a.swap({ mode: 'img', now: 6 * S, travel: null, pool: [pic('n1'), pic('old')], current: 'old' }), null, 'the old one stays a while');
  assert.equal(a.swap({ mode: 'img', now: (A.DWELL.img + 1) * S, travel: null, pool: [pic('n1'), pic('old')], current: 'old' }).id, 'n1');
  assert.equal(a.swap({ mode: 'img', now: 500 * S, travel: null, pool: [pic('n1'), pic('old')], current: 'n1' }), null, 'nothing new: it stays – no going through the pictures without the camera');
});

test('with the zoom pull the camera changes the picture when it has arrived: new ones first, then the longest unseen', () => {
  const a = on(), pool = [pic('e'), pic('d'), pic('c'), pic('b'), pic('a')];   // newest first
  let cur = 'a', t = 0; a.shown('img', t, cur);
  assert.equal(a.swap({ mode: 'img', now: 5 * S, travel: { deep: 0.5 }, pool, current: cur }), null, 'on its way: nothing changes');
  const order = [];
  for (let i = 0; i < 9; i++) { t += 10 * S; const it = a.swap({ mode: 'img', now: t, travel: { deep: 0.98 }, pool, current: cur }); cur = it.id; a.shown('img', t, cur); order.push(cur); }
  assert.deepEqual(order.slice(0, 4), ['e', 'd', 'c', 'b'], 'the unseen ones, newest first');
  assert.deepEqual(order.slice(4), ['a', 'e', 'd', 'c', 'b'], 'then round and round, the one not shown for the longest time');
  // a new picture comes in between: it is next, whatever the turn
  a.started('img', t); a.made('img', pic('new'), t + 3 * S);
  const got = a.swap({ mode: 'img', now: t + 10 * S, travel: { deep: 1 }, pool: [pic('new'), ...pool], current: cur });
  assert.equal(got.id, 'new');
  // a single picture: nowhere to go
  assert.equal(on().swap({ mode: 'img', now: S, travel: { deep: 1 }, pool: [pic('only')], current: 'only' }), null);
});

test('a camera that does not arrive does not hold a new picture back for ever', () => {
  const a = on(); a.started('img', 0); a.made('img', pic('n'), 4 * S);
  assert.equal(a.swap({ mode: 'img', now: 30 * S, travel: { deep: 0.2 }, pool: [], current: '' }), null);
  assert.equal(a.swap({ mode: 'img', now: (A.WAIT_DEEP + 5) * S, travel: { deep: 0.2 }, pool: [], current: '' }).id, 'n');
});

test('clips: a new one takes over when the last ran for a while; a choice by hand stays that long too', () => {
  const a = on(); a.started('clip', 0); a.made('clip', { id: 'c1', kind: 'clip' }, 80 * S);
  assert.equal(a.swap({ mode: 'vid', now: 81 * S }).id, 'c1'); a.shown('clip', 81 * S, 'c1');
  assert.equal(a.due({ mode: 'vid', now: 100 * S }), null, 'it rests');
  let t = 81 * S; while (!a.due({ mode: 'vid', now: t })) t += S;
  assert.ok((t - 80 * S) / S >= A.REST_S.clip[0] && (t - 80 * S) / S <= A.REST_S.clip[1]);
  a.started('clip', t); a.made('clip', { id: 'c2', kind: 'clip' }, t + 80 * S); a.hand(t + 80 * S, 'mine');
  assert.equal(a.swap({ mode: 'vid', now: t + 85 * S }), null, 'the clip chosen by hand stays a while');
  assert.equal(a.swap({ mode: 'vid', now: t + (81 + A.DWELL.clip) * S }).id, 'c2');
});

test('switched off, what was ready is dropped; switched on again it starts at once', () => {
  const a = on(); a.started('img', 0); a.made('img', pic('n'), 4 * S);
  a.settings({ auto_make: false }, 5 * S); a.settings({ auto_make: true }, 6 * S);
  assert.equal(a.swap({ mode: 'img', now: 99 * S, travel: null }), null);
  assert.equal(a.due({ mode: 'img', now: 6 * S }), 'img');
});

test('the camera travel counts only while it moves', () => {
  const travel = { last: { deep: 0.4 }, spot: { x: 0.3, y: 0.4 }, reset() {} };
  assert.equal(A.travelling(0, null), null);
  assert.equal(A.travelling(1000, travel).deep, 0.4);
  assert.equal(A.travelling(2500, travel), null, 'the same step for more than a second: it stands');
  travel.last = { deep: 0.99 };
  assert.equal(A.travelling(2600, travel).deep, 0.99);
});
