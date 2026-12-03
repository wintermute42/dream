// #284: glowing poi in the dream – their paths and their colours (static/poi.js), read from what the Fire/LED detection
// finds (static/motion.js lightSpots) and from the feature stream (static/dance.js), with a StickS3 on the poi arm.
// Simulated poi sessions only (tests/js/poi-sim.mjs: invented movement, no camera, no person); recordings of a real
// performer stay private: DREAM_POI_SESSIONS=<a private folder> plays the lab's sessions kept there through the same
// reading (skipped when unset).
// Run: node --test tests/js/poi.test.mjs   (the CI runs it too)
import test from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { readdirSync, readFileSync } from 'node:fs';
import { resolve, join } from 'node:path';
import { session, play } from './poi-sim.mjs';

const require = createRequire(import.meta.url);
const D = require('../../static/dance.js'), Poi = require('../../static/poi.js'), M = require('../../static/motion.js');
const R = require('../../static/dancerec.js'), Map_ = require('../../static/dancemap.js');

const run = o => play(D, Poi, session(o));
const events = (recs, name) => recs.flatMap(r => r.events.filter(e => e === 'poi.' + name || e.startsWith('poi.' + name + ':')).map(e => ({ t: r.t, e })));
const after = (recs, t0, t1 = 1e9) => recs.filter(r => r.t >= t0 && r.t < t1);
const swirl = r => r.v['poi.swirl'];

test('circling poi: the swirl turns their way, as fast as they turn – and no accent while they keep doing it', () => {
  for (const dir of [1, -1]) for (const f of [1, 1.5]) {
    const recs = run({ dir, f, seconds: 8 }), late = after(recs, 3);
    const mean = late.reduce((a, r) => a + swirl(r), 0) / late.length;
    assert.ok(Math.sign(mean) === dir, `dir ${dir}: the swirl turns the poi's way (${mean})`);
    assert.ok(Math.abs(Math.abs(mean) - f / 2) < 0.15, `${f} turns a second: about ${f / 2} (${mean.toFixed(2)})`);
    assert.ok(late.every(r => Math.sign(swirl(r)) === dir && r.c['poi.swirl'] > 0.5 && r.src['poi.swirl'] === 'light'));
    assert.equal(events(recs, 'flip').length, 0, 'steady circles are no change');
    assert.equal(events(recs, 'change').length, 0, 'one colour is no change');
  }
});

test('a change of direction is one accent, at the change – a change of plane too', () => {
  for (const seed of [1, 2, 3]) {
    const turn = run({ pattern: 'reverse', t0: 4, seed, seconds: 8 }), flips = events(turn, 'flip');
    assert.equal(flips.length, 1, `seed ${seed}: one accent (${JSON.stringify(flips)})`);
    assert.equal(flips[0].e, 'poi.flip:direction');
    assert.ok(flips[0].t > 4 && flips[0].t < 4.8, `soon after the change (${flips[0].t})`);
    const at = turn.find(r => r.t >= flips[0].t);
    // a soft accent (#284 after the acceptance: calmer): it swells over a few frames to about two thirds, never jumps,
    // and ebbs away over a second or two
    const accent = after(turn, flips[0].t - 0.1, flips[0].t + 3), peak = Math.max(...accent.map(r => r.v['poi.flip']));
    assert.ok(at.v['poi.flip'] < 0.35, `it swells, it does not jump (${at.v['poi.flip']})`);
    assert.ok(peak > 0.55 && peak < 0.8, `peak about two thirds (${peak.toFixed(2)})`);
    accent.slice(1).forEach((r, i) => assert.ok(Math.abs(r.v['poi.flip'] - accent[i].v['poi.flip']) <= 0.3, `${r.t}: no jump from one frame to the next`));
    assert.ok(after(turn, flips[0].t + 0.6, flips[0].t + 0.7)[0].v['poi.flip'] > 0.25, 'it ebbs away slowly');
    assert.ok(after(turn, flips[0].t + 2.5, flips[0].t + 2.6)[0].v['poi.flip'] < 0.05, 'and is gone after a couple of seconds');
    assert.ok(after(turn, 6).every(r => swirl(r) < -0.5), 'the swirl turns the new way');
    const plane = run({ pattern: 'plane', t0: 4, seed, seconds: 8 }), pf = events(plane, 'flip');
    assert.equal(pf.length, 1, `seed ${seed}: the circle turned edge-on is one accent (${JSON.stringify(pf)})`);
    assert.equal(pf[0].e, 'poi.flip:plane'); assert.ok(pf[0].t > 4 && pf[0].t < 5.4, `at the change (${pf[0].t})`);
  }
});

