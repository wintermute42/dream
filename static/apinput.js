/* Dream – the autopilot and the input (#365). Who chose the input decides what the autopilot may do with it:

     by 'hand'   someone chose it (the panel, Dream Control, a file, the gallery, the clip deck)
     by 'auto'   the autopilot is visiting it (a clip, a picture, the camera, light trails) and goes back by itself
     by ''       nobody here chose it: it is what Dream was left in, read at the start

   keeps({ by, makes })            → the autopilot leaves this input alone: the hand chose it and it makes its own
                                     pictures or clips (#352). An input the autopilot went to itself is never kept.
   visiting({ by, on })            → with the autopilot on, an input no hand chose is its visit (or about to be
                                     left): nothing is made by itself for it
   empty({ mode, clip, picture })  → the input "Video" without a clip, "Picture" without a picture
   rescue({ mode, lib, world, media, rnd })
                                   → what the autopilot does with an empty input: { play: clip, from } – a clip of
                                     the library, of the shown world first – or { dream: true }
   EMPTY_MS                        an input must be empty this long before the autopilot acts (a clip that fades in,
                                     a picture that loads)

   Pure – the stage asks, it does: tests/js/apinput.test.mjs. A global `DreamApInput`. */
(function (root) {
  'use strict';
  const EMPTY_MS = 1500;
  const keeps = ({ by, makes }) => !!makes && by === 'hand';
  const visiting = ({ by, on }) => !!on && by !== 'hand';
  const empty = ({ mode, clip, picture }) => (mode === 'vid' && !clip) || (mode === 'img' && !picture);
  function rescue({ mode, lib, world, media, rnd = Math.random }) {
    if (mode !== 'vid' || !media) return { dream: true };
    const kept = ((lib && lib.clips) || []).filter(c => c && c.url && !c.temp);
    if (!kept.length) return { dream: true };
    const mine = kept.filter(c => c.world === world);
    const list = mine.length ? mine : kept;
    return { play: list[Math.floor(rnd() * list.length) % list.length], from: mine.length ? 'world:' + world : 'all' };
  }
  const api = { EMPTY_MS, keeps, visiting, empty, rescue };
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.DreamApInput = api;
})(typeof window !== 'undefined' ? window : globalThis);
