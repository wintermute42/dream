/* Dream – the style world "smoke" (#228): smoke and growth. Forms come and go: smoke rises, curls, thins out and is
   gone; lichen grows – a crust of fine branches spreading from a point, its tips little cups – and fades again. The
   two materials:

   - smoke: soft puffs (a few shapes of noise, drawn once, tinted) stamped along a line; each puff swells and thins the
     further it is from where it came from, and the line itself wavers with slow noise – a bank, a column, a ring;
   - growth: a branching crust made once per seed (a small seeded tree of segments, each with the moment it grows),
     drawn as far as it has grown – a glowing line with a fine core, a small cup at every tip.

   The eye is a hollow in the smoke: smoke lies along both lids, fine branches grow from the upper lid for lashes, a
   ring of growth stands around the iris, a thin smoke breathes under the lower lid; the brow is a short drift of smoke
   with a branch over it. What today's look shows as signs has its own form here: a small warm lichen cup instead of a
   heart, spores glittering instead of stars, thin threads of incense smoke curling up instead of letters, a smoke
   ring turning instead of the spiral. Of a face there is what the face rule lets through (static/dreamvis.js) – the
   nose, in the rare moment, as a fine thread of smoke down its ridge with a cup on its tip.

   Everything is stamped puffs and stroked lines (drawn once or in one path, static/dreambrush.js) – no blur, no
   shadow, no filter, nothing computed per pixel while drawing: old phones. On a weak device (the tier the pages hand
   the air: 2 all of it, 1 less, 0 the least) the puffs stand wider apart and lines lose their wide faint pass.
   Registers itself with the style layer (static/dreamstyle.js). */