test('the swirl the effects get glides: never more than a small step from one frame to the next, even when the poi turn round', () => {
  for (const o of [{ pattern: 'reverse', t0: 4, seconds: 8 }, { pattern: 'flower', seconds: 8 }, { seconds: 8, drop: [[3, 4]] }, { seconds: 8, jitter: 0.01 }]) {
    const recs = run(o), steps = recs.slice(1).map((r, i) => Math.abs(swirl(r) - swirl(recs[i])));
    assert.ok(Math.max(...steps) <= 1.2 / 30 + 1e-3, `${JSON.stringify(o)}: at most 1.2 a second (${(Math.max(...steps) * 30).toFixed(2)})`);
  }
  // a turn of the poi that only lasts a moment (a wobble of the tracking) hardly moves it
  const calm = run({ seconds: 6, jitter: 0.01 }), late = after(calm, 3).map(swirl);
  assert.ok(Math.max(...late) - Math.min(...late) < 0.2, `a steady spin with a jittery tracking stays steady (${Math.min(...late).toFixed(2)} … ${Math.max(...late).toFixed(2)})`);
});

test('accents never stack: turning round and straight back is one soft accent, two turns further apart two', () => {
  const once = run({ pattern: 'reverse', t0: 4, seconds: 9 }), peakOf = recs => Math.max(...recs.map(r => r.v['poi.flip']));
  const quick = run({ pattern: 'twice', t0: 4, gap: 1.2, seconds: 9 });
  assert.equal(events(quick, 'flip').length, 1, `back again at once: one accent (${JSON.stringify(events(quick, 'flip'))})`);
  assert.ok(peakOf(quick) <= peakOf(once) + 0.02, `no brighter than one accent (${peakOf(quick).toFixed(2)})`);
  const apart = run({ pattern: 'twice', t0: 3, gap: 2.5, seconds: 9 }), two = events(apart, 'flip');
  assert.equal(two.length, 2, `two changes further apart: two accents (${JSON.stringify(two)})`);
  assert.ok(peakOf(apart) <= peakOf(once) + 0.02, `the second does not stack on the first (${peakOf(apart).toFixed(2)})`);
});

test('flowers and figures of eight are no stream of accents', () => {
  for (const pattern of ['flower', 'weave']) for (const seed of [1, 2]) {
    const recs = run({ pattern, seed, seconds: 12 }), n = events(recs, 'flip').length;
    assert.ok(n <= 4, `${pattern}, seed ${seed}: at most one accent in three seconds (${n} in 12 s)`);
    const gaps = events(recs, 'flip').slice(1).map((e, i, a) => e.t - events(recs, 'flip')[i].t);
    assert.ok(gaps.every(g => g >= 1.5 - 1e-6), `${pattern}, seed ${seed}: one and a half seconds between two accents at least (${gaps})`);
  }
  const flower = after(run({ pattern: 'flower', seconds: 10 }), 3);
  assert.ok(flower.filter(r => Math.abs(swirl(r)) > 0.15).length > 0.6 * flower.length, 'a flower turns: the swirl knows it');
});

test('a short dropout keeps the swirl a moment, a long one lets it go – no accent either way', () => {
  const recs = run({ seconds: 9, drop: [[3, 5]] }), before = swirl(after(recs, 2.9)[0]);
  assert.ok(after(recs, 3, 4.1).every(r => swirl(r) >= 0.8 * before), 'kept for about a second (behind the body)');
  assert.ok(swirl(after(recs, 5.2)[0]) < 0.35 * before, 'then it fades');
  assert.ok(after(recs, 6.5).every(r => swirl(r) > 0.5), 'and comes back with the poi');
  assert.equal(events(recs, 'flip').length, 0);
});

