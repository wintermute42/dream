// #243: the dance lab's sessions (static/dancerec.js) – recording, playing back, the last seconds for a feedback,
// the test file. No browser, no camera: a simulated dancer (dance-sim.mjs) is recorded.
// Run: node --test tests/js/dancerec.test.mjs   (the CI runs it too)
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join, resolve, sep } from 'node:path';
import { pathToFileURL } from 'node:url';
import { test } from 'node:test';
import { frames, hand as paintedHand, wristband } from './dance-sim.mjs';

const require = createRequire(import.meta.url);
const D = require('../../static/dance.js'), M = require('../../static/dancemap.js'), R = require('../../static/dancerec.js'), L = require('../../static/dancelab.js');
const KEYS = D.SOURCES, MAP = [{ id: 't', on: true, src: 'g.throw', dst: 'fx.feedback', curve: 'lin', in: [0, 1], out: [0, 1], smooth: 0.1, origin: 'fixed' },
  { id: 'e', on: true, src: 'energy', dst: 'fx.trails', curve: 'soft', in: [0.1, 0.8], out: [0, 0.7], smooth: 0.2, origin: 'fixed' }];
// 33 pose points around the simulated body, so the stick figure has something to draw
const landmarks = f => Array.from({ length: 33 }, (_, i) => ({ x: f.body.x + (i === 15 ? f.hands.l.x - f.body.x : i === 16 ? f.hands.r.x - f.body.x : 0.01 * (i % 5)),
  y: f.body.y + (i === 15 ? f.hands.l.y - f.body.y : i === 16 ? f.hands.r.y - f.body.y : 0.02 * (i % 7)), visibility: 0.9 }));
// a hand of 21 points at a place in the picture, opening and closing – in picture heights, as the detection hands them over
const hand = (cx, cy, open) => paintedHand({ curl: 1 - open, at: [cx, cy] }).map(([x, y]) => [x * 16 / 9, y]);
// records what a detector makes of a list of simulated frames; marks: [[second, mark]]
function record(list, marks = [], withHands = false) {
  const d = D.create(), m = M.create(), rec = R.recorder(KEYS, MAP, 16 / 9), rng = R.ring(30), live = [];
  for (const f of list) {
    const inp = { ...f, aspect: 16 / 9, fingers: withHands ? { l: null, r: { pts: hand(f.hands.r.x, f.hands.r.y, 0.5 + 0.5 * Math.sin(f.t * 3)), c: 0.9 } } : undefined };
    const out = d.step(inp), tg = m.apply(MAP, out, 1 / 30), make = t => R.pack(t, KEYS, out, inp, landmarks(f), tg);
    rec.add(f.t, make); rng.push(make(f.t)); live.push({ out, tg });
    for (const [t, mark] of marks) if (Math.abs(f.t - t) < 1e-6) rec.mark(f.t, mark, 'button', 4);
  }
  return { session: JSON.parse(JSON.stringify(rec.stop())), rng, live };
}

test('a recording is numbers only, in the format, and plays back the very features it was made from', () => {
  const list = frames('throw', { seconds: 6, bpm: 100 }), { session, live } = record(list, [], true);
  assert.ok(R.good(session)); assert.equal(session.kind, 'session'); assert.equal(session.frames.length, list.length);
  assert.ok(Math.abs(session.seconds - (list.length - 1) / 30) < 0.01); assert.deepEqual(session.keys, KEYS); assert.deepEqual(session.map, MAP);
  // nothing in it but numbers, names and structure – no picture could hide in a frame
  const walk = x => { if (Array.isArray(x)) x.forEach(walk); else if (x && typeof x === 'object') Object.values(x).forEach(walk);
    else assert.ok(x === null || typeof x === 'number' || (typeof x === 'string' && x.length < 40), `not a number or a name: ${String(x).slice(0, 60)}`); };
  walk(session.frames);
  assert.ok(JSON.stringify(session).length / session.frames.length < 2500, 'a frame stays small');
  // played back: the same values, the same gesture, the same targets
  session.frames.forEach((f, i) => {
    const back = R.unpack(f, session.keys), was = live[i].out;
    for (const k of KEYS) { assert.ok(Math.abs(back.v[k] - was.v[k]) < 1e-4, `${k} at frame ${i}`); assert.ok(Math.abs(back.c[k] - was.c[k]) < 1e-3, `${k} confidence at frame ${i}`); }
    assert.equal(back.gesture, was.gesture); assert.equal(back.bpm, was.bpm);
    for (const k of Object.keys(live[i].tg)) if (Math.abs(live[i].tg[k]) >= 0.005) assert.ok(Math.abs(f.o[k] - live[i].tg[k]) < 1e-3, k);
  });
  // … and through the mapping they do the same again, so a setting can be tried without dancing again
  const m = M.create(); let same = 0;
  session.frames.forEach((f, i) => { const tg = m.apply(MAP, R.unpack(f, session.keys), 1 / 30); if (Math.abs((tg['fx.feedback'] || 0) - (live[i].tg['fx.feedback'] || 0)) < 1e-3) same++; });
  assert.equal(same, session.frames.length);
  assert.ok(session.frames.some(f => f.g === 'throw'));
});

