// A synthetic dancer for the dance tests (#235): trajectories of the two hands and the body in the camera picture,
// with variation in size, tempo, place, body size and jitter – and the things that are no dance (walking, waving,
// talking hands). No camera, no model: the numbers the detection would hand to static/dance.js.
export function rng(seed) { let s = seed >>> 0; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }
const gauss = r => Math.sqrt(-2 * Math.log(Math.max(1e-9, r()))) * Math.cos(2 * Math.PI * r());
const ASPECT = 16 / 9;

// each: (t, {f: repetitions a second, k: size}, rnd-free) → {l: [u, v], r: [u, v]} in shoulder widths, v up
export const MOVES = {
  throw: (t, { f, k }) => { const s = Math.sin(2 * Math.PI * f * t); return { l: [0.7, 0.3 + 0.9 * k * s], r: [-0.7, 0.3 + 0.9 * k * s] }; },
  accordion: (t, { f, k }) => { const s = Math.sin(2 * Math.PI * f * t); return { l: [1.0 + 0.6 * k * s, -0.2], r: [-1.0 - 0.6 * k * s, -0.2] }; },
  push: (t, { f, k }) => { const s = Math.sin(2 * Math.PI * f * t); return { l: [0.6 + 0.8 * k * s, 0.1], r: [-0.6 + 0.8 * k * s, 0.1] }; },
  circle: (t, { f, k }) => { const a = 2 * Math.PI * f * t; return { l: [0.7, -1.3], r: [-0.8 + 0.6 * k * Math.cos(a), 0.2 + 0.6 * k * Math.sin(a)] }; },
  wave: (t, { f, k }) => { const s = Math.sin(2 * Math.PI * f * t); return { l: [0.9, 0.9 * k * s], r: [-0.9, -0.9 * k * s] }; },
};
export const NOT_MOVES = {
  stand: () => ({ l: [0.6, -1.4], r: [-0.6, -1.4] }),
  // arms swing a little against each other; the body crosses the picture and bobs
  walk: (t) => { const s = Math.sin(2 * Math.PI * 0.9 * t); return { l: [0.6 + 0.14 * s, -1.4 + 0.04 * Math.abs(s)], r: [-0.6 + 0.14 * s, -1.4 + 0.04 * Math.abs(s)],
    body: [0.2 * Math.sin(2 * Math.PI * t / 8), 0.01 * Math.sin(2 * Math.PI * 1.8 * t)] }; },
  hello: (t) => ({ l: [0.6, -1.4], r: [-0.9 + 0.35 * Math.sin(2 * Math.PI * 2.5 * t), 1.0] }),
  // talking hands: small, never the same twice
  talk: (t, _, ph) => ({ l: [0.5 + 0.18 * Math.sin(1.9 * t + ph) + 0.1 * Math.sin(4.7 * t), -0.4 + 0.15 * Math.sin(2.7 * t + 2 * ph) + 0.08 * Math.sin(6.1 * t)],
    r: [-0.5 + 0.16 * Math.sin(2.3 * t + 3 * ph) + 0.09 * Math.sin(5.3 * t), -0.4 + 0.17 * Math.sin(3.1 * t + ph) + 0.07 * Math.sin(7.3 * t + ph)] }),
  // one arm goes up once and stays
  reach: (t) => ({ l: [0.6, -1.4], r: [-0.7, -1.4 + 2.6 / (1 + Math.exp(-(t - 3) * 6))] }),
  // the whole body sways, the arms hang
  sway: (t) => ({ l: [0.6, -1.4], r: [-0.6, -1.4], body: [0.05 * Math.sin(2 * Math.PI * 1.0 * t), 0] }),
  // #279: both arms raised slowly over the head and held – a stretch, no throw (a cheer, fast, is one: SINGLES)
  stretch: (t) => { const up = 2.4 / (1 + Math.exp(-(t - 3) * 1.5)); return { l: [0.7, -1.3 + up], r: [-0.7, -1.3 + up] }; },
  // one hand goes up to the head and scratches there, the other hangs
  scratch: (t) => { const up = 2.2 / (1 + Math.exp(-(t - 2) * 8)), s = t > 2.4 ? 0.08 * Math.sin(2 * Math.PI * 4 * t) : 0;
    return { l: [0.6, -1.4], r: [-0.6 + 0.4 * up / 2.2 + s, -1.4 + up + s] }; },
  // a shrug: both hands come up a little, quickly, and fall back, again and again while talking
  shrug: (t) => { const x = (t % 2.5) / 2.5, up = x < 0.08 ? x / 0.08 : x < 0.3 ? 1 : Math.max(0, 1 - (x - 0.3) / 0.2); return { l: [0.5 + 0.2 * up, -0.7 + 0.45 * up], r: [-0.5 - 0.2 * up, -0.7 + 0.45 * up] }; },
  // clapping in front of the chest, a few times a second
  clap: (t) => { const o = 0.15 + 0.35 * (0.5 + 0.5 * Math.sin(2 * Math.PI * 2.2 * t)); return { l: [o, -0.3], r: [-o, -0.3] }; },
};

