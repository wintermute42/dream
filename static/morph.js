// #215: the motion between the AI pictures (#194) as one continuous camera, as plain numbers – shared by the stage
// (index.html), the output windows (output.html) and their drawings (fx.js, gl-stage.js); tests/js/morph.test.mjs
// runs it in Node.
//
// A phase says how far the dream has moved: {r: turned, in degrees; l: zoomed, as ln(scale)} – both add up from
// picture to picture. Every AI picture has the phase of the picture its input was built from plus the step that
// feedback() painted into that input (step()). The camera runs through these phases at the pace the pictures
// really advance (arrive()), and a picture is shown moved by camera − its own phase (record(), moved()). So a
// picture that comes late, or one of several requests on their way at once, joins the motion where it belongs
// instead of starting it anew – nothing on the stage ever moves back.
(function (root) {
  'use strict';
  const AXES = ['r', 'l'];
  const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
  const zero = () => ({ r: 0, l: 0 });
  const WINDOW = 5;                                    // pictures the pace is read from (four gaps: up to four requests at once)
  const LIMIT = { r: 20, l: 0.25 };                    // further than this from where it should be, the camera is set right
  const AHEAD = 0.3;                                   // the camera keeps this share of a picture's way ahead: a picture that comes early still joins it
  // for one and a half times the expected time until the next picture the motion runs evenly (a picture that is a
  // little late joins a camera that never slowed down); past that it eases out, half a period more at most, instead
  // of running away when the pictures stop
  const ease = k => (k <= 0 ? 0 : k <= 1.5 ? k : 1.5 + 0.5 * (1 - Math.exp(-(k - 1.5) * 2)));
  const run = (period, dt) => ease(dt / period) * period;   // the way after dt ms, in ms at full pace

  // #356: zoom pull and rotation are meant per second. PACE_MS: the time from picture to picture at which a slider's
  // value is one step (the Mac's usual pace, about 2.7 pictures a second). pace(ms): how much of a step a picture takes
  // that follows its base after ms – 1 where the time is not known, never a jump after a pause
  const PACE_MS = 370;
  const pace = ms => (ms > 0 ? clamp(ms / PACE_MS, 0.05, 3) : 1);
  // the phase of a picture whose input is the picture at `base`, zoomed by 1 + zoom and turned by rot degrees
  const step = (base, zoom, rot) => ({ r: base.r + rot, l: base.l + Math.log(Math.max(0.05, 1 + zoom)) });
  // where the camera {t0, period, c0, v} is at `now`
  function at(cam, now) {
    const k = run(cam.period, now - cam.t0);
    return { r: cam.c0.r + cam.v.r * k, l: cam.c0.l + cam.v.l * k };
  }
  // A picture with phase c arrives at `now` (c null: it builds on no picture before it – a fresh start, an input
  // passed through); period: the expected time until the next one. st: what the call before returned (null at the
  // start). Returns the camera from now on: {cam, hist, w, phase (of this picture), lead (camera − phase: how far
  // the picture is shown moved right now)}.
  // The pace w is how fast the phases of the last pictures really advanced – with two requests at once two dreams
  // alternate, and each picture brings only half a step. The camera aims at the line of that pace through the
  // picture that is furthest ahead (plus AHEAD), and closes what it is off by over two periods: it never jumps and
  // never turns back.
  function arrive(st, c, now, period) {
    period = Math.round(clamp(+period || 400, 80, 3000));
    const was = st && st.cam ? at(st.cam, now) : null;
    if (!c || !was) {
      const p = c || was || zero();
      return { cam: { t0: now, period, c0: p, v: zero() }, hist: [{ t: now, c: p }], w: zero(), phase: p, lead: zero() };
    }
    const last = st.hist[st.hist.length - 1];
    const hist = (last && now - last.t > 4 * period ? [] : st.hist.slice(1 - WINDOW)).concat([{ t: now, c }]);   // a pause: start reading anew
    const c0 = {}, v = {}, w = {}, lead = {}, span = now - hist[0].t;
    if (hist.length > 1 && span > 0) period = Math.round(clamp(span / (hist.length - 1), 80, 3000));   // as the pictures really came
    for (const a of AXES) {
      w[a] = hist.length > 1 && span > 0 ? (c[a] - hist[0].c[a]) / span : st.w[a];
      let line = c[a];                                 // where the camera should be now
      for (const h of hist) { const x = h.c[a] + w[a] * (now - h.t); line = w[a] > 0 ? Math.max(line, x) : w[a] < 0 ? Math.min(line, x) : line; }
      line += AHEAD * w[a] * period;
      c0[a] = line + clamp(was[a] - line, -LIMIT[a], LIMIT[a]);
      v[a] = w[a] - (c0[a] - line) / (2 * period);
      if (w[a] && v[a] * w[a] < 0) v[a] = 0;           // too far ahead: it waits, it does not turn back
      lead[a] = c0[a] - c[a];
    }
    return { cam: { t0: now, period, c0, v }, hist, w, phase: c, lead };
  }
  // What a picture element is told: it is shown moved by {r0, l0} now and goes on at {vr, vl} per ms (eased like the
  // camera), around the pivot (px, py; 0…1). gain: how much of the motion shows (the "motion between the pictures"
  // slider times the dream's share of the picture). null: the picture rests.
  // cover: the picture must fill the stage whatever comes (the camera travelling through a picture also moves away from
  // it). A picture that is behind the camera or moving away is then shown larger by `up` from the
  // start – as much as it is, or will be until the next one, smaller than the stage – so its edges never show.
  function record(arrival, gain, px, py, cover = false) {
    const g = +gain || 0, { lead, cam } = arrival;
    const m = { r0: +(g * lead.r).toFixed(4), l0: +(g * lead.l).toFixed(6), vr: +(g * cam.v.r).toFixed(7), vl: +(g * cam.v.l).toFixed(9),
      period: cam.period, px: +clamp(px, 0, 1).toFixed(3), py: +clamp(py, 0, 1).toFixed(3) };
    if (cover && (m.vl < 0 || m.l0 < 0)) m.up = +(-(Math.min(m.vl, 0) * m.period + Math.min(m.l0, 0))).toFixed(6);
    return m.r0 || m.l0 || m.vr || m.vl ? m : null;
  }
  // a record as it came over a line: only numbers that can be drawn
  const valid = m => !!m && typeof m === 'object' && ['r0', 'l0', 'vr', 'vl', 'period', 'px', 'py'].every(k => Number.isFinite(m[k])) && m.period > 0;
  // how far a picture with record m is moved dt ms after it was told: {r (degrees), l (ln scale)}. A picture that is
  // ahead of the camera waits for it rather than being shown smaller than the stage (its edges would show).
  function moved(m, dt) {
    const k = run(m.period, dt), l = m.l0 + m.vl * k;
    if (m.up > 0) return { r: m.r0 + m.vr * k, l: Math.max(0, l + m.up) };   // covering the stage: never smaller than it
    return { r: m.r0 + m.vr * k, l: (m.vl > 0 && l < 0) || (m.vl < 0 && l > 0) ? 0 : l };
  }

  // #356: how much larger than its frame a picture must be shown so that, turned by r degrees around (px, py),
  // it still fills that frame – no corner of the stage left empty (aspect: the frame's width / height). 1: not turned.
  // A pivot on the very edge could only be covered without end; MAX_FILL bounds it.
  const MAX_FILL = 2;
  function cover(r, px, py, aspect = 1) {
    const a = (+r || 0) * Math.PI / 180, cs = Math.cos(a), sn = Math.sin(a), w = aspect > 0 ? aspect : 1;
    const cx = clamp(+px || 0, 0, 1) * w, cy = clamp(+py || 0, 0, 1);
    let need = 1;
    for (const [x, y] of [[0, 0], [w, 0], [0, 1], [w, 1]]) {
      const dx = x - cx, dy = y - cy, qx = dx * cs + dy * sn, qy = dy * cs - dx * sn;   // where the frame's corner is in the picture
      need = Math.max(need, qx > 0 ? qx / (w - cx) : qx < 0 ? -qx / cx : 0, qy > 0 ? qy / (1 - cy) : qy < 0 ? -qy / cy : 0);
    }
    return Math.min(MAX_FILL, need);
  }
  // The one scale a picture with record m is shown larger by, for its whole time on the stage: enough for the furthest
  // it turns at the least it is zoomed (the motion is even, so both are at its start or its end; a picture zoomed in
  // far enough needs nothing more). One number per picture, and nearly the same from picture to picture – the picture
  // fills the frame without pumping.
  function fill(m, aspect = 1) {
    if (!valid(m)) return 1;
    const a = moved(m, 0), b = moved(m, 1e9);
    const need = Math.max(cover(a.r, m.px, m.py, aspect), cover(b.r, m.px, m.py, aspect)) / Math.exp(Math.min(a.l, b.l));
    return Math.max(1, Math.min(MAX_FILL, Math.ceil(need * 1e6) / 1e6));           // (rounded up: never a hair too small)
  }

  // #356 (acceptance): the fill a picture is shown with dt ms after it took over. Each record has its own need, and
  // the music and the drift change the turning from picture to picture – one scale per record alone made the stage
  // pulse with every new picture. So a picture starts at the fill the stage had (`from`) and settles down to its own
  // need over a few seconds, slower than the turning changes, so the stage holds one scale; never below that need (the
  // corners stay filled). A need above `from` is taken at once – only so the corners stay filled – and comes only
  // when the turning grows.
  const SETTLE_MS = 3000;
  function settle(from, need, dt) {
    const f = +from || 0, n = +need || 1;
    return f > n ? n + (f - n) * Math.exp(-Math.max(0, +dt || 0) / SETTLE_MS) : n;
  }

  // #363: the zoom pull's last stretch pulls into a tunnel. Up to TUNNEL_FROM a slider's value is the step as it is
  // (fine for small values); above it the step grows steeply, to TUNNEL_TOP at the slider's end (0.06) – about two and
  // a half times as fast – and joins without a kink. Pulling out (negative) stays as it is.
  const TUNNEL_FROM = 0.04, TUNNEL_TOP = 0.15, ZOOM_END = 0.06;
  function pull(z) {
    z = +z || 0;
    if (z <= TUNNEL_FROM) return z;
    const u = Math.min(z, ZOOM_END) - TUNNEL_FROM, span = ZOOM_END - TUNNEL_FROM;
    const k = (TUNNEL_TOP - TUNNEL_FROM - span) / (span * span);   // z + k·u²: slope 1 at the start, TUNNEL_TOP at the end
    return TUNNEL_FROM + u + k * u * u;
  }

  const api = { step, at, arrive, record, valid, moved, ease, zero, pace, cover, fill, settle, pull, PACE_MS, MAX_FILL, SETTLE_MS, TUNNEL_FROM, TUNNEL_TOP };
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.DreamMorph = api;
})(typeof window !== 'undefined' ? window : globalThis);