test('feeding a session’s inputs to a fresh detector gives the same features again', () => {
  for (const move of ['throw', 'accordion', 'circle', 'talk']) {
    const { session, live } = record(frames(move, { seconds: 6, bpm: 110, jitter: 0.002, seed: 5 }), [], true), d = D.create();
    let worst = 0, turn = 0, gestures = 0;
    session.frames.forEach((f, i) => {
      const again = d.step(R.input(f));
      for (const k of KEYS) if (k !== 'phase' && k !== 'turn') worst = Math.max(worst, Math.abs(again.v[k] - live[i].out.v[k]));
      worst = Math.max(worst, Math.abs(((again.v.phase - live[i].out.v.phase + 1.5) % 1) - 0.5));     // a phase goes round
      turn = Math.max(turn, Math.abs(again.v.turn - live[i].out.v.turn));
      if (again.gesture === live[i].out.gesture) gestures++;
    });
    // the inputs are kept to four decimals; turning is read from differences of positions and feels that most
    assert.ok(worst < 0.03, `${move}: largest difference ${worst.toFixed(4)}`);
    assert.ok(turn < 0.25, `${move}: turning differs by ${turn.toFixed(4)}`);
    assert.equal(gestures, session.frames.length, `${move}: gesture the same in ${gestures}/${session.frames.length} frames`);
  }
});

test('the points of the skeleton and of the hands are kept for the stick figure, in the picture’s 0…1', () => {
  const list = frames('wave', { seconds: 2 }), { session } = record(list, [], true), f = session.frames[30], src = list[30];
  const b = R.body(f); assert.equal(b.length, R.BODY.length);
  assert.ok(Math.abs(b[R.WRIST.l][0] - src.hands.l.x) < 1e-3 && Math.abs(b[R.WRIST.r][1] - src.hands.r.y) < 1e-3);
  assert.deepEqual(R.wrist(f, 'l'), b[R.WRIST.l]);
  const h = R.hand21(f, 'r'); assert.equal(h.length, 21); assert.equal(R.hand21(f, 'l'), null);
  assert.ok(h.every(p => p[0] > 0 && p[0] < 1 && p[1] > 0 && p[1] < 1)); assert.ok(Math.abs(h[0][0] - src.hands.r.x) < 1e-3);
  for (const [a, c] of [...R.BONES, ...R.HAND_BONES]) assert.ok(a >= 0 && c >= 0);
  assert.ok(R.BONES.every(([a, c]) => a < R.BODY.length && c < R.BODY.length) && R.HAND_BONES.every(([a, c]) => a < 21 && c < 21));
  // markers only (no skeleton): the hand is where the marker was seen
  const m = R.pack(0, KEYS, D.create().step({ t: 0, hands: { l: [{ x: 0.3, y: 0.4, c: 0.9, src: 'marker', len: 0.05 }], r: null }, body: null }),
    { hands: { l: [{ x: 0.3, y: 0.4, c: 0.9, src: 'marker', len: 0.05 }], r: null }, body: null }, null, {});
  assert.equal(R.body(m), null); assert.deepEqual(R.wrist(m, 'l'), [0.3, 0.4]); assert.equal(R.wrist(m, 'r'), null);
  assert.deepEqual(R.input(m).hands.l[0], { x: 0.3, y: 0.4, c: 0.9, src: 'marker', len: 0.05 });
  // a measurement that says when it was taken keeps its age: fed to a detector again it is the same repeat or new point
  const aged = R.pack(2, KEYS, D.create().step({ t: 2, hands: { l: null, r: null }, body: null }), { t: 2, hands: { l: [{ x: 0.3, y: 0.4, c: 0.9, src: 'pose', at: 1.95 }], r: null }, body: null }, null, {});
  assert.ok(Math.abs(R.input(aged).hands.l[0].at - 1.95) < 1e-3); assert.equal(aged.i.h.l[0].length, 6);
  // #237: the gyroscope of a phone that glows as a hand's marker is kept with the frame it came in – and only there
  const glowing = R.pack(3, KEYS, D.create().step({ t: 3, hands: { l: null, r: null }, body: null }), { t: 3, hands: { l: null, r: null }, body: null, arms: { l: null, r: { g: [0.1234, -2, 0.5], age: 0.02 } } }, null, {});
  assert.deepEqual(glowing.i.m, { l: null, r: [0.123, -2, 0.5] });
  assert.deepEqual(R.input(glowing).arms, { l: null, r: { g: [0.123, -2, 0.5], age: 0 } });
  assert.ok(!('m' in aged.i)); assert.equal(R.input(aged).arms, null);
});

