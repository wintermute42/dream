// #349: what the autopilot does with the depth effects – the light and the patterns glide with the mood, and now and
// then the motif is transformed for a while (it grows out of the contours and goes back, depthlight.js). Pure
// computation, no DOM: the stage (index.html) asks here and sets the controls; the Node tests
// (tests/js/apdepth.test.mjs) ask the same way.
(function (root) {
  'use strict';
  const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
  const r2 = v => Math.round(v * 20) / 20;             // the sliders' own steps

  /** mood (0 quiet … 1 loud) and liveliness (0 calm … 1 wild) → where the two sliders glide to */
  function targets(mood, level) {
    const m = clamp(0.65 * level + 0.55 * mood - 0.15, 0, 1);
    return { depth_light: clamp(0.1 + 0.6 * m, 0, 0.8), depth_lines: clamp(0.05 + 0.5 * m + 0.35 * m * level, 0, 0.9) };
  }

  /** the looks that fit a style world: the world's own, the rings, and the cards made for this world */
  function looksFor(world, bodies) {
    return ['', 'rings', ...Object.keys(bodies).filter(k => k !== 'rings' && bodies[k].world && bodies[k].world === world)];
  }

  const create = () => ({ on: false, until: 0, next: 2, wayAt: 1 });
  const pick = (list, r) => list[Math.min(list.length - 1, Math.floor(r() * list.length))];

  /** a phrase begins: null (nothing), or what to set – the transformation comes for one or two phrases, then pauses */
  function phrase(st, { phrase: n, mood, level, looks, r = Math.random }) {
    if (st.on) {
      if (n < st.until) return null;
      st.on = false; st.next = n + 2 + Math.floor(r() * 4 * (1.4 - level));
      return { body_amt: 0 };
    }
    if (n < st.next || r() >= 0.25 + 0.4 * level) return null;
    st.on = true; st.until = n + 1 + Math.floor(r() * 2);
    return { body_amt: r2(clamp(0.4 + 0.45 * Math.max(mood, level), 0.4, 0.85)), body_look: pick(looks, r) };
  }

  /** a drop: the motif is transformed strongly until the next phrase but one – not for a calm autopilot */
  function drop(st, { phrase: n, calm, looks, r = Math.random }) {
    if (calm > 0.7) return null;
    st.on = true; st.until = n + 2;
    return { body_amt: r2(0.95 - 0.35 * calm), body_look: pick(looks, r) };
  }

  /** a hand took it: it is the hand's, and the autopilot waits */
  function taken(st, n) { st.on = false; st.next = n + 4; }

  // #350: how the depth light moves (the setting depth_move) – calm: it breathes or circles, lively: rings, the grid and the sheets through the depth
  const WAYS_BY = [['breathe', 'circle', 'water'], ['circle', 'water', 'waves', 'scan'], ['rings', 'grid', 'scan', 'waves']];

  /** a phrase begins: another way of the light now and then (every two to four phrases), one that fits the mood */
  function way(st, { phrase: n, mood, level, now = 'circle', r = Math.random }) {
    if (n < st.wayAt) return null;
    st.wayAt = n + 2 + Math.floor(r() * 3);
    const m = clamp(0.6 * level + 0.5 * mood - 0.1, 0, 1), list = WAYS_BY[m < 0.35 ? 0 : m < 0.65 ? 1 : 2].filter(w => w !== now);
    return list.length ? { depth_move: pick(list, r) } : null;
  }

  /** a drop: the rings run on the beat – not for a calm autopilot */
  function wayDrop(st, { phrase: n, calm, now = 'circle' }) {
    if (calm > 0.7) return null;
    st.wayAt = n + 2;
    return now === 'rings' ? null : { depth_move: 'rings' };
  }

  /** a hand chose the way: it stays a while */
  function held(st, n) { st.wayAt = Math.max(st.wayAt, n + 4); }

  const api = { targets, looksFor, create, phrase, drop, taken, WAYS_BY, way, wayDrop, held };
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.DreamApDepth = api;
})(typeof window !== 'undefined' ? window : globalThis);
