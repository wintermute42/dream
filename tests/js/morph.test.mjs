// #215: the motion between the AI pictures (static/morph.js) never moves back – no browser, no pictures, only the
// numbers the stage and the output windows draw with.
// Run: node --test tests/js/morph.test.mjs   (the CI runs it too)
// A stand-in for the stage plays what index.html does: every request is built from the picture shown at that moment
// plus one step of zoom and turn (feedback()), the answers come back in order after the AI's time, and each picture is
// shown with the record the camera gives it while the one before goes on at the same pace (DreamFx.morph.show). What
// the audience sees of a picture is its own phase plus how far it is shown moved; that must never decrease.
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { test } from 'node:test';

const M = createRequire(import.meta.url)('../../static/morph.js');
const ZOOM = 0.03, ROT = 1.5, STEP = { r: ROT, l: Math.log(1 + ZOOM) }, FRAME = 1000 / 60;
const EPS = 1e-3;                                      // a thousandth of a step: the rounding of the records, nothing to see
function rng(seed) { let s = seed >>> 0; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }

// gap(i): ms from picture i − 1 to picture i; depth: requests on their way at once; gain: the slider.
// Returns what was on the stage, frame by frame: {t, r, l (the front picture, in steps), old (the one before, in
// steps), from (at a hand-over: what the picture before showed at that moment)}
function play({ gap, depth = 1, pictures = 90, gain = 1 }) {
  let now = 0, fps = 0, lastT = -400, cam = null, front = null, old = null;
  const queue = [], seen = [];
  const moved = (el, t) => (el.rec ? M.moved(el.rec, t - el.born) : M.zero());
  const steps = (el, t) => { const m = moved(el, t); return { r: (el.phase.r + m.r) / STEP.r, l: (el.phase.l + m.l) / STEP.l }; };
  const look = (t, from = null) => seen.push({ t, ...steps(front, t), old: old ? steps(old, t) : null, from });
  function show(phase, t) {                            // showFrame() of index.html
    const from = front ? steps(front, t) : null;
    cam = M.arrive(cam, phase, t, 1000 / Math.max(0.3, fps));
    const rec = M.record(cam, gain, 0.5, 0.5);
    if (front) { const m = moved(front, t); old = { phase: front.phase, born: t, rec: rec ? { ...rec, r0: m.r, l0: m.l } : null }; }   // DreamFx.morph.show
    front = { phase: cam.phase, rec, born: t };
    fps = fps * 0.8 + (1000 / (t - lastT)) * 0.2; lastT = t;
    look(t, from);
  }
  const ask = () => { while (queue.length < depth) queue.push(M.step(front.phase, ZOOM, ROT)); };   // tick() and feedback()
  show(null, 0); ask();
  for (let i = 0; i < pictures; i++) {
    const next = now + gap(i);
    for (let t = (Math.floor(now / FRAME) + 1) * FRAME; t < next; t += FRAME) look(t);
    now = next; show(queue.shift(), now); ask();
  }
  return seen;
}
// the worst step back (≤ 0, in steps of the dream) and the largest jump ahead at a hand-over, once the pace is found
function judge(seen, settle = 10) {
  const from = seen.filter(s => s.from)[settle].t;
  let back = 0, ahead = 0;
  for (let i = 1; i < seen.length; i++) {
    const s = seen[i], was = s.from || seen[i - 1];
    if (s.t < from) continue;
    for (const a of ['r', 'l']) {
      back = Math.min(back, s[a] - was[a]);
      if (s.from) ahead = Math.max(ahead, s[a] - was[a]);
      if (!s.from && s.old && seen[i - 1].old && !seen[i - 1].from) back = Math.min(back, s.old[a] - seen[i - 1].old[a]);
    }
  }
  return { back, ahead };
}

