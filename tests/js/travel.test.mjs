// #351: the camera that travels through a still picture (static/travel.js) – only numbers, no browser, no picture.
// Run: node --test tests/js/travel.test.mjs   (the CI runs it too)
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { test } from 'node:test';

const T = createRequire(import.meta.url)('../../static/travel.js');
const FACE = [0.3, 0.35, 0.06, 0.08], NEAR = [0.72, 0.6];

// runs a camera for `secs` at `fps` frames a second; returns every frame's camera
function run(travel, { secs, fps = 60, zoom = 0.008, rot = 0, spots, sharp }) {
  const out = [];
  for (let i = 0; i < secs * fps; i++) out.push(travel.step({ dt: 1000 / fps, zoom, rot, spots, sharp }));
  return out;
}

test('the interesting places: faces first, then what is near, and somewhere to go in every picture', () => {
  const s = T.spots(NEAR, [[0.5, 0.5, 0.02, 0.03], FACE]);
  assert.equal(s[0].kind, 'face'); assert.deepEqual([s[0].x, s[0].y], [0.3, 0.35]);   // the larger face first
  assert.equal(s[1].kind, 'face');
  assert.ok(s.some(p => p.kind === 'near' && p.x === 0.72));
  assert.ok(s.filter(p => p.kind === 'third').length >= 2);
  for (const p of s) assert.ok(p.x >= 0.08 && p.x <= 0.92 && p.y >= 0.08 && p.y <= 0.92 && p.w > 0 && p.w <= 1);
  for (const a of s) for (const b of s) if (a !== b) assert.ok(Math.hypot(a.x - b.x, a.y - b.y) >= 0.1);   // never two at one place
  assert.ok(T.spots().length >= 4);                    // a picture without a map: the thirds
  assert.ok(T.spots([0.5, 0.5], []).every(p => p.kind === 'third'));   // depth.py's "nothing stands out"
});

test('a depth grid adds what stands out of its surroundings', () => {
  const w = 30, h = 18, data = new Float32Array(w * h).fill(0.2);
  for (let y = 12; y < 17; y++) for (let x = 23; x < 29; x++) data[y * w + x] = 1;   // something near at the bottom right
  const s = T.spots(null, [], { w, h, data });
  const near = s.find(p => p.kind === 'near');
  assert.ok(near && near.x > 0.75 && near.y > 0.7, JSON.stringify(s));
});

test('zoom pull goes into the most interesting place first and reaches it', () => {
  const t = T.create();
  const spots = t.spots(NEAR, [FACE]);
  const cams = run(t, { secs: 60, zoom: 0.03, spots });
  const deepest = cams.findIndex(c => c.deep >= 0.97);
  assert.ok(deepest > 0, 'the camera arrives');
  const c = cams[deepest];
  assert.ok(Math.hypot(c.x - FACE[0], c.y - FACE[1]) < 0.02, `at the face: ${JSON.stringify(c)}`);
  // a face stays a face: never closer than a share of the frame
  assert.ok(Math.max(...cams.map(k => k.scale)) <= 0.42 / (2 * 0.08) + 1e-6);
});

test('it glides from place to place, not only in and out', () => {
  const t = T.create({ seed: 7 });
  const cams = run(t, { secs: 150, zoom: 0.03, spots: t.spots(NEAR, [FACE]) });
  const places = new Set(cams.filter(c => c.deep >= 0.97).map(c => `${c.x.toFixed(2)},${c.y.toFixed(2)}`));
  assert.ok(places.size >= 3, [...places].join(' '));
  // gliding: the place changes while the camera is well inside the picture
  const sideways = cams.slice(1).filter((c, i) => c.scale > 1.2 && Math.hypot(c.x - cams[i].x, c.y - cams[i].y) > 1e-4).length;
  assert.ok(sideways > 60 * 10, `${sideways} frames sideways`);
  // and now and then out to the whole picture
  assert.ok(cams.some(c => c.scale < 1.01) && cams.slice(60 * 20).some(c => c.scale < 1.01));
});

test('it never jumps', () => {
  const t = T.create({ seed: 3 });
  const cams = run(t, { secs: 120, zoom: 0.06, rot: 3, spots: t.spots(NEAR, [FACE]) });
  for (let i = 1; i < cams.length; i++) {
    const a = cams[i - 1], b = cams[i];
    assert.ok(Math.abs(b.x - a.x) < 0.01 && Math.abs(b.y - a.y) < 0.01, `frame ${i}`);
    assert.ok(Math.abs(Math.log(b.scale / a.scale)) < 0.02 && Math.abs(b.turn - a.turn) < 0.5, `frame ${i}`);
  }
});