test('a feedback keeps the last seconds: its window, the mark at its end, the mapping in use', () => {
  const { rng } = record(frames('accordion', { seconds: 9 }));
  for (const secs of [4, 2, 8]) {
    const m = R.moment(rng, 'good', 'button', secs, MAP, KEYS, 16 / 9);
    assert.ok(R.good(m)); assert.equal(m.kind, 'feedback');
    assert.ok(Math.abs(m.seconds - secs) < 0.05, `${secs} s asked, ${m.seconds} s kept`); assert.equal(m.frames[0].t, 0);
    assert.deepEqual(m.marks, [{ t: m.seconds, mark: 'good', by: 'button', secs }]); assert.deepEqual(m.map, MAP);
  }
  // the ring forgets what is older than it holds, and a moment asked for early is as long as there is
  const short = R.ring(3); for (const f of rng.last(30)) short.push(f);
  assert.ok(Math.abs(R.moment(short, 'bad', 'voice', 8, MAP, KEYS).seconds - 3) < 0.05);
  const fresh = R.ring(30); assert.deepEqual(R.moment(fresh, 'bad', 'voice', 4, MAP, KEYS).frames, []);
  // what was going on around the mark
  const [r] = R.review(R.moment(rng, 'bad', 'control', 4, MAP, KEYS));
  assert.equal(r.gesture, 'accordion'); assert.ok(r.share > 0.9 && r.sure > 0.8); assert.equal(r.mark, 'bad'); assert.equal(r.by, 'control');
  assert.equal(r.targets[0][0], 'fx.trails'); assert.ok(r.energy > 0.2);
});

test('a recording takes at most 30 frames a second, carries its marks and has an end', () => {
  const rec = R.recorder(KEYS, MAP, 16 / 9); let made = 0;
  for (let i = 0; i < 600; i++) rec.add(100 + i / 120, t => { made++; return { t }; });   // a 120 Hz camera, 5 s
  assert.ok(Math.abs(rec.frames - 150) <= 2, `${rec.frames} frames`); assert.equal(made, rec.frames, 'a dropped frame is never built');
  rec.mark(102, 'good', 'button', 4); rec.mark(104.5, 'bad', 'voice', 4);
  assert.deepEqual(rec.stop().marks, [{ t: 2, mark: 'good', by: 'button', secs: 4 }, { t: 4.5, mark: 'bad', by: 'voice', secs: 4 }]);
  const long = R.recorder(KEYS, MAP, 16 / 9); let ok = true;
  for (let t = 0; t <= R.MAX_SECONDS + 5 && ok; t += 0.5) ok = long.add(t, t2 => ({ t: t2 }));
  assert.equal(ok, false, 'it says when it is full'); assert.ok(long.seconds <= R.MAX_SECONDS);
});

test('playback: runs, pauses, slow motion, jumps, loops over a stretch, stops at the end', () => {
  const { session } = record(frames('throw', { seconds: 6 })), p = R.player(session);
  assert.equal(p.tick(0).t, 0);
  assert.ok(Math.abs(p.tick(1).t - 1) < 0.04); assert.ok(Math.abs(p.pos - 1) < 1e-9);
  p.play(false); assert.ok(Math.abs(p.tick(5).t - 1) < 0.04);                 // paused: time stands
  p.play(); p.setSpeed(0.25); p.tick(2); assert.ok(Math.abs(p.pos - 1.5) < 1e-9);   // slow motion
  p.seek(4.2); assert.ok(Math.abs(p.frame.t - 4.2) < 0.04); p.seek(99); assert.equal(p.pos, session.seconds); p.seek(-3); assert.equal(p.pos, 0);
  p.setSpeed(1); p.setLoop(2, 3); assert.equal(p.pos, 2);
  const seen = []; for (let i = 0; i < 90; i++) seen.push(p.tick(1 / 30).t);
  assert.ok(Math.min(...seen) >= 2 - 0.04 && Math.max(...seen) <= 3 + 0.04, 'stays inside the stretch'); assert.ok(seen.filter((t, i) => i && t < seen[i - 1]).length >= 2, 'comes round');
  p.setLoop(null); p.seek(5.5); p.tick(3); assert.equal(p.pos, session.seconds); assert.equal(p.playing, false);   // the end
  p.play(); assert.equal(p.pos, 0, 'playing again starts over');
  p.setLoop(3, 3.01); assert.equal(p.loop, null, 'a stretch of nothing is no stretch');
  assert.equal(R.player(R.session('session', [], [], MAP, KEYS)).tick(1), null);
});

test('the time line: stretches of recognised gestures, the list of feedback moments, poses for a multiple exposure', () => {
  const list = [...frames('throw', { seconds: 5 }), ...frames('stand', { seconds: 3, from: 5 }), ...frames('accordion', { seconds: 5, from: 8 })];
  const { session } = record(list, [[4, 'good'], [7, 'bad'], [12.5, 'good']]);
  const g = R.gestures(session);
  assert.deepEqual(g.map(x => x.name), ['throw', 'accordion']);
  assert.ok(g[0].t0 < 2.5 && g[0].t1 > 4.9 && g[0].t1 < 6.5 && g[1].t0 > 8.5 && g[1].t1 > 12.9, JSON.stringify(g));
  const rv = R.review(session);
  assert.deepEqual(rv.map(r => [r.t, r.mark, r.gesture]), [[4, 'good', 'throw'], [7, 'bad', 'throw'], [12.5, 'good', 'accordion']]);
  assert.ok(rv[0].share > 0.5 && rv[2].share > 0.8); assert.equal(rv[0].targets[0][0], 'fx.feedback');
  const idx = R.poses(session, 1, 3, 8);
  assert.equal(idx.length, 8); assert.ok(Math.abs(session.frames[idx[0]].t - 1) < 0.04 && Math.abs(session.frames[idx[7]].t - 3) < 0.04);
  assert.ok(idx.every((x, i) => !i || x > idx[i - 1])); assert.equal(R.poses(session, 2, 2, 5).length, 1);
});