const r = rng(5);
const CASES = {
  '1 picture per second': { gap: () => 1000 },
  '2 pictures per second': { gap: () => 500 },
  '3 pictures per second': { gap: () => 333 },
  '5 pictures per second': { gap: () => 200 },
  '8 pictures per second': { gap: () => 125 },
  '3 pictures per second, uneven (±40 %)': { gap: () => 333 * (0.6 + 0.8 * r()), ahead: 0.3 },
  '8 pictures per second, uneven (±40 %)': { gap: () => 125 * (0.6 + 0.8 * r()), ahead: 0.3 },
  'every seventh picture three times as late': { gap: i => (i % 7 === 6 ? 1000 : 333), ahead: 0.3 },
  'two requests at once': { gap: () => 250 * (0.8 + 0.4 * r()), depth: 2, ahead: 0.3 },
  'three requests at once': { gap: () => 200 * (0.8 + 0.4 * r()), depth: 3, ahead: 0.3 },
  'two requests at once, every ninth picture late': { gap: i => (i % 9 === 8 ? 900 : 250), depth: 2, ahead: 0.4 },
  'a pause of five seconds': { gap: i => (i === 40 ? 5000 : 333) },
  'the pictures get three times as fast': { gap: i => (i < 40 ? 500 : 166), ahead: 1.01 },
  'the motion shows at half strength': { gap: () => 333, gain: 0.5, ahead: 0.51 },
};
for (const [name, c] of Object.entries(CASES)) {
  test(`the motion never goes back: ${name}`, t => {
    const seen = play(c), { back, ahead } = judge(seen);
    t.diagnostic(`worst step back ${back.toFixed(4)}, largest jump ahead at a new picture ${ahead.toFixed(3)} (in steps of the dream)`);
    assert.ok(back > -EPS, `the stage moved back by ${(-back).toFixed(3)} of a step`);
    assert.ok(ahead <= (c.ahead || 0.02), `a new picture jumped ahead by ${ahead.toFixed(3)} of a step (≤ ${c.ahead || 0.02})`);
  });
}

test('at an even pace a new picture joins exactly where the one before is shown', () => {
  const seen = play({ gap: () => 400 }), joins = seen.filter(s => s.from).slice(10);
  for (const s of joins) { assert.ok(Math.abs(s.l - s.from.l) < EPS); assert.ok(Math.abs(s.r - s.from.r) < EPS); }
  const first = joins[0], last = joins[joins.length - 1];
  assert.ok(Math.abs((last.l - first.l) / (joins.length - 1) - 1) < EPS, 'one step of the dream per picture');
});

test('two requests at once: each picture brings half a step, and the camera runs at that pace', () => {
  // without the phase the second of two pictures built from the same one started the motion anew: a whole step back
  const seen = play({ gap: () => 250, depth: 2 }), joins = seen.filter(s => s.from).slice(10);
  const pace = (joins[joins.length - 1].l - joins[0].l) / (joins.length - 1);
  assert.ok(Math.abs(pace - 0.5) < 0.01, `half a step per picture (${pace.toFixed(3)})`);
  for (const s of joins) assert.ok(Math.abs(s.l - s.from.l) < 0.01, 'no jump at a new picture');
});

test('a late picture is shown moved by what the camera went on meanwhile', () => {
  let cam = M.arrive(null, null, 0, 400), phase = cam.phase;
  for (let i = 1; i <= 12; i++) { phase = M.step(phase, ZOOM, ROT); cam = M.arrive(cam, phase, i * 400, 400); }
  const onTime = M.arrive(cam, M.step(phase, ZOOM, ROT), 13 * 400, 400), late = M.arrive(cam, M.step(phase, ZOOM, ROT), 13 * 400 + 300, 400);
  assert.ok(late.lead.l > onTime.lead.l + 0.5 * STEP.l && late.lead.r > onTime.lead.r + 0.5 * STEP.r, 'the late one is shown further along');
  const rec = M.record(late, 1, 0.5, 0.5);
  assert.ok(Math.abs(rec.l0 - late.lead.l) < 1e-5 && rec.vl > 0 && rec.vr > 0);
});

test('a picture built on no other one rests, and the dream starts from it', () => {
  let cam = M.arrive(null, null, 0, 400);
  assert.equal(M.record(cam, 1, 0.5, 0.5), null);
  cam = M.arrive(cam, M.step(cam.phase, ZOOM, ROT), 400, 400);
  cam = M.arrive(cam, null, 800, 400);                 // "New": a fresh start
  assert.deepEqual(cam.lead, { r: 0, l: 0 });
  assert.equal(M.record(cam, 1, 0.5, 0.5), null);
});