test('the wristband on the poi arm keeps the swirl going while the camera loses the poi – either way the band lies', () => {
  for (const stickSign of [1, -1]) {
    const recs = run({ seconds: 9, drop: [[3, 5.5]], stick: 'arm', stickSign }), before = swirl(after(recs, 2.9)[0]);
    const gone = after(recs, 3.1, 5.5);
    assert.ok(gone.every(r => swirl(r) >= 0.85 * before && swirl(r) <= 1), `band ${stickSign}: the swirl stays (${before.toFixed(2)} → ${Math.min(...gone.map(swirl)).toFixed(2)})`);
    assert.ok(gone.every(r => r.src['poi.swirl'] === 'sensor' && r.c['poi.swirl'] > 0.5), 'read from the band');
    assert.ok(after(recs, 5.5, 7).every(r => swirl(r) >= 0.7 * before), 'no dip when the poi come back');
    assert.equal(events(recs, 'flip').length, 0);
  }
  // the poi turn round behind the body: the band tells the new way at once, one accent
  const turn = run({ pattern: 'reverse', t0: 4.5, seconds: 9, drop: [[3.5, 5.5]], stick: 'arm' });
  assert.ok(after(turn, 5.2, 5.5).every(r => swirl(r) < 0) && after(turn, 5.6, 6).every(r => swirl(r) < -0.4), 'the new way, gliding over to it while the camera still sees nothing');
  assert.equal(events(turn, 'flip').length, 1);
});

test('a resting wristband weakens nothing, a turning one only sharpens', () => {
  const none = run({ seconds: 8, drop: [[4, 4.6]] }), rest = run({ seconds: 8, drop: [[4, 4.6]], stick: 'rest' });
  none.forEach((r, i) => assert.equal(swirl(rest[i]), swirl(r), `frame ${i}: the same as without a band`));
  // at the start the camera's path needs a moment to tell the turning – the band knows at once
  const arm = run({ seconds: 4, stick: 'arm' });
  const reach = recs => recs.find(r => swirl(r) > 0.5).t;
  assert.ok(reach(arm) < reach(none) - 0.1, `the band is quicker (${reach(arm)} s against ${reach(none)} s)`);
  arm.forEach((r, i) => { if (Math.abs(swirl(none[i])) > 0.15) assert.ok(Math.abs(swirl(r)) >= Math.abs(swirl(none[i])) - 1e-9, `frame ${i}: never less than the camera's`); });
});

test('the colour mix: the poi as the eye adds their light, gently – a clear change is one accent, a quick rainbow none', () => {
  const red = after(run({ colours: 'red', seconds: 3 }), 1)[0];
  assert.ok(red.poi.rgb[0] > 0.95 && red.poi.rgb[1] < 0.5 && red.poi.rgb[2] < 0.5 && red.v['poi.colour'] > 0.5, JSON.stringify(red.poi.rgb));
  assert.equal(Poi.colourName(red.poi.rgb), 'red');
  const pair = after(run({ colours: 'pair', seconds: 3 }), 1)[0];
  assert.ok(pair.poi.rgb[0] > 0.8 && pair.poi.rgb[2] > 0.8 && pair.poi.rgb[1] < 0.7, `red and blue make a purple (${pair.poi.rgb})`);
  assert.deepEqual(pair.poi.colours.map(Poi.colourName).sort(), ['blue', 'red'], 'and each poi keeps its own');
  const white = after(run({ colours: 'white', seconds: 3 }), 1)[0];
  assert.ok(white.v['poi.colour'] < 0.05 && Poi.colourName(white.poi.rgb) === 'white', 'white poi: no colour to take on');
  const change = run({ colours: 'change', t0: 4, seconds: 8 }), ch = events(change, 'change');
  assert.equal(ch.length, 1); assert.ok(ch[0].t > 4 && ch[0].t < 4.4, `at the change (${ch[0].t})`);
  assert.equal(after(change, ch[0].t)[0].poi.last.kind, 'colour');
  assert.equal(Poi.colourName(after(change, 3.9)[0].poi.rgb), 'red', 'gently: not there before');
  assert.equal(Poi.colourName(after(change, 5.2)[0].poi.rgb), 'green', 'but soon after a clear change');
  const steps = change.slice(1).map((r, i) => Math.hypot(...r.poi.rgb.map((c, k) => c - change[i].poi.rgb[k])));
  assert.ok(Math.max(...steps) < 0.25, `it glides, never jumps (${Math.max(...steps).toFixed(3)} a frame)`);
  const rainbow = run({ colours: 'rainbow', seconds: 8 });
  assert.equal(events(rainbow, 'change').length, 0, 'a pattern running through the colours is no change');
  assert.ok(after(rainbow, 4).every(r => r.v['poi.colour'] < 0.35), 'its colours add up to light');
});