test('zoom pull says how fast and how close – per second, whatever the frame rate', () => {
  const arrive = zoom => { const t = T.create(); const c = run(t, { secs: 120, zoom, spots: t.spots(NEAR, []) }); return c.findIndex(k => k.deep >= 0.97); };
  const slow = arrive(0.008), fast = arrive(0.05);
  assert.ok(slow > 0 && fast > 0 && fast * 3 < slow, `${fast} vs ${slow}`);
  assert.ok(T.closest(0.05) > T.closest(0.008));
  const at = fps => { const t = T.create(); return run(t, { secs: 10, fps, zoom: 0.02, spots: t.spots(NEAR, []) }).pop(); };
  const a = at(60), b = at(4);
  assert.ok(Math.abs(Math.log(a.scale / b.scale)) < 0.01 && Math.abs(a.x - b.x) < 0.01, `${JSON.stringify(a)} ${JSON.stringify(b)}`);
});

test('0 lets the picture stand where it is', () => {
  const t = T.create();
  const spots = t.spots(NEAR, [FACE]);
  run(t, { secs: 8, zoom: 0.03, spots });
  const before = t.last, cams = run(t, { secs: 10, zoom: 0, spots });
  for (const c of cams) assert.deepEqual([c.x, c.y, c.scale], [before.x, before.y, before.scale]);
  assert.ok(before.scale > 1.05);
});

test('a negative zoom pull goes out – and dissolves over to the next place', () => {
  const t = T.create({ seed: 5 });
  const spots = t.spots(NEAR, [FACE]);
  run(t, { secs: 30, zoom: 0.03, spots });                // somewhere inside
  const cams = run(t, { secs: 120, zoom: -0.03, spots });
  let out = 0, inn = 0;
  for (let i = 1; i < cams.length; i++) { if (cams[i].cut) continue; const d = Math.log(cams[i].scale / cams[i - 1].scale); if (d < 0) out -= d; else inn += d; }
  assert.ok(out > 1 && inn < 0.05 * out, `out ${out} in ${inn}`);
  const cuts = cams.filter(c => c.cut);
  assert.ok(cuts.length >= 2 && cuts.every(c => c.scale > 1.3), `${cuts.length} cuts`);
  assert.ok(cams.filter(c => c.scale < 1.01).length > 0);   // out to the whole picture each time
  assert.ok(cams.every(c => c.scale >= 1));
});

test('rotation sways the camera both ways, never further than TURN_MAX', () => {
  const t = T.create();
  const cams = run(t, { secs: 60, zoom: 0, rot: 3 });
  const turns = cams.map(c => c.turn);
  assert.ok(Math.max(...turns) > 10 && Math.min(...turns) < -10);
  assert.ok(turns.every(x => Math.abs(x) <= T.TURN_MAX + 1e-6));
  const calm = T.create(), small = run(calm, { secs: 60, rot: 0.2 }).map(c => Math.abs(c.turn));
  assert.ok(Math.max(...small) > 0.5 && Math.max(...small) < 2.5);
  assert.ok(run(T.create(), { secs: 5, rot: 0 }).every(c => c.turn === 0));
});

test('reset: a new picture starts whole, and the camera goes on from there', () => {
  const t = T.create();
  const spots = t.spots(NEAR, [FACE]);
  run(t, { secs: 40, zoom: 0.03, spots });
  const spot = t.spot, r = t.reset(spot);
  assert.deepEqual([r.x, r.y, r.scale, r.deep], [0.5, 0.5, 1, 0]);
  assert.equal(t.from, spot); assert.equal(t.spot, null);
  const next = run(t, { secs: 1, zoom: 0.03, spots: t.spots([0.2, 0.8], []) });
  assert.ok(next[next.length - 1].scale > 1 && next.every((c, i) => !i || c.scale >= next[i - 1].scale));
  assert.ok(t.spot && t.spot.x === 0.2);
});