(function (root) {
  'use strict';
  const { DreamBrush, DreamVis, DreamLife, DreamEye, DreamStyle } = root;
  const { TAU, clamp, lerp, smooth, rng, hash, noise2, curve, sprite, softLight, stamp, lids, faceFrame, skeleton, canvas, kaleido, night } = DreamBrush;
  const PI = Math.PI, ease = x => 1 - Math.pow(1 - clamp(x), 3), seg = (x, a, b) => clamp((x - a) / (b - a));

  // ---------- the materials ----------
  // three shapes of a puff: soft noise in a round falloff, white, made once (computed here once, never while drawing)
  const SHAPE = 128;
  const shape = v => sprite('smk-shape' + v, () => {
    const c = canvas(SHAPE), x = c.getContext('2d'), img = x.createImageData(SHAPE, SHAPE), d = img.data, h = SHAPE / 2;
    for (let j = 0; j < SHAPE; j++) for (let i = 0; i < SHAPE; i++) {
      const dx = (i - h) / h, dy = (j - h) / h, r = Math.sqrt(dx * dx + dy * dy);
      if (r >= 1) continue;
      const n = 0.6 * noise2(i / 22 + v * 7, j / 22, 31 + v) + 0.3 * noise2(i / 11, j / 11 + v * 3, 47 + v) + 0.1 * noise2(i / 6, j / 6, 59);
      const fall = Math.pow(1 - r, 1.6), a = clamp((n - 0.28) * 1.9) * fall;
      const k = (j * SHAPE + i) * 4; d[k] = d[k + 1] = d[k + 2] = 255; d[k + 3] = Math.round(255 * a);
    }
    x.putImageData(img, 0, 0);
    return c;
  });
  // the tints of smoke: 0 blue-grey, 1 warm ochre, 2 lichen green, 3 without a colour (where the dream shines through), 4 embers
  const TINTS = ['rgb(176,196,222)', 'rgb(232,196,146)', 'rgb(168,214,150)', 'rgb(255,255,255)', 'rgb(255,120,60)'];
  const puff = (k, v) => sprite(`smk-puff${k}/${v}`, () => {
    const c = canvas(SHAPE), x = c.getContext('2d');
    x.drawImage(shape(v), 0, 0); x.globalCompositeOperation = 'source-in'; x.fillStyle = TINTS[k]; x.fillRect(0, 0, SHAPE, SHAPE);
    return c;
  });
  const soft = (key, stops, size = 64) => () => sprite('smk-' + key, () => softLight(stops, size));
  const pale = soft('pale', [[0, 'rgba(255,255,255,1)'], [0.3, 'rgba(255,255,255,.5)'], [1, 'rgba(255,255,255,0)']]);
  const warm = soft('warm', [[0, 'rgba(255,236,190,1)'], [0.25, 'rgba(255,160,90,.55)'], [1, 'rgba(255,90,40,0)']]);
  const moss = soft('moss', [[0, 'rgba(225,255,170,1)'], [0.3, 'rgba(150,220,110,.4)'], [1, 'rgba(60,160,120,0)']]);
  const teal = soft('teal', [[0, 'rgba(200,255,240,1)'], [0.3, 'rgba(90,210,190,.4)'], [1, 'rgba(40,130,160,0)']]);
  const ochre = soft('ochre', [[0, 'rgba(255,240,200,1)'], [0.3, 'rgba(230,180,90,.45)'], [1, 'rgba(190,110,50,0)']]);
  const ring = soft('ring', [[0.7, 'rgba(200,230,190,0)'], [0.86, 'rgba(210,240,200,.85)'], [1, 'rgba(160,200,180,0)']], 256);   // a thin ring, at 0.86 of its radius
  const ringPale = soft('ring-pale', [[0.7, 'rgba(255,255,255,0)'], [0.86, 'rgba(255,255,255,.85)'], [1, 'rgba(255,255,255,0)']], 256);
  const vign = soft('vign', [[0, 'rgba(6,8,8,0)'], [0.6, 'rgba(6,8,8,0)'], [1, 'rgba(6,8,8,.92)']], 256);
  const pupil = soft('pupil', [[0, 'rgba(3,4,4,1)'], [0.78, 'rgba(3,4,4,1)'], [1, 'rgba(3,4,4,0)']], 128);
  const RING = 0.86;
  const LIGHTS = [moss, teal, ochre];
  // which tint a hue of the dream becomes: warm → ochre, green → lichen, blue → grey-blue
  const tone = hue => { const h = ((hue % 360) + 360) % 360; return h < 70 || h >= 300 ? 1 : h < 170 ? 2 : 0; };
  const HUES = [175, 40, 85];                          // the growth's colour for each tone: teal, ochre, lichen
  const NT = Float32Array.from({ length: 256 }, rng(228));
  const n1 = (x, s) => { const i = Math.floor(x), f = x - i; return lerp(NT[(i + s * 31) & 255], NT[(i + 1 + s * 31) & 255], f * f * (3 - 2 * f)); };

  let weak = 2, coarse = 1;
  const COARSE = [2.2, 1.5, 1];
  // Smoke along the line P: puffs w wide (or w(u) along it), stamped about w * 0.45 apart; each wavers with slow noise
  // and lives its own short life (it swells and fades while the line seems to stream). T (s): time; seed: which smoke;
  // k: its tint; flow: how fast it streams along the line (0: it stands); upTo: drawn in so far
  function smoke(c, P, w, T, seed, al, k, flow = 0.25, upTo = 1) {
    if (al <= 0.004 || P.length < 2) return;
    const fw = typeof w === 'function', n = P.length, last = Math.max(1, Math.round((n - 1) * clamp(upTo)));
    let len = 0; const L = [0];
    for (let i = 1; i < n; i++) { len += Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]); L.push(len); }
    const w0 = fw ? w(0.5) : w, step = Math.max(1.5, w0 * 0.45 * coarse), m = Math.max(2, Math.floor(L[last] / step)), shift = (T * flow) % 1;
    let j = 0;
    for (let q = 0; q < m; q++) {
      const d = ((q + shift) / m) * L[last];
      while (j < last - 1 && L[j + 1] < d) j++;
      const f = (d - L[j]) / Math.max(1e-6, L[j + 1] - L[j]), x = lerp(P[j][0], P[j + 1][0], f), y = lerp(P[j][1], P[j + 1][1], f), u = d / Math.max(1e-6, L[n - 1]);
      const life = ((q + shift) / m * 3 + seed * 0.37) % 1, ww = (fw ? w(u) : w) * (0.65 + 0.6 * life + 0.25 * n1(q * 0.3 + T * 0.2, seed));
      const a2 = al * Math.sin(PI * clamp(life * 0.85 + 0.08)) * (0.55 + 0.45 * n1(q * 0.21 - T * 0.3, seed + 3));
      if (a2 < 0.01 || ww < 0.5) continue;
      const dx = (n1(q * 0.17 + T * 0.4, seed + 7) - 0.5) * ww * 0.6, dy = (n1(q * 0.23 - T * 0.35, seed + 11) - 0.5) * ww * 0.6;
      c.globalAlpha = a2; c.drawImage(puff(k, (q + seed) % 3), x + dx - ww / 2, y + dy - ww / 2, ww, ww);
    }
    c.globalAlpha = 1;
  }
  // A column of smoke rising from (x, y), h tall, w wide at its foot: it curls and widens as it goes up
  function column(c, x, y, h, w, T, seed, al, k, n = 14) {
    const P = [];
    for (let i = 0; i <= n; i++) {
      const u = i / n, sway = (n1(u * 3 - T * 0.35, seed) - 0.5) * h * 0.35 * u + Math.sin(u * 5 + T * 0.6 + seed) * w * 0.4 * u;
      P.push([x + sway, y - u * h]);
    }
    smoke(c, P, u => w * (0.6 + 2.2 * u), T, seed, al, k, 0.5);
  }
  // lines of light: a wide faint pass and a fine bright core (the weakest device: the core only)
  function glow(c, list, hue, w, al, mono) {
    if (al <= 0.004 || !list.length) return;
    c.lineCap = 'round'; c.lineJoin = 'round';
    for (const [m, a, l] of [[3.5, 0.14, 52], [1, 0.85, 82]]) {
      if (m > 1 && !weak) continue;
      c.strokeStyle = mono ? `rgba(255,255,255,${Math.min(1, a * al * 1.4)})` : `hsla(${hue},70%,${l}%,${a * al})`; c.lineWidth = Math.max(0.6, w * m); c.beginPath();
      for (const P of list) { c.moveTo(P[0][0], P[0][1]); for (let i = 1; i < P.length; i++) c.lineTo(P[i][0], P[i][1]); }
      c.stroke();
    }
  }

  // ---------- growth: a crust of branches, made once per seed ----------
  // In unit space: roots at (0, 0) growing towards `dir` (an angle; up is -PI/2) within `spread`; every segment
  // [x0, y0, x1, y1, born, depth] grows from born to born + GROW (0–1 of the whole growth). Tips are kept for the cups.
  const GROW = 0.18;
  const crusts = new Map();
  function crust(seed, roots = 1, dir = -PI / 2, spread = 0.5, depth = 6) {
    const key = [seed, roots, dir.toFixed(2), spread, depth].join('/');
    let cr = crusts.get(key);
    if (cr) return cr;
    const r = rng(seed * 7919 + roots * 31 + depth), segs = [], tips = [];
    const grow = (x, y, an, len, born, d) => {
      const x1 = x + Math.cos(an) * len, y1 = y + Math.sin(an) * len, b = Math.min(1 - GROW, born);
      segs.push([x, y, x1, y1, b, d]);
      if (d >= depth || len < 0.02) { tips.push([x1, y1, b + GROW]); return; }
      const kids = r() < 0.35 ? 3 : 2;
      for (let i = 0; i < kids; i++) grow(x1, y1, an + (i - (kids - 1) / 2) * (0.45 + 0.35 * r()) + (r() - 0.5) * 0.3, len * (0.68 + 0.12 * r()), born + GROW * (0.7 + 0.5 * r()), d + 1);
    };
    for (let k = 0; k < roots; k++) grow(0, 0, dir + (roots > 1 ? (k / roots) * TAU : 0) + (r() - 0.5) * spread, 0.3, 0, 1);
    cr = { segs, tips };
    crusts.set(key, cr);
    return cr;
  }
  // The crust drawn at (x, y), s large, turned by rot, grown as far as upTo (0–1), breathing a little with T
  function growth(c, cr, x, y, s, rot, upTo, al, hue, T = 0, mono = false) {
    if (al <= 0.004 || upTo <= 0) return;
    const cs = Math.cos(rot), sn = Math.sin(rot), at = (u, v) => [x + (u * cs - v * sn) * s, y + (u * sn + v * cs) * s];
    const lines = [], fine = [];
    for (const [x0, y0, x1, y1, b, d] of cr.segs) {
      if (b >= upTo) continue;
      const f = clamp((upTo - b) / GROW), wob = Math.sin(T * 0.7 + d + x0 * 9) * 0.012 * d;
      const p0 = at(x0, y0), p1 = at(lerp(x0, x1, f) + wob, lerp(y0, y1, f));
      (d <= 2 ? lines : fine).push([p0, p1]);
    }
    glow(c, lines, hue, Math.min(2.2, s * 0.01), al, mono);
    glow(c, fine, hue + 15, Math.min(1.3, s * 0.006), al * 0.85, mono);
    const cup = mono ? pale() : LIGHTS[((hue / 50) | 0) % 3]();
    if (s * 0.035 < 2) { c.globalAlpha = 1; return; }     // too small for its cups to show
    const every = s < 90 ? 3 : weak ? 1 : 2;
    for (let i = 0; i < cr.tips.length; i += every) {
      const [u, v, b] = cr.tips[i];
      if (b > upTo) continue;
      const p = at(u, v), tw = 0.6 + 0.4 * Math.sin(T * 1.3 + i * 2.1);
      stamp(c, cup, p[0], p[1], s * 0.035 * tw, al * 0.9);
    }
    c.globalAlpha = 1;
  }
  // a lichen rosette: a crust growing out all around a point
  const rosette = (seed, lobes = 7) => crust(seed, lobes, 0, 0.4, 5);
  // a small warm lichen cup – where today's look has a heart: a round cup glowing warm, a ring of fine branches around it
  function cup(c, x, y, r, al, beat, T = 0) {
    stamp(c, warm(), x, y, r * (1.1 + 0.25 * beat), 0.8 * al); stamp(c, pale(), x, y, r * 0.3 * (1 + 0.3 * beat), 0.8 * al);
    stamp(c, ring(), x, y, r * 0.8 / RING, 0.7 * al);
    growth(c, rosette(77, 9), x, y, r * 1.5, T * 0.05, 1, 0.6 * al, 40, T);
    c.globalAlpha = 1;
  }
  // spores: n small glints around (x, y), each flashing on its own
  function spores(c, x, y, rx, ry, n, T, r, al, size, mono) {
    for (let k = 0; k < n; k++) {
      const px = x + (r() - 0.5) * 2 * rx + Math.sin(T * 0.4 + k) * size, py = y + (r() - 0.5) * 2 * ry - (T * 3 + k) % 1 * size, tw = Math.pow(0.5 + 0.5 * Math.sin(T * 2.4 + k * 2.3 + r() * 6), 3);
      stamp(c, mono ? pale() : LIGHTS[k % 3](), px, py, size * (0.7 + 0.9 * tw), al * (0.15 + 0.85 * tw));
    }
    c.globalAlpha = 1;
  }
  // a smoke ring: puffs on an ellipse, turning
  function smokeRing(c, x, y, r, T, seed, al, k, squash = 0.45, rot = 0) {
    const n = Math.max(8, Math.round(22 / coarse)), w = r * 0.55;
    for (let i = 0; i < n; i++) {
      const an = i / n * TAU + T * 0.6 + rot, px = x + Math.cos(an) * r, py = y + Math.sin(an) * r * squash, a2 = al * (0.45 + 0.55 * n1(i * 0.5 + T * 0.4, seed));
      c.globalAlpha = a2; c.drawImage(puff(k, (i + seed) % 3), px - w / 2, py - w / 2, w, w);
    }
    c.globalAlpha = 1;
  }
  // incense: thin threads of smoke curling up from (x, y) – a fine line wandering, puffs only where it breaks up
  function threads(c, x, y, h, T, seed, al, n = 2, mono = false) {
    const lines = [];
    for (let j = 0; j < n; j++) {
      const P = [];
      for (let i = 0; i <= 24; i++) {
        const u = i / 24, wave = Math.sin(u * 7 + T * 0.9 + j * 2 + seed) * h * 0.08 * u + (n1(u * 4 - T * 0.5, seed + j) - 0.5) * h * 0.3 * u * u;
        P.push([x + wave + (j - (n - 1) / 2) * h * 0.04 * u, y - u * h]);
      }
      lines.push(P.slice(0, 18));
      smoke(c, P.slice(14), u => h * (0.06 + 0.12 * u), T, seed + j, al * 0.5, mono ? 3 : 0, 0.3);
    }
    glow(c, lines, 200, Math.max(0.7, h * 0.004), al * 0.8, mono);
  }
  const circle = (x, y, r, n = 40, a0 = 0, a1 = TAU) => Array.from({ length: n + 1 }, (_, k) => { const an = a0 + (a1 - a0) * k / n; return [x + Math.cos(an) * r, y + Math.sin(an) * r]; });
  const across = (w, y0, amp, T, k, n = 24) => Array.from({ length: n + 1 }, (_, i) => { const u = i / n; return [(u * 1.2 - 0.1) * w, y0 + Math.sin(u * 4 + T * 0.2 + k * 2) * amp + Math.sin(u * 9 - T * 0.15 + k) * amp * 0.35]; });

  // ---------- the eye: a hollow in the smoke ----------
  function eye(g, cx, cy, a, b, mirror, p) {
    const up = Math.max(0.02, p.open * (1 - p.blink) * (1 - 0.25 * p.squint)), lo = (0.82 + 0.1 * p.open) * (1 - 0.35 * p.squint);
    const L = lids(cx, cy, a, b, mirror, up, lo), o = L.o, T = performance.now() / 1000, idx = mirror ? 1 : 0, hint = p.crease || 0, look = p.look;
    const R = Math.min(a * 0.5, b * 1.02), ix = cx + p.gx * a * 0.34 * (mirror ? 0.96 : 1), iy = cy + p.gy * b * 0.32;
    const U = [], Lo = [], Cc = [];
    for (let k = 0; k <= 22; k++) { const u = k / 22, q = L.upper(u); U.push(q); Lo.push(L.lower(u)); Cc.push([q[0], q[1] - b * (0.32 + 0.28 * Math.sin(PI * u)) * (0.4 + 0.6 * up)]); }
    g.save();
    g.globalCompositeOperation = 'lighter';
    smoke(g, U.map(q => [q[0], q[1] - b * 0.15]), a * 0.38, T, 3 + idx * 5, 0.42 + 0.12 * p.energy, 0, 0.12);   // smoke lying along the lids
    smoke(g, Lo.map(q => [q[0], q[1] + b * 0.2]), a * 0.3, T, 7 + idx * 5, 0.3, 0, 0.1);
    if (p.browAl > 0.01) {                             // the brow, when it comes: a short drift of smoke, a branch over it – it moves with what they feel
      const E = p.brow;
      let by0 = cy - b * 1.5 + b * E.inner, by2 = cy - b * 1.6 + b * E.outer, bpy = cy - b * (1.85 + 0.35 * look.arch) + b * E.peak;
      const room = Math.min(by0, by2, bpy) - a * 0.2;
      if (room < 0) { by0 -= room; by2 -= room; bpy -= room; }
      const B = curve([[cx - o * a * 0.8, by0], [cx + o * a * 0.38, bpy], [cx + o * a * 1.02, by2]], 8);
      smoke(g, B, a * 0.22 * look.brow, T, 60 + idx, 0.7 * p.browAl, 1, 0.15);
      glow(g, [B], 70, a * 0.006, 0.7 * p.browAl);
    }
    // lashes: fine branches growing from the lid, longer towards the outer corner
    const lashLen = a * (0.16 + 0.1 * look.lashes) * (0.35 + 0.65 * up);
    for (let k = 2; k <= 21; k += 2) {
      const q = U[k], u = k / 22, lean = o * ((u - 0.35) * 1.1 + (hash(k, idx) - 0.5) * 0.5);
      growth(g, crust(11 + k * 3 + idx, 1, -PI / 2, 0.9, 4), q[0], q[1], lashLen * (0.45 + 0.9 * Math.pow(u, 1.3)) * (0.7 + 0.5 * hash(k + 9, idx)), lean, 1, 0.6, 85, T + k);
    }
    if (hint > 0.01) glow(g, [Cc], 85, a * 0.005, 0.5 * hint);   // the lid's crease, with the hints: a faint line of growth
    g.globalCompositeOperation = 'source-over'; g.save(); L.path(g); g.clip();
    g.fillStyle = 'rgba(6,8,8,.96)'; g.fillRect(cx - a, cy - b * 1.6, 2 * a, 3.2 * b);
    g.globalCompositeOperation = 'lighter';
    smoke(g, Lo.map(q => [q[0], q[1] - b * 0.25]), b * 0.9, T, 5 + idx * 3, 0.22 + 0.1 * p.energy, 0, 0.2);   // a thin smoke breathing inside
    growth(g, crust(31 + idx, 12, 0, 0.4, 4), ix, iy, R * 1.25, T * 0.02 * (mirror ? -1 : 1), 1, 0.85, 85, T);   // a ring of growth around the iris
    g.globalCompositeOperation = 'source-over';
    g.save(); g.beginPath(); g.arc(ix, iy, R, 0, TAU); g.clip();
    g.fillStyle = '#060808'; g.fillRect(ix - R, iy - R, R * 2, R * 2);
    p.iris(ix, iy, R);
    g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; g.drawImage(vign(), ix - R, iy - R, R * 2, R * 2);
    const pr = R * p.pupil;
    if (p.pupilMix < 0.99) { g.globalAlpha = 1 - p.pupilMix; g.drawImage(pupil(), ix - pr * 1.18, iy - pr * 1.18, pr * 2.36, pr * 2.36); }
    if (p.pupilMix > 0.01) { g.globalAlpha = p.pupilMix; p.pupilShape(ix, iy, pr, R); }
    g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
    if (p.reflect) p.reflect(ix, iy, R);
    g.globalCompositeOperation = 'lighter'; stamp(g, pale(), ix - R * 0.36, iy - R * 0.38, R * 0.24, 0.75); stamp(g, pale(), ix + R * 0.3, iy + R * 0.27, R * 0.07, 0.45); g.globalAlpha = 1;
    g.restore(); g.restore();
    g.globalCompositeOperation = 'lighter';
    glow(g, [U], 85, a * 0.008, 0.75); glow(g, [Lo], 175, a * 0.005, 0.4);
    glow(g, [Lo.slice(6).map(q => [q[0], q[1] + a * 0.03])], 40, a * 0.004, 0.3 * Math.min(1.4, look.lower));   // a warm thread below
    g.restore(); g.globalAlpha = 1;
    return [ix, iy];
  }
  // what is in an iris: the dream as every world shows it (static/dreameye.js) – but a fire smoulders: the dream dim
  // behind it, embers glowing at the iris' lower rim, smoke rising from them
  function irisWorld(g, style, ix, iy, R, mirror, al, o) {
    if (style !== 'fire' && style !== 'embers') { DreamEye.irisWorld(g, style, ix, iy, R, mirror, al, o); return; }
    const T = performance.now() / 1000, heat = o.heat === undefined ? 1 : o.heat, fire = style === 'fire';
    g.save(); g.translate(ix, iy);
    g.globalAlpha = al; g.fillStyle = '#0c0604'; g.fillRect(-R, -R, R * 2, R * 2);
    o.pic(0, 0, R * 2.3, al * 0.3);
    g.globalCompositeOperation = 'lighter';
    stamp(g, warm(), 0, R * 0.9, R * (0.7 + 0.5 * heat), al * (fire ? 0.8 : 0.5));
    for (let k = 0; k < (fire ? 3 : 2); k++) column(g, (k - (fire ? 1 : 0.5)) * R * 0.5, R * 0.85, R * (1.2 + 0.6 * heat), R * 0.18, T * (fire ? 1.4 : 0.8), 5 + k, al * (fire ? 0.55 : 0.35), k ? 1 : 4, 10);
    for (let k = 0; k < 7; k++) { const x = (k / 6 * 2 - 1) * R * 0.8, tw = Math.pow(0.5 + 0.5 * Math.sin(T * 3 + k * 1.7), 2); stamp(g, warm(), x, R * (0.75 + 0.15 * Math.sin(k)), R * 0.1 * (0.6 + tw), al * (0.4 + 0.6 * tw) * heat); }
    g.restore(); g.globalAlpha = 1;
  }
  // A pupil that is not round. The soft shimmers and the cat's slit are every world's (static/dreameye.js); what
  // today's look draws as a sign is smoke and growth here: for 'heart' a small warm lichen cup, for 'star' spores
  // glittering, for 'spiral' a smoke ring turning with a rosette in its middle
  function pupilShape(g, shape, x, y, pr, R, mirror, o) {
    if (shape !== 'heart' && shape !== 'star' && shape !== 'spiral') { DreamEye.pupilShape(g, shape, x, y, pr, R, mirror, o); return; }
    const al = g.globalAlpha, T = (o.now === undefined ? performance.now() : o.now) / 1000, beat = o.beat || 0, dir = mirror ? -1 : 1;
    g.drawImage(pupil(), x - pr * 1.18, y - pr * 1.18, pr * 2.36, pr * 2.36);
    g.save(); g.globalCompositeOperation = 'lighter';
    if (shape === 'heart') cup(g, x, y, pr * 0.55 * (0.94 + 0.06 * Math.sin(T * (o.fire ? 5 : 2.2))), al, beat, T);
    else if (shape === 'star') {
      for (let k = 0; k < 14; k++) {
        const tw = Math.pow(0.5 + 0.5 * Math.sin(T * 3.1 + k * 2.1), 3), an = k * 2.39996 + T * 0.15 * dir, rr = pr * 0.85 * Math.sqrt((k + 0.5) / 14);
        stamp(g, LIGHTS[k % 3](), x + Math.cos(an) * rr, y + Math.sin(an) * rr, pr * (0.08 + 0.12 * tw) * (1 + 0.3 * beat), al * (0.25 + 0.75 * tw));
      }
    } else {
      smokeRing(g, x, y, pr * 0.55 * (1 + 0.15 * beat), T * 2 * dir, 4, al * 0.8, tone(o.hue), 0.9, T * dir);
      growth(g, rosette(19, 8), x, y, pr * 0.6, T * 0.4 * dir, 1, al * 0.8, HUES[tone(o.hue)], T);
    }
    g.restore(); g.globalAlpha = al;
  }

  // ---------- what lives around the eyes and drifts through the windows ----------
  function life(g, d, age, env, s, y, o) {
    const T = age / 1000, seed = ((d.born || 0) * 7 + d.x * 13 + (d.spin || 1) * 101) | 0, r = rng(seed), sd = ((seed % 89) + 89) % 89, x = d.x, kind = d.kind, k0 = tone(d.hue), hue = HUES[k0];
    if (kind === 'cloud') {                            // a small bank of smoke drifting, folding
      const P = [];
      for (let i = 0; i <= 16; i++) { const u = i / 16; P.push([x + (u - 0.5) * s * 3, y + s * 0.3 + Math.sin(u * 5 + T * 0.4 + sd) * s * 0.25]); }
      smoke(g, P, u => s * (0.6 + 0.5 * Math.sin(PI * u)), T, sd, 0.75 * env, k0, 0.08);
    } else if (kind === 'bloom') {                     // a lichen rosette growing out, a warm cup in its middle
      const grow = ease(age / 2800);
      growth(g, rosette(sd, 6 + (sd % 4)), x, y, s * 1.3, d.spin * T * 0.03, grow, 0.9 * env, hue, T);
      stamp(g, LIGHTS[k0](), x, y, s * 0.4, 0.45 * env * grow); g.globalAlpha = 1;
    } else if (kind === 'mandala') {                   // a smoke ring turning, a rosette growing inside it
      const grow = ease(age / 2200);
      smokeRing(g, x, y, s * 0.75 * (0.6 + 0.4 * grow), T * d.spin, sd, 0.8 * env, k0, 0.85);
      growth(g, rosette(sd + 5, 10), x, y, s * 0.9, -d.spin * T * 0.04, grow, 0.75 * env, hue, T);
    } else if (kind === 'tree') {                      // a branching growth rising from a crust, smoke at its foot
      const grown = ease(age / 3500), base = d.y + s * 0.6;
      growth(g, crust(sd, 1, -PI / 2, 0.6, 6), x, base, s * 1.7, 0, grown, 0.85 * env, hue, T);
      smoke(g, [[x - s, base + s * 0.05], [x + s, base]], s * 0.5, T, sd, 0.45 * env, 0, 0.1);
    } else if (kind === 'moth') {                      // a smoke ring flying past, widening and thinning out as it goes
      const ph = (T / 6 + (sd % 10) / 10) % 1, fx = x + (ph - 0.5) * s * 3.2 * d.spin, fy = y - Math.sin(ph * PI) * s * 0.5;
      smokeRing(g, fx, fy, s * (0.3 + 0.35 * ph), T, sd, env * Math.sin(PI * ph), k0, 0.4, d.spin * 0.3);
    } else if (kind === 'bubbles') {                   // spores rising, each with a breath of smoke behind it
      for (let j = 0; j < 8; j++) {
        const ph = (T * 0.55 + j * 0.55) % 4.4, bx = x + Math.sin(ph * 1.2 + j) * s * 0.3 + (j - 3.5) * s * 0.12, by = d.y + s * 0.6 - ph * s * 0.34, al = env * Math.min(1, ph * 2, (4.4 - ph) * 1.5);
        stamp(g, LIGHTS[(j + k0) % 3](), bx, by, s * 0.09, al * 0.9);
        stamp(g, pale(), bx, by, s * 0.025, al);
        if (j % 2 === 0) { g.globalAlpha = al * 0.35; g.drawImage(puff(k0, j % 3), bx - s * 0.12, by + s * 0.02, s * 0.24, s * 0.24); }
      }
      g.globalAlpha = 1;
    } else if (kind === 'aurora') {                    // a long ribbon of smoke across, thinning towards its ends
      const P = [];
      for (let i = 0; i <= 26; i++) { const u = i / 26; P.push([x + (u - 0.5) * s * 4.2, y + s * 0.4 - Math.sin(PI * u) * s * 0.45 + Math.sin(u * 7 + T * 0.3 + sd) * s * 0.1]); }
      smoke(g, P, u => s * 0.55 * Math.sin(PI * u) + s * 0.1, T, sd, 0.8 * env, k0, 0.15);
      glow(g, [P.slice(3, 24)], hue, s * 0.006, 0.4 * env);
    } else if (kind === 'orbit') {                     // a ring of smoke around one eye, small rosettes wandering along it
      const [ex, ey, ea] = o.anchor || [x, y, s * 0.6], rr = ea * 1.3;
      smokeRing(g, ex, ey, rr, T * 0.3, sd, 0.35 * env, 0, 0.9);
      for (let j = 0; j < 3; j++) {
        const an = age / (1600 + j * 600) * (j % 2 ? -1 : 1) + j * 2.1;
        growth(g, rosette(40 + j, 6), ex + Math.cos(an) * rr, ey + Math.sin(an) * rr * 0.92, ea * 0.3, an, 1, env * 0.8, HUES[j], T);
      }
    } else if (kind === 'tear') {                      // a drop of light falls, and where it lands a small crust grows and fades
      const p = age / d.life, fall = Math.min(1, p / 0.5), ty = d.y + fall * fall * s * 9;
      if (p < 0.5) { stamp(g, teal(), x, ty, s * 1.1, 0.9); stamp(g, pale(), x, ty, s * 0.4, 0.9); g.globalAlpha = 0.5; g.drawImage(puff(0, 1), x - s * 0.5, ty - s * 2.2, s, s * 2); }
      else { const q = (p - 0.5) / 0.5; growth(g, crust(sd + 3, 5, 0, 0.6, 4), x, d.y + s * 9, s * 3.5, 0, ease(q * 1.6), (1 - q), 175, T); smoke(g, [[x - s * 1.5, d.y + s * 8.5], [x + s * 1.5, d.y + s * 8.7]], s * 1.2, T, sd, 0.4 * (1 - q), 0, 0.2); }
      g.globalAlpha = 1;
    } else if (kind === 'stars') {                     // spores glittering around an eye, where today's look bursts into stars
      const q = age / d.life;
      for (const [an, rr, ph] of d.puffs) {
        const r2 = d.size * rr * (0.7 + 0.45 * q), tw = Math.pow(0.5 + 0.5 * Math.sin(age / 120 + ph * 40), 2), sz = d.size * 0.05 * (d.big || 1) * (1 - q) * (0.6 + ph), px = x + Math.cos(an) * r2, py = d.y + Math.sin(an) * r2 * 0.7 - q * d.size * 0.1;
        stamp(g, ph > 0.4 ? pale() : LIGHTS[(ph * 9 | 0) % 3](), px, py, sz * (1 + tw), (1 - q) * (0.35 + 0.65 * tw));
        if (ph > 0.6) stamp(g, moss(), px, py, sz * 2.4 * tw, (1 - q) * 0.4 * tw);
      }
      g.globalAlpha = 1;
    } else if (kind === 'ember') {                     // an ember rising from the fire, a thread of smoke after it
      const q = age / d.life, px = x + Math.sin(age / 400 + d.spin * 9) * d.size * 4, py = d.y - q * o.H * 0.7;
      threads(g, px, py + d.size * 9, d.size * 9, T, sd, 0.6 * (1 - q), 1);
      stamp(g, warm(), px, py, d.size * 2.4, 0.9 * (1 - q)); stamp(g, pale(), px, py, d.size * 0.6, 0.9 * (1 - q)); g.globalAlpha = 1;
    } else if (kind === 'fireheart') {                 // where today's look lets a heart rise: a small warm lichen cup
      const q = age / d.life;
      cup(g, x + Math.sin(age / 600 + d.spin * 7) * d.size * 0.8, d.y - q * o.H * 0.7, d.size * 0.85, (1 - q) * 0.95, 0.5 + 0.5 * Math.sin(T * 5), T);
    } else if (kind === 'sparks') {                    // a shower of warm spores flying in from where a fire flared up
      const q = age / d.life, out = 1 - (1 - q) * (1 - q);
      for (const [an, sp, ph] of d.puffs) {
        const far = d.size * sp * out;
        stamp(g, ph > 0.5 ? warm() : ochre(), x + Math.cos(d.dir + an) * far, d.y + Math.sin(d.dir + an) * far + d.size * 0.3 * q * q, d.size * 0.035 * (0.5 + ph) * (1.2 - q), (1 - q) * (0.55 + 0.45 * Math.sin(age / 70 + ph * 40)));
      }
      g.globalAlpha = 1;
    } else if (kind === 'zzz') {                       // asleep: thin threads of incense curling up, slowly breaking into smoke
      const q = age / d.life, z = d.size;
      threads(g, x, d.y + z * 1.5, z * (5 + 1.5 * q), T, sd, 0.85 * Math.min(1, q * 8) * clamp(1.3 - q), 3);
      stamp(g, ochre(), x, d.y + z * 1.5, z * 0.5, 0.6 * (1 - q)); g.globalAlpha = 1;
    } else {                                           // whatever else: haze drifting, a little growth under it
      for (let k = 0; k < 5; k++) {
        const wx = x + Math.sin(T * 0.17 + k * 2.3 + sd) * s * 0.6 + (r() - 0.5) * s * 0.8, wy = y + (k - 2) * s * 0.16;
        g.globalAlpha = env * (0.25 + 0.4 * n1(T * 0.4 + k * 3, sd)); g.drawImage(puff(k % 3, k % 3), wx - s * 0.5, wy - s * 0.3, s, s * 0.6);
      }
      growth(g, crust(sd, 3, -PI / 2, 1.4, 4), x, y + s * 0.4, s * 0.9, 0, 1, 0.6 * env, hue, T);
      spores(g, x, y, s * 1.1, s * 0.5, 6, T, r, env * 0.6, s * 0.02);
    }
  }

  // ---------- the faces of light ----------
  // Three ways a face of smoke and growth may show. v is the face rule's word: the sign on the forehead comes with the
  // hints, and fainter the growth along the jaw (the outline); what falls where hair would, the nose and the mouth only
  // in the rare moment, clearly then. The brow is the eye's own. Drawn twice by the page: without `ink` into the mask
  // the dream shines through (so: without colours), with it as the world's own glow over that.
  const FACES = ['mist', 'lichen', 'incense'];
  const HINT = 1.2, RARE = 1.25;
  function face(c, mode, t, geo, v, ink, inkAl = 1) {
    const mono = ink === undefined, K = mono ? 0.5 : Math.min(1, inkAl * 4.5);
    const mark = DreamVis.of(v, 'mark') * HINT * K, hair = DreamVis.of(v, 'hair') * RARE * K, outline = DreamVis.of(v, 'outline') * RARE * K, mouth = DreamVis.of(v, 'mouth') * RARE * K, nose = DreamVis.of(v, 'nose') * RARE * K;
    if (mark + hair + outline + mouth + nose <= 0.004) return;
    const T = t / 1000, F = faceFrame(geo.cx, geo.ey, geo.half), a = F.u, S = skeleton(geo.cx, geo.ey, geo.half, t);
    const strands = S.filter(k => k.name === 'strand').map(k => k.pts), jaws = S.filter(k => k.name === 'jaw').map(k => k.pts), lips = S.find(k => k.name === 'lips').pts;
    const pr = (s, e) => smooth(seg(v.fullForm, s, e)), pH = (s, e) => smooth(seg(v.hintForm, s, e));
    const po = (s, e) => smooth(seg(Math.max(v.fullForm, v.hintForm), s, e));
    const K3 = k => mono ? 3 : k, L = spr => mono ? pale() : spr(), m0 = F(0, -2.6), tw = 0.75 + 0.25 * Math.sin(T * 2.3);
    c.save();
    const la = mark * pH(0.2, 1);
    if (mode === 'mist') {
      // smoke where hair would fall; a breath of smoke along the jaw; on the forehead a small smoke ring with a light in it
      if (la > 0.004) { smokeRing(c, m0[0], m0[1], a * 0.42, T, 3, 0.8 * la, K3(0), 0.6); stamp(c, L(teal), m0[0], m0[1], a * 0.55, 0.5 * la); stamp(c, L(pale), m0[0], m0[1], a * 0.14, la * tw); c.globalAlpha = 1; }
      if (hair > 0.004) strands.forEach((P, k) => { if (k % 5 % 2) return; smoke(c, P, u => a * (0.5 + 0.5 * u), T, 20 + k, 0.7 * hair, K3(0), 0.2, pr((k % 5) * 0.06, 0.7 + (k % 5) * 0.06)); });
      jaws.forEach((P, k) => smoke(c, P.slice(2), a * 0.45, T, 40 + k, 0.55 * outline, K3(2), 0.15, po(0.2, 0.9)));
    } else if (mode === 'lichen') {
      // growth crusting along where hair would fall and along the jaw; on the forehead a rosette with a warm cup
      if (la > 0.004) { growth(c, rosette(5, 6), m0[0], m0[1], a * 0.7, T * 0.02, pH(0.1, 1), 0.75 * la, 85, T, mono); stamp(c, L(warm), m0[0], m0[1], a * 0.35, 0.6 * la * tw); c.globalAlpha = 1; }
      if (hair > 0.004) strands.forEach((P, k) => {
        if (k % 5 % 2) return;
        for (let i = 1; i < P.length; i += 2) growth(c, crust(50 + k * 7 + i, 1, Math.atan2(P[i][1] - P[i - 1][1], P[i][0] - P[i - 1][0]), 0.6, 4), P[i][0], P[i][1], a * 0.9, 0, pr(i * 0.04, 0.6 + i * 0.04), 0.8 * hair, 85, T, mono);
      });
      const oa = outline * po(0.2, 1);
      if (oa > 0.004) jaws.forEach((P, k) => { const sgn = k ? 1 : -1; for (let i = 2; i < P.length; i += 3) { const out = Math.atan2(P[i][1] - geo.ey, P[i][0] - geo.cx); growth(c, crust(60 + i + k * 9, 1, out, 1.1, 4), P[i][0], P[i][1], a * (0.5 + 0.2 * hash(i, k)), 0, po(0.1, 0.9), 0.85 * oa, 175, T, mono); } glow(c, [P], 175, a * 0.006, 0.4 * oa, mono); });
    } else {
      // incense: threads of smoke rising where hair would fall; a fine thread along the jaw; on the forehead a thread curling up from a glow
      if (la > 0.004) { threads(c, m0[0], m0[1] + a * 0.3, a * 1.6 * pH(0.2, 1), T, 9, la, 2, mono); stamp(c, L(ochre), m0[0], m0[1] + a * 0.3, a * 0.45, 0.6 * la); stamp(c, L(pale), m0[0], m0[1] + a * 0.3, a * 0.12, la * tw); c.globalAlpha = 1; }
      if (hair > 0.004) for (const o of [-1, 1]) for (let j = 0; j < 4; j++) {
        const foot = F(o * (3.9 + j * 0.45), 0.5 + j * 1.1), grow = pr(j * 0.08, 0.6 + j * 0.08);
        threads(c, foot[0], foot[1], a * (3 + j * 0.4) * grow, T, 30 + j + (o > 0 ? 9 : 0), 0.8 * hair, 2, mono);
      }
      jaws.forEach((P, k) => glow(c, [P.slice(1)], 40, a * 0.01, 0.8 * outline * po(0.2, 1), mono));
      jaws.forEach((P, k) => smoke(c, P.slice(3), a * 0.28, T, 44 + k, 0.4 * outline * po(0.2, 1), K3(1), 0.2));
    }
    const na = nose * pr(0.3, 1);                      // the nose: a fine thread of smoke down its ridge, a small cup on its tip
    if (na > 0.004) {
      const tip = S.find(k => k.name === 'nose tip').pts[0], ridge = [F(0, 0.35), F(0.05, 0.9), tip];
      glow(c, [ridge], 85, a * 0.012, 0.9 * na, mono);
      smoke(c, ridge, a * 0.3, T, 52, 0.5 * na, K3(0), 0.2);
      glow(c, [S.find(k => k.name === 'nose base').pts], 85, a * 0.008, 0.7 * na, mono);
      stamp(c, L(moss), tip[0], tip[1], a * 0.42, 0.45 * na); stamp(c, L(pale), tip[0], tip[1], a * 0.12, 0.85 * na * tw); c.globalAlpha = 1;
    }
    const ma = mouth * pr(0.4, 1);                     // the mouth: closed, warm – a thread of growth on the line of the lips, a soft warm smoke
    if (ma > 0.004) {
      glow(c, [lips], 40, a * 0.012, 0.9 * ma, mono);
      smoke(c, lips, a * 0.3, T, 50, 0.6 * ma, K3(1), 0.15);
      const p = F(0, 2.75); stamp(c, L(warm), p[0], p[1], a * 0.8, 0.3 * ma);
    }
    c.restore(); c.globalAlpha = 1;
  }

  // ---------- the large motifs of a dream window (world-classic.js describes m and o) ----------
  // a ring of growth and smoke around a disc R: a rosette crusting out from its rim, smoke drifting over it
  function wreath(c, cx, cy, R, T, tier, seed) {
    const n = [12, 18, 24][tier];
    for (let i = 0; i < n; i++) {
      const an = i / n * TAU + T * 0.004, px = cx + Math.cos(an) * R * 1.04, py = cy + Math.sin(an) * R * 1.04;
      growth(c, crust(seed + i % 5, 1, an, 0.5, tier ? 5 : 4), px, py, R * 0.7, 0, 1, 0.75, HUES[i % 3], T);
    }
    smoke(c, circle(cx, cy, R * 1.3, 36), R * 0.5, T, seed, 0.4, 0, 0.03);
    stamp(c, ring(), cx, cy, R * 1.05 / RING, 0.6); c.globalAlpha = 1;
  }
  // --- the third eye: in a hollow of smoke, ringed by growth, an eye opens. In trance it opens in every window
  function third(c, m, t, dt, o) {
    const [cx, cy] = o.mid, R = Math.min(o.W, o.H) * 0.25 * (1 + 0.02 * o.pulse), T = t / 1000;
    night(c, cx, cy, R * 2.2, 0.55);
    c.save(); c.globalCompositeOperation = 'lighter'; wreath(c, cx, cy, R, T, o.tier, 90);
    c.globalCompositeOperation = 'source-over'; c.beginPath(); c.arc(cx, cy, R, 0, TAU); c.clip();
    c.fillStyle = 'rgba(6,8,8,.94)'; c.fillRect(cx - R, cy - R, R * 2, R * 2);
    c.globalCompositeOperation = 'lighter'; smoke(c, across(R * 2, R, R * 0.2, T, 3).map(([x, y]) => [cx - R + x, cy - R + y]), R * 0.8, T, 7, 0.25, 0, 0.05);
    c.restore(); c.globalAlpha = 1;
    m.mirror = false;
    o.eye(c, m, dt, cx, cy + R * 0.04, R * 0.72, DreamEye.LOOKS.nymph);
  }
  // --- a mandala: the dream folded in a disc, a lichen rosette crusting out around it
  function mandala(c, m, t, dt, o) {
    const [cx, cy] = o.mid, R = Math.min(o.W, o.H) * 0.27 * (1 + 0.03 * o.pulse), T = t / 1000, ph = (m.seed % 628) / 100;
    night(c, cx, cy, R * 2.1, 0.5);
    c.save(); c.globalCompositeOperation = 'lighter'; wreath(c, cx, cy, R, T, o.tier, 95);
    c.globalCompositeOperation = 'source-over'; c.fillStyle = '#000'; c.beginPath(); c.arc(cx, cy, R, 0, TAU); c.fill();
    o.softPiece(c, t, (sc, n) => kaleido(sc, o.pic, n, t, ph, o.tier ? 12 : 8), cx, cy, R * 1.06, 1);
    c.beginPath(); c.arc(cx, cy, R, 0, TAU); c.clip(); c.drawImage(vign(), cx - R, cy - R, R * 2, R * 2);
    c.restore(); c.globalAlpha = 1;
  }
  // --- impossible shapes (DreamLife.impossible): every face a pane of the dream in the dusk, the edges overgrown with
  // fine branches, smoke rising from the corners
  function shapeMotif(c, m, t, dt, o) {
    const sh = DreamLife.impossible(m.kind), [cx, cy] = o.mid, S = Math.min(o.W, o.H) * 0.485 * (1 + 0.025 * o.pulse), T = t / 1000;
    const path = f => { c.beginPath(); for (const [x, y] of f.pts) c.lineTo(x * S, y * S); c.closePath(); };
    night(c, cx, cy, S * 1.15, 0.6);
    c.save(); c.translate(cx, cy); c.rotate((m.seed & 1 ? 1 : -1) * t / 1000 * TAU / 150 + m.seed % 7);
    sh.faces.forEach((f, i) => {
      c.save(); path(f); c.clip();
      const n = S * 3.1, u = 0.5 + 0.14 * Math.sin(i * 2.1 + t / 9000), v = 0.5 + 0.14 * Math.cos(i * 1.3 + t / 11000);
      c.globalAlpha = f.fade ? 0.35 : f.glass ? 0.15 : 0.8; c.drawImage(o.pic, -u * n, -v * n, n, n);
      c.globalAlpha = Math.min(0.9, 0.3 + f.shade * 0.9) * (f.glass ? 0.3 : 1); c.fillStyle = '#060808'; c.fillRect(-S * 1.1, -S * 1.1, S * 2.2, S * 2.2);
      c.restore();
    });
    c.globalAlpha = 1; c.globalCompositeOperation = 'lighter';
    const strong = [], faint = [], seen = new Set(), corners = [];
    for (const f of sh.faces) {
      (f.fade || f.glass || f.wall ? faint : strong).push([...f.pts, f.pts[0]].map(([x, y]) => [x * S, y * S]));
      if (!f.wall && !f.fade) for (const [x, y] of f.pts) { const key = Math.round(x * 40) + ':' + Math.round(y * 40); if (!seen.has(key)) { seen.add(key); corners.push([x * S, y * S]); } }
    }
    glow(c, strong, 85, S * 0.004, 0.8); glow(c, faint, 175, S * 0.003, 0.35);
    corners.forEach((q, i) => {
      if (o.tier > 0 || i % 2 === 0) growth(c, crust(70 + i, 3, i, 1.2, 4), q[0], q[1], S * 0.12, 0, 0.75 + 0.25 * Math.sin(T * 0.2 + i), 0.45, HUES[i % 3], T);
      if (i % 3 === 0) column(c, q[0], q[1], S * 0.22, S * 0.025, T, 80 + i, 0.4, 0, 8);
    });
    if (sh.path) {                                     // a small warm cup climbs the stairs – always upwards, never arriving
      const n = sh.path.length, u = (t / 620) % n, k = u | 0, fr = u - k, e = fr < 0.5 ? 2 * fr * fr : 1 - (-2 * fr + 2) ** 2 / 2, [ax, ay] = sh.path[k], [bx, by] = sh.path[(k + 1) % n];
      cup(c, lerp(ax, bx, e) * S, (lerp(ay, by, e) - 0.06 - 0.07 * Math.sin(fr * PI)) * S, S * 0.04, 0.9, 0, T);
    }
    c.restore(); c.globalAlpha = 1;
  }

  // ---------- the night behind Dreamy Eyes: the dream is seen in the smoke (white into bk where it shows) ----------
  function backMask(bk, mode, t, w, h, al, o) {
    const m = Math.min(w, h), T = t / 1000;
    if (mode === 'clouds') {                           // three great banks of smoke drifting across – between them it stays dark
      for (let k = 0; k < 3; k++) smoke(bk, across(w, h * (0.25 + k * 0.28), m * 0.08, T, k, 18), m * (0.42 - k * 0.06), T, 70 + k, al * (0.75 - k * 0.1), 3, 0.02);
    } else if (mode === 'fractal') {                   // a great rosette of growth crusting out from behind the eyes
      const cx = w / 2, cy = h * 0.46;
      growth(bk, rosette(81, 13), cx, cy, Math.hypot(w, h) * 0.32, T * 0.004, 1, al * 0.9, 0, T, true);
      smoke(bk, circle(cx, cy, m * 0.34, 30), m * 0.2, T, 83, al * 0.4, 3, 0.02);
    } else {                                           // smoke columns rising along the bottom – none in the middle, where one would stand between the eyes
      const n = o.upright ? 5 : 7;
      for (let k = 0; k < n; k++) if (k !== (n >> 1)) column(bk, w * (k + 0.5) / n, h * 1.02, h * (0.55 + 0.3 * hash(17, k)), m * 0.06, T, 19 + k, al * 0.8, 3, 12);
      bk.globalAlpha = 1;
    }
  }

  // ---------- the sky of a dream window: the dream seen in drifting banks of smoke ----------
  function skyClouds(cg, t, o) {
    const { w, h } = o, T = t / 1000 + o.drift * 40, m = Math.min(w, h);
    const lines = [0, 1, 2].map(k => across(w, h * (0.3 + k * 0.25), m * 0.1, T + o.index * 3, k + o.index, 14));
    lines.forEach((P, k) => smoke(cg, P, m * (0.5 - k * 0.05) * (1 + 0.12 * o.swell), T, 70 + k + o.index, 0.8 + 0.15 * o.swell, 3, 0.02));
    cg.globalCompositeOperation = 'source-in';
    o.dream(cg, 0, 0, w, h, 1.2 + 0.1 * Math.sin(T / 19 + o.index), 0.5 + 0.2 * Math.sin(T / 26 + o.index * 1.7), 0.5 + 0.2 * Math.cos(T / 33 + o.index * 2.3));
    cg.globalCompositeOperation = 'lighter';           // … and a breath of the smoke's own tints over it
    lines.forEach((P, k) => smoke(cg, P, m * 0.4, T, 74 + k, 0.15, k, 0.02));
    cg.globalCompositeOperation = 'source-over';
  }

  // ---------- what fills the night: haze drifting slowly, spores floating up ----------
  function air(g, t, o) {
    const T = t / 1000, { W, H } = o, n = [3, 5, 8][o.tier], m = [6, 12, 20][o.tier];
    weak = o.tier === 0 || o.tier === 1 ? o.tier : 2; coarse = COARSE[weak];
    g.save(); g.globalCompositeOperation = 'lighter';
    for (let k = 0; k < n; k++) {
      const x = ((hash(5, k) + T * 0.006 * (k % 2 ? 1 : -1)) % 1 + 1) % 1 * W * 1.3 - W * 0.15, y = H * (0.15 + 0.75 * hash(9, k)), s = Math.max(W, H) * (0.25 + 0.2 * hash(13, k));
      g.globalAlpha = 0.07 + 0.05 * Math.sin(T * 0.2 + k); g.drawImage(puff(k % 3, k % 3), x - s / 2, y - s * 0.3, s, s * 0.6);
    }
    for (let k = 0; k < m; k++) {
      const x = hash(21, k) * W + Math.sin(T * 0.3 + k) * W * 0.02, y = ((hash(23, k) - T * 0.01 * (0.5 + hash(29, k))) % 1 + 1) % 1 * H;
      stamp(g, LIGHTS[k % 3](), x, y, Math.max(2, Math.min(W, H) * 0.005), 0.5 * Math.pow(0.5 + 0.5 * Math.sin(T * 1.3 + k), 3));
    }
    g.restore(); g.globalAlpha = 1;
  }

  // ---------- fire: smouldering – a warm glow along the ground, smoke rising thick where the flame is ----------
  function flames(g, t, k, side, o) {
    const { W, H } = o, T = t / 1000 * 1.6, kk = Math.min(1, k), n = o.perf > 30 ? 9 : 6;
    g.save(); g.globalCompositeOperation = 'lighter';
    for (let i = 0; i < 5; i++) stamp(g, warm(), W * (side + (i - 2) * 0.2), H * 1.04, Math.max(W, H) * 0.28 * (0.6 + 0.4 * k), 0.4 * kk);
    for (let i = 0; i < n; i++) {
      const u = i / (n - 1), d = (u - side) / 0.3, near = 0.35 + 0.8 * Math.exp(-d * d);
      column(g, W * u, H * 1.02, H * 0.75 * k * near, W * 0.035, T, 31 + i, 0.75 * kk * near, i % 3 ? 4 : 1, 12);
    }
    for (let i = 0; i < 14; i++) { const x = W * hash(41, i), tw = Math.pow(0.5 + 0.5 * Math.sin(T * 4 + i * 1.3), 2); stamp(g, warm(), x, H * (0.99 - 0.03 * tw), W * 0.012 * (0.5 + tw), kk * (0.4 + 0.6 * tw)); }
    g.restore(); g.globalAlpha = 1;
  }

  // ---------- the trance (world-classic.js describes p and o) ----------
  function tranceBack(g, t, p, o) {                    // the dusk darkens; smoke rings fly towards the eye; growth rings it; spores fall into it
    const { W, H } = o, T = t / 1000, R = Math.hypot(W, H) * 0.55, few = o.perf <= 45;
    g.fillStyle = `rgba(3,4,4,${0.6 * p.dim})`; g.fillRect(0, 0, W, H);
    g.save(); g.globalCompositeOperation = 'lighter';
    if (p.tun > 0.01) for (let j = 0; j < (few ? 4 : 6); j++) {
      const s = (T / 2.4 + j / 6) % 1, r = R * (1 - s) ** 1.6 + p.A * 0.6;
      smokeRing(g, p.ex, p.ey, r, T, 60 + j, 0.5 * p.tun * Math.sin(s * PI), j % 3, 0.9);
    }
    if (p.mand > 0.01) for (let i = 0; i < (few ? 1 : 2); i++) {
      const r0 = p.A * (1.5 + i * 1.1) * (0.6 + 0.4 * p.mand);
      growth(g, rosette(11 + i * 5, 7 + i * 3), p.ex, p.ey, r0, T / (9 + i * 3) * (i % 2 ? -1 : 1), ease(p.mand), 0.45 * p.mand, HUES[i], T);
      smokeRing(g, p.ex, p.ey, r0 * 0.75, T * (i % 2 ? -0.3 : 0.3), 30 + i, 0.35 * p.mand, i, 0.95);
    }
    if (p.pull > 0.01) for (let k = 0; k < (few ? 26 : 40); k++) {
      const s = (T / 1.6 + k / 40 * 3.7) % 1, r = R * (1 - s), an = k * 2.399 + s * 4 + T / 2.5;
      stamp(g, LIGHTS[k % 3](), p.ex + Math.cos(an) * r, p.ey + Math.sin(an) * r, p.A * 0.07 * (0.5 + s), 0.7 * p.pull * s);
      stamp(g, pale(), p.ex + Math.cos(an) * r, p.ey + Math.sin(an) * r, p.A * 0.02 * (0.5 + s), 0.8 * p.pull * s);
    }
    g.restore(); g.globalAlpha = 1;
  }
  function tranceEye(g, t, p, o) {                     // the third eye: an upright hollow in the smoke, growth around its lids
    const { ex, ey, A } = p, B = A * 0.5 * p.eo, { W, H } = o, T = t / 1000;
    g.save();
    if (p.dot > 0.01) { g.globalCompositeOperation = 'lighter'; stamp(g, ring(), ex, ey, A * 0.42, 0.6 * p.dot); stamp(g, moss(), ex, ey, A * 0.55, 0.8 * p.dot); stamp(g, pale(), ex, ey, A * 0.11, p.dot); g.globalAlpha = 1; }
    if (p.eo > 0.01) {
      const side = s => curve([[ex, ey - A], [ex + s * B * 1.02, ey - A * 0.45], [ex + s * B * 1.02, ey + A * 0.45], [ex, ey + A]], 10), l = side(-1), r = side(1);
      const almond = () => { g.beginPath(); g.moveTo(ex, ey - A); g.quadraticCurveTo(ex + B * 2, ey, ex, ey + A); g.quadraticCurveTo(ex - B * 2, ey, ex, ey - A); };
      g.globalCompositeOperation = 'lighter';
      smoke(g, l.map(q => [q[0] - A * 0.1, q[1]]), A * 0.3, T, 13, 0.5 * p.eo, 0, 0.15); smoke(g, r.map(q => [q[0] + A * 0.1, q[1]]), A * 0.3, T, 17, 0.5 * p.eo, 0, 0.15);
      for (const P of [l, r]) for (let i = 2; i < P.length - 1; i += 3) growth(g, crust(23 + i, 1, P === l ? PI : 0, 0.7, 4), P[i][0], P[i][1], A * 0.35 * p.eo, 0, 1, 0.8 * p.eo, 85, T);
      g.globalCompositeOperation = 'source-over'; g.save(); almond(); g.clip();
      g.fillStyle = 'rgba(6,8,8,.96)'; g.fillRect(ex - A, ey - A, A * 2, A * 2);
      const ir = A * 0.4;
      g.globalCompositeOperation = 'lighter'; growth(g, rosette(29, 11), ex, ey, ir * 1.3, T * 0.02, 1, 0.6, 85, T); g.globalCompositeOperation = 'source-over';
      g.save(); g.beginPath(); g.arc(ex, ey, ir, 0, TAU); g.clip();
      g.translate(ex, ey); g.rotate(T / 6); g.translate(-ex, -ey);
      if (o.dream) DreamBrush.cover(g, o.dream, ex - ir, ey - ir, ir * 2, ir * 2); else { g.fillStyle = 'hsl(90,40%,28%)'; g.fill(); }
      g.restore();
      g.save(); g.beginPath(); g.arc(ex, ey, ir, 0, TAU); g.clip(); g.drawImage(vign(), ex - ir, ey - ir, ir * 2, ir * 2); g.restore();
      const pr = ir * (0.38 + 0.5 * p.pull) * 1.18; g.drawImage(pupil(), ex - pr, ey - pr, pr * 2, pr * 2);
      g.globalCompositeOperation = 'lighter'; stamp(g, pale(), ex - ir * 0.3, ey - ir * 0.34, ir * 0.26, 0.75); g.globalAlpha = 1;
      g.restore();
      g.globalCompositeOperation = 'lighter'; glow(g, [l, r], 85, A * 0.01, 0.9 * p.eo);
    }
    if (p.view > 0.01 && o.dream) {                    // through the wide pupil: the dream, large and clear, growth crusting round its disc
      const R = Math.min(W, H) * 0.44 * p.view;
      g.globalCompositeOperation = 'lighter';
      wreath(g, ex, ey, R, T, o.perf > 45 ? 2 : 1, 21);
      g.globalCompositeOperation = 'source-over'; g.globalAlpha = Math.min(1, p.view * 1.2);
      g.save(); g.beginPath(); g.arc(ex, ey, R, 0, TAU); g.clip(); DreamBrush.cover(g, o.dream, ex - R, ey - R, R * 2, R * 2); g.drawImage(vign(), ex - R, ey - R, R * 2, R * 2); g.restore();
    }
    g.restore(); g.globalAlpha = 1;
  }

  // ---------- "you in the dream", and a painted face coming through the pupils: what is drawn around the picture ----------
  const you = {
    FRAMES: ['smoke', 'lichen', 'incense'],
    behind: {
      smoke(c, n, t, hue, al) {                        // smoke rising behind them, around the head
        const T = t / 1000;
        c.save(); c.globalCompositeOperation = 'lighter';
        smoke(c, circle(n / 2, n / 2, n * 0.34, 28, PI * 0.95, PI * 2.05), n * 0.16, T, 61, 0.75 * al, tone(hue), 0.1);
        column(c, n * 0.18, n * 0.95, n * 0.7, n * 0.05, T, 63, 0.5 * al, 0, 10); column(c, n * 0.82, n * 0.95, n * 0.7, n * 0.05, T, 65, 0.5 * al, 0, 10);
        c.restore(); c.globalAlpha = 1;
      },
      lichen(c, n, t, hue, al) {                       // a ring of growth crusting out around the head
        const T = t / 1000;
        c.save(); c.globalCompositeOperation = 'lighter';
        for (let i = 0; i < 14; i++) { const an = PI * (1.05 + 0.9 * i / 13), px = n / 2 + Math.cos(an) * n * 0.36, py = n / 2 + Math.sin(an) * n * 0.36; growth(c, crust(66 + i % 4, 1, an, 0.6, 4), px, py, n * 0.14, 0, 1, al * 0.85, HUES[i % 3], T); }
        stamp(c, ring(), n / 2, n / 2, n * 0.36 / RING, 0.35 * al);
        c.restore(); c.globalAlpha = 1;
      },
    },
    front: {
      incense(c, n, t, hue, al) {                      // threads of incense rising before the shoulders
        const T = t / 1000;
        c.save(); c.globalCompositeOperation = 'lighter';
        for (let k = 0; k < 3; k++) threads(c, n * (0.2 + k * 0.3), n * 1.02, n * 0.35, T, 67 + k, 0.8 * al, 2);
        c.restore(); c.globalAlpha = 1;
      },
    },
    tints: (hue, t) => ({ glow: 'hsl(95,60%,58%)', halo: 'hsl(165,70%,78%)', rim: `hsl(${35 + 15 * Math.sin(t / 2300)},85%,70%)` }),
    spark(c, x, y, r, hue, tw, al, k) { stamp(c, LIGHTS[k % 3](), x, y, r * 2, 0.6 * tw * al); stamp(c, pale(), x, y, r * 0.7, 0.95 * tw * al); },   // a spore
    cloud(c, cx, cy, size, t, al) {                    // the smoke a picture comes in: a soft body, a ring of smoke drifting round it
      const T = t / 1000;
      c.globalCompositeOperation = 'lighter';
      for (let k = 0; k < 3; k++) { c.globalAlpha = al * 0.7; c.drawImage(puff(3, k), cx - size * 0.45, cy - size * 0.45, size * 0.9, size * 0.9); }
      smokeRing(c, cx, cy, size * 0.36, T * 0.5, 71, al * 0.8, 3, 0.95);
      c.globalCompositeOperation = 'source-over'; c.globalAlpha = 1;
    },
    rings(g, pupils, r, t, hue, p, mist) {             // growth crusting at the edge of each window the picture comes through
      const T = t / 1000, al = (1 - p) * (1 - 0.6 * mist);
      g.save(); g.globalCompositeOperation = 'lighter';
      for (const [px, py] of pupils) { stamp(g, ring(), px, py, r / RING, 0.7 * al); growth(g, rosette(75, 12), px, py, r * 1.3, T * 0.03, 1, 0.7 * al, 85, T); }
      g.restore(); g.globalAlpha = 1;
    },
  };

  DreamStyle.register('smoke', {
    eye: { draw: eye, irisWorld, pupilShape },
    life: { draw: life },
    face: { draw: face, MODES: FACES },
    motif: { third, mandala, penrose: shapeMotif, stairs: shapeMotif, fork: shapeMotif, cube: shapeMotif },
    back: { mask: backMask },
    sky: { clouds: skyClouds },
    fire: { flames },
    trance: { back: tranceBack, eye: tranceEye },
    you,
    air: { draw: air },
  });
})(typeof window !== 'undefined' ? window : globalThis);
