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

// #350: how the light moves – the four ways, the beat, the colours and the shadow's light
const beats = (light, s, every, o = {}) => { const out = []; for (let i = 0; i < s * 60; i++) out.push(light.step({ dt: 1 / 60, k: 1, p: 1, beat: i % Math.round(every * 60) === 0 ? 1 : Math.max(0, 1 - (i % Math.round(every * 60)) / 12), ...o })); return out; };
const ringsOf = x => x.ways.filter(r => r >= 0);

test('seven ways to move; circling is today\'s and the one the windows take when they are not told', () => {
  assert.deepEqual(DL.WAYS, ['circle', 'rings', 'breathe', 'scan', 'water', 'grid', 'waves']);
  const today = run(DL.create(), 5).at(-1), told = run(DL.create(), 5, { way: 'circle' }).at(-1), odd = run(DL.create(), 5, { way: 'nonsense' }).at(-1);
  assert.deepEqual(told, today); assert.deepEqual(odd, today, 'an unknown way is the circle');
  assert.deepEqual([today.move[0], today.move[1]], [0, 0], 'no rings, no fan');
  const old = { ...today }; for (const n of ['move', 'ways', 'hues', 'src']) delete old[n];
  const u = DL.unpack(JSON.parse(JSON.stringify(old)));
  assert.ok(u && u.move[1] === 0 && u.ways.every(r => r < 0), 'a message without a way: the circle');
});

test('concentric: a ring starts at every beat and runs outwards; without music in a calm time of its own', () => {
  const l = DL.create(), seq = beats(l, 6, 0.5, { way: 'rings' });
  const end = seq.at(-1);
  assert.equal(end.move[0], 1); assert.ok(end.move[1] > 0.99, 'all there');
  assert.ok(ringsOf(end).length >= 3 && ringsOf(end).length <= 4, 'several rings on their way, never more than four');
  for (let i = 1; i < seq.length; i++) {                        // a ring only grows: it never jumps back
    const a = ringsOf(seq[i - 1]).at(-1), b = ringsOf(seq[i]).at(-1);
    if (a !== undefined && b !== undefined && b >= a) assert.ok(b - a < 0.05);
  }
  let born = 0; for (let i = 1; i < seq.length; i++) if (ringsOf(seq[i]).some(r => r < 0.02) && !ringsOf(seq[i - 1]).some(r => r < 0.02)) born++;
  assert.ok(born >= 10 && born <= 13, `one ring a beat (${born} in 6 s at 2 a second)`);
  const quiet = run(DL.create(), 10, { way: 'rings', p: 1 });       // no music
  let selfBorn = 0; for (let i = 1; i < quiet.length; i++) if (ringsOf(quiet[i]).some(r => r < 0.02) && !ringsOf(quiet[i - 1]).some(r => r < 0.02)) selfBorn++;
  assert.ok(selfBorn >= 4 && selfBorn <= 6, `about one every ${DL.RING_SELF} s (${selfBorn})`);
  assert.equal(end.wave[2], 0, 'the wave of the circle rests');
  assert.ok(end.src[2] > 0.9 && end.src[1] < end.move[3], 'the rings\' light comes from before the motif and a little above: its shadow falls behind it');
});

test('rings and fan take the world\'s three colours, a drop turns them on', () => {
  const seq = beats(DL.create(), 4, 0.5, { way: 'rings', world: 'aurora' }), end = seq.at(-1);
  const live = end.ways.map((r, i) => (r >= 0 ? end.hues[i] : null)).filter(h => h !== null);
  assert.ok(new Set(live).size === 3, 'one after the other in the three colours');
  assert.deepEqual(end.tone, DL.LOOKS.aurora.tone.slice(0, 3).flat(), 'the world\'s colours');
  const l = DL.create(); beats(l, 3, 0.5, { way: 'water' });
  const before = l.step({ dt: 1 / 60, k: 1, way: 'sweep' }).hues[0];
  l.step({ dt: 1 / 60, k: 1, way: 'sweep', drop: 1 });
  const after = beats(l, 0.2, 0.5, { way: 'water', drop: 0.95 }).at(-1).hues[0];
  assert.equal(after, (before + 1) % 3, 'the drop turned them on, once');
});

