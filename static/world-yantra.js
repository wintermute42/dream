/* Dream – the style world "yantra" (#227): rangoli and kolam. The colours of powder laid out on a floor (saffron,
   vermilion, magenta, turquoise, leaf green) with lines of gold and rows of white rice-flour dots; lotus petals,
   paisleys, marigolds, rings of petals around a centre, yantra figures – a square with four gates, rings of petals,
   triangles pointing up and down around one dot. It breathes with the music where a page hands over its pulse. No
   deity is drawn – only patterns.

   What today's look shows as signs has its own form here: a lotus bud instead of a heart, small flowers instead of
   stars, rings of rice-flour dots instead of letters. Of a face there is what the face rule lets through
   (static/dreamvis.js) – the nose, in the rare moment, as two fine gold lines and a dot. The lids are thin.

   Everything is plain paths, fills and lines – no blur, no shadow, no filter: old phones. Registers itself with the
   style layer (static/dreamstyle.js). */
(function (root) {
  'use strict';
  const { DreamBrush, DreamVis, DreamLife, DreamEye, DreamStyle } = root;
  const { TAU, clamp, lerp, smooth, rng, hash, noise2, curve, lids, faceFrame, skeleton, kaleido, night } = DreamBrush;
  const PI = Math.PI, ease = x => 1 - Math.pow(1 - clamp(x), 3), seg = (x, a, b) => clamp((x - a) / (b - a));

  // ---------- the materials ----------
  const RANG = [30, 330, 175, 8, 110, 285];            // saffron, magenta, turquoise, vermilion, leaf green, violet
  const rang = hue => RANG[Math.floor((((hue || 0) % 360) + 360) % 360 / 60)];
  const col = (h, l, a) => `hsla(${h},88%,${l}%,${a})`;
  const gold = a => `hsla(44,85%,62%,${a})`;
  const wh = a => `rgba(255,250,240,${a})`;
  const ngon = (x, y, r, n, rot = 0, sy = 1) => Array.from({ length: n }, (_, k) => { const an = rot + k / n * TAU; return [x + Math.cos(an) * r, y + Math.sin(an) * r * sy]; });
  const ring = (x, y, r, n = 40, a0 = 0, a1 = TAU) => Array.from({ length: n + 1 }, (_, k) => { const an = a0 + (a1 - a0) * k / n; return [x + Math.cos(an) * r, y + Math.sin(an) * r]; });
  const tri = (x, y, r, rot) => ngon(x, y, r, 3, rot - PI / 2);
  function poly(c, P) { c.beginPath(); c.moveTo(P[0][0], P[0][1]); for (let i = 1; i < P.length; i++) c.lineTo(P[i][0], P[i][1]); c.closePath(); }
  // fine lines: every line of `list` in one stroke; close: each one round
  function lines(c, list, style, w, close) {
    if (!list.length) return;
    c.strokeStyle = style; c.lineWidth = Math.max(0.5, w); c.lineJoin = 'round'; c.lineCap = 'round'; c.beginPath();
    for (const P of list) { if (P.length < 2) continue; c.moveTo(P[0][0], P[0][1]); for (let i = 1; i < P.length; i++) c.lineTo(P[i][0], P[i][1]); if (close) c.closePath(); }
    c.stroke();
  }
  // rice flour: round dots along a line, every `step`th point
  function dots(c, P, r, style, step = 1) {
    if (r <= 0) return;
    c.fillStyle = style; c.beginPath();
    for (let i = 0; i < P.length; i += step) { c.moveTo(P[i][0] + r, P[i][1]); c.arc(P[i][0], P[i][1], r, 0, TAU); }
    c.fill();
  }
  // a petal from its base (x, y) outwards along ang, len long and w wide (into the current path)
  function petal(c, x, y, len, w, ang) {
    const ca = Math.cos(ang), sa = Math.sin(ang), px = -sa, py = ca, mx = x + ca * len * 0.42, my = y + sa * len * 0.42, tx = x + ca * len, ty = y + sa * len;
    c.moveTo(x, y); c.quadraticCurveTo(mx + px * w, my + py * w, tx, ty); c.quadraticCurveTo(mx - px * w, my - py * w, x, y);
  }
  // a ring of n petals standing on a circle r0, filled and edged
  function petals(c, x, y, r0, len, n, rot, w, fill, edge, lw) {
    c.beginPath(); for (let k = 0; k < n; k++) { const an = rot + k / n * TAU; petal(c, x + Math.cos(an) * r0, y + Math.sin(an) * r0, len, w, an); }
    if (fill) { c.fillStyle = fill; c.fill(); }
    if (edge) { c.strokeStyle = edge; c.lineWidth = Math.max(0.5, lw); c.stroke(); }
  }
  // a paisley: a drop with its tip curled, s tall, turned by ang
  function paisley(c, x, y, s, ang, fill, edge, lw) {
    c.save(); c.translate(x, y); c.rotate(ang); c.beginPath();
    c.moveTo(0, -s * 0.6); c.bezierCurveTo(s * 0.5, -s * 0.4, s * 0.5, s * 0.55, 0, s * 0.55); c.bezierCurveTo(-s * 0.5, s * 0.55, -s * 0.48, -s * 0.05, -s * 0.06, -s * 0.18); c.quadraticCurveTo(s * 0.12, -s * 0.32, 0, -s * 0.6);
    if (fill) { c.fillStyle = fill; c.fill(); }
    if (edge) { c.strokeStyle = edge; c.lineWidth = Math.max(0.5, lw); c.stroke(); }
    if (edge) { c.beginPath(); c.arc(0, s * 0.2, s * 0.12, 0, TAU); c.fillStyle = edge; c.fill(); }
    c.restore();
  }
  // a small flower (a marigold seen from above): petals round a dot
  function flower(c, x, y, r, n, rot, fill, eye) {
    petals(c, x, y, r * 0.15, r * 0.85, n, rot, r * 0.32, fill);
    c.beginPath(); c.arc(x, y, r * 0.22, 0, TAU); c.fillStyle = eye; c.fill();
  }
  // a yantra: a square with four gates, a circle, rings of petals, triangles up and down, the dot in the middle
  function yantra(c, x, y, R, rot, al, mono, T, beat = 0) {
    if (al <= 0.004) return;
    const S = (h, l, a) => (mono ? wh(a) : col(h, l, a)), G = a => (mono ? wh(a) : gold(a)), lw = R * 0.014;
    c.save(); c.globalAlpha = 1;
    const h = R, gw = R * 0.16, gd = R * 0.1, bh = [];   // the square, its gates in the middle of each side
    for (let k = 0; k < 4; k++) {
      const an = k * PI / 2, ca = Math.cos(an), sa = Math.sin(an), P = (u, v) => [x + ca * u - sa * v, y + sa * u + ca * v];
      bh.push(P(h, -h), P(h, -gw), P(h + gd, -gw), P(h + gd, gw), P(h, gw));
    }
    lines(c, [bh], G(0.85 * al), lw, true);
    lines(c, [ring(x, y, R * 0.9, 64), ring(x, y, R * 0.84, 64)], G(0.6 * al), lw * 0.7);
    petals(c, x, y, R * 0.6, R * 0.24 * (1 + 0.08 * beat), 16, rot, R * 0.07, S(RANG[1], 50, 0.35 * al), G(0.8 * al), lw * 0.8);
    petals(c, x, y, R * 0.44, R * 0.18 * (1 + 0.08 * beat), 8, -rot + PI / 8, R * 0.08, S(RANG[0], 55, 0.4 * al), G(0.8 * al), lw * 0.8);
    const tris = [];
    for (let k = 0; k < 2; k++) { const r = R * (0.4 - 0.12 * k); tris.push(tri(x, y - r * 0.08, r, 0), tri(x, y + r * 0.08, r, PI)); }
    lines(c, tris, S(RANG[3], 62, 0.9 * al), lw * 1.1, true);
    c.beginPath(); c.arc(x, y, R * 0.045 * (1 + 0.3 * beat), 0, TAU); c.fillStyle = S(RANG[3], 55, al); c.fill();
    dots(c, ring(x, y, R * 0.96, 48), R * 0.012, wh(0.8 * al), 1);
    c.restore();
  }

  // ---------- the eye: a thin gold lid with a kohl wing, petals around the iris ----------
  function eye(g, cx, cy, a, b, mirror, p) {
    const up = Math.max(0.02, p.open * (1 - p.blink) * (1 - 0.25 * p.squint)), lo = (0.82 + 0.1 * p.open) * (1 - 0.35 * p.squint);
    const L = lids(cx, cy, a, b, mirror, up, lo), o = L.o, T = performance.now() / 1000, hint = p.crease || 0, look = p.look, hue = rang(look.hue);
    const R = Math.min(a * 0.5, b * 1.02), ix = cx + p.gx * a * 0.34 * (mirror ? 0.96 : 1), iy = cy + p.gy * b * 0.32, rot = T * 0.1 * (mirror ? -1 : 1);
    const U = [], Lo = [];
    for (let k = 0; k <= 24; k++) { U.push(L.upper(k / 24)); Lo.push(L.lower(k / 24)); }
    g.save();
    if (p.browAl > 0.01) {                             // the brow, when it comes: an arc of gold with rice-flour dots over it
      const E = p.brow;
      let by0 = cy - b * 1.6 + b * E.inner, by2 = cy - b * 1.7 + b * E.outer, bpy = cy - b * (1.95 + 0.35 * look.arch) + b * E.peak;
      const room = Math.min(by0, by2, bpy) - b * 0.25;
      if (room < 0) { by0 -= room; by2 -= room; bpy -= room; }
      const P = curve([[cx - o * a * 0.8, by0], [cx + o * a * 0.38, bpy], [cx + o * a * 1.02, by2]], 10);
      g.globalAlpha = p.browAl;
      lines(g, [P], gold(0.9), a * 0.02 * look.brow); dots(g, P.map(([x, y]) => [x, y - b * 0.16]), a * 0.018, wh(0.85), 2);
      g.globalAlpha = 1;
    }
    if (hint > 0.01) dots(g, U.map(([x, y], i) => [x, y - b * 0.32 * Math.sin(PI * i / 24)]), a * 0.012, wh(0.6 * hint), 2);   // the crease: a row of dots over the lid
    g.save(); L.path(g); g.clip();
    g.fillStyle = '#0b0507'; g.fillRect(cx - a, cy - b * 1.6, 2 * a, 3.2 * b);
    petals(g, ix, iy, R * 1.02, R * 0.36, 16, rot, R * 0.11, col(hue, 50, 0.45), gold(0.6), a * 0.006);   // a ring of petals around the iris
    g.save(); g.beginPath(); g.arc(ix, iy, R, 0, TAU); g.clip();
    g.fillStyle = '#060204'; g.fillRect(ix - R, iy - R, R * 2, R * 2);
    p.iris(ix, iy, R);                                 // the dream, a world of its own, and whoever is mirrored in it
    g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
    lines(g, [ring(ix, iy, R * 0.97, 48), ring(ix, iy, R * 0.72, 40)], gold(0.5), R * 0.02);   // gold rings in it, spokes between them
    lines(g, Array.from({ length: 8 }, (_, k) => { const an = rot + k / 8 * TAU; return [[ix + Math.cos(an) * R * 0.72, iy + Math.sin(an) * R * 0.72], [ix + Math.cos(an) * R * 0.97, iy + Math.sin(an) * R * 0.97]]; }), gold(0.35), R * 0.012);
    const pr = R * p.pupil;
    if (p.pupilMix < 0.99) { g.globalAlpha = 1 - p.pupilMix; g.beginPath(); g.arc(ix, iy, pr, 0, TAU); g.fillStyle = '#050203'; g.fill(); lines(g, [ring(ix, iy, pr * 1.08, 32)], gold(0.6), R * 0.015); }
    if (p.pupilMix > 0.01) { g.globalAlpha = p.pupilMix; p.pupilShape(ix, iy, pr, R); }
    g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
    if (p.reflect) p.reflect(ix, iy, R);
    g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
    dots(g, [[ix - R * 0.36, iy - R * 0.38]], R * 0.1, wh(0.85)); dots(g, [[ix + R * 0.3, iy + R * 0.27]], R * 0.04, wh(0.5));
    g.restore(); g.restore();
    const wing = L.upper(1), tip = [wing[0] + o * a * 0.28, wing[1] - b * 0.32];   // the lids: thin gold, a kohl wing at the outer corner
    lines(g, [[...U, tip]], gold(0.9), a * 0.012); lines(g, [Lo], gold(0.5), a * 0.007);
    dots(g, U, a * 0.012, wh(0.7), 3);
    for (let i = 0; i < 9; i++) {                      // lashes: fine gold strokes, a dot at each tip
      const k = i / 8, q = L.upper(0.25 + i * 0.075), an = -PI / 2 + o * (0.15 + 0.85 * look.curl * k * k), len = a * (0.08 + 0.26 * Math.pow(k, 1.2)) * look.lashes * (0.35 + 0.65 * up), e = [q[0] + Math.cos(an) * len, q[1] + Math.sin(an) * len];
      lines(g, [[q, e]], gold(0.75), a * 0.007); dots(g, [e], a * 0.013, col(RANG[i % 4], 62, 0.9));
    }
    g.restore();
    return [ix, iy];
  }
  // what is in an iris: the dream as every world shows it (static/dreameye.js) – but a fire is lamp flames, rising
  function irisWorld(g, style, ix, iy, R, mirror, al, o) {
    if (style !== 'fire' && style !== 'embers') { DreamEye.irisWorld(g, style, ix, iy, R, mirror, al, o); return; }
    const T = performance.now() / 1000, heat = o.heat === undefined ? 1 : o.heat, n = style === 'fire' ? 14 : 8;
    g.save(); g.translate(ix, iy);
    g.globalAlpha = al; g.fillStyle = '#160602'; g.fillRect(-R, -R, R * 2, R * 2);
    o.pic(0, 0, R * 2.3, al * 0.3);
    g.globalCompositeOperation = 'lighter'; g.globalAlpha = 1;
    for (let k = 0; k < n; k++) {
      const u = (T / (1.6 + (k % 4) * 0.3) + k * 0.37) % 1, x = Math.sin(k * 2.4 + u) * R * 0.7, y = R * (0.95 - 1.9 * u * (0.5 + 0.5 * heat));
      paisley(g, x, y, R * (0.16 + 0.08 * ((k * 7) % 5) / 4), Math.sin(T * 2 + k) * 0.3, `hsla(${20 + (k % 4) * 8},95%,55%,${al * Math.sin(PI * u) * 0.8})`);
    }
    g.restore();
  }
  // A pupil that is not round. The soft shimmers and the cat's slit are every world's (static/dreameye.js); what
  // today's look draws as a sign is a pattern here: for 'heart' a lotus bud, opening with the beat, for 'star' a small
  // yantra, for 'spiral' rice-flour dots wandering inward along a spiral.
  function pupilShape(g, shape, x, y, pr, R, mirror, o) {
    if (shape !== 'heart' && shape !== 'star' && shape !== 'spiral') { DreamEye.pupilShape(g, shape, x, y, pr, R, mirror, o); return; }
    const al = g.globalAlpha, T = (o.now === undefined ? performance.now() : o.now) / 1000, beat = o.beat || 0, dir = mirror ? -1 : 1, base = rang(o.hue);
    g.save();
    g.beginPath(); g.arc(x, y, pr * 1.08, 0, TAU); g.fillStyle = '#050203'; g.fill();
    g.globalAlpha = al;
    if (shape === 'heart') {
      const b = 0.85 + 0.15 * Math.sin(T * (o.fire ? 7 : 3.2)) + 0.1 * beat, hue = o.fire ? 22 : 335;
      g.beginPath(); for (let k = 0; k < 5; k++) petal(g, x, y + pr * 0.55, pr * 1.2 * b, pr * (0.18 + 0.06 * Math.abs(k - 2)), -PI / 2 + (k - 2) * 0.32 * b); g.fillStyle = col(hue, 55, 0.85); g.fill(); g.strokeStyle = gold(0.9); g.lineWidth = Math.max(0.6, pr * 0.04); g.stroke();
    } else if (shape === 'star') {
      yantra(g, x, y, pr * 0.95, T * 0.3 * dir, al, false, T, beat);
    } else {
      const P = []; for (let k = 0; k <= 36; k++) { const u = k / 36, an = T * 2.4 * dir + u * PI * 6, rr = u * pr * 0.95; P.push([x + Math.cos(an) * rr, y + Math.sin(an) * rr]); }
      lines(g, [P], gold(0.6), pr * 0.03); P.forEach((q, k) => dots(g, [q], pr * (0.03 + 0.06 * k / 36) * (1 + 0.4 * beat), col(base + (k % 3) * 40, 70, 0.9)));
    }
    g.restore(); g.globalAlpha = al;
  }

  // ---------- what lives around the eyes and drifts through the windows ----------
  // One living thing d at age ms, faded in and out by env, drawn at size s, its drifting height y (static/dreamlife.js
  // describes d and o). 'lighter' is set by the caller.
  function life(g, d, age, env, s, y, o) {
    const T = age / 1000, r = rng(((d.born || 0) * 7 + d.x * 13 + (d.spin || 1) * 101) | 0), x = d.x, hue = rang(d.hue), kind = d.kind, spin = d.spin || 1;
    g.globalAlpha = 1;
    if (kind === 'bloom') {                            // a lotus opening
      const grow = ease(age / 2500);
      petals(g, x, y, s * 0.06, s * 0.7 * grow, 8, -PI / 2 + spin * T * 0.05, s * 0.2 * grow, col(RANG[1], 55, 0.4 * env), gold(0.8 * env), s * 0.012);
      petals(g, x, y, s * 0.04, s * 0.45 * grow, 8, -PI / 2 + PI / 8 + spin * T * 0.05, s * 0.14 * grow, col(RANG[0], 60, 0.5 * env), gold(0.8 * env), s * 0.01);
      dots(g, [[x, y]], s * 0.08, gold(0.9 * env));
    } else if (kind === 'mandala') {                   // a small rangoli turning: petals, a ring of dots, a flower in the middle
      const R = s * 0.55;
      petals(g, x, y, R * 0.5, R * 0.5, 12, T * 0.2 * spin, R * 0.14, col(RANG[2], 50, 0.4 * env), gold(0.7 * env), s * 0.01);
      dots(g, ring(x, y, R * 1.08, 24), s * 0.022, wh(0.8 * env), 1);
      flower(g, x, y, R * 0.45, 8, -T * 0.3 * spin, col(RANG[0], 60, 0.7 * env), col(RANG[3], 55, 0.9 * env));
    } else if (kind === 'tree') {                      // a vine growing, paisley leaves along it, a flower at its tip
      const grown = ease(age / 3500), P = [];
      for (let i = 0; i <= 16; i++) { const u = i / 16 * grown; P.push([x + Math.sin(u * 5 + spin) * s * 0.35, d.y + s * 0.6 - u * s * 1.8]); }
      lines(g, [P], gold(0.8 * env), s * 0.025);
      for (let i = 2; i < P.length - 1; i += 2) paisley(g, P[i][0] + (i % 4 ? 1 : -1) * s * 0.16, P[i][1], s * 0.3 * grown, (i % 4 ? 1 : -1) * 0.9 + Math.sin(T + i) * 0.1, col(RANG[4], 45, 0.5 * env), gold(0.7 * env), s * 0.008);
      const e = P[P.length - 1]; flower(g, e[0], e[1], s * 0.25 * grown, 8, T * 0.4, col(RANG[1], 60, 0.8 * env), col(RANG[0], 60, env));
    } else if (kind === 'moth') {                      // a paisley swimming along a looping path, a trail of dots behind it
      const k = T * 0.6, px = x + Math.sin(k * 1.3) * s * 1.1, py = y + Math.sin(k * 2.1) * s * 0.5, ang = Math.atan2(Math.cos(k * 2.1) * 2.1 * 0.5, Math.cos(k * 1.3) * 1.3 * 1.1) + PI / 2;
      paisley(g, px, py, s * 0.55, ang, col(hue, 55, 0.55 * env), gold(0.85 * env), s * 0.014);
      for (let q = 1; q < 6; q++) { const kk = k - q * 0.08; dots(g, [[x + Math.sin(kk * 1.3) * s * 1.1, y + Math.sin(kk * 2.1) * s * 0.5]], s * 0.03 * (1 - q / 7), wh(0.7 * env * (1 - q / 6))); }
    } else if (kind === 'bubbles') {                   // small marigolds rising and turning
      for (let j = 0; j < 7; j++) {
        const ph = (T + j * 0.7) % 4.5, bx = x + Math.sin(ph * 2 + j) * s * 0.35 + (j - 3) * s * 0.12, by = d.y + s * 0.6 - ph * s * 0.5, al = env * Math.min(1, ph * 2, (4.5 - ph) * 1.5);
        flower(g, bx, by, s * (0.08 + 0.04 * (j % 3)), 7, ph + j, col(RANG[j % 2 ? 0 : 3], 58, 0.8 * al), col(RANG[1], 50, al));
      }
    } else if (kind === 'aurora') {                    // a garland of marigolds and leaves, swinging
      const P = [];
      for (let i = 0; i <= 14; i++) { const u = i / 14; P.push([x + (u - 0.5) * s * 4, y + Math.sin(u * PI) * s * 0.5 + Math.sin(T * 0.9 + u * 2) * s * 0.12]); }
      lines(g, [P], gold(0.6 * env), s * 0.012);
      P.forEach((q, i) => { if (i % 2) paisley(g, q[0], q[1] + s * 0.12, s * 0.2, PI + Math.sin(T + i) * 0.2, col(RANG[4], 45, 0.6 * env)); else flower(g, q[0], q[1], s * 0.14, 9, T * 0.3 + i, col(RANG[i % 4 ? 0 : 3], 58, 0.85 * env), col(RANG[3], 50, env)); });
    } else if (kind === 'orbit') {                     // rice-flour dots circling one eye, each with a short trail
      const [ex, ey, ea] = o.anchor || [x, y, s * 0.6];
      for (let j = 0; j < 3; j++) for (let q = 0; q < 5; q++) {
        const an = (age - q * 70) / (900 + j * 400) * (j % 2 ? -1 : 1) + j * 2.1;
        dots(g, [[ex + Math.cos(an) * ea * (1.15 + j * 0.12), ey + Math.sin(an) * ea * (0.75 + j * 0.08)]], ea * 0.05 * (1 - q * 0.15), q ? wh(env * 0.4 * (1 - q / 5)) : col(RANG[j], 65, 0.9 * env));
      }
    } else if (kind === 'tear') {                      // a drop of gold falls, and lands as a small ring of dots
      const p = age / d.life, fall = Math.min(1, p / 0.55), ty = d.y + fall * fall * s * 9;
      if (p < 0.6) {
        paisley(g, x, ty, s * 0.7, 0, gold(0.8), wh(0.8), s * 0.03);
        lines(g, [[[x, ty - s * 0.4], [x, ty - s * (0.4 + 1.4 * fall)]]], gold(0.4), s * 0.03);
      } else {
        const q = (p - 0.6) / 0.4;
        dots(g, ring(x, d.y + s * 9 + q * s * 2, s * (0.5 + 2.5 * q), 12), s * 0.12 * (1 - q * 0.5), col(hue, 65, (1 - q) * 0.9), 1);
      }
    } else if (kind === 'stars') {                     // where today's look bursts into stars: small flowers opening and closing
      const q = age / d.life;
      for (const [an, rr, ph] of d.puffs) {
        const r2 = d.size * rr * (0.7 + 0.5 * q), tw = Math.pow(0.5 + 0.5 * Math.sin(age / 90 + ph * 40), 2), sz = d.size * 0.13 * (d.big || 1) * (1 - q) * (0.6 + ph);
        flower(g, x + Math.cos(an) * r2, d.y + Math.sin(an) * r2 * 0.7, sz * (0.7 + 0.5 * tw), 6, age / 500 + ph * 9, col(RANG[Math.floor(ph * 9) % 4], 62, (1 - q) * (0.4 + 0.6 * tw)), wh((1 - q) * 0.9));
      }
    } else if (kind === 'ember') {                     // a lamp's flame rising, swaying
      const q = age / d.life;
      paisley(g, x + Math.sin(age / 300 + spin * 9) * d.size * 6, d.y - q * o.H * 0.75, d.size * 2.4, Math.sin(age / 400) * 0.3, `hsla(${(d.hue || 20) + 8},95%,58%,${0.85 * (1 - q)})`);
    } else if (kind === 'fireheart') {                 // where today's look lets a heart rise: a small warm lotus bud
      const q = age / d.life, bx = x + Math.sin(age / 500 + spin * 7) * d.size, by = d.y - q * o.H * 0.7, sz = d.size * 1.5;
      g.beginPath(); for (let k = 0; k < 5; k++) petal(g, bx, by + sz * 0.4, sz, sz * (0.16 + 0.05 * Math.abs(k - 2)), -PI / 2 + (k - 2) * 0.3); g.fillStyle = `hsla(${(d.hue || 10) + 5},90%,55%,${0.85 * (1 - q)})`; g.fill(); g.strokeStyle = gold(0.9 * (1 - q)); g.lineWidth = Math.max(0.6, sz * 0.04); g.stroke();
    } else if (kind === 'sparks') {                    // petals flying out from where a fire flared up
      const q = age / d.life, out = 1 - (1 - q) * (1 - q);
      g.beginPath();
      for (const [an, sp, ph] of d.puffs) { const far = d.size * sp * out, a2 = (d.dir || 0) + an; petal(g, x + Math.cos(a2) * far, d.y + Math.sin(a2) * far + d.size * 0.3 * q * q, d.size * 0.22 * (0.6 + ph) * (1.2 - q), d.size * 0.07 * (0.6 + ph), a2 + age / 300); }
      g.fillStyle = `hsla(${(d.hue || 20) + 10},95%,60%,${(1 - q) * 0.85})`; g.fill();
    } else if (kind === 'zzz') {                       // asleep: rings of rice-flour dots rise, each larger than the last
      const q = age / d.life;
      for (let j = 0; j < 3; j++) { const qj = q - j * 0.14; if (qj > 0) dots(g, ring(x + Math.sin(age / 500 + j * 2) * d.size * 0.6 + qj * d.size * 1.5, d.y - qj * d.size * 5, d.size * (0.25 + 0.5 * qj), 10), Math.max(0.8, d.size * 0.06), wh(0.9 * (1 - q)), 1); }
    } else {                                           // 'cloud', and whatever else: a drift of small flowers and dots
      const puffs = d.puffs && d.puffs.length ? d.puffs : Array.from({ length: 7 }, () => [r() - 0.5, r() - 0.5, 0.4 + 0.4 * r()]);
      puffs.forEach(([px, py, pr], k) => { const fx = x + px * s * 1.4 + Math.sin(T * 0.4 + k) * s * 0.05, fy = y + py * s * 0.9; if (k % 3) flower(g, fx, fy, s * 0.22 * pr, 7, T * 0.2 + k, col(RANG[k % 4], 58, 0.5 * env), col(RANG[(k + 1) % 4], 55, 0.7 * env)); else dots(g, ring(fx, fy, s * 0.16 * pr, 8), s * 0.025, wh(0.6 * env), 1); });
    }
    g.globalAlpha = 1;
  }

  // ---------- the faces of light ----------
  // Three patterns that may sit around these eyes. v is the face rule's word: the sign on the forehead comes with the
  // hints, and fainter the jaw (the outline); what lies over the head, the nose and the mouth only in the rare moment,
  // clearly then. The brow is the eye's own. Drawn twice by the page: without `ink` into the mask the dream shines
  // through (so: without colours), with it as the world's own colour over that.
  const FACES = ['lotus', 'kolam', 'paisley'];
  const HINT = 1.2, RARE = 1.25;
  function face(c, mode, t, geo, v, ink, inkAl = 1) {
    const mono = ink === undefined, K = mono ? 0.5 : Math.min(1, inkAl * 4.5);
    const mark = DreamVis.of(v, 'mark') * HINT * K, hair = DreamVis.of(v, 'hair') * RARE * K, outline = DreamVis.of(v, 'outline') * RARE * K, mouth = DreamVis.of(v, 'mouth') * RARE * K, nose = DreamVis.of(v, 'nose') * RARE * K;
    if (mark + hair + outline + mouth + nose <= 0.004) return;
    const T = t / 1000, F = faceFrame(geo.cx, geo.ey, geo.half), a = F.u, S = skeleton(geo.cx, geo.ey, geo.half, t);
    const strands = S.filter(k => k.name === 'strand').map(k => k.pts), jaws = S.filter(k => k.name === 'jaw').map(k => k.pts), lip = n => S.find(k => k.name === n).pts;
    const pr = (s, e) => smooth(seg(v.fullForm, s, e)), pH = (s, e) => smooth(seg(v.hintForm, s, e));
    const po = (s, e) => smooth(seg(Math.max(v.fullForm, v.hintForm), s, e));   // the outline is drawn in with the hints already
    const ST = (h, l, al) => (mono ? wh(al) : col(h, l, al)), G = al => (mono ? wh(al) : gold(al));
    const [hA, hB] = mode === 'lotus' ? [RANG[1], RANG[0]] : mode === 'kolam' ? [RANG[2], RANG[0]] : [RANG[3], RANG[4]];
    c.save(); c.globalAlpha = 1;
    const la = mark * pH(0.2, 1), m0 = F(0, -2.6);    // the sign on the forehead
    if (la > 0.004) {
      if (mode === 'lotus') petals(c, m0[0], m0[1] + a * 0.3, a * 0.05, a * 0.8, 5, -PI / 2 - 0.9, a * 0.17, ST(hA, 55, 0.7 * la), G(0.9 * la), a * 0.03);
      else if (mode === 'kolam') {                     // a small kolam: a diamond of dots, a line looping round them
        const q = a * 0.28, D = []; for (let i = -2; i <= 2; i++) for (let j = -2; j <= 2; j++) if (Math.abs(i) + Math.abs(j) <= 2) D.push([m0[0] + i * q, m0[1] + j * q]);
        dots(c, D, a * 0.06, G(la));
        const loop = []; for (let k = 0; k <= 48; k++) { const an = k / 48 * TAU, rr = q * (1.6 + 0.55 * Math.cos(an * 4 + T * 0.5)); loop.push([m0[0] + Math.cos(an) * rr, m0[1] + Math.sin(an) * rr]); }
        lines(c, [loop], ST(hA, 62, 0.9 * la), a * 0.035);
      } else { paisley(c, m0[0] - a * 0.3, m0[1], a * 0.9, 0.5, ST(hA, 55, 0.7 * la), G(0.9 * la), a * 0.03); paisley(c, m0[0] + a * 0.3, m0[1], a * 0.9, -0.5 + PI, ST(hB, 50, 0.7 * la), G(0.9 * la), a * 0.03); }
    }
    const ha = hair * pr(0, 0.9);                      // what lies over the head and falls beside it
    if (ha > 0.004) {
      strands.forEach((P0, k) => {
        const i = k % 5, m = pr(0.1 + i * 0.06, 0.6 + i * 0.06), n = Math.max(2, Math.ceil(P0.length * m)), P = P0.slice(0, n);
        if (mode === 'kolam') dots(c, P, a * 0.05, i % 2 ? G(0.9 * ha) : ST(hA, 66, 0.9 * ha), 2);
        else if (mode === 'paisley') { lines(c, [P], G(0.5 * ha), a * 0.02); for (let j = 4; j < n; j += 7) paisley(c, P[j][0], P[j][1], a * 0.45, (k < 5 ? -1 : 1) * 0.6, ST(j % 2 ? hA : hB, 52, 0.6 * ha), G(0.8 * ha), a * 0.02); }
        else { lines(c, [P], G(0.8 * ha), a * 0.025); dots(c, P, a * 0.04, ST(hA, 62, 0.9 * ha), 6); }
      });
      if (mode === 'lotus') { const top = F(0, -3.6); petals(c, top[0], top[1] + a * 2.2, a * 2.4, a * 0.9, 24, PI, a * 0.18, ST(hA, 52, 0.4 * ha), G(0.7 * ha), a * 0.02); }   // an arch of petals over the head
      else if (mode === 'kolam') { const top = F(0, -4.0); dots(c, ring(top[0], top[1] + a * 1.5, a * 1.8, 18, -PI * 0.95, -PI * 0.05), a * 0.07, G(ha), 1); }
      else { const top = F(0, -4.0); for (let k = -2; k <= 2; k++) flower(c, top[0] + k * a * 0.75, top[1] + Math.abs(k) * a * 0.3, a * 0.32, 8, T * 0.2 + k, ST(k % 2 ? hA : hB, 58, 0.8 * ha), G(ha)); }
    }
    const oa = outline * po(0.2, 1);                   // the jaw: a thin gold line, rice-flour dots along it
    if (oa > 0.004) jaws.forEach(P0 => {
      const n = Math.max(2, Math.ceil(P0.length * po(0.2, 0.8))), P = P0.slice(0, n);
      lines(c, [P], G(0.7 * oa), a * 0.025); dots(c, P, a * 0.055, ST(hB, 66, oa), 3);
    });
    const na = nose * pr(0.3, 1);                      // the nose: two fine gold lines, its base, a dot on its tip
    if (na > 0.004) {
      lines(c, S.filter(k => k.name === 'nose side').map(k => k.pts).concat([lip('nose base')]), G(na), a * 0.04);
      dots(c, lip('nose tip'), a * 0.1, ST(hA, 60, na));
    }
    const ma = mouth * pr(0.4, 1);                     // the mouth: closed, a soft petal-coloured shape, a gold line through it
    if (ma > 0.004) {
      const up = lip('upper lip'), lw = lip('lower lip');
      c.beginPath(); c.moveTo(up[0][0], up[0][1]); for (const q of up) c.lineTo(q[0], q[1]); for (let i = lw.length - 1; i >= 0; i--) c.lineTo(lw[i][0], lw[i][1]); c.closePath();
      c.fillStyle = ST(hA, 52, 0.55 * ma); c.fill();
      lines(c, [lip('lips')], G(ma), a * 0.03);
    }
    c.restore(); c.globalAlpha = 1;
  }

  // ---------- the large motifs of a dream window (world-classic.js describes m and o) ----------
  // --- the third eye: in the middle of a yantra. In trance it opens in every window
  function third(c, m, t, dt, o) {
    const [cx, cy] = o.mid, R = Math.min(o.W, o.H) * 0.36 * (1 + 0.02 * o.pulse), T = t / 1000;
    night(c, cx, cy, R * 1.9, 0.6);
    yantra(c, cx, cy, R, T * 0.05, 0.9, false, T, o.pulse);
    c.fillStyle = 'rgba(10,4,6,.94)'; c.beginPath(); c.arc(cx, cy, R * 0.4, 0, TAU); c.fill();
    lines(c, [ring(cx, cy, R * 0.4, 48)], gold(0.85), R * 0.012);
    c.globalAlpha = 1;
    m.mirror = false;
    o.eye(c, m, dt, cx, cy + R * 0.02, R * 0.34, DreamEye.LOOKS.nymph);
  }
  // --- a mandala: the dream folded in a circle, rings of petals and dots around it, breathing with the music
  function mandala(c, m, t, dt, o) {
    const [cx, cy] = o.mid, R = Math.min(o.W, o.H) * 0.28 * (1 + 0.03 * o.pulse), T = t / 1000, ph = (m.seed % 628) / 100;
    night(c, cx, cy, R * 2, 0.55);
    c.save();
    petals(c, cx, cy, R * 1.25, R * 0.42, 24, T * 0.03, R * 0.07, col(RANG[0], 52, 0.35), gold(0.7), R * 0.01);
    petals(c, cx, cy, R * 1.02, R * 0.3, 16, -T * 0.04 + PI / 16, R * 0.08, col(RANG[1], 48, 0.4), gold(0.7), R * 0.01);
    dots(c, ring(cx, cy, R * 1.72, 48), R * 0.018, wh(0.75), 1);
    c.save(); c.beginPath(); c.arc(cx, cy, R, 0, TAU); c.clip(); c.fillStyle = '#000'; c.fill();
    o.softPiece(c, t, (sc, n) => kaleido(sc, o.pic, n, t, ph, o.tier ? 12 : 8), cx, cy, R * 1.45, 1);
    c.restore();
    lines(c, [ring(cx, cy, R, 64)], gold(0.9), R * 0.016); dots(c, ring(cx, cy, R * 0.94, 32), R * 0.014, wh(0.7), 1);
    c.restore(); c.globalAlpha = 1;
  }
  // --- impossible shapes (DreamLife.impossible): every face the dream in a powder colour, edges of gold, a dot at
  // every corner; on the stairs a small lamp walks – always upwards, never arriving
  function shape(c, m, t, dt, o) {
    const sh = DreamLife.impossible(m.kind), [cx, cy] = o.mid, S = Math.min(o.W, o.H) * 0.485 * (1 + 0.025 * o.pulse), T = t / 1000;
    const path = f => { c.beginPath(); for (const [x, y] of f.pts) c.lineTo(x * S, y * S); c.closePath(); };
    const TONE = [[30, 62], [330, 46], [175, 32]];
    night(c, cx, cy, S * 1.15, 0.6);
    c.save(); c.translate(cx, cy); c.rotate((m.seed & 1 ? 1 : -1) * T * TAU / 150 + m.seed % 7);
    sh.faces.forEach((f, i) => {
      c.save(); path(f); c.clip();
      const n = S * 3.1, u = 0.5 + 0.14 * Math.sin(i * 2.1 + t / 9000), v = 0.5 + 0.14 * Math.cos(i * 1.3 + t / 11000), k = f.shade < 0.2 ? 0 : f.shade < 0.5 ? 1 : 2;
      c.globalAlpha = f.fade ? 0.4 : f.glass ? 0.2 : 0.85; c.drawImage(o.pic, -u * n, -v * n, n, n);
      c.globalAlpha = (f.glass ? 0.2 : 0.45) * (f.fade ? 0.6 : 1); c.fillStyle = `hsl(${TONE[k][0]},85%,${TONE[k][1]}%)`; c.fillRect(-S * 1.1, -S * 1.1, S * 2.2, S * 2.2);
      c.restore();
    });
    c.globalAlpha = 1;
    const strong = [], faint = [], corners = [], seen = new Set();
    for (const f of sh.faces) {
      (f.fade || f.glass || f.wall ? faint : strong).push(f.pts.map(([x, y]) => [x * S, y * S]));
      if (!f.wall && !f.fade && o.tier > 0) for (const [x, y] of f.pts) { const key = Math.round(x * 40) + ':' + Math.round(y * 40); if (!seen.has(key)) { seen.add(key); corners.push([x * S, y * S]); } }
    }
    lines(c, faint, gold(0.35), S * 0.004, true); lines(c, strong, gold(0.9), S * 0.007, true);
    dots(c, corners, S * 0.012, wh(0.85));
    if (sh.path) {
      const n = sh.path.length, uu = (t / 620) % n, k = uu | 0, fr = uu - k, e = fr < 0.5 ? 2 * fr * fr : 1 - (-2 * fr + 2) ** 2 / 2, [ax, ay] = sh.path[k], [bx, by] = sh.path[(k + 1) % n];
      paisley(c, lerp(ax, bx, e) * S, (lerp(ay, by, e) - 0.07 - 0.06 * Math.sin(fr * PI)) * S, S * 0.08, 0, 'hsla(32,95%,60%,.95)', gold(0.9), S * 0.004);
    }
    c.restore(); c.globalAlpha = 1;
  }

  // ---------- the night behind Dreamy Eyes: where the dream shows (white into bk) ----------
  function backMask(bk, mode, t, w, h, al, o) {
    const m = Math.min(w, h), T = t / 1000;
    bk.save(); bk.globalAlpha = 1;
    if (mode === 'clouds') {                           // lotus flowers drifting by, slowly turning
      for (let k = 0; k < 10; k++) {
        const x = (((hash(7, k) + T * 0.006 * (0.5 + hash(9, k))) % 1.2) - 0.1) * w, y = hash(8, k) * h + Math.sin(T * 0.3 + k) * m * 0.03, s = m * (0.08 + 0.12 * hash(5, k));
        petals(bk, x, y, s * 0.1, s, 8, T * 0.05 * (k % 2 ? 1 : -1) + k, s * 0.28, wh(al * (0.3 + 0.4 * hash(6, k))));
      }
    } else if (mode === 'fractal') {                   // a great rangoli: rings of petals turning against each other
      const cx = w / 2, cy = h / 2, R = Math.hypot(w, h) * 0.55;
      for (let i = 0; i < 7; i++) { const r0 = R * (0.08 + 0.13 * i), n = 8 + i * 4; petals(bk, cx, cy, r0, R * 0.11, n, T * 0.03 * (i % 2 ? 1 : -1) + i, R * 0.11 * PI / n * 2.2, wh(al * (0.25 + 0.06 * (i % 3)))); }
      dots(bk, ring(cx, cy, R * 0.05, 1), R * 0.03, wh(al * 0.6));
    } else {                                           // a kolam: a grid of rice-flour dots, a line looping between them
      const q = m * 0.09, cols = Math.ceil(w / q) + 1, rows = Math.ceil(h / q) + 1, D = [];
      for (let r = 0; r < rows; r++) for (let k = 0; k < cols; k++) if ((r + k) % 2 === 0) D.push([k * q, r * q]);
      dots(bk, D, q * 0.09, wh(al * 0.7));
      bk.strokeStyle = wh(al * 0.4); bk.lineWidth = q * 0.06; bk.beginPath();
      for (let r = 1; r < rows; r += 2) for (let k = 1; k < cols; k += 2) { const ph = Math.sin(T * 0.4 + (r + k) * 0.7); bk.moveTo(k * q + q * (0.55 + 0.1 * ph), r * q); bk.arc(k * q, r * q, q * (0.55 + 0.1 * ph), 0, TAU); }
      bk.stroke();
    }
    bk.restore();
  }

  // ---------- the sky of a dream window: rings of petals and flowers around the middle ----------
  function skyClouds(cg, t, o) {
    const { w, h } = o, T = t / 1000 + o.drift * 40, m = Math.min(w, h), cx = w / 2, cy = h / 2, R = m * 0.3;
    petals(cg, cx, cy, R * 0.5 * (1 + 0.1 * o.swell), R * 0.6, 12, T * 0.02 + o.index, R * 0.18, wh(0.35 + 0.2 * o.swell));
    for (let k = 0; k < (o.tier > 0 ? 16 : 9); k++) {
      const an = k * 2.4 + T * 0.02 + o.index, rad = R * (0.6 + 1.2 * noise2(k, 5)) * (1 + 0.12 * o.swell);
      flower(cg, cx + Math.cos(an) * rad * w / m, cy + Math.sin(an) * rad * h / m, R * (0.22 + 0.3 * noise2(k, 8)), 8, T * 0.1 + k, wh(0.5 + 0.2 * o.swell), wh(0.8));
    }
    cg.globalAlpha = 1; cg.globalCompositeOperation = 'source-in';
    o.dream(cg, 0, 0, w, h, 1.2 + 0.1 * Math.sin(T / 19 + o.index), 0.5 + 0.2 * Math.sin(T / 26 + o.index * 1.7), 0.5 + 0.2 * Math.cos(T / 33 + o.index * 2.3));
  }

  // ---------- what fills the night: petals drifting down ----------
  function air(g, t, o) {
    const T = t / 1000, n = [14, 26, 40][o.tier] || 26, m = Math.min(o.W, o.H);
    g.save(); g.globalCompositeOperation = 'lighter';
    for (let i = 0; i < n; i++) {
      const z = 0.3 + 0.7 * hash(41, i), x0 = hash(42, i), y0 = hash(43, i), x = (((x0 + Math.sin(T * 0.3 + i) * 0.01) % 1) + 1) % 1, y = (((y0 + T * 0.005 * z) % 1) + 1) % 1;
      g.beginPath(); petal(g, x * o.W, y * o.H, m * 0.016 * z + 3, m * 0.005 * z + 1, T * (0.4 + z) + i); g.fillStyle = col(RANG[i % 4], 62, 0.12 + 0.25 * z); g.fill();
    }
    g.restore();
  }

  // ---------- fire: a row of lamps, their flames rising, sparks over them ----------
  function flames(g, t, k, side, o) {
    const { W, H } = o, T = t / 1000, n = (W > H ? 12 : 8) * (o.perf > 30 ? 1 : 0.7) | 0, bw = W / n, K = Math.min(1, k), m = Math.min(W, H);
    g.save(); g.globalCompositeOperation = 'lighter';
    for (let i = 0; i < n; i++) {
      const u = (i + 0.5) / n, near = (u - side) / 0.3, hh = H * 0.45 * k * (0.5 + 0.5 * hash(51, i)) * (0.7 + 0.6 * Math.exp(-near * near)) * (0.85 + 0.15 * Math.sin(T * 3 + i * 2)), x = u * W, y0 = H - bw * 0.18;
      g.beginPath(); g.ellipse(x, H, bw * 0.32, bw * 0.16, 0, PI, TAU); g.fillStyle = `hsla(28,80%,45%,${0.5 * K})`; g.fill();   // the lamp
      for (let j = 0; j < 3; j++) { const s = hh * (1 - j * 0.28); paisley(g, x + Math.sin(T * 5 + i + j) * bw * 0.04, y0 - s * 0.5, s, Math.sin(T * 3 + i * 1.7 + j) * 0.12, `hsla(${12 + j * 16},95%,${50 + j * 8}%,${0.35 * K})`); }
    }
    for (let i = 0; i < n * 2; i++) {
      const q = (T / (1.2 + hash(53, i)) + hash(54, i)) % 1;
      dots(g, [[(hash(55, i) + (hash(56, i) - 0.5) * 0.1 * q) * W, H - q * H * 0.6 * k]], m * 0.006, `hsla(45,95%,70%,${(1 - q) * 0.8 * K})`);
    }
    g.restore();
  }

  // ---------- the trance (world-classic.js describes p and o) ----------
  function tranceBack(g, t, p, o) {                    // the room darkens; rings of petals flow into the eye; a yantra turns around it
    const { W, H } = o, T = t / 1000, R = Math.hypot(W, H) * 0.55, few = o.perf <= 45;
    g.fillStyle = `rgba(8,3,5,${0.6 * p.dim})`; g.fillRect(0, 0, W, H);
    g.save(); g.globalCompositeOperation = 'lighter';
    if (p.tun > 0.01) for (let j = 0, n = few ? 6 : 10; j < n; j++) {
      const s = (T / 2 + j / n) % 1, r = R * (1 - s) ** 1.5 + p.A * 0.6, al = 0.5 * p.tun * Math.sin(s * PI), np = 16 + (j % 3) * 4;
      petals(g, p.ex, p.ey, r, r * 0.16, np, s * 1.5 + j, r * 0.16 * PI / np * 1.6, col(RANG[j % 4], 50, al * 0.5), gold(al), p.A * 0.015 * (1 - s) + 0.6);
    }
    if (p.mand > 0.01) for (let i = 0; i < (few ? 2 : 3); i++) {
      const r = p.A * (1.3 + 0.75 * i) * (0.6 + 0.4 * p.mand), rot = T / (5 + i * 1.3) * (i % 2 ? -1 : 1);
      lines(g, [tri(p.ex, p.ey, r, rot), tri(p.ex, p.ey, r, rot + PI)], col(RANG[i], 62, 0.7 * p.mand), p.A * 0.02, true);
      dots(g, ring(p.ex, p.ey, r * 1.08, 24 + i * 8), p.A * 0.025, gold(0.8 * p.mand), 1);
    }
    if (p.pull > 0.01) { g.beginPath(); for (let k = 0; k < 40; k++) { const s = (T / 1.3 + k / 40 * 3.7) % 1, r = R * (1 - s), an = k * 2.399 + s * 5 + T / 1.5; petal(g, p.ex + Math.cos(an) * r, p.ey + Math.sin(an) * r * 0.92, p.A * 0.12 * (0.5 + s), p.A * 0.04 * (0.5 + s), an + PI); } g.fillStyle = col(RANG[0], 60, 0.5 * p.pull); g.fill(); }
    g.restore();
  }
  function tranceEye(g, t, p, o) {                     // the third eye: an upright petal, the dream turning in it, rays of gold
    const { ex, ey, A } = p, B = A * 0.5 * p.eo, { W, H } = o, T = t / 1000;
    g.save(); g.globalAlpha = 1;
    if (p.dot > 0.01) { dots(g, [[ex, ey]], A * 0.1, col(RANG[3], 58, p.dot)); dots(g, ring(ex, ey, A * 0.28, 12), A * 0.03, gold(p.dot), 1); }
    if (p.eo > 0.01) {
      const almond = () => { g.beginPath(); g.moveTo(ex, ey - A); g.quadraticCurveTo(ex + B * 2, ey, ex, ey + A); g.quadraticCurveTo(ex - B * 2, ey, ex, ey - A); };
      almond(); g.fillStyle = 'rgba(10,4,6,.95)'; g.fill();
      g.save(); almond(); g.clip();
      const ir = A * 0.4;
      g.save(); g.beginPath(); g.arc(ex, ey, ir, 0, TAU); g.clip(); g.translate(ex, ey); g.rotate(T / 6); g.translate(-ex, -ey);
      if (o.dream) DreamBrush.cover(g, o.dream, ex - ir, ey - ir, ir * 2, ir * 2); else { g.fillStyle = col(RANG[2], 35, 1); g.fill(); }
      g.restore();
      lines(g, [ring(ex, ey, ir, 48)], gold(0.8), A * 0.012);
      g.beginPath(); g.arc(ex, ey, ir * (0.38 + 0.5 * p.pull), 0, TAU); g.fillStyle = '#050203'; g.fill();
      dots(g, [[ex - ir * 0.3, ey - ir * 0.34]], ir * 0.1, wh(0.85));
      g.restore();
      almond(); g.strokeStyle = gold(0.9 * p.eo); g.lineWidth = A * 0.016; g.stroke();
      const rays = [];                                 // rays of gold off its sides, a dot on each
      for (const s of [-1, 1]) for (let j = 1; j < 8; j++) { const u = j / 8, yy = lerp(ey - A, ey + A, u), xx = ex + s * B * 2 * 2 * u * (1 - u), len = A * 0.22 * p.eo * Math.sin(PI * u); rays.push([[xx, yy], [xx + s * len, yy]]); }
      lines(g, rays, gold(0.7 * p.eo), A * 0.01); dots(g, rays.map(R2 => R2[1]), A * 0.025, col(RANG[0], 62, 0.9 * p.eo));
    }
    if (p.view > 0.01 && o.dream) {                    // through the wide pupil: the dream, large and clear, in a ring of petals
      const R = Math.min(W, H) * 0.46 * p.view;
      g.globalAlpha = Math.min(1, p.view * 1.2); g.save(); g.beginPath(); g.arc(ex, ey, R * 0.96, 0, TAU); g.clip(); DreamBrush.cover(g, o.dream, ex - R, ey - R, R * 2, R * 2); g.restore(); g.globalAlpha = 1;
      lines(g, [ring(ex, ey, R * 0.96, 64)], gold(0.8 * p.view), R * 0.01);
      petals(g, ex, ey, R * 0.97, R * 0.12, 24, T * 0.05, R * 0.04, col(RANG[1], 50, 0.4 * p.view), gold(0.7 * p.view), R * 0.005);
    }
    g.restore();
  }

  // ---------- "you in the dream", and a painted face coming through the pupils: what is drawn around the picture ----------
  const you = {
    FRAMES: ['lotus', 'garland', 'kolam'],
    behind: {
      lotus(c, n, t, hue, al) {                        // a great lotus opening behind the head
        const T = t / 1000;
        petals(c, n / 2, n / 2, n * 0.12, n * 0.36, 12, T * 0.02, n * 0.08, col(RANG[1], 52, 0.55 * al), gold(0.8 * al), n * 0.004);
        petals(c, n / 2, n / 2, n * 0.1, n * 0.3, 12, T * 0.02 + PI / 12, n * 0.07, col(RANG[0], 58, 0.55 * al), gold(0.8 * al), n * 0.004);
        c.globalAlpha = 1;
      },
    },
    front: {
      garland(c, n, t, hue, al) {                      // a garland of marigolds around them
        const T = t / 1000;
        for (let k = 0; k < 22; k++) { const an = k / 22 * TAU + T * 0.03, rr = n * 0.41; flower(c, n / 2 + Math.cos(an) * rr, n / 2 + Math.sin(an) * rr, n * 0.035, 9, an + T * 0.2, col(RANG[k % 2 ? 0 : 3], 58, 0.9 * al), col(RANG[1], 50, al)); }
        c.globalAlpha = 1;
      },
      kolam(c, n, t, hue, al) {                        // a ring of rice-flour dots, a line looping round them
        const T = t / 1000, rr = n * 0.42, loop = [];
        dots(c, ring(n / 2, n / 2, rr, 32), n * 0.008, wh(0.9 * al), 1);
        for (let k = 0; k <= 160; k++) { const an = k / 160 * TAU, r2 = rr + n * 0.028 * Math.sin(an * 32 + T); loop.push([n / 2 + Math.cos(an) * r2, n / 2 + Math.sin(an) * r2]); }
        lines(c, [loop], gold(0.85 * al), n * 0.005);
        c.globalAlpha = 1;
      },
    },
    tints: (hue, t) => ({ glow: 'hsl(30,95%,60%)', halo: 'hsl(44,90%,72%)', rim: `hsl(${330 + 20 * Math.sin(t / 2300)},85%,65%)` }),
    spark(c, x, y, r, hue, tw, al, k) { flower(c, x, y, r * 1.5, 6, k * 0.7, col(RANG[k % 4], 60, 0.85 * tw * al), wh(0.9 * tw * al)); },
    cloud(c, cx, cy, size, t, al) {                    // the lotus a picture comes in: petals of light around a round middle
      const T = t / 1000;
      c.globalCompositeOperation = 'lighter'; c.globalAlpha = 1;
      c.beginPath(); c.arc(cx, cy, size * 0.36, 0, TAU); c.fillStyle = wh(al * 0.9); c.fill();
      petals(c, cx, cy, size * 0.28, size * 0.22 * (1 + 0.04 * Math.sin(T)), 12, T * 0.04, size * 0.07, wh(al * 0.6));
      dots(c, ring(cx, cy, size * 0.54, 24), size * 0.012, wh(al * 0.5), 1);
      c.globalCompositeOperation = 'source-over'; c.globalAlpha = 1;
    },
    rings(g, pupils, r, t, hue, p, mist) {             // a ring of small petals at the edge of each window the picture comes through
      const T = t / 1000, al = (1 - p) * (1 - 0.6 * mist);
      g.save();
      for (const [px, py] of pupils) { petals(g, px, py, r, r * 0.22, 16, T * 0.3, r * 0.05, col(RANG[0], 60, 0.5 * al), gold(0.8 * al), (1 + 2 * (1 - p)) * (1 - 0.5 * mist)); }
      g.restore();
    },
  };

  DreamStyle.register('yantra', {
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
