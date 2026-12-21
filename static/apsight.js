/* Dream – the autopilot sees its own picture (#367). The autopilot judges the picture it puts out, locally and small, so
   it notices mush, standstill, repetition and a picture that has lost its shapes – and says what would help.

   Pure computation, no DOM: the stage hands a small RGBA picture (typically 48×48) of what the audience sees; the Node
   tests (tests/js/apsight.test.mjs) ask the same way.

     const m = DreamApSight.measure(rgba, w, h)
       → { luma, contrast, sat, colours, structure, fine, sig }   all 0..1 (sig: the picture's small signature)
         luma       mean brightness
         contrast   spread of the brightness (its standard deviation, 0.5 → 1)
         sat        mean saturation (the darkest pixels count as grey)
         colours    how many hues: entropy of a 12-bin hue histogram weighted by saturation (one hue 0, all even 1)
         structure  coarse edge density: share of neighbouring cells of an 8×8 grid that differ clearly
         fine       share of fine against coarse structure (1: noise and mush, 0: large shapes; 0 when nothing differs)
         sig        Float32Array: 8×8 brightness, then 12 hue bins (sum 1, or 0 for grey)
     DreamApSight.distance(sigA, sigB)  → 0 the same … 1 nothing alike
     DreamApSight.shrink(rgba, w, h, k) → the picture k times smaller, averaged (RGBA; the buffer is reused)

     const t = DreamApSight.create()
     t.add(m, tMs)                      a measured picture at time tMs (at least every few seconds; 1–4 per s is fine)
     t.state(tMs) → { motion, same, flags: { dark, blown, flat, still, loop, busy }, since: { flag: seconds on } }
         motion     how fast the picture changes (signature change per second, CHANGE_FULL per s → 1)
         same       how much it resembles a picture of SAME_AGE (30–300 s) ago, the most similar one
         flags      with hysteresis and a minimum time (FLAGS) – they do not flicker at a threshold
     DreamApSight.advise(state) → [{ do, why }]   ordered, most urgent first; do: key, less_layer, less_strength,
                                        more_strength, more_move, brighter, new_chapter; why: a short English text
                                        (the caller translates it, T(why))

   A global `DreamApSight`. */