test('breathing: the light swells and ebbs with the beat and stays where it is', () => {
  const seq = beats(DL.create(), 8, 0.5, { way: 'breathe' }).slice(-180);   // the last three seconds
  const s = seq.map(x => x.a[3]), z = seq.map(x => x.a.slice(0, 3));
  assert.ok(Math.max(...s) > 2.2 * Math.min(...s), `it swells and ebbs (${Math.min(...s)} … ${Math.max(...s)})`);
  for (const p of z) for (let c = 0; c < 3; c++) assert.ok(Math.abs(p[c] - z[0][c]) < 0.01, 'the lights do not wander');
  const v = s.filter((x, i) => i === 0 || x !== s[i - 1]);      // (thirty new values a second)
  let turns = 0; for (let i = 2; i < v.length; i++) if (Math.sign(v[i] - v[i - 1]) !== Math.sign(v[i - 1] - v[i - 2])) turns++;
  assert.ok(turns >= 4 && turns <= 10, `a breath every two beats (${turns} turns in 3 s)`);
  for (let i = 1; i < s.length; i++) assert.ok(Math.abs(s[i] - s[i - 1]) < 0.15, 'softly');
});

const turned = (seq, n = 0) => { let a = 0; for (let i = 1; i < seq.length; i++) a += (seq[i].ways[n] - seq[i - 1].ways[n] + 1) % 1; return a; };
test('water, grid, waves: they flow on and on without a jump, a beat pushes them, the tempo sets how fast', () => {
  for (const [way, at] of [['water', 4], ['grid', 5], ['waves', 6]]) {
    const calm = run(DL.create(), 10, { way }), music = beats(DL.create(), 10, 0.5, { way }), fast = run(DL.create(), 10, { way, tempo: 2 });
    assert.equal(calm.at(-1).move[0], at); assert.ok(calm.at(-1).move[1] > 0.99, `${way} is all there`);
    assert.ok(turned(calm) > 0.3, `${way} flows (${turned(calm)} turns in 10 s)`);
    assert.ok(turned(music) > 1.3 * turned(calm), `${way}: the beat pushes it on`);
    assert.ok(Math.abs(turned(fast) / turned(calm) - 2) < 0.1, `${way}: twice the tempo, twice as fast`);
    for (let i = 1; i < music.length; i++) assert.ok((music[i].ways[0] - music[i - 1].ways[0] + 1) % 1 < 0.05, `${way}: no jump`);
    for (const x of music) assert.ok(x.ways[0] >= 0 && x.ways[0] < 1 && x.ways.every(v => Math.abs(v) <= 4), 'what a window takes');
    const push = n => music.map(x => x.ways[n]); const k = push(way === 'waves' ? 1 : 2);
    assert.ok(Math.max(...k) > 0.9 && Math.min(...k.slice(60)) < 0.3, `${way}: the push of a beat fades again`);
  }
  assert.ok(turned(run(DL.create(), 10, { way: 'water' }), 1) > 0.2, 'the water has a second current');
});

test('the grid turns to a new figure at every beat – a movement, never a jump – and goes through four shapes', () => {
  const seq = beats(DL.create(), 8, 0.5, { way: 'grid' });
  let most = 0; for (let i = 1; i < seq.length; i++) most = Math.max(most, Math.abs(seq[i].ways[1] - seq[i - 1].ways[1]));
  assert.ok(most > 0.02 && most < 0.3, `it swings over (${most} rad a frame at most)`);
  let step = 0; for (let i = 1; i < seq.length; i++) step = Math.max(step, Math.abs(seq[i].ways[3] - seq[i - 1].ways[3]));
  assert.ok(step > 0.01 && step < 0.3, `one shape fades into the next (${step} a frame at most)`);
  for (let i = 0; i < 8; i++) assert.equal(Math.abs(DL.FIGURES[i][1] - DL.FIGURES[(i + 1) % 8][1]), 1, 'neighbours in the list are neighbouring shapes');
  const ang = seq.slice(120).map(x => x.ways[1]), cross = seq.map(x => x.ways[3]);
  assert.ok(Math.max(...ang) - Math.min(...ang) > 1.5, 'it turns far');
  assert.ok(Math.min(...cross) < 0.1 && Math.max(...cross) > 2.7, 'from the honeycomb to the rings');
  const calm = run(DL.create(), 8, { way: 'grid' });
  assert.ok(Math.abs(calm[200].ways[1] - calm[440].ways[1]) > 0.2, 'without music the figures change in a time of their own');
  assert.equal(DL.FIGURES.length, 8);
});