test('records: the slider scales them, a broken one is refused, a picture ahead of the camera waits', () => {
  let cam = M.arrive(null, null, 0, 400), phase = cam.phase;
  for (let i = 1; i <= 8; i++) { phase = M.step(phase, ZOOM, ROT); cam = M.arrive(cam, phase, i * 400, 400); }
  const full = M.record(cam, 1, 0.3, 0.7), half = M.record(cam, 0.5, 0.3, 0.7);
  assert.ok(M.valid(full) && full.px === 0.3 && full.py === 0.7 && full.period === 400);
  assert.ok(Math.abs(half.vl - full.vl / 2) < 1e-8 && Math.abs(half.vr - full.vr / 2) < 1e-6);
  assert.equal(M.record(cam, 0, 0.5, 0.5), null);
  for (const bad of [null, 'x', {}, { ...full, vl: NaN }, { ...full, period: 0 }, { ...full, px: '0.5' }]) assert.equal(M.valid(bad), false);
  // zooming in, a picture is never shown smaller than the stage; zooming out, never larger
  assert.equal(M.moved({ ...full, l0: -0.01, vl: 0.00001 }, 100).l, 0);
  assert.equal(M.moved({ ...full, l0: 0.01, vl: -0.00001 }, 100).l, 0);
  // past the expected time the motion eases out instead of running away
  const far = M.moved({ ...full, r0: 0, l0: 0 }, 60000), due = M.moved({ ...full, r0: 0, l0: 0 }, 400);
  assert.ok(far.l > due.l && far.l <= due.l * 2.01);
});

test('zooming out and turning the other way never goes back either', () => {
  let cam = M.arrive(null, null, 0, 300), phase = cam.phase, shown = null;
  for (let i = 1; i <= 40; i++) {
    const t = i * 300 + (i % 5 === 0 ? 150 : 0);
    const before = shown && (() => { const m = M.moved(shown.rec, t - shown.born); return { r: shown.phase.r + m.r, l: shown.phase.l + m.l }; })();
    phase = M.step(phase, -0.02, -1); cam = M.arrive(cam, phase, t, 300);
    const rec = M.record(cam, 1, 0.5, 0.5), m = M.moved(rec, 0), now = { r: phase.r + m.r, l: phase.l + m.l };
    if (before && i > 10) { assert.ok(now.l <= before.l + EPS * 0.02, `zoom ${now.l - before.l}`); assert.ok(now.r <= before.r + EPS, `turn ${now.r - before.r}`); }
    shown = { phase, rec, born: t };
  }
});

test('zoom pull and rotation count per second: a faster renderer takes smaller steps (#356)', () => {
  assert.equal(M.pace(M.PACE_MS), 1, "at the Mac's usual pace a slider's value is one step");
  assert.equal(M.pace(0), 1, 'time not known: as before');
  assert.ok(Math.abs(M.pace(M.PACE_MS / 4) - 0.25) < 1e-9 && M.pace(100000) === 3 && M.pace(1) === 0.05, 'in proportion, never a jump after a pause');
  // the same slider at two paces: the same way after a second
  const way = ms => { let l = 0, r = 0; for (let t = 0; t < 3700; t += ms) { const p = M.pace(ms); ({ l, r } = M.step({ l, r }, Math.pow(1.03, p) - 1, 1 * p)); } return [l, r]; };
  const [slow, fast] = [way(370), way(92.5)];
  assert.ok(Math.abs(slow[0] - fast[0]) < 1e-6 && Math.abs(slow[1] - fast[1]) < 1e-6, `${slow} against ${fast}`);
});

test('a picture that covers the stage is never shown smaller than it, also while the camera moves away', () => {
  let st = null, t = 0;
  for (let i = 0; i < 6; i++) { st = M.arrive(st, { r: 0, l: 0.6 - 0.04 * i }, t, 220); t += 220; }   // the camera moves away
  const plain = M.record(st, 1, 0.5, 0.5), cover = M.record(st, 1, 0.5, 0.5, true);
  assert.ok(plain.vl < 0 && !('up' in plain), 'without cover the record is as before');
  assert.ok(M.moved(plain, 220).l < 0, 'uncovered, the picture shrinks');
  assert.ok(cover.up > 0 && M.valid(cover));
  for (let dt = 0; dt <= 2000; dt += 20) assert.ok(M.moved(cover, dt).l >= 0, `edges show after ${dt} ms`);
  assert.ok(M.moved(cover, 0).l > M.moved(cover, 220).l, 'it still moves away');
  // standing still behind the camera (the camera has stopped, the picture lags): covered as well
  const lag = { lead: { r: 0, l: -0.038 }, cam: { period: 218, v: { r: 0, l: 0 } } };
  assert.ok(M.moved(M.record(lag, 1, 0.5, 0.5), 100).l < 0);
  for (let dt = 0; dt <= 1000; dt += 50) assert.ok(M.moved(M.record(lag, 1, 0.5, 0.5, true), dt).l >= 0);
  // moving closer, covering changes nothing
  st = null; t = 0;
  for (let i = 0; i < 6; i++) { st = M.arrive(st, { r: 0, l: 0.04 * i }, t, 220); t += 220; }
  assert.deepEqual(M.record(st, 1, 0.5, 0.5, true), M.record(st, 1, 0.5, 0.5));
});