test('a session becomes a test file: the detector’s input and what is expected of it – and a detector can be checked against it', () => {
  const list = [...frames('throw', { seconds: 5 }), ...frames('talk', { seconds: 5, from: 5 })];
  const { session } = record(list, [[4.5, 'good'], [7, 'bad'], [9.5, 'good']]), file = JSON.parse(JSON.stringify(R.testFile(session, 'throw then talk')));
  assert.equal(file.format, 'dream-dance-test'); assert.equal(file.frames.length, session.frames.length);
  assert.deepEqual(Object.keys(file.frames[0]).sort(), ['i', 'p', 't']); assert.ok(!('b' in file.frames[0].p), 'the skeleton is not needed to test');
  assert.deepEqual(file.expect.map(e => [e.t1, e.mark, e.was, e.want]), [[4.5, 'good', 'throw', 'throw'], [7, 'bad', 'throw', null], [9.5, 'good', null, 'none']]);
  const res = R.check(file, D.create);
  assert.deepEqual(res.map(r => [r.want, r.got, r.ok]), [['throw', 'throw', true], ['none', 'none', true]]);   // the "bad" has no want yet: not checked
  // a detector that recognises nothing fails the first line
  assert.deepEqual(R.check(file, () => ({ step: () => ({ gesture: null }) })).map(r => r.ok), [false, true]);
});

// Every test file of a folder through the detection: [name, lines checked]; a line that does not hold fails.
function checkFolder(dir) {
  return readdirSync(dir).filter(f => f.endsWith('.json')).sort().map(name => {
    const file = JSON.parse(readFileSync(new URL(name, dir), 'utf8'));
    assert.equal(file.format, 'dream-dance-test', name);
    const res = R.check(file, D.create);
    for (const r of res) assert.ok(r.ok, `${name}: ${r.t0}–${r.t1} s expected ${r.want}, got ${r.got}`);
    return [name, res.length];
  });
}

// Only invented movement lives in the repository: a file here is made by the simulated dancer and says so.
test('the test files kept in tests/js/dance-sessions hold: the detection does what each expects – and all are synthetic', () => {
  const dir = new URL('./dance-sessions/', import.meta.url), done = checkFolder(dir);
  assert.ok(done.length >= 1, 'at least the synthetic one');
  for (const [name, n] of done) {
    assert.ok(n >= 1, `${name}: nothing expected`);
    assert.match(name, /^synthetic[a-z0-9-]*\.json$/, `${name}: only synthetic sessions belong in the repository – a real recording goes to a private folder (DREAM_DANCE_SESSIONS)`);
    assert.match(JSON.parse(readFileSync(new URL(name, dir), 'utf8')).name, /^synthetic/, `${name}: its name says it is synthetic`);
  }
});