test('place: the frame never shows past the picture, also turned', () => {
  for (const [w, h, iw, ih] of [[896, 512, 1200, 800], [512, 512, 600, 900], [896, 512, 512, 512]]) {
    for (const c of [{ x: 0, y: 0, scale: 1, turn: 0 }, { x: 1, y: 1, scale: 1.3, turn: 15 }, { x: 0.1, y: 0.9, scale: 2.5, turn: -18 }, { x: 0.5, y: 0.5, scale: 1, turn: 18 }]) {
      const p = T.place(c, w, h, iw, ih), m = T.matrix(p, w, h);
      // the frame's corners, back into the picture's pixels
      const det = m[0] * m[3] - m[1] * m[2];
      for (const [sx, sy] of [[0, 0], [w, 0], [0, h], [w, h]]) {
        const dx = sx - m[4], dy = sy - m[5], px = (m[3] * dx - m[2] * dy) / det, py = (-m[1] * dx + m[0] * dy) / det;
        assert.ok(px >= -0.5 && px <= p.dw + 0.5 && py >= -0.5 && py <= p.dh + 0.5, `${JSON.stringify(c)} ${w}x${h}: ${px},${py}`);
      }
    }
  }
  const whole = T.place({ x: 0.5, y: 0.5, scale: 1, turn: 0 }, 896, 512, 1200, 800), m = T.matrix(whole, 896, 512);
  assert.ok(Math.abs(m[0] - 1) < 1e-9 && Math.abs(m[4] - (896 - whole.dw) / 2) < 1e-6);   // the whole picture: as the stage covers it
});

test('between: the dream drawn under one camera lands where the next one shows the same place', () => {
  const w = 896, h = 512, a = T.place({ x: 0.4, y: 0.5, scale: 1.4, turn: 5 }, w, h, 1200, 800), b = T.place({ x: 0.45, y: 0.47, scale: 1.6, turn: 7 }, w, h, 1200, 800);
  const A = T.matrix(a, w, h), B = T.matrix(b, w, h), M = T.between(a, b, w, h);
  const ap = (m, x, y) => [m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5]];
  for (const [x, y] of [[100, 100], [600, 400], [900, 50]]) {
    const [sx, sy] = ap(A, x, y), [tx, ty] = ap(M, sx, sy), [bx, by] = ap(B, x, y);
    assert.ok(Math.abs(tx - bx) < 1e-6 && Math.abs(ty - by) < 1e-6);
  }
});

test('warp: near things come closer, the middle stays, no hole opens', () => {
  const w = 64, h = 40, rgba = new Uint8ClampedArray(w * h * 4);
  for (let i = 0; i < w * h; i++) { rgba[i * 4] = i % 251; rgba[i * 4 + 1] = (i >> 3) % 251; rgba[i * 4 + 2] = 7; rgba[i * 4 + 3] = 255; }
  // a mark at (48, 20) on a near patch; the rest far
  const gw = 16, gh = 10, near = new Float32Array(gw * gh);
  for (let y = 2; y < 8; y++) for (let x = 9; x < 16; x++) near[y * gw + x] = 1;
  rgba.set([255, 255, 255, 255], (20 * w + 48) * 4);
  const flat = T.warp(rgba, w, h, null, 0, 0, 2);
  assert.deepEqual(flat, rgba);                          // without a map: the picture as it is
  const out = T.warp(rgba, w, h, near, gw, gh, 2);
  const at = (x, y) => [...out.slice((y * w + x) * 4, (y * w + x) * 4 + 4)];
  assert.deepEqual(at(w / 2, h / 2), [...rgba.slice((h / 2 * w + w / 2) * 4, (h / 2 * w + w / 2) * 4 + 4)]);   // the middle stays
  let wx = -1;
  for (let x = 0; x < w; x++) if (at(x, 20).join() === '255,255,255,255') wx = Math.max(wx, x);
  assert.ok(wx > 48, `the near mark moved outwards: ${wx}`);
  for (let i = 3; i < out.length; i += 4) assert.equal(out[i], 255);   // every pixel taken from the frame
  // the far part of the frame keeps its place
  assert.deepEqual(at(5, 30), [...rgba.slice((30 * w + 5) * 4, (30 * w + 5) * 4 + 4)]);
});

test('moved: whether the source\'s own map still fits the frame', () => {
  assert.equal(T.moved({ x: 0.5, y: 0.5, scale: 1, turn: 0 }), false);
  assert.equal(T.moved({ x: 0.5, y: 0.5, scale: 1.2, turn: 0 }), true);
  assert.equal(T.moved(null), false);
});