// #356 (board): a picture turned (music, autopilot, movement, hand) or zoomed out between two AI pictures still fills
// its frame – no black wedge at a corner. Checked by sampling the frame's edge: every point of it must come from inside
// the picture, as the stage draws it (turned by r, scaled by s around the pivot).
function filled(r, s, px, py, aspect) {
  const a = r * Math.PI / 180, cs = Math.cos(a), sn = Math.sin(a), cx = px * aspect, cy = py, tol = 1e-9;
  for (let i = 0; i <= 200; i++) {
    const k = i / 200;
    for (const [x, y] of [[k * aspect, 0], [k * aspect, 1], [0, k], [aspect, k]]) {
      const dx = x - cx, dy = y - cy, u = cx + (dx * cs + dy * sn) / s, v = cy + (dy * cs - dx * sn) / s;
      if (u < -tol || v < -tol || u > aspect + tol || v > 1 + tol) return false;
    }
  }
  return true;
}

test('a turned picture is shown just large enough to fill its frame (square and 16:9)', () => {
  for (const aspect of [1, 16 / 9]) {
    assert.equal(M.cover(0, 0.5, 0.5, aspect), 1, 'not turned: as it is');
    for (const r of [-12, -6, -1.3, 0.4, 3, 9]) {
      for (const [px, py] of [[0.5, 0.5], [0.3, 0.62], [0.8, 0.2]]) {
        const s = M.cover(r, px, py, aspect);
        if (s === M.MAX_FILL) continue;                // (far off the middle and turned far: bounded, see below)
        assert.ok(filled(r, s, px, py, aspect), `${r}° at ${px}, ${py} (${aspect.toFixed(2)}): a corner is empty at ${s}`);
        assert.ok(!filled(r, s * 0.995, px, py, aspect), `${r}° at ${px}, ${py}: ${s} is more than it needs`);
      }
    }
    // the centre: cos + the other side's share of sin
    const want = Math.cos(0.1) + Math.max(aspect, 1 / aspect) * Math.sin(0.1);
    assert.ok(Math.abs(M.cover(0.1 * 180 / Math.PI, 0.5, 0.5, aspect) - want) < 1e-9);
  }
  assert.equal(M.cover(30, 0, 0.5, 1), M.MAX_FILL, 'a pivot on the edge is bounded');
});

test('a picture fills its frame for its whole time on the stage, with one scale and without pumping', () => {
  for (const aspect of [1, 16 / 9]) {
    // the pattern Flow with the autopilot's turn, a jolt of the pattern Jolt, zooming out, a camera that waits
    const cases = [
      { r0: -0.6, l0: 0.002, vr: -0.0035, vl: 0.00002, period: 370, px: 0.5, py: 0.5 },
      { r0: 7.5, l0: 0, vr: 0.004, vl: 0, period: 370, px: 0.45, py: 0.55 },
      { r0: 0.5, l0: -0.01, vr: 0.001, vl: -0.00008, period: 400, px: 0.5, py: 0.5 },
      { r0: -3, l0: -0.02, vr: 0, vl: 0, period: 300, px: 0.62, py: 0.4 },
    ];
    for (const m of cases) {
      const k = M.fill(m, aspect);
      assert.ok(k >= 1 && k < 1.5, `${JSON.stringify(m)}: ${k}`);
      for (let dt = 0; dt <= 3000; dt += 25) {
        const p = M.moved(m, dt);
        assert.ok(filled(p.r, Math.exp(p.l) * k, m.px, m.py, aspect), `${JSON.stringify(m)} after ${dt} ms (${aspect.toFixed(2)}): a corner is empty`);
      }
    }
  }
  assert.equal(M.fill(null), 1);
  assert.equal(M.fill({ r0: 0, l0: 0.01, vr: 0, vl: 0.0001, period: 370, px: 0.5, py: 0.5 }), 1, 'only zooming in: as it is');
  // the scale hardly changes from one picture to the next while the dream turns evenly – nothing pumps
  let st = null, t = 0;
  const fills = [];
  for (let i = 0; i < 40; i++) {
    st = M.arrive(st, { r: -1.3 * i, l: 0.008 * i }, t, 370); t += 370;
    const rec = M.record(st, 1, 0.5, 0.5);
    if (i > 6 && rec) fills.push(M.fill(rec, 16 / 9));
  }
  assert.ok(Math.max(...fills) - Math.min(...fills) < 0.005, `the fill changes by ${Math.max(...fills) - Math.min(...fills)}`);
});