(function (root) {
  'use strict';
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const GRID = 8;                  // the coarse grid of structure and fine
  const SIG = 8;                   // the signature's brightness grid
  const HUES = 12;                 // hue bins
  const DARK_PX = 0.08;            // a pixel darker than this has no hue
  const EDGE = 0.15;               // neighbouring grid cells differing by more are an edge
  const SIG_LEN = SIG * SIG + HUES;

  // scratch, grown when needed – no buffer per call
  let cells = new Float32Array(GRID * GRID), counts = new Float32Array(GRID * GRID), lum = new Float32Array(48 * 48);
  const sigL = new Float32Array(SIG * SIG), sigN = new Float32Array(SIG * SIG), hue = new Float32Array(HUES);

  function measure(px, w, h) {
    const n = w * h;
    if (lum.length < n) lum = new Float32Array(n);
    cells.fill(0); counts.fill(0); sigL.fill(0); sigN.fill(0); hue.fill(0);
    let sum = 0, sum2 = 0, satSum = 0, chromaSum = 0;
    for (let y = 0, i = 0, p = 0; y < h; y++) {
      const gy = Math.floor(y * GRID / h) * GRID, sy = Math.floor(y * SIG / h) * SIG;
      for (let x = 0; x < w; x++, i++, p += 4) {
        const r = px[p] / 255, g = px[p + 1] / 255, b = px[p + 2] / 255;
        const L = 0.299 * r + 0.587 * g + 0.114 * b;
        lum[i] = L; sum += L; sum2 += L * L;
        const c = gy + Math.floor(x * GRID / w); cells[c] += L; counts[c]++;
        const s = sy + Math.floor(x * SIG / w); sigL[s] += L; sigN[s]++;
        const mx = r > g ? (r > b ? r : b) : (g > b ? g : b), mn = r < g ? (r < b ? r : b) : (g < b ? g : b);
        const ch = mx - mn;
        if (mx > DARK_PX && ch > 0) {
          satSum += ch / mx; chromaSum += ch;
          let H;
          if (mx === r) H = ((g - b) / ch + 6) % 6; else if (mx === g) H = (b - r) / ch + 2; else H = (r - g) / ch + 4;
          hue[Math.min(HUES - 1, Math.floor(H * HUES / 6))] += ch;
        }
      }
    }
    const luma = sum / n, sd = Math.sqrt(Math.max(0, sum2 / n - luma * luma));
    for (let c = 0; c < GRID * GRID; c++) cells[c] = counts[c] ? cells[c] / counts[c] : 0;
    // fine: what is left inside a cell (the picture against its cell's mean) against what differs between cells
    let hf = 0;
    for (let y = 0, i = 0; y < h; y++) {
      const gy = Math.floor(y * GRID / h) * GRID;
      for (let x = 0; x < w; x++, i++) hf += Math.abs(lum[i] - cells[gy + Math.floor(x * GRID / w)]);
    }
    hf /= n;
    let lf = 0, edges = 0, pairs = 0;
    for (let y = 0; y < GRID; y++) for (let x = 0; x < GRID; x++) {
      const v = cells[y * GRID + x];
      if (x + 1 < GRID) { const d = Math.abs(v - cells[y * GRID + x + 1]); lf += d; if (d > EDGE) edges++; pairs++; }
      if (y + 1 < GRID) { const d = Math.abs(v - cells[(y + 1) * GRID + x]); lf += d; if (d > EDGE) edges++; pairs++; }
    }
    lf /= pairs;
    const fine = hf + lf < 0.01 ? 0 : hf / (hf + lf * 2);     // lf counts double: a step between cells is a shape
    let colours = 0;
    if (chromaSum > 0.02 * n) {
      for (let k = 0; k < HUES; k++) { const q = hue[k] / chromaSum; if (q > 0) colours -= q * Math.log(q); }
      colours /= Math.log(HUES);
    }
    const sig = new Float32Array(SIG_LEN);
    for (let k = 0; k < SIG * SIG; k++) sig[k] = sigN[k] ? sigL[k] / sigN[k] : 0;
    if (chromaSum > 0.02 * n) for (let k = 0; k < HUES; k++) sig[SIG * SIG + k] = hue[k] / chromaSum;
    return {
      luma: clamp(luma, 0, 1), contrast: clamp(sd / 0.5, 0, 1), sat: clamp(satSum / n, 0, 1), colours: clamp(colours, 0, 1),
      structure: clamp(edges / pairs, 0, 1), fine: clamp(fine, 0, 1), sig,
    };
  }

  /** two signatures: brightness by place (mean difference, 0.25 → full) and the hue mix (half the L1 distance) */
  function distance(a, b) {
    if (!a || !b) return 1;
    let dl = 0, dh = 0, ha = 0, hb = 0;
    for (let k = 0; k < SIG * SIG; k++) dl += Math.abs(a[k] - b[k]);
    for (let k = SIG * SIG; k < SIG_LEN; k++) { dh += Math.abs(a[k] - b[k]); ha += a[k]; hb += b[k]; }
    dl = clamp(dl / (SIG * SIG) / 0.25, 0, 1);
    dh = ha && hb ? dh / 2 : (ha || hb ? 0.5 : 0);           // grey against coloured: half apart
    return clamp(0.7 * dl + 0.3 * dh, 0, 1);
  }

  // ── a look made small: k × k pixels become one (their average) ──
  // The stage reads its picture back a few times larger than it is measured and shrinks it here: a picture sampled
  // point by point flickers with every fine line that moves under the sample points, and that would read as motion
  // and as noise. → RGBA bytes (w/k × h/k), a buffer reused from call to call
  let shrunk = new Uint8ClampedArray(0);
  function shrink(px, w, h, k) {
    const W = Math.floor(w / k), H = Math.floor(h / k), n = k * k;
    if (shrunk.length !== W * H * 4) shrunk = new Uint8ClampedArray(W * H * 4);
    for (let y = 0, o = 0; y < H; y++) for (let x = 0; x < W; x++, o += 4) {
      let r = 0, g = 0, b = 0;
      for (let j = 0; j < k; j++) { let p = ((y * k + j) * w + x * k) * 4; for (let i = 0; i < k; i++, p += 4) { r += px[p]; g += px[p + 1]; b += px[p + 2]; } }
      shrunk[o] = r / n; shrunk[o + 1] = g / n; shrunk[o + 2] = b / n; shrunk[o + 3] = 255;
    }
    return shrunk;
  }

  // ── the tracker ──
  const CHANGE_FULL = 0.2;         // signature distance per second that counts as full motion (1) – the live dream: 0.1–0.2
  const MOTION_LAG = 3;            // s: motion compares with the picture about this long ago
  const MOTION_TAU = 4;            // s: motion is smoothed over about this long
  const LEVEL_TAU = 2;             // s: the measures behind the flags are smoothed over about this long
  const SAME_AGE = [30, 300];      // s: the age of pictures `same` compares with
  const SAME_FULL = 0.25;          // distance at which `same` is 0
  const KEEP_EVERY = 1;            // s: the long history keeps one picture every so often
  const LOOP_DECAY = 0.05;         // loopness held, sinking by this much per second
  const AWAY = 0.5;                // loop: in between, the picture was at most this similar to now
  // Measured on the live dream (SD-Turbo, the picture averaged down from 192 × 192; 2026-12): a lively picture has
  // motion 0.4–0.8 and fine 0.3–0.5 at any liveliness; one that only shimmers in place (little transformation, no
  // drift, no camera) has motion 0.05–0.4 and fine around 0.5. A picture that does not change at all is 0.
  // each flag: the value it reads, on beyond `on`, off beyond `off` (hysteresis), after `minOn` / `minOff` s held
  const FLAGS = {
    dark:  { on: 0.08, off: 0.13, below: true, minOn: 3, minOff: 2 },     // luma
    blown: { on: 0.9, off: 0.84, minOn: 3, minOff: 2 },                    // luma
    flat:  { on: 0.08, off: 0.13, below: true, minOn: 4, minOff: 2 },     // contrast
    busy:  { on: 0.56, off: 0.5, minOn: 5, minOff: 3 },                      // fine (only with some contrast)
    still: { on: 0.3, off: 0.4, below: true, minOn: 20, minOff: 3 },       // motion
    loop:  { on: 0.8, off: 0.6, minOn: 10, minOff: 5 },                    // loopness: same, if it went away in between
  };
  const NAMES = Object.keys(FLAGS);

  function create() {
    let hist = [];                 // { t, sig } – thinned: recent ones all, older ones one per KEEP_EVERY s
    let last = null, lastT = -Infinity, motion = 0, same = 0, loopness = 0;
    const lv = { luma: 0.5, contrast: 0.5, fine: 0 };
    const fl = {};
    for (const k of NAMES) fl[k] = { on: false, onAt: 0, pend: null };

    function judge(k, value, t) {
      const f = FLAGS[k], st = fl[k];
      const beyondOn = f.below ? value < f.on : value > f.on, beyondOff = f.below ? value > f.off : value < f.off;
      const want = st.on ? !beyondOff : beyondOn;
      if (want === st.on) { st.pend = null; return; }
      if (st.pend === null) st.pend = t;
      if (t - st.pend >= (st.on ? f.minOff : f.minOn) * 1000) { st.on = want; st.onAt = st.pend; st.pend = null; }
    }

    function add(m, t) {
      if (!m || !m.sig || !(t > lastT)) return;
      const dt = last ? (t - lastT) / 1000 : 0;
      if (last) {
        const a = 1 - Math.exp(-dt / LEVEL_TAU);
        for (const k in lv) lv[k] += (m[k] - lv[k]) * a;
        // motion: against the picture about MOTION_LAG s ago (at least the previous one)
        let ref = hist[hist.length - 1];
        for (let i = hist.length - 1; i >= 0; i--) { if (t - hist[i].t > MOTION_LAG * 1000) break; ref = hist[i]; }
        const span = Math.max(0.25, (t - ref.t) / 1000);
        const rate = clamp(distance(m.sig, ref.sig) / span / CHANGE_FULL, 0, 1);
        motion += (rate - motion) * (1 - Math.exp(-dt / MOTION_TAU));
      } else { for (const k in lv) lv[k] = m[k]; motion = 0; }
      // same: the most similar picture 30–300 s ago; loopness: only if the picture went away in between
      let best = 1, bestT = 0;
      for (const h of hist) {
        const age = (t - h.t) / 1000;
        if (age < SAME_AGE[0] || age > SAME_AGE[1]) continue;
        const d = distance(m.sig, h.sig);
        if (d < best) { best = d; bestT = h.t; }
      }
      same = clamp(1 - best / SAME_FULL, 0, 1);
      let away = 1;
      if (same > 0) for (const h of hist) if (h.t > bestT) away = Math.min(away, clamp(1 - distance(m.sig, h.sig) / SAME_FULL, 0, 1));
      // held for a while: a return is seen at the moments the history holds a picture of just that phase
      loopness = Math.max(away <= AWAY ? same : 0, loopness - dt * LOOP_DECAY);
      // history: drop what is too old, thin what is older than MOTION_LAG
      hist.push({ t, sig: m.sig });
      const keep = [];
      for (const h of hist) {
        if (t - h.t > SAME_AGE[1] * 1000 + KEEP_EVERY * 1000) continue;
        const prev = keep[keep.length - 1];
        if (prev && t - h.t > MOTION_LAG * 2000 && h.t - prev.t < KEEP_EVERY * 1000) continue;
        keep.push(h);
      }
      hist = keep;
      last = m; lastT = t;
      judge('dark', lv.luma, t); judge('blown', lv.luma, t); judge('flat', lv.contrast, t);
      judge('busy', lv.contrast > 0.1 ? lv.fine : 0, t);
      judge('still', hist.length > 1 && (t - hist[0].t) > MOTION_LAG * 1000 ? motion : 1, t);
      judge('loop', loopness, t);
    }

    function state(t = lastT) {
      const flags = {}, since = {};
      for (const k of NAMES) { flags[k] = fl[k].on; since[k] = fl[k].on ? Math.max(0, (t - fl[k].onAt) / 1000) : 0; }
      return { motion, same, flags, since };
    }
    return { add, state, size: () => hist.length };
  }

  // ── what would help, most urgent first ──
  const MOVE_LONG = 60;            // s still: beyond this a new chapter rather than only more movement
  function advise(s) {
    const out = [], had = new Set(), f = (s && s.flags) || {}, since = (s && s.since) || {};
    const say = (d, why) => { if (!had.has(d)) { had.add(d); out.push({ do: d, why }); } };
    if (f.dark) say('brighter', 'The picture is too dark');
    if (f.blown) { say('less_layer', 'The picture is washed out'); say('less_strength', 'The picture is washed out'); }
    if (f.flat) { say('more_strength', 'The picture has gone flat'); say('key', 'The picture has gone flat'); }
    if (f.busy) { say('less_strength', 'The picture dissolves into noise'); say('less_layer', 'The picture dissolves into noise'); }
    if (f.loop) { say('new_chapter', 'The picture keeps coming back'); say('key', 'The picture keeps coming back'); }
    if (f.still) {
      if ((since.still || 0) >= MOVE_LONG) say('new_chapter', 'The picture has stood still for a long time');
      say('more_move', 'The picture stands still');
    }
    return out;
  }

  const api = { measure, shrink, distance, create, advise, FLAGS, CHANGE_FULL, MOTION_LAG, SAME_AGE, SAME_FULL, MOVE_LONG, GRID, SIG, HUES };
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.DreamApSight = api;
})(typeof window !== 'undefined' ? window : globalThis);
