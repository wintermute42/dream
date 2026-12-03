/* Dream – the style world "impossible geometry" (#300): a print in three inks (cyan, magenta, yellow) and white on
   black, every form hard-edged and drawn with a ruler. Figures that cannot be – the tribar, the endless stairs, the
   cube whose corner flips in and out (Necker) – and the illusions of op-art: fine rings laid over each other until
   they shimmer (moiré), rows of tiles that seem to tilt although they lie straight (the café wall), tunnels of squares.

   What today's look shows as signs has its own form here: a tribar instead of a heart, a flipping wire cube instead of
   a star, squares rising instead of letters, a Pythagoras tree instead of a tree. Of a face there is what the face
   rule lets through (static/dreamvis.js) – the nose, in the rare moment, as two ruled lines and a small diamond.

   Everything is plain paths, fills and lines – no blur, no shadow, no filter: old phones. Registers itself with the
   style layer (static/dreamstyle.js). */
(function (root) {
  'use strict';
  const { DreamBrush, DreamVis, DreamLife, DreamEye, DreamStyle } = root;
  const { TAU, clamp, lerp, smooth, rng, hash, noise2, lids, faceFrame, skeleton, kaleido, night } = DreamBrush;
  const PI = Math.PI, ease = x => 1 - Math.pow(1 - clamp(x), 3), seg = (x, a, b) => clamp((x - a) / (b - a));

  // ---------- the materials ----------
  const INK = [190, 322, 50];                          // the three inks: cyan, magenta, yellow
  const tone = hue => INK[Math.floor((((hue || 0) % 360) + 360) % 360 / 120)];
  const col = (h, l, a) => `hsla(${h},90%,${l}%,${a})`;
  const wh = a => `rgba(255,255,255,${a})`;
  const ngon = (x, y, r, n, rot = 0, sy = 1) => Array.from({ length: n }, (_, k) => { const an = rot + k / n * TAU; return [x + Math.cos(an) * r, y + Math.sin(an) * r * sy]; });
  function poly(c, P) { c.beginPath(); c.moveTo(P[0][0], P[0][1]); for (let i = 1; i < P.length; i++) c.lineTo(P[i][0], P[i][1]); c.closePath(); }
  // ruled lines: every line of `list` in one stroke; close: each one round
  function lines(c, list, style, w, close) {
    if (!list.length) return;
    c.strokeStyle = style; c.lineWidth = Math.max(0.6, w); c.lineJoin = 'miter'; c.miterLimit = 4; c.lineCap = 'butt'; c.beginPath();
    for (const P of list) { if (P.length < 2) continue; c.moveTo(P[0][0], P[0][1]); for (let i = 1; i < P.length; i++) c.lineTo(P[i][0], P[i][1]); if (close) c.closePath(); }
    c.stroke();
  }
  // fine rings around (x, y), r0 to r1: two sets of them a little apart make the moiré
  function rings(c, x, y, r0, r1, n, style, w) {
    c.strokeStyle = style; c.lineWidth = Math.max(0.5, w); c.beginPath();
    for (let k = 0; k < n; k++) { const r = r0 + (r1 - r0) * k / Math.max(1, n - 1); c.moveTo(x + r, y); c.arc(x, y, r, 0, TAU); }
    c.stroke();
  }
  // the tribar (DreamLife.impossible): its three faces in three inks (or, mono, three whites), s its half size
  function tribar(c, x, y, s, rot, hues, al, mono, edge) {
    if (al <= 0.004) return;
    const sh = DreamLife.impossible('penrose');
    c.save(); c.translate(x, y); c.rotate(rot); c.globalAlpha = 1;
    sh.faces.forEach((f, i) => {
      c.beginPath(); f.pts.forEach(([px, py], k) => c[k ? 'lineTo' : 'moveTo'](px * s, py * s)); c.closePath();
      c.fillStyle = mono ? wh(al * (0.95 - 0.25 * i)) : col(hues[i % hues.length], 62 - 12 * i, al * 0.85); c.fill();
    });
    if (edge) lines(c, sh.faces.map(f => f.pts.map(([px, py]) => [px * s, py * s])), wh(al * 0.8), s * 0.03, true);
    c.restore();
  }
  // a wire cube whose corner flips in and out every few seconds: the front square bold, the back one fine
  function necker(c, x, y, s, T, bold, fine, w, al) {
    if (al <= 0.004) return;
    const flip = Math.floor(T / 2.4) % 2, d = s * 0.42, h = s * 0.5;
    const A = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([u, v]) => [x + u * h - d / 2, y + v * h + d / 2]), B = A.map(([px, py]) => [px + d, py - d]);
    const front = flip ? A : B, back = flip ? B : A;
    c.globalAlpha = al;
    lines(c, [back, ...back.map((q, i) => [q, front[i]])], fine, w * 0.55, false); lines(c, [back], fine, w * 0.55, true);
    lines(c, [front], bold, w, true);
    c.globalAlpha = 1;
  }
  // an isometric cube standing on its corner, edge s: its top, left and right face; flip turns it inside out (the
  // light face below) – mono: in whites, for a mask
  function cube(c, x, y, s, al, flip, mono, hues = INK) {
    if (al <= 0.004) return;
    const h = s * 0.866, top = [[x, y - s], [x + h, y - s / 2], [x, y], [x - h, y - s / 2]], left = [[x - h, y - s / 2], [x, y], [x, y + s], [x - h, y + s / 2]], right = [[x, y], [x + h, y - s / 2], [x + h, y + s / 2], [x, y + s]];
    const faces = flip ? [right, top, left] : [top, left, right];
    c.globalAlpha = 1;
    faces.forEach((P, i) => { poly(c, P); c.fillStyle = mono ? wh(al * (1 - 0.3 * i)) : col(hues[i], 68 - 16 * i, al); c.fill(); });
  }
  // a hexagon of three rhombi: a cube seen on its corner – which corner is near flips with `flip`
  function cubeHex(c, x, y, r, rot, flip, al, mono) {
    const V = ngon(x, y, r, 6, rot - PI / 2);
    for (let k = 0; k < 3; k++) { poly(c, [[x, y], V[(2 * k + flip) % 6], V[(2 * k + 1 + flip) % 6], V[(2 * k + 2 + flip) % 6]]); c.fillStyle = mono ? wh(al * (1 - 0.3 * k)) : col(INK[k], 60 - 14 * k, al); c.fill(); }
    lines(c, [V], wh(al * 0.9), r * 0.02, true); lines(c, [0, 2, 4].map(k => [[x, y], V[(k + flip) % 6]]), wh(al * 0.7), r * 0.012);
  }
  // a wire cube turning in space, half s; inner: a second inside it, its corners joined to the first (a tesseract's shadow)
  function cube3d(c, x, y, s, ax, ay, style, w, inner) {
    const corners = k => { const V = []; for (let i = 0; i < 8; i++) {
      const X = i & 1 ? 1 : -1, Y = i & 2 ? 1 : -1, Z = i & 4 ? 1 : -1, x1 = X * Math.cos(ay) + Z * Math.sin(ay), z1 = -X * Math.sin(ay) + Z * Math.cos(ay);
      const y1 = Y * Math.cos(ax) - z1 * Math.sin(ax), z2 = Y * Math.sin(ax) + z1 * Math.cos(ax), f = 4 / (4 + z2);
      V.push([x + x1 * s * k * f, y + y1 * s * k * f]); } return V; };
    const edges = V => { const out = []; for (let i = 0; i < 8; i++) for (const b of [1, 2, 4]) if (!(i & b)) out.push([V[i], V[i | b]]); return out; };
    const O = corners(1); lines(c, edges(O), style, w);
    if (inner) { const I = corners(0.5); lines(c, edges(I), style, w * 0.7); lines(c, O.map((q, i) => [q, I[i]]), style, w * 0.4); }
  }
  // a square spiral, turning: n sides, each a little longer
  function squareSpiral(x, y, r, n, rot) {
    const P = []; for (let k = 0; k <= n; k++) { const an = rot + k * PI / 2, rr = r * (k + 1) / (n + 1); P.push([x + Math.cos(an) * rr, y + Math.sin(an) * rr]); }
    return P;
  }
  const tri = (x, y, r, rot) => ngon(x, y, r, 3, rot - PI / 2);

  // ---------- the eye: drawn with a ruler, the iris framed by a cube seen on its corner ----------
  function eye(g, cx, cy, a, b, mirror, p) {
    const up = Math.max(0.02, p.open * (1 - p.blink) * (1 - 0.25 * p.squint)), lo = (0.82 + 0.1 * p.open) * (1 - 0.35 * p.squint);
    const L = lids(cx, cy, a, b, mirror, up, lo), o = L.o, T = performance.now() / 1000, hint = p.crease || 0, look = p.look, hue = tone(look.hue);
    const R = Math.min(a * 0.5, b * 1.02), ix = cx + p.gx * a * 0.34 * (mirror ? 0.96 : 1), iy = cy + p.gy * b * 0.32, rot = T * 0.15 * (mirror ? -1 : 1);
    const U = [], Lo = [];
    for (let k = 0; k <= 7; k++) { U.push(L.upper(k / 7)); Lo.push(L.lower(k / 7)); }   // the lids: seven straight pieces each
    g.save();
    if (p.browAl > 0.01) {                             // the brow, when it comes: a bent bar of three ruled lines
      const E = p.brow;
      let by0 = cy - b * 1.6 + b * E.inner, by2 = cy - b * 1.7 + b * E.outer, bpy = cy - b * (1.95 + 0.35 * look.arch) + b * E.peak;
      const room = Math.min(by0, by2, bpy) - b * 0.25;
      if (room < 0) { by0 -= room; by2 -= room; bpy -= room; }
      const P = [[cx - o * a * 0.8, by0], [cx + o * a * 0.38, bpy], [cx + o * a * 1.02, by2]];
      g.globalAlpha = p.browAl;
      for (let j = 0; j < 3; j++) lines(g, [P.map(([x, y]) => [x, y - j * b * 0.1 * look.brow])], j === 1 ? col(hue, 62, 1) : wh(0.85), a * 0.018);
      g.fillStyle = wh(0.9); for (const q of [P[0], P[2]]) g.fillRect(q[0] - a * 0.025, q[1] - b * 0.2 * look.brow - a * 0.025, a * 0.05, a * 0.05);
      g.globalAlpha = 1;
    }
    if (hint > 0.01) lines(g, [U.map(([x, y], i) => [x, y - b * 0.3 * Math.sin(PI * i / 7)])], wh(0.55 * hint), a * 0.012);   // the crease: a second ruled line over the lid
    g.save(); L.path(g); g.clip();
    g.fillStyle = '#05050a'; g.fillRect(cx - a, cy - b * 1.6, 2 * a, 3.2 * b);
    g.strokeStyle = col(hue, 70, 0.16); g.lineWidth = Math.max(0.6, a * 0.006); g.beginPath();   // the white of the eye: fine slanted hatching
    for (let k = -15; k <= 15; k++) { const x = cx + k * a * 0.075; g.moveTo(x - b * 0.7, cy - b * 1.6); g.lineTo(x + b * 0.7, cy + b * 1.6); }
    g.stroke();
    cubeHex(g, ix, iy, R * 1.34, rot, Math.floor(T / 6 + (mirror ? 0.5 : 0)) % 2, 0.55);
    g.save(); g.beginPath(); g.arc(ix, iy, R, 0, TAU); g.clip();
    g.fillStyle = '#020205'; g.fillRect(ix - R, iy - R, R * 2, R * 2);
    p.iris(ix, iy, R);                                 // the dream, a world of its own, and whoever is mirrored in it
    g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
    rings(g, ix, iy, R * 0.25, R, 8, 'rgba(0,0,0,.35)', R * 0.035);   // moiré over it: a second set of rings wanders with the gaze
    rings(g, ix + R * 0.09 * Math.cos(T * 0.7), iy + R * 0.09 * Math.sin(T * 0.9), R * 0.25, R, 8, wh(0.14), R * 0.02);
    const pr = R * p.pupil;
    if (p.pupilMix < 0.99) { g.globalAlpha = 1 - p.pupilMix; poly(g, ngon(ix, iy, pr * 1.06, 6, rot + PI / 6)); g.fillStyle = '#020204'; g.fill(); }
    if (p.pupilMix > 0.01) { g.globalAlpha = p.pupilMix; p.pupilShape(ix, iy, pr, R); }
    g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
    if (p.reflect) p.reflect(ix, iy, R);
    g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
    g.fillStyle = wh(0.85); poly(g, ngon(ix - R * 0.36, iy - R * 0.38, R * 0.12, 4, PI / 4)); g.fill();   // the light on it: small hard squares
    g.fillStyle = wh(0.5); poly(g, ngon(ix + R * 0.3, iy + R * 0.27, R * 0.05, 4, PI / 4)); g.fill();
    g.restore(); g.restore();
    lines(g, [U], wh(0.9), a * 0.022); lines(g, [U.map(([x, y]) => [x, y - a * 0.04])], col(hue, 60, 0.8), a * 0.012); lines(g, [Lo], wh(0.55), a * 0.012);
    g.fillStyle = wh(0.9); for (const q of U) g.fillRect(q[0] - a * 0.014, q[1] - a * 0.014, a * 0.028, a * 0.028);
    for (let i = 0; i < 11; i++) {                     // lashes: straight strokes in the three inks, standing like a comb
      const k = i / 10, q = L.upper(0.2 + i * 0.07), an = -PI / 2 + o * (0.1 + 0.9 * look.curl * k * k), len = a * (0.1 + 0.35 * Math.pow(k, 1.2)) * look.lashes * (0.35 + 0.65 * up);
      lines(g, [[q, [q[0] + Math.cos(an) * len, q[1] + Math.sin(an) * len]]], col(INK[i % 3], 65, 0.85), a * 0.014);
    }
    for (let i = 0; i < 5; i++) { const q = L.lower(0.5 + i * 0.1), an = PI / 2 + o * (0.2 + i * 0.1), len = a * (0.05 + 0.02 * i) * look.lower; lines(g, [[q, [q[0] + Math.cos(an) * len, q[1] + Math.sin(an) * len]]], wh(0.5), a * 0.008); }
    g.restore();
    return [ix, iy];
  }
  // what is in an iris: the dream as every world shows it (static/dreameye.js) – but a fire is triangles rising, hot
  function irisWorld(g, style, ix, iy, R, mirror, al, o) {
    if (style !== 'fire' && style !== 'embers') { DreamEye.irisWorld(g, style, ix, iy, R, mirror, al, o); return; }
    const T = performance.now() / 1000, heat = o.heat === undefined ? 1 : o.heat, n = style === 'fire' ? 20 : 11;
    g.save(); g.translate(ix, iy);
    g.globalAlpha = al; g.fillStyle = '#140404'; g.fillRect(-R, -R, R * 2, R * 2);
    o.pic(0, 0, R * 2.3, al * 0.3);
    g.globalCompositeOperation = 'lighter';
    for (let k = 0; k < n; k++) {
      const u = (T / (1.4 + (k % 4) * 0.3) + k * 0.37) % 1, x = Math.sin(k * 2.4 + u) * R * 0.7, y = R * (0.95 - 1.9 * u * (0.5 + 0.5 * heat)), s = R * (0.1 + 0.08 * ((k * 7) % 5) / 4) * (1 - 0.5 * u);
      g.globalAlpha = 1; poly(g, tri(x, y, s, Math.sin(T * 2 + k) * 0.3)); g.fillStyle = `hsla(${8 + (k % 5) * 9},95%,55%,${al * Math.sin(PI * u) * 0.85})`; g.fill();
    }
    g.restore();
  }
  // A pupil that is not round. The soft shimmers and the cat's slit are every world's (static/dreameye.js); what
  // today's look draws as a sign is a figure here: for 'heart' a tribar, beating, for 'star' a wire cube flipping, for
  // 'spiral' a square spiral turning.
  function pupilShape(g, shape, x, y, pr, R, mirror, o) {
    if (shape !== 'heart' && shape !== 'star' && shape !== 'spiral') { DreamEye.pupilShape(g, shape, x, y, pr, R, mirror, o); return; }
    const al = g.globalAlpha, T = (o.now === undefined ? performance.now() : o.now) / 1000, beat = o.beat || 0, dir = mirror ? -1 : 1, base = tone(o.hue);
    g.save();
    poly(g, ngon(x, y, pr * 1.1, 6, PI / 6)); g.fillStyle = '#020204'; g.fill();
    if (shape === 'heart') {
      const b = 1 + 0.08 * Math.sin(T * (o.fire ? 7 : 3.2));
      tribar(g, x, y + pr * 0.08, pr * 0.95 * b, T * 0.2 * dir, o.fire ? [18, 35, 50] : [322, 50, 190], al, false, true);
    } else if (shape === 'star') {
      necker(g, x, y, pr * 1.05, T, col(base, 70, 1), wh(0.6), pr * 0.09, al);
    } else {
      g.globalAlpha = al; lines(g, [squareSpiral(x, y, pr * 1.02, 13, T * 1.6 * dir)], col(base, 68, 0.95), pr * 0.07 * (1 + 0.5 * beat));
    }
    g.restore(); g.globalAlpha = al;
  }

  // ---------- what lives around the eyes and drifts through the windows ----------
  // One living thing d at age ms, faded in and out by env, drawn at size s, its drifting height y (static/dreamlife.js
  // describes d and o). 'lighter' is set by the caller.
  function life(g, d, age, env, s, y, o) {
    const T = age / 1000, r = rng(((d.born || 0) * 7 + d.x * 13 + (d.spin || 1) * 101) | 0), x = d.x, hue = tone(d.hue), kind = d.kind, spin = d.spin || 1;
    g.globalAlpha = 1;
    if (kind === 'bloom') {                            // squares unfolding, each turned a little further: a flower of rulers
      const grow = ease(age / 2500);
      for (let k = 5; k >= 0; k--) { const P = ngon(x, y, s * (0.12 + 0.11 * k) * grow, 4, k * PI / 12 * grow + spin * T * 0.1); poly(g, P); g.fillStyle = col(INK[k % 3], 55, 0.12 * env); g.fill(); lines(g, [P], col(INK[k % 3], 70, 0.8 * env), s * 0.02, true); }
    } else if (kind === 'mandala') {                   // a hexagon and two triangles turning against each other, rings between
      const R = s * 0.55;
      rings(g, x, y, R * 0.3, R * 1.05, 4, wh(0.3 * env), s * 0.01);
      lines(g, [ngon(x, y, R, 6, T * 0.2 * spin)], col(INK[0], 65, 0.85 * env), s * 0.022, true);
      lines(g, [tri(x, y, R * 0.95, -T * 0.3 * spin), tri(x, y, R * 0.95, -T * 0.3 * spin + PI)], col(INK[1], 65, 0.85 * env), s * 0.018, true);
      poly(g, ngon(x, y, R * 0.28, 4, T * 0.5)); g.fillStyle = col(INK[2], 65, 0.7 * env); g.fill();
    } else if (kind === 'tree') {                      // a Pythagoras tree growing: squares on the sides of right triangles
      const grown = ease(age / 3500) * 6, th = PI / 4 + 0.12 * Math.sin(T * 0.6 + spin);
      const grow = (A, v, depth) => {
        const k = clamp(grown - depth); if (k <= 0 || depth > 5) return;
        const vk = [v[0] * k, v[1] * k], n = [vk[1], -vk[0]], B = [A[0] + vk[0], A[1] + vk[1]], D = [A[0] + n[0], A[1] + n[1]], E = [B[0] + n[0], B[1] + n[1]];
        poly(g, [A, B, E, D]); g.fillStyle = col(INK[depth % 3], 58, 0.22 * env); g.fill(); lines(g, [[A, B, E, D]], wh(0.55 * env), s * 0.008, true);
        if (k < 1) return;
        const cs = Math.cos(th), sn = Math.sin(th), w = [(v[0] * cs + v[1] * sn) * cs, (-v[0] * sn + v[1] * cs) * cs], C = [D[0] + w[0], D[1] + w[1]];
        grow(D, w, depth + 1); grow(C, [E[0] - C[0], E[1] - C[1]], depth + 1);
      };
      const w0 = s * 0.32; grow([x - w0 / 2, d.y + s * 0.6], [w0, 0], 0);
    } else if (kind === 'moth') {                      // a tesseract's shadow tumbling along a looping path
      const k = T * 0.6; cube3d(g, x + Math.sin(k * 1.3) * s * 1.1, y + Math.sin(k * 2.1) * s * 0.5, s * 0.28, T * 0.7, T * 0.9 + spin, col(hue, 70, 0.85 * env), s * 0.02, true);
    } else if (kind === 'bubbles') {                   // hexagons rising and turning
      for (let j = 0; j < 7; j++) {
        const ph = (T + j * 0.7) % 4.5, bx = x + Math.sin(ph * 2 + j) * s * 0.35 + (j - 3) * s * 0.12, by = d.y + s * 0.6 - ph * s * 0.5, al = env * Math.min(1, ph * 2, (4.5 - ph) * 1.5);
        lines(g, [ngon(bx, by, s * (0.06 + 0.04 * (j % 3)), 6, ph + j)], col(INK[j % 3], 70, 0.85 * al), s * 0.014, true);
      }
    } else if (kind === 'aurora') {                    // a band that twists through itself: its two sides in two inks
      const n = 24, P = [];
      for (let i = 0; i <= n; i++) { const u = i / n; P.push([x + (u - 0.5) * s * 4, y + Math.sin(u * 6 + T * 0.9) * s * 0.25, Math.cos(u * PI * 3 + T * 0.8) * s * 0.22]); }
      for (let i = 0; i < n; i++) {
        const [x0, y0, w0] = P[i], [x1, y1, w1] = P[i + 1];
        poly(g, [[x0, y0 - w0], [x1, y1 - w1], [x1, y1 + w1], [x0, y0 + w0]]); g.fillStyle = col(w0 + w1 > 0 ? INK[0] : INK[1], 60, 0.4 * env); g.fill();
      }
      lines(g, [P.map(([px, py, w]) => [px, py - w]), P.map(([px, py, w]) => [px, py + w])], wh(0.6 * env), s * 0.012);
    } else if (kind === 'orbit') {                     // small triangles circling one eye, each with a short wake
      const [ex, ey, ea] = o.anchor || [x, y, s * 0.6];
      for (let j = 0; j < 3; j++) for (let q = 0; q < 4; q++) {
        const an = (age - q * 80) / (900 + j * 400) * (j % 2 ? -1 : 1) + j * 2.1;
        poly(g, tri(ex + Math.cos(an) * ea * (1.15 + j * 0.12), ey + Math.sin(an) * ea * (0.75 + j * 0.08), ea * 0.08 * (1 - q * 0.2), an * 2)); g.fillStyle = col(INK[j], 65, env * (q ? 0.35 * (1 - q / 4) : 0.9)); g.fill();
      }
    } else if (kind === 'tear') {                      // a diamond falls, and breaks into shards
      const p = age / d.life, fall = Math.min(1, p / 0.55), ty = d.y + fall * fall * s * 9;
      if (p < 0.6) {
        const D = [[x, ty - s * 0.6], [x + s * 0.3, ty], [x, ty + s * 0.35], [x - s * 0.3, ty]];
        poly(g, D); g.fillStyle = col(hue, 62, 0.6); g.fill(); lines(g, [D], wh(0.9), s * 0.04, true);
        lines(g, [[[x, ty - s * 0.6], [x, ty - s * (0.6 + 1.5 * fall)]]], col(hue, 70, 0.5), s * 0.03);
      } else {
        const q = (p - 0.6) / 0.4;
        for (let j = 0; j < 9; j++) { const an = j * 0.7 + r() * 0.5, rr = q * s * (2 + 3 * r()); poly(g, tri(x + Math.cos(an) * rr, d.y + s * 9 + Math.sin(an) * rr * 0.5 + q * s * 2, s * 0.22, an + q * 6)); g.fillStyle = col(INK[j % 3], 65, (1 - q) * 0.9); g.fill(); }
      }
    } else if (kind === 'stars') {                     // where today's look bursts into stars: small squares turning and flashing
      const q = age / d.life;
      for (const [an, rr, ph] of d.puffs) {
        const r2 = d.size * rr * (0.7 + 0.5 * q), tw = Math.pow(0.5 + 0.5 * Math.sin(age / 90 + ph * 40), 2), sz = d.size * 0.12 * (d.big || 1) * (1 - q) * (0.6 + ph);
        const P = ngon(x + Math.cos(an) * r2, d.y + Math.sin(an) * r2 * 0.7, sz * (0.7 + 0.5 * tw), 4, age / 400 + ph * 9);
        poly(g, P); g.fillStyle = col(INK[Math.floor(ph * 7) % 3], 65, (1 - q) * (0.3 + 0.6 * tw)); g.fill(); lines(g, [P], wh((1 - q) * 0.7), Math.max(0.6, sz * 0.15), true);
      }
    } else if (kind === 'ember') {                     // a warm triangle rising, turning
      const q = age / d.life, ex = x + Math.sin(age / 300 + spin * 9) * d.size * 6, ey = d.y - q * o.H * 0.75;
      poly(g, tri(ex, ey, d.size * 1.6, age / 250)); g.fillStyle = `hsla(${(d.hue || 20) + 8},95%,60%,${0.85 * (1 - q)})`; g.fill();
    } else if (kind === 'fireheart') {                 // where today's look lets a heart rise: a small warm tribar
      const q = age / d.life;
      tribar(g, x + Math.sin(age / 500 + spin * 7) * d.size, d.y - q * o.H * 0.7, d.size * 1.4, Math.sin(age / 700) * 0.3, [12, 32, 50], 0.9 * (1 - q), false, false);
    } else if (kind === 'sparks') {                    // shards flying out from where a fire flared up
      const q = age / d.life, out = 1 - (1 - q) * (1 - q);
      for (const [an, sp, ph] of d.puffs) {
        const far = d.size * sp * out;
        poly(g, tri(x + Math.cos((d.dir || 0) + an) * far, d.y + Math.sin((d.dir || 0) + an) * far + d.size * 0.3 * q * q, d.size * 0.11 * (0.6 + ph) * (1.2 - q), age / 80 + ph * 9));
        g.fillStyle = `hsla(${(d.hue || 20) + ph * 30},95%,62%,${(1 - q) * (0.6 + 0.4 * Math.sin(age / 55 + ph * 40))})`; g.fill();
      }
    } else if (kind === 'zzz') {                       // asleep: squares rise, each larger than the last
      const q = age / d.life;
      for (let j = 0; j < 3; j++) { const qj = q - j * 0.14; if (qj > 0) lines(g, [ngon(x + Math.sin(age / 500 + j * 2) * d.size * 0.6 + qj * d.size * 1.5, d.y - qj * d.size * 5, d.size * (0.25 + 0.5 * qj), 4, PI / 4 + qj)], col(INK[j], 70, 0.85 * (1 - q)), Math.max(1, d.size * 0.06), true); }
    } else {                                           // 'cloud', and whatever else: a drift of small cubes
      const puffs = d.puffs && d.puffs.length ? d.puffs : Array.from({ length: 7 }, () => [r() - 0.5, r() - 0.5, 0.4 + 0.4 * r()]);
      puffs.forEach(([px, py, pr], k) => cube(g, x + px * s * 1.4 + Math.sin(T * 0.4 + k) * s * 0.05, y + py * s * 0.9, s * 0.2 * pr, 0.45 * env, (k + Math.floor(T / 3)) % 2, false, k % 2 ? INK : [INK[1], INK[2], INK[0]]));
    }
    g.globalAlpha = 1;
  }

  // ---------- the faces of light ----------
  // Three masks drawn with a ruler. v is the face rule's word: the sign on the forehead comes with the hints, and fainter
  // the jaw (the outline); what stands over the head, the nose and the mouth only in the rare moment, clearly then.
  // The brow is the eye's own. Drawn twice by the page: without `ink` into the mask the dream shines through (so:
  // without colours), with it as the world's own colour over that.
  const FACES = ['tribar', 'necker', 'cafe'];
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
    const [hA, hB, hC] = mode === 'tribar' ? [322, 50, 190] : mode === 'necker' ? [190, 50, 322] : [50, 322, 190];
    const sq = (q, r, style) => { c.fillStyle = style; c.fillRect(q[0] - r, q[1] - r, r * 2, r * 2); };
    c.save(); c.globalAlpha = 1;
    const la = mark * pH(0.2, 1), m0 = F(0, -2.6);    // the sign on the forehead
    if (la > 0.004) {
      if (mode === 'tribar') tribar(c, m0[0], m0[1], a * 0.85, Math.sin(T * 0.4) * 0.15, [hA, hB, hC], la, mono, true);
      else if (mode === 'necker') necker(c, m0[0], m0[1], a * 1.05, T, ST(hA, 68, 1), ST(hB, 62, 0.45), a * 0.06, la);
      else {                                           // a diamond of the café wall: its rows of tiles slide against each other
        const q = a * 0.22;
        c.save(); c.translate(m0[0], m0[1]); c.rotate(PI / 4);
        for (let rr = 0; rr < 4; rr++) for (let k = 0; k < 4; k++) if ((rr + k) % 2 === 0) { c.fillStyle = ST(rr % 2 ? hA : hB, 64, la); c.fillRect((k - 2) * q + (rr % 2 ? 1 : -1) * q * 0.25 * Math.sin(T * 0.8), (rr - 2) * q, q, q); }
        lines(c, [0, 1, 2, 3, 4].map(rr => [[-2 * q, (rr - 2) * q], [2 * q, (rr - 2) * q]]), ST(hC, 70, la * 0.7), a * 0.025);
        c.restore();
      }
    }
    const ha = hair * pr(0, 0.9);                      // what stands over the head and falls beside it
    if (ha > 0.004) {
      strands.forEach((P0, k) => {
        const i = k % 5, m = pr(0.1 + i * 0.06, 0.6 + i * 0.06), n = Math.max(2, Math.ceil(P0.length * m)), P = P0.slice(0, n).filter((_, j) => j % 3 === 0 || j === n - 1);
        if (mode === 'necker') {                       // stairs: every piece a step across and a step down
          const steps = [P[0]]; for (let j = 1; j < P.length; j++) steps.push([P[j][0], P[j - 1][1]], P[j]);
          lines(c, [steps], ST(INK[i % 3], 66, 0.85 * ha), a * 0.035);
        } else if (mode === 'cafe') {                  // rows of tiles along the strand, every second one filled
          lines(c, [P], ST(hC, 70, 0.5 * ha), a * 0.02);
          P.forEach((q, j) => { if ((j + i) % 2 === 0) sq(q, a * 0.1, ST(j % 4 ? hA : hB, 62, 0.9 * ha)); });
        } else {                                       // ruled lines with a square at every joint
          lines(c, [P], ST(INK[i % 3], 66, 0.85 * ha), a * 0.035);
          P.forEach(q => sq(q, a * 0.05, ST(hB, 75, ha)));
        }
      });
      if (mode === 'tribar') for (let k = -2; k <= 2; k++) { const q = F(k * 1.3, -4.1 + Math.abs(k) * 0.35); tribar(c, q[0], q[1], a * 0.4, k * 0.3, [hA, hB, hC], ha * pr(0.2 + Math.abs(k) * 0.1, 0.9), mono, false); }
      else if (mode === 'necker') for (let k = -2; k <= 2; k++) { const q = F(k * 1.3, -4.1 + Math.abs(k) * 0.35); necker(c, q[0], q[1], a * 0.55, T + k * 1.2, ST(hA, 70, 1), ST(hB, 60, 0.5), a * 0.035, ha * pr(0.2 + Math.abs(k) * 0.1, 0.9)); }
      else { const top = F(0, -4.0); for (let k = -3; k <= 3; k++) sq([top[0] + k * a * 0.45, top[1] + Math.abs(k) * a * 0.2], a * 0.16, ST(k % 2 ? hA : hC, 62, ha * 0.8)); }
    }
    const oa = outline * po(0.2, 1);                   // the jaw: straight pieces, a square at each joint
    if (oa > 0.004) jaws.forEach(P0 => {
      const Q = P0.filter((_, i) => i % 4 === 0 || i === P0.length - 1), n = Math.max(2, Math.ceil(Q.length * po(0.2, 0.8))), P = Q.slice(0, n);
      lines(c, [P], ST(hB, 70, 0.8 * oa), a * 0.035); P.forEach(q => sq(q, a * 0.055, ST(hA, 70, oa)));
    });
    const na = nose * pr(0.3, 1);                      // the nose: two ruled lines, its base, a small diamond on its tip
    if (na > 0.004) {
      lines(c, S.filter(k => k.name === 'nose side').map(k => k.pts), ST(hC, 72, na), a * 0.045);
      lines(c, [lip('nose base')], ST(hA, 70, na), a * 0.04);
      const tip = lip('nose tip')[0]; poly(c, ngon(tip[0], tip[1], a * 0.13, 4, 0)); c.fillStyle = ST(hB, 70, na); c.fill();
    }
    const ma = mouth * pr(0.4, 1);                     // the mouth: closed, a flat shape between the lips, a ruled line through it
    if (ma > 0.004) {
      const up = lip('upper lip'), lw = lip('lower lip');
      c.beginPath(); c.moveTo(up[0][0], up[0][1]); for (const q of up) c.lineTo(q[0], q[1]); for (let i = lw.length - 1; i >= 0; i--) c.lineTo(lw[i][0], lw[i][1]); c.closePath();
      c.fillStyle = ST(hA, 58, 0.55 * ma); c.fill();
      lines(c, [lip('lips')], ST(hB, 75, ma), a * 0.04);
    }
    c.restore(); c.globalAlpha = 1;
  }

  // ---------- the large motifs of a dream window (world-classic.js describes m and o) ----------
  // --- the third eye: in a cube seen on its corner, moiré rings around it. In trance it opens in every window
  function third(c, m, t, dt, o) {
    const [cx, cy] = o.mid, R = Math.min(o.W, o.H) * 0.27 * (1 + 0.02 * o.pulse), T = t / 1000, n = [10, 16, 24][o.tier] || 16;
    night(c, cx, cy, R * 2.1, 0.6);
    c.save();
    rings(c, cx, cy, R * 1.1, R * 2.1, n, wh(0.22), R * 0.016);
    rings(c, cx + R * 0.12 * Math.cos(T * 0.3), cy + R * 0.12 * Math.sin(T * 0.37), R * 1.1, R * 2.1, n, col(tone(o.hue), 65, 0.3), R * 0.016);
    cubeHex(c, cx, cy, R * 1.05, T * 0.08, Math.floor(T / 5) % 2, 0.75);
    c.fillStyle = 'rgba(4,4,10,.94)'; poly(c, ngon(cx, cy, R * 0.8, 6, T * 0.08 - PI / 2)); c.fill();
    c.restore(); c.globalAlpha = 1;
    m.mirror = false;
    o.eye(c, m, dt, cx, cy + R * 0.04, R * 0.62, DreamEye.LOOKS.nymph);
  }
  // --- a mandala: the dream folded in a hexagon, triangles turning against each other around it
  function mandala(c, m, t, dt, o) {
    const [cx, cy] = o.mid, R = Math.min(o.W, o.H) * 0.3 * (1 + 0.03 * o.pulse), T = t / 1000, ph = (m.seed % 628) / 100;
    night(c, cx, cy, R * 2, 0.55);
    c.save();
    for (let i = 0; i < 3; i++) { const r = R * (1.15 + 0.22 * i), rot = T * 0.05 * (i % 2 ? 1 : -1) + i * 0.3; lines(c, [tri(cx, cy, r, rot), tri(cx, cy, r, rot + PI)], col(INK[i], 64, 0.75), R * 0.014, true); }
    const hex = ngon(cx, cy, R, 6, T * 0.02);
    c.save(); poly(c, hex); c.clip(); c.fillStyle = '#000'; c.fill();
    o.softPiece(c, t, (sc, n) => kaleido(sc, o.pic, n, t, ph, o.tier ? 12 : 8), cx, cy, R * 1.45, 1);
    c.restore();
    lines(c, [hex], wh(0.85), R * 0.014, true); lines(c, [ngon(cx, cy, R * 1.06, 6, -T * 0.03)], col(INK[1], 66, 0.7), R * 0.01, true);
    c.restore(); c.globalAlpha = 1;
  }
  // --- impossible shapes (DreamLife.impossible): every face the dream in one of three inks, its edges ruled, the
  // darkest faces hatched; on the stairs a small cube walks – always upwards, never arriving
  function shape(c, m, t, dt, o) {
    const sh = DreamLife.impossible(m.kind), [cx, cy] = o.mid, S = Math.min(o.W, o.H) * 0.485 * (1 + 0.025 * o.pulse), T = t / 1000;
    const path = f => { c.beginPath(); for (const [x, y] of f.pts) c.lineTo(x * S, y * S); c.closePath(); };
    const TONE = [[50, 72], [190, 52], [322, 36]];
    night(c, cx, cy, S * 1.15, 0.6);
    c.save(); c.translate(cx, cy); c.rotate((m.seed & 1 ? 1 : -1) * T * TAU / 150 + m.seed % 7);
    sh.faces.forEach((f, i) => {
      c.save(); path(f); c.clip();
      const n = S * 3.1, u = 0.5 + 0.14 * Math.sin(i * 2.1 + t / 9000), v = 0.5 + 0.14 * Math.cos(i * 1.3 + t / 11000), k = f.shade < 0.2 ? 0 : f.shade < 0.5 ? 1 : 2;
      c.globalAlpha = f.fade ? 0.4 : f.glass ? 0.2 : 0.85; c.drawImage(o.pic, -u * n, -v * n, n, n);
      c.globalAlpha = (f.glass ? 0.2 : 0.5) * (f.fade ? 0.6 : 1); c.fillStyle = `hsl(${TONE[k][0]},85%,${TONE[k][1]}%)`; c.fillRect(-S * 1.1, -S * 1.1, S * 2.2, S * 2.2);
      if (k === 2 && o.tier > 0 && !f.glass) { c.globalAlpha = 0.4; c.strokeStyle = '#000'; c.lineWidth = Math.max(0.6, S * 0.008); c.beginPath(); for (let q = -24; q <= 24; q++) { c.moveTo(q * S * 0.05 - S * 0.5, -S * 1.1); c.lineTo(q * S * 0.05 + S * 0.5, S * 1.1); } c.stroke(); }
      c.restore();
    });
    c.globalAlpha = 1;
    const strong = [], faint = [];
    for (const f of sh.faces) (f.fade || f.glass || f.wall ? faint : strong).push(f.pts.map(([x, y]) => [x * S, y * S]));
    lines(c, faint, wh(0.35), S * 0.004, true); lines(c, strong, wh(0.9), S * 0.008, true);
    if (sh.path) {
      const n = sh.path.length, uu = (t / 620) % n, k = uu | 0, fr = uu - k, e = fr < 0.5 ? 2 * fr * fr : 1 - (-2 * fr + 2) ** 2 / 2, [ax, ay] = sh.path[k], [bx, by] = sh.path[(k + 1) % n];
      cube(c, lerp(ax, bx, e) * S, (lerp(ay, by, e) - 0.05 - 0.06 * Math.sin(fr * PI)) * S, S * 0.04, 0.95, 0, false);
    }
    c.restore(); c.globalAlpha = 1;
  }

  // ---------- the night behind Dreamy Eyes: where the dream shows (white into bk) ----------
  function backMask(bk, mode, t, w, h, al, o) {
    const m = Math.min(w, h), T = t / 1000;
    bk.save();
    if (mode === 'clouds') {                           // cubes drifting through, turning inside out now and then
      for (let k = 0; k < 12; k++) {
        const x = (((hash(7, k) + T * 0.006 * (0.5 + hash(9, k))) % 1.2) - 0.1) * w, y = hash(8, k) * h + Math.sin(T * 0.3 + k) * m * 0.03;
        cube(bk, x, y, m * (0.06 + 0.1 * hash(5, k)), al * (0.3 + 0.4 * hash(6, k)), (k + Math.floor(T / 7 + hash(4, k))) % 2, true);
      }
    } else if (mode === 'fractal') {                   // moiré: two sets of rings wandering over each other
      const n = 26, R = Math.hypot(w, h) * 0.6;
      rings(bk, w / 2 + Math.cos(T * 0.11) * m * 0.09, h / 2 + Math.sin(T * 0.13) * m * 0.07, R / n, R, n, wh(al * 0.55), R / n * 0.42);
      rings(bk, w / 2 - Math.cos(T * 0.09) * m * 0.09, h / 2 - Math.sin(T * 0.12) * m * 0.07, R / n, R, n, wh(al * 0.55), R / n * 0.42);
    } else {                                           // the café wall: rows of tiles sliding against each other – they seem to tilt
      const q = m * 0.09, rows = Math.ceil(h / q) + 1, cols = Math.ceil(w / q) + 3;
      bk.fillStyle = wh(al * 0.6);
      for (let r = 0; r < rows; r++) { const off = (Math.sin(T * 0.25 + r * 0.9) * 0.5 - 1) * q; for (let k = 0; k < cols; k += 2) bk.fillRect(off + k * q, r * q, q, q * 0.92); }
      bk.fillStyle = wh(al * 0.18); for (let r = 1; r < rows; r++) bk.fillRect(0, r * q - q * 0.08, w, q * 0.08);
    }
    bk.restore();
  }

  // ---------- the sky of a dream window: cubes tumbling around the middle, rings behind them ----------
  function skyClouds(cg, t, o) {
    const { w, h } = o, T = t / 1000 + o.drift * 40, m = Math.min(w, h), cx = w / 2, cy = h / 2, R = m * 0.3;
    rings(cg, cx, cy, R * 0.4, R * 1.8, o.tier > 0 ? 9 : 5, wh(0.2), R * 0.04);
    for (let k = 0; k < (o.tier > 0 ? 18 : 10); k++) {
      const an = k * 2.4 + T * 0.02 + o.index, rad = R * (0.3 + 1.2 * noise2(k, 5)) * (1 + 0.12 * o.swell);
      cube(cg, cx + Math.cos(an) * rad * w / m, cy + Math.sin(an) * rad * h / m, R * (0.22 + 0.3 * noise2(k, 8)), 0.45 + 0.25 * o.swell, (k + Math.floor(T / 4)) % 2, true);
    }
    cg.globalAlpha = 1; cg.globalCompositeOperation = 'source-in';
    o.dream(cg, 0, 0, w, h, 1.2 + 0.1 * Math.sin(T / 19 + o.index), 0.5 + 0.2 * Math.sin(T / 26 + o.index * 1.7), 0.5 + 0.2 * Math.cos(T / 33 + o.index * 2.3));
  }

  // ---------- what fills the night: small figures tumbling through everything ----------
  function air(g, t, o) {
    const T = t / 1000, n = [14, 26, 40][o.tier] || 26, m = Math.min(o.W, o.H);
    g.save(); g.globalCompositeOperation = 'lighter';
    for (let i = 0; i < n; i++) {
      const z = 0.3 + 0.7 * hash(41, i), x0 = hash(42, i), y0 = hash(43, i), x = (((x0 + T * 0.003 * z) % 1) + 1) % 1, y = (((y0 - T * 0.006 * z) % 1) + 1) % 1;
      lines(g, [ngon(x * o.W, y * o.H, m * 0.012 * z + 2, 3 + i % 3, T * (0.3 + z) + i)], col(INK[i % 3], 70, 0.12 + 0.25 * z), 1, true);
    }
    g.restore();
  }

  // ---------- fire: columns of triangles flickering, shards flying up ----------
  function flames(g, t, k, side, o) {
    const { W, H } = o, T = t / 1000, n = (W > H ? 14 : 9) * (o.perf > 30 ? 1 : 0.7) | 0, bw = W / n, K = Math.min(1, k), m = Math.min(W, H);
    g.save(); g.globalCompositeOperation = 'lighter';
    for (let i = 0; i < n; i++) {
      const u = (i + 0.5) / n, near = (u - side) / 0.3, hh = H * 0.5 * k * (0.5 + 0.5 * hash(51, i)) * (0.7 + 0.6 * Math.exp(-near * near)) * (0.85 + 0.15 * Math.sin(T * 3 + i * 2));
      for (let j = 0; j < 5; j++) {
        const f = j / 5, y0 = H - hh * f * 0.8, hj = hh * (1 - f) * 0.6, wj = bw * (1 - f * 0.7) * 0.95, xj = u * W + Math.sin(T * 4 + i + j) * bw * 0.08 * j;
        const P = [[xj - wj / 2, y0], [xj + wj / 2, y0], [xj + Math.sin(T * 3 + i * 1.7 + j) * wj * 0.25, y0 - hj]];
        poly(g, P); g.fillStyle = `hsla(${6 + j * 11},95%,${48 + j * 6}%,${0.32 * K})`; g.fill();
        lines(g, [P], `hsla(${40 + j * 4},95%,70%,${0.35 * K})`, 1, true);
      }
    }
    for (let i = 0; i < n * 2; i++) {
      const q = (T / (1.2 + hash(53, i)) + hash(54, i)) % 1;
      poly(g, tri((hash(55, i) + (hash(56, i) - 0.5) * 0.1 * q) * W, H - q * H * 0.6 * k, m * 0.012, T * 3 + i)); g.fillStyle = `hsla(45,95%,65%,${(1 - q) * 0.8 * K})`; g.fill();
    }
    g.restore();
  }

  // ---------- the trance (world-classic.js describes p and o) ----------
  function tranceBack(g, t, p, o) {                    // the room darkens; a tunnel of squares pulls towards the eye; stars of triangles turn around it
    const { W, H } = o, T = t / 1000, R = Math.hypot(W, H) * 0.55, few = o.perf <= 45;
    g.fillStyle = `rgba(3,3,8,${0.6 * p.dim})`; g.fillRect(0, 0, W, H);
    g.save(); g.globalCompositeOperation = 'lighter';
    if (p.tun > 0.01) for (let j = 0, n = few ? 10 : 16; j < n; j++) {
      const s = (T / 2 + j / n) % 1, r = R * (1 - s) ** 1.5 + p.A * 0.5;
      lines(g, [ngon(p.ex, p.ey, r, 4, s * 1.2 + T * 0.1)], col(INK[j % 3], 62, 0.55 * p.tun * Math.sin(s * PI)), p.A * 0.03 * (1 - s) + 1, true);
    }
    if (p.mand > 0.01) for (let i = 0; i < (few ? 2 : 3); i++) {
      const r = p.A * (1.3 + 0.75 * i) * (0.6 + 0.4 * p.mand), rot = T / (5 + i * 1.3) * (i % 2 ? -1 : 1);
      lines(g, [tri(p.ex, p.ey, r, rot), tri(p.ex, p.ey, r, rot + PI)], col(INK[i], 66, 0.7 * p.mand), p.A * 0.025, true);
    }
    if (p.pull > 0.01) for (let k = 0; k < 40; k++) {
      const s = (T / 1.3 + k / 40 * 3.7) % 1, r = R * (1 - s), an = k * 2.399 + s * 5 + T / 1.5;
      poly(g, tri(p.ex + Math.cos(an) * r, p.ey + Math.sin(an) * r * 0.92, p.A * 0.06 * (0.5 + s), an)); g.fillStyle = col(INK[k % 3], 65, 0.7 * p.pull * s); g.fill();
    }
    g.restore();
  }
  function tranceEye(g, t, p, o) {                     // the third eye: a diamond standing upright, the dream turning in a hexagon in it
    const { ex, ey, A } = p, B = A * 0.55 * p.eo, { W, H } = o, T = t / 1000;
    g.save(); g.globalAlpha = 1;
    if (p.dot > 0.01) { poly(g, ngon(ex, ey, A * 0.12, 4, PI / 4 + T * 0.5)); g.fillStyle = wh(p.dot); g.fill(); lines(g, [ngon(ex, ey, A * 0.3, 4, -T * 0.3)], col(INK[2], 70, 0.8 * p.dot), A * 0.02, true); }
    if (p.eo > 0.01) {
      const D = [[ex, ey - A], [ex + B * 1.6, ey], [ex, ey + A], [ex - B * 1.6, ey]], ir = A * 0.4 * Math.min(1, p.eo * 1.5);
      poly(g, D); g.fillStyle = 'rgba(4,4,10,.95)'; g.fill();
      g.save(); poly(g, D); g.clip();
      g.save(); poly(g, ngon(ex, ey, ir, 6, T / 6)); g.clip();
      if (o.dream) DreamBrush.cover(g, o.dream, ex - ir, ey - ir, ir * 2, ir * 2); else { g.fillStyle = col(INK[0], 35, 1); g.fill(); }
      g.restore();
      rings(g, ex, ey, ir * 0.3, ir, 6, 'rgba(0,0,0,.3)', ir * 0.04);
      poly(g, ngon(ex, ey, ir * (0.38 + 0.5 * p.pull), 6, T / 6 + PI / 6)); g.fillStyle = '#020204'; g.fill();
      poly(g, ngon(ex - ir * 0.3, ey - ir * 0.34, ir * 0.1, 4, PI / 4)); g.fillStyle = wh(0.85); g.fill();
      g.restore();
      lines(g, [D], wh(0.9 * p.eo), A * 0.02, true); lines(g, [D.map(([x, y]) => [ex + (x - ex) * 1.12, ey + (y - ey) * 1.08])], col(INK[1], 65, 0.8 * p.eo), A * 0.012, true);
      const rays = [];                                 // lashes: straight rays off its upper edges
      for (const s of [-1, 1]) for (let j = 1; j < 8; j++) { const u = j / 8, x = lerp(ex, ex + s * B * 1.6, u), y = lerp(ey - A, ey, u), len = A * 0.2 * p.eo; rays.push([[x, y], [x + s * len * 0.5, y - len]]); }
      lines(g, rays, col(INK[2], 70, 0.8 * p.eo), A * 0.012);
    }
    if (p.view > 0.01 && o.dream) {                    // through the wide pupil: the dream, large and clear, in a hexagon
      const R = Math.min(W, H) * 0.46 * p.view, hex = ngon(ex, ey, R, 6, PI / 6);
      g.globalAlpha = Math.min(1, p.view * 1.2); g.save(); poly(g, hex); g.clip(); DreamBrush.cover(g, o.dream, ex - R, ey - R, R * 2, R * 2); g.restore(); g.globalAlpha = 1;
      lines(g, [hex], wh(0.8 * p.view), R * 0.012, true); lines(g, [ngon(ex, ey, R * 1.06, 6, PI / 6 + T * 0.05)], col(INK[0], 66, 0.7 * p.view), R * 0.008, true);
    }
    g.restore();
  }

  // ---------- "you in the dream", and a painted face coming through the pupils: what is drawn around the picture ----------
  const you = {
    FRAMES: ['cubes', 'moire', 'tribars'],
    behind: {
      cubes(c, n, t, hue, al) {                        // a wreath of cubes behind the head, turning inside out one after another
        const T = t / 1000;
        for (let k = 0; k < 14; k++) { const an = k / 14 * TAU + T * 0.04, rr = n * 0.37; cube(c, n / 2 + Math.cos(an) * rr, n / 2 + Math.sin(an) * rr, n * 0.07, 0.85 * al, (k + Math.floor(T / 3)) % 2, false); }
        c.globalAlpha = 1;
      },
    },
    front: {
      moire(c, n, t, hue, al) {                        // two sets of fine rings around them, wandering over each other
        const T = t / 1000;
        c.save(); c.globalAlpha = al;
        rings(c, n / 2, n / 2, n * 0.34, n * 0.5, 12, col(INK[0], 70, 0.55), n * 0.006);
        rings(c, n / 2 + n * 0.02 * Math.cos(T * 0.5), n / 2 + n * 0.02 * Math.sin(T * 0.6), n * 0.34, n * 0.5, 12, col(INK[1], 70, 0.55), n * 0.006);
        c.restore(); c.globalAlpha = 1;
      },
      tribars(c, n, t, hue, al) {                      // small tribars circling them
        const T = t / 1000;
        for (let k = 0; k < 9; k++) { const an = k / 9 * TAU + T * 0.05, rr = n * 0.4; tribar(c, n / 2 + Math.cos(an) * rr, n / 2 + Math.sin(an) * rr, n * 0.05, an + T * 0.3, [INK[k % 3], INK[(k + 1) % 3], INK[(k + 2) % 3]], 0.9 * al, false, true); }
        c.globalAlpha = 1;
      },
    },
    tints: (hue, t) => ({ glow: 'hsl(190,90%,58%)', halo: 'hsl(50,95%,74%)', rim: `hsl(${322 + 30 * Math.sin(t / 2300)},90%,70%)` }),
    spark(c, x, y, r, hue, tw, al, k) {                // a small diamond in one of the inks, a white square in it
      const P = ngon(x, y, r * 1.5, 4, k * 0.7); c.globalAlpha = 1;
      poly(c, P); c.fillStyle = col(INK[k % 3], 64, 0.8 * tw * al); c.fill();
      c.fillStyle = wh(0.9 * tw * al); c.fillRect(x - r * 0.35, y - r * 0.35, r * 0.7, r * 0.7);
    },
    cloud(c, cx, cy, size, t, al) {                    // the window a picture comes in: a hexagon, smaller ones turning around it
      const T = t / 1000;
      c.globalCompositeOperation = 'lighter'; c.globalAlpha = 1;
      poly(c, ngon(cx, cy, size * 0.44, 6, T * 0.05)); c.fillStyle = wh(al * 0.9); c.fill();
      for (let k = 0; k < 6; k++) { const an = k / 6 * TAU + T * 0.12; poly(c, ngon(cx + Math.cos(an) * size * 0.36, cy + Math.sin(an) * size * 0.36, size * 0.15, 6, -T * 0.2)); c.fillStyle = wh(al * 0.6); c.fill(); }
      lines(c, [ngon(cx, cy, size * 0.52, 6, -T * 0.04)], wh(al * 0.4), size * 0.02, true);
      c.globalCompositeOperation = 'source-over'; c.globalAlpha = 1;
    },
    rings(g, pupils, r, t, hue, p, mist) {             // a hexagon and a square turning at the edge of each window the picture comes through
      const T = t / 1000, al = (1 - p) * (1 - 0.6 * mist), w = (2 + 5 * (1 - p)) * (1 - 0.5 * mist);
      g.save();
      for (const [px, py] of pupils) { lines(g, [ngon(px, py, r, 6, T * 0.5)], col(INK[2], 70, 0.8 * al), w, true); lines(g, [ngon(px, py, r * 1.12, 4, -T * 0.4)], col(INK[0], 66, 0.6 * al), w * 0.6, true); }
      g.restore();
    },
  };

  DreamStyle.register('geometry', {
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
