// #344: the depth light's numbers (static/depthlight.js), which depth a picture gets, and the card's line – no browser.
// Run: node --test tests/js/depthlight.test.mjs   (the CI runs it too; what it looks like: gl-stage.test.mjs)
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { test } from 'node:test';

const require = createRequire(import.meta.url);
const DL = require('../../static/depthlight.js'), Card = require('../../static/depthcard.js');
const run = (light, s, o = {}) => { const out = []; for (let t = 0; t < s; t += 1 / 60) out.push(light.step({ dt: 1 / 60, k: 1, ...o })); return out; };

test('off is nothing, and it leaves softly', () => {
  const l = DL.create();
  assert.equal(l.step({ dt: 0.02, k: 0 }), null);
  const on = run(l, 3).at(-1);
  assert.ok(on.k > 0.99);
  const off = run(l, 3, { k: 0 }).map(x => (x ? x.k : 0));
  assert.ok(off[10] > 0.4, 'not cut off');
  assert.equal(off.at(-1), 0);
  assert.equal(l.step({ dt: 0.02, k: 0 }), null);
});

test('the lights go around the motif, also behind it, slowly and without a jump; thirty times a second', () => {
  const seq = run(DL.create(), 60);
  assert.ok(new Set(seq).size <= 60 * 31, 'no more than about thirty new frames a second');
  for (const lamp of ['a', 'b']) {
    const z = seq.map(x => x[lamp][2]);
    assert.ok(Math.min(...z) < 0.2 && Math.min(...z) > 0, `${lamp} goes behind the motif but stays before what is far`);
    assert.ok(Math.max(...z) > 1.2, `${lamp} comes to the front`);
    for (let i = 1; i < seq.length; i++) for (let c = 0; c < 3; c++) assert.ok(Math.abs(seq[i][lamp][c] - seq[i - 1][lamp][c]) < 0.04);
  }
});

test('the light moves around where the near things are, but never out of the picture', () => {
  const mean = at => { const s = run(DL.create(), 80, { near: at }).slice(-3000); return s.reduce((n, x) => n + x.a[0], 0) / s.length; };
  assert.ok(mean([0.7, 0.5]) - mean([0.3, 0.5]) > 0.25);
  assert.ok(mean([5, 0.5]) < 0.9);
  assert.ok(Number.isFinite(mean([NaN, 0.5])));
});

test('a beat makes it brighter for a moment; a wave comes now and then, from far to near', () => {
  const calm = run(DL.create(), 2).at(-1), hit = run(DL.create(), 2, { beat: 1 }).at(-1);
  assert.ok(hit.a[3] > calm.a[3] * 1.2 && hit.a[3] < calm.a[3] * 1.5);
  const waves = run(DL.create(), 40).map(x => x.wave), on = waves.filter(w => w[2] > 0.05).length / waves.length;
  assert.ok(on > 0.2 && on < 0.5, `a wave is there ${on} of the time`);
  for (let i = 1; i < waves.length; i++) if (waves[i][2] > 0 && waves[i - 1][2] > 0) assert.ok(waves[i][0] >= waves[i - 1][0], 'never backwards');
});

test('every style world has its light, and a change of the world glides', () => {
  const py = readFileSync(new URL('../../settings.py', import.meta.url), 'utf8');
  const worlds = [...py.match(/\nWORLDS = \(([^)]*)\)/)[1].matchAll(/"(\w+)"/g)].map(m => m[1]);
  assert.deepEqual(Object.keys(DL.LOOKS).sort(), [...worlds].sort());
  for (const [n, l] of Object.entries(DL.LOOKS)) for (const c of [l.a, l.b]) assert.ok(Math.min(...c) >= 0.4, `${n}: light, not neon`);
  const l = DL.create(); run(l, 2);
  const seq = run(l, 12, { world: 'deepsea' });
  assert.ok(Math.abs(seq[2].ca[0] - DL.LOOKS.classic.a[0]) < 0.05);
  assert.ok(Math.abs(seq.at(-1).ca[0] - DL.LOOKS.deepsea.a[0]) < 0.01);
  assert.ok(DL.create().step({ dt: 1, k: 1, world: 'nonsense' }));
});

