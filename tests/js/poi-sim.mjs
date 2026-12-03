// #284: a simulated poi spinner for the poi tests – the two glowing poi heads as the Fire/LED detection hands them
// on (static/motion.js: the spots in the picture with their colour, the same spots as the stream's two "hands"), and
// the StickS3 on the poi arm (its gyroscope as the sensor input hands it to the stream). Invented movement only: no
// camera, no recording, no person. Patterns: circles in the wall plane, a change of direction, a change of plane (the
// circle turned edge-on: a line), flowers (antispin: the poi turn against the hand's circle), a weave (a lying eight),
// both poi in one or in two colours, colour changes, a quick rainbow, short dropouts (behind the body), a resting stick.
import { rng } from './dance-sim.mjs';

const ASPECT = 16 / 9;
const TAU = 2 * Math.PI;
const gauss = r => Math.sqrt(-2 * Math.log(Math.max(1e-9, r()))) * Math.cos(TAU * r());

// where a poi head is at t, relative to the performer's middle, in picture heights (y down) – per pattern.
// o: {f (turns a second), R (tether length), dir (+1 against the clock as the camera sees it, −1 with it), side (−1
// left poi, +1 right), t0 (when a change happens)}
export const PATTERNS = {
  // both poi circle face-on (the wall plane), each beside the body
  circles: (t, o) => circle(t, o, o.dir),
  // the direction turns round at t0
  reverse: (t, o) => circle(t, o, t < o.t0 ? o.dir : -o.dir),
  // the direction turns round at t0 and back again `gap` seconds later
  twice: (t, o) => circle(t, o, t < o.t0 || t >= o.t0 + o.gap ? o.dir : -o.dir),
  // the plane turns at t0: the same circle seen edge-on – an upright line (the wheel plane)
  plane: (t, o) => {
    const [x, y] = circle(t, o, o.dir);
    return t < o.t0 ? [x, y] : [o.side * 0.32 + 0.02 * Math.sin(TAU * o.f * t), y];
  },
  // antispin flower: the hand circles slowly one way, the poi three times as fast the other way – four petals
  flower: (t, o) => {
    const a = TAU * o.f / 3 * t * o.dir, b = -TAU * o.f * t * o.dir;
    return [o.side * 0.3 + 0.1 * Math.cos(a) + o.R * Math.cos(b), -0.05 - 0.1 * Math.sin(a) - o.R * Math.sin(b)];
  },
  // a weave: each poi draws a lying eight in front of the body
  weave: (t, o) => {
    const a = TAU * o.f / 2 * t;
    return [o.side * 0.05 + 0.32 * Math.sin(a), -0.05 + 0.14 * Math.sin(2 * a) * o.dir];
  },
};
function circle(t, o, dir) {
  const a = TAU * o.f * t * dir;
  // y runs down in the picture: against the clock as seen is +a with y flipped
  return [o.side * 0.3 + o.R * Math.cos(a), -0.05 - o.R * Math.sin(a)];
}

// a colour programme: (t, side) → [r, g, b] 0 … 255, the poi's LEDs at full brightness
export const COLOURS = {
  red: () => [255, 20, 30],
  blue: () => [20, 60, 255],
  // the left poi red, the right one blue – the eye mixes a purple
  pair: (t, side) => (side < 0 ? [255, 20, 30] : [20, 60, 255]),
  // red, then green from t0 on
  change: (t, side, o) => (t < o.t0 ? [255, 20, 30] : [30, 255, 60]),
  // a pattern that runs through the rainbow ten times a second (one colour per strip): no clear change
  rainbow: t => hsv((t * 10 % 1) * 360),
  white: () => [255, 255, 255],
};
function hsv(h) {
  const f = n => { const k = (n + h / 60) % 6; return Math.round(255 * (1 - Math.max(0, Math.min(k, 4 - k, 1)))); };
  return [f(5), f(3), f(1)];
}

// The frames of a session: {t, lights, input}. lights: what poi.js gets (the spots in the picture); input: what the
// stream (dance.js) gets – the spots as the two hands, and the stick's gyroscope. opts: pattern, colours, seconds, fps,
// f (turns a second), R, dir, t0, gap (the pattern "twice"), at ([x, y] of the performer in the picture), poi (1 or 2), stick ('arm': it turns
// with the poi | 'rest': it lies still | null: none), stickSign (which way its axis lies against the camera),
// drop ([[from, to], …]: seconds the camera sees no poi), jitter (picture heights), seed.
export function session(opts = {}) {
  const { pattern = 'circles', colours = 'red', seconds = 8, fps = 30, f = 1.5, R = 0.16, dir = 1, t0 = 4, gap = 1.2, at = [0.5, 0.55],
    poi = 2, stick = null, stickSign = -1, drop = [], jitter = 0.002, seed = 1, white = 0.3 } = opts;
  const rnd = rng(seed), band = rng(seed + 7919), out = [], fn = PATTERNS[pattern], col = COLOURS[colours];
  const sides = poi === 2 ? [-1, 1] : [1];
  for (let i = 0; i < seconds * fps; i++) {
    const t = i / fps, gone = drop.some(([a, b]) => t >= a && t < b), lights = [];
    if (!gone) for (const side of sides) {
      const [u, v] = fn(t, { f, R, dir, side, t0, gap }), x = at[0] + u / ASPECT + jitter * gauss(rnd), y = at[1] + v + jitter * gauss(rnd);
      // the camera: the LED core clips to white, so a spot's pixels are part colour, part white
      const c = col(t, side, { t0 }).map(k => Math.round(k * (1 - white) + 255 * white));
      lights.push({ x, y, a: 0.012, rgb: c, len: 0, ang: 0 });
    }
    lights.sort((p, q) => p.x - q.x);
    // the stream's input as motion.js builds it in the light mode: the spots as hands (no body), dark room
    const hand = l => (l ? { x: l.x, y: l.y, c: 0.6, src: 'light' } : null);
    const hands = poi === 2 ? { l: hand(lights[0]), r: hand(lights[1]) } : { l: null, r: hand(lights[0]) };
    let sensor = null;
    if (stick) {
      // the arm turns with the poi it carries (rad/s about the axis the band lies along), plus the band's own tremble
      const way = (pattern === 'reverse' && t >= t0) || (pattern === 'twice' && t >= t0 && t < t0 + gap) ? -dir : dir;
      const w = stick === 'arm' ? stickSign * way * TAU * f : 0;
      sensor = { g: [0.05 * gauss(band), 0.05 * gauss(band), w + 0.08 * gauss(band)], age: 0 };   // (its own random numbers: the poi move the same with and without it)
    }
    out.push({ t, lights, input: { t, hands, body: null, dark: true, aspect: ASPECT, sensor } });
  }
  return out;
}

// plays a session through a fresh stream (dance.js) and poi (poi.js); returns per frame the record poi.js gave
export function play(D, Poi, frames) {
  const dance = D.create(), poi = Poi.create();
  return frames.map(fr => poi.step(dance.step(fr.input), fr.lights));
}