// Real recordings stay private: DREAM_DANCE_SESSIONS=/path/to/a/private/folder runs them through the same check – the
// folder and the folders in it (one per day, say): a test file must do what it expects; #279: a session of the lab
// (as the lab keeps it, with its .meta.json beside it) is played through the detector, which says what fired in it.
const OWN = process.env.DREAM_DANCE_SESSIONS;
const walk = dir => readdirSync(dir, { withFileTypes: true }).flatMap(e => (e.isDirectory() ? walk(join(dir, e.name)) : e.name.endsWith('.json') && !e.name.endsWith('.meta.json') ? [join(dir, e.name)] : [])).sort();
test('the test files and sessions of a private folder (DREAM_DANCE_SESSIONS) hold too', { skip: OWN ? false : 'DREAM_DANCE_SESSIONS is not set' }, () => {
  let files = 0, lines = 0, sessions = 0, secs = 0;
  const fired = {};
  for (const path of walk(resolve(OWN))) {
    const file = JSON.parse(readFileSync(path, 'utf8')), name = path.slice(resolve(OWN).length + 1);
    if (file.format === 'dream-dance-test') {
      const res = R.check(file, D.create);
      for (const r of res) assert.ok(r.ok, `${name}: ${r.t0}–${r.t1} s expected ${r.want}, got ${r.got}`);
      files++; lines += res.length;
      if (!res.length) console.log(`  ${name}: nothing expected yet (write a gesture into "want")`);
      continue;
    }
    if (file.format !== 'dream-dance' || file.kind !== 'session') continue;    // a feedback moment is a piece of its session
    const d = D.create(), hits = [];
    for (const f of file.frames) {
      const rec = d.step(R.input({ ...f, p: { b: null, ...f.p } }));
      for (const e of rec.events) if (e.startsWith('accent:')) hits.push([e.slice(7), f.t]);
      for (const k of Object.keys(rec.v)) assert.ok(Number.isFinite(rec.v[k]), `${name} ${f.t}: ${k}`);
    }
    // a single accent is a stroke: never two of the same within its gap, never one where no hands are seen
    for (let i = 1; i < hits.length; i++) if (hits[i][0] === hits[i - 1][0]) assert.ok(hits[i][1] - hits[i - 1][1] >= D.HIT_GAP - 0.01, `${name}: ${hits[i][0]} twice at ${hits[i][1]}`);
    for (const [g] of hits) fired[g] = (fired[g] || 0) + 1;
    // #196: a session with the sensor's raw values plays its jolts again – each one recorded is found again where it was
    const rawN = file.frames.filter(f => f.i && Array.isArray(f.i.r) && f.i.r.length).length;
    const wasJolt = file.frames.filter(f => f.a === 'jolt').map(f => f.t), isJolt = hits.filter(([g]) => g === 'jolt').map(([, t]) => t);
    // (said, not asserted: a session recorded with a looser tolerance of a set kept jolts the standard one does not take)
    const missed = rawN ? wasJolt.filter(t => !isJolt.some(u => Math.abs(u - t) < 0.1)) : [];
    sessions++; secs += file.seconds;
    console.log(`  ${name}: ${file.seconds.toFixed(0)} s – ${hits.map(([g, t]) => `${g} ${t.toFixed(1)}`).join(', ') || 'no single accent'}${rawN ? ` · sensor raw values in ${rawN} frames, jolts recorded ${wasJolt.length}, again ${isJolt.length}${missed.length ? ` (not again at ${missed.map(t => t.toFixed(1)).join(', ')} s)` : ''}` : ''}`);
  }
  console.log(`  ${files} private test files (${lines} expectations checked), ${sessions} sessions (${(secs / 60).toFixed(1)} min): ${JSON.stringify(fired)}`);
});

test('tuning a row in the lab: target, curve, ranges and smoothing – each inside its range, the table handed in untouched', () => {
  const rows = [MAP[0], MAP[1]], t = (ch, id = 'e') => L.tune(rows, id, ch).find(r => r.id === id);
  assert.deepEqual(t({ inLo: 0.3 }).in, [0.3, 0.8]); assert.deepEqual(t({ inLo: 0.95 }).in, [0.8, 0.8], 'from never passes to');
  assert.deepEqual(t({ inHi: 0.05 }).in, [0.1, 0.1]); assert.deepEqual(t({ inHi: 7 }).in, [0.1, 1]);
  assert.deepEqual(t({ outHi: 0.4 }).out, [0, 0.4]); assert.deepEqual(t({ outLo: -0.5 }).out, [0, 0.7], 'an effect\u2019s amount never goes below nothing');
  assert.equal(t({ curve: 's' }).curve, 's'); assert.equal(t({ curve: 'zigzag' }).curve, 'soft');
  assert.equal(t({ smooth: 1.2 }).smooth, 1.2); assert.equal(t({ smooth: 99 }).smooth, 5); assert.equal(t({ smooth: -1 }).smooth, 0);
  assert.equal(t({ dst: 'ai.hue' }).dst, 'ai.hue'); assert.equal(t({ dst: 'ai.hue' }).origin, 'own');
  // a target that goes both ways (turning) may go out below zero
  assert.deepEqual(t({ dst: 'fx.spin', outLo: -0.6 }).out, [-0.6, 0.7]);
  assert.equal(rows[1].in[0], 0.1); assert.equal(rows[1].origin, 'fixed'); assert.equal(L.tune(rows, 'e', { inLo: 0.3 })[0], rows[0], 'other rows are the same rows');
  assert.equal(L.clock(0), '0:00'); assert.equal(L.clock(125.9), '2:05'); assert.equal(L.clock(-3), '0:00');
});

test('feedback without hands: a spoken word, and the wristband’s one button', () => {
  for (const w of ['good', 'Good.', ' Super! ', 'yes', 'Great!', 'very good', 'nice']) assert.equal(R.verdict(w), 'good', w);
  for (const w of ['bad', 'Bad.', 'No!', 'not good', 'wrong', 'nope']) assert.equal(R.verdict(w), 'bad', w);
  assert.equal(R.verdict('not bad'), 'good');
  assert.ok(!R.good({ format: 'dream-dance', version: 1, keys: [], marks: [], frames: [{ t: 0, v: [], c: [] }] }), 'a frame without its input and points is no session');
  for (const w of ['', null, 'a glowing forest at night', 'goodness', 'that was really good this time', '123', 'good bad']) assert.equal(R.verdict(w), null, String(w));
  // the page's language beside it: the German words come from the translations (static/i18n/de.json)
  const de = JSON.parse(readFileSync(new URL('../../static/i18n/de.json', import.meta.url), 'utf8'));
  const words = { good: de['good great yes nice super top right'].split(' '), bad: de['bad no nope wrong'].split(' '), not: de.not.split(' ') };
  assert.ok(words.good.length >= 3 && words.bad.length >= 2 && words.not.length >= 1);
  assert.equal(R.verdict(words.good[0] + '.', words), 'good'); assert.equal(R.verdict(' ' + words.bad[0].toUpperCase() + '!', words), 'bad');
  assert.equal(R.verdict(words.not[0] + ' ' + words.good[0], words), 'bad'); assert.equal(R.verdict(words.good[0], R.WORDS), null);
  // one press: good – once the time for a second press is over; two presses: bad, and no good as well
  const c = R.clutch(0.5);
  assert.equal(c.press(10), null); assert.equal(c.due(10.3), null); assert.equal(c.due(10.6), 'good'); assert.equal(c.due(10.7), null);
  assert.equal(c.press(20), null); assert.equal(c.press(20.3), 'bad'); assert.equal(c.due(21), null);
  assert.equal(c.press(30), null); assert.equal(c.due(30.6), 'good'); assert.equal(c.press(30.7), null); assert.equal(c.due(31.3), 'good');
});

