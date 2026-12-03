/* Dream – the style world "fractal" (#234): self-similar forms that seem to zoom on for ever. Julia and Mandelbrot
   edges, fern and tree branchings, spirals made of spirals; the iris is a Julia set that slowly changes its form;
   motifs grow recursively and pass away into the depth; the colours come from the dream.

   Nothing is computed per pixel while a frame is drawn: the sets are made once, small, into pictures of their own –
   the Julia set at JFRAMES steps of its slow change (each made the first time it is needed, at most one per frame),
   the Mandelbrot set, a Barnsley fern – and then only laid on, tinted, turned and scaled; a zoom is the same picture
   laid on at sizes growing by one factor, each copy coming out of the depth small and fading as it grows (it looks
   endless because it is self-similar). Trees are a few hundred line segments, grown recursively; a spiral of
   spirals is a picture made once per light and turned as a whole.

   The eye: a fine lid with lashes that branch twice, a ring of small spirals round the iris, the Julia set's edges
   glowing over the dream in it; the brow is a row of spirals growing from small to large. What today's look shows as
   signs has its own form here: the Mandelbrot set's warm heart-shaped body (a cardioid) instead of a heart, Cantor
   dust glittering instead of stars, spirals sinking into the depth instead of letters. Of a face there is what the
   face rule lets through (static/dreamvis.js) – the nose, in the rare moment, as a line down its ridge with a small
   spiral on its tip. On a weak device (the tier the pages hand the air) the zooms have fewer copies, the trees fewer
   levels, lines no faint wide pass. Registers itself with the style layer (static/dreamstyle.js). */
