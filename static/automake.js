/* Dream – pictures and clips made by themselves (#352). The input "Picture" gets a new picture from the prompt every
   `auto_img` seconds, the input "Video" a new clip every `auto_clip` seconds (0: off). The stage makes it in the
   background (the renderer leaves the live dream most of the graphics card: render.gentle), keeps it ready and shows
   it softly when its moment comes. With the camera travelling through the picture (#351, `DreamTravel.stage`, the zoom
   pull on) that moment is when the camera has arrived in its spot (`deep` near 1): the new picture comes out of it,
   and the camera starts there anew (`reset(spot)`). Without it the pictures change softly when the time is up.

   Pure – the stage asks, it does: tests/js/automake.test.mjs.

     const a = DreamAutoMake.create();
     a.settings({ auto_img, auto_clip }, now)
     a.due({ mode, now, busy })          → 'img' | 'clip' | null    start making this now
     a.started(kind, now)  a.made(kind, item, now)  a.failed(kind, now)
     a.swap({ mode, now, travel })       → the ready item to show now, or null   (travel: { deep } or null)
     a.shown(kind, now)                  it is on the stage now: the next pace starts
     a.hand(now)                         a choice by hand (a file, the gallery, a clip): it stays for a while
     a.kindOf(mode)                      'img' | 'clip' | null – what this input makes by itself now
     DreamAutoMake.travelling(now)       the stage's camera travel while it moves: { deep, spot, reset } or null

   A global `DreamAutoMake`. */
(function (root) {
  'use strict';
  const MIN = { img: 20, clip: 60 };                 // s: never more often, whatever a setting says
  const GUESS = { img: 12, clip: 90 };               // s: how long making takes until it was measured once
  const HAND_S = 120;                                // a choice by hand stays at least this long (as the autopilot's)
  const DEEP = 0.97;                                 // the camera has arrived in its spot
  const WAIT_DEEP = 1.5;                             // … but waits for it at most this many paces past its time
  const RETRY_S = 30;                                // after a failure: the next try

  function create() {
    const pace = { img: 0, clip: 0 };                // s, 0: off
    const took = { img: GUESS.img, clip: GUESS.clip };
    const st = { img: mk(), clip: mk() };
    function mk() { return { base: -Infinity, busy: false, since: 0, ready: null, readyAt: 0 }; }
    const kindOf = mode => (mode === 'img' && pace.img > 0 ? 'img' : mode === 'vid' && pace.clip > 0 ? 'clip' : null);
    const every = k => Math.max(MIN[k], pace[k]) * 1000;

    function settings(s, now) {
      for (const [key, k] of [['auto_img', 'img'], ['auto_clip', 'clip']]) {
        if (!(key in (s || {}))) continue;
        const v = Math.max(0, +s[key] || 0), was = pace[k];
        pace[k] = v;
        if (!v) { st[k].ready = null; continue; }
        if (!was) st[k].base = now - every(k);    // just switched on: the first one is made at once
      }
    }
    // making starts so early that the new one is ready when its time comes (how long it took the last time)
    function due({ mode, now, busy }) {
      const k = kindOf(mode);
      if (!k || busy) return null;
      const s = st[k];
      if (s.busy || s.ready) return null;
      return now >= s.base + every(k) - took[k] * 1000 ? k : null;
    }
    function started(k, now) { st[k].busy = true; st[k].since = now; }
    function made(k, item, now) {
      const s = st[k];
      s.busy = false;
      took[k] += ((now - s.since) / 1000 - took[k]) * 0.5;
      if (pace[k] > 0 && item) { s.ready = item; s.readyAt = now; }
    }
    function failed(k, now) {
      const s = st[k];
      s.busy = false;
      s.base = Math.max(s.base, now - every(k) + took[k] * 1000 + RETRY_S * 1000);
    }
    function swap({ mode, now, travel }) {
      const k = kindOf(mode);
      if (!k) return null;
      const s = st[k], due = s.base + every(k);
      if (!s.ready || now < due) return null;
      if (travel && travel.deep < DEEP && now < due + every(k) * WAIT_DEEP) return null;   // into the spot first
      const item = s.ready;
      s.ready = null;
      return item;
    }
    function shown(k, now) { st[k].base = now; }
    function hand(now) {
      for (const k of ['img', 'clip']) st[k].base = Math.max(st[k].base, now + Math.max(0, HAND_S * 1000 - every(k)));
    }
    const state = () => ({ pace: { ...pace }, took: { ...took },
      img: { busy: st.img.busy, ready: !!st.img.ready }, clip: { busy: st.clip.busy, ready: !!st.clip.ready } });
    return { settings, due, started, made, failed, swap, shown, hand, kindOf, state };
  }

  // the stage's camera travel (#351) – only while it moves: its last step is new within a second
  let seen = null, seenAt = -Infinity;
  function travelling(now, travel = root.DreamTravel && root.DreamTravel.stage) {
    if (!travel || !travel.last) return null;
    if (travel.last !== seen) { seen = travel.last; seenAt = now; }
    if (now - seenAt > 1000) return null;
    return { deep: +travel.last.deep || 0, spot: travel.spot || null, reset: s => travel.reset && travel.reset(s) };
  }

  const api = { create, travelling, MIN, DEEP, HAND_S };
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.DreamAutoMake = api;
})(typeof window !== 'undefined' ? window : globalThis);