test('the patterns have a slider of their own, wander without a jump and differ from world to world', () => {
  const l = DL.create(), seq = run(l, 30, { k: 0, p: 1 });
  assert.equal(seq.at(-1).k, 0); assert.ok(seq.at(-1).p > 0.99);
  for (let i = 1; i < seq.length; i++) {
    const d = (seq[i].pat[2] - seq[i - 1].pat[2] + 2) % 2;
    assert.ok(d < 0.05, 'forward, and over the end of the pattern unseen');
  }
  assert.ok(new Set(seq.map(x => x.pat[2])).size > 100, 'they move');
  const off = run(l, 4, { k: 0, p: 0 });
  assert.equal(off.at(-1), null);
  assert.deepEqual(Object.values(DL.LOOKS).map(x => x.lines[5]).sort(), [...DL.MOTIFS].sort(), 'every world has a motif of its own');
  // #352: … and colours of its own for it: three that differ, never dark, the run's pace a whole number
  const tones = Object.values(DL.LOOKS).map(x => x.tone);
  for (const [a, b, c, often, pace, dream, lamp] of tones) {
    for (const col of [a, b, c]) assert.ok(col.length === 3 && Math.max(...col) >= 0.8 && Math.min(...col) >= 0.15, 'light, not paint');
    assert.ok(Math.hypot(...a.map((v, i) => v - b[i])) > 0.25 && Math.hypot(...b.map((v, i) => v - c[i])) > 0.25, 'the three differ');
    assert.ok(often > 0 && Number.isInteger(pace) && dream >= 0 && dream <= 0.5 && lamp >= 0 && lamp <= 0.3);
  }
  assert.equal(new Set(tones.map(x => JSON.stringify(x.slice(0, 3)))).size, tones.length, 'no two worlds share their colours');
  const toned = run(DL.create(), 1, { p: 1, world: 'aurora' }).at(-1);
  assert.deepEqual([toned.tone, toned.how], [DL.LOOKS.aurora.tone.slice(0, 3).flat(), DL.LOOKS.aurora.tone.slice(3)]);
  assert.deepEqual(DL.unpack(JSON.parse(JSON.stringify(toned))).tone, toned.tone);
  assert.ok(DL.unpack(JSON.parse(JSON.stringify(seq.at(-1)))), 'an output window takes them without the light');
});

test('another world: the patterns fade out, then its own motif comes – never two, never a cut', () => {
  const l = DL.create(); run(l, 3, { p: 1 });
  const seq = run(l, 4, { p: 1, world: 'yantra' }), at = seq.findIndex(x => x.pat2[1] === DL.MOTIFS.indexOf('lotus'));
  assert.ok(at > 0 && seq[at].p < 0.02 && seq[at - 1].p < 0.02, 'it changes unseen');
  assert.ok(seq.at(-1).p > 0.99 && seq.slice(1).every((x, i) => Math.abs(x.p - seq[i].p) < 0.1));
  assert.deepEqual(seq.at(-1).pat.slice(0, 2), DL.LOOKS.yantra.lines.slice(0, 2));
});

test('where faces are goes along, at most four, and only as sound numbers', () => {
  const f = [0.5, 0.4, 0.1, 0.2], x = run(DL.create(), 1, { p: 1, faces: [f, [NaN, 1, 1, 1]] }).at(-1);
  assert.deepEqual(x.faces.slice(0, 5), [...f, 0]); assert.equal(x.faces.length, 16);
  assert.ok(run(DL.create(), 1, { p: 1, faces: Array(9).fill(f) }).at(-1).faces.every((v, i) => v === f[i % 4]));
  assert.ok(DL.unpack(JSON.parse(JSON.stringify(x))));
});

test('an output window takes only a whole, sound message', () => {
  const m = JSON.parse(JSON.stringify(run(DL.create(), 1).at(-1)));
  assert.deepEqual(DL.unpack(m), m);
  for (const bad of [null, 3, {}, { ...m, k: 0, p: 0 }, { ...m, p: undefined }, { ...m, pat: [1] }, { ...m, k: 'x' }, { ...m, a: [1, 2] }, { ...m, haze: [1, 2, 3, null] }, { ...m, wave: 'x' }]) assert.equal(DL.unpack(bad), null);
  assert.equal(DL.unpack({ ...m, k: 9 }).k, 1);
  assert.equal(DL.unpack({ ...m, a: [1e9, 0, 0, 1] }).a[0], 4);
});

