/* Dream – the style world "organic" (#322): growing things in neon on black, seen as in a trance. Ferns unrolling
   and growing, blossoms opening, cells dividing, trees, leaves and the veins in them breathing, Turing patterns – the
   stripes reaction and diffusion leave – growing and flowing, corals branching, seed capsules opening. No mushrooms
   (that is the world of magic mushrooms), no smoke or lichen, no lights of the deep sea.

   What today's look shows as signs has its own form here: a cell dividing instead of a heart, a blossom opening
   instead of a star, buds rising instead of letters, a tree or a coral instead of today's tree. Of a face there is what
   the face rule lets through (static/dreamvis.js) – the nose, in the rare moment, as two lines and a bud on its tip.

   Everything is plain paths, fills and lines – no blur, no shadow, no filter: old phones. On a weak device (the tier
   the pages hand the air, and the motifs' own tier: 2 all of it, 0 the least) it draws fewer petals, leaflets and
   veins and a coarser Turing pattern. Registers itself with the style layer (static/dreamstyle.js). */
(function (root) {
  'use strict';
  const { DreamBrush, DreamVis, DreamLife, DreamEye, DreamStyle } = root;
  const { TAU, clamp, lerp, smooth, rng, hash, noise2, curve, lids, faceFrame, skeleton, kaleido, night } = DreamBrush;
  const PI = Math.PI, ease = x => 1 - Math.pow(1 - clamp(x), 3), seg = (x, a, b) => clamp((x - a) / (b - a));

  // ---------- the materials: neon on black ----------
  const STAIN = [322, 282, 188, 104, 38];              // fuchsia, violet, cyan, leaf green, amber
  const stain = hue => STAIN[Math.floor((((hue || 0) % 360) + 360) % 360 / 72)];
  const col = (h, l, a) => `hsla(${((h % 360) + 360) % 360},88%,${l}%,${a})`;
  const wh = a => `rgba(250,252,255,${a})`;
  const ng = h => { h = ((h % 360) + 360) % 360; return h > 75 && h < 165 ? h + 100 : h; };   // never a pure green (see `you`)
  let TIER = 2;                                        // how much a device keeps up with: told by the page through the air
  const many = (n2, n1, n0) => (TIER >= 2 ? n2 : TIER === 1 ? n1 : n0);
  const fine = n => (TIER >= 2 ? n : Math.max(6, Math.round(n * (TIER === 1 ? 0.7 : 0.45))));   // points along a curve

  function lines(c, list, style, w, close) {
    if (!list.length) return;
    c.strokeStyle = style; c.lineWidth = Math.max(0.5, w); c.lineJoin = 'round'; c.lineCap = 'round'; c.beginPath();
    for (const P of list) { if (P.length < 2) continue; c.moveTo(P[0][0], P[0][1]); for (let i = 1; i < P.length; i++) c.lineTo(P[i][0], P[i][1]); if (close) c.closePath(); }
    c.stroke();
  }
  function dots(c, P, r, style, step = 1) {            // small round bodies: vesicles, granules, nucleoli
    if (r <= 0) return;
    c.fillStyle = style; c.beginPath();
    for (let i = 0; i < P.length; i += step) { c.moveTo(P[i][0] + r, P[i][1]); c.arc(P[i][0], P[i][1], r, 0, TAU); }
    c.fill();
  }
  function holes(c, P, r, style, w) {                  // small open rings: the pores of a lattice shell
    if (r <= 0) return;
    c.strokeStyle = style; c.lineWidth = Math.max(0.5, w); c.beginPath();
    for (const [x, y] of P) { c.moveTo(x + r, y); c.arc(x, y, r, 0, TAU); }
    c.stroke();
  }
  const ring = (x, y, r, n = 40, a0 = 0, a1 = TAU) => Array.from({ length: n + 1 }, (_, k) => { const an = a0 + (a1 - a0) * k / n; return [x + Math.cos(an) * r, y + Math.sin(an) * r]; });
  // a living outline: a round that never quite is one – three slow waves run round it, each its own way
  function blob(x, y, r, amp, seed, T, n = 48, sx = 1, sy = 1) {
    const p1 = (seed * 1.7) % TAU, p2 = (seed * 2.9) % TAU, p3 = (seed * 4.3) % TAU, P = [];
    n = fine(n);
    for (let i = 0; i <= n; i++) {
      const an = i / n * TAU, rr = r * (1 + amp * (0.6 * Math.sin(2 * an + p1 + T * 0.7) + 0.4 * Math.sin(3 * an + p2 - T * 0.9) + 0.25 * Math.sin(5 * an + p3 + T * 1.3)));
      P.push([x + Math.cos(an) * rr * sx, y + Math.sin(an) * rr * sy]);
    }
    return P;
  }
  function fillPath(c, P, style) { c.fillStyle = style; c.beginPath(); P.forEach((q, i) => c[i ? 'lineTo' : 'moveTo'](q[0], q[1])); c.closePath(); c.fill(); }
  const toward = (P, x, y, k) => P.map(([px, py]) => [x + (px - x) * k, y + (py - y) * k]);
  // a membrane: the outline drawn as two thin layers, the cytoplasm a faint tint inside
  function membrane(c, P, x, y, hue, al, w, mono, fill = 0.16) {
    if (fill > 0) fillPath(c, P, mono ? wh(al * fill * 2) : col(hue, 42, al * fill));
    lines(c, [P], mono ? wh(al * 0.9) : col(hue, 66, al * 0.9), w, true);
    lines(c, [toward(P, x, y, 0.9)], mono ? wh(al * 0.45) : col(hue + 20, 72, al * 0.45), w * 0.5, true);
  }
  // one cell at (x, y), radius r: membrane, a nucleus with its nucleolus, a few vesicles drifting in it
  function cell(c, x, y, r, hue, al, T, mono, seed = 1) {
    if (al <= 0.004 || r <= 0.6) return;
    const B = blob(x, y, r, 0.06, seed, T, r > 20 ? 48 : 24);
    membrane(c, B, x, y, hue, al, r * 0.05, mono);
    const nx = x + Math.cos(seed + T * 0.2) * r * 0.16, ny = y + Math.sin(seed * 1.3 + T * 0.17) * r * 0.14, N = blob(nx, ny, r * 0.36, 0.05, seed + 3, T * 1.2, 24);
    fillPath(c, N, mono ? wh(al * 0.55) : col(hue + 150, 48, al * 0.55));
    lines(c, [N], mono ? wh(al * 0.8) : col(hue + 150, 70, al * 0.8), r * 0.03, true);
    dots(c, [[nx + r * 0.08, ny - r * 0.06]], r * 0.09, mono ? wh(al) : col(hue + 170, 80, al));
    if (r > 8) dots(c, Array.from({ length: 5 }, (_, k) => { const an = k * 2.4 + seed + T * (0.15 + 0.03 * k), rr = r * (0.55 + 0.12 * Math.sin(k * 1.9 + seed)); return [x + Math.cos(an) * rr, y + Math.sin(an) * rr]; }), r * 0.055, mono ? wh(al * 0.8) : col(hue + 40, 72, al * 0.8));
  }
  // a cell dividing: q 0 one round cell, 1 two daughters still touching at a waist; between, the spindle
  function divide(c, x, y, r, q, hue, al, T, mono, seed = 1, ang = 0) {
    if (al <= 0.004 || r <= 0.6) return;
    q = clamp(q);
    const rho = r * (1 - 0.28 * q), d = rho * 0.92 * smooth(q), n = r > 20 ? 64 : 32, ca = Math.cos(ang), sa = Math.sin(ang), P = [];
    for (let i = 0; i <= n; i++) {                     // the outline of two overlapping rounds, seen from the middle
      const th = i / n * TAU, ct = Math.cos(th), st = Math.sin(th), h2 = rho * rho - d * d * st * st;
      let R = h2 > 0 ? Math.abs(d * ct) + Math.sqrt(h2) : rho * 0.4;
      R *= 1 + 0.04 * Math.sin(3 * th + T * 1.1 + seed);
      const lx = ct * R, ly = st * R * (1 - 0.18 * smooth(q) * Math.exp(-ct * ct * 8));   // the waist pinches in
      P.push([x + lx * ca - ly * sa, y + lx * sa + ly * ca]);
    }
    membrane(c, P, x, y, hue, al, r * 0.05, mono);
    const at = k => [x + k * ca, y + k * sa];
    if (q > 0.25 && q < 0.85) {                        // the spindle between the poles
      const s = Math.sin(PI * seg(q, 0.25, 0.85)), L = [];
      for (let k = -3; k <= 3; k++) { const P2 = []; for (let j = 0; j <= 8; j++) { const u = j / 8 - 0.5, lx = u * d * 2.2, ly = k * rho * 0.07 * Math.sin(PI * (u + 0.5)); P2.push([x + lx * ca - ly * sa, y + lx * sa + ly * ca]); } L.push(P2); }
      lines(c, L, mono ? wh(al * 0.4 * s) : col(hue + 60, 72, al * 0.5 * s), r * 0.012);
    }
    const nr = r * 0.3 * (1 - 0.2 * q);
    for (const sd of q > 0.3 ? [-1, 1] : [0]) {
      const [nx, ny] = at(sd * d * 1.05), N = blob(nx, ny, nr, 0.06, seed + sd, T * 1.2, 20);
      fillPath(c, N, mono ? wh(al * 0.55) : col(hue + 150, 48, al * 0.55));
      dots(c, [[nx, ny]], nr * 0.28, mono ? wh(al) : col(hue + 170, 80, al));
    }
  }
  // a petal (or a leaf without its veins) from (x, y) towards ang, len long, w wide: two soft curves meeting at a tip
  function petal(x, y, ang, len, w, n = 10) {
    const ca = Math.cos(ang), sa = Math.sin(ang), at = (u, v) => [x + u * ca - v * sa, y + u * sa + v * ca], P = [];
    n = fine(n);
    for (let i = 0; i <= n; i++) { const u = i / n; P.push(at(u * len, Math.sin(PI * Math.pow(u, 0.8)) * w)); }
    for (let i = n - 1; i >= 1; i--) { const u = i / n; P.push(at(u * len, -Math.sin(PI * Math.pow(u, 0.8)) * w)); }
    return P;
  }
  // a blossom opening: open 0 a closed bud, 1 wide open; two rings of petals, stamens with pollen in the middle
  function blossom(c, x, y, r, open, hue, al, T, mono, n = 6, seed = 1) {
    if (al <= 0.004 || r <= 0.6) return;
    open = clamp(open);
    const br = 1 + 0.05 * Math.sin(T * 1.3 + seed), turn = seed + T * 0.05, outer = [], inner = [];
    for (let i = 0; i < n; i++) {
      const an = i / n * TAU + turn, an2 = an + PI / n, k = 0.3 + 0.7 * open;
      outer.push(petal(x, y, an, r * k * br, r * (0.12 + 0.2 * open), r > 20 ? 10 : 6));
      inner.push(petal(x, y, an2, r * 0.62 * k * br, r * (0.08 + 0.14 * open), r > 20 ? 8 : 5));
    }
    for (const P of outer) fillPath(c, P, mono ? wh(al * 0.3) : col(hue, 50, al * 0.3));
    lines(c, outer, mono ? wh(al * 0.9) : col(hue, 66, al * 0.9), r * 0.03, true);
    lines(c, inner, mono ? wh(al * 0.7) : col(hue + 30, 72, al * 0.7), r * 0.025, true);
    if (open > 0.3) {
      const m = r > 20 ? many(12, 9, 6) : 6, S = [], tips = [];
      for (let i = 0; i < m; i++) { const an = i / m * TAU - turn * 1.3, l = r * 0.32 * seg(open, 0.3, 1) * (0.8 + 0.2 * Math.sin(T * 2 + i)); const tip = [x + Math.cos(an) * l, y + Math.sin(an) * l]; S.push([[x, y], tip]); tips.push(tip); }
      lines(c, S, mono ? wh(al * 0.6) : col(hue + 80, 70, al * 0.6), r * 0.012);
      dots(c, tips, r * 0.035, mono ? wh(al) : col(46, 80, al));
    }
    dots(c, [[x, y]], r * 0.08, mono ? wh(al) : col(hue + 150, 66, al));
  }
  // a fern frond from (x, y) towards ang, len long: its tip still rolled in a spiral (a fiddlehead) until `u` of it has
  // opened; pairs of leaflets along what is open, larger the longer they have been out. side: which way it rolls.
  function frond(x, y, ang, len, u, T, side = 1, ph = 0, n = 40) {
    const P = [[x, y]], L = [], n0 = n;
    n = fine(n);
    let a = ang, px = x, py = y;
    u = clamp(u);
    for (let i = 1; i <= n; i++) {
      const s = i / n, coil = s > u ? Math.pow((s - u) / (1.04 - u), 1.6) * 0.55 : 0;
      a += side * (0.012 + coil + 0.01 * Math.sin(T * 0.8 + s * 4 + ph)) * n0 / n;
      px += Math.cos(a) * len / n; py += Math.sin(a) * len / n; P.push([px, py]);
      if (i % 3 === 0 && s < u) {                      // leaflets: out of the spine, at a slant towards the tip
        const out = len * 0.18 * Math.min(1, (u - s) * 3) * (1 - s * 0.6), sw = 0.08 * Math.sin(T * 1.1 + i * 0.4 + ph);
        for (const sd of [-1, 1]) { const b = a + sd * (1.05 - 0.3 * s) + sw; L.push([[px, py], [px + Math.cos(b) * out, py + Math.sin(b) * out]]); }
      }
    }
    return { P, L };
  }
  function drawFrond(c, F, w, style, leafStyle) {
    lines(c, [F.P], style, w);
    lines(c, F.L, leafStyle, w * 1.6);
  }
  // a leaf with its veins: a midrib, side veins in pairs; the leaf breathes – wider and narrower
  function leaf(c, x, y, len, ang, hue, al, T, mono, seed = 1) {
    if (al <= 0.004 || len <= 1) return;
    const br = 1 + 0.07 * Math.sin(T * 1.1 + seed), w = len * 0.32 * br, ca = Math.cos(ang), sa = Math.sin(ang), at = (u, v) => [x + u * ca - v * sa, y + u * sa + v * ca];
    const O = petal(x, y, ang, len, w, len > 30 ? 14 : 8);
    fillPath(c, O, mono ? wh(al * 0.25) : col(hue, 44, al * 0.25));
    lines(c, [O], mono ? wh(al * 0.9) : col(hue, 64, al * 0.9), len * 0.025, true);
    const V = [[at(0, 0), at(len * 0.95, 0)]], k = len > 30 ? many(7, 5, 4) : 4;
    for (let i = 1; i <= k; i++) { const u = i / (k + 1) * 0.9, e = Math.sin(PI * Math.pow(u + 0.12, 0.8)) * w * 0.85; for (const sd of [-1, 1]) V.push([at(u * len, 0), at((u + 0.13) * len, sd * e * 0.6), at((u + 0.2) * len, sd * e)]); }
    lines(c, V, mono ? wh(al * 0.6) : col(hue + 40, 72, al * 0.6), len * 0.012);
  }
  // a seed capsule opening: its valves part from the tip and turn outwards, the seeds show and fall
  function capsule(c, x, y, r, open, hue, al, T, mono, seed = 1) {
    if (al <= 0.004 || r <= 0.6) return;
    open = clamp(open);
    const n = 5, V = [];
    for (let i = 0; i < n; i++) { const an = -PI / 2 + (i - (n - 1) / 2) * (0.22 + 0.5 * open); V.push(petal(x, y + r * 0.4, an, r * 1.1, r * 0.22, 8)); }
    fillPath(c, blob(x, y + r * 0.3, r * 0.4, 0.04, seed, T, 20, 1, 1.2), mono ? wh(al * 0.35) : col(hue + 20, 45, al * 0.35));
    for (const P of V) fillPath(c, P, mono ? wh(al * 0.2) : col(hue, 44, al * 0.22));
    lines(c, V, mono ? wh(al * 0.9) : col(hue, 64, al * 0.9), r * 0.04, true);
    if (open > 0.2) {
      const S = [], q = seg(open, 0.2, 1);
      for (let i = 0; i < 9; i++) { const an = -PI / 2 + (i - 4) * 0.22, d = r * (0.3 + 0.9 * q * (0.5 + 0.5 * hash(seed, i))); S.push([x + Math.cos(an) * d, y + r * 0.4 + Math.sin(an) * d + q * q * r * 0.5 * hash(seed + 1, i)]); }
      dots(c, S, r * 0.07, mono ? wh(al * q) : col(46, 76, al * q));
    }
  }
  // a vein from (x, y) towards ang: a wavering line; branches split off it, each finer
  function vein(x, y, ang, len, n, T, ph, sway = 0.25) {
    const P = [[x, y]];
    for (let i = 1; i <= n; i++) { const a = ang + Math.sin(T * 0.5 - i * 0.6 + ph) * sway * (i / n) + Math.sin(i * 2.3 + ph * 2) * 0.18; P.push([P[i - 1][0] + Math.cos(a) * len / n, P[i - 1][1] + Math.sin(a) * len / n]); }
    return P;
  }
  function vessels(x, y, ang, len, depth, T, ph, grown = 1, out = []) {   // a branching tree of veins: [{ P, d }]
    const k = clamp(grown * 4 - depth); if (k <= 0) return out;
    const P = vein(x, y, ang, len * k, 6, T, ph + depth * 1.3); out.push({ P, d: depth });
    if (depth < 3 && k >= 1) { const e = P[P.length - 1]; vessels(e[0], e[1], ang - 0.45, len * 0.7, depth + 1, T, ph + 1.1, grown, out); vessels(e[0], e[1], ang + 0.4, len * 0.68, depth + 1, T, ph + 2.3, grown, out); }
    return out;
  }
  function drawVessels(c, V, hue, al, w, T, mono, pulse = true) {
    for (let d = 0; d <= 3; d++) { const L = V.filter(v => v.d === d).map(v => v.P); if (L.length) lines(c, L, mono ? wh(al * (0.9 - d * 0.12)) : col(hue + d * 8, 58 + d * 4, al * (0.9 - d * 0.12)), w * Math.pow(0.62, d)); }
    if (!pulse) return;
    const B = [];                                      // what the blood carries: a bead running along each vein
    V.forEach((v, i) => { const u = (T * 0.6 + i * 0.37) % 1, j = Math.min(v.P.length - 1, Math.floor(u * (v.P.length - 1))); B.push(v.P[j]); });
    dots(c, B, w * 0.55, mono ? wh(al) : col(hue + 40, 78, al));
  }
  // ---------- a Turing pattern: the stripes reaction and diffusion make, growing and flowing ----------
  // A sum of waves of one length in many directions has the look of what an activator and an inhibitor leave behind
  // (labyrinths, stripes that fork and end); its zero line is found once per moment on a small grid (marching squares)
  // and kept for the next draw of the same moment. A weak device takes a coarser grid.
  const TURING = new Map();
  function turingLines(seed, T, G) {
    const key = `${seed}|${G}|${Math.round(T * 8)}`;
    let L = TURING.get(key);
    if (L) return L;
    const r = rng(seed * 977 + 13), K = 7, W = [];
    for (let i = 0; i < K; i++) W.push([(i + r() * 0.8) / K * PI, r() * TAU, r() < 0.5 ? -1 : 1]);
    const Tq = Math.round(T * 8) / 8, k = TAU / 6.5 * (G / 32), th = 0.6 * Math.sin(Tq * 0.21 + seed), v = new Float32Array((G + 1) * (G + 1));
    for (let y = 0; y <= G; y++) for (let x = 0; x <= G; x++) {
      let s = 0; for (const [an, ph, dir] of W) s += Math.cos(k / (G / 32) * (x * 32 / G * Math.cos(an) + y * 32 / G * Math.sin(an)) + ph + dir * Tq * 0.18);
      v[y * (G + 1) + x] = s - th;
    }
    L = [];
    const at = (x, y) => v[y * (G + 1) + x], cut = (x0, y0, a, x1, y1, b) => { const u = a / (a - b); return [(x0 + (x1 - x0) * u) / G, (y0 + (y1 - y0) * u) / G]; };
    for (let y = 0; y < G; y++) for (let x = 0; x < G; x++) {
      const a = at(x, y), b = at(x + 1, y), cc = at(x + 1, y + 1), d = at(x, y + 1), E = [];
      if ((a > 0) !== (b > 0)) E.push(cut(x, y, a, x + 1, y, b));
      if ((b > 0) !== (cc > 0)) E.push(cut(x + 1, y, b, x + 1, y + 1, cc));
      if ((cc > 0) !== (d > 0)) E.push(cut(x + 1, y + 1, cc, x, y + 1, d));
      if ((d > 0) !== (a > 0)) E.push(cut(x, y + 1, d, x, y, a));
      if (E.length >= 2) L.push([E[0], E[1]]);
      if (E.length === 4) L.push([E[2], E[3]]);
    }
    if (TURING.size > 12) TURING.delete(TURING.keys().next().value);
    TURING.set(key, L);
    return L;
  }
  // the pattern in a round of radius R around (x, y), grown out to `grow` of it; w its line width
  function turing(c, x, y, R, T, seed, style, w, grow = 1, G = many(32, 24, 16)) {
    const S = turingLines(seed, T, G), lim = (grow * 0.5) ** 2, P = [];
    for (const [[x0, y0], [x1, y1]] of S) {
      const mx = (x0 + x1) / 2 - 0.5, my = (y0 + y1) / 2 - 0.5;
      if (mx * mx + my * my > lim) continue;
      P.push([[x + (x0 - 0.5) * 2 * R, y + (y0 - 0.5) * 2 * R], [x + (x1 - 0.5) * 2 * R, y + (y1 - 0.5) * 2 * R]]);
    }
    lines(c, P, style, w);
  }

  // ---------- the eye: a membrane for a lid, cilia for lashes, a lattice shell round the nucleus ----------
  function eye(g, cx, cy, a, b, mirror, p) {
    const up = Math.max(0.02, p.open * (1 - p.blink) * (1 - 0.25 * p.squint)), lo = (0.82 + 0.1 * p.open) * (1 - 0.35 * p.squint);
    const L = lids(cx, cy, a, b, mirror, up, lo), o = L.o, T = performance.now() / 1000, hint = p.crease || 0, look = p.look, hue = stain(look.hue);
    const R = Math.min(a * 0.5, b * 1.02), ix = cx + p.gx * a * 0.34 * (mirror ? 0.96 : 1), iy = cy + p.gy * b * 0.32, idx = mirror ? 1 : 0;
    const U = [], Lo = [];
    for (let k = 0; k <= 24; k++) { U.push(L.upper(k / 24)); Lo.push(L.lower(k / 24)); }
    g.save();
    if (p.browAl > 0.01) {                             // the brow, when it comes: a fern frond, its leaflets upwards
      const E = p.brow;
      let by0 = cy - b * 1.6 + b * E.inner, by2 = cy - b * 1.7 + b * E.outer, bpy = cy - b * (1.95 + 0.35 * look.arch) + b * E.peak;
      const room = Math.min(by0, by2, bpy) - b * 0.25;
      if (room < 0) { by0 -= room; by2 -= room; bpy -= room; }
      const P = curve([[cx - o * a * 0.8, by0], [cx + o * a * 0.38, bpy], [cx + o * a * 1.02, by2]], 10);
      g.globalAlpha = p.browAl;
      lines(g, [P], col(hue + 30, 64, 0.9), a * 0.03 * look.brow);
      const LF = []; for (let i = 1; i < P.length - 1; i += many(1, 2, 2)) { const [x0, y0] = P[i - 1], [x1, y1] = P[i + 1], d0 = Math.atan2(y1 - y0, x1 - x0) - PI / 2 * o + 0.4 * o, l = a * 0.14 * look.brow * Math.sin(PI * i / (P.length - 1)) * (1 + 0.1 * Math.sin(T + i)); LF.push(petal(P[i][0], P[i][1], d0, l, l * 0.25, 5)); }
      lines(g, LF, col(hue + 60, 70, 0.6), a * 0.007, true);
      g.globalAlpha = 1;
    }
    if (hint > 0.01) lines(g, [U.map(([x, y], i) => [x, y - b * 0.3 * Math.sin(PI * i / 24)])], col(hue + 40, 66, 0.5 * hint), a * 0.012);
    g.save(); L.path(g); g.clip();
    g.fillStyle = '#03060a'; g.fillRect(cx - a, cy - b * 1.6, 2 * a, 3.2 * b);
    // around the iris a blossom: two rings of petals, opening and closing a little with the eye's breath
    const np = many(12, 9, 7), br = 0.5 + 0.5 * Math.sin(T * 0.9 + idx), P1 = [], P2 = [];
    for (let k = 0; k < np; k++) {
      const an = k / np * TAU + T * 0.03 * (mirror ? -1 : 1);
      P1.push(petal(ix + Math.cos(an) * R * 0.9, iy + Math.sin(an) * R * 0.9, an, R * (1.05 + 0.15 * br), R * 0.32, 8));
      P2.push(petal(ix + Math.cos(an + PI / np) * R * 0.9, iy + Math.sin(an + PI / np) * R * 0.9, an + PI / np, R * (0.7 + 0.1 * br), R * 0.22, 6));
    }
    for (const P of P1) fillPath(g, P, col(hue, 40, 0.18));
    lines(g, P1, col(hue, 62, 0.5), a * 0.007, true); lines(g, P2, col(hue + 40, 66, 0.4), a * 0.005, true);
    g.save(); g.beginPath(); g.arc(ix, iy, R, 0, TAU); g.clip();
    g.fillStyle = '#02040a'; g.fillRect(ix - R, iy - R, R * 2, R * 2);
    p.iris(ix, iy, R);                                 // the dream, a world of its own, and whoever is mirrored in it
    g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
    // the envelope of a nucleus over it: a double ring with pores in it
    lines(g, [blob(ix, iy, R * 0.96, 0.015, 3 + idx, T, 48), blob(ix, iy, R * 0.9, 0.015, 5 + idx, T, 48)], col(hue + 150, 68, 0.4), R * 0.02, true);
    dots(g, ring(ix, iy, R * 0.93, many(18, 14, 10)).slice(1), R * 0.022, col(hue + 170, 78, 0.6));
    const pr = R * p.pupil;
    if (p.pupilMix < 0.99) {                           // the pupil: a bud that breathes – its sepals part a little as it swells
      const bb = Math.sin(T * 1.4 + idx), V = blob(ix, iy, pr * (1 + 0.06 * bb), 0.05, 7 + idx, T, 36), C = [];
      g.globalAlpha = 1 - p.pupilMix;
      for (let k = 0; k < 5; k++) { const an = k / 5 * TAU + 0.3 + idx; C.push(petal(ix + Math.cos(an) * pr * 0.7, iy + Math.sin(an) * pr * 0.7, an, pr * (0.45 + 0.12 * (1 + bb)), pr * 0.22, 6)); }
      for (const P of C) fillPath(g, P, 'rgba(2,3,8,.92)');
      fillPath(g, V, '#020308'); lines(g, [V], col(hue + 150, 60, 0.35), R * 0.012, true);
    }
    if (p.pupilMix > 0.01) { g.globalAlpha = p.pupilMix; p.pupilShape(ix, iy, pr, R); }
    g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
    if (p.reflect) p.reflect(ix, iy, R);
    g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
    dots(g, [[ix - R * 0.36, iy - R * 0.38]], R * 0.1, wh(0.85)); dots(g, [[ix + R * 0.3, iy + R * 0.27]], R * 0.04, wh(0.5));
    g.restore(); g.restore();
    // the lids: a stem of two lines; the lashes: small fern tips, each still rolled at its end
    lines(g, [U], col(hue, 64, 0.95), a * 0.02); lines(g, [U.map(([x, y]) => [x, y - b * 0.06])], col(hue + 30, 70, 0.5), a * 0.008);
    lines(g, [Lo], col(hue + 150, 60, 0.55), a * 0.01);
    const nl = many(11, 9, 7), LS = [];
    for (let i = 0; i < nl; i++) {
      const k = i / (nl - 1), q = L.upper(0.2 + k * 0.72), an = -PI / 2 + o * (0.1 + 0.8 * look.curl * k * k), len = a * (0.1 + 0.26 * Math.pow(k, 1.2)) * look.lashes * (0.35 + 0.65 * up);
      LS.push(frond(q[0], q[1], an, len, 0.45 + 0.2 * Math.sin(T * 0.5 + i), T, o, i + idx * 3, 12).P);
    }
    lines(g, LS, col(hue + 60, 70, 0.8), a * 0.009);
    g.restore();
    return [ix, iy];
  }
  // what is in an iris: the dream as every world shows it (static/dreameye.js) – but a fire is warm vesicles rising
  function irisWorld(g, style, ix, iy, R, mirror, al, o) {
    if (style !== 'fire' && style !== 'embers') { DreamEye.irisWorld(g, style, ix, iy, R, mirror, al, o); return; }
    const T = performance.now() / 1000, heat = o.heat === undefined ? 1 : o.heat, n = style === 'fire' ? 18 : 9;
    g.save(); g.translate(ix, iy);
    g.globalAlpha = al; g.fillStyle = '#170608'; g.fillRect(-R, -R, R * 2, R * 2);
    o.pic(0, 0, R * 2.3, al * 0.3);
    g.globalCompositeOperation = 'lighter'; g.globalAlpha = 1;
    for (let k = 0; k < n; k++) {
      const u = (T / (1.6 + (k % 4) * 0.3) + k * 0.37) % 1, x = Math.sin(k * 2.4 + u * 3) * R * 0.7, y = R * (0.95 - 1.9 * u * (0.5 + 0.5 * heat)), rr = R * (0.07 + 0.05 * ((k * 7) % 5) / 4), a2 = al * Math.sin(PI * u);
      holes(g, [[x, y]], rr, col(15 + k * 6, 60, a2 * 0.9), rr * 0.25); dots(g, [[x, y]], rr * 0.35, col(40 + k * 4, 70, a2));
    }
    g.restore();
  }
  // A pupil that is not round. The soft shimmers and the cat's slit are every world's (static/dreameye.js); what
  // today's look draws as a sign grows here: for 'heart' a cell dividing, for 'star' a blossom opening and closing,
  // for 'spiral' the rolled tip of a fern.
  function pupilShape(g, shape, x, y, pr, R, mirror, o) {
    if (shape !== 'heart' && shape !== 'star' && shape !== 'spiral') { DreamEye.pupilShape(g, shape, x, y, pr, R, mirror, o); return; }
    const al = g.globalAlpha, T = (o.now === undefined ? performance.now() : o.now) / 1000, beat = o.beat || 0, dir = mirror ? -1 : 1, base = stain(o.hue);
    g.save();
    g.beginPath(); g.arc(x, y, pr * 1.08, 0, TAU); g.fillStyle = '#020308'; g.fill();
    g.globalAlpha = al;
    if (shape === 'heart') divide(g, x, y, pr * 0.62 * (1 + 0.1 * beat), 0.75 + 0.2 * Math.sin(T * 0.9), o.fire ? 15 : 322, al, T * (o.fire ? 3 : 1.5), false, 2, 0.2 * dir);
    else if (shape === 'star') blossom(g, x, y, pr * 0.9 * (1 + 0.1 * beat), 0.6 + 0.4 * Math.sin(T * 0.7), base, al, T, false, 5, 4);
    else { const F = frond(x - pr * 0.55 * dir, y + pr * 0.7, -PI / 2 + 0.3 * dir, pr * 2.2, 0.35 + 0.15 * Math.sin(T * 0.6), T, dir, 1, 36); drawFrond(g, F, pr * 0.07 * (1 + 0.4 * beat), col(base, 64, al), col(104, 66, al * 0.8)); }
    g.restore(); g.globalAlpha = al;
  }

  // ---------- what lives around the eyes and drifts through the windows ----------
  // One living thing d at age ms, faded in and out by env, drawn at size s, its drifting height y (static/dreamlife.js
  // describes d and o). 'lighter' is set by the caller.
  function life(g, d, age, env, s, y, o) {
    const T = age / 1000, r = rng(((d.born || 0) * 7 + d.x * 13 + (d.spin || 1) * 101) | 0), x = d.x, hue = stain(d.hue), kind = d.kind, spin = d.spin || 1, sd = ((d.born || 0) % 97) + 1;
    g.globalAlpha = 1;
    if (kind === 'bloom') {                            // a blossom opening, a cell dividing beside it
      blossom(g, x, y, s * 0.55, ease(age / 3000) * (0.85 + 0.15 * Math.sin(T * 0.8)), hue, env, T, false, many(7, 6, 5), sd);
      divide(g, x + s * 0.6 * spin, y + s * 0.45, s * 0.16, (T * 0.25) % 1, hue + 150, env * 0.8, T, false, sd, 0.4);
    } else if (kind === 'mandala') {                   // a fern seen from above: fronds unrolling all round, a blossom in the middle
      const n = many(8, 6, 5), u = ease(age / 4000), Fs = [];
      for (let k = 0; k < n; k++) Fs.push(frond(x, y, k / n * TAU + T * 0.05 * spin, s * 0.9, u * (0.85 + 0.1 * Math.sin(T * 0.6 + k)), T, Math.sign(spin) || 1, k, many(30, 22, 16)));
      lines(g, Fs.map(F => F.P), col(hue, 64, 0.85 * env), s * 0.018); lines(g, Fs.flatMap(F => F.L), col(hue + 40, 68, 0.7 * env), s * 0.024);
      blossom(g, x, y, s * 0.22, 0.8, hue + 150, env, T, false, 5, sd);
    } else if (kind === 'tree') {                      // a tree growing, leaves coming out at its ends – or a coral branching, polyps opening
      const grown = ease(age / 3500), V = vessels(x, d.y + s * 0.6, -PI / 2 + (r() - 0.5) * 0.5, s * 0.5, 0, T, sd, grown), coral = spin < 0;
      drawVessels(g, V, coral ? 12 : 38, 0.8 * env, s * (coral ? 0.07 : 0.05), T, false, !coral);
      for (const v of V) if (v.d === 3) { const e = v.P[v.P.length - 1], [px, py] = v.P[v.P.length - 2], an = Math.atan2(e[1] - py, e[0] - px);
        if (coral) blossom(g, e[0], e[1], s * 0.08, grown, 330, env, T, false, 8, sd); else leaf(g, e[0], e[1], s * 0.2 * grown, an + Math.sin(T + e[0]) * 0.2, 104, env, T, false, sd); }
    } else if (kind === 'moth') {                      // a seed capsule floating, opening, its seeds falling out
      const k = T * 0.5, px = x + Math.sin(k * 1.3) * s * 1.1, py = y + Math.sin(k * 2.1) * s * 0.5;
      capsule(g, px, py, s * 0.35, 0.5 + 0.5 * Math.sin(T * 0.7), hue, env, T, false, sd);
    } else if (kind === 'bubbles') {                   // pollen rising, each grain a small spiked round
      for (let j = 0; j < 8; j++) {
        const ph = (T + j * 0.55) % 4.5, bx = x + Math.sin(ph * 2 + j) * s * 0.3 + (j - 3.5) * s * 0.09, by = d.y + s * 0.6 - ph * s * 0.5, al = env * Math.min(1, ph * 2, (4.5 - ph) * 1.5), rr = s * (0.04 + 0.025 * (j % 3));
        const sp = []; for (let i = 0; i < 10; i++) { const an = i / 10 * TAU + T + j; sp.push([[bx + Math.cos(an) * rr, by + Math.sin(an) * rr], [bx + Math.cos(an) * rr * 1.45, by + Math.sin(an) * rr * 1.45]]); }
        dots(g, [[bx, by]], rr, col(38 + j * 8, 60, 0.55 * al)); lines(g, sp, col(38 + j * 8, 72, 0.8 * al), s * 0.006);
      }
    } else if (kind === 'aurora') {                    // a fern frond unrolling across
      const F = frond(x - s * 1.8, y + s * 0.2, -0.15, s * 3.6, ease(age / 4500) * 0.95, T, 1, sd, many(48, 36, 24));
      drawFrond(g, F, s * 0.025, col(hue, 64, 0.85 * env), col(104, 66, 0.75 * env));
    } else if (kind === 'orbit') {                     // leaves circling one eye
      const [ex, ey, ea] = o.anchor || [x, y, s * 0.6];
      for (let j = 0; j < 4; j++) { const an = age / (1100 + j * 350) * (j % 2 ? -1 : 1) + j * 1.6; leaf(g, ex + Math.cos(an) * ea * (1.18 + j * 0.1), ey + Math.sin(an) * ea * (0.78 + j * 0.07), ea * 0.25, an + (j % 2 ? -1 : 1) * PI / 2, hue + j * 40, env * 0.9, T, false, j); }
    } else if (kind === 'tear') {                      // a drop falls, and where it lands a sprout comes up and opens two leaves
      const p = age / d.life, fall = Math.min(1, p / 0.55), ty = d.y + fall * fall * s * 9;
      if (p < 0.6) {
        const D = blob(x, ty, s * 0.3, 0.05, sd, T * 2, 24, 0.8 + 0.2 * (1 - fall), 1.1 + 0.3 * fall);
        membrane(g, D, x, ty, hue, 0.85, s * 0.03, false, 0.3);
      } else {
        const q = (p - 0.6) / 0.4, by = d.y + s * 9, h = s * 1.6 * ease(q * 1.5), al = 1 - q * q;
        lines(g, [[[x, by], [x + Math.sin(T * 2) * s * 0.05, by - h]]], col(104, 62, al), s * 0.06);
        for (const sd2 of [-1, 1]) leaf(g, x, by - h, s * 0.7 * ease(q * 2), -PI / 2 + sd2 * 0.9, 104 + sd2 * 20, al, T, false, sd);
      }
    } else if (kind === 'stars') {                     // where today's look bursts into stars: small blossoms open and flash
      const q = age / d.life;
      for (const [an, rr, ph] of d.puffs) {
        const r2 = d.size * rr * (0.7 + 0.5 * q), tw = Math.pow(0.5 + 0.5 * Math.sin(age / 90 + ph * 40), 2), sz = d.size * 0.18 * (d.big || 1) * (1 - q) * (0.6 + ph);
        blossom(g, x + Math.cos(an) * r2, d.y + Math.sin(an) * r2 * 0.7, sz * (0.8 + 0.4 * tw), 0.4 + 0.6 * tw, hue + ph * 200, (1 - q) * (0.5 + 0.5 * tw), age / 1000, false, 5, ph * 9);
      }
    } else if (kind === 'ember') {                     // a warm grain of pollen rising, wavering
      const q = age / d.life, ex = x + Math.sin(age / 300 + spin * 9) * d.size * 6, ey = d.y - q * o.H * 0.75;
      holes(g, [[ex, ey]], d.size * 1.2, `hsla(${(d.hue || 20) + 8},92%,58%,${0.6 * (1 - q)})`, d.size * 0.35); dots(g, [[ex, ey]], d.size * 0.5, `hsla(${(d.hue || 20) + 30},92%,75%,${0.9 * (1 - q)})`);
    } else if (kind === 'fireheart') {                 // where today's look lets a heart rise: a warm cell dividing
      const q = age / d.life;
      divide(g, x + Math.sin(age / 500 + spin * 7) * d.size, d.y - q * o.H * 0.7, d.size * 1.3, 0.4 + 0.5 * q, (d.hue || 10) + 5, 0.9 * (1 - q), T * 2, false, sd, PI / 2);
    } else if (kind === 'sparks') {                    // seeds flying out from where a fire flared up
      const q = age / d.life, out = 1 - (1 - q) * (1 - q), P = [];
      for (const [an, sp] of d.puffs) { const far = d.size * sp * out, a2 = (d.dir || 0) + an; P.push([x + Math.cos(a2) * far, d.y + Math.sin(a2) * far + d.size * 0.3 * q * q]); }
      holes(g, P, d.size * 0.08 * (1.2 - q), `hsla(${(d.hue || 20) + 15},92%,62%,${(1 - q) * 0.9})`, d.size * 0.02); dots(g, P, d.size * 0.03 * (1.2 - q), `hsla(${(d.hue || 20) + 40},92%,75%,${(1 - q)})`);
    } else if (kind === 'zzz') {                       // asleep: buds rise, each larger and a little more open than the last
      const q = age / d.life;
      for (let j = 0; j < 3; j++) { const qj = q - j * 0.14; if (qj > 0) blossom(g, x + Math.sin(age / 500 + j * 2) * d.size * 0.6 + qj * d.size * 1.5, d.y - qj * d.size * 5, d.size * (0.4 + 0.7 * qj), 0.15 + 0.5 * qj, hue + j * 40, 0.9 * (1 - q), T, false, 5, sd + j); }
    } else {                                           // 'cloud', and whatever else: pollen, small leaves and cells turning
      const n = kind === 'cloud' ? 12 : 9;
      for (let k = 0; k < n; k++) {
        const f1 = 0.2 + r() * 0.5, f2 = 0.2 + r() * 0.5, p1 = r() * 9, p2 = r() * 9, rad = s * (0.3 + 1.1 * r()), px = x + Math.sin(T * f1 + p1) * rad, py = y + Math.cos(T * f2 + p2) * rad * 0.8, al = env * (0.5 + 0.4 * Math.sin(T * 2 + k)), sz = s * (0.06 + 0.06 * r());
        if (k % 3 === 0) cell(g, px, py, sz, hue + k * 20, al, T, false, sd + k); else if (k % 3 === 1) leaf(g, px, py, sz * 2.4, T * 0.4 + k, 104 + k * 10, al, T, false, k); else dots(g, [[px, py]], sz * 0.4, col(38, 72, al));
      }
    }
    g.globalAlpha = 1;
  }

  // ---------- the faces of light ----------
  // Three beings of the garden these eyes may belong to. v is the face rule's word: the sign on the forehead comes with
  // the hints, and fainter the jaw (the outline); what grows on the head, the nose and the mouth only in the rare
  // moment, clearly then. The brow is the eye's own. Drawn twice by the page: without `ink` into the mask the dream
  // shines through (so: without colours), with it as the world's own colour over that.
  const FACES = ['bloom', 'fern', 'leaf'];
  const HINT = 1.2, RARE = 1.25;
  function face(c, mode, t, geo, v, ink, inkAl = 1) {
    const mono = ink === undefined, K = mono ? 0.5 : Math.min(1, inkAl * 4.5);
    const mark = DreamVis.of(v, 'mark') * HINT * K, hair = DreamVis.of(v, 'hair') * RARE * K, outline = DreamVis.of(v, 'outline') * RARE * K, mouth = DreamVis.of(v, 'mouth') * RARE * K, nose = DreamVis.of(v, 'nose') * RARE * K;
    if (mark + hair + outline + mouth + nose <= 0.004) return;
    const T = t / 1000, F = faceFrame(geo.cx, geo.ey, geo.half), a = F.u, S = skeleton(geo.cx, geo.ey, geo.half, t);
    const strands = S.filter(k => k.name === 'strand').map(k => k.pts), jaws = S.filter(k => k.name === 'jaw').map(k => k.pts), lip = n => S.find(k => k.name === n).pts;
    const pr = (s, e) => smooth(seg(v.fullForm, s, e)), pH = (s, e) => smooth(seg(v.hintForm, s, e));
    const po = (s, e) => smooth(seg(Math.max(v.fullForm, v.hintForm), s, e));   // the outline is drawn in with the hints already
    const ST = (h, l, al) => (mono ? wh(al) : col(h, l, al));
    const hA = mode === 'bloom' ? 322 : mode === 'fern' ? 104 : 188;
    const wv = (P, k) => P.map(([x, y], i) => [x + Math.sin(T * 1.2 + i * 0.4 + k) * a * 0.05, y]);
    c.save(); c.globalAlpha = 1;
    const la = mark * pH(0.2, 1), m0 = F(0, -2.6);    // the sign on the forehead
    if (la > 0.004) {
      if (mode === 'bloom') blossom(c, m0[0], m0[1], a * 0.85, 0.65 + 0.3 * Math.sin(T * 0.4), hA, la, T, mono, 6, 3);
      else if (mode === 'fern') { const F = frond(m0[0] - a * 0.5, m0[1] + a * 0.6, -PI / 2 + 0.2, a * 1.6, 0.4 + 0.15 * Math.sin(T * 0.4), T, 1, 2, 30); drawFrond(c, F, a * 0.05, ST(hA, 64, 0.9 * la), ST(hA + 30, 70, 0.8 * la)); }
      else leaf(c, m0[0], m0[1] + a * 0.7, a * 1.5, -PI / 2, hA, la, T, mono, 5);
    }
    const ha = hair * pr(0, 0.9);                      // what grows on the head and falls beside it
    if (ha > 0.004) {
      strands.forEach((P0, k) => {
        const i = k % 5, m = pr(0.1 + i * 0.06, 0.6 + i * 0.06), n = Math.max(2, Math.ceil(P0.length * m)), P = wv(P0.slice(0, n), k);
        if (mode === 'bloom') { lines(c, [P], ST(hA + i * 12, 62, 0.6 * ha), a * 0.02); for (let j = 3; j < n; j += 6) blossom(c, P[j][0], P[j][1], a * 0.3, 0.8, hA + j * 6, ha * 0.9, T, mono, 5, k * 7 + j); }
        else if (mode === 'fern') { const LF = []; for (let j = 1; j < n - 1; j += 2) { const an = Math.atan2(P[j + 1][1] - P[j - 1][1], P[j + 1][0] - P[j - 1][0]); for (const sd of [-1, 1]) LF.push(petal(P[j][0], P[j][1], an + sd * 1.1, a * 0.35, a * 0.08, 5)); } lines(c, [P], ST(hA + i * 10, 62, 0.85 * ha), a * 0.03); lines(c, LF, ST(hA + 30, 70, 0.7 * ha), a * 0.015, true); }
        else { const V = [{ P, d: 0 }]; for (let j = 6; j < n; j += 8) vessels(P[j][0], P[j][1], (k < 5 ? PI : 0) + 0.4, a * 0.5, 2, T, j + k, 1, V); drawVessels(c, V, hA + i * 8, 0.85 * ha, a * 0.06, T, mono, false); }
      });
      if (mode === 'bloom') for (let k = -2; k <= 2; k++) { const q = F(k * 1.3, -3.4 + Math.abs(k) * 0.4); blossom(c, q[0], q[1], a * (0.75 - Math.abs(k) * 0.08), 0.5 + 0.4 * pr(0.1 + Math.abs(k) * 0.1, 0.9), hA + k * 25, ha * pr(0.1 + Math.abs(k) * 0.1, 0.9), T, mono, 6, 11 + k); }
      else if (mode === 'fern') { const top = F(0, -2.6); for (let k = -2; k <= 2; k++) { const Fr = frond(top[0] + k * a * 0.5, top[1], -PI / 2 + k * 0.35, a * 2.2, 0.35 + 0.45 * pr(0.2, 1), T, k < 0 ? -1 : 1, k, 30); drawFrond(c, Fr, a * 0.035, ST(hA, 62, 0.85 * ha), ST(hA + 30, 70, 0.7 * ha)); } }
      else for (let k = -2; k <= 2; k++) { const q = F(k * 1.2, -3.2 + Math.abs(k) * 0.4); leaf(c, q[0], q[1] + a * 0.5, a * (1.3 - Math.abs(k) * 0.15), -PI / 2 + k * 0.4, hA + k * 20, ha * pr(0.1 + Math.abs(k) * 0.1, 0.9), T, mono, k + 3); }
    }
    const oa = outline * po(0.2, 1);                   // the jaw: a stem of two lines, small buds along it
    if (oa > 0.004) jaws.forEach((P0, k) => {
      const n = Math.max(2, Math.ceil(P0.length * po(0.2, 0.8))), P = wv(P0.slice(0, n), k);
      lines(c, [P], ST(hA + 20, 66, 0.85 * oa), a * 0.035); lines(c, [P.map(([x, y]) => [x, y - a * 0.12])], ST(hA + 50, 72, 0.5 * oa), a * 0.02);
      dots(c, P, a * 0.05, ST(hA + 150, 72, oa), 3);
    });
    const na = nose * pr(0.3, 1);                      // the nose: two lines, its base, a small bud on its tip
    if (na > 0.004) {
      lines(c, S.filter(k => k.name === 'nose side').map(k => wv(k.pts, 1)).concat([lip('nose base')]), ST(hA + 40, 70, na), a * 0.04);
      for (const q of lip('nose tip')) blossom(c, q[0], q[1], a * 0.22, 0.2, hA + 150, na, T, mono, 5, 9);
    }
    const ma = mouth * pr(0.4, 1);                     // the mouth: closed, a soft colour between the lips, a line through it
    if (ma > 0.004) {
      const up = lip('upper lip'), lw = lip('lower lip');
      c.beginPath(); c.moveTo(up[0][0], up[0][1]); for (const q of up) c.lineTo(q[0], q[1]); for (let i = lw.length - 1; i >= 0; i--) c.lineTo(lw[i][0], lw[i][1]); c.closePath();
      c.fillStyle = ST(hA, 52, 0.55 * ma); c.fill();
      lines(c, [lip('lips')], ST(hA + 40, 72, ma), a * 0.035);
    }
    c.restore(); c.globalAlpha = 1;
  }

  // ---------- the large motifs of a dream window (world-classic.js describes m and o) ----------
  // --- the third eye: looking out of a great blossom – rings of petals opening and closing, ferns unrolling round it.
  // In trance it opens in every window
  function third(c, m, t, dt, o) {
    const [cx, cy] = o.mid, R = Math.min(o.W, o.H) * 0.4 * (1 + 0.03 * o.pulse), T = t / 1000, tier = o.tier == null ? 2 : o.tier, n = [8, 10, 13][tier];
    night(c, cx, cy, R * 1.7, 0.6);
    c.save();
    const nf = [6, 8, 10][tier], Fs = [];
    for (let k = 0; k < nf; k++) Fs.push(frond(cx, cy, k / nf * TAU + PI / nf + T * 0.01, R * 1.4, 0.75 + 0.15 * Math.sin(T * 0.3 + k), T, 1, k, [20, 28, 36][tier]));
    lines(c, Fs.map(F => F.P), col(104, 64, 0.8), R * 0.01); lines(c, Fs.flatMap(F => F.L), col(130, 66, 0.7), R * 0.014);
    for (const [rr, w, h, l] of [[1, 0.26, 322, 0.85], [0.72, 0.2, 282, 0.75]]) {
      const P = []; for (let i = 0; i < n; i++) { const an = (i + (rr < 1 ? 0.5 : 0)) / n * TAU + T * 0.02; P.push(petal(cx + Math.cos(an) * R * 0.38, cy + Math.sin(an) * R * 0.38, an, R * (0.55 * rr + 0.05 * Math.sin(T * 0.7)), R * w * rr, 12)); }
      for (const Q of P) fillPath(c, Q, col(h, 40, 0.2)); lines(c, P, col(h, 66, l), R * 0.009, true);
    }
    c.fillStyle = 'rgba(3,5,10,.94)'; c.beginPath(); c.arc(cx, cy, R * 0.4, 0, TAU); c.fill();
    lines(c, [blob(cx, cy, R * 0.4, 0.03, 4, T * 1.3, 64)], col(188, 70, 0.8), R * 0.012, true);
    c.restore(); c.globalAlpha = 1;
    m.mirror = false;
    o.eye(c, m, dt, cx, cy + R * 0.02, R * 0.32, DreamEye.LOOKS.nymph);
  }
  // --- a mandala: the dream folded in a breathing cell; round it a wreath of leaves with their veins, fern tips
  // unrolling between them and blossoms opening
  function mandala(c, m, t, dt, o) {
    const [cx, cy] = o.mid, R = Math.min(o.W, o.H) * 0.28 * (1 + 0.03 * o.pulse), T = t / 1000, ph = (m.seed % 628) / 100, tier = o.tier == null ? 2 : o.tier;
    night(c, cx, cy, R * 2, 0.55);
    c.save();
    const nl = [8, 10, 12][tier];
    for (let k = 0; k < nl; k++) { const an = k / nl * TAU - T * 0.03; leaf(c, cx + Math.cos(an) * R * 1.08, cy + Math.sin(an) * R * 1.08, R * 0.75, an, 104 + (k % 3) * 20, 0.8, T, false, k); }
    const Fs = []; for (let k = 0; k < nl; k++) { const an = (k + 0.5) / nl * TAU - T * 0.03; Fs.push(frond(cx + Math.cos(an) * R * 1.1, cy + Math.sin(an) * R * 1.1, an, R * 0.8, 0.45 + 0.3 * Math.sin(T * 0.25 + k), T, k % 2 ? 1 : -1, k, [16, 22, 28][tier])); }
    lines(c, Fs.map(F => F.P), col(188, 64, 0.7), R * 0.012); lines(c, Fs.flatMap(F => F.L), col(188, 70, 0.55), R * 0.016);
    for (let k = 0; k < nl; k++) { const an = k / nl * TAU - T * 0.03; blossom(c, cx + Math.cos(an) * R * 2.0, cy + Math.sin(an) * R * 2.0, R * 0.2, 0.55 + 0.4 * Math.sin(T * 0.5 + k), 322 - (k % 2) * 40, 0.85, T, false, 5, k); }
    const W = blob(cx, cy, R, 0.025, m.seed % 9, T * 1.2, 96);
    c.save(); c.beginPath(); W.forEach((q, i) => c[i ? 'lineTo' : 'moveTo'](q[0], q[1])); c.clip(); c.fillStyle = '#000'; c.fill();
    o.softPiece(c, t, (sc, n) => kaleido(sc, o.pic, n, t, ph, o.tier ? 12 : 8), cx, cy, R * 1.5, 1);
    c.restore();
    lines(c, [W], col(322, 70, 0.9), R * 0.018, true); lines(c, [toward(W, cx, cy, 0.94)], col(188, 66, 0.5), R * 0.008, true);
    c.restore(); c.globalAlpha = 1;
  }
  // --- impossible shapes (DreamLife.impossible): every face the dream in a neon colour, the edges two lines like a stem,
  // buds at the corners; on the stairs a cell creeps – always upwards, never arriving
  function shape(c, m, t, dt, o) {
    const sh = DreamLife.impossible(m.kind), [cx, cy] = o.mid, S = Math.min(o.W, o.H) * 0.485 * (1 + 0.025 * o.pulse), T = t / 1000;
    const path = f => { c.beginPath(); for (const [x, y] of f.pts) c.lineTo(x * S, y * S); c.closePath(); };
    night(c, cx, cy, S * 1.15, 0.6);
    c.save(); c.translate(cx, cy); c.rotate((m.seed & 1 ? 1 : -1) * T * TAU / 150 + m.seed % 7);
    sh.faces.forEach((f, i) => {
      c.save(); path(f); c.clip();
      const n = S * 3.1, u = 0.5 + 0.14 * Math.sin(i * 2.1 + t / 9000), v = 0.5 + 0.14 * Math.cos(i * 1.3 + t / 11000);
      c.globalAlpha = f.fade ? 0.4 : f.glass ? 0.2 : 0.85; c.drawImage(o.pic, -u * n, -v * n, n, n);
      c.globalAlpha = (f.glass ? 0.2 : 0.4) * (f.fade ? 0.6 : 1); c.fillStyle = col(STAIN[i % 5], 50 - 25 * f.shade, 1); c.fillRect(-S * 1.1, -S * 1.1, S * 2.2, S * 2.2);
      c.restore();
    });
    c.globalAlpha = 1;
    const strong = [], faint = [], corners = [], seen = new Set();
    for (const f of sh.faces) {
      (f.fade || f.glass || f.wall ? faint : strong).push(f.pts.map(([x, y]) => [x * S, y * S]));
      if (!f.wall && !f.fade && o.tier > 0) for (const [x, y] of f.pts) { const key = Math.round(x * 40) + ':' + Math.round(y * 40); if (!seen.has(key)) { seen.add(key); corners.push([x * S, y * S]); } }
    }
    lines(c, faint, col(188, 66, 0.35), S * 0.004, true);
    lines(c, strong, col(322, 66, 0.9), S * 0.008, true); lines(c, strong.map(P => toward(P, 0, 0, 0.97)), col(282, 70, 0.5), S * 0.003, true);
    corners.forEach((q, i) => blossom(c, q[0], q[1], S * 0.04, 0.4 + 0.3 * Math.sin(T + i), STAIN[i % 5], 0.9, T, false, 5, i));
    if (sh.path) {
      const n = sh.path.length, uu = (t / 620) % n, k = uu | 0, fr = uu - k, e = fr < 0.5 ? 2 * fr * fr : 1 - (-2 * fr + 2) ** 2 / 2, [ax, ay] = sh.path[k], [bx, by] = sh.path[(k + 1) % n];
      const px = lerp(ax, bx, e) * S, py = (lerp(ay, by, e) - 0.03) * S, A = blob(px, py, S * 0.035, 0.22, 3, T * 3, 24, 1 + 0.3 * Math.sin(fr * PI), 1 - 0.2 * Math.sin(fr * PI));
      membrane(c, A, px, py, 96, 0.95, S * 0.004, false, 0.3); dots(c, [[px, py]], S * 0.01, col(282, 70, 0.95));
    }
    c.restore(); c.globalAlpha = 1;
  }

  // ---------- the night behind Dreamy Eyes: where the dream shows (white into bk) ----------
  function backMask(bk, mode, t, w, h, al, o) {
    const m = Math.min(w, h), T = t / 1000;
    bk.save(); bk.globalAlpha = 1;
    if (mode === 'clouds') {                           // great cells rising out of the dark, dividing, sinking back
      for (let k = 0; k < 7; k++) {
        const x = (hash(7, k) * 1.1 - 0.05) * w, s = m * (0.1 + 0.1 * hash(5, k)), y = h + s - (0.4 + 0.4 * hash(8, k)) * h * (0.75 + 0.25 * Math.sin(T * 0.15 + k * 2));
        divide(bk, x, y, s, 0.5 + 0.5 * Math.sin(T * 0.1 + k * 1.3), 0, al * (0.4 + 0.35 * hash(6, k)), T * 0.5 + k, true, k + 1, k);
      }
    } else if (mode === 'fractal') {                   // a Turing pattern growing out from the middle and flowing
      const R = Math.hypot(w, h) * 0.5;
      turing(bk, w / 2, h / 2, R, T * 0.5, 3, wh(al * 0.6), R * 0.025, 0.4 + 0.6 * (0.5 + 0.5 * Math.sin(T * 0.08)));
    } else {                                           // the veins of a great leaf spreading over the dark, breathing
      const V = [], n = 7;
      for (let k = 0; k < n; k++) { const u = (k + 0.5) / n; vessels(w / 2, h * (1.05 - u * 0.9), -PI / 2 + (k % 2 ? 1 : -1) * (0.9 - 0.4 * u), m * (0.38 - 0.15 * u), 1, T * 0.4, k * 1.7, 1, V); }
      lines(bk, [[[w / 2, h * 1.05], [w / 2 + Math.sin(T * 0.2) * m * 0.02, -h * 0.05]]], wh(al * 0.7), m * 0.03);
      for (let d = 1; d <= 3; d++) lines(bk, V.filter(v => v.d === d).map(v => v.P), wh(al * (0.7 - d * 0.1) * (0.85 + 0.15 * Math.sin(T * 0.7 + d))), m * 0.02 * Math.pow(0.6, d - 1));
    }
    bk.restore();
  }

  // ---------- the sky of a dream window: a Turing pattern growing round the middle, leaves drifting in it ----------
  function skyClouds(cg, t, o) {
    const { w, h } = o, T = t / 1000 + o.drift * 40, m = Math.min(w, h), cx = w / 2, cy = h / 2, R = m * 0.3, G = [16, 24, 32][o.tier] || 24;
    turing(cg, cx, cy, R * 2.2 * (1 + 0.1 * o.swell), T * 0.4 + o.index, 5 + o.index, wh(0.5), R * 0.07, 1, G);
    for (let k = 0; k < (o.tier > 0 ? 8 : 4); k++) {
      const an = k * 2.4 + T * 0.02 + o.index, rad = R * (0.8 + 1.0 * noise2(k, 5)) * (1 + 0.12 * o.swell), x = cx + Math.cos(an) * rad * w / m, y = cy + Math.sin(an) * rad * h / m;
      fillPath(cg, petal(x, y, an + T * 0.05, R * (0.4 + 0.3 * noise2(k, 8)), R * 0.12, 8), wh(0.45 + 0.2 * o.swell));
    }
    cg.globalAlpha = 1; cg.globalCompositeOperation = 'source-in';
    o.dream(cg, 0, 0, w, h, 1.2 + 0.1 * Math.sin(T / 19 + o.index), 0.5 + 0.2 * Math.sin(T / 26 + o.index * 1.7), 0.5 + 0.2 * Math.cos(T / 33 + o.index * 2.3));
  }

  // ---------- what fills the night: pollen drifting – specks, and here and there a larger grain ----------
  function air(g, t, o) {
    TIER = o.tier === 0 || o.tier === 1 ? o.tier : 2;
    const T = t / 1000, n = [16, 32, 52][TIER], m = Math.min(o.W, o.H);
    g.save(); g.globalCompositeOperation = 'lighter';
    const P = [], Rg = [];
    for (let i = 0; i < n; i++) {
      const z = 0.3 + 0.7 * hash(41, i), x0 = hash(42, i), y0 = hash(43, i), x = (((x0 + Math.sin(T * 0.3 + i) * 0.01 + noise2(i, T * 0.05) * 0.02) % 1) + 1) % 1, y = (((y0 - T * 0.004 * z) % 1) + 1) % 1;
      (i % 6 === 0 ? Rg : P).push([x * o.W, y * o.H, z]);
    }
    dots(g, P, m * 0.0035 + 0.7, col(188 + T * 6, 70, 0.35));
    holes(g, Rg, m * 0.009, col(322, 70, 0.4), m * 0.0015);
    g.restore();
  }

  // ---------- fire: tongues of living matter reaching up, warm, pollen rising over them ----------
  function flames(g, t, k, side, o) {
    const { W, H } = o, T = t / 1000, n = (W > H ? 11 : 7) * (o.perf > 30 ? 1 : 0.7) | 0, bw = W / n, K = Math.min(1, k), m = Math.min(W, H);
    g.save(); g.globalCompositeOperation = 'lighter';
    for (let i = 0; i < n; i++) {
      const u = (i + 0.5) / n, near = (u - side) / 0.3, hh = H * 0.5 * k * (0.5 + 0.5 * hash(51, i)) * (0.7 + 0.6 * Math.exp(-near * near)) * (0.85 + 0.15 * Math.sin(T * 2.5 + i * 2)), x = u * W;
      for (let j = 0; j < 2; j++) {
        const s = hh * (1 - j * 0.3), wj = bw * (0.55 - j * 0.15), P = [];
        for (let q = 0; q <= 24; q++) {                // a pseudopod: a round tip, its sides wavering
          const v = q / 24, side2 = v < 0.5 ? -1 : 1, yy = v < 0.5 ? v * 2 : (1 - v) * 2, ht = H - s * yy, sw = Math.sin(T * 2.5 + i * 1.7 + yy * 3) * wj * 0.5 * yy;
          P.push([x + sw + side2 * wj * Math.sqrt(1 - yy * yy) * (1 + 0.12 * Math.sin(T * 4 + yy * 9 + i)), ht]);
        }
        fillPath(g, P, `hsla(${18 - j * 30 + Math.sin(T + i) * 10},92%,${48 + j * 8}%,${0.28 * K})`);
        lines(g, [P], `hsla(${30 - j * 30},92%,66%,${0.45 * K})`, m * 0.003);
      }
    }
    const V = [];
    for (let i = 0; i < n * 2; i++) { const q = (T / (1.4 + hash(53, i)) + hash(54, i)) % 1; V.push([(hash(55, i) + Math.sin(q * 7 + i) * 0.02) * W, H - q * H * 0.6 * k]); }
    holes(g, V, m * 0.01, `hsla(30,92%,66%,${0.6 * K})`, m * 0.002);
    g.restore();
  }

  // ---------- the trance (world-classic.js describes p and o) ----------
  function tranceBack(g, t, p, o) {                    // the room darkens; cell walls flow into the eye; veins round it
    const { W, H } = o, T = t / 1000, R = Math.hypot(W, H) * 0.55, few = o.perf <= 45;
    g.fillStyle = `rgba(3,4,10,${0.6 * p.dim})`; g.fillRect(0, 0, W, H);
    g.save(); g.globalCompositeOperation = 'lighter';
    if (p.tun > 0.01) for (let j = 0, n = few ? 7 : 12; j < n; j++) {
      const s = (T / 2 + j / n) % 1, r = R * (1 - s) ** 1.5 + p.A * 0.5;
      lines(g, [blob(p.ex, p.ey, r, 0.05, j, T, few ? 40 : 64)], col(STAIN[j % 5], 62, 0.5 * p.tun * Math.sin(s * PI)), p.A * 0.025 * (1 - s) + 0.8, true);
    }
    if (p.mand > 0.01) {
      const V = [], n = few ? 8 : 12;
      for (let k = 0; k < n; k++) vessels(p.ex + Math.cos(k / n * TAU) * p.A * 1.1, p.ey + Math.sin(k / n * TAU) * p.A * 1.1, k / n * TAU + T * 0.02, p.A * (0.8 + 0.4 * p.mand), few ? 2 : 1, T, k * 1.3, 1, V);
      drawVessels(g, V, 350, 0.7 * p.mand, p.A * 0.05, T, false);
    }
    if (p.pull > 0.01) { const P = []; for (let k = 0; k < 36; k++) { const s = (T / 1.3 + k / 36 * 3.7) % 1, r = R * (1 - s), an = k * 2.399 + s * 5 + T / 1.5; P.push([p.ex + Math.cos(an) * r, p.ey + Math.sin(an) * r * 0.92]); } holes(g, P, p.A * 0.05, col(188, 70, 0.7 * p.pull), p.A * 0.01); }
    g.restore();
  }
  function tranceEye(g, t, p, o) {                     // the third eye: an upright bud opening, petals for its rim, fern tips round it
    const { ex, ey, A } = p, B = A * 0.5 * p.eo, { W, H } = o, T = t / 1000;
    g.save(); g.globalAlpha = 1;
    if (p.dot > 0.01) cell(g, ex, ey, A * 0.25, 322, p.dot, T, false, 2);
    if (p.eo > 0.01) {
      const almond = () => { g.beginPath(); g.moveTo(ex, ey - A); g.quadraticCurveTo(ex + B * 2, ey, ex, ey + A); g.quadraticCurveTo(ex - B * 2, ey, ex, ey - A); };
      almond(); g.fillStyle = 'rgba(3,5,10,.95)'; g.fill();
      g.save(); almond(); g.clip();
      const ir = A * 0.4, H2 = [];
      for (let k = 0; k < 16; k++) { const an = k / 16 * TAU + T * 0.06; H2.push([ex + Math.cos(an) * ir * 1.35, ey + Math.sin(an) * ir * 1.35]); }
      holes(g, H2, ir * 0.14, col(282, 64, 0.5), A * 0.006);
      g.save(); g.beginPath(); g.arc(ex, ey, ir, 0, TAU); g.clip(); g.translate(ex, ey); g.rotate(T / 6); g.translate(-ex, -ey);
      if (o.dream) DreamBrush.cover(g, o.dream, ex - ir, ey - ir, ir * 2, ir * 2); else { g.fillStyle = col(322, 35, 1); g.fill(); }
      g.restore();
      fillPath(g, blob(ex, ey, ir * (0.38 + 0.5 * p.pull), 0.05, 3, T, 32), '#020308');
      dots(g, [[ex - ir * 0.3, ey - ir * 0.34]], ir * 0.1, wh(0.85));
      g.restore();
      const rim = []; for (let k = 0; k <= 40; k++) { const u = k / 40, yy = ey - A + 2 * A * u, xx = ex + B * 2 * 2 * u * (1 - u); rim.push([xx, yy]); }
      const rim2 = rim.map(([x, y]) => [2 * ex - x, y]);
      g.globalAlpha = p.eo;
      lines(g, [rim, rim2], col(322, 66, 1), A * 0.02); lines(g, [rim, rim2].map(P => P.map(([x, y]) => [ex + (x - ex) * 1.08, y])), col(188, 70, 0.5), A * 0.008);
      const Fs = []; for (let k = 0; k < 6; k++) { const sd = k % 2 ? 1 : -1, q = (k >> 1) + 1; Fs.push(frond(ex + sd * B * 1.2, ey - A * 0.5 + q * A * 0.3, sd > 0 ? -0.3 : PI + 0.3, A * 0.5, 0.5 + 0.2 * Math.sin(T * 0.6 + k), T, sd, k, 16)); }
      lines(g, Fs.map(F => F.P), col(104, 66, 0.7), A * 0.008); lines(g, Fs.flatMap(F => F.L), col(130, 70, 0.55), A * 0.01);
      g.globalAlpha = 1;
    }
    if (p.view > 0.01 && o.dream) {                    // through the wide pupil: the dream, large and clear, in a breathing membrane
      const R = Math.min(W, H) * 0.46 * p.view;
      g.globalAlpha = Math.min(1, p.view * 1.2); g.save(); g.beginPath(); g.arc(ex, ey, R * 0.96, 0, TAU); g.clip(); DreamBrush.cover(g, o.dream, ex - R, ey - R, R * 2, R * 2); g.restore(); g.globalAlpha = 1;
      lines(g, [blob(ex, ey, R * 0.98, 0.015, 4, T, 96)], col(188, 70, 0.8 * p.view), R * 0.012, true);
    }
    g.restore();
  }

  // ---------- "you in the dream", and a painted face coming through the pupils: what is drawn around the picture ----------
  // (never a pure green around the person: on a phone that colour is easily taken for what is behind them)
  const you = {
    FRAMES: ['blossoms', 'ferns', 'veins'],
    behind: {
      blossoms(c, n, t, hue, al) {                     // a wreath of blossoms behind them, opening and closing in turn
        const T = t / 1000, k0 = many(14, 11, 8);
        for (let k = 0; k < k0; k++) { const an = k / k0 * TAU + T * 0.02; blossom(c, n / 2 + Math.cos(an) * n * 0.38, n / 2 + Math.sin(an) * n * 0.38, n * 0.08, 0.55 + 0.4 * Math.sin(T * 0.6 + k), ng(STAIN[k % 5] + 10), 0.9 * al, T, false, 6, k + 1); }
        c.globalAlpha = 1;
      },
    },
    front: {
      ferns(c, n, t, hue, al) {                        // fern tips unrolling all round them, towards them
        const T = t / 1000, k0 = many(12, 9, 7), Fs = [];
        for (let k = 0; k < k0; k++) { const an = k / k0 * TAU + T * 0.015; Fs.push(frond(n / 2 + Math.cos(an) * n * 0.47, n / 2 + Math.sin(an) * n * 0.47, an + PI * 0.8, n * 0.16, 0.45 + 0.25 * Math.sin(T * 0.4 + k), T, 1, k, 20)); }
        lines(c, Fs.map(F => F.P), col(188, 66, 0.85 * al), n * 0.004); lines(c, Fs.flatMap(F => F.L), col(ng(200 + T * 10), 70, 0.7 * al), n * 0.006);
        c.globalAlpha = 1;
      },
      veins(c, n, t, hue, al) {                        // veins reaching round them, sap running through
        const T = t / 1000, V = [];
        for (let k = 0; k < 8; k++) { const an = k / 8 * TAU + T * 0.015; vessels(n / 2 + Math.cos(an) * n * 0.42, n / 2 + Math.sin(an) * n * 0.42, an + PI / 2 + 0.3, n * 0.12, 1, T, k * 1.7, 1, V); }
        drawVessels(c, V, 350, 0.85 * al, n * 0.008, T, false);
        c.globalAlpha = 1;
      },
    },
    tints: (hue, t) => ({ glow: 'hsl(322,88%,62%)', halo: 'hsl(188,88%,70%)', rim: `hsl(${ng(t / 30)},88%,66%)` }),
    spark(c, x, y, r, hue, tw, al, k) { holes(c, [[x, y]], r * 1.3, col(ng(STAIN[k % 5]), 64, 0.6 * tw * al), r * 0.3); dots(c, [[x, y]], r * 0.5, wh(0.9 * tw * al)); },
    cloud(c, cx, cy, size, t, al) {                    // the cell a picture comes in: a breathing membrane, vesicles round it
      const T = t / 1000;
      c.globalCompositeOperation = 'lighter'; c.globalAlpha = 1;
      fillPath(c, blob(cx, cy, size * 0.42, 0.05, 2, T, 64), wh(al * 0.9));
      holes(c, ring(cx, cy, size * 0.52, 14).slice(1).map(([x, y], k) => [x + Math.sin(T + k) * size * 0.03, y]), size * 0.035, wh(al * 0.6), size * 0.01);
      c.globalCompositeOperation = 'source-over'; c.globalAlpha = 1;
    },
    rings(g, pupils, r, t, hue, p, mist) {             // a breathing membrane at the edge of each window the picture comes through
      const T = t / 1000, al = (1 - p) * (1 - 0.6 * mist), w = (2 + 5 * (1 - p)) * (1 - 0.5 * mist);
      g.save();
      for (const [px, py] of pupils) { const B = blob(px, py, r, 0.04, 3, T * 1.5, 48); lines(g, [B], col(322, 66, 0.85 * al), w, true); lines(g, [toward(B, px, py, 0.9)], col(188, 70, 0.5 * al), w * 0.4, true); }
      g.restore();
    },
  };

  DreamStyle.register('organic', {
    eye: { draw: eye, irisWorld, pupilShape },
    life: { draw: life },
    face: { draw: face, MODES: FACES },
    motif: { third, mandala, penrose: shape, stairs: shape, fork: shape, cube: shape },
    back: { mask: backMask },
    sky: { clouds: skyClouds },
    fire: { flames },
    trance: { back: tranceBack, eye: tranceEye },
    you,
    air: { draw: air },
  });
})(typeof window !== 'undefined' ? window : globalThis);