test('the colour stays through a dropout and goes when the poi are gone for good', () => {
  const recs = run({ colours: 'red', seconds: 8, drop: [[3, 8]] });
  assert.ok(after(recs, 3, 4.4).every(r => r.poi.known === 1 && r.v['poi.colour'] > 0.5), 'kept while the poi are behind the body');
  assert.ok(after(recs, 6.1).every(r => r.poi.known === 0 && r.v['poi.colour'] === 0 && r.c['poi.colour'] === 0), 'gone after three seconds');
  assert.equal(events(run({ colours: 'change', t0: 4, seconds: 8, drop: [[3.5, 4.5]] }), 'change').length, 1, 'a change behind the body: one accent when they are back');
});

test('the strips of the light painting: a few short pieces per poi and frame, each going on where the last one ended', () => {
  const recs = run({ colours: 'pair', seconds: 4, drop: [[2, 2.5]] });
  for (const r of recs) for (const s of r.poi.strips) {
    assert.equal(s.length, 8); assert.ok(s.every(Number.isFinite));
    assert.ok(s.slice(4, 7).every(c => c >= 0 && c <= 1) && Math.max(...s.slice(4, 7)) === 1, 'the poi’s colour at full brightness');
  }
  const seen = recs.filter(r => r.t < 2 || r.t >= 2.5);
  assert.ok(seen.every(r => r.poi.strips.length === 2 || r.poi.strips.length === 6), 'two poi: a dot each where they appear, then three pieces of their path each');
  assert.ok(after(recs, 2, 2.5).every(r => !r.poi.strips.length), 'nothing seen, nothing painted');
  for (let i = 1; i < recs.length; i++) {
    if (recs[i].t < 0.1 || (recs[i].t >= 2 && recs[i].t < 2.6)) continue;
    for (const s of recs[i].poi.strips) {
      const ends = [...recs[i - 1].poi.strips, ...recs[i].poi.strips].map(q => Math.hypot(q[2] - s[0], q[3] - s[1]));
      assert.ok(Math.min(...ends) < 1e-3, `frame ${i}: the strip starts where one ended`);
    }
  }
  const back = after(recs, 2.5)[0].poi.strips;
  assert.ok(back.every(s => Math.hypot(s[2] - s[0], s[3] - s[1]) < 0.02), 'after a gap no line across the picture to where it was');
  assert.ok(Poi.vivid([1, 0.36, 0.38])[1] < 0.2 && Poi.vivid([1, 1, 1]).every(c => c === 1), 'the dream takes on a livelier colour, white stays white');
});

test('the light painting follows a smooth path: the tracking’s jitter is taken out, a stray spot draws no line across', () => {
  // steady circles seen by a jittery tracking: the painted path wavers less about the poi's true circle than the spots
  // the camera saw, and hardly cuts it short (the circle is the same, a frame behind)
  const sd = a => { const m = a.reduce((x, y) => x + y, 0) / a.length; return [m, Math.sqrt(a.reduce((x, y) => x + (y - m) ** 2, 0) / a.length)]; };
  for (const jitter of [0.004, 0.008]) {
    const frames = session({ seconds: 4, jitter, seed: 3 }), poi = Poi.create(), dance = D.create(), raw = [], drawn = [];
    const off = (x, y) => { const d = [-1, 1].map(side => Math.hypot((x - 0.5) * 16 / 9 - side * 0.3, y - 0.5) - 0.16); return Math.abs(d[0]) < Math.abs(d[1]) ? d[0] : d[1]; };
    let breaks = 0;
    for (const fr of frames) {
      const r = poi.step(dance.step(fr.input), fr.lights);
      if (fr.t < 1) continue;
      for (const l of fr.lights) raw.push(off(l.x, l.y));
      for (const q of r.poi.strips) { drawn.push(off(q[2], q[3])); if (Math.hypot(q[2] - q[0], q[3] - q[1]) < 1e-4) breaks++; }
    }
    const [, rs] = sd(raw), [dm, ds] = sd(drawn);
    assert.ok(ds < 0.8 * rs, `jitter ${jitter}: steadier than the spots (${ds.toFixed(4)} against ${rs.toFixed(4)})`);
    assert.ok(Math.abs(dm) < 0.004, `the circle stays as large (${dm.toFixed(4)} picture heights off)`);
    assert.equal(breaks, 0, 'one unbroken stroke per poi');
  }
  // a spot followed for a while that suddenly lies far off its path (a reflection, a swap) starts a stroke of its own
  const one = Poi.create(), at = (t, x, y) => one.step({ t, v: {}, c: {}, src: {} }, [{ x, y, a: 0.01, rgb: [0, 0, 255], len: 0, ang: 0 }]).poi.strips;
  for (let i = 0; i < 10; i++) at(i / 30, 0.3 + 0.01 * i, 0.5);
  const jump = at(10 / 30, 0.3 + 0.1 + 0.08, 0.6);
  assert.ok(jump.length === 1 && Math.hypot(jump[0][2] - jump[0][0], jump[0][3] - jump[0][1]) < 1e-3, `no line across to it (${jump})`);
});

