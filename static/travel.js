// #351: a camera that travels through a still picture (the input "Picture") – as plain numbers, so that tests/js/travel.test.mjs
// runs it in Node. Zoom pull and rotation move this camera instead of the dream's share alone: it picks interesting places
// of the picture (faces, what is near in its depth map), glides in towards one, rests there, glides on to the next and,
// now and then, pulls out to the whole picture before it goes in again. A negative zoom pull runs the other way: out
// from a place to the whole picture; there the camera is close at the next place at once (`cut`: the stage dissolves
// over to it) and goes out again. 0 lets the picture stand where it is.
//
//   const travel = DreamTravel.create({ now, seed });
//   const spots = travel.spots(near, faces, grid, look);  look: optional {w, h, data} – the picture itself, small, as RGBA
//                                                      (a canvas' getImageData): what catches the eye in it (salient())
//                                                      near: [x, y], faces: [[x, y, half width, half height], …] as
//                                                      depth.py sends them (X-Near, X-Faces); grid: optional
//                                                      {w, h, data} of nearness 0…1 – what else stands out
//   const cam = travel.step({ dt, zoom, rot, spots, sharp }); dt in ms; zoom, rot: the sliders (per PACE_MS, as morph.js
//                                                      reads them); sharp: the closest scale the picture holds sharply (optional)
//     → { x, y: where in the picture the camera looks (shares 0…1), scale: 1 = the whole picture as the stage covers
//         the frame with it, turn: degrees, deep: 0…1 – how far the camera has come into the place it is at;
//         cut: true on the one frame where it went somewhere else at once – dissolve, do not move }
//   travel.reset(spot)                                 a new picture: the camera starts at the whole of it (deep 0); spot:
//                                                      the place of the picture before it came out of (kept as `from`);
//                                                      `fresh` is true until the camera has moved again
//   travel.spot                                        the place the camera is going to or resting at ({x, y, w, r, kind})
//
// Drawing (pure too): place() fits a camera into the frame without ever showing past the picture's edge (a turn needs
// a little more scale), matrix() is the transform of a canvas for it, between() the one that carries a picture drawn
// under one camera to where the next camera shows the same place (the dream's share flows with the picture), warp()
// lets near things come closer faster than the background (the depth map read at the frame), never leaving a hole.
(function (root) {
  'use strict';
  const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
  const PACE_MS = 370;                // as morph.js: a slider's value is one step per this time
  const CLOSE = [1.6, 3.0];           // how close the camera goes at the least and the most zoom pull (scale)
  const CLOSE_PER = 24;               // … rising with the zoom pull
  const FACE_FILL = 0.42;             // a face never fills more than this share of the frame's height – it stays a face
  const HOLD_S = 1.6;                 // seconds at a place before the camera moves on
  const DIP = 0.45;                   // gliding from place to place, the camera backs off to this share of its depth
  const WHOLE_EVERY = 4;              // every so many moves it pulls out to the whole picture and goes in anew
  const DIVE = 0.85;                  // with a negative zoom pull: how deep (of the closest) the camera begins at the next place
  const TURN_MAX = 18;                // degrees: rotation sways the camera, it never turns the picture over
  const TURN_PER = 8;                 // … the sway's reach per degree of the slider
  const TURN_S = 0.6;                 // seconds the turn takes to follow the slider
  const STILL = 0.0005;               // a zoom pull below this stands
  const PARALLAX = 0.28;              // the nearest things scale with S^(1 + PARALLAX): they come closer faster
  const MARGIN = 0.08;                // places are never closer to the picture's edge than this

  const ease = u => (u <= 0 ? 0 : u >= 1 ? 1 : u * u * (3 - 2 * u));
  const lerp = (a, b, u) => a + (b - a) * u;
  const speed = zoom => Math.log(Math.max(0.05, 1 + zoom)) * 1000 / PACE_MS;   // ln(scale) per second
  // how close the camera goes into a place: the more zoom pull the closer, a face never beyond FACE_FILL of the frame
  function closest(zoom, spot) {
    const s = clamp(CLOSE[0] + CLOSE_PER * Math.abs(zoom), CLOSE[0], CLOSE[1]);
    return spot && spot.kind === 'face' && spot.r > 0 ? clamp(Math.min(s, FACE_FILL / (2 * spot.r)), 1.15, s) : s;
  }
  function rng(seed) { let s = (seed >>> 0) || 1; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }

  // What catches the eye in a picture (look: {w, h, data} – the picture small, RGBA): a thing whose colour or
  // brightness is unlike the rest of the picture and unlike what lies around it, strong colour a little more – not
  // fine texture; the middle counts a little more than the rim. Up to `most`
  // places, the strongest first, none close to another: [{x, y (shares), v (0…1, the strongest is 1)}]
  const SALIENT_APART = 0.26, SALIENT_LEAST = 0.45;
  function salient(look, most = 4) {
    if (!look || !(look.w >= 8) || !(look.h >= 5) || !look.data || look.data.length < look.w * look.h * 4) return [];
    const { w, h, data } = look, n = w * h;
    const box = (src, R) => {                          // the mean over a neighbourhood
      const out = new Float32Array(n);
      for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
        let s = 0, c = 0;
        for (let yy = Math.max(0, y - R); yy <= Math.min(h - 1, y + R); yy++) for (let xx = Math.max(0, x - R); xx <= Math.min(w - 1, x + R); xx++) { s += src[yy * w + xx]; c++; }
        out[y * w + x] = s / c;
      }
      return out;
    };
    // the colours a little blurred (fine texture – waves, twigs, grass – is no thing), and what lies around each place
    const R1 = Math.max(1, Math.round(w / 24)), R2 = Math.max(2, Math.round(w / 5));
    // … as brightness and two colour axes (red–green, yellow–blue): a colour of its own counts more than light and dark
    const axes = [(r, g, b) => 0.5 * (r + g + b) / 3, (r, g) => 1.5 * (r - g), (r, g, b) => 1.5 * ((r + g) / 2 - b)];
    const ch = axes.map(f => { const a = new Float32Array(n); for (let i = 0; i < n; i++) a[i] = f(data[i * 4] / 255, data[i * 4 + 1] / 255, data[i * 4 + 2] / 255); return box(a, R1); });
    const around = ch.map(a => box(a, R2)), mean = ch.map(a => a.reduce((s, v) => s + v, 0) / n);
    const raw = new Float32Array(n);
    for (let i = 0; i < n; i++) {
      const unlike = Math.hypot(ch[0][i] - mean[0], ch[1][i] - mean[1], ch[2][i] - mean[2]);          // a colour the picture hardly has
      const apart = Math.hypot(ch[0][i] - around[0][i], ch[1][i] - around[1][i], ch[2][i] - around[2][i]);  // … unlike what lies around it
      raw[i] = 0.6 * unlike + 2 * apart;
    }
    // summed over a neighbourhood (so a thing has one summit, in its middle); the middle of the picture counts a
    // little more than its rim
    const sums = box(raw, Math.max(1, Math.round(w / 12)));
    let top = 0;
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const rim = Math.hypot((x + 0.5) / w - 0.5, (y + 0.5) / h - 0.5) / 0.707;
      sums[y * w + x] *= 1 - 0.5 * rim * rim;
      top = Math.max(top, sums[y * w + x]);
    }
    let least = Infinity;
    for (let i = 0; i < n; i++) least = Math.min(least, sums[i]);
    if (!(top > 0) || top - least < 0.02) return [];   // a picture all alike: nothing stands out
    // a place is a summit: nothing beside it is higher (the slope of a thing further off is no place of its own)
    const summit = i => {
      const x = i % w, y = Math.floor(i / w);
      for (let yy = Math.max(0, y - 1); yy <= Math.min(h - 1, y + 1); yy++) for (let xx = Math.max(0, x - 1); xx <= Math.min(w - 1, x + 1); xx++) if (sums[yy * w + xx] > sums[i]) return false;
      return true;
    };
    const out = [];
    while (out.length < most) {
      let best = -1, at = -1;
      for (let i = 0; i < n; i++) {
        const x = (i % w + 0.5) / w, y = (Math.floor(i / w) + 0.5) / h;
        if (sums[i] > best && summit(i) && !out.some(p => Math.hypot(p.x - x, p.y - y) < SALIENT_APART)) { best = sums[i]; at = i; }
      }
      const v = (best - least) / (top - least);
      if (at < 0 || v < SALIENT_LEAST) break;
      out.push({ x: (at % w + 0.5) / w, y: (Math.floor(at / w) + 0.5) / h, v });
    }
    return out;
  }

  // the interesting places of a picture, the most interesting first: {x, y (shares), w (weight 0…1), r (half its size)}
  function spotsOf(near, faces, grid, look) {
    const out = [];
    const put = (x, y, w, r, kind) => {
      x = clamp(+x, MARGIN, 1 - MARGIN); y = clamp(+y, MARGIN, 1 - MARGIN);
      if (!Number.isFinite(x) || !Number.isFinite(y)) return;
      if (out.some(s => Math.hypot(s.x - x, s.y - y) < 0.1)) return;     // one place there already, a weightier one
      out.push({ x: +x.toFixed(4), y: +y.toFixed(4), w, r, kind });
    };
    (Array.isArray(faces) ? faces : []).filter(f => Array.isArray(f) && f.length >= 4 && f.every(Number.isFinite))
      .sort((a, b) => b[2] * b[3] - a[2] * a[3])
      .forEach((f, i) => put(f[0], f[1], i ? 0.85 : 1, Math.max(0.04, Math.max(f[2], f[3])), 'face'));
    // what catches the eye in the picture itself comes before what is merely near (the ground before the camera is near too)
    salient(look).forEach(p => put(p.x, p.y, 0.25 + 0.7 * p.v, 0.18, 'detail'));
    const seen = out.some(s => s.kind === 'detail');
    if (Array.isArray(near) && near.length === 2 && near.every(Number.isFinite) && !(near[0] === 0.5 && near[1] === 0.5)) put(near[0], near[1], seen ? 0.4 : 0.7, 0.22, 'near');
    if (grid && grid.w >= 3 && grid.h >= 3 && grid.data && grid.data.length >= grid.w * grid.h) {
      // what stands out of its surroundings: the picture in 3 × 3 parts, the nearest parts above the mean
      const { w, h, data } = grid, cells = [];
      let all = 0;
      for (let i = 0; i < w * h; i++) all += data[i];
      all /= w * h;
      for (let cy = 0; cy < 3; cy++) for (let cx = 0; cx < 3; cx++) {
        let sum = 0, sx = 0, sy = 0;
        for (let y = Math.floor(cy * h / 3); y < Math.floor((cy + 1) * h / 3); y++) for (let x = Math.floor(cx * w / 3); x < Math.floor((cx + 1) * w / 3); x++) {
          const v = data[y * w + x] * data[y * w + x];
          sum += v; sx += v * (x + 0.5) / w; sy += v * (y + 0.5) / h;
        }
        const n = (Math.floor((cy + 1) * h / 3) - Math.floor(cy * h / 3)) * (Math.floor((cx + 1) * w / 3) - Math.floor(cx * w / 3));
        if (sum > 0 && n > 0) cells.push({ x: sx / sum, y: sy / sum, mean: Math.sqrt(sum / n) });
      }
      cells.filter(c => c.mean > all + 0.1).sort((a, b) => b.mean - a.mean).slice(0, 2)
        .forEach(c => put(c.x, c.y, clamp(0.3 + c.mean - all, 0.3, 0.6) * (seen ? 0.6 : 1), 0.2, 'near'));
    }
    // the thirds: somewhere to go in every picture – not when the picture itself shows two places or more that catch the eye, and less often beside one
    if (!(seen && out.length >= 2)) for (const [x, y] of [[1 / 3, 1 / 3], [2 / 3, 2 / 3], [2 / 3, 1 / 3], [1 / 3, 2 / 3]]) put(x, y, seen ? 0.08 : 0.15, 0.3, 'third');
    return out;
  }

  function create({ seed = 1 } = {}) {               // (create({ now }) is taken too: the camera runs on the dt it is given)
    const random = rng(seed);
    const cam = { x: 0.5, y: 0.5, l: 0, turn: 0 };
    let plan = null, list = spotsOf(), sway = 0, moves = 0, dir = 0, visited = [], cut = false, most = Infinity;
    // how close it goes, never closer than the picture holds sharply (`most`, told by the stage)
    const nearest = (zoom, spot) => Math.max(1.15, Math.min(closest(zoom, spot), most));
    const inst = { spot: null, from: null, last: null, fresh: true, round: 0 };   // round: counts the pictures (resets)   // fresh: at the start of a picture, not moved yet

    function pick(exclude) {
      const at = exclude || { x: cam.x, y: cam.y };
      const cands = list.filter(s => s !== exclude && Math.hypot(s.x - at.x, s.y - at.y) > 0.05);
      if (!cands.length) return list[0] || { x: 0.5, y: 0.5, w: 0, r: 0.3 };
      const score = s => s.w * (visited.some(v => Math.hypot(v.x - s.x, v.y - s.y) < 0.05) ? 0.25 : 1) * Math.min(1, Math.hypot(s.x - at.x, s.y - at.y) / 0.2);
      const total = cands.reduce((a, s) => a + score(s), 0);
      let r = random() * total;
      for (const s of cands) { r -= score(s); if (r <= 0) return s; }
      return cands[cands.length - 1];
    }
    const begin = (kind, to, extra = {}) => { plan = { kind, to, t: 0, from: { x: cam.x, y: cam.y, l: cam.l }, ...extra }; if (to) inst.spot = to; };
    function arrive(spot) { visited = [spot, ...visited].slice(0, 3); moves++; }

    // moves the camera's place and depth along the plan; v: ln(scale) per second (signed), zoom: the slider
    function travel(sec, v, zoom) {
      const want = Math.sign(v);
      if (want !== dir || !plan) {                       // a new direction: from where it is now
        dir = want;
        if (dir > 0) begin('in', inst.spot && list.includes(inst.spot) ? inst.spot : moves ? pick(null) : list[0]);
        else begin('out', null);
      }
      const a = Math.abs(v);
      if (plan.kind === 'in') {
        const to = plan.to, top = Math.log(nearest(zoom, to)), go = a * sec;
        cam.l = cam.l < top ? Math.min(top, cam.l + go) : Math.max(top, cam.l - go);
        const span = Math.abs(top - plan.from.l), u = span < 1e-6 ? 1 : 1 - Math.abs(top - cam.l) / span;
        cam.x = lerp(plan.from.x, to.x, ease(u)); cam.y = lerp(plan.from.y, to.y, ease(u));
        if (Math.abs(top - cam.l) < 1e-9) {
          arrive(to); begin('hold', to);
        }
      } else if (plan.kind === 'hold') {
        plan.t += sec;
        if (plan.t >= HOLD_S) {
          if (moves % WHOLE_EVERY === 0) begin('out', null, { back: true });
          else {
            const to = pick(plan.to), top = Math.log(nearest(zoom, to)), d = Math.hypot(to.x - cam.x, to.y - cam.y);
            // sideways at about the pull's pace, and backing off never faster than twice the pull
            const dip = (1 - DIP) * Math.min(cam.l, top);
            begin('glide', to, { top, dur: Math.max(1.5, d / clamp(a * 1.2, 0.01, 0.3), 1.6 * dip / Math.max(a, 1e-6)), v: a });
          }
        }
      } else if (plan.kind === 'glide') {
        plan.t += sec * (a / plan.v);                    // a hand on the slider speeds it up or slows it down at once
        const u = Math.min(1, plan.t / plan.dur), e = ease(u);
        cam.x = lerp(plan.from.x, plan.to.x, e); cam.y = lerp(plan.from.y, plan.to.y, e);
        cam.l = Math.max(0, lerp(plan.from.l, plan.top, e) - (1 - DIP) * Math.min(plan.from.l, plan.top) * Math.sin(Math.PI * u));
        if (u >= 1) { arrive(plan.to); begin('hold', plan.to); }
      } else if (plan.kind === 'out') {
        const go = a * sec * (plan.back ? 1.5 : 1);
        cam.l = Math.max(0, cam.l - go);
        const u = plan.from.l < 1e-6 ? 1 : 1 - cam.l / plan.from.l;
        cam.x = lerp(plan.from.x, 0.5, ease(u)); cam.y = lerp(plan.from.y, 0.5, ease(u));
        if (cam.l <= 0) {
          if (dir > 0) begin('in', pick(null));
          else {                                         // close at the next place at once, and out from there
            const to = pick(null);
            Object.assign(cam, { x: to.x, y: to.y, l: Math.log(nearest(zoom, to)) * DIVE });
            arrive(to); cut = true; inst.spot = to; begin('out', null);
          }
        }
      }
    }

    inst.spots = (near, faces, grid, look) => spotsOf(near, faces, grid, look);
    inst.step = ({ dt = 0, zoom = 0, rot = 0, spots, sharp } = {}) => {
      most = sharp > 1 ? +sharp : Infinity;
      const sec = clamp(+dt || 0, 0, 250) / 1000;        // a pause never jumps
      if (Array.isArray(spots) && spots.length && spots !== list) {
        list = spots;
        if (inst.spot && !list.some(s => s.x === inst.spot.x && s.y === inst.spot.y) && plan && plan.kind === 'in') begin('in', pick(null));
      }
      zoom = Number.isFinite(+zoom) ? +zoom : 0;
      if (Math.abs(zoom) >= STILL && sec > 0) { travel(sec, speed(zoom), zoom); inst.fresh = false; }
      // the sway: as fast as the slider says, as far as it says, and back
      rot = Number.isFinite(+rot) ? +rot : 0;
      const reach = Math.min(TURN_MAX, Math.abs(rot) * TURN_PER), rate = Math.abs(rot) * 1000 / PACE_MS;
      if (reach > 0) sway += sec * rate / reach;           // the fastest turn of reach · sin(sway) is the slider's rate
      const want = Math.sign(rot) * reach * Math.sin(sway);
      cam.turn += (want - cam.turn) * (1 - Math.exp(-sec / TURN_S));
      const deep = clamp(cam.l / Math.log(nearest(zoom, inst.spot)), 0, 1);
      inst.last = { x: +cam.x.toFixed(5), y: +cam.y.toFixed(5), scale: +Math.exp(cam.l).toFixed(5), turn: +cam.turn.toFixed(4), deep: +deep.toFixed(4) };
      if (cut) { inst.last.cut = true; cut = false; }
      return inst.last;
    };
    inst.reset = spot => {
      Object.assign(cam, { x: 0.5, y: 0.5, l: 0 });
      plan = null; dir = 0; moves = 0; visited = []; list = spotsOf(); inst.round++;
      inst.spot = null; inst.from = spot || null; inst.fresh = true;
      inst.last = { x: 0.5, y: 0.5, scale: 1, turn: +cam.turn.toFixed(4), deep: 0 };
      return inst.last;
    };
    return inst;
  }

  // ---------- drawing ----------
  // A camera c ({x, y, scale, turn}) over a picture of iw × ih that covers a frame of w × h: where it really looks –
  // scaled so that the turned frame stays inside the picture, its middle kept as far from the edges as the frame needs.
  // → {x, y, s, turn (degrees), dw, dh (the picture's size as it covers the frame)}
  function place(c, w, h, iw, ih) {
    const k = Math.max(w / iw, h / ih), dw = iw * k, dh = ih * k;
    const t = Math.abs((+c.turn || 0) * Math.PI / 180), co = Math.cos(t), si = Math.sin(t);
    const s = Math.max(+c.scale || 1, (w * co + h * si) / dw, (w * si + h * co) / dh, 1);
    const hx = (w * co + h * si) / (2 * s), hy = (w * si + h * co) / (2 * s);    // half the frame, in the picture's pixels
    const x = clamp((+c.x || 0.5) * dw, hx, dw - hx) / dw, y = clamp((+c.y || 0.5) * dh, hy, dh - hy) / dh;
    return { x, y, s, turn: +c.turn || 0, dw, dh };
  }
  // the canvas transform [a, b, c, d, e, f] that draws the picture (at 0, 0, dw, dh) as the placed camera p shows it in
  // a frame of w × h; k: a further scale around the frame's middle
  function matrix(p, w, h, k = 1) {
    const t = p.turn * Math.PI / 180, s = p.s * k, co = Math.cos(t) * s, si = Math.sin(t) * s;
    const px = p.x * p.dw, py = p.y * p.dh;
    return [co, si, -si, co, w / 2 - (co * px - si * py), h / 2 - (si * px + co * py)];
  }
  // the transform that carries a frame drawn under the camera a to where the camera b shows the same places
  function between(a, b, w, h) {
    const A = matrix(a, w, h), B = matrix(b, w, h);
    // B · A⁻¹
    const det = A[0] * A[3] - A[1] * A[2];
    const ia = A[3] / det, ib = -A[1] / det, ic = -A[2] / det, id = A[0] / det;
    const ie = -(ia * A[4] + ic * A[5]), iff = -(ib * A[4] + id * A[5]);
    return [B[0] * ia + B[2] * ib, B[1] * ia + B[3] * ib, B[0] * ic + B[2] * id, B[1] * ic + B[3] * id,
      B[0] * ie + B[2] * iff + B[4], B[1] * ie + B[3] * iff + B[5]];
  }
  // Near things come closer faster: every pixel of the frame (rgba, w × h, as the camera drew it) is taken from nearer
  // the frame's middle the nearer its place is – by S^(PARALLAX · near), S the camera's scale. near: the depth map read
  // at the frame (gw × gh, 0…1). Pixels are only ever taken from inside the frame, so no hole opens; out: rgba of w × h.
  function warp(rgba, w, h, near, gw, gh, scale, out) {
    const lnS = Math.log(Math.max(1, scale)) * PARALLAX;
    out = out || new Uint8ClampedArray(rgba.length);
    if (lnS < 1e-4 || !near || gw < 2 || gh < 2) { out.set(rgba); return out; }
    const cx = w / 2, cy = h / 2, fx = (gw - 1) / Math.max(1, w - 1), fy = (gh - 1) / Math.max(1, h - 1);
    const at = (x, y) => {                                // the nearness at a frame pixel (bilinear in the small map)
      const gx = clamp(x * fx, 0, gw - 1), gy = clamp(y * fy, 0, gh - 1), x0 = gx | 0, y0 = gy | 0;
      const x1 = Math.min(gw - 1, x0 + 1), y1 = Math.min(gh - 1, y0 + 1), ux = gx - x0, uy = gy - y0;
      const top = near[y0 * gw + x0] * (1 - ux) + near[y0 * gw + x1] * ux, bot = near[y1 * gw + x0] * (1 - ux) + near[y1 * gw + x1] * ux;
      return top * (1 - uy) + bot * uy;
    };
    for (let y = 0; y < h; y++) {
      for (let x = 0; x < w; x++) {
        // where the pixel comes from: p = c + (q − c) / k(near(p)), found in two turns from p = q
        let k = Math.exp(lnS * at(x, y)), sx = cx + (x - cx) / k, sy = cy + (y - cy) / k;
        k = Math.exp(lnS * at(sx, sy)); sx = cx + (x - cx) / k; sy = cy + (y - cy) / k;
        const i = ((clamp(Math.round(sy), 0, h - 1) * w) + clamp(Math.round(sx), 0, w - 1)) * 4, o = (y * w + x) * 4;
        out[o] = rgba[i]; out[o + 1] = rgba[i + 1]; out[o + 2] = rgba[i + 2]; out[o + 3] = 255;
      }
    }
    return out;
  }
  // a camera that has moved off the whole picture (the source's own depth map no longer fits the frame)
  const moved = c => !!c && (c.scale > 1.001 || Math.abs(c.turn) > 0.01 || Math.abs(c.x - 0.5) > 1e-3 || Math.abs(c.y - 0.5) > 1e-3);

  // the closest a picture of iw × ih covering w × h holds sharply: a pixel of the picture over at most SHARP of the frame
  const SHARP = 2;
  const sharpest = (w, h, iw, ih) => Math.max(1.3, SHARP / Math.max(w / iw, h / ih));
  const api = { sharpest, create, spots: spotsOf, salient, place, matrix, between, warp, moved, closest, speed, PACE_MS, PARALLAX, TURN_MAX, HOLD_S, STILL };
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.DreamTravel = api;
})(typeof window !== 'undefined' ? window : globalThis);