test('the lab says what a feature is made of, why there are no fingers and where the skeleton was lost', () => {
  const o = L.origin('open', 'pose', 0.82);
  assert.deepEqual([o.from, o.sure, o.known], ['skeleton (wrists)', 82, true]); assert.match(o.what, /distance between the two hands/);
  assert.equal(L.origin('energy', 'pose+marker+sensor', 1).from, 'skeleton (wrists) + LED markers + motion sensor');
  assert.equal(L.origin('energy', 'pose+pose', 0.5).from, 'skeleton (wrists)');
  assert.deepEqual([L.origin('open', '', 0).from, L.origin('open', 'pose', 0).known, L.origin('open', 'pose', 0).sure], ['nothing detected', false, 0]);
  assert.equal(L.origin('l.palm', 'hand', 0.9).from, 'hand model (21 points)'); assert.match(L.origin('r.spread', 'hand', 0.9).what, /angle/);
  assert.equal(L.origin('tempo', undefined, 0.7).from, 'not kept in a session');
  assert.equal(L.origin('energy', '__proto__+constructor', 1).from, '__proto__ + constructor');   // an unknown name stays a name
  for (const k of ['energy', 'tempo', 'phase', 'open', 'turn', 'height', 'still']) assert.ok(L.origin(k, 'pose', 1).what, k);
  // why the finger view is empty: the first thing that is missing
  const det = { kind: 'hand', camera: 'running', fingers: true, ready: true };
  assert.equal(L.fingerWhy(det), ''); assert.equal(L.fingerWhy(null), '');
  assert.match(L.fingerWhy({ ...det, camera: 'camera' }), /camera is not running/);
  assert.match(L.fingerWhy({ ...det, kind: 'marker' }), /need the detection “Hands \(AI\)”/);
  assert.match(L.fingerWhy({ ...det, fingers: false }), /only in Dream Dance with “Hands \(AI\)”/);   // #265: nobody switches it
  assert.match(L.fingerWhy({ ...det, ready: false }), /loading/);
  // the stretches without a skeleton
  const fr = (t, b) => ({ t, p: { b: b ? [0] : null } });
  assert.deepEqual(L.lostSpans([fr(0, 1), fr(1, 0), fr(2, 0), fr(3, 1), fr(4, 1), fr(5, 0)]), [[1, 3], [5, 5]]);
  assert.deepEqual(L.lostSpans([fr(0, 1), fr(1, 1)]), []); assert.deepEqual(L.lostSpans([]), []);
});

// #279: a single accent is kept in the frame it fired in (the lab follows the hit's number), lies on the time line for
// the quarter of a second it acts fully, and a mark around it says it fired
test('a session keeps its single accents: in the frame, on the time line, in the list of marks', () => {
  const step = t => D.create().step({ t, hands: { l: null, r: null }, body: null });
  const f = R.pack(2, KEYS, step(2), { t: 2, hands: { l: null, r: null }, body: null }, null, {}, [], 'throw');
  assert.equal(f.a, 'throw'); assert.ok(!('a' in R.pack(2, KEYS, step(2), { t: 2, hands: { l: null, r: null }, body: null }, null, {})));
  const frames_ = [0, 1, 2, 3, 4].map(t => ({ ...R.pack(t, KEYS, step(t), { t, hands: { l: null, r: null }, body: null }, null, {}, [], t === 2 ? 'push' : null) }));
  const s = { format: 'dream-dance', version: 1, kind: 'session', rate: 30, aspect: 16 / 9, seconds: 4, keys: KEYS, frames: frames_, marks: [{ t: 4, mark: 'good', by: 'button', secs: 4 }], map: [] };
  assert.deepEqual(R.gestures(s), [{ t0: 2, t1: 2.25, name: 'push', once: true }]);
  const [m] = R.review(s);
  assert.deepEqual([m.gesture, m.once, m.sure, m.share], ['push', true, 0, 0]);
});