// ---------- the detection: a light's colour from its own bright pixels (motion.js) ----------
// a painted camera picture: a dark room (or a lit one), glowing discs with a white core
function picture(w, h, discs, room = 8) {
  const d = new Uint8ClampedArray(w * h * 4).fill(room);
  for (let i = 3; i < d.length; i += 4) d[i] = 255;
  for (const { x, y, r, rgb } of discs) for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
    const q = Math.hypot(i - x, j - y); if (q > r) continue;
    const core = q < r * 0.35, k = (j * w + i) * 4;
    for (let c = 0; c < 3; c++) d[k + c] = core ? 255 : rgb[c];
  }
  const g = new Float32Array(w * h);
  for (let i = 0; i < g.length; i++) g[i] = d[i * 4] * 0.3 + d[i * 4 + 1] * 0.59 + d[i * 4 + 2] * 0.11;
  return { d, g };
}
test('the light detection sees a deep blue or red LED in the dark, with its colour – and in a lit room what it saw before', () => {
  const W = 160, H = 90, discs = [{ x: 40, y: 40, r: 6, rgb: [20, 40, 255] }, { x: 110, y: 50, r: 5, rgb: [255, 10, 20] }];
  const { d, g } = picture(W, H, discs);
  const old = M.lightSpots(d, g, W, H, { dark: false }), now = M.lightSpots(d, g, W, H, { dark: true });
  assert.ok(now.length === 2, `both LEDs (${now.length})`);
  assert.ok(now.reduce((a, b) => a + b[2], 0) > 2 * old.reduce((a, b) => a + b[2], 0), 'their coloured light counts, not only the clipped core');
  const blue = now.find(b => b[0] < 0.5), red = now.find(b => b[0] > 0.5);
  assert.equal(Poi.colourName(Poi.light(blue[3].rgb).c), 'blue'); assert.equal(Poi.colourName(Poi.light(red[3].rgb).c), 'red');
  assert.ok(Math.abs(blue[0] - 40.5 / W) < 0.01 && Math.abs(blue[1] - 40.5 / H) < 0.02 && blue[3].r > 0.02, 'where it is, and how large');
  // a lit room: unchanged – a deep blue patch on a lit wall is no light
  const lit = picture(W, H, [{ x: 40, y: 40, r: 6, rgb: [20, 40, 255] }], 90);
  assert.deepEqual(M.lightSpots(lit.d, lit.g, W, H, { dark: false }).map(b => b.slice(0, 3)), M.lightSpots(lit.d, lit.g, W, H).map(b => b.slice(0, 3)));
  // the projection taken away (#93) stays away: a colour of Dream's own picture does not come back as a light
  const proj = picture(W, H, [{ x: 80, y: 45, r: 12, rgb: [20, 40, 255] }]), took = proj.g.map(() => 0);
  assert.equal(M.lightSpots(proj.d, took, W, H, { dark: true, g0: proj.g }).length, 0);
  // a streak: a fast poi smears into a line – its length and direction
  const streak = picture(W, H, Array.from({ length: 14 }, (_, i) => ({ x: 50 + i * 3, y: 45, r: 3, rgb: [30, 255, 60] })));
  const s = M.lightSpots(streak.d, streak.g, W, H, { dark: true })[0][3];
  assert.ok(s.len > 0.2 && Math.abs(s.ang) < 0.1, JSON.stringify(s));
});