test('through the depth: a sheet of light at every beat, in turn from near to far and from far to near', () => {
  const seq = beats(DL.create(), 6, 0.5, { way: 'scan' }), end = seq.at(-1);
  assert.equal(end.move[0], 3); assert.ok(ringsOf(end).length >= 2 && ringsOf(end).length <= 4);
  for (const x of seq) assert.ok(x.ways.every(z => z === -1 || (z > 0 && z <= 1.11)));
  const dirs = new Set(); for (let i = 1; i < seq.length; i++) { const a = seq[i - 1].ways, b = seq[i].ways; a.forEach((z, n) => { if (z > 0.3 && z < 0.7 && b[n] > 0 && Math.abs(b[n] - z) < 0.05 && b[n] !== z) dirs.add(Math.sign(b[n] - z)); }); }
  assert.deepEqual([...dirs].sort(), [-1, 1], 'both directions');
  assert.ok(births(run(DL.create(), 10, { way: 'scan' })) >= 2, 'without music too');
});

test('another way fades out first, then the new one comes – the lights never jump', () => {
  const l = DL.create(); const a = run(l, 5, { way: 'circle', p: 1 }), b = run(l, 3, { way: 'breathe', p: 1 }), c = run(l, 3, { way: 'water', p: 1 });
  const all = [...a, ...b, ...c];
  for (let i = 1; i < all.length; i++) for (const lamp of ['a', 'b']) for (let n = 0; n < 3; n++) assert.ok(Math.abs(all[i][lamp][n] - all[i - 1][lamp][n]) < 0.06, `${lamp} jumps at ${i}`);
  const k = c.map(x => x.move[1]);
  assert.ok(k[0] < 0.05 && k.at(-1) > 0.99, 'the water comes in softly');
});

// the tempo of the light (the setting depth_tempo)
const births = seq => { let n = 0, was = Infinity; for (const x of seq) { const r = ringsOf(x), m = r.length ? Math.min(...r) : Infinity; if (m < was - 1e-6) n++; was = m; } return n; };
test('the tempo: half as fast to four times as fast, and 1 is as before', () => {
  assert.deepEqual(DL.TEMPO, [0.5, 4]);
  assert.deepEqual(run(DL.create(), 5, { tempo: 1 }), run(DL.create(), 5), 'tempo 1 changes nothing');
  assert.deepEqual(run(DL.create(), 5, { tempo: 'x' }).at(-1), run(DL.create(), 5).at(-1), 'nonsense is 1');
  assert.deepEqual(run(DL.create(), 5, { tempo: 9 }).at(-1), run(DL.create(), 5, { tempo: 4 }).at(-1), 'never beyond four times');
  // the lights go round faster, the patterns flow faster
  const way = t => { const s = run(DL.create(), 4, { p: 1, tempo: t }); let a = 0, f = 0; for (let i = 1; i < s.length; i++) { a += Math.abs(s[i].a[0] - s[i - 1].a[0]); f += (s[i].pat[2] - s[i - 1].pat[2] + 2) % 2; } return [a, f]; };
  const [slow, mid, fast, top] = [0.5, 1, 2, 4].map(way);
  assert.ok(top[0] > 1.4 * fast[0] && Math.abs(top[1] / mid[1] - 4) < 0.2, `at the top: ${top}`);
  assert.ok(slow[0] < 0.7 * mid[0] && fast[0] > 1.4 * mid[0], `the lights: ${slow[0]} < ${mid[0]} < ${fast[0]}`);
  assert.ok(Math.abs(slow[1] / mid[1] - 0.5) < 0.05 && Math.abs(fast[1] / mid[1] - 2) < 0.1, `the patterns: ${slow[1]} ${mid[1]} ${fast[1]}`);
});