// #196: the motion sensor's raw values go into the session with their times – a phone's or a StickS3's, frame by frame
test('a session keeps the sensor raw values with their times, and gives them back on its own clock', () => {
  const step = t => D.create().step({ t, hands: { l: null, r: null }, body: null });
  const raw = [[-0.031, 0, 0.12345, -9.81, 0.5], [-0.011, 2, 1.5, 0, -0.25], [0.004, 2, 1, 2, 3],   // the last one: "after" the frame
    [-0.01, 7, 1, 2, 3], [-0.01, 2, NaN, 0, 0], 'x'];                                                 // no kind 7, no NaN, no text
  const f = R.pack(5, KEYS, step(5), { t: 5, hands: { l: null, r: null }, body: null }, null, {}, raw);
  assert.deepEqual(f.i.r, [[-0.031, 0, 0.1235, -9.81, 0.5], [-0.011, 2, 1.5, 0, -0.25], [0, 2, 1, 2, 3]]);
  const back = R.input({ ...f, t: 1.5 });                                          // in a recording its time starts at 0
  assert.deepEqual(back.raw.map(v => v.map(x => Math.round(x * 1e4) / 1e4)), [[1.469, 0, 0.1235, -9.81, 0.5], [1.489, 2, 1.5, 0, -0.25], [1.5, 2, 1, 2, 3]]);
  // no sensor: nothing extra in the frame (sessions stay as small as before)
  const none = R.pack(5, KEYS, step(5), { t: 5, hands: { l: null, r: null }, body: null }, null, {});
  assert.ok(!('r' in none.i)); assert.deepEqual(R.input(none).raw, []);
  // a busy sender: the newest RAW_MAX
  const many = Array.from({ length: 50 }, (_, i) => [-0.5 + i * 0.01, 2, i, 0, 0]);
  const full = R.pack(5, KEYS, step(5), { t: 5, hands: { l: null, r: null }, body: null }, null, {}, many);
  assert.equal(full.i.r.length, R.RAW_MAX); assert.equal(full.i.r[R.RAW_MAX - 1][2], 49);
  // the session keeps them through stop()
  const rec = R.recorder(KEYS, MAP, 16 / 9); rec.add(0, () => ({ ...f, t: 0 })); rec.add(0.04, t => ({ ...f, t }));
  assert.deepEqual(rec.stop().frames[1].i.r, f.i.r);
});

// ---------- #196: a session plays as if it came live – its sensor raw values feed the detection again ----------
// A dancer talking with the wristband on, its jolts recorded as the lab records them (the raw values since the frame
// before, relative to the frame; the accent that fired in it). marks: [[second, mark, secs]]
function recordBand(opts, marks = [], tol = {}) {
  const list = wristband(frames('talk', { seconds: 8, jitter: 0.002, seed: 3 }), opts), d = D.create(), m = M.create(), rec = R.recorder(KEYS, MAP, 16 / 9), live = [];
  d.setTolerance(tol);
  for (const f of list) {
    const out = d.step(f), hit = out.events.find(e => e.startsWith('accent:'));
    rec.add(f.t, t => R.pack(t, KEYS, out, f, landmarks(f), m.apply(MAP, out, 1 / 30), f.raw.map(r => [r[0] - f.t, ...r.slice(1)]), hit ? hit.slice(7) : null));
    if (hit) live.push({ g: hit.slice(7), t: f.t });
    for (const [t, mark, secs] of marks) if (Math.abs(f.t - t) < 1e-6) rec.mark(f.t, mark, 'button', secs);
  }
  return { session: JSON.parse(JSON.stringify(rec.stop())), live };
}
const accentsOf = outs => outs.flatMap(o => o.events.filter(e => e.startsWith('accent:')).map(e => ({ g: e.slice(7), t: o.t })));
// plays a session the way the lab does: a page drawing at `fps`, the player at `speed`, every tick what the feeder hands
// over goes to the detector – returns what it found and every frame's time it was fed, in order
function playLive(session, { fps = 60, speed = 1, det = D.create(), seekAt = null } = {}) {
  const p = R.player(session), feed = R.feeder(p), outs = [], fed = [];
  p.setSpeed(speed);
  let sought = false;
  for (let n = 0; n < 10000 && (p.playing || !n); n++) {
    if (seekAt && !sought && p.pos >= seekAt[0]) { p.seek(seekAt[1]); sought = true; }
    p.tick(n ? 1 / fps : 0);
    for (const inp of feed.next()) { fed.push(inp.t); outs.push(det.step(inp)); }
  }
  return { outs, fed };
}

