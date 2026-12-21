// #349, #366: the autopilot and the depth effects. Which way the light moves, whether the motif is transformed and how
// strongly is the chapter's (static/director.js); here is only which looks fit a style world. Pure computation, no
// DOM: the stage (index.html) asks here; the Node tests (tests/js/apdepth.test.mjs) ask the same way.
(function (root) {
  'use strict';

  /** the looks that fit a style world: the world's own, the rings, and the cards made for this world */
  function looksFor(world, bodies) {
    return ['', 'rings', ...Object.keys(bodies).filter(k => k !== 'rings' && bodies[k].world && bodies[k].world === world)];
  }

  const api = { looksFor };
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.DreamApDepth = api;
})(typeof window !== 'undefined' ? window : globalThis);
