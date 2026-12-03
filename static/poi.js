// #284: glowing poi in the dream – their paths and their colours. Pure computation, no DOM, no camera, no model: the
// stage feeds it every camera frame what the Fire/LED detection found (motion.js: the bright spots with the colour of
// their own bright pixels, in the picture) together with the feature stream's record (dance.js: the spots as the two
// hands, their turning, the arm's rotation from a wristband); the Node tests feed it simulated poi sessions the same
// way (tests/js/poi.test.mjs, tests/js/poi-sim.mjs).
//
// A poi's picture exists only in the eye (persistence of vision): the camera sees one strip of its LEDs per frame.
// So Dream reads what the camera can tell – paths and colours –, never which picture runs on the poi. Per frame:
// - the sources of the mapping table (dancemap.js), added to the record like a profile's (flowprofile.js):
//   "poi.swirl" – how the poi turn, −1 … 1 (two turns a second either way): the stream's turning of the spots, kept
//     going by the wristband's rotation while the camera loses them, and sharpened by it while both see them – never
//     weakened by it (a resting arm leaves the camera's turning as it is). It glides (SWIRL_TAU, at most SWIRL_SLEW a
//     second): the effects it turns follow the poi calmly, never frame by frame;
//   "poi.flip" – a soft accent when a poi changes its direction or its plane: it swells in about a tenth of a second to
//     about two thirds and ebbs away over a second or two; one at most every AFTER seconds, a second never stacks;
//   "poi.colour" – how colourful the poi are (0: white or nothing seen … 1: one clear colour);
//   "poi.change" – the same soft accent when their colour changes clearly.
// - `poi`: the colour mix (the spots' colours added up as light adds up in the eye, gently smoothed), the colours of
//   the two largest spots, the strips of this frame (for the light painting: from where each spot was a frame ago to
//   where it is now, in its colour – along its smoothed path, see OFF), what the swirl was read from and the last
//   accent (a change of direction, of plane or of colour).
(function (root) {
  'use strict';
  const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
  const node = typeof module === 'object' && module.exports;
  const P = node ? require('./flowprofile.js') : root.DreamFlowProfile;   // the roundness of a path: one way to read it
  const SOURCES = ['poi.swirl', 'poi.flip', 'poi.colour', 'poi.change'];
  const MAX = 4;                                       // spots followed at once (motion.js finds up to four)
  const NEAR = 0.2;                                    // picture heights: a spot this near to one a frame ago is that one
  const GAP = 0.12;                                    // seconds: a spot lost longer draws no strip to where it is again
  // the swirl: kept this long while neither camera nor wristband says anything, then gone in FADE seconds
  const HOLD = 1.2, FADE = 0.4;
  const STICK = 8 / (2 * Math.PI) / 2;                 // the wristband's −1 … 1 (8 rad/s) on the scale of the turning (2 turns/s)
  const TURNING = 0.15;                                // a poi turns from here on (a quarter of the way to one turn a second)
  // the colour: the mix glides over SLOW seconds; a clear change (the quick mix far from the slow one for CLEAR seconds)
  // is an accent, and the mix then follows in BLEND seconds for a moment
  const SLOW = 1.2, QUICK = 0.12, BLEND = 0.3, CLEAR = 0.15, FAR = 0.45, AGAIN = 1.5;
  const PATH = 0.8;                                    // seconds of a poi's path its plane is read from
  // an accent: the way round or the plane before it held this long at least; one accent at most every AFTER seconds
  const STEADY = 0.8, AFTER = 1.5;
  // an accent's shape: it swells over ATTACK seconds and ebbs away over EBB seconds (to about a third) – no frame jumps
  const ATTACK = 0.12, EBB = 0.6;
  // the swirl the effects get: it follows the one read over SWIRL_TAU seconds, and by at most SWIRL_SLEW a second
  const SWIRL_TAU = 0.5, SWIRL_SLEW = 1.2;
  // a spot's path for the strips runs a frame behind it along a smooth curve near its last four places (bspline), in
  // PIECES short strips a frame; a spot far off where its last step pointed (OFF picture heights, or half a step more
  // than that step) is a new stroke, not a line across
  const OFF = 0.15, PIECES = 3;
  // the point u (0 … 1) of the smoothed path between the middle two of four places (a uniform cubic B-spline): it runs
  // near them, not through them – the jitter of the detection is taken out, a poi's circle stays nearly as large
  function bspline(P, u) {
    const v = 1 - u, b0 = v * v * v / 6, b1 = (3 * u * u * u - 6 * u * u + 4) / 6, b2 = (-3 * u * u * u + 3 * u * u + 3 * u + 1) / 6, b3 = u * u * u / 6;
    return [0, 1].map(i => b0 * P[0][i] + b1 * P[1][i] + b2 * P[2][i] + b3 * P[3][i]);
  }
  const ROUND = 0.35;                                  // a path this round (half a second of it) shows its way round

  // The colour of a spot as light: its pixels' colour scaled to full brightness (0 … 1 per channel), and how colourful.
  function light(rgb) {
    if (!Array.isArray(rgb) || rgb.length < 3 || !rgb.slice(0, 3).every(Number.isFinite)) return null;
    const mx = Math.max(rgb[0], rgb[1], rgb[2]), mn = Math.min(rgb[0], rgb[1], rgb[2]);
    if (!(mx > 0)) return null;
    return { c: [rgb[0] / mx, rgb[1] / mx, rgb[2] / mx], sat: (mx - mn) / mx };
  }
  // Colours added up as the eye adds up light: weighted, then scaled so the brightest channel is full.
  function mix(list) {
    let r = 0, g = 0, b = 0, w = 0;
    for (const { c, w: k } of list) { r += c[0] * k; g += c[1] * k; b += c[2] * k; w += k; }
    if (!(w > 0)) return null;
    const mx = Math.max(r, g, b);
    return mx > 0 ? [r / mx, g / mx, b / mx] : null;
  }
  // an accent's value: it swells towards its kick (set to 1 by the accent, ebbing away) – softly, never a jump
  const swell = (now, kick, dt) => { const v = now + (kick - now) * Math.min(1, dt / ATTACK); return v < 1e-4 && kick < 1e-4 ? 0 : v; };
  // a colour's name, for the pages: the hue as a word (white: hardly any colour)
  const NAMES = [[15, 'red'], [45, 'orange'], [70, 'yellow'], [160, 'green'], [195, 'cyan'], [255, 'blue'], [305, 'violet'], [340, 'pink'], [360, 'red']];
  function colourName(c) {
    if (!Array.isArray(c) || satOf(c) < 0.25) return 'white';
    const [r, g, b] = c, mx = Math.max(r, g, b), d = mx - Math.min(r, g, b);
    const h = ((mx === r ? ((g - b) / d) % 6 : mx === g ? (b - r) / d + 2 : (r - g) / d + 4) * 60 + 360) % 360;
    return NAMES.find(([to]) => h < to)[1];
  }
  const satOf = c => { const mx = Math.max(...c), mn = Math.min(...c); return mx > 0 ? (mx - mn) / mx : 0; };
  // A colour mix as the dream takes it on: the camera sees an LED's core white, so the mix is paler than the poi look –
  // its colourfulness is lifted (0.4 → 0.64, 0.64 → 0.87; white stays white), its hue stays.
  function vivid(c) {
    const s = satOf(c), mx = Math.max(...c);
    if (!(s > 0)) return c.slice();
    const k = (1 - (1 - s) * (1 - s)) / s;
    return c.map(x => r3(Math.max(0, mx - (mx - x) * k) / mx));
  }
  // how far apart two colours are: 0 the same … about 1.7 opposite colours
  const apart = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
  const glide = (a, b, k) => a.map((x, i) => x + (b[i] - x) * k);
  const r3 = x => Math.round(x * 1000) / 1000, r4 = x => Math.round(x * 10000) / 10000;

  // The plane a path shows: "wall" (a circle seen face-on), "line" (a circle seen edge-on: the wheel or the floor
  // plane) with its angle, or null while it tells neither.
  function plane(pts) {
    const q = P.roundness(pts);
    if (q.size < 0.25) return null;
    if (q.round > 0.55) return { kind: 'wall', ang: 0 };
    if (q.round < 0.3) return { kind: 'line', ang: q.ang };
    return null;
  }
  // whether two planes differ: face-on against edge-on, or two lines turned by more than 50° against each other
  function otherPlane(a, b) {
    if (a.kind !== b.kind) return true;
    if (a.kind === 'wall') return false;
    const d = Math.abs(a.ang - b.ang) % Math.PI;
    return Math.min(d, Math.PI - d) > 50 * Math.PI / 180;
  }

  function create() {
    let st;
    function reset() {
      st = { t: null, spots: [], swirl: 0, swirlOut: 0, swirlAt: -1e9, from: '', known: false, gain: 0, rel: 0, camGone: null, camBack: -1e9, camWas: null, lightAt: -1e9,
        dir: 0, dirSince: -1e9, dirNew: 0, dirNewAt: -1e9,
        flip: 0, flipKick: 0, flipAt: -1e9, last: null, slow: null, quick: null, far: 0, change: 0, changeKick: 0, changeAt: -1e9, blendTill: -1e9,
        seenAt: -1e9, colours: [], paths: { l: [], r: [] }, planes: { l: null, r: null }, cand: { l: null, r: null }, planeAt: { l: -1e9, r: -1e9 }, lookAt: -1e9 };
    }
    reset();

    // rec: the feature stream's record of this frame (dance.js; it may be null: nothing known); lights: the spots
    // the camera found in this frame – [{x, y (the picture's 0 … 1), a (its size in picture heights), rgb ([r, g, b]
    // 0 … 255: its bright pixels), len, ang (a streak: its length in picture widths and its direction)}] –, or null
    // when this step has no camera frame (the wristband alone). aspect: the picture's width / height.
    function step(rec, lights, { aspect = 16 / 9 } = {}) {
      const t = rec && Number.isFinite(rec.t) ? rec.t : st.t == null ? 0 : st.t + 1 / 30;
      if (st.t != null && (t < st.t || t - st.t > 2)) reset();   // a new session, a long break: start anew
      const dt = st.t == null ? 1 / 30 : Math.max(1e-3, t - st.t);
      st.t = t;
      const events = [], strips = [];

      // ---- the spots: each is the one nearest to where a spot was a frame ago; strips from there to here ----
      if (Array.isArray(lights)) {
        const now = lights.filter(l => l && Number.isFinite(l.x) && Number.isFinite(l.y)).slice(0, MAX), next = [];
        const free = st.spots.filter(s => t - s.t <= GAP);
        for (const l of now) {
          let best = -1, bd = NEAR;
          free.forEach((s, i) => { const d = Math.hypot((l.x - s.x) * aspect, l.y - s.y); if (d < bd) { bd = d; best = i; } });
          let was = best >= 0 ? free.splice(best, 1)[0] : null;
          const col = light(l.rgb);
          // its last places, the oldest first; one far off where its last step pointed is a new stroke
          if (was && was.trail.length > 1) {
            const [a, b] = was.trail.slice(-2), step = Math.hypot((b[0] - a[0]) * aspect, b[1] - a[1]);
            if (Math.hypot((l.x - 2 * b[0] + a[0]) * aspect, l.y - 2 * b[1] + a[1]) > Math.max(OFF, 1.5 * step)) was = null;
          }
          const trail = [...(was ? was.trail.slice(-3) : []), [l.x, l.y]];
          // the strip is narrower than the spot the camera sees: an LED's light blooms in the camera, a strip in the eye is fine
          const w = clamp(0.6 * (+l.a || 0.01), 0.003, 0.05), c = col ? col.c : [1, 1, 1];
          const put = (a, b) => strips.push([r4(a[0]), r4(a[1]), r4(b[0]), r4(b[1]), r3(c[0]), r3(c[1]), r3(c[2]), r4(w)]);
          if (!was) {
            // a spot seen anew: its streak, the way it went while the shutter was open (or a dot)
            const sx = (l.len || 0) / 2 * Math.cos(l.ang || 0), sy = (l.len || 0) / 2 * Math.sin(l.ang || 0) * aspect;
            put([l.x - sx, l.y - sy], [l.x + sx, l.y + sy]);
          } else {
            // followed: the piece of its smoothed path from a frame ago to now (a frame behind the spot), in PIECES
            const P = [...Array(4 - trail.length).fill(trail[0]), ...trail];
            let from = bspline(P, 0);
            for (let k = 1; k <= PIECES; k++) { const to = bspline(P, k / PIECES); put(from, to); from = to; }
          }
          next.push({ x: l.x, y: l.y, trail, t, col, w });
        }
        st.spots = [...next, ...free];                 // one lost a moment ago may still be found again
        if (next.length) st.seenAt = t;
      }

      // ---- the colour mix: the spots' colours as light adds up, gently smoothed; a clear change is an accent ----
      const seen = st.spots.filter(s => s.t === t && s.col);
      if (seen.length) {
        const now = mix(seen.map(s => ({ c: s.col.c, w: s.w * s.w * (0.3 + s.col.sat) })));
        st.colours = seen.slice().sort((a, b) => b.w - a.w).slice(0, 2).map(s => s.col.c.map(r3));
        if (now) {
          if (!st.slow) { st.slow = now; st.quick = now; }
          st.quick = glide(st.quick, now, Math.min(1, dt / QUICK));
          st.far = apart(st.quick, st.slow) > FAR ? st.far + dt : 0;
          if (st.far >= CLEAR && t - st.changeAt > AGAIN) { st.changeAt = t; st.changeKick = 1; st.blendTill = t + 2 * BLEND; st.last = { kind: 'colour', t }; events.push('change'); }
          st.slow = glide(st.slow, st.quick, Math.min(1, dt / (t < st.blendTill ? BLEND : SLOW)));
        }
      }
      st.change = swell(st.change, st.changeKick, dt); st.changeKick *= Math.exp(-dt / EBB);
      const colourKnown = st.slow && t - st.seenAt < 1.5 ? 1 : st.slow ? clamp(1 - (t - st.seenAt - 1.5) / 1.5, 0, 1) : 0;

      // ---- the paths of the two poi (the stream's two hands, in body units): their plane, and whether they are round ----
      const hands = rec && rec.hands ? rec.hands : {};
      for (const h of ['l', 'r']) {
        const path = st.paths[h], p = hands[h] && Number.isFinite(hands[h][0] + hands[h][1]) ? hands[h] : null;
        if (!p || (path.length && t - path[path.length - 1].t >= 0.2)) { path.length = 0; st.planes[h] = st.cand[h] = null; }   // lost: read anew
        if (p) path.push({ t, p });
        while (path.length && t - path[0].t > PATH) path.shift();
      }
      // a path seen edge-on (a line) does not tell which way it turns – the camera's turning counts only on a round one
      const round = Math.max(0, ...['l', 'r'].map(h => (st.paths[h].length >= 8 ? P.roundness(st.paths[h].slice(-15).map(q => q.p)).round : 0)));

      // ---- the swirl: the camera's turning, the wristband's rotation beside it ----
      const v = rec ? rec.v || {} : {}, c = rec ? rec.c || {} : {};
      const cam = c.turn >= 0.25 && Number.isFinite(v.turn) && round >= ROUND && (!Array.isArray(lights) || lights.length) ? v.turn : null;
      const stick = c.spin >= 0.25 && Number.isFinite(v.spin) ? v.spin * STICK : null;
      if (cam == null) st.camGone = st.camGone == null ? t : st.camGone;
      else if (st.camGone != null) { st.camBack = t; st.camGone = null; }
      if (Array.isArray(lights) && lights.length) st.lightAt = t;
      // the camera's turning settles a moment after the path became round: the band is measured against it only then
      const settled = cam != null && st.camWas != null && Math.abs(cam - st.camWas) < 0.4 * dt;
      st.camWas = cam;
      if (settled && stick != null && Math.abs(cam) > 0.25 && Math.abs(stick) > 0.1) {
        // while both see the poi turn: which way the band's axis lies against the camera's, and how fast it turns for it
        st.rel += (Math.sign(cam) * Math.sign(stick) - st.rel) * Math.min(1, dt / 0.6);
        st.gain = st.gain ? st.gain + (Math.abs(cam) / Math.abs(stick) - st.gain) * Math.min(1, dt / 0.8) : Math.abs(cam) / Math.abs(stick);
      }
      const sign = Math.abs(st.rel) > 0.3 ? Math.sign(st.rel) : 0;
      // the band's turning on the camera's scale, the way the camera sees it turn. Before it is known how the band lies,
      // the band says only how fast, never which way – except when the camera has not seen any poi for a while (a band
      // alone): then its own way.
      const alone = t - st.lightAt > 1.5;
      const way = sign ? Math.sign(stick || 0) * sign : Math.sign(cam || 0) || (alone ? Math.sign(stick || 0) : 0);
      const band = stick != null && Math.abs(stick) > 0.05 && way ? way * clamp(Math.abs(stick) * (st.gain || 1), 0, 1) : null;
      let swirl = null, from = '';
      if (cam != null) {
        swirl = cam; from = 'light';
        // back in sight: the stream's turning needs a moment to read the path again – what was kept stays meanwhile
        if (t - st.camBack < 1 && st.known && Math.abs(cam) < Math.abs(st.swirl) && (Math.sign(cam) === Math.sign(st.swirl) || Math.abs(cam) < TURNING)) swirl = st.swirl;
        // sharpened: the band answers before the camera's path has caught up – it adds, it never takes away
        if (band != null && Math.abs(band) > Math.abs(swirl) && (Math.sign(band) === Math.sign(swirl) || Math.abs(swirl) < TURNING)) { swirl = band; from = 'light+sensor'; }
      } else if (band != null) { swirl = band; from = 'sensor'; }   // the camera lost the poi: the band keeps the swirl going
      if (swirl != null) st.known = from !== 'sensor' || !!sign;     // whether its way round is the camera's
      if (swirl != null) { st.swirl = swirl; st.swirlAt = t; st.from = from; }
      else if (t - st.swirlAt > HOLD) st.swirl *= Math.exp(-dt / FADE);
      const held = t - st.swirlAt, swirlC = held <= HOLD ? 0.9 : 0.9 * Math.exp(-(held - HOLD) / FADE);
      if (Math.abs(st.swirl) < 1e-3 && held > HOLD) st.swirl = 0;
      // what the effects get: the swirl, gliding and slew-limited (the way round below still reads the swirl itself)
      const glideTo = st.swirlOut + (st.swirl - st.swirlOut) * (1 - Math.exp(-dt / SWIRL_TAU));
      st.swirlOut += clamp(glideTo - st.swirlOut, -SWIRL_SLEW * dt, SWIRL_SLEW * dt);
      if (Math.abs(st.swirlOut) < 1e-3 && !st.swirl) st.swirlOut = 0;

      // ---- the accents: a change of direction (the swirl turns round) or of plane (a path's shape) ----
      st.flip = swell(st.flip, st.flipKick, dt); st.flipKick *= Math.exp(-dt / EBB);
      const flip = kind => {
        if (t - st.flipAt < AFTER) return;
        st.flipAt = t; st.flipKick = 1; st.last = { kind, t }; events.push('flip:' + kind);
      };
      // a way round counts once it held for a moment; a turn round after turning one way for a while is a change –
      // a figure of eight (its loops turn either way, quickly one after the other) is none
      const dir = Math.abs(st.swirl) > TURNING ? Math.sign(st.swirl) : 0;
      if (dir !== st.dirNew) { st.dirNew = dir; st.dirNewAt = t; }
      if (dir && dir !== st.dir && t - st.dirNewAt >= 0.15) {
        if (st.dir && st.dirNewAt - st.dirSince >= STEADY) flip('direction');
        st.dir = dir; st.dirSince = st.dirNewAt;
      }
      if (t - st.lookAt >= 0.2) {
        st.lookAt = t;
        for (const h of ['l', 'r']) {
          const path = st.paths[h];
          if (path.length < 12 || path[path.length - 1].t - path[0].t < PATH * 0.8) continue;
          const now = plane(path.map(q => q.p)), was = st.planes[h], cand = st.cand[h];
          if (!now) continue;
          if (was && !otherPlane(was, now)) { st.planes[h] = now; st.cand[h] = null; continue; }
          // a new plane counts once two looks in a row (a fifth of a second apart) agree: a figure that only passes
          // through a line or a circle is none
          st.cand[h] = cand && !otherPlane(cand.p, now) ? { p: now, n: cand.n + 1 } : { p: now, n: 1 };
          if (st.cand[h].n < 2) continue;
          if (was && t - st.planeAt[h] >= STEADY) flip('plane');
          st.planes[h] = now; st.planeAt[h] = t; st.cand[h] = null;
        }
      }

      // ---- into the record ----
      const out = rec ? { ...rec, v: { ...rec.v }, c: { ...rec.c }, src: { ...rec.src } } : { t, v: {}, c: {}, src: {}, hands: { l: null, r: null }, events: [] };
      const set = (k, val, conf, src) => { out.v[k] = r4(val); out.c[k] = r3(clamp(conf, 0, 1)); out.src[k] = conf > 0 ? src : ''; };
      set('poi.swirl', st.swirlOut, swirlC > 0.01 ? swirlC : 0, st.from);
      set('poi.flip', st.flip, swirlC > 0.01 || colourKnown ? 0.9 : 0, 'light');
      set('poi.colour', st.slow ? satOf(st.slow) * colourKnown : 0, colourKnown * 0.9, 'light');
      set('poi.change', st.change, colourKnown * 0.9, 'light');
      // the wristband turns the effects through the swirl here – the way the camera sees the poi turn. Its own rotation
      // (whose sign is only the way the band lies on the arm) rests, so its row cannot turn them against the poi.
      if (out.c.spin > 0) { out.c.spin = 0; out.src.spin = ''; }
      out.events = [...(rec && rec.events ? rec.events : []), ...events.map(e => 'poi.' + e)];
      out.poi = { rgb: st.slow ? st.slow.map(r3) : null, known: r3(colourKnown), colours: colourKnown ? st.colours : [], strips,
        swirl: r4(st.swirlOut), from: st.from, last: st.last ? { ...st.last } : null };
      return out;
    }
    return { step, reset };
  }

  const api = { create, light, vivid, colourName, SOURCES };
  if (node) module.exports = api;
  else root.DreamPoi = api;
})(typeof window !== 'undefined' ? window : globalThis);