(function (root) {
  'use strict';
  const { DreamBrush, DreamVis, DreamLife, DreamEye, DreamStyle } = root;
  const { TAU, clamp, lerp, smooth, rng, hash, curve, sprite, softLight, stamp, lids, faceFrame, skeleton, canvas, kaleido, night } = DreamBrush;
  const PI = Math.PI, ease = x => 1 - Math.pow(1 - clamp(x), 3), seg = (x, a, b) => clamp((x - a) / (b - a));

  // ---------- the sets, made once ----------
  // An escape-time picture, white: bright along the set's edge (many steps before escaping), faint inside, dark far
  // out. f(x, y) → the number of steps (0…max) before |z| > 2, or max when it stays.
  function escapePic(n, max, f) {
    const c = canvas(n), x = c.getContext('2d'), img = x.createImageData(n, n), d = img.data;
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
      const u = i / (n - 1), v = j / (n - 1), k = f(u, v), e = 1 - smooth((Math.hypot(u - 0.5, v - 0.5) - 0.36) / 0.14);
      const a = e * (k >= max ? 0.16 : Math.pow(k / max, 1.1));   // the far field faint, the edge of the picture never seen
      const o = (j * n + i) * 4; d[o] = d[o + 1] = d[o + 2] = 255; d[o + 3] = Math.round(255 * clamp(a));
    }
    x.putImageData(img, 0, 0);
    return c;
  }
  // the Julia set at step k of its slow change: c walks a circle around the Mandelbrot set's main body
  const JFRAMES = 24, JN = 128, JMAX = 40;
  const juliaC = k => { const an = k / JFRAMES * TAU; return [0.7885 * Math.cos(an), 0.7885 * Math.sin(an)]; };
  const jkept = [];
  let jmade = 0, jframe = -1;
  function juliaPic(k) {
    k = ((k % JFRAMES) + JFRAMES) % JFRAMES;
    if (jkept[k]) return jkept[k];
    if (jmade === jframe) {                            // one new picture per frame at most: until then the nearest one made
      for (let d = 1; d < JFRAMES; d++) for (const s of [-1, 1]) { const q = jkept[((k + s * d) % JFRAMES + JFRAMES) % JFRAMES]; if (q) return q; }
    }
    jmade = jframe;
    const [cr, ci] = juliaC(k);
    return (jkept[k] = escapePic(JN, JMAX, (u, v) => {
      let x = (u - 0.5) * 3.2, y = (v - 0.5) * 3.2, n = 0;
      while (n < JMAX && x * x + y * y < 4) { const t = x * x - y * y + cr; y = 2 * x * y + ci; x = t; n++; }
      return n;
    }));
  }
  const mandel = () => sprite('frc-mandel', () => escapePic(192, 48, (u, v) => {
    const cr = -0.65 + (u - 0.5) * 3.0, ci = (v - 0.5) * 3.0;
    let x = 0, y = 0, n = 0;
    while (n < 48 && x * x + y * y < 4) { const t = x * x - y * y + cr; y = 2 * x * y + ci; x = t; n++; }
    return n;
  }));
  // a Barnsley fern, white points on a picture 96 × 160, its foot at the bottom middle
  const fern = () => sprite('frc-fern', () => {
    const c = canvas(96, 160), x = c.getContext('2d'), r = rng(234);
    let px = 0, py = 0;
    x.fillStyle = 'rgba(255,255,255,.55)';
    for (let i = 0; i < 9000; i++) {
      const q = r(); let nx, ny;
      if (q < 0.01) { nx = 0; ny = 0.16 * py; } else if (q < 0.86) { nx = 0.85 * px + 0.04 * py; ny = -0.04 * px + 0.85 * py + 1.6; }
      else if (q < 0.93) { nx = 0.2 * px - 0.26 * py; ny = 0.23 * px + 0.22 * py + 1.6; } else { nx = -0.15 * px + 0.28 * py; ny = 0.26 * px + 0.24 * py + 0.44; }
      px = nx; py = ny;
      if (i > 20) x.fillRect(48 + px * 17, 158 - py * 15.4, 1, 1);
    }
    return c;
  });
  // a picture tinted: its white becomes the colour (made once per picture and colour)
  const TINTS = ['rgb(150,210,255)', 'rgb(255,196,130)', 'rgb(190,255,170)', 'rgb(255,255,255)', 'rgb(255,110,60)', 'rgb(230,150,255)'];
  const tinted = new WeakMap();
  function tint(pic, k) {
    let m = tinted.get(pic);
    if (!m) tinted.set(pic, m = []);
    if (!m[k]) { const c = canvas(pic.width, pic.height), x = c.getContext('2d'); x.drawImage(pic, 0, 0); x.globalCompositeOperation = 'source-in'; x.fillStyle = TINTS[k]; x.fillRect(0, 0, c.width, c.height); m[k] = c; }
    return m[k];
  }
  // which tint a hue of the dream becomes – the colours come from the dream
  const tone = hue => { const h = ((hue % 360) + 360) % 360; return h < 60 || h >= 330 ? 1 : h < 160 ? 2 : h < 260 ? 0 : 5; };
  const HUES = [205, 35, 105, 0, 15, 285];

  const soft = (key, stops, size = 64) => () => sprite('frc-' + key, () => softLight(stops, size));
  const pale = soft('pale', [[0, 'rgba(255,255,255,1)'], [0.3, 'rgba(255,255,255,.5)'], [1, 'rgba(255,255,255,0)']]);
  const warm = soft('warm', [[0, 'rgba(255,236,200,1)'], [0.25, 'rgba(255,150,100,.55)'], [1, 'rgba(255,80,60,0)']]);
  const blue = soft('blue', [[0, 'rgba(210,235,255,1)'], [0.3, 'rgba(110,170,255,.4)'], [1, 'rgba(80,90,255,0)']]);
  const violet = soft('violet', [[0, 'rgba(240,210,255,1)'], [0.3, 'rgba(180,120,255,.4)'], [1, 'rgba(120,60,220,0)']]);
  const green = soft('green', [[0, 'rgba(225,255,210,1)'], [0.3, 'rgba(140,230,150,.4)'], [1, 'rgba(60,170,150,0)']]);
  const vign = soft('vign', [[0, 'rgba(4,4,10,0)'], [0.6, 'rgba(4,4,10,0)'], [1, 'rgba(4,4,10,.92)']], 256);
  const pupil = soft('pupil', [[0, 'rgba(2,2,6,1)'], [0.78, 'rgba(2,2,6,1)'], [1, 'rgba(2,2,6,0)']], 128);
  const LIGHTS = [blue, warm, green, pale, warm, violet];

  let weak = 2;
  // lines of light: a wide faint pass and a fine bright core (the weakest device: the core only)
  function glow(c, list, hue, w, al, mono) {
    if (al <= 0.004 || !list.length) return;
    c.lineCap = 'round'; c.lineJoin = 'round';
    for (const [m, a, l] of [[4, 0.12, 55], [1, 0.85, 82]]) {
      if (m > 1 && !weak) continue;
      c.strokeStyle = mono ? `rgba(255,255,255,${Math.min(1, a * al * 1.4)})` : `hsla(${hue},80%,${l}%,${a * al})`; c.lineWidth = Math.max(0.6, w * m); c.beginPath();
      for (const P of list) { c.moveTo(P[0][0], P[0][1]); for (let i = 1; i < P.length; i++) c.lineTo(P[i][0], P[i][1]); }
      c.stroke();
    }
  }
  // a set laid on: pic tinted k, centred on (x, y), r its half size, turned by rot
  function lay(c, pic, x, y, r, rot, al, k, sy = 1) {
    if (al <= 0.004 || r < 0.5) return;
    c.globalAlpha = al;
    if (rot) { c.translate(x, y); c.rotate(rot); c.drawImage(tint(pic, k), -r, -r * sy, r * 2, r * 2 * sy); c.rotate(-rot); c.translate(-x, -y); }
    else c.drawImage(tint(pic, k), x - r, y - r * sy, r * 2, r * 2 * sy);
    c.globalAlpha = 1;
  }
  // the Julia set as it is at time T (s): two neighbouring steps of its change, crossfaded
  function julia(c, x, y, r, T, al, k, rot = 0, pace = 0.05) {
    const u = T * pace * JFRAMES, i = Math.floor(u), f = u - i;
    lay(c, juliaPic(i), x, y, r, rot, al * (1 - f), k); lay(c, juliaPic(i + 1), x, y, r, rot, al * f, k);
  }
  // an endless zoom: copies of pic at sizes r · ZOOM^n, moving outwards with T, each coming out of the depth small and
  // fading as it grows. n copies (fewer on a weak device)
  const ZOOM = 2.2;
  function zoom(c, pic, x, y, r, T, al, k, n = 4, rot = 0, pace = 0.15, dir = 1) {
    n = Math.max(2, n - (weak ? 0 : 1));
    const ph = ((T * pace * dir) % 1 + 1) % 1;
    for (let i = 0; i < n; i++) {
      const e = i + ph, rr = r * Math.pow(ZOOM, e - n + 1), a2 = al * Math.sin(PI * clamp(e / n));
      lay(c, pic, x, y, rr, rot + e * 0.6 * dir, a2, k);
    }
  }
  // A tree grown recursively from (x, y) towards an (angle, up is -PI/2), len long; grown so far (0–1) of its depth
  // levels; spread: the angle between two branches
  function tree(c, x, y, an, len, depth, grown, spread, hue, al, T = 0, mono = false) {
    if (al <= 0.004 || grown <= 0) return;
    depth = Math.max(2, depth - (weak ? 0 : 2));
    const lines = [[], [], []], reach = grown * depth;
    const go = (x0, y0, a, l, d) => {
      const f = clamp(reach - d);
      if (f <= 0) return;
      const x1 = x0 + Math.cos(a) * l * f, y1 = y0 + Math.sin(a) * l * f;
      lines[Math.min(2, d >> 1)].push([[x0, y0], [x1, y1]]);
      if (f < 1 || d + 1 >= depth) return;
      const sw = Math.sin(T * 0.6 + d) * 0.05;
      go(x1, y1, a - spread + sw, l * 0.72, d + 1); go(x1, y1, a + spread + sw, l * 0.72, d + 1);
    };
    go(x, y, an, len, 0);
    glow(c, lines[0], hue, Math.max(0.8, len * 0.03), al, mono);
    glow(c, lines[1], hue + 20, Math.max(0.7, len * 0.018), al * 0.9, mono);
    glow(c, lines[2], hue + 40, Math.max(0.6, len * 0.01), al * 0.8, mono);
  }
  // a spiral of spirals: lights on a golden-angle spiral, each with its own small spiral of points; drawn once per
  // light, number and inner points as a picture and turned as a whole (a stamp per light each frame was the cost)
  function spiralPic(k, n, inner) {
    return sprite('frc-spiral-' + k + '-' + n + '-' + inner, () => {
      const N = 160, c = canvas(N), x = c.getContext('2d'), r = N * 0.42, L = LIGHTS[k]();
      x.globalCompositeOperation = 'lighter';
      for (let i = 1; i <= n; i++) {
        const u = i / n, an = i * 2.39996 * 0.5, rr = r * Math.sqrt(u), px = N / 2 + Math.cos(an) * rr, py = N / 2 + Math.sin(an) * rr, s = r * 0.09 * (0.3 + u);
        stamp(x, L, px, py, s, 0.4 + 0.6 * u);
        for (let j = 1; j <= inner; j++) { const v = j / inner, b = an * 2 + j * 1.2, q = s * 1.6 * v; stamp(x, pale(), px + Math.cos(b) * q, py + Math.sin(b) * q, s * 0.22 * (0.4 + v), 0.6 * v); }
      }
      return c;
    });
  }
  function spirals(c, x, y, r, T, al, k, turn = 1, n = 26, inner = 7) {
    if (al <= 0.004 || r < 0.5) return;
    n = Math.max(10, Math.round(n * (weak ? 1 : 0.6)));
    const pic = spiralPic(k, n, weak ? inner : 0), R = r / 0.84, an = T * 0.2 * turn;
    c.globalAlpha = Math.min(1, al);
    c.translate(x, y); c.rotate(an); c.drawImage(pic, -R, -R, R * 2, R * 2); c.rotate(-an); c.translate(-x, -y);
    c.globalAlpha = 1;
  }
  // Cantor dust: points in self-similar groups (thirds of thirds) along a line of length w, glittering
  function dust(c, x, y, w, T, al, k, lv = 4, wy = 0) {
    const pts = [];
    const cut = (a, b, d) => { if (d === 0) { pts.push((a + b) / 2); return; } const t = (b - a) / 3; cut(a, a + t, d - 1); cut(b - t, b, d - 1); };
    cut(-0.5, 0.5, weak ? lv : lv - 1);
    pts.forEach((u, i) => { const tw = Math.pow(0.5 + 0.5 * Math.sin(T * 3 + i * 1.9), 3), px = x + u * w, py = y + Math.sin(u * 9 + T) * wy;
      stamp(c, i % 3 ? pale() : LIGHTS[k](), px, py, Math.max(1, w * 0.018) * (0.6 + tw), al * (0.2 + 0.8 * tw)); });
    c.globalAlpha = 1;
  }
  // the Mandelbrot set's warm body – where today's look has a heart: a cardioid of light, small bulbs on its rim
  function cardioid(c, x, y, r, al, beat, T = 0) {
    stamp(c, warm(), x, y, r * (1.2 + 0.25 * beat), 0.6 * al);
    lay(c, mandel(), x - r * 0.15, y, r * 1.05, -PI / 2, al, 1);
    const P = [];
    for (let k = 0; k <= 40; k++) { const t = k / 40 * TAU, m = 0.5 * (1 - Math.cos(t)); P.push([x + r * 0.55 * m * Math.sin(t), y - r * 0.2 - r * 0.55 * m * Math.cos(t)]); }
    glow(c, [P], 25, r * 0.03, 0.8 * al);
    c.globalAlpha = 1;
  }
  // the Koch curve between two points (depth levels), as a list of points – a line that is a line of lines
  const kochs = new Map();
  function koch(depth) {
    let P = kochs.get(depth);
    if (P) return P;
    P = [[0, 0], [1, 0]];
    for (let d = 0; d < depth; d++) {
      const Q = [];
      for (let i = 0; i < P.length - 1; i++) {
        const [ax, ay] = P[i], [bx, by] = P[i + 1], dx = (bx - ax) / 3, dy = (by - ay) / 3;
        Q.push([ax, ay], [ax + dx, ay + dy], [ax + dx * 1.5 - dy * 0.866, ay + dy * 1.5 + dx * 0.866], [ax + 2 * dx, ay + 2 * dy]);
      }
      Q.push(P[P.length - 1]); P = Q;
    }
    kochs.set(depth, P);
    return P;
  }
  const along = (P, x0, y0, x1, y1, lift = 1) => { const dx = x1 - x0, dy = y1 - y0; return P.map(([u, v]) => [x0 + u * dx - v * dy * lift, y0 + u * dy + v * dx * lift]); };
  const circle = (x, y, r, n = 40) => Array.from({ length: n + 1 }, (_, k) => { const an = k / n * TAU; return [x + Math.cos(an) * r, y + Math.sin(an) * r]; });

  // ---------- the eye ----------
  function eye(g, cx, cy, a, b, mirror, p) {
    jframe++;
    const up = Math.max(0.02, p.open * (1 - p.blink) * (1 - 0.25 * p.squint)), lo = (0.82 + 0.1 * p.open) * (1 - 0.35 * p.squint);
    const L = lids(cx, cy, a, b, mirror, up, lo), o = L.o, T = performance.now() / 1000, idx = mirror ? 1 : 0, hint = p.crease || 0, look = p.look;
    const R = Math.min(a * 0.5, b * 1.02), ix = cx + p.gx * a * 0.34 * (mirror ? 0.96 : 1), iy = cy + p.gy * b * 0.32, k0 = tone(p.col ? DreamBrush.hueOf(p.col) : 200), hue = HUES[k0];
    const U = [], Lo = [], Cc = [];
    for (let k = 0; k <= 22; k++) { const u = k / 22, q = L.upper(u); U.push(q); Lo.push(L.lower(u)); Cc.push([q[0], q[1] - b * (0.32 + 0.28 * Math.sin(PI * u)) * (0.4 + 0.6 * up)]); }
    g.save();
    g.globalCompositeOperation = 'lighter';
    julia(g, cx, cy, a * 1.15, T + idx * 3, 0.12 + 0.06 * p.energy, k0, idx * PI);   // a faint Julia set behind the eye
    if (p.browAl > 0.01) {                             // the brow, when it comes: a row of spirals growing from small to large
      const E = p.brow;
      let by0 = cy - b * 1.5 + b * E.inner, by2 = cy - b * 1.6 + b * E.outer, bpy = cy - b * (1.85 + 0.35 * look.arch) + b * E.peak;
      const room = Math.min(by0, by2, bpy) - a * 0.15;
      if (room < 0) { by0 -= room; by2 -= room; bpy -= room; }
      const B = curve([[cx - o * a * 0.8, by0], [cx + o * a * 0.38, bpy], [cx + o * a * 1.02, by2]], 8);
      glow(g, [B], hue, a * 0.006, 0.7 * p.browAl);
      for (let i = 1; i < B.length; i += 2) { const u = i / B.length; spirals(g, B[i][0], B[i][1], a * 0.09 * (0.4 + u) * look.brow, T, 0.8 * p.browAl, k0, mirror ? -1 : 1, 10, 0); }
    }
    // lashes: lines that branch twice, longer towards the outer corner
    const lash = a * (0.13 + 0.09 * look.lashes) * (0.35 + 0.65 * up);
    for (let k = 2; k <= 21; k += 2) { const q = U[k], u = k / 22; tree(g, q[0], q[1], -PI / 2 + o * (u - 0.3) * 0.9, lash * (0.45 + 0.8 * Math.pow(u, 1.3)), 3, 1, 0.42, hue, 0.7, T + k); }
    if (hint > 0.01) glow(g, [Cc], hue, a * 0.005, 0.5 * hint);
    g.globalCompositeOperation = 'source-over'; g.save(); L.path(g); g.clip();
    g.fillStyle = 'rgba(4,4,10,.96)'; g.fillRect(cx - a, cy - b * 1.6, 2 * a, 3.2 * b);
    g.globalCompositeOperation = 'lighter';
    zoom(g, mandel(), ix, iy, a * 0.9, T + idx, 0.18, k0, 3, 0, 0.06);   // in the white of the eye: the Mandelbrot set, zooming slowly
    for (let i = 0; i < 12; i++) { const an = i / 12 * TAU + T * 0.05 * (mirror ? -1 : 1); spirals(g, ix + Math.cos(an) * R * 1.18, iy + Math.sin(an) * R * 1.18, R * 0.16, T + i, 0.55, (k0 + i) % 3, i % 2 ? 1 : -1, 8, 0); }
    g.globalCompositeOperation = 'source-over';
    g.save(); g.beginPath(); g.arc(ix, iy, R, 0, TAU); g.clip();
    g.fillStyle = '#04040a'; g.fillRect(ix - R, iy - R, R * 2, R * 2);
    p.iris(ix, iy, R);
    g.globalAlpha = 1; g.globalCompositeOperation = 'lighter';
    julia(g, ix, iy, R * 1.25, T, 0.55, 3, T * 0.03 * (mirror ? -1 : 1));   // the iris is a Julia set, slowly changing its form – the dream shines in its colours
    g.globalCompositeOperation = 'source-over'; g.drawImage(vign(), ix - R, iy - R, R * 2, R * 2);
    const pr = R * p.pupil;
    if (p.pupilMix < 0.99) { g.globalAlpha = 1 - p.pupilMix; g.drawImage(pupil(), ix - pr * 1.18, iy - pr * 1.18, pr * 2.36, pr * 2.36); }
    if (p.pupilMix > 0.01) { g.globalAlpha = p.pupilMix; p.pupilShape(ix, iy, pr, R); }
    g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
    if (p.reflect) p.reflect(ix, iy, R);
    g.globalCompositeOperation = 'lighter'; stamp(g, pale(), ix - R * 0.36, iy - R * 0.38, R * 0.24, 0.8); stamp(g, pale(), ix + R * 0.3, iy + R * 0.27, R * 0.07, 0.45); g.globalAlpha = 1;
    g.restore(); g.restore();
    g.globalCompositeOperation = 'lighter';
    glow(g, [U], hue, a * 0.009, 0.85); glow(g, [Lo], hue + 30, a * 0.005, 0.45);
    glow(g, [along(koch(3), Lo[6][0], Lo[6][1] + a * 0.03, Lo[19][0], Lo[19][1] + a * 0.03, -0.35)], 30, a * 0.003, 0.3 * Math.min(1.4, look.lower));   // a warm Koch line below
    g.restore(); g.globalAlpha = 1;
    return [ix, iy];
  }
  // what is in an iris: the dream as every world shows it (static/dreameye.js) – but a fire is a burning Julia set: the
  // dream dim behind it, the set warm and quick, little trees of flame rising from its lower rim
  function irisWorld(g, style, ix, iy, R, mirror, al, o) {
    if (style !== 'fire' && style !== 'embers') { DreamEye.irisWorld(g, style, ix, iy, R, mirror, al, o); return; }
    const T = performance.now() / 1000, heat = o.heat === undefined ? 1 : o.heat, fire = style === 'fire';
    g.save(); g.translate(ix, iy);
    g.globalAlpha = al; g.fillStyle = '#0e0406'; g.fillRect(-R, -R, R * 2, R * 2);
    o.pic(0, 0, R * 2.3, al * 0.3);
    g.globalCompositeOperation = 'lighter';
    julia(g, 0, 0, R * 1.3, T * (fire ? 3 : 1.5), al * (fire ? 0.8 : 0.5), 4);
    stamp(g, warm(), 0, R * 0.95, R * (0.6 + 0.5 * heat), al * (fire ? 0.6 : 0.4));
    for (let k = 0; k < (fire ? 5 : 3); k++) tree(g, (k / (fire ? 4 : 2) * 2 - 1) * R * 0.6, R * 0.9, -PI / 2 + Math.sin(T * 2 + k) * 0.15, R * 0.35 * (0.5 + 0.5 * heat), 4, 1, 0.35, 20, al * 0.8, T);
    g.restore(); g.globalAlpha = 1;
  }
  // A pupil that is not round. The soft shimmers and the cat's slit are every world's (static/dreameye.js); what
  // today's look draws as a sign is a fractal here: for 'heart' the Mandelbrot set's warm body, for 'star' Cantor dust
  // glittering in a ring, for 'spiral' spirals made of spirals, turning
  function pupilShape(g, shape, x, y, pr, R, mirror, o) {
    if (shape !== 'heart' && shape !== 'star' && shape !== 'spiral') { DreamEye.pupilShape(g, shape, x, y, pr, R, mirror, o); return; }
    const al = g.globalAlpha, T = (o.now === undefined ? performance.now() : o.now) / 1000, beat = o.beat || 0, dir = mirror ? -1 : 1, k = tone(o.hue);
    g.drawImage(pupil(), x - pr * 1.18, y - pr * 1.18, pr * 2.36, pr * 2.36);
    g.save(); g.globalCompositeOperation = 'lighter';
    if (shape === 'heart') cardioid(g, x, y, pr * 0.62 * (0.94 + 0.06 * Math.sin(T * (o.fire ? 5 : 2.2))), al, beat, T);
    else if (shape === 'star') { for (let i = 0; i < 3; i++) { g.save(); g.translate(x, y); g.rotate(i / 3 * PI + T * 0.1 * dir); dust(g, 0, 0, pr * 1.6, T + i, al, k, 3); g.restore(); } }
    else spirals(g, x, y, pr * 0.8 * (1 + 0.15 * beat), T * 2, al, k, dir, 22, 6);
    g.restore(); g.globalAlpha = al;
  }

  // ---------- what lives around the eyes and drifts through the windows ----------
  function life(g, d, age, env, s, y, o) {
    jframe++;
    const T = age / 1000, seed = ((d.born || 0) * 7 + d.x * 13 + (d.spin || 1) * 101) | 0, r = rng(seed), sd = ((seed % 89) + 89) % 89, x = d.x, kind = d.kind, k0 = tone(d.hue), hue = HUES[k0];
    if (kind === 'cloud') {                            // the Mandelbrot set drifting, zooming slowly into itself
      zoom(g, mandel(), x, y + s * 0.2, s * 1.2, T + sd, 0.8 * env, k0, 3, 0, 0.08);
    } else if (kind === 'bloom') {                     // a Julia set opening, turning
      const grow = ease(age / 2500);
      julia(g, x, y, s * 1.1 * (0.2 + 0.8 * grow), T + sd, env * grow, k0, d.spin * T * 0.05);
      stamp(g, LIGHTS[k0](), x, y, s * 0.3, 0.5 * env * grow); g.globalAlpha = 1;
    } else if (kind === 'mandala') {                   // spirals made of spirals, turning
      const grow = ease(age / 2200);
      spirals(g, x, y, s * 0.9 * grow, T, 0.9 * env, k0, d.spin, 26, 6);
    } else if (kind === 'tree') {                      // a tree growing level by level
      const grown = ease(age / 3500), base = d.y + s * 0.6;
      tree(g, x, base, -PI / 2, s * 0.55, 8, grown, 0.42 + 0.08 * Math.sin(sd), hue, 0.9 * env, T);
    } else if (kind === 'moth') {                      // two Julia wings beating, flying a slow loop
      const ph = T * 0.3 + sd, fx = x + Math.sin(ph) * s * 0.9, fy = y + Math.sin(ph * 2) * s * 0.25, beat = 0.35 + 0.65 * Math.abs(Math.sin(T * 5 + sd));
      for (const side of [-1, 1]) { g.save(); g.translate(fx + side * s * 0.25 * beat, fy); g.scale(beat, 1); julia(g, 0, 0, s * 0.35, T, 0.9 * env, k0, side * 0.4); g.restore(); }
      stamp(g, pale(), fx, fy, s * 0.06, env); g.globalAlpha = 1;
    } else if (kind === 'bubbles') {                   // Cantor dust rising in rows, each row a third of the one below
      for (let j = 0; j < 4; j++) { const ph = (T * 0.35 + j * 0.25) % 1; dust(g, x, d.y + s * 0.6 - ph * s * 1.5, s * (1.2 - ph * 0.6), T + j, env * Math.sin(PI * ph), (k0 + j) % 3, 3); }
    } else if (kind === 'aurora') {                    // a Koch line drawn across, wavering – a line made of lines made of lines
      const P = along(koch(weak ? 4 : 3), x - s * 2.1, y + s * 0.3, x + s * 2.1, y + s * 0.3 + Math.sin(T * 0.4 + sd) * s * 0.3, 0.8 + 0.2 * Math.sin(T * 0.5));
      glow(g, [P], hue, s * 0.012, 0.85 * env);
    } else if (kind === 'orbit') {                     // small spirals wandering round one eye
      const [ex, ey, ea] = o.anchor || [x, y, s * 0.6], rr = ea * 1.32;
      glow(g, [circle(ex, ey, rr, 60)], hue, ea * 0.004, 0.35 * env);
      for (let j = 0; j < 3; j++) { const an = age / (1500 + j * 600) * (j % 2 ? -1 : 1) + j * 2.1; spirals(g, ex + Math.cos(an) * rr, ey + Math.sin(an) * rr * 0.92, ea * 0.22, T, env, (k0 + j) % 3, j % 2 ? -1 : 1, 14, 4); }
    } else if (kind === 'tear') {                      // a drop of light falls, and where it lands a Julia set blooms and sinks into the depth
      const p = age / d.life, fall = Math.min(1, p / 0.5), ty = d.y + fall * fall * s * 9;
      if (p < 0.5) { stamp(g, blue(), x, ty, s * 1.1, 0.9); stamp(g, pale(), x, ty, s * 0.4, 0.9); }
      else { const q = (p - 0.5) / 0.5; julia(g, x, d.y + s * 9, s * 3 * (0.3 + q) * (1 - 0.6 * q * q), T, (1 - q), 0, q * 2); }
      g.globalAlpha = 1;
    } else if (kind === 'stars') {                     // Cantor dust glittering around an eye, where today's look bursts into stars
      const q = age / d.life;
      for (let i = 0; i < 3; i++) { g.save(); g.translate(x, d.y); g.rotate(i / 3 * PI + q * 0.6); dust(g, 0, 0, d.size * 1.6 * (0.7 + 0.5 * q), T + i, (1 - q), (k0 + i) % 3, 4); g.restore(); }
      g.globalAlpha = 1;
    } else if (kind === 'ember') {                     // a warm Julia spark rising, turning
      const q = age / d.life, px = x + Math.sin(age / 400 + d.spin * 9) * d.size * 4, py = d.y - q * o.H * 0.7;
      julia(g, px, py, d.size * 2.2, T * 2, 0.9 * (1 - q), 4, T * 2); stamp(g, warm(), px, py, d.size * 1.6, 0.8 * (1 - q)); g.globalAlpha = 1;
    } else if (kind === 'fireheart') {                 // where today's look lets a heart rise: the Mandelbrot set's warm body
      const q = age / d.life;
      cardioid(g, x + Math.sin(age / 600 + d.spin * 7) * d.size * 0.8, d.y - q * o.H * 0.7, d.size * 0.9, (1 - q) * 0.95, 0.5 + 0.5 * Math.sin(T * 5), T);
    } else if (kind === 'sparks') {                    // a shower of warm dust flying in from where a fire flared up
      const q = age / d.life, out = 1 - (1 - q) * (1 - q);
      for (const [an, sp, ph] of d.puffs) {
        const far = d.size * sp * out, px = x + Math.cos(d.dir + an) * far, py = d.y + Math.sin(d.dir + an) * far + d.size * 0.3 * q * q;
        for (const m of [-1, 0, 1]) stamp(g, ph > 0.5 ? warm() : pale(), px + m * d.size * 0.04, py, d.size * 0.02 * (0.5 + ph) * (1.2 - q) * (m ? 0.5 : 1), (1 - q) * (0.55 + 0.45 * Math.sin(age / 70 + ph * 40)));
      }
      g.globalAlpha = 1;
    } else if (kind === 'zzz') {                       // asleep: spirals sinking into the depth, each smaller and fainter
      const q = age / d.life, z = d.size;
      for (let j = 0; j < 3; j++) { const sink = (q * 1.2 + j * 0.33) % 1; spirals(g, x + (j - 1) * z * 1.2, d.y - z * 2 + sink * z * 1.5, z * 1.4 * (1 - sink * 0.85), T, 0.85 * Math.sin(PI * sink) * Math.min(1, q * 8), (k0 + j) % 3, 1, 14, 0); }
    } else {                                           // whatever else: a faint Mandelbrot set turning, dust beside it
      zoom(g, mandel(), x, y, s * 0.8, T + sd, 0.5 * env, k0, 3, r() * TAU, 0.05);
      dust(g, x, y + s * 0.7, s * 1.6, T, 0.6 * env, k0, 3);
    }
  }

  // ---------- the faces of light ----------
  // Three ways a fractal face may show. v is the face rule's word: the sign on the forehead comes with the hints, and
  // fainter the line along the jaw (the outline); what falls where hair would, the nose and the mouth only in the rare
  // moment, clearly then. The brow is the eye's own. Drawn twice by the page: without `ink` into the mask the dream
  // shines through (so: without colours), with it as the world's own glow over that.
  const FACES = ['julia', 'fern', 'spiral'];
  const HINT = 1.2, RARE = 1.25;
  function face(c, mode, t, geo, v, ink, inkAl = 1) {
    jframe++;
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
    if (mode === 'julia') {
      // Julia sets where hair would fall, a Koch line along the jaw; on the forehead a small Julia set, slowly changing
      if (la > 0.004) { julia(c, m0[0], m0[1], a * 0.6 * (0.5 + 0.5 * pH(0.2, 1)), T, la, K3(0)); stamp(c, L(pale), m0[0], m0[1], a * 0.1, la * tw); c.globalAlpha = 1; }
      if (hair > 0.004) strands.forEach((P, k) => { if (k % 5 % 2) return; for (let i = 1; i < P.length; i += 2) julia(c, P[i][0], P[i][1], a * (0.45 + 0.1 * i) * pr(i * 0.05, 0.6 + i * 0.05), T + k + i, 0.7 * hair, K3((k + i) % 3), i); });
      const oa = outline * po(0.2, 1);
      if (oa > 0.004) jaws.forEach((P, k) => { for (let i = 0; i < P.length - 3; i += 3) glow(c, [along(koch(2), P[i][0], P[i][1], P[i + 3][0], P[i + 3][1], k ? -1 : 1)], 205, a * 0.012, 0.8 * oa, mono); });
    } else if (mode === 'fern') {
      // ferns uncurling where hair would fall, small trees along the jaw; on the forehead a fern's frond
      if (la > 0.004) { lay(c, fern(), m0[0], m0[1] - a * 0.1, a * 0.55 * pH(0.2, 1), 0, la, K3(2), 1); stamp(c, L(green), m0[0], m0[1] + a * 0.35, a * 0.25, 0.5 * la); c.globalAlpha = 1; }
      if (hair > 0.004) for (const o of [-1, 1]) for (let j = 0; j < 5; j++) {
        const foot = F(o * (3.8 + j * 0.45), 1.2 + j * 0.9), grow = pr(j * 0.08, 0.6 + j * 0.08), h = a * (2.2 + j * 0.3) * grow;
        c.save(); c.translate(foot[0], foot[1]); c.rotate(o * (0.25 + j * 0.08)); lay(c, fern(), 0, -h * 0.5, h * 0.5, 0, 0.85 * hair, K3(2), 1); c.restore();
      }
      const oa = outline * po(0.2, 1);
      if (oa > 0.004) jaws.forEach((P, k) => { const sgn = k ? 1 : -1; for (let i = 2; i < P.length; i += 3) tree(c, P[i][0], P[i][1], Math.atan2(P[i][1] - geo.ey, P[i][0] - geo.cx), a * 0.32, 4, 1, 0.45, 105, 0.85 * oa, T, mono); glow(c, [P], 105, a * 0.006, 0.4 * oa, mono); });
    } else {
      // spirals made of spirals where hair would fall, a row of small spirals along the jaw; on the forehead a spiral
      if (la > 0.004) { spirals(c, m0[0], m0[1], a * 0.55 * (0.5 + 0.5 * pH(0.2, 1)), T, la, K3(5), 1, 22, 5); }
      if (hair > 0.004) for (const o of [-1, 1]) for (let j = 0; j < 4; j++) { const at = F(o * (3.9 + j * 0.35), -1.5 + j * 1.6); spirals(c, at[0], at[1], a * (0.9 + j * 0.15) * pr(j * 0.08, 0.6 + j * 0.08), T, 0.85 * hair, K3((j + 1) % 3), o, 20, 5); }
      const oa = outline * po(0.2, 1);
      if (oa > 0.004) jaws.forEach((P, k) => { glow(c, [P], 285, a * 0.008, 0.6 * oa, mono); for (let i = 2; i < P.length; i += 3) spirals(c, P[i][0], P[i][1], a * 0.22, T + i, 0.8 * oa, K3(5), k ? 1 : -1, 10, 0); });
    }
    const na = nose * pr(0.3, 1);                      // the nose: a line down its ridge, a small spiral on its tip
    if (na > 0.004) {
      const tip = S.find(k => k.name === 'nose tip').pts[0], ridge = [F(0, 0.35), F(0.04, 0.9), tip];
      glow(c, [ridge], 205, a * 0.014, 0.95 * na, mono);
      glow(c, [S.find(k => k.name === 'nose base').pts], 205, a * 0.01, 0.8 * na, mono);
      spirals(c, tip[0], tip[1], a * 0.28, T, na, K3(0), 1, 12, 0);
      stamp(c, L(pale), tip[0], tip[1], a * 0.1, 0.85 * na * tw); c.globalAlpha = 1;
    }
    const ma = mouth * pr(0.4, 1);                     // the mouth: closed, warm – a Koch line on the line of the lips, a soft warm light
    if (ma > 0.004) {
      glow(c, [along(koch(2), lips[0][0], lips[0][1], lips[lips.length - 1][0], lips[lips.length - 1][1], 0.25)], 25, a * 0.012, 0.95 * ma, mono);
      glow(c, [lips], 25, a * 0.008, 0.5 * ma, mono);
      const p = F(0, 2.75); stamp(c, L(warm), p[0], p[1], a * 0.8, 0.3 * ma);
    }
    c.restore(); c.globalAlpha = 1;
  }

  // ---------- the large motifs of a dream window (world-classic.js describes m and o) ----------
  // a ring of small trees growing outwards from a disc R, a Koch ring at its rim
  function crown(c, cx, cy, R, T, tier, seed) {
    const n = [10, 14, 18][tier];
    for (let i = 0; i < n; i++) { const an = i / n * TAU + T * 0.01, px = cx + Math.cos(an) * R * 1.03, py = cy + Math.sin(an) * R * 1.03; tree(c, px, py, an, R * 0.22, tier ? 6 : 5, 0.75 + 0.25 * Math.sin(T * 0.3 + i), 0.4, HUES[i % 3], 0.75, T + i); }
    const P = [], K = koch(tier ? 3 : 2);
    for (let i = 0; i < 6; i++) { const a0 = i / 6 * TAU + T * 0.02, a1 = (i + 1) / 6 * TAU + T * 0.02; P.push(along(K, cx + Math.cos(a0) * R, cy + Math.sin(a0) * R, cx + Math.cos(a1) * R, cy + Math.sin(a1) * R, -1)); }
    glow(c, P, 205, R * 0.006, 0.6);
  }
  // --- the third eye: deep in an endless zoom of the Mandelbrot set, an eye opens. In trance it opens in every window
  function third(c, m, t, dt, o) {
    jframe++;
    const [cx, cy] = o.mid, R = Math.min(o.W, o.H) * 0.25 * (1 + 0.02 * o.pulse), T = t / 1000, k = tone(o.hue);
    night(c, cx, cy, R * 2.2, 0.55);
    c.save(); c.globalCompositeOperation = 'lighter'; zoom(c, mandel(), cx, cy, R * 2.4, T, 0.55, k, o.tier ? 4 : 3, 0, 0.05); crown(c, cx, cy, R, T, o.tier, 90);
    c.globalCompositeOperation = 'source-over'; c.beginPath(); c.arc(cx, cy, R, 0, TAU); c.clip();
    c.fillStyle = 'rgba(4,4,10,.94)'; c.fillRect(cx - R, cy - R, R * 2, R * 2);
    c.restore(); c.globalAlpha = 1;
    m.mirror = false;
    o.eye(c, m, dt, cx, cy + R * 0.04, R * 0.72, DreamEye.LOOKS.nymph);
  }
  // --- a mandala: the dream folded in a disc, spirals made of spirals turning round it
  function mandala(c, m, t, dt, o) {
    jframe++;
    const [cx, cy] = o.mid, R = Math.min(o.W, o.H) * 0.27 * (1 + 0.03 * o.pulse), T = t / 1000, ph = (m.seed % 628) / 100, k = tone(o.hue);
    night(c, cx, cy, R * 2.1, 0.5);
    c.save(); c.globalCompositeOperation = 'lighter';
    julia(c, cx, cy, R * 2.2, T, 0.45, k, T * 0.01);
    for (let i = 0; i < [6, 8, 10][o.tier]; i++) { const an = i / [6, 8, 10][o.tier] * TAU + T * 0.03; spirals(c, cx + Math.cos(an) * R * 1.3, cy + Math.sin(an) * R * 1.3, R * 0.28, T, 0.8, (k + i) % 3, i % 2 ? 1 : -1, 16, o.tier ? 5 : 0); }
    c.globalCompositeOperation = 'source-over'; c.fillStyle = '#000'; c.beginPath(); c.arc(cx, cy, R, 0, TAU); c.fill();
    o.softPiece(c, t, (sc, n) => kaleido(sc, o.pic, n, t, ph, o.tier ? 12 : 8), cx, cy, R * 1.06, 1);
    c.beginPath(); c.arc(cx, cy, R, 0, TAU); c.clip(); c.drawImage(vign(), cx - R, cy - R, R * 2, R * 2);
    c.restore(); c.globalAlpha = 1;
  }
  // --- impossible shapes (DreamLife.impossible): every face a pane of the dream, edges of Koch lines, small trees
  // growing from the corners into the depth
  function shapeMotif(c, m, t, dt, o) {
    const sh = DreamLife.impossible(m.kind), [cx, cy] = o.mid, S = Math.min(o.W, o.H) * 0.485 * (1 + 0.025 * o.pulse), T = t / 1000;
    const path = f => { c.beginPath(); for (const [x, y] of f.pts) c.lineTo(x * S, y * S); c.closePath(); };
    night(c, cx, cy, S * 1.15, 0.6);
    c.save(); c.translate(cx, cy); c.rotate((m.seed & 1 ? 1 : -1) * t / 1000 * TAU / 150 + m.seed % 7);
    sh.faces.forEach((f, i) => {
      c.save(); path(f); c.clip();
      const n = S * 3.1, u = 0.5 + 0.14 * Math.sin(i * 2.1 + t / 9000), v = 0.5 + 0.14 * Math.cos(i * 1.3 + t / 11000);
      c.globalAlpha = f.fade ? 0.35 : f.glass ? 0.15 : 0.8; c.drawImage(o.pic, -u * n, -v * n, n, n);
      c.globalAlpha = Math.min(0.9, 0.3 + f.shade * 0.9) * (f.glass ? 0.3 : 1); c.fillStyle = '#04040a'; c.fillRect(-S * 1.1, -S * 1.1, S * 2.2, S * 2.2);
      c.restore();
    });
    c.globalAlpha = 1; c.globalCompositeOperation = 'lighter';
    const strong = [], faint = [], seen = new Set(), corners = [], K = koch(o.tier ? 2 : 1);
    for (const f of sh.faces) {
      const pts = [...f.pts, f.pts[0]].map(([x, y]) => [x * S, y * S]), lines = [];
      for (let i = 0; i < pts.length - 1; i++) lines.push(along(K, pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], 0.25));
      (f.fade || f.glass || f.wall ? faint : strong).push(...lines);
      if (!f.wall && !f.fade) for (const [x, y] of f.pts) { const key = Math.round(x * 40) + ':' + Math.round(y * 40); if (!seen.has(key)) { seen.add(key); corners.push([x * S, y * S]); } }
    }
    glow(c, strong, 205, S * 0.003, 0.8); glow(c, faint, 285, S * 0.0025, 0.35);
    corners.forEach((q, i) => { if (o.tier > 0 || i % 2 === 0) tree(c, q[0], q[1], Math.atan2(q[1], q[0]), S * 0.06, 5, 0.6 + 0.4 * Math.sin(T * 0.3 + i), 0.5, HUES[i % 3], 0.6, T); });
    if (sh.path) {                                     // the Mandelbrot set's warm body climbs the stairs – always upwards, never arriving
      const n = sh.path.length, u = (t / 620) % n, k = u | 0, fr = u - k, e = fr < 0.5 ? 2 * fr * fr : 1 - (-2 * fr + 2) ** 2 / 2, [ax, ay] = sh.path[k], [bx, by] = sh.path[(k + 1) % n];
      cardioid(c, lerp(ax, bx, e) * S, (lerp(ay, by, e) - 0.06 - 0.07 * Math.sin(fr * PI)) * S, S * 0.045, 0.9, 0, T);
    }
    c.restore(); c.globalAlpha = 1;
  }

  // ---------- the night behind Dreamy Eyes: the dream is seen in the sets (white into bk where it shows) ----------
  function backMask(bk, mode, t, w, h, al, o) {
    jframe++;
    const m = Math.min(w, h), T = t / 1000;
    if (mode === 'clouds') {                           // the Mandelbrot set, zooming endlessly into itself – three of them, drifting
      for (let k = 0; k < 3; k++) zoom(bk, mandel(), w * (0.2 + k * 0.3), h * (0.35 + 0.25 * (k % 2)), m * 0.45, T + k * 3, al * 0.9, 3, 4, k, 0.04, k % 2 ? -1 : 1);
    } else if (mode === 'fractal') {                   // a great Julia set behind the eyes, slowly changing its form
      julia(bk, w / 2, h * 0.46, Math.hypot(w, h) * 0.42, T, al, 3, T * 0.004, 0.03);
    } else {                                           // ferns standing along the bottom – none in the middle, where one would stand between the eyes
      const n = o.upright ? 5 : 7;
      for (let k = 0; k < n; k++) if (k !== (n >> 1)) { const hh = h * (0.45 + 0.3 * hash(17, k)); bk.save(); bk.translate(w * (k + 0.5) / n, h * 1.02); bk.rotate(Math.sin(T * 0.2 + k) * 0.06); lay(bk, fern(), 0, -hh / 2, hh / 2, 0, al * 0.95, 3, 1); bk.restore(); }
    }
    bk.globalAlpha = 1;
  }

  // ---------- the sky of a dream window: the dream seen in an endless zoom ----------
  function skyClouds(cg, t, o) {
    jframe++;
    const { w, h } = o, T = t / 1000 + o.drift * 40, m = Math.max(w, h);
    zoom(cg, mandel(), w * 0.5, h * 0.55, m * 0.6 * (1 + 0.1 * o.swell), T + o.index * 5, 1, 3, 4, o.index, 0.03);
    cg.globalCompositeOperation = 'source-in';
    o.dream(cg, 0, 0, w, h, 1.2 + 0.1 * Math.sin(T / 19 + o.index), 0.5 + 0.2 * Math.sin(T / 26 + o.index * 1.7), 0.5 + 0.2 * Math.cos(T / 33 + o.index * 2.3));
    cg.globalCompositeOperation = 'lighter';
    julia(cg, w * 0.5, h * 0.5, m * 0.4, T, 0.15, (o.index || 0) % 3, 0, 0.02);
    cg.globalCompositeOperation = 'source-over';
  }

  // ---------- what fills the night: Cantor dust drifting, a faint Julia set far behind ----------
  function air(g, t, o) {
    jframe++;
    const T = t / 1000, { W, H } = o, n = [2, 4, 6][o.tier];
    weak = o.tier === 0 || o.tier === 1 ? o.tier : 2;
    g.save(); g.globalCompositeOperation = 'lighter';
    julia(g, W / 2, H * 0.45, Math.max(W, H) * 0.6, T, 0.06, tone(o.hue || 200), T * 0.002, 0.01);
    for (let k = 0; k < n; k++) { const x = ((hash(5, k) + T * 0.005 * (k % 2 ? 1 : -1)) % 1 + 1) % 1 * W, y = H * (0.1 + 0.8 * hash(9, k)); g.save(); g.translate(x, y); g.rotate(hash(11, k) * PI); dust(g, 0, 0, Math.min(W, H) * 0.3, T + k, 0.35, k % 3, 3); g.restore(); }
    g.restore(); g.globalAlpha = 1;
  }

  // ---------- fire: trees of flame rising, warm, branching, tallest where the flame is ----------
  function flames(g, t, k, side, o) {
    const { W, H } = o, T = t / 1000 * 2, kk = Math.min(1, k), n = o.perf > 30 ? 11 : 7;
    g.save(); g.globalCompositeOperation = 'lighter';
    for (let i = 0; i < 5; i++) stamp(g, warm(), W * (side + (i - 2) * 0.2), H * 1.04, Math.max(W, H) * 0.28 * (0.6 + 0.4 * k), 0.35 * kk);
    for (let i = 0; i < n; i++) {
      const u = i / (n - 1), d = (u - side) / 0.3, near = 0.35 + 0.8 * Math.exp(-d * d);
      tree(g, W * u, H * 1.01, -PI / 2 + Math.sin(T + i) * 0.12, H * 0.2 * k * near, 6, 1, 0.38 + 0.1 * Math.sin(T * 0.7 + i), 18 + 12 * (i % 2), 0.85 * kk * near, T);
    }
    g.restore(); g.globalAlpha = 1;
  }

  // ---------- the trance (world-classic.js describes p and o) ----------
  function tranceBack(g, t, p, o) {                    // the dusk darkens; Julia sets fly towards the eye from the depth; spirals turn round it; dust falls into it
    jframe++;
    const { W, H } = o, T = t / 1000, R = Math.hypot(W, H) * 0.55, few = o.perf <= 45;
    g.fillStyle = `rgba(2,2,6,${0.6 * p.dim})`; g.fillRect(0, 0, W, H);
    g.save(); g.globalCompositeOperation = 'lighter';
    if (p.tun > 0.01) zoom(g, juliaPic(Math.floor(T)), p.ex, p.ey, R * 0.9, T, 0.6 * p.tun, tone(o.hue), few ? 4 : 5, 0, 0.25, -1);
    if (p.mand > 0.01) for (let i = 0; i < (few ? 2 : 3); i++) spirals(g, p.ex, p.ey, p.A * (1.6 + i * 0.9) * (0.6 + 0.4 * p.mand), T * (i % 2 ? -1 : 1), 0.6 * p.mand, i, i % 2 ? -1 : 1, 30, few ? 0 : 4);
    if (p.pull > 0.01) for (let k = 0; k < (few ? 26 : 40); k++) {
      const s = (T / 1.6 + k / 40 * 3.7) % 1, r = R * (1 - s), an = k * 2.399 + s * 4 + T / 2.5;
      stamp(g, LIGHTS[k % 3](), p.ex + Math.cos(an) * r, p.ey + Math.sin(an) * r, p.A * 0.06 * (0.5 + s), 0.7 * p.pull * s);
    }
    g.restore(); g.globalAlpha = 1;
  }
  function tranceEye(g, t, p, o) {                     // the third eye: upright, its lids of Koch lines, the iris a Julia set over the dream
    jframe++;
    const { ex, ey, A } = p, B = A * 0.5 * p.eo, { W, H } = o, T = t / 1000, k = tone(o.hue);
    g.save();
    if (p.dot > 0.01) { g.globalCompositeOperation = 'lighter'; julia(g, ex, ey, A * 0.5, T, 0.8 * p.dot, k); stamp(g, pale(), ex, ey, A * 0.11, p.dot); g.globalAlpha = 1; }
    if (p.eo > 0.01) {
      const side = s => curve([[ex, ey - A], [ex + s * B * 1.02, ey - A * 0.45], [ex + s * B * 1.02, ey + A * 0.45], [ex, ey + A]], 10), l = side(-1), r = side(1);
      const almond = () => { g.beginPath(); g.moveTo(ex, ey - A); g.quadraticCurveTo(ex + B * 2, ey, ex, ey + A); g.quadraticCurveTo(ex - B * 2, ey, ex, ey - A); };
      g.globalCompositeOperation = 'lighter';
      for (const P of [l, r]) for (let i = 1; i < P.length - 1; i += 2) tree(g, P[i][0], P[i][1], P === l ? PI : 0, A * 0.18 * p.eo, 4, 1, 0.45, HUES[k], 0.8 * p.eo, T);
      g.globalCompositeOperation = 'source-over'; g.save(); almond(); g.clip();
      g.fillStyle = 'rgba(4,4,10,.96)'; g.fillRect(ex - A, ey - A, A * 2, A * 2);
      const ir = A * 0.4;
      g.save(); g.beginPath(); g.arc(ex, ey, ir, 0, TAU); g.clip();
      g.translate(ex, ey); g.rotate(T / 6); g.translate(-ex, -ey);
      if (o.dream) DreamBrush.cover(g, o.dream, ex - ir, ey - ir, ir * 2, ir * 2); else { g.fillStyle = 'hsl(220,50%,30%)'; g.fill(); }
      g.restore();
      g.globalCompositeOperation = 'lighter'; julia(g, ex, ey, ir * 1.25, T, 0.55, 3, T * 0.05); g.globalCompositeOperation = 'source-over';
      g.save(); g.beginPath(); g.arc(ex, ey, ir, 0, TAU); g.clip(); g.drawImage(vign(), ex - ir, ey - ir, ir * 2, ir * 2); g.restore();
      const pr = ir * (0.38 + 0.5 * p.pull) * 1.18; g.drawImage(pupil(), ex - pr, ey - pr, pr * 2, pr * 2);
      g.globalCompositeOperation = 'lighter'; stamp(g, pale(), ex - ir * 0.3, ey - ir * 0.34, ir * 0.26, 0.8); g.globalAlpha = 1;
      g.restore();
      g.globalCompositeOperation = 'lighter'; glow(g, [along(koch(2), l[0][0], l[0][1], l[l.length - 1][0], l[l.length - 1][1], 0), l, r], HUES[k], A * 0.01, 0.9 * p.eo);
    }
    if (p.view > 0.01 && o.dream) {                    // through the wide pupil: the dream, large and clear, in an endless zoom of itself
      const R = Math.min(W, H) * 0.44 * p.view;
      g.globalCompositeOperation = 'lighter'; zoom(g, mandel(), ex, ey, R * 2, T, 0.6 * p.view, k, 4, 0, 0.1); crown(g, ex, ey, R, T, o.perf > 45 ? 2 : 1, 21);
      g.globalCompositeOperation = 'source-over'; g.globalAlpha = Math.min(1, p.view * 1.2);
      g.save(); g.beginPath(); g.arc(ex, ey, R, 0, TAU); g.clip(); DreamBrush.cover(g, o.dream, ex - R, ey - R, R * 2, R * 2); g.drawImage(vign(), ex - R, ey - R, R * 2, R * 2); g.restore();
    }
    g.restore(); g.globalAlpha = 1;
  }

  // ---------- "you in the dream", and a painted face coming through the pupils: what is drawn around the picture ----------
  const you = {
    FRAMES: ['julia', 'fern', 'spiral'],
    behind: {
      julia(c, n, t, hue, al) {                        // a Julia set behind the head, slowly changing its form
        const T = t / 1000;
        c.save(); c.globalCompositeOperation = 'lighter'; jframe++;
        julia(c, n / 2, n / 2, n * 0.48, T, 0.8 * al, tone(hue), T * 0.01);
        c.restore(); c.globalAlpha = 1;
      },
      fern(c, n, t, hue, al) {                         // ferns arching over the head from both sides
        const T = t / 1000;
        c.save(); c.globalCompositeOperation = 'lighter';
        for (const o of [-1, 1]) { c.save(); c.translate(n / 2 + o * n * 0.3, n * 0.95); c.rotate(o * (0.35 + 0.03 * Math.sin(T * 0.5))); lay(c, fern(), 0, -n * 0.38, n * 0.38, 0, 0.85 * al, 2, 1); c.restore(); }
        c.restore(); c.globalAlpha = 1;
      },
    },
    front: {
      spiral(c, n, t, hue, al) {                       // spirals made of spirals turning before the shoulders
        const T = t / 1000;
        c.save(); c.globalCompositeOperation = 'lighter';
        for (let k = 0; k < 3; k++) spirals(c, n * (0.2 + k * 0.3), n * 0.9, n * 0.12, T, 0.85 * al, k, k % 2 ? -1 : 1, 16, 4);
        c.restore(); c.globalAlpha = 1;
      },
    },
    tints: (hue, t) => ({ glow: 'hsl(205,85%,62%)', halo: 'hsl(285,80%,80%)', rim: `hsl(${30 + 20 * Math.sin(t / 2300)},90%,72%)` }),
    spark(c, x, y, r, hue, tw, al, k) { for (const m of [-1, 0, 1]) stamp(c, m ? pale() : LIGHTS[k % 3](), x + m * r * 1.2, y, r * (m ? 0.6 : 1.8), 0.7 * tw * al); },   // a pinch of Cantor dust
    cloud(c, cx, cy, size, t, al) {                    // the light a picture comes in: a soft body in an endless zoom of the Julia set
      const T = t / 1000; jframe++;
      c.globalCompositeOperation = 'lighter';
      stamp(c, pale(), cx, cy, size * 0.42, al * 0.8);
      zoom(c, juliaPic(Math.floor(T * 0.5)), cx, cy, size * 0.5, T, al * 0.9, 3, 4, 0, 0.1);
      c.globalCompositeOperation = 'source-over'; c.globalAlpha = 1;
    },
    rings(g, pupils, r, t, hue, p, mist) {             // spirals turning at the edge of each window the picture comes through
      const T = t / 1000, al = (1 - p) * (1 - 0.6 * mist);
      g.save(); g.globalCompositeOperation = 'lighter';
      for (const [px, py] of pupils) for (let i = 0; i < 8; i++) { const an = i / 8 * TAU + T * 0.1; spirals(g, px + Math.cos(an) * r, py + Math.sin(an) * r, r * 0.2, T, al, i % 3, i % 2 ? 1 : -1, 10, 0); }
      g.restore(); g.globalAlpha = 1;
    },
  };

  DreamStyle.register('fractal', {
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