// ---------- sessions: the lab keeps the spots, a session plays the poi back ----------
function recordOf(frames) {
  const dance = D.create(), rec = R.recorder(D.SOURCES, [], 16 / 9);
  for (const f of frames) { const r = dance.step(f.input); rec.add(f.t, t => R.pack(t, D.SOURCES, r, { ...f.input, lights: f.lights }, null, {}, [])); }
  return rec.stop();
}
// a session of the lab or a test file made of one (the lab's ⬇): both keep what the detector was fed, frame by frame
function replay(s) {
  const dance = D.create(), poi = Poi.create();
  return s.frames.map(f => { const i = R.input({ ...f, p: { b: null, ...f.p } }); return poi.step(dance.step(i), i.lights); });
}
test('a session of the lab keeps the spots with their colour – played back, the poi do the same again', () => {
  const frames = session({ pattern: 'reverse', colours: 'change', t0: 4, seconds: 8 }), s = JSON.parse(JSON.stringify(recordOf(frames)));
  assert.ok(R.good(s));
  assert.ok(s.frames.every(f => Array.isArray(f.i.lt) && f.i.lt.length === 2 && f.i.lt.every(l => l.length === 8 && l.every(Number.isFinite))), 'numbers only, never a picture');
  const live = play(D, Poi, frames), back = replay(s);
  assert.deepEqual(events(back, 'flip').map(e => e.e), events(live, 'flip').map(e => e.e));
  assert.deepEqual(events(back, 'change').map(e => e.e), events(live, 'change').map(e => e.e));
  assert.ok(back.every((r, i) => Math.abs(swirl(r) - swirl(live[i])) < 0.05), 'the same swirl');
  assert.equal(R.lightsPack(null), null); assert.ok(!('lt' in R.pack(0, [], { v: {}, c: {} }, { hands: { l: null, r: null } }, null, {}, []).i), 'no spots: nothing kept');
  assert.equal(R.input(R.pack(0, [], { v: {}, c: {} }, { hands: { l: null, r: null } }, null, {}, [])).lights, null);
});

test('the poi’s rows reach their targets through the table, calmly – and rest while no poi are seen', () => {
  // flowtrack's rows as dance.py POI_ROWS has them (tests/test_dance.py pins the same numbers)
  const rows = [
    { id: 'poiswirl', on: true, src: 'poi.swirl', dst: 'fx.spin', curve: 'lin', in: [-1, 1], out: [-0.5, 0.5], smooth: 0.5 },
    { id: 'poiflip', on: true, src: 'poi.flip', dst: 'stage.flash', curve: 'lin', in: [0.2, 1], out: [0, 0.3], smooth: 0.2 },
    { id: 'poitint', on: true, src: 'poi.colour', dst: 'stage.tint', curve: 'lin', in: [0.1, 0.7], out: [0, 0.35], smooth: 0.5 },
    { id: 'poichange', on: true, src: 'poi.change', dst: 'fx.pulse', curve: 'lin', in: [0.2, 1], out: [0, 0.4], smooth: 0.2 },
  ];
  const known = Map_.targets([]);
  for (const r of rows) assert.equal(known[r.dst], 'instant', r.dst);
  assert.equal(known['touch.lightpaint'], 'instant');
  const m = Map_.create(), recs = run({ pattern: 'reverse', t0: 4, seconds: 8 });
  const flash = [], spin = [];
  for (const r of recs) { const o = m.apply(rows, r, 1 / 30); flash.push(o['stage.flash'] || 0); spin.push(o['fx.spin'] || 0); }
  const top = Math.max(...flash), most = list => Math.max(...list.slice(1).map((v, i) => Math.abs(v - list[i])));
  assert.ok(top > 0.1 && top < 0.25, `the change of direction flashes, softly (${top.toFixed(3)})`);
  assert.ok(most(flash) < 0.05, `the flash swells and ebbs, it never jumps (${most(flash).toFixed(3)} a frame)`);
  assert.ok(flash.filter(v => v > 0.5 * top).length >= 10, 'and lasts long enough to be seen as a soft glow, not a flicker');
  assert.ok(spin[90] > 0.25 && spin[spin.length - 1] < -0.25, 'the effects turn the poi’s way');
  assert.ok(Math.max(...spin.map(Math.abs)) <= 0.5 + 1e-9 && most(spin) < 0.02, `calmly: at most half the effects' turning, small steps (${most(spin).toFixed(3)} a frame)`);
  const none = m.apply(rows, { t: 0, v: {}, c: {}, src: {} }, 5);
  assert.ok(!Object.values(none).some(v => Math.abs(v) > 1e-3), 'nothing seen, nothing moves');
});