// #356 (acceptance): the drift and the music change the turning from picture to picture, and with it each picture's
// fill – shown one by one, the stage pulsed with every new picture (about 4 % at 4–5 pictures per second). A new picture
// starts at the fill the stage had and settles slowly to its own need, never below it.
test('the fill does not pulse when the turning changes from picture to picture', () => {
  assert.equal(M.settle(undefined, 1.1, 0), 1.1, 'the first picture: its own need');
  assert.equal(M.settle(1.05, 1.1, 0), 1.1, 'a larger need is taken at once (the corners stay filled)');
  assert.equal(M.settle(1.2, 1.1, 0), 1.2, 'it starts where the stage was');
  assert.ok(M.settle(1.2, 1.1, M.SETTLE_MS * 5) - 1.1 < 0.001, 'and settles to its need');
  const aspect = 704 / 384;
  let st = null, t = 0, r = 0, shown = null, steps = [], raw = [], last = null;
  for (let i = 0; i < 200; i++) {
    r -= 3 * (0.6 + 0.4 * Math.sin(i * 0.9));                 // rotation 3° with the drift swinging it
    st = M.arrive(st, { r, l: 0.01 * i }, t, 217); t += 217;
    const rec = M.record(st, 1, 0.5, 0.5);
    if (!rec) continue;
    const need = M.fill(rec, aspect), start = M.settle(shown, need, 0);
    if (i > 20) { steps.push(Math.abs(start - shown)); raw.push(Math.abs(need - last)); }
    for (let dt = 0; dt <= 217; dt += 31) {                    // filled all the time
      const p = M.moved(rec, dt);
      assert.ok(filled(p.r, Math.exp(p.l) * M.settle(start, need, dt), rec.px, rec.py, aspect), `picture ${i} after ${dt} ms: a corner is empty`);
    }
    shown = M.settle(start, need, 217); last = need;
  }
  const mean = a => a.reduce((x, y) => x + y, 0) / a.length;
  assert.ok(mean(raw) > 0.02, `one scale per picture alone jumps (${mean(raw).toFixed(4)})`);
  assert.ok(mean(steps) < 0.006, `settled, a new picture changes the scale by ${mean(steps).toFixed(4)} on average`);
});

// #363: the zoom pull's end pulls into a tunnel – steeper above TUNNEL_FROM, small values as they were
test('the zoom pull grows steeply at its end, small values stay as they are', () => {
  for (const z of [-0.04, -0.01, 0, 0.008, 0.02, 0.04]) assert.equal(M.pull(z), z);
  assert.ok(Math.abs(M.pull(0.06) - M.TUNNEL_TOP) < 1e-12, 'the end: the tunnel');
  assert.ok(M.pull(0.07) === M.pull(0.06), 'not beyond the end');
  let last = M.pull(0.04);
  for (let z = 0.0405; z <= 0.06; z += 0.0005) { const p = M.pull(z); assert.ok(p > last, 'rises'); last = p; }
  const slope = (M.pull(0.0401) - M.pull(0.04)) / 0.0001;
  assert.ok(Math.abs(slope - 1) < 0.05, `no kink where it begins (${slope})`);
  assert.ok(Math.log(1 + M.pull(0.06)) / Math.log(1.06) > 2.3, 'about two and a half times as fast at the end');
});