test('sharp: never closer than the picture holds sharply', () => {
  const t = T.create(), spots = t.spots(NEAR, []);
  const most = T.sharpest(768, 768, 768, 768);
  assert.equal(most, 2);
  const cams = run(t, { secs: 90, zoom: 0.06, spots, sharp: most });
  assert.ok(Math.max(...cams.map(c => c.scale)) <= 2 + 1e-6);
  assert.ok(cams.some(c => c.deep >= 0.97), 'it still arrives');
  assert.ok(T.sharpest(896, 512, 4000, 3000) > 3);       // a large picture: as close as the pull says
});

test('round: counts the pictures, so a dream of the picture before is known', () => {
  const t = T.create(), r = t.round;
  t.reset(); assert.equal(t.round, r + 1);
});

// what catches the eye in the picture itself
const picture = (w, h, paint) => { const data = new Uint8ClampedArray(w * h * 4); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const [r, g, b] = paint(x / w, y / h, x, y); data.set([r, g, b, 255], (y * w + x) * 4); } return { w, h, data }; };
test('the camera goes to what catches the eye: a thing of its own colour – not to an empty sky, not to fine texture', () => {
  // a plain dark sky, a red lantern up on the right, a yellow thing down on the left – and fine black-and-white
  // texture (twigs, waves) along the bottom, which is no place to go
  const look = picture(48, 27, (u, v, x, y) => Math.hypot(u - 0.75, v - 0.3) < 0.09 ? [250, 60, 30] : (Math.hypot(u - 0.25, v - 0.6) < 0.09 ? [240, 210, 40] : (v > 0.85 ? ((x + y) % 2 ? [70, 74, 90] : [0, 0, 10]) : [20, 24, 40])));
  const eye = T.salient(look);
  assert.ok(eye.length >= 2 && eye.length <= 4, `two things stand out (${eye.length})`);
  const close = (p, x, y) => Math.hypot(p.x - x, p.y - y) < 0.12;
  assert.ok(eye.length === 2 && eye.some(p => close(p, 0.75, 0.3)) && eye.some(p => close(p, 0.25, 0.6)), JSON.stringify(eye));
  assert.equal(eye[0].v, 1); for (let i = 1; i < eye.length; i++) assert.ok(eye[i].v <= eye[i - 1].v && eye[i].v >= 0.45);
  for (let i = 0; i < eye.length; i++) for (let j = 0; j < i; j++) assert.ok(Math.hypot(eye[i].x - eye[j].x, eye[i].y - eye[j].y) >= 0.26, 'no two close to each other');
  // the places of the picture: those first, the thirds hardly ever
  const s = T.spots(null, [], null, look);
  assert.deepEqual(s.slice(0, eye.length).map(p => p.kind), eye.map(() => 'detail'));
  assert.ok(!s.some(p => p.kind === 'third'), 'no thirds beside them');
  // a face still comes first; what is merely near counts less than what catches the eye
  const all = T.spots([0.5, 0.9], [FACE], null, look);
  assert.equal(all[0].kind, 'face'); assert.equal(all[1].kind, 'detail');
  assert.ok(all.find(p => p.kind === 'near').w < all[1].w);
  // where the camera goes in two minutes: nearly always to one of the two things
  const t = T.create({ seed: 7 }), cams = run(t, { secs: 150, zoom: 0.04, spots: t.spots(null, [], null, look) });
  const deepAt = cams.filter(c => c.deep > 0.9), good = deepAt.filter(c => close(c, 0.75, 0.3) || close(c, 0.25, 0.6));
  assert.ok(deepAt.length > 100 && good.length === deepAt.length, `${good.length} of ${deepAt.length} deep frames at one of them`);
});

test('a picture all alike, or none: nothing catches the eye, the thirds lead as before', () => {
  assert.deepEqual(T.salient(picture(48, 27, () => [90, 90, 90])), []);
  assert.deepEqual(T.salient(null), []); assert.deepEqual(T.salient({ w: 2, h: 2, data: new Uint8ClampedArray(16) }), []);
  assert.deepEqual(T.spots(null, [], null, picture(48, 27, () => [90, 90, 90])), T.spots());
  // one thing alone: it first, the thirds beside it count less than without it
  const one = T.spots(null, [], null, picture(48, 27, (u, v) => Math.hypot(u - 0.6, v - 0.5) < 0.1 ? [250, 60, 30] : [20, 24, 40]));
  assert.equal(one[0].kind, 'detail'); assert.ok(Math.hypot(one[0].x - 0.6, one[0].y - 0.5) < 0.08);
  assert.ok(one.length > 1 && one.slice(1).every(p => p.kind === 'third' && p.w < 0.15));
});