test('a session plays as if it came live: every frame fed to the detection once, in order, at any speed and frame rate', () => {
  const { session } = recordBand({ jolts: [2] }), times = session.frames.map(f => f.t);
  for (const [fps, speed] of [[60, 1], [24, 1], [144, 0.25], [30, 2], [60, 0.5]]) {
    const { fed } = playLive(session, { fps, speed });
    assert.deepEqual(fed, times, `${fps} fps at ${speed}×: each frame once`);
  }
  // a jump back or forward feeds at most the second before the new position (the detector warms up on it)
  const back = playLive(session, { seekAt: [5, 2.5] }).fed, i = back.findIndex((t, k) => k && t < back[k - 1]);
  assert.ok(i > 0 && Math.abs(back[i] - 1.5) < 0.04, `starts again a second before 2.5 s, not at ${back[i]}`);
  const fwd = playLive(session, { seekAt: [1, 6] }).fed, j = fwd.findIndex((t, k) => k && t - fwd[k - 1] > 0.05);
  assert.ok(j > 0 && fwd[j] >= 5 - 0.04 && fwd[j] < 5.1, `a jump forward feeds from a second before: ${fwd[j]}`);
  // a loop feeds its stretch again from its beginning every time round – a short one too, whose position starts again
  // on the very frame it left
  for (const [a, z, speed] of [[2, 3, 1], [2, 2.06, 2]]) {
    const p = R.player(session), feed = R.feeder(p), got = [];
    p.setSpeed(speed); p.seek(a); p.setLoop(a, z);
    for (let n = 0; n < 600; n++) { p.tick(n ? 1 / 60 : 0); got.push(...feed.next().map(x => x.t)); }
    const inLoop = times.filter(t => t >= a - 1e-9 && t <= z + 1e-9), rounds = got.filter(t => Math.abs(t - inLoop[0]) < 1e-9).length;
    assert.ok(got.every(t => t >= a - 1e-9 && t <= z + 1e-9), `${a}–${z}: only the loop's frames`);
    assert.ok(rounds >= Math.floor(10 * speed / (z - a)) - 1, `${a}–${z} at ${speed}×: its first frame fed ${rounds} times in 10 s`);
    for (let k = 1; k < got.length; k++) if (got[k] > got[k - 1]) assert.ok(got[k] - got[k - 1] < 0.04, `${a}–${z}: no frame left out (${got[k - 1]} → ${got[k]})`);
  }
  // a player that is paused, or a page that draws faster than the session has frames, feeds nothing new
  const p = R.player(session), feed = R.feeder(p); p.tick(0); assert.equal(feed.next().length, 1); p.play(false); p.tick(0.5); assert.deepEqual(feed.next(), []);
});

test('the wristband’s jolts come again from the recorded raw values – and only from them', () => {
  const { session, live } = recordBand({ jolts: [1.5, 4, 6.5] });
  assert.deepEqual(live.map(x => x.g), ['jolt', 'jolt', 'jolt'], 'recorded live: three jolts');
  assert.ok(session.frames.some(f => f.i.r && f.i.r.length), 'the session holds the raw values');
  for (const [fps, speed] of [[60, 1], [24, 0.5], [30, 2]]) {
    const again = accentsOf(playLive(session, { fps, speed }).outs);
    assert.deepEqual(again.map(x => x.g), ['jolt', 'jolt', 'jolt'], `${fps} fps at ${speed}×`);
    again.forEach((x, k) => assert.ok(Math.abs(x.t - live[k].t) < 0.04, `jolt ${k} at ${x.t}, recorded at ${live[k].t}`));
  }
  // without the raw values the same session has no jolt: they are what the sensor input gets
  const noRaw = { ...session, frames: session.frames.map(f => { const i = { ...f.i }; delete i.r; return { ...f, i }; }) };
  assert.deepEqual(accentsOf(playLive(noRaw).outs), []);
});

test('played again, the session meets the detection as it is now: a softer jolt counts only with a loose tolerance', () => {
  const { session, live } = recordBand({ jolts: [2], soft: [5] });
  assert.deepEqual(live.map(x => x.g), ['jolt'], 'recorded with the normal tolerance: the soft one did not count');
  const loose = D.create(); loose.setTolerance({ jolt: 'loose' });
  assert.deepEqual(accentsOf(playLive(session, { det: loose }).outs).map(x => Math.round(x.t)), [2, 5]);
  const tight = D.create(); tight.setTolerance({ jolt: 'tight' });
  assert.deepEqual(accentsOf(playLive(session, { det: tight }).outs).map(x => Math.round(x.t)), [2]);
});

// the test file kept in tests/js/dance-sessions: made from this recording, so the folder's check runs the sensor path too
const BAND_FILE = new URL('./dance-sessions/synthetic-wristband.json', import.meta.url);
const bandFile = () => JSON.parse(JSON.stringify(R.testFile(recordBand({ jolts: [1.5, 4.5] }, [[2, 'good', 1], [3.5, 'good', 1], [5, 'good', 1]]).session, 'synthetic wristband: two jolts while talking')));
test('the wristband’s test file is the simulated recording – a "good" after a jolt wants the jolt, a quiet second wants none', () => {
  if (process.env.DREAM_WRITE_SESSIONS) writeFileSync(BAND_FILE, JSON.stringify(bandFile()) + '\n');
  const file = JSON.parse(readFileSync(BAND_FILE, 'utf8')), made = bandFile();
  assert.deepEqual(file, made, 'tests/js/dance-sessions/synthetic-wristband.json is made by this test (DREAM_WRITE_SESSIONS=1 writes it anew)');
  assert.deepEqual(file.expect.map(e => e.want), ['jolt', 'none', 'jolt']);
  assert.ok(file.frames.some(f => f.i.r), 'it carries the raw values');
  assert.deepEqual(R.check(file, D.create).map(r => r.ok), [true, true, true]);
});