// #279: single accents – one stroke of both hands that starts at `start` seconds and covers `way` shoulder widths in `dur`
// seconds (a smooth start and stop), then stays; with `every` the stroke comes again every that many seconds (back
// slowly in between). way: for the throw the hands' rise, for the push their shift sideways, for the opening how much
// further apart they get.
const stroke = (t, { start = 1.5, dur = 0.3, every = 0 }) => {
  let x = t - start;
  if (every && x > 0) { x %= every; const back = every - dur - 0.25; if (x > dur + 0.25) return Math.max(0, 1 - (x - dur - 0.25) / (0.8 * back)); }
  return x <= 0 ? 0 : x >= dur ? 1 : (1 - Math.cos(Math.PI * x / dur)) / 2;
};
export const SINGLES = {
  // from `low` up (the hips: -1.3, the waist: -0.6); a throw ends with the hands above the shoulders
  throwOnce: (t, o) => { const p = (o.way || 2) * stroke(t, o), v = (o.low ?? -1.3) + p; return { l: [0.7 - 0.2 * p / 2.6, v], r: [-0.7 + 0.2 * p / 2.6, v] }; },
  // both hands in front of the chest, pushed to the picture's right together
  pushOnce: (t, o) => { const p = (o.way || 1.6) * stroke(t, o); return { l: [0.4 + p, -0.2], r: [-0.4 + p, -0.2] }; },
  // the hands together in front, flung wide open
  openOnce: (t, o) => { const p = (o.way || 2.2) * stroke(t, o) / 2; return { l: [0.4 + p, -0.3 + 0.1 * p], r: [-0.4 - p, -0.3 + 0.1 * p] }; },
  // #279: half a circle with the right hand – no circle (a circle is two or three of them)
  halfCircle: (t, o) => { const a = Math.PI * stroke(t, { ...o, dur: o.dur || 0.5 }); return { l: [0.7, -1.3], r: [-0.8 + 0.6 * Math.cos(a), 0.2 + 0.6 * Math.sin(a)] }; },
  // one stroke of a wave: the left hand up, the right down, once
  halfWave: (t, o) => { const p = 0.9 * (2 * stroke(t, o) - 1); return { l: [0.9, p], r: [-0.9, -p] }; },
};
// the gesture each single stroke is (the last two are none)
export const SINGLE_OF = { throwOnce: 'throw', pushOnce: 'push', openOnce: 'accordion', halfCircle: null, halfWave: null };

// #236: moves a dancer might teach – none of them is a built-in gesture
export const OWN_MOVES = {
  // the right hand draws a lying eight, the left hangs
  eight: (t, { f, k }) => { const a = 2 * Math.PI * f * t; return { l: [0.6, -1.3], r: [-0.9 + 0.55 * k * Math.sin(a), 0.3 + 0.4 * k * Math.sin(2 * a)] }; },
  // both hands go up and down, the right a quarter of a repetition behind the left
  drum: (t, { f, k }) => { const a = 2 * Math.PI * f * t; return { l: [0.7, 0.1 + 0.55 * k * Math.sin(a)], r: [-0.7, 0.1 + 0.55 * k * Math.sin(a - Math.PI / 2)] }; },
  // the right arm swings over the head like a pendulum hung upside down, the left hangs
  arc: (t, { f, k }) => { const th = 1.0 * k * Math.sin(2 * Math.PI * f * t); return { l: [0.6, -1.3], r: [-0.3 + 0.9 * Math.sin(th), 0.5 + 0.9 * Math.cos(th)] }; },
  // the left hand pushes out to the side and comes back fast (a sawtooth), the right stays at the hip
  saw: (t, { f, k }) => { const x = (f * t) % 1, s = x < 0.75 ? x / 0.75 : (1 - x) / 0.25; return { l: [0.5 + 0.9 * k * s, 0.2 + 0.3 * k * s], r: [-0.5, -0.9] }; },
};

