// #282: movement at once in the picture – a motion field made of what the movement detection sees, as plain numbers.
// The stage (index.html) feeds it the moving points of every camera frame (the skeleton's joints, the hands, lights,
// markers – in the picture's coordinates, 0…1) and asks it once per screen frame for the field; the WebGL chain
// (gl-stage.js) bends the shown picture along it, the output windows get it packed (pack/unpack). Between two AI
// pictures the picture already moves where the body moves, instead of waiting a whole picture for the AI.
// tests/js/motionfield.test.mjs runs it in Node.
//
// A grid of cols × rows cells over the picture. Each moving point pushes the cells around it (a soft round reach,
// measured in picture heights so it is round on a wide picture) by its velocity times `ahead` seconds: what lies near
// a hand travels the way the hand goes. Points of one limb do not add up: the push is the weighted mean where several
// reach. A cell follows its push quickly (attack) and lets go slowly (release), so a movement leaves a short wake and
// the picture settles back when the body stops. No shift is longer than `max` (a share of the picture).
//
// The field (step()): {cols, rows, data: Float32Array of dx, dy per cell (row by row, shares of the picture's width and
// height: what lay at (x, y) is shown at (x + dx, y + dy)), vel: Float32Array of the velocity per cell (shares per
// second, unsmoothed and not limited by max), energy (0…1: the largest shift against max), at (ms: the camera frame it
// is made of), n (counts the changes)}. #245 (datamosh) builds on this: `vel` × the frame's time is the way the shown
// picture is smeared in one frame; `data` is what the stage shows at once.
(function (root) {
  'use strict';
  const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
  const UNIT = 508;                                    // pack(): a byte's step, as the flow field's (flow.py): 127 steps are a quarter of the picture
  const DEFAULTS = { cols: 32, aspect: 16 / 9, reach: 0.09, ahead: 0.15, max: 0.08, attack: 0.05, release: 0.35,
    still: 0.05, jump: 0.25, stale: 250 };
  // reach: picture heights; ahead, attack, release: seconds; max: share of the picture; still: slower than this (shares
  // per second) is no movement; jump: a point further than this from where it was is a new one; stale: ms after which a
  // point no longer pushes

  function create(opts = {}) {
    const o = { ...DEFAULTS, ...opts };
    let cols = 0, rows = 0, data = null, vel = null, goal = null, n = 0, at = 0, steppedAt = 0, energy = 0;
    let movers = [], known = new Map(), loose = [];     // known: points with an id; loose: points without one, last frame
    function size(aspect) {
      const c = Math.max(4, Math.round(o.cols)), r = clamp(Math.round(c / Math.max(0.25, aspect)), 4, 64);
      if (c === cols && r === rows) return;
      cols = c; rows = r; o.aspect = aspect;
      data = new Float32Array(cols * rows * 2); vel = new Float32Array(cols * rows * 2); goal = new Float32Array(cols * rows * 2);
      energy = 0; n++;
    }
    size(o.aspect);
    // a point's velocity from where it was: the same id, or (no id) the nearest point of the last frame
    function velocity(p, before, now) {
      if (!before || now - before.t > o.stale || now <= before.t) return [0, 0];
      const dt = (now - before.t) / 1000, dx = p.x - before.x, dy = p.y - before.y;
      if (Math.hypot(dx * o.aspect, dy) > o.jump) return [0, 0];
      const vx = dx / dt, vy = dy / dt;
      return [0.5 * vx + 0.5 * (before.vx || 0), 0.5 * vy + 0.5 * (before.vy || 0)];
    }
    // the moving points of one camera frame: [{x, y, id?}] in the picture's coordinates; now: ms
    function feed(points, now) {
      const list = (Array.isArray(points) ? points : []).filter(p => p && Number.isFinite(p.x) && Number.isFinite(p.y));
      const next = [], nextLoose = [];
      for (const p of list) {
        let before = null;
        if (p.id != null) before = known.get(p.id);
        else {
          let bd = o.jump;
          for (const q of loose) { const d = Math.hypot((p.x - q.x) * o.aspect, p.y - q.y); if (d < bd) { bd = d; before = q; } }
        }
        const [vx, vy] = velocity(p, before, now), me = { x: p.x, y: p.y, vx, vy, t: now };
        if (p.id != null) known.set(p.id, me); else nextLoose.push(me);
        next.push(me);
      }
      for (const [id, q] of known) if (now - q.t > o.stale) known.delete(id);
      loose = nextLoose; movers = next; at = now;
    }
    // the push of every cell, from the points of the last frame (nothing once they are stale)
    function aim(now) {
      goal.fill(0); vel.fill(0);
      const live = movers.filter(m => now - m.t <= o.stale && Math.hypot(m.vx * o.aspect, m.vy) >= o.still);
      if (!live.length) return;
      const r2 = 2 * o.reach * o.reach;
      for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) {
        const x = (i + 0.5) / cols, y = (j + 0.5) / rows;
        let w = 0, vx = 0, vy = 0;
        for (const m of live) {
          const dx = (x - m.x) * o.aspect, dy = y - m.y, k = Math.exp(-(dx * dx + dy * dy) / r2);
          if (k < 0.01) continue;
          w += k; vx += k * m.vx; vy += k * m.vy;
        }
        if (!w) continue;
        const d = Math.max(1, w), c = (j * cols + i) * 2;
        vel[c] = vx / d; vel[c + 1] = vy / d;
        // the shift: velocity times ahead, softly no longer than max (measured in picture heights, so it is round)
        let sx = vel[c] * o.ahead, sy = vel[c + 1] * o.ahead;
        const len = Math.hypot(sx * o.aspect, sy);
        if (len > 1e-9) { const s = o.max * Math.tanh(len / o.max) / len; sx *= s; sy *= s; }
        goal[c] = sx; goal[c + 1] = sy;
      }
    }
    // one screen frame: the field as it is now (now: ms)
    function step(now) {
      const dt = steppedAt ? clamp((now - steppedAt) / 1000, 0, 0.25) : 1 / 60;
      steppedAt = now;
      aim(now);
      const up = 1 - Math.exp(-dt / o.attack), down = 1 - Math.exp(-dt / o.release);
      let most = 0, changed = false;
      for (let c = 0; c < data.length; c += 2) {
        const gx = goal[c], gy = goal[c + 1], x = data[c], y = data[c + 1];
        const k = gx * gx + gy * gy > x * x + y * y ? up : down;
        let nx = x + (gx - x) * k, ny = y + (gy - y) * k;
        if (!gx && !gy && Math.abs(nx) < 5e-4 && Math.abs(ny) < 5e-4) nx = ny = 0;   // less than a pixel: at rest, exactly nothing
        if (nx !== x || ny !== y) changed = true;
        data[c] = nx; data[c + 1] = ny;
        most = Math.max(most, Math.hypot(nx * o.aspect, ny));
      }
      energy = clamp(most / o.max, 0, 1);
      if (changed) n++;
      return field();
    }
    const field = () => ({ cols, rows, data, vel, energy, at, n });
    // the shift at a place of the picture (between the cells, the edge repeating) – [dx, dy]
    function sample(x, y) {
      const fx = clamp(x * cols - 0.5, 0, cols - 1), fy = clamp(y * rows - 0.5, 0, rows - 1);
      const i = Math.min(cols - 2, Math.floor(fx)), j = Math.min(rows - 2, Math.floor(fy)), ax = fx - i, ay = fy - j;
      const v = (ii, jj, a) => data[(jj * cols + ii) * 2 + a];
      return [0, 1].map(a => (v(i, j, a) * (1 - ax) + v(i + 1, j, a) * ax) * (1 - ay) + (v(i, j + 1, a) * (1 - ax) + v(i + 1, j + 1, a) * ax) * ay);
    }
    function reset() { data.fill(0); vel.fill(0); goal.fill(0); movers = []; known.clear(); loose = []; energy = 0; steppedAt = 0; n++; }
    return {
      feed, step, sample, reset, field,
      aspect(a) { if (Number.isFinite(a) && a > 0 && Math.abs(a - o.aspect) > 1e-3) { size(a); known.clear(); loose = []; } },
      get energy() { return energy; },
      get options() { return { ...o }; },
    };
  }

  // the field as it travels to the output windows: {cols, rows, k (how much of it shows), n, data: two signed bytes per
  // cell in steps of 1/UNIT of the picture, as base64}. 32 × 18 cells are about 1.5 kB.
  function pack(f, k) {
    const bytes = new Int8Array(f.cols * f.rows * 2);
    for (let i = 0; i < bytes.length; i++) bytes[i] = clamp(Math.round(f.data[i] * UNIT), -127, 127);
    let s = '';
    const u = new Uint8Array(bytes.buffer);
    for (let i = 0; i < u.length; i++) s += String.fromCharCode(u[i]);
    return { cols: f.cols, rows: f.rows, k: +clamp(+k || 0, 0, 1).toFixed(3), n: f.n | 0, data: btoa(s) };
  }
  // pack()'s message back into a field ({cols, rows, data: Float32Array, k, n, energy}); null for anything else
  function unpack(m) {
    if (!m || typeof m !== 'object' || typeof m.data !== 'string' || m.data.length > 8000) return null;
    const cols = +m.cols | 0, rows = +m.rows | 0;
    if (cols < 2 || rows < 2 || cols > 96 || rows > 96) return null;
    let s;
    try { s = atob(m.data); } catch (e) { return null; }
    if (s.length !== cols * rows * 2) return null;
    const data = new Float32Array(s.length);
    let most = 0;
    for (let i = 0; i < s.length; i++) { const b = s.charCodeAt(i); data[i] = (b > 127 ? b - 256 : b) / UNIT; most = Math.max(most, Math.abs(data[i])); }
    return { cols, rows, data, k: clamp(+m.k || 0, 0, 1), n: +m.n | 0, energy: clamp(most / DEFAULTS.max, 0, 1) };
  }

  const api = { create, pack, unpack, UNIT, DEFAULTS };
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.DreamMotionField = api;
})(typeof window !== 'undefined' ? window : globalThis);