test('the tempo without music: rings and breath in their own time, faster or slower', () => {
  const n = t => births(run(DL.create(), 20, { way: 'rings', tempo: t }));
  const [slow, mid, fast, top] = [0.5, 1, 2, 4].map(n);
  assert.ok(slow >= 5 && slow <= 6 && mid >= 10 && mid <= 12 && fast >= 20 && fast <= 23 && top >= 40 && top <= 46, `rings in 20 s: ${slow}, ${mid}, ${fast}, ${top}`);
});

test('the tempo with music keeps to the beat: every second beat, every beat, twice a beat', () => {
  assert.deepEqual([0.5, 0.7, 0.75, 1, 1.45, 1.5, 2, 2.95, 3, 4].map(DL.perBeat), [0.5, 0.5, 1, 1, 1, 2, 2, 2, 4, 4]);
  const n = t => births(beats(DL.create(), 10, 0.5, { way: 'rings', tempo: t }));   // 20 beats
  const [slow, mid, fast, top] = [0.5, 1, 2, 4].map(n);
  assert.ok(Math.abs(slow - 10) <= 1 && Math.abs(mid - 20) <= 1 && Math.abs(fast - 40) <= 2 && Math.abs(top - 80) <= 4, `rings at 20 beats: ${slow}, ${mid}, ${fast}, ${top}`);
  // never more than four rings at once, also at twice the beat
  for (const t of [2, 4]) for (const x of beats(DL.create(), 10, 0.5, { way: 'rings', tempo: t })) assert.ok(ringsOf(x).length <= 4);
});

// ---------- #354: shadow patterns – the light falls through a stencil ----------
const gob = x => x.gobo, gob2 = x => x.gobo2;
test('shadow patterns: off by default, a slider of their own, six patterns and every style world has one', () => {
  assert.deepEqual(DL.GOBOS, ['stripes', 'lattice', 'canopy', 'rays', 'dots', 'ripples']);
  assert.equal(gob(run(DL.create(), 2).at(-1))[1], 0, 'without the slider there is no shadow pattern');
  const on = run(DL.create(), 3, { gobo: 0.8 }).at(-1);
  assert.ok(Math.abs(gob(on)[1] - 0.8) < 0.01, `the slider sets how strong (${gob(on)[1]})`);
  for (const w of Object.keys(DL.LOOKS)) assert.ok(DL.GOBOS.includes(DL.GOBO_OF[w]), `${w} has a pattern`);
  assert.equal(new Set(Object.values(DL.GOBO_OF)).size, DL.GOBOS.length, 'every pattern belongs to some world');
  assert.equal(gob(run(DL.create(), 2, { gobo: 1, world: 'deepsea' }).at(-1))[0], DL.GOBOS.indexOf('ripples'), 'the deep sea: water');
  assert.equal(gob(run(DL.create(), 2, { gobo: 1, world: 'geometry' }).at(-1))[0], DL.GOBOS.indexOf('lattice'), 'geometry: a window');
  assert.equal(gob(run(DL.create(), 2, { gobo: 1, world: 'deepsea', shape: 'dots' }).at(-1))[0], DL.GOBOS.indexOf('dots'), 'a chosen pattern wins over the world');
  assert.equal(gob(run(DL.create(), 2, { gobo: 1, world: 'deepsea', shape: 'world' }).at(-1))[0], DL.GOBOS.indexOf('ripples'), '"world" is the world\'s');
  assert.equal(gob(run(DL.create(), 2, { gobo: 1, world: 'nowhere', shape: 'nonsense' }).at(-1))[0], 0, 'nonsense: stripes');
});

test('shadow patterns: another pattern fades out first, then the new one comes – never two, never a cut', () => {
  const l = DL.create(); run(l, 3, { gobo: 1, shape: 'stripes' });
  const seq = run(l, 3, { gobo: 1, shape: 'dots' }).map(gob);
  for (let i = 1; i < seq.length; i++) assert.ok(Math.abs(seq[i][1] - seq[i - 1][1]) < 0.08, 'no jump in its strength');
  const at = seq.findIndex(g => g[0] === DL.GOBOS.indexOf('dots'));
  assert.ok(at > 0 && seq[at - 1][1] < 0.02 && seq[at][1] < 0.02, 'the change happens while nothing shows');
  assert.ok(seq.at(-1)[1] > 0.95, 'then the new one is all there');
});