// #266: poses held for measuring a dancer – arms closed in front, wide open, up high
export const POSES = {
  closed: () => ({ l: [0.15, -0.1], r: [-0.15, -0.1] }),
  wide: () => ({ l: [1.8, 0.3], r: [-1.8, 0.3] }),
  up: () => ({ l: [0.5, 1.6], r: [-0.5, 1.6] }),
};

// frames for dance.js: {t, hands, body}. opts: bpm, size, fps, seconds, S (shoulder width in picture heights),
// at ([x, y] of the body), jitter (picture heights), src, only ('l' | 'r': the other hand is not seen), noBody
export function frames(move, opts = {}) {
  const { bpm = 110, size = 1, fps = 30, seconds = 6, S = 0.1, at = [0.5, 0.4], jitter = 0, src = 'pose', only = null, noBody = false, seed = 1, wobble = 0, from = 0 } = opts;
  const rnd = rng(seed), fn = MOVES[move] || OWN_MOVES[move] || NOT_MOVES[move] || POSES[move] || SINGLES[move], out = [], ph = rnd() * 6;
  let warp = 0;
  for (let i = 0; i < seconds * fps; i++) {
    const t = from + i / fps;
    warp += wobble * gauss(rnd) / fps;                 // the tempo wanders a little
    const m = fn(i / fps + warp, SINGLES[move] ? opts : { f: bpm / 60, k: size }, ph), b = m.body || [0, 0];
    const bx = at[0] + b[0], by = at[1] + b[1];
    const pt = ([u, v]) => ({ x: bx + (u * S) / ASPECT + jitter * gauss(rnd), y: by - v * S + jitter * gauss(rnd), c: 0.9, src });
    const hands = { l: only === 'r' ? null : pt(m.l), r: only === 'l' ? null : pt(m.r) };
    out.push({ t, hands, body: noBody ? null : { x: bx + jitter * 0.3 * gauss(rnd), y: by + jitter * 0.3 * gauss(rnd), s: S, c: 0.9 } });
  }
  return out;
}

// plays frames through a detector; returns per frame what it said
export function play(dance, list) { return list.map(f => dance.step(f)); }
// did the gesture come and stay? (on within `within` seconds, then the leading one for most of the rest, no other)
export function verdict(outs, want, within = 3.5) {
  const t0 = outs[0].t, late = outs.filter(o => o.t - t0 >= within);
  const first = outs.find(o => o.gesture === want), share = late.filter(o => o.gesture === want).length / Math.max(1, late.length);
  const other = outs.find(o => o.gesture && o.gesture !== want);
  return { hit: !!first && first.t - t0 <= within && share >= 0.8 && !other, at: first ? first.t - t0 : null, share, other: other ? other.gesture : null };
}

// a hand of 21 points: curl (0 straight … 1 fist) per finger, spread (radians between neighbours), pinch, size, turn
export function hand({ curl = 0, spread = 0.12, pinch = false, size = 1, turn = 0, at = [0.5, 0.5] } = {}) {
  const pts = [[0, 0]], curls = Array.isArray(curl) ? curl : [curl, curl, curl, curl];
  const thumb = pinch ? [[-0.25, 0.3], [-0.3, 0.6], [-0.2, 0.85], [-0.08, 1.02]] : [[-0.3, 0.25], [-0.55, 0.45], [-0.72, 0.62], [-0.85, 0.78]];
  pts.push(...thumb);
  for (let f = 0; f < 4; f++) {
    const base = (1.5 - f) * -0.22, dir = (f - 1.5) * spread + Math.PI / 2, c = curls[f];
    let x = base * -1, y = 1.0 - 0.04 * Math.abs(f - 1), a = dir;
    if (f === 0 && pinch) { pts.push([x, y], [x - 0.08, y + 0.2], [x - 0.2, y + 0.12], [-0.1, 1.04]); continue; }
    pts.push([x, y]);
    for (const len of [0.42, 0.26, 0.2]) { a += c * 1.5; x += len * Math.cos(a); y += len * Math.sin(a); pts.push([x, y]); }
  }
  const co = Math.cos(turn), si = Math.sin(turn);
  return pts.map(([x, y]) => [at[0] + size * 0.08 * (x * co - y * si), at[1] - size * 0.08 * (x * si + y * co)]);
}

