/* Dream – the style world "magic mushrooms" (#301): a glowing forest floor seen in a trance. Caps with spots and gills,
   threads of mycelium branching through everything, clouds of spores; every outline breathes and wavers, rings ripple
   outwards, colours run through the rainbow in neon – magenta, violet, green, orange. Only the pictures – nothing of
   taking anything.

   What today's look shows as signs has its own form here: a small spotted cap instead of a heart, bursts of spores
   instead of stars, small caps rising instead of letters, mycelium instead of a tree. Of a face there is what the face
   rule lets through (static/dreamvis.js) – the nose, in the rare moment, as two wavering lines and a spore.

   Everything is plain paths, fills and lines – no blur, no shadow, no filter: old phones. Registers itself with the
   style layer (static/dreamstyle.js). */
(function (root) {
  'use strict';
  const { DreamBrush, DreamVis, DreamLife, DreamEye, DreamStyle } = root;
  const { TAU, clamp, lerp, smooth, rng, hash, noise2, curve, lids, faceFrame, skeleton, kaleido, night } = DreamBrush;
  const PI = Math.PI, ease = x => 1 - Math.pow(1 - clamp(x), 3), seg = (x, a, b) => clamp((x - a) / (b - a));

  // ---------- the materials ----------
  const NEON = [300, 270, 120, 30, 190];               // magenta, violet, green, orange, cyan
  const neon = hue => NEON[Math.floor((((hue || 0) % 360) + 360) % 360 / 72)];
  const col = (h, l, a) => `hsla(${((h % 360) + 360) % 360},95%,${l}%,${a})`;
  const wh = a => `rgba(255,248,252,${a})`;
  const ring = (x, y, r, n = 40, a0 = 0, a1 = TAU) => Array.from({ length: n + 1 }, (_, k) => { const an = a0 + (a1 - a0) * k / n; return [x + Math.cos(an) * r, y + Math.sin(an) * r]; });
  // a ring that breathes: its radius wavers k times round, amp of r
  const wring = (x, y, r, amp, k, ph, n = 72) => Array.from({ length: n + 1 }, (_, i) => { const an = i / n * TAU, rr = r * (1 + amp * Math.sin(an * k + ph)); return [x + Math.cos(an) * rr, y + Math.sin(an) * rr]; });
  function lines(c, list, style, w, close) {
    if (!list.length) return;
    c.strokeStyle = style; c.lineWidth = Math.max(0.5, w); c.lineJoin = 'round'; c.lineCap = 'round'; c.beginPath();
    for (const P of list) { if (P.length < 2) continue; c.moveTo(P[0][0], P[0][1]); for (let i = 1; i < P.length; i++) c.lineTo(P[i][0], P[i][1]); if (close) c.closePath(); }
    c.stroke();
  }
  // a line through the rainbow: its pieces each a little further round the colours
  function rainbow(c, P, h0, w, al, step = 2, l = 62) {
    c.lineWidth = Math.max(0.5, w); c.lineCap = 'round';
    for (let i = 0; i < P.length - 1; i += step) { const j = Math.min(P.length - 1, i + step); c.strokeStyle = col(h0 + i * 12, l, al); c.beginPath(); c.moveTo(P[i][0], P[i][1]); for (let k = i + 1; k <= j; k++) c.lineTo(P[k][0], P[k][1]); c.stroke(); }
  }
  function spores(c, P, r, style, step = 1) {
    if (r <= 0) return;
    c.fillStyle = style; c.beginPath();
    for (let i = 0; i < P.length; i += step) { c.moveTo(P[i][0] + r, P[i][1]); c.arc(P[i][0], P[i][1], r, 0, TAU); }
    c.fill();
  }
  // a thread of mycelium: from (x, y) towards ang, len long, wavering
  function thread(x, y, ang, len, n, T, ph, sway = 0.4) {
    const P = [[x, y]];
    for (let i = 1; i <= n; i++) { const a = ang + Math.sin(T * 0.8 - i * 0.7 + ph) * sway * (i / n) + Math.sin(i * 1.7 + ph * 3) * 0.25; P.push([P[i - 1][0] + Math.cos(a) * len / n, P[i - 1][1] + Math.sin(a) * len / n]); }
    return P;
  }
  const gill = h => { h = ((h + 40) % 360 + 360) % 360; return h > 75 && h < 165 ? h + 90 : h; };   // the gills: never a pure green
  // a mushroom standing at (x, y) on the ground, cap s wide (radius), breathing; spots on its cap, gills under it
  function shroom(c, x, y, s, hue, al, T, mono, lean = 0) {
    if (al <= 0.004 || s <= 0.5) return;
    const b = 1 + 0.06 * Math.sin(T * 2 + x * 0.05), H = s * 1.3, tx = x + lean * s, ty = y - H;
    c.globalAlpha = 1;
    c.beginPath(); c.moveTo(x - s * 0.2, y); c.quadraticCurveTo(x - s * 0.1 + lean * s * 0.5, y - H * 0.5, tx - s * 0.13, ty); c.lineTo(tx + s * 0.13, ty); c.quadraticCurveTo(x + s * 0.1 + lean * s * 0.5, y - H * 0.5, x + s * 0.2, y); c.closePath();
    c.fillStyle = mono ? wh(al * 0.7) : `hsla(50,70%,82%,${al * 0.65})`; c.fill();
    c.beginPath(); c.ellipse(tx, ty, s * b, s * 0.72 * b, 0, PI, TAU); c.quadraticCurveTo(tx, ty + s * 0.22, tx - s * b, ty); c.closePath();
    c.fillStyle = mono ? wh(al) : col(hue, 52, al * 0.9); c.fill();
    if (s > 6) lines(c, Array.from({ length: 7 }, (_, k) => [[tx + (k / 3 - 1) * s * 0.85 * b, ty + s * 0.04], [tx + (k / 3 - 1) * s * 0.2, ty + s * 0.18]]), mono ? wh(al * 0.5) : col(gill(hue), 70, al * 0.6), s * 0.03);
    spores(c, Array.from({ length: 5 }, (_, k) => { const an = PI + (k + 0.5) / 5 * PI; return [tx + Math.cos(an) * s * 0.6 * b, ty + Math.sin(an) * s * 0.45 * b]; }), s * 0.1, wh(al * 0.9));
  }

  // ---------- the eye: a wavering rainbow lid, gills around the iris ----------
  function eye(g, cx, cy, a, b, mirror, p) {
    const up = Math.max(0.02, p.open * (1 - p.blink) * (1 - 0.25 * p.squint)), lo = (0.82 + 0.1 * p.open) * (1 - 0.35 * p.squint);
    const L = lids(cx, cy, a, b, mirror, up, lo), o = L.o, T = performance.now() / 1000, hint = p.crease || 0, look = p.look, hue = neon(look.hue);
    const R = Math.min(a * 0.5, b * 1.02), ix = cx + p.gx * a * 0.34 * (mirror ? 0.96 : 1), iy = cy + p.gy * b * 0.32, idx = mirror ? 1 : 0;
    const U = [], Lo = [], wav = (P, k) => P.map(([x, y], i) => [x, y + Math.sin(T * 2.2 + i * 0.6 + idx + k) * b * 0.03]);
    for (let k = 0; k <= 24; k++) { U.push(L.upper(k / 24)); Lo.push(L.lower(k / 24)); }
    g.save();
    if (p.browAl > 0.01) {                             // the brow, when it comes: a wavering line through the rainbow
      const E = p.brow;
      let by0 = cy - b * 1.6 + b * E.inner, by2 = cy - b * 1.7 + b * E.outer, bpy = cy - b * (1.95 + 0.35 * look.arch) + b * E.peak;
      const room = Math.min(by0, by2, bpy) - b * 0.25;
      if (room < 0) { by0 -= room; by2 -= room; bpy -= room; }
      const P = wav(curve([[cx - o * a * 0.8, by0], [cx + o * a * 0.38, bpy], [cx + o * a * 1.02, by2]], 10), 3);
      g.globalAlpha = p.browAl; rainbow(g, P, hue + T * 30, a * 0.04 * look.brow, 0.9, 2); g.globalAlpha = 1;
    }
    if (hint > 0.01) lines(g, [wav(U.map(([x, y], i) => [x, y - b * 0.3 * Math.sin(PI * i / 24)]), 5)], col(hue + 60, 65, 0.5 * hint), a * 0.012);
    g.save(); L.path(g); g.clip();
    g.fillStyle = '#08030c'; g.fillRect(cx - a, cy - b * 1.6, 2 * a, 3.2 * b);
    const gills = [];                                  // the gills of a cap seen from below, around the iris
    for (let k = 0; k < 48; k++) { const an = k / 48 * TAU + T * 0.05 * (mirror ? -1 : 1), w = Math.sin(T * 1.5 + k * 0.8) * 0.05; gills.push([[ix + Math.cos(an) * R, iy + Math.sin(an) * R], [ix + Math.cos(an + w) * R * 1.9, iy + Math.sin(an + w) * R * 1.9]]); }
    gills.forEach((P, k) => lines(g, [P], col(hue + k * 7.5 + T * 20, 55, 0.35), a * 0.008));
    g.save(); g.beginPath(); g.arc(ix, iy, R, 0, TAU); g.clip();
    g.fillStyle = '#05020a'; g.fillRect(ix - R, iy - R, R * 2, R * 2);
    p.iris(ix, iy, R);                                 // the dream, a world of its own, and whoever is mirrored in it
    g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
    for (let k = 0; k < 3; k++) lines(g, [wring(ix, iy, R * (0.55 + 0.17 * k), 0.04, 7 + k, T * (1.2 + k * 0.3) + k, 48)], col(hue + k * 60 + T * 25, 65, 0.35), R * 0.02);   // ripples over it
    const pr = R * p.pupil;
    if (p.pupilMix < 0.99) { g.globalAlpha = 1 - p.pupilMix; g.beginPath(); const W = wring(ix, iy, pr, 0.06, 6, T * 2, 36); W.forEach((q, i) => g[i ? 'lineTo' : 'moveTo'](q[0], q[1])); g.fillStyle = '#030106'; g.fill(); }
    if (p.pupilMix > 0.01) { g.globalAlpha = p.pupilMix; p.pupilShape(ix, iy, pr, R); }
    g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
    if (p.reflect) p.reflect(ix, iy, R);
    g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
    spores(g, [[ix - R * 0.36, iy - R * 0.38]], R * 0.11, wh(0.85)); spores(g, [[ix + R * 0.3, iy + R * 0.27]], R * 0.045, wh(0.5));
    g.restore(); g.restore();
    rainbow(g, wav(U, 0), hue + T * 40, a * 0.02, 0.95, 2); lines(g, [wav(Lo, 2)], col(hue + 120, 60, 0.55), a * 0.01);
    for (let i = 0; i < 10; i++) {                     // lashes: wavering threads, a spore at each tip
      const k = i / 9, q = L.upper(0.22 + i * 0.075), an = -PI / 2 + o * (0.15 + 0.85 * look.curl * k * k), len = a * (0.08 + 0.3 * Math.pow(k, 1.2)) * look.lashes * (0.35 + 0.65 * up);
      const P = thread(q[0], q[1], an, len, 4, T, i + idx * 3, 0.3); lines(g, [P], col(hue + i * 25, 65, 0.75), a * 0.008); spores(g, [P[P.length - 1]], a * 0.016, col(hue + i * 25 + 60, 70, 0.95));
    }
    g.restore();
    return [ix, iy];
  }
  // what is in an iris: the dream as every world shows it (static/dreameye.js) – but a fire is glowing spores rising
  function irisWorld(g, style, ix, iy, R, mirror, al, o) {
    if (style !== 'fire' && style !== 'embers') { DreamEye.irisWorld(g, style, ix, iy, R, mirror, al, o); return; }
    const T = performance.now() / 1000, heat = o.heat === undefined ? 1 : o.heat, n = style === 'fire' ? 24 : 12;
    g.save(); g.translate(ix, iy);
    g.globalAlpha = al; g.fillStyle = '#18040a'; g.fillRect(-R, -R, R * 2, R * 2);
    o.pic(0, 0, R * 2.3, al * 0.3);
    g.globalCompositeOperation = 'lighter'; g.globalAlpha = 1;
    for (let k = 0; k < n; k++) {
      const u = (T / (1.4 + (k % 4) * 0.3) + k * 0.37) % 1, x = Math.sin(k * 2.4 + u * 4) * R * 0.7, y = R * (0.95 - 1.9 * u * (0.5 + 0.5 * heat));
      spores(g, [[x, y]], R * (0.05 + 0.05 * ((k * 7) % 5) / 4), col(10 + k * 5 + u * 60, 58, al * Math.sin(PI * u) * 0.9));
    }
    g.restore();
  }
  // A pupil that is not round. The soft shimmers and the cat's slit are every world's (static/dreameye.js); what
  // today's look draws as a sign is of the forest here: for 'heart' a small spotted cap, breathing, for 'star' a burst
  // of spores, for 'spiral' a spiral running through the rainbow.
  function pupilShape(g, shape, x, y, pr, R, mirror, o) {
    if (shape !== 'heart' && shape !== 'star' && shape !== 'spiral') { DreamEye.pupilShape(g, shape, x, y, pr, R, mirror, o); return; }
    const al = g.globalAlpha, T = (o.now === undefined ? performance.now() : o.now) / 1000, beat = o.beat || 0, dir = mirror ? -1 : 1, base = neon(o.hue);
    g.save();
    g.beginPath(); g.arc(x, y, pr * 1.08, 0, TAU); g.fillStyle = '#030106'; g.fill();
    g.globalAlpha = al;
    if (shape === 'heart') shroom(g, x, y + pr * 0.75, pr * 0.62 * (1 + 0.1 * beat), o.fire ? 20 : 330, al, T * (o.fire ? 3 : 1.5), false);
    else if (shape === 'star') {
      for (let k = 0; k < 14; k++) { const an = k / 14 * TAU + T * 0.4 * dir, u = (T * 0.8 + k * 0.37) % 1, rr = pr * (0.2 + 0.75 * u); spores(g, [[x + Math.cos(an) * rr, y + Math.sin(an) * rr]], pr * (0.13 - 0.07 * u), col(base + k * 25, 66, al * (1 - u * 0.6))); }
      spores(g, [[x, y]], pr * 0.2 * (1 + 0.3 * beat), wh(al));
    } else {
      const P = []; for (let k = 0; k <= 48; k++) { const u = k / 48, an = T * 2.4 * dir + u * PI * 6, rr = u * pr * 0.95 * (1 + 0.06 * Math.sin(u * 30 + T * 4)); P.push([x + Math.cos(an) * rr, y + Math.sin(an) * rr]); }
      rainbow(g, P, base + T * 60, pr * 0.07 * (1 + 0.4 * beat), al, 2);
    }
    g.restore(); g.globalAlpha = al;
  }

  // ---------- what lives around the eyes and drifts through the windows ----------
  // One living thing d at age ms, faded in and out by env, drawn at size s, its drifting height y (static/dreamlife.js
  // describes d and o). 'lighter' is set by the caller.
  function life(g, d, age, env, s, y, o) {
    const T = age / 1000, r = rng(((d.born || 0) * 7 + d.x * 13 + (d.spin || 1) * 101) | 0), x = d.x, hue = neon(d.hue), kind = d.kind, spin = d.spin || 1;
    g.globalAlpha = 1;
    if (kind === 'bloom') {                            // a mushroom pushing up, two small ones beside it
      const grow = ease(age / 2500);
      shroom(g, x, y + s * 0.5, s * 0.55 * grow, hue, env, T, false, Math.sin(T * 0.5) * 0.1);
      shroom(g, x - s * 0.45, y + s * 0.55, s * 0.25 * ease(age / 3500), hue + 60, env, T + 1, false, -0.2);
      shroom(g, x + s * 0.4, y + s * 0.55, s * 0.2 * ease(age / 4000), hue + 120, env, T + 2, false, 0.2);
    } else if (kind === 'mandala') {                   // a fairy ring: small mushrooms in a circle, ripples inside it
      for (let k = 0; k < 3; k++) lines(g, [wring(x, y, s * (0.2 + 0.12 * k), 0.08, 6 + k, T * 1.5 + k, 40)], col(hue + k * 50 + T * 30, 62, 0.6 * env), s * 0.02);
      for (let k = 0; k < 9; k++) { const an = k / 9 * TAU + T * 0.2 * spin; shroom(g, x + Math.cos(an) * s * 0.6, y + Math.sin(an) * s * 0.45 + s * 0.12, s * 0.13, hue + k * 40, env, T + k, false); }
    } else if (kind === 'tree') {                      // mycelium spreading, a cap where it comes up
      const grown = ease(age / 3500), list = [];
      const grow = (px, py, ang, len, depth) => { const k = clamp(grown * 4 - depth); if (k <= 0) return; const P = thread(px, py, ang, len * k, 6, T, depth * 2 + ang * 3, 0.3); list.push(P); const e = P[P.length - 1]; if (depth < 3 && k >= 1) { grow(e[0], e[1], ang - 0.5 - 0.2 * r(), len * 0.72, depth + 1); grow(e[0], e[1], ang + 0.45 + 0.2 * r(), len * 0.74, depth + 1); } };
      grow(x, d.y + s * 0.6, -PI / 2 + (r() - 0.5) * 0.5, s * 0.45, 0);
      list.forEach((P, i) => lines(g, [P], col(hue + i * 12, 70, 0.6 * env), s * 0.012));
      const top = list.length ? list[list.length - 1] : [[x, y]]; const e = top[top.length - 1]; shroom(g, e[0], e[1] + s * 0.1, s * 0.18 * grown, hue + 90, env, T, false);
    } else if (kind === 'moth') {                      // a cap floating like a jellyfish, threads trailing
      const k = T * 0.6, px = x + Math.sin(k * 1.3) * s * 1.1, py = y + Math.sin(k * 2.1) * s * 0.5, list = [];
      for (let j = 0; j < 6; j++) list.push(thread(px + (j / 2.5 - 1) * s * 0.3, py, PI / 2, s * 0.6, 6, T * 1.5, j + spin, 0.5));
      list.forEach((P, j) => lines(g, [P], col(hue + j * 30, 70, 0.6 * env), s * 0.012));
      g.beginPath(); g.ellipse(px, py, s * 0.4, s * 0.3 * (1 + 0.1 * Math.sin(T * 3)), 0, PI, TAU); g.closePath(); g.fillStyle = col(hue + T * 40, 55, 0.8 * env); g.fill();
      spores(g, [[px - s * 0.15, py - s * 0.15], [px + s * 0.12, py - s * 0.2], [px, py - s * 0.08]], s * 0.05, wh(0.8 * env));
    } else if (kind === 'bubbles') {                   // spores rising, wavering, each a ring with a light in it
      for (let j = 0; j < 9; j++) {
        const ph = (T + j * 0.5) % 4.5, bx = x + Math.sin(ph * 2.5 + j) * s * 0.35 + (j - 4) * s * 0.09, by = d.y + s * 0.6 - ph * s * 0.5, al = env * Math.min(1, ph * 2, (4.5 - ph) * 1.5), rr = s * (0.05 + 0.03 * (j % 3));
        lines(g, [wring(bx, by, rr, 0.12, 5, T * 3 + j, 16)], col(hue + j * 40, 66, 0.8 * al), s * 0.012); spores(g, [[bx, by]], rr * 0.35, wh(0.8 * al));
      }
    } else if (kind === 'aurora') {                    // a wave through the rainbow, wobbling as it goes
      for (let b2 = 0; b2 < 3; b2++) { const P = []; for (let i = 0; i <= 30; i++) { const u = i / 30; P.push([x + (u - 0.5) * s * 4, y + Math.sin(u * 7 + T * 1.3 + b2 * 0.6) * s * 0.25 + b2 * s * 0.09]); } rainbow(g, P, hue + T * 40 + b2 * 50, s * 0.05, 0.6 * env, 2); }
    } else if (kind === 'orbit') {                     // spores circling one eye, each with a short trail
      const [ex, ey, ea] = o.anchor || [x, y, s * 0.6];
      for (let j = 0; j < 3; j++) for (let q = 0; q < 5; q++) {
        const an = (age - q * 70) / (900 + j * 400) * (j % 2 ? -1 : 1) + j * 2.1;
        spores(g, [[ex + Math.cos(an) * ea * (1.15 + j * 0.12), ey + Math.sin(an) * ea * (0.75 + j * 0.08)]], ea * 0.05 * (1 - q * 0.15), col(hue + j * 60 + q * 15, 65, env * (q ? 0.4 * (1 - q / 5) : 0.95)));
      }
    } else if (kind === 'tear') {                      // a drop falls, and lands in rippling rings
      const p = age / d.life, fall = Math.min(1, p / 0.55), ty = d.y + fall * fall * s * 9;
      if (p < 0.6) {
        g.beginPath(); g.moveTo(x, ty - s * 0.6); g.quadraticCurveTo(x + s * 0.35, ty + s * 0.05, x, ty + s * 0.3); g.quadraticCurveTo(x - s * 0.35, ty + s * 0.05, x, ty - s * 0.6); g.fillStyle = col(hue + T * 60, 60, 0.8); g.fill();
        lines(g, [[[x, ty - s * 0.6], [x, ty - s * (0.6 + 1.4 * fall)]]], col(hue, 70, 0.4), s * 0.03);
      } else {
        const q = (p - 0.6) / 0.4;
        for (let k = 0; k < 3; k++) lines(g, [wring(x, d.y + s * 9, s * (0.5 + 3 * q) * (1 - k * 0.25), 0.06, 6, T * 4 + k, 40).map(([px, py]) => [px, d.y + s * 9 + (py - d.y - s * 9) * 0.4])], col(hue + k * 60, 65, (1 - q) * 0.9), s * 0.06);
      }
    } else if (kind === 'stars') {                     // where today's look bursts into stars: spores burst and flash
      const q = age / d.life;
      for (const [an, rr, ph] of d.puffs) {
        const r2 = d.size * rr * (0.7 + 0.5 * q), tw = Math.pow(0.5 + 0.5 * Math.sin(age / 90 + ph * 40), 2), sz = d.size * 0.1 * (d.big || 1) * (1 - q) * (0.6 + ph), px = x + Math.cos(an) * r2, py = d.y + Math.sin(an) * r2 * 0.7;
        lines(g, [wring(px, py, sz * (0.8 + 0.5 * tw), 0.15, 5, age / 200 + ph * 9, 16)], col(hue + ph * 200, 66, (1 - q) * (0.4 + 0.6 * tw)), Math.max(0.8, sz * 0.25)); spores(g, [[px, py]], sz * 0.35, wh((1 - q) * 0.9));
      }
    } else if (kind === 'ember') {                     // a glowing spore rising, wavering
      const q = age / d.life, ex = x + Math.sin(age / 300 + spin * 9) * d.size * 6, ey = d.y - q * o.H * 0.75;
      spores(g, [[ex, ey]], d.size * 1.3, `hsla(${(d.hue || 20) + 8},95%,58%,${0.5 * (1 - q)})`); spores(g, [[ex, ey]], d.size * 0.6, `hsla(${(d.hue || 20) + 30},95%,75%,${0.9 * (1 - q)})`);
    } else if (kind === 'fireheart') {                 // where today's look lets a heart rise: a small warm cap
      const q = age / d.life;
      shroom(g, x + Math.sin(age / 500 + spin * 7) * d.size, d.y - q * o.H * 0.7, d.size * 1.2, (d.hue || 10) + 5, 0.9 * (1 - q), T * 2, false);
    } else if (kind === 'sparks') {                    // spores flying out from where a fire flared up
      const q = age / d.life, out = 1 - (1 - q) * (1 - q), P = [];
      for (const [an, sp] of d.puffs) { const far = d.size * sp * out, a2 = (d.dir || 0) + an; P.push([x + Math.cos(a2) * far, d.y + Math.sin(a2) * far + d.size * 0.3 * q * q]); }
      spores(g, P, d.size * 0.07 * (1.2 - q), `hsla(${(d.hue || 20) + 15},95%,62%,${(1 - q) * 0.9})`);
    } else if (kind === 'zzz') {                       // asleep: small caps rise, each larger than the last
      const q = age / d.life;
      for (let j = 0; j < 3; j++) { const qj = q - j * 0.14; if (qj > 0) shroom(g, x + Math.sin(age / 500 + j * 2) * d.size * 0.6 + qj * d.size * 1.5, d.y - qj * d.size * 5, d.size * (0.3 + 0.6 * qj), hue + j * 60, 0.9 * (1 - q), T, false); }
    } else {                                           // 'cloud', and whatever else: a cloud of spores turning
      const n = kind === 'cloud' ? 26 : 18;
      for (let k = 0; k < n; k++) {
        const f1 = 0.2 + r() * 0.5, f2 = 0.2 + r() * 0.5, p1 = r() * 9, p2 = r() * 9, rad = s * (0.3 + 1.1 * r()), px = x + Math.sin(T * f1 + p1) * rad, py = y + Math.cos(T * f2 + p2) * rad * 0.8;
        spores(g, [[px, py]], s * (r() < 0.25 ? 0.07 : 0.03), col(hue + r() * 120 + T * 20, 66, env * (0.4 + 0.5 * Math.sin(T * 2 + k))));
      }
    }
    g.globalAlpha = 1;
  }

  // ---------- the faces of light ----------
  // Three beings of the forest these eyes may belong to. v is the face rule's word: the sign on the forehead comes with
  // the hints, and fainter the jaw (the outline); what grows on the head, the nose and the mouth only in the rare
  // moment, clearly then. The brow is the eye's own. Drawn twice by the page: without `ink` into the mask the dream
  // shines through (so: without colours), with it as the world's own colour over that.
  const FACES = ['amanita', 'mycel', 'ripple'];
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
    const RB = (P, h, w, al) => (mono ? lines(c, [P], wh(al), w) : rainbow(c, P, h, w, al, 2));
    const hA = mode === 'amanita' ? 330 : mode === 'mycel' ? 120 : 270;
    const wv = (P, k) => P.map(([x, y], i) => [x + Math.sin(T * 1.6 + i * 0.5 + k) * a * 0.06, y]);
    c.save(); c.globalAlpha = 1;
    const la = mark * pH(0.2, 1), m0 = F(0, -2.6);    // the sign on the forehead
    if (la > 0.004) {
      if (mode === 'amanita') shroom(c, m0[0], m0[1] + a * 0.55, a * 0.55, hA, la, T, mono);
      else if (mode === 'mycel') { const list = []; for (let k = 0; k < 7; k++) list.push(thread(m0[0], m0[1], k / 7 * TAU + T * 0.1, a * 0.7, 7, T, k, 0.6)); list.forEach((P, k) => lines(c, [P], ST(hA + k * 30, 66, 0.9 * la), a * 0.035)); spores(c, [m0], a * 0.12, ST(hA + 60, 70, la)); }
      else for (let k = 0; k < 3; k++) RB(wring(m0[0], m0[1], a * (0.25 + 0.2 * k), 0.08, 5 + k, T * 2 + k, 40), hA + k * 50 + T * 40, a * 0.045, 0.9 * la);
    }
    const ha = hair * pr(0, 0.9);                      // what grows on the head and falls beside it
    if (ha > 0.004) {
      strands.forEach((P0, k) => {
        const i = k % 5, m = pr(0.1 + i * 0.06, 0.6 + i * 0.06), n = Math.max(2, Math.ceil(P0.length * m)), P = wv(P0.slice(0, n), k);
        if (mode === 'mycel') { lines(c, [P], ST(hA + i * 20, 66, 0.8 * ha), a * 0.025); for (let j = 6; j < n; j += 8) lines(c, [thread(P[j][0], P[j][1], (k < 5 ? PI : 0) + 0.3, a * 0.6, 5, T, j + k, 0.5)], ST(hA + 40, 70, 0.6 * ha), a * 0.015); }
        else if (mode === 'ripple') RB(P, hA + i * 30 + T * 30, a * 0.05, 0.8 * ha);
        else { lines(c, [P], ST(hA + i * 15, 60, 0.7 * ha), a * 0.03); spores(c, P, a * 0.045, wh(0.9 * ha), 5); }
      });
      if (mode === 'amanita') for (let k = -2; k <= 2; k++) { const q = F(k * 1.3, -3.4 + Math.abs(k) * 0.4); shroom(c, q[0], q[1], a * (0.6 - Math.abs(k) * 0.08), hA + k * 30, ha * pr(0.1 + Math.abs(k) * 0.1, 0.9), T + k, mono, k * 0.15); }
      else if (mode === 'mycel') { const top = F(0, -3.6); for (let k = 0; k < 9; k++) lines(c, [thread(top[0], top[1] + a, -PI / 2 + (k - 4) * 0.28, a * 2.2, 8, T, k * 1.3, 0.5)], ST(hA + k * 20, 66, 0.7 * ha), a * 0.025); }
      else { const top = F(0, -2.0); for (let k = 0; k < 4; k++) RB(wring(top[0], top[1], a * (2.0 + 0.3 * k), 0.04, 9, T * 1.5 + k, 64).filter(([, py]) => py < top[1] - a * 0.6), hA + k * 60 + T * 30, a * 0.04, 0.6 * ha); }
    }
    const oa = outline * po(0.2, 1);                   // the jaw: a wavering line through the rainbow, spores along it
    if (oa > 0.004) jaws.forEach((P0, k) => {
      const n = Math.max(2, Math.ceil(P0.length * po(0.2, 0.8))), P = wv(P0.slice(0, n), k);
      RB(P, hA + T * 30 + k * 90, a * 0.03, 0.8 * oa); spores(c, P, a * 0.05, ST(hA + 90, 70, oa), 3);
    });
    const na = nose * pr(0.3, 1);                      // the nose: two wavering lines, its base, a spore on its tip
    if (na > 0.004) {
      lines(c, S.filter(k => k.name === 'nose side').map(k => wv(k.pts, 1)).concat([lip('nose base')]), ST(hA + 60, 70, na), a * 0.04);
      spores(c, lip('nose tip'), a * 0.1, ST(hA + 120, 66, na));
    }
    const ma = mouth * pr(0.4, 1);                     // the mouth: closed, a soft colour between the lips, a line through it
    if (ma > 0.004) {
      const up = lip('upper lip'), lw = lip('lower lip');
      c.beginPath(); c.moveTo(up[0][0], up[0][1]); for (const q of up) c.lineTo(q[0], q[1]); for (let i = lw.length - 1; i >= 0; i--) c.lineTo(lw[i][0], lw[i][1]); c.closePath();
      c.fillStyle = ST(hA, 55, 0.55 * ma); c.fill();
      lines(c, [lip('lips')], ST(hA + 60, 72, ma), a * 0.035);
    }
    c.restore(); c.globalAlpha = 1;
  }

  // ---------- the large motifs of a dream window (world-classic.js describes m and o) ----------
  // --- the third eye: looking out from the gills of a great cap seen from below. In trance it opens in every window
  function third(c, m, t, dt, o) {
    const [cx, cy] = o.mid, R = Math.min(o.W, o.H) * 0.4 * (1 + 0.03 * o.pulse), T = t / 1000, n = [36, 56, 80][o.tier] || 56;
    night(c, cx, cy, R * 1.7, 0.6);
    c.save();
    for (let k = 0; k < n; k++) { const an = k / n * TAU + T * 0.03, w = Math.sin(T * 1.2 + k * 0.5) * 0.04; lines(c, [[[cx + Math.cos(an) * R * 0.38, cy + Math.sin(an) * R * 0.38], [cx + Math.cos(an + w) * R, cy + Math.sin(an + w) * R]]], col(o.hue + k * (360 / n) + T * 20, 55, 0.5), R * 0.006); }
    rainbow(c, wring(cx, cy, R, 0.03, 12, T * 1.3, 96), T * 30, R * 0.02, 0.85, 3);
    c.fillStyle = 'rgba(8,3,12,.94)'; c.beginPath(); c.arc(cx, cy, R * 0.38, 0, TAU); c.fill();
    rainbow(c, wring(cx, cy, R * 0.38, 0.05, 8, -T * 1.6, 64), 180 + T * 30, R * 0.012, 0.8, 2);
    c.restore(); c.globalAlpha = 1;
    m.mirror = false;
    o.eye(c, m, dt, cx, cy + R * 0.02, R * 0.32, DreamEye.LOOKS.nymph);
  }
  // --- a mandala: the dream folded in a breathing circle, a fairy ring of mushrooms around it
  function mandala(c, m, t, dt, o) {
    const [cx, cy] = o.mid, R = Math.min(o.W, o.H) * 0.28 * (1 + 0.03 * o.pulse), T = t / 1000, ph = (m.seed % 628) / 100;
    night(c, cx, cy, R * 2, 0.55);
    c.save();
    for (let k = 0; k < 4; k++) rainbow(c, wring(cx, cy, R * (1.15 + 0.14 * k), 0.04, 8 + k * 2, T * (1 + 0.3 * k) * (k % 2 ? 1 : -1), 96), k * 60 + T * 25, R * 0.02, 0.6, 3);
    for (let k = 0; k < 12; k++) { const an = k / 12 * TAU + T * 0.04; shroom(c, cx + Math.cos(an) * R * 1.85, cy + Math.sin(an) * R * 1.85 + R * 0.1, R * 0.12, k * 30 + T * 20, 0.85, T + k, false); }
    const W = wring(cx, cy, R, 0.03, 7, T * 1.4, 96);
    c.save(); c.beginPath(); W.forEach((q, i) => c[i ? 'lineTo' : 'moveTo'](q[0], q[1])); c.clip(); c.fillStyle = '#000'; c.fill();
    o.softPiece(c, t, (sc, n) => kaleido(sc, o.pic, n, t, ph, o.tier ? 12 : 8), cx, cy, R * 1.5, 1);
    c.restore();
    rainbow(c, W, T * 40, R * 0.018, 0.9, 3);
    c.restore(); c.globalAlpha = 1;
  }
  // --- impossible shapes (DreamLife.impossible): every face the dream in a colour that runs through the rainbow,
  // edges in neon, spores at the corners; on the stairs a small mushroom walks – always upwards, never arriving
  function shape(c, m, t, dt, o) {
    const sh = DreamLife.impossible(m.kind), [cx, cy] = o.mid, S = Math.min(o.W, o.H) * 0.485 * (1 + 0.025 * o.pulse), T = t / 1000;
    const path = f => { c.beginPath(); for (const [x, y] of f.pts) c.lineTo(x * S, y * S); c.closePath(); };
    night(c, cx, cy, S * 1.15, 0.6);
    c.save(); c.translate(cx, cy); c.rotate((m.seed & 1 ? 1 : -1) * T * TAU / 150 + m.seed % 7);
    sh.faces.forEach((f, i) => {
      c.save(); path(f); c.clip();
      const n = S * 3.1, u = 0.5 + 0.14 * Math.sin(i * 2.1 + t / 9000), v = 0.5 + 0.14 * Math.cos(i * 1.3 + t / 11000);
      c.globalAlpha = f.fade ? 0.4 : f.glass ? 0.2 : 0.85; c.drawImage(o.pic, -u * n, -v * n, n, n);
      c.globalAlpha = (f.glass ? 0.2 : 0.45) * (f.fade ? 0.6 : 1); c.fillStyle = col(T * 20 + f.shade * 240, 60 - 30 * f.shade, 1); c.fillRect(-S * 1.1, -S * 1.1, S * 2.2, S * 2.2);
      c.restore();
    });
    c.globalAlpha = 1;
    const strong = [], faint = [], corners = [], seen = new Set();
    for (const f of sh.faces) {
      (f.fade || f.glass || f.wall ? faint : strong).push(f.pts.map(([x, y]) => [x * S, y * S]));
      if (!f.wall && !f.fade && o.tier > 0) for (const [x, y] of f.pts) { const key = Math.round(x * 40) + ':' + Math.round(y * 40); if (!seen.has(key)) { seen.add(key); corners.push([x * S, y * S]); } }
    }
    lines(c, faint, col(T * 30 + 180, 65, 0.35), S * 0.004, true); lines(c, strong, col(T * 30, 65, 0.9), S * 0.007, true);
    corners.forEach((q, i) => spores(c, [q], S * 0.014 * (1 + 0.4 * Math.sin(T * 2 + i)), col(i * 40 + T * 30, 70, 0.9)));
    if (sh.path) {
      const n = sh.path.length, uu = (t / 620) % n, k = uu | 0, fr = uu - k, e = fr < 0.5 ? 2 * fr * fr : 1 - (-2 * fr + 2) ** 2 / 2, [ax, ay] = sh.path[k], [bx, by] = sh.path[(k + 1) % n];
      shroom(c, lerp(ax, bx, e) * S, (lerp(ay, by, e) - 0.02 - 0.06 * Math.sin(fr * PI)) * S, S * 0.045, 330, 0.95, T, false);
    }
    c.restore(); c.globalAlpha = 1;
  }

  // ---------- the night behind Dreamy Eyes: where the dream shows (white into bk) ----------
  function backMask(bk, mode, t, w, h, al, o) {
    const m = Math.min(w, h), T = t / 1000;
    bk.save(); bk.globalAlpha = 1;
    if (mode === 'clouds') {                           // great mushrooms rising out of the dark and sinking back
      for (let k = 0; k < 7; k++) {
        const x = (hash(7, k) * 1.1 - 0.05) * w, s = m * (0.12 + 0.12 * hash(5, k)), y = h + s * 0.2 - (0.4 + 0.3 * hash(8, k)) * h * (0.75 + 0.25 * Math.sin(T * 0.15 + k * 2));
        shroom(bk, x, y + s * 1.3, s, 0, al * (0.35 + 0.35 * hash(6, k)), T * 0.5 + k, true, Math.sin(T * 0.2 + k) * 0.15);
      }
    } else if (mode === 'fractal') {                   // ripples breathing outwards from the middle
      const R = Math.hypot(w, h) * 0.6, n = 18;
      for (let k = 0; k < n; k++) { const u = ((k / n) + T * 0.03) % 1; lines(bk, [wring(w / 2, h / 2, R * u, 0.05, 6 + (k % 4), T * 0.8 + k, 96)], wh(al * 0.55 * Math.sin(PI * u)), R / n * 0.4); }
    } else {                                           // the spots of a cap: circles of every size, breathing
      for (let k = 0; k < 60; k++) {
        const x = hash(21, k) * w, y = hash(22, k) * h, r = m * (0.015 + 0.05 * Math.pow(hash(23, k), 2)) * (1 + 0.15 * Math.sin(T * 0.9 + k));
        bk.fillStyle = wh(al * (0.35 + 0.4 * hash(24, k))); bk.beginPath(); bk.ellipse(x, y, r, r * 0.85, hash(25, k) * PI, 0, TAU); bk.fill();
      }
    }
    bk.restore();
  }

  // ---------- the sky of a dream window: ripples and clouds of spores around the middle ----------
  function skyClouds(cg, t, o) {
    const { w, h } = o, T = t / 1000 + o.drift * 40, m = Math.min(w, h), cx = w / 2, cy = h / 2, R = m * 0.3;
    for (let k = 0; k < (o.tier > 0 ? 6 : 3); k++) lines(cg, [wring(cx, cy, R * (0.5 + 0.28 * k) * (1 + 0.1 * o.swell), 0.06, 5 + k, T * 0.5 + k + o.index, 64)], wh(0.4), R * 0.08);
    for (let k = 0; k < (o.tier > 0 ? 20 : 10); k++) {
      const an = k * 2.4 + T * 0.02 + o.index, rad = R * (0.6 + 1.2 * noise2(k, 5)) * (1 + 0.12 * o.swell);
      spores(cg, [[cx + Math.cos(an) * rad * w / m, cy + Math.sin(an) * rad * h / m]], R * (0.12 + 0.2 * noise2(k, 8)), wh(0.45 + 0.2 * o.swell));
    }
    cg.globalAlpha = 1; cg.globalCompositeOperation = 'source-in';
    o.dream(cg, 0, 0, w, h, 1.2 + 0.1 * Math.sin(T / 19 + o.index), 0.5 + 0.2 * Math.sin(T / 26 + o.index * 1.7), 0.5 + 0.2 * Math.cos(T / 33 + o.index * 2.3));
  }

  // ---------- what fills the night: spores drifting up, wavering ----------
  function air(g, t, o) {
    const T = t / 1000, n = [20, 40, 64][o.tier] || 40, m = Math.min(o.W, o.H);
    g.save(); g.globalCompositeOperation = 'lighter';
    for (let i = 0; i < n; i++) {
      const z = 0.3 + 0.7 * hash(41, i), x0 = hash(42, i), y0 = hash(43, i), x = (((x0 + Math.sin(T * 0.4 + i) * 0.012) % 1) + 1) % 1, y = (((y0 - T * 0.006 * z) % 1) + 1) % 1;
      spores(g, [[x * o.W, y * o.H]], m * 0.004 * z + 0.8, col(NEON[i % 5] + T * 10, 66, 0.15 + 0.3 * z));
    }
    g.restore();
  }

  // ---------- fire: tongues of colour licking upwards, running from orange into magenta, spores over them ----------
  function flames(g, t, k, side, o) {
    const { W, H } = o, T = t / 1000, n = (W > H ? 12 : 8) * (o.perf > 30 ? 1 : 0.7) | 0, bw = W / n, K = Math.min(1, k), m = Math.min(W, H);
    g.save(); g.globalCompositeOperation = 'lighter';
    for (let i = 0; i < n; i++) {
      const u = (i + 0.5) / n, near = (u - side) / 0.3, hh = H * 0.5 * k * (0.5 + 0.5 * hash(51, i)) * (0.7 + 0.6 * Math.exp(-near * near)) * (0.85 + 0.15 * Math.sin(T * 3 + i * 2)), x = u * W;
      for (let j = 0; j < 3; j++) {
        const s = hh * (1 - j * 0.25), wj = bw * (0.6 - j * 0.12), sw = Math.sin(T * 3 + i * 1.7 + j) * wj * 0.5;
        g.beginPath(); g.moveTo(x - wj, H); g.bezierCurveTo(x - wj, H - s * 0.5, x + sw - wj * 0.3, H - s * 0.7, x + sw, H - s); g.bezierCurveTo(x + sw + wj * 0.3, H - s * 0.7, x + wj, H - s * 0.5, x + wj, H); g.closePath();
        g.fillStyle = `hsla(${20 - j * 25 + Math.sin(T + i) * 15},95%,${50 + j * 7}%,${0.3 * K})`; g.fill();
      }
    }
    for (let i = 0; i < n * 2; i++) {
      const q = (T / (1.2 + hash(53, i)) + hash(54, i)) % 1;
      spores(g, [[(hash(55, i) + Math.sin(q * 9 + i) * 0.02) * W, H - q * H * 0.6 * k]], m * 0.007, `hsla(${30 + q * 280},95%,66%,${(1 - q) * 0.8 * K})`);
    }
    g.restore();
  }

  // ---------- the trance (world-classic.js describes p and o) ----------
  function tranceBack(g, t, p, o) {                    // the room darkens; ripples flow into the eye; gills turn around it
    const { W, H } = o, T = t / 1000, R = Math.hypot(W, H) * 0.55, few = o.perf <= 45;
    g.fillStyle = `rgba(8,2,12,${0.6 * p.dim})`; g.fillRect(0, 0, W, H);
    g.save(); g.globalCompositeOperation = 'lighter';
    if (p.tun > 0.01) for (let j = 0, n = few ? 8 : 14; j < n; j++) {
      const s = (T / 2 + j / n) % 1, r = R * (1 - s) ** 1.5 + p.A * 0.5;
      lines(g, [wring(p.ex, p.ey, r, 0.05, 6 + (j % 3), T * 1.5 + j, few ? 48 : 72)], col(j * 40 + T * 40, 60, 0.55 * p.tun * Math.sin(s * PI)), p.A * 0.03 * (1 - s) + 0.8);
    }
    if (p.mand > 0.01) for (let i = 0; i < (few ? 2 : 3); i++) {
      const r0 = p.A * (1.1 + 0.6 * i), r1 = r0 + p.A * 0.5 * (0.6 + 0.4 * p.mand), n = 24 + i * 12, rot = T / (5 + i * 1.3) * (i % 2 ? -1 : 1);
      for (let k = 0; k < n; k++) { const an = rot + k / n * TAU; lines(g, [[[p.ex + Math.cos(an) * r0, p.ey + Math.sin(an) * r0], [p.ex + Math.cos(an + 0.05) * r1, p.ey + Math.sin(an + 0.05) * r1]]], col(k * (360 / n) + i * 40, 60, 0.6 * p.mand), p.A * 0.012); }
    }
    if (p.pull > 0.01) { const P = []; for (let k = 0; k < 44; k++) { const s = (T / 1.3 + k / 44 * 3.7) % 1, r = R * (1 - s), an = k * 2.399 + s * 5 + T / 1.5; P.push([p.ex + Math.cos(an) * r, p.ey + Math.sin(an) * r * 0.92]); } spores(g, P, p.A * 0.04, col(T * 50, 66, 0.7 * p.pull)); }
    g.restore();
  }
  function tranceEye(g, t, p, o) {                     // the third eye: an upright almond with a wavering rainbow rim, gills around the dream
    const { ex, ey, A } = p, B = A * 0.5 * p.eo, { W, H } = o, T = t / 1000;
    g.save(); g.globalAlpha = 1;
    if (p.dot > 0.01) { spores(g, [[ex, ey]], A * 0.12, col(T * 60, 66, p.dot)); lines(g, [wring(ex, ey, A * 0.3, 0.1, 6, T * 3, 40)], col(T * 60 + 120, 66, 0.8 * p.dot), A * 0.02); }
    if (p.eo > 0.01) {
      const almond = () => { g.beginPath(); g.moveTo(ex, ey - A); g.quadraticCurveTo(ex + B * 2, ey, ex, ey + A); g.quadraticCurveTo(ex - B * 2, ey, ex, ey - A); };
      almond(); g.fillStyle = 'rgba(8,3,12,.95)'; g.fill();
      g.save(); almond(); g.clip();
      const ir = A * 0.4;
      for (let k = 0; k < 36; k++) { const an = k / 36 * TAU + T * 0.1; lines(g, [[[ex + Math.cos(an) * ir, ey + Math.sin(an) * ir], [ex + Math.cos(an) * A, ey + Math.sin(an) * A]]], col(k * 10 + T * 30, 55, 0.4), A * 0.008); }
      g.save(); g.beginPath(); g.arc(ex, ey, ir, 0, TAU); g.clip(); g.translate(ex, ey); g.rotate(T / 6); g.translate(-ex, -ey);
      if (o.dream) DreamBrush.cover(g, o.dream, ex - ir, ey - ir, ir * 2, ir * 2); else { g.fillStyle = col(300, 35, 1); g.fill(); }
      g.restore();
      g.beginPath(); g.arc(ex, ey, ir * (0.38 + 0.5 * p.pull), 0, TAU); g.fillStyle = '#030106'; g.fill();
      spores(g, [[ex - ir * 0.3, ey - ir * 0.34]], ir * 0.1, wh(0.85));
      g.restore();
      const rim = []; for (let k = 0; k <= 40; k++) { const u = k / 40, yy = ey - A + 2 * A * u, xx = ex + B * 2 * 2 * u * (1 - u) * (1 + 0.04 * Math.sin(T * 3 + k)); rim.push([xx, yy]); }
      g.globalAlpha = p.eo; rainbow(g, rim, T * 40, A * 0.02, 1, 2); rainbow(g, rim.map(([x, y]) => [2 * ex - x, y]), T * 40 + 180, A * 0.02, 1, 2); g.globalAlpha = 1;
    }
    if (p.view > 0.01 && o.dream) {                    // through the wide pupil: the dream, large and clear, in a breathing ring
      const R = Math.min(W, H) * 0.46 * p.view;
      g.globalAlpha = Math.min(1, p.view * 1.2); g.save(); g.beginPath(); g.arc(ex, ey, R * 0.96, 0, TAU); g.clip(); DreamBrush.cover(g, o.dream, ex - R, ey - R, R * 2, R * 2); g.restore(); g.globalAlpha = 1;
      rainbow(g, wring(ex, ey, R * 0.98, 0.02, 10, T * 1.5, 96), T * 30, R * 0.012, 0.8 * p.view, 3);
    }
    g.restore();
  }

  // ---------- "you in the dream", and a painted face coming through the pupils: what is drawn around the picture ----------
  // (never a pure green around the person: on a phone that colour is easily taken for what is behind them)
  const ng = h => { h = ((h % 360) + 360) % 360; return h > 75 && h < 165 ? h + 90 : h; };
  const you = {
    FRAMES: ['ring', 'spores', 'mycel'],
    behind: {
      ring(c, n, t, hue, al) {                         // a fairy ring of mushrooms behind them
        const T = t / 1000;
        for (let k = 0; k < 12; k++) { const an = k / 12 * TAU + T * 0.03; shroom(c, n / 2 + Math.cos(an) * n * 0.37, n / 2 + Math.sin(an) * n * 0.37 + n * 0.05, n * 0.07, ng(k * 30 + T * 15), 0.9 * al, T + k, false); }
        c.globalAlpha = 1;
      },
    },
    front: {
      spores(c, n, t, hue, al) {                       // a wreath of spores turning around them, through the rainbow
        const T = t / 1000;
        for (let k = 0; k < 44; k++) { const an = k / 44 * TAU + T * 0.05 + hash(61, k) * 0.2, rr = n * (0.36 + 0.06 * hash(62, k) + 0.012 * Math.sin(T * 0.9 + k)); spores(c, [[n / 2 + Math.cos(an) * rr, n / 2 + Math.sin(an) * rr]], n * (0.008 + 0.014 * hash(64, k)), col(ng(k * 25 + T * 30), 66, al * (0.4 + 0.6 * Math.pow(0.5 + 0.5 * Math.sin(T * 2 - k * 0.5), 2)))); }
        c.globalAlpha = 1;
      },
      mycel(c, n, t, hue, al) {                        // threads of mycelium reaching round them
        const T = t / 1000;
        for (let k = 0; k < 18; k++) { const an = k / 18 * TAU + T * 0.02; lines(c, [thread(n / 2 + Math.cos(an) * n * 0.37, n / 2 + Math.sin(an) * n * 0.37, an + 1.2, n * 0.14, 6, T, k * 1.7, 0.6)], col(ng(k * 20 + 90), 66, 0.85 * al), n * 0.005); }
        c.globalAlpha = 1;
      },
    },
    tints: (hue, t) => ({ glow: 'hsl(300,95%,62%)', halo: 'hsl(185,90%,70%)', rim: `hsl(${ng(t / 30)},95%,66%)` }),
    spark(c, x, y, r, hue, tw, al, k) { spores(c, [[x, y]], r * 1.4, col(ng(NEON[k % 5]), 62, 0.6 * tw * al)); spores(c, [[x, y]], r * 0.55, wh(0.9 * tw * al)); },
    cloud(c, cx, cy, size, t, al) {                    // the cap a picture comes in: a breathing round, spores around it
      const T = t / 1000;
      c.globalCompositeOperation = 'lighter'; c.globalAlpha = 1;
      const W = wring(cx, cy, size * 0.42, 0.05, 6, T * 1.2, 64); c.beginPath(); W.forEach((q, i) => c[i ? 'lineTo' : 'moveTo'](q[0], q[1])); c.fillStyle = wh(al * 0.9); c.fill();
      spores(c, ring(cx, cy, size * 0.5, 18).map(([x, y], k) => [x + Math.sin(T + k) * size * 0.03, y]), size * 0.04, wh(al * 0.6), 1);
      c.globalCompositeOperation = 'source-over'; c.globalAlpha = 1;
    },
    rings(g, pupils, r, t, hue, p, mist) {             // a breathing ring through the rainbow at the edge of each window the picture comes through
      const T = t / 1000, al = (1 - p) * (1 - 0.6 * mist), w = (2 + 5 * (1 - p)) * (1 - 0.5 * mist);
      g.save();
      for (const [px, py] of pupils) rainbow(g, wring(px, py, r, 0.06, 6, T * 2, 48), T * 40, w, 0.85 * al, 2);
      g.restore();
    },
  };

  DreamStyle.register('mushroom', {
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
