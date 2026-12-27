// #344: the card "Depth light" of the panel: a small look into the room Dream sees – near is bright – with the two lights
// on their way around and behind the motif, and one line that says where the depth comes from. The slider and the
// switch are the panel's own settings (index.html).
//
//   const card = DreamDepthCard.create({ canvas, line, on, webgl, from, wanted });
//   card.show(m)       what Dream says about its depth ({model, waiting, ahead}, depthfeed.py)
//   card.map(bitmap)   the map of the picture just shown;  card.draw(light)   the lights now (depthlight.js)
(function (root) {
  'use strict';
  const T = (t, v) => (root.T ? root.T(t, v) : t);
  // the one line: st is Dream's word, on: the slider is above 0, webgl: the stage can draw it, from: where the last map came from
  function lineOf({ st = {}, on, webgl, from }) {
    if (st.model === 'none') return 'Not on this computer: the depth needs a Mac with Apple chip.';
    if (!webgl) return 'The stage draws without the graphics card here (WebGL 2) – light and patterns stay off.';
    if (!on) return 'Off – push one of the two sliders up.';
    if (from === 'own') return 'On – with the depth of the clip or picture, worked out beforehand.';
    if (from === 'live') return 'On – with the depth of what the dream just painted.';
    if (st.model === 'failed') return 'No depth right now – Dream tries again in a moment (the first time it needs the internet).';
    return 'The depth is being prepared – the first time its model is fetched (about 50 MB).';
  }
  function create({ canvas, line, on, webgl, from, wanted = () => false }) {
    const W = canvas.width, H = canvas.height, c = canvas.getContext('2d', { willReadFrequently: true });
    const room = document.createElement('canvas'); room.width = W; room.height = H;
    const r = room.getContext('2d', { willReadFrequently: true });
    let st = {}, have = false, drawnAt = -1e9, said = '', mappedAt = -1e9;
    const seen = () => (canvas.offsetParent !== null && !document.hidden) || wanted();   // wanted: the new panel shows it (#372)
    function say() {
      let t = T(lineOf({ st, on: on(), webgl: webgl(), from: from() }));
      if (st.waiting > 0 && (st.ahead || st.model !== 'none')) t += ' ' + T(st.waiting === 1 ? '{n} clip or picture still gets its depth.' : '{n} clips and pictures still get their depth.', { n: st.waiting });
      if (t !== said) line.textContent = said = t;
    }
    function empty() { c.fillStyle = '#000'; c.fillRect(0, 0, W, H); have = false; }
    empty();
    return {
      show(m) { st = m || {}; say(); },
      map(bmp) {
        const now = performance.now();
        if (!seen() || now - mappedAt < 100) return;
        mappedAt = now;
        const s = Math.min(W / bmp.width, H / bmp.height), w = bmp.width * s, h = bmp.height * s;   // all of it, as it is
        r.fillStyle = '#000'; r.fillRect(0, 0, W, H); r.drawImage(bmp, (W - w) / 2, (H - h) / 2, w, h);
        const px = r.getImageData(0, 0, W, H), d = px.data;
        for (let i = 0; i < d.length; i += 4) d[i + 1] = d[i + 2] = d[i];          // red is how near a place is
        r.putImageData(px, 0, 0);
        room.box = [(W - w) / 2, (H - h) / 2, w, h]; have = true;
      },
      draw(light) {
        const now = performance.now();
        if (now - drawnAt < 100) return;
        drawnAt = now; say();
        if (!seen()) return;
        if (!light || !have) { if (have || !light) empty(); return; }
        const [x, y, w, h] = room.box;
        c.globalAlpha = 1; c.drawImage(room, 0, 0);
        for (const [l, col] of [[light.a, light.ca], [light.b, light.cb]]) {      // behind: small and faint, in front: large
          const z = Math.max(0, Math.min(1, l[2])), R = H * (0.1 + 0.16 * z), px = x + l[0] * w, py = y + l[1] * h;
          const g = c.createRadialGradient(px, py, 0, px, py, R), rgb = col.map(v => Math.round(v * 255)).join(',');
          g.addColorStop(0, `rgba(${rgb},1)`); g.addColorStop(0.35, `rgba(${rgb},.8)`); g.addColorStop(1, `rgba(${rgb},0)`);
          c.globalAlpha = 0.35 + 0.65 * z; c.fillStyle = g; c.fillRect(px - R, py - R, 2 * R, 2 * R);
        }
        // #350: the rings on their way out from the motif, or the other light that moves
        const mv = light.move, cols = light.tone ? [0, 3, 6].map(i => light.tone.slice(i, i + 3).map(v => Math.round(v * 255)).join(',')) : ['255,255,255'];
        if (mv && mv[1] > 0 && mv[0] === 1) {
          light.ways.forEach((r, i) => {
            if (r < 0) return;
            c.globalAlpha = mv[1] * Math.max(0, 1 - r / 1.6); c.strokeStyle = `rgb(${cols[Math.round(light.hues[i]) % cols.length]})`; c.lineWidth = 2;
            c.beginPath(); c.arc(x + mv[2] * w, y + mv[3] * h, Math.max(0.5, r * h * 0.7), 0, 2 * Math.PI); c.stroke();
          });
        } else if (mv && mv[1] > 0 && mv[0] === 3) {      // the sheets through the depth: near is low in this small view
          light.ways.forEach((z, i) => {
            if (z < 0) return;
            c.globalAlpha = mv[1] * 0.8; c.strokeStyle = `rgb(${cols[Math.round(light.hues[i]) % cols.length]})`; c.lineWidth = 2;
            const py = y + (0.1 + 0.8 * Math.max(0, Math.min(1, z))) * h; c.beginPath(); c.moveTo(x, py); c.lineTo(x + w, py); c.stroke();
          });
        } else if (mv && mv[1] > 0 && mv[0] >= 4) {       // water, grid, waves: a few of their lines, as they flow
          const turn = light.ways[0], col = i => `rgb(${cols[(Math.round(light.hues[0]) + i) % cols.length]})`;
          c.save(); c.beginPath(); c.rect(x, y, w, h); c.clip(); c.globalAlpha = mv[1] * 0.75; c.lineWidth = 2;
          if (mv[0] === 4) for (let i = 0; i < 4; i++) {                  // water: wavering lines
            c.strokeStyle = col(i); c.beginPath();
            for (let s = 0; s <= 16; s++) { const px = x + s / 16 * w, py = y + (0.15 + 0.23 * i + 0.06 * Math.sin(2 * Math.PI * (turn + s / 8 + i * 0.3))) * h; if (s) c.lineTo(px, py); else c.moveTo(px, py); }
            c.stroke();
          } else if (mv[0] === 5) for (let i = -6; i <= 6; i++) {         // the grid's lines at their angle
            const ang = light.ways[1], off = (i + (3 * turn) % 1) * h / 5, cx = x + w / 2 + Math.cos(ang) * off, cy = y + h / 2 + Math.sin(ang) * off;
            c.strokeStyle = col(((i % 3) + 3) % 3); c.beginPath(); c.moveTo(cx + Math.sin(ang) * w, cy - Math.cos(ang) * w); c.lineTo(cx - Math.sin(ang) * w, cy + Math.cos(ang) * w); c.stroke();
          } else [[mv[2], mv[3]], light.a, light.b].forEach((s, i) => {   // the waves: rings round the three places
            c.strokeStyle = col(i);
            for (let r = 0; r < 3; r++) { c.beginPath(); c.arc(x + s[0] * w, y + s[1] * h, ((turn + r) / 7 * 2.2 + 0.02) * h, 0, 2 * Math.PI); c.stroke(); }
          });
          c.restore();
        }
        c.globalAlpha = 1;
      },
    };
  }
  const api = { create, lineOf };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.DreamDepthCard = api;
})(typeof window !== 'undefined' ? window : globalThis);