test('the own depth of a clip counts as long as the dream keeps its shapes', () => {
  assert.ok(DL.keeps(0.45, 0.35) && !DL.keeps(0.8, 0.2) && !DL.keeps(0.3, 0.8));
  assert.equal(DL.indexAt({ fps: 12, n: 240 }, 1), 12);
  assert.equal(DL.indexAt({ fps: 12, n: 240 }, 99), 239);
  assert.equal(DL.indexAt({ fps: 0, n: 1 }, 5), 0);
  assert.equal(DL.indexAt({ fps: 12, n: 240 }, NaN), 0);
});

// a Dream made of answers: which path was asked, and what it says
function dream(answers) {
  const asked = [];
  const fetch = async (url, o) => {
    asked.push((o && o.method || 'GET') + ' ' + url);
    const a = await answers(url, o);
    return { ok: a.status === undefined || a.status === 200, status: a.status || 200, json: async () => a.json, blob: async () => a.blob || 'map', headers: { get: n => (n === 'X-Faces' ? a.faces : a.near) || '' } };
  };
  return { fetch, asked };
}
const settle = () => new Promise(r => setTimeout(r, 5));

test('a clip with its depth ready is lit with it; without, the picture is asked live', async () => {
  const put = [], d = dream(url => (url.startsWith('/depth/ahead?') ? { json: { key: 'k', fps: 12, n: 24 } } : { near: '0.3,0.6', faces: '0.5,0.4,0.1,0.2;x,1' }));
  const f = DL.feed({ put: (...a) => put.push(a), fetch: d.fetch });
  assert.equal(f.at(1), null);
  f.source('/library/file/a b.mp4'); f.source('/library/file/a b.mp4'); await settle();
  assert.deepEqual(d.asked, ['GET /depth/ahead?src=%2Flibrary%2Ffile%2Fa%20b.mp4'], 'asked once');
  assert.deepEqual(f.at(1), { key: 'k', i: 12 });
  await f.picture(1, 'jpeg', f.at(1));
  assert.equal(d.asked.at(-1), 'GET /depth/ahead/k/12'); assert.equal(f.from, 'own');
  await f.picture(2, 'jpeg', null);
  assert.equal(d.asked.at(-1), 'POST /depth'); assert.equal(f.from, 'live');
  assert.deepEqual(put, [[1, 'map', [0.3, 0.6], [[0.5, 0.4, 0.1, 0.2]]], [2, 'map', [0.3, 0.6], [[0.5, 0.4, 0.1, 0.2]]]]);
  f.source(''); assert.equal(f.at(1), null);
});

test('one live picture at a time, never a queue; a Dream without depth is left alone for a while', async () => {
  let now = 0, open; const gate = new Promise(r => { open = r; });
  const d = dream(async () => { await gate; return { status: 503 }; }), f = DL.feed({ put: () => assert.fail('no map'), fetch: d.fetch, now: () => now });
  const first = f.picture(1, 'x', null); await f.picture(2, 'x', null); await f.picture(3, 'x', null);
  assert.equal(d.asked.length, 1);
  open(); await first;
  await f.picture(4, 'x', null); assert.equal(d.asked.length, 1);
  now = 6000; await f.picture(5, 'x', null); assert.equal(d.asked.length, 2);
  assert.equal(f.from, '');
});

test('a map that comes later than that of a newer picture is not used; a broken line throws nothing', async () => {
  const put = []; let late; const gate = new Promise(r => { late = r; });
  const d = dream(async url => { if (url === '/depth') await gate; return {}; });
  const f = DL.feed({ put: id => put.push(id), fetch: d.fetch });
  const old = f.picture(1, 'x', null); await f.picture(2, 'x', { key: 'k', i: 0 }); late(); await old;
  assert.deepEqual(put, [2]);
  await DL.feed({ put: () => {}, fetch: async () => { throw new Error('gone'); } }).picture(1, 'x', null);
});

test('the card says in one line what is going on – and has the German for all of it', () => {
  const st = { model: 'ready' }, de = JSON.parse(readFileSync(new URL('../../static/i18n/de.json', import.meta.url), 'utf8'));
  const lines = [{ st, on: false, webgl: true, from: '' }, { st, on: true, webgl: true, from: 'own' }, { st, on: true, webgl: true, from: 'live' },
    { st, on: true, webgl: false, from: '' }, { st: { model: 'none' }, on: true, webgl: true, from: '' }, { st: { model: 'failed' }, on: true, webgl: true, from: '' },
    { st: { model: 'loading' }, on: true, webgl: true, from: '' }].map(Card.lineOf);
  assert.equal(new Set(lines).size, lines.length);
  for (const t of lines) assert.ok(de[t], t);
});