// Recordings of a real performer never go into this repository. DREAM_POI_SESSIONS=/a/private/folder plays every
// session of the lab kept there – a test file the lab's ⬇ wrote (dream-dance-test) or a session (dream-dance), with
// the spots of the light detection – through the same reading: what the poi did, and that it stays within its ranges.
const OWN = process.env.DREAM_POI_SESSIONS;
test('the sessions of a private folder (DREAM_POI_SESSIONS) read as poi', { skip: OWN ? false : 'DREAM_POI_SESSIONS is not set' }, () => {
  const dir = resolve(OWN), names = readdirSync(dir).filter(n => n.endsWith('.json')).sort();
  let n = 0;
  for (const name of names) {
    const s = JSON.parse(readFileSync(join(dir, name), 'utf8'));
    if (!['dream-dance', 'dream-dance-test'].includes(s.format) || !Array.isArray(s.frames) || !s.frames.some(f => f.i && f.i.lt)) continue;
    const recs = replay(s);
    for (const r of recs) for (const k of Poi.SOURCES) assert.ok(Number.isFinite(r.v[k]) && Math.abs(r.v[k]) <= 1, `${name} ${r.t}: ${k} ${r.v[k]}`);
    const flips = events(recs, 'flip').length, changes = events(recs, 'change').length, secs = s.seconds || 1;
    assert.ok(flips / secs <= 1.3, `${name}: at most one accent and a bit a second (${flips} in ${secs} s)`);
    console.log(`  ${name}: ${secs.toFixed(0)} s, turning ${(recs.reduce((a, r) => a + Math.abs(swirl(r)), 0) / recs.length * 2).toFixed(2)} turns/s on average, ${flips} changes of direction or plane, ${changes} of colour`);
    n++;
  }
  console.log(`  ${n} private poi sessions`);
});

test('with the poi read, the wristband turns the effects only the poi’s way – its own row rests, however it lies on the arm', () => {
  // flowtrack's two rows to the turning of the effects (dance.py BAND_ROWS "armspin", POI_ROWS "poiswirl")
  const rows = [{ id: 'armspin', on: true, src: 'spin', dst: 'fx.spin', curve: 'lin', in: [-1, 1], out: [-0.8, 0.8], smooth: 0.25 },
    { id: 'poiswirl', on: true, src: 'poi.swirl', dst: 'fx.spin', curve: 'lin', in: [-1, 1], out: [-0.5, 0.5], smooth: 0.5 }];
  for (const stickSign of [1, -1]) {
    const m = Map_.create(), recs = run({ seconds: 8, stick: 'arm', stickSign, drop: [[5, 6]] });
    const spin = recs.map(r => m.apply(rows, r, 1 / 30)['fx.spin'] || 0).slice(60);
    assert.ok(spin.every(v => v > 0.2), `band ${stickSign}: the effects turn the poi's way (lowest ${Math.min(...spin).toFixed(2)})`);
    assert.ok(recs.every(r => !(r.c.spin > 0)), 'the band’s own rotation is not read beside the swirl');
  }
});

test('a smeared spot: seen anew it is painted as its streak; followed, its path runs on the way it moved, never back', () => {
  const spot = x => [{ x, y: 0.5, a: 0.01, rgb: [255, 0, 0], len: 0.04, ang: 0 }];
  const poi = Poi.create(), [first] = poi.step({ t: 0, v: {}, c: {}, src: {} }, spot(0.3)).poi.strips;
  assert.ok(Math.abs(first[2] - first[0] - 0.04) < 1e-3, `its streak (${first})`);
  let end = -1;
  for (const [t, x] of [[1 / 30, 0.34], [2 / 30, 0.38], [3 / 30, 0.42]]) {
    const pieces = poi.step({ t, v: {}, c: {}, src: {} }, spot(x)).poi.strips;
    assert.ok(pieces.every(q => q[2] >= q[0] - 1e-9) && pieces[pieces.length - 1][2] >= end, `on to the right (${pieces.map(q => q.slice(0, 4))})`);
    end = pieces[pieces.length - 1][2];
  }
  const back = Poi.create(); back.step({ t: 0, v: {}, c: {}, src: {} }, spot(0.5));
  const pieces = back.step({ t: 1 / 30, v: {}, c: {}, src: {} }, spot(0.46)).poi.strips;
  assert.ok(pieces.every(q => q[2] <= q[0] + 1e-9), `moving left, it runs left (${pieces.map(q => q.slice(0, 4))})`);
});