test('shadow patterns: on the beat they wander or turn a little and glide there; the drop changes their size', () => {
  const seq = beats(DL.create(), 12, 0.5, { gobo: 1, shape: 'stripes' }), g = seq.map(gob), g2 = seq.map(gob2);
  const angles = g.map(x => x[2]), offs = g2.map(x => x[0]);
  assert.ok(Math.max(...angles) - Math.min(...angles) > 0.25, 'it turns on the beat');
  assert.ok(Math.max(...angles) - Math.min(...angles) < 0.4, 'and turns back: it stays near where it was');
  assert.ok(offs.at(-1) - offs[0] > 2, `it wanders on (${offs[0]} → ${offs.at(-1)})`);
  for (let i = 1; i < seq.length; i++) {
    assert.ok(Math.abs(angles[i] - angles[i - 1]) < 0.08, `a turn glides (${angles[i - 1]} → ${angles[i]})`);
    assert.ok(Math.abs(offs[i] - offs[i - 1]) < 0.06, 'a step glides');
  }
  // the brightness of the whole never pulses with the beat: the strength stays where the slider is
  const kept = g.slice(120).map(x => x[1]);
  assert.ok(Math.min(...kept) > 0.99 && Math.max(...kept) <= 1, `${Math.min(...kept)} … ${Math.max(...kept)}`);
  // the drop: bigger, and at the next drop back
  const l = DL.create(); run(l, 2, { gobo: 1 });
  const before = gob(run(l, 0.1, { gobo: 1 }).at(-1))[3], big = gob(run(l, 3, { gobo: 1, drop: 1 }).at(-1))[3];
  run(l, 1, { gobo: 1, drop: 0 }); const back = gob(run(l, 3, { gobo: 1, drop: 1 }).at(-1))[3];
  assert.ok(before === 1 && Math.abs(big - DL.GOBO_SIZES[1]) < 0.01 && Math.abs(back - 1) < 0.01, `${before} → ${big} → ${back}`);
});

test('shadow patterns: steps keep to the beat – every second when slow, never faster than about two a second', () => {
  // dots wander a quarter cell down at every second step (the others turn), and nothing else moves them down
  const steps = (every, tempo) => 2 * beats(DL.create(), 20, every, { gobo: 1, shape: 'dots', tempo }).map(gob2).at(-1)[1] / DL.GOBO_MOVES.dots[1][1];
  const mid = steps(0.5, 1), slow = steps(0.5, 0.5), quick = steps(0.25, 1);
  assert.ok(mid >= 36 && mid <= 41, `one step a beat at 120 bpm (${mid} in 40 beats)`);
  assert.ok(slow >= 17 && slow <= 21, `slow: every second beat (${slow})`);
  assert.ok(quick >= 36 && quick <= 41, `at 240 bpm every second beat: never more than about two a second (${quick} in 80 beats)`);
});

test('shadow patterns without music: they drift on calmly and step in a calm time of their own, faster with the tempo', () => {
  const travel = t => { const s = run(DL.create(), 20, { gobo: 1, shape: 'canopy', tempo: t }).map(gob2); return s.at(-1)[0] - s[0][0]; };
  const [slow, mid, fast] = [0.5, 1, 2].map(travel);
  assert.ok(mid > 1 && mid < 3, `20 s calm: ${mid} cells`);
  assert.ok(slow < mid && fast > mid * 1.5, `the tempo acts: ${slow} < ${mid} < ${fast}`);
});

test('shadow patterns: an output window takes them, and a window not told has none', () => {
  const x = run(DL.create(), 3, { gobo: 0.6, shape: 'ripples' }).at(-1), m = DL.unpack(JSON.parse(JSON.stringify(x)));
  assert.deepEqual(m.gobo, x.gobo); assert.deepEqual(m.gobo2, x.gobo2);
  const old = { ...JSON.parse(JSON.stringify(x)) }; delete old.gobo; delete old.gobo2;
  assert.equal(DL.unpack(old).gobo[1], 0, 'an older stage: no pattern');
  assert.equal(DL.unpack({ ...x, gobo: [1, 2] }), null, 'a broken one: no light at all');
});