// #267: a body in a pose – the pose model's 33 points [{x, y, visibility}] in the picture. squat: 0 upright … 1 deep in
// the knees (the feet stay on the floor, the rest goes down); lean: -1 … 1, the upper body to the picture's left or
// right; arms: 0 hanging … 1 above the head. S: the shoulder width in picture heights; at: where the middle of the
// shoulders is when upright; jitter: picture heights; rnd: the random numbers for it.
export function pose({ squat = 0, lean = 0, arms = 0 } = {}, { S = 0.1, at = [0.5, 0.35], jitter = 0, rnd = Math.random, hidden = [] } = {}) {
  const drop = 1.4 * squat, lift = arms * 2.9;
  // body units, u to the picture's right, v up, measured from where the middle of the shoulders is when upright
  const P = {
    0: [0.8 * lean, 0.6 - drop], 11: [0.5 + 0.6 * lean, 0.15 * lean - drop], 12: [-0.5 + 0.6 * lean, -0.15 * lean - drop],
    13: [0.6 + 0.6 * lean, -0.9 + 0.9 * arms - drop], 14: [-0.6 + 0.6 * lean, -0.9 + 0.9 * arms - drop],
    15: [0.65 + 0.6 * lean - 0.2 * arms, -1.7 + lift - drop], 16: [-0.65 + 0.6 * lean + 0.2 * arms, -1.7 + lift - drop],
    23: [0.35 + 0.2 * lean, -2.3 - drop], 24: [-0.35 + 0.2 * lean, -2.3 - drop],
    25: [0.35 + 0.25 * squat + 0.1 * lean, -3.5 - 0.4 * squat], 26: [-0.35 - 0.25 * squat + 0.1 * lean, -3.5 - 0.4 * squat],
    27: [0.35, -4.7], 28: [-0.35, -4.7],
  };
  const g = () => jitter * Math.sqrt(-2 * Math.log(Math.max(1e-9, rnd()))) * Math.cos(2 * Math.PI * rnd());
  return Array.from({ length: 33 }, (_, i) => {
    const [u, v] = P[i] || P[0];
    return { x: at[0] + (u * S) / ASPECT + g(), y: at[1] - v * S + g(), visibility: hidden.includes(i) ? 0.1 : P[i] ? 0.95 : 0.3 };
  });
}
// frames for dance.js with a body in poses: {t, hands (the wrists), body, pose}. poseAt(t) → the pose's {squat, lean, arms}
export function poseFrames(poseAt, { fps = 30, seconds = 3, from = 0, seed = 1, ...o } = {}) {
  const rnd = rng(seed), out = [];
  for (let i = 0; i < seconds * fps; i++) {
    const t = from + i / fps, lm = pose(poseAt(t), { ...o, rnd });
    const s = Math.hypot((lm[11].x - lm[12].x) * ASPECT, lm[11].y - lm[12].y);
    const hand = j => ({ x: lm[j].x, y: lm[j].y, c: 0.9, src: 'pose' });
    out.push({ t, hands: { l: hand(15), r: hand(16) }, body: { x: (lm[11].x + lm[12].x) / 2, y: (lm[11].y + lm[12].y) / 2, s, c: 0.9 }, pose: lm, aspect: ASPECT });
  }
  return out;
}

// #196: a wristband on the arm over the dancer's frames – its raw acceleration (m/s², with gravity: kind 0) at `rate` a
// second, resting but for a sharp jolt at each time of `jolts` and a softer one at each of `soft` (only a loose tolerance
// takes those), and its gyroscope at rest. Each frame gets the raw values that came since the frame before, on the
// frames' clock, as the stage hands them to the detection (inputs.sensor_dance → `raw`).
export function wristband(list, { jolts = [], soft = [], rate = 50 } = {}) {
  const near = (t, at) => at.some(a => Math.abs(t - a) < 0.03);
  const raw = [];
  const end = list.length ? list[list.length - 1].t : 0, from = list.length ? list[0].t : 0;
  for (let i = 0; from + i / rate <= end; i++) {
    const t = from + i / rate;
    raw.push(near(t, jolts) ? [t, 0, 38, 9.81 + 12, 0] : near(t, soft) ? [t, 0, 25, 9.81 + 8, 0] : [t, 0, 0, 9.81, 0]);
  }
  return list.map((f, i) => ({ ...f, sensor: { g: [0, 0, 0], age: 0.01 },
    raw: raw.filter(r => r[0] > (i ? list[i - 1].t : -Infinity) && r[0] <= f.t).map(r => r.map(x => Math.round(x * 1e4) / 1e4)) }));
}
