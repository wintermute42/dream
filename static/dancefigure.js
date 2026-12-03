/* Dream – the small stick figure that shows a movement (#279): in the movement choice and at each sentence of Dream
   Dance (danceslots.js), while a dancer is measured (#266, dancecal.js) and while a movement is taught (moveteach.js,
   faderteach.js). One figure for all of them: a head, a body, legs and two arms of an upper arm and a forearm that hang
   from the shoulders – the right arm is the left one mirrored, so one rotation serves both.

   What it shows is a key: a movement Dream detects – its source name ("g.throw", "open", "spin", a move of one's own
   "g.m…", a base movement of one's own "f.f…") – or one of the figure's own keys (the steps of the measuring: "calm",
   "wild", "closed", "wide", "up"). dancefigure.css moves it exactly as the detection expects the movement: how high,
   how wide, how fast – a single accent as one fast stroke that pauses, a rhythmic gesture over and over in its tempo, a
   base movement slowly back and forth. Only transform and opacity move; with reduced motion the figure stands in the
   movement's pose and its arrows say the movement. The stick on the wrist (a StickS3) is drawn where the arm's own
   sensor is what counts.

   `svg`, `keyOf` and `KEYS` are pure (tests/js/dancefigure.test.mjs). A global `DanceFigure`. */
(function (root) {
  'use strict';
  // a movement's source → the figure's key (a move or a base movement of one's own: a generic figure)
  const OF = { energy: 'wild', open: 'opening', turn: 'turn', height: 'height', spin: 'spin', 'g.throw': 'throw', 'g.push': 'push',
    'g.accordion': 'fling', 'g.circle': 'circle', 'g.wave': 'wave', 'g.jolt': 'jolt', hands: 'hands' };
  const OWN = /^g\.m[0-9a-f]{8}$/, OWN_BASE = /^f\.f[0-9a-f]{8}$/;
  // what the arrows say when the figure stands still (reduced motion) – and the stick and the fader that belong to a key
  const SIGNS = {
    calm: '', wild: 'M-24 -26 l-5 -4 M24 -26 l5 -4 M-26 8 h-6 M26 8 h6',
    closed: 'M-26 6 h7 M-22 3 l3 3 l-3 3 M26 6 h-7 M22 3 l-3 3 l3 3', wide: 'M-33 -16 l-3 4 l3 4 M33 -16 l3 4 l-3 4',
    up: 'M-14 -37 v-5 M-17 -39 l3 -3 l3 3 M14 -37 v-5 M11 -39 l3 -3 l3 3',
    opening: 'M-31 -14 h-4 M-33 -17 l-3 3 l3 3 M31 -14 h4 M33 -17 l3 3 l-3 3 M-15 -2 h5 M15 -2 h-5',
    turn: 'M-11.5 -11.5 a11 11 0 1 0 0.1 0 M11.5 -11.5 a11 11 0 1 1 -0.1 0',
    height: 'M-27 6 v-30 M-30 -21 l3 -3 l3 3 M27 6 v-30 M24 -21 l3 -3 l3 3',
    // single accents: one long arrow – the way of the one stroke
    throw: 'M-25 8 V-34 M-29 -30 l4 -4 l4 4 M25 8 V-34 M21 -30 l4 -4 l4 4',
    push: 'M-14 4 H30 M26 0 l4 4 l-4 4',
    fling: 'M-8 -4 H-34 M-30 -8 l-4 4 l4 4 M8 -4 H34 M30 -8 l4 4 l-4 4',
    // rhythmic gestures: the way, twice
    circle: 'M28 -10 a8 8 0 1 0 -0.1 0 M23 -16 l5 -3 l1 5',
    wave: 'M-32 -32 q4 -6 8 0 t8 0 M16 -32 q4 -6 8 0 t8 0',
    spin: 'M30 -14 a5 9 0 1 1 -0.1 0 M26 -22 l4 -1 l-1 4',
    jolt: 'M28 -26 l5 -4 M30 -19 h7 M28 -12 l5 4',
    hands: '', own: 'M18 -36 l2 4 l4 1 l-3 3 l1 4 l-4 -2 l-4 2 l1 -4 l-3 -3 l4 -1 z', fader: '',
  };
  const KEYS = Object.keys(SIGNS);
  const STICK = new Set(['spin', 'jolt']);             // the arm's own sensor: the stick on the right wrist
  function keyOf(src) {
    if (KEYS.includes(src)) return src;
    if (OWN.test(src)) return 'own';
    if (OWN_BASE.test(src)) return 'fader';
    return OF[src] || 'hands';
  }
  // The figure for a key or a movement's source: an SVG (aria-hidden – the words beside it say what it is).
  function svg(src) {
    const k = keyOf(src), stick = STICK.has(k) ? '<rect class="dfg-stick" x="-2.6" y="6" width="5.2" height="4" rx="1"/>' : '';
    const arm = band => `<g class="dfg-up"><path d="M0 0 V11"/><g transform="translate(0 11)"><g class="dfg-fore"><path d="M0 0 V11"/>${band}`
      + `${k === 'hands' ? '<circle class="dfg-hand" cx="0" cy="12" r="3"/>' : ''}</g></g></g>`;
    const fader = k === 'fader' ? '<path d="M28 -34 V30 M22 -2 h12"/><g class="dfg-knob"><circle cx="28" cy="-2" r="4"/></g>' : '';
    return `<svg class="dfig" data-k="${k}" viewBox="-36 -46 72 90" aria-hidden="true" focusable="false">`
      + '<g transform="translate(0 37)"><ellipse class="dfg-ground" rx="13" ry="2.2"/></g>'
      + '<g class="dfg-body"><circle cx="0" cy="-24" r="7"/><path d="M0 -17 V12 M-6 -10 H6 M0 12 L-9 34 M0 12 L9 34"/>'
      + `<g class="dfg-l" transform="translate(-6 -10)">${arm('')}</g><g class="dfg-r" transform="translate(6 -10) scale(-1 1)">${arm(stick)}</g></g>`
      + fader + (SIGNS[k] ? `<path class="dfg-sign" d="${SIGNS[k]}"/>` : '') + '</svg>';
  }

  const api = { svg, keyOf, KEYS };
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.DanceFigure = api;
})(typeof window !== 'undefined' ? window : globalThis);
