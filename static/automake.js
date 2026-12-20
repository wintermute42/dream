/* Dream – the automatic: pictures and clips made by themselves (#352). One switch (`auto_make`): with the input
   "Picture" Dream makes new pictures from the prompt, with the input "Video" new clips – as fast as it can without
   slowing the live dream noticeably. The stage makes each in the background (the renderer leaves the live dream most
   of the graphics card: render.gentle) and rests after it – at first as long as making took; how long is learnt from the dream's own pace: when the
   pictures per second dropped while one was made, the next rest is longer, otherwise it gets shorter.

   Pictures: with the camera travelling through the picture (#351, `DreamTravel.stage`, the zoom pull on) the camera
   changes the picture whenever it has arrived in its spot (`deep` near 1) – so the zoom pull sets how fast. It goes
   through the pictures there are (the gallery), new ones first, then the one not shown for the longest time. Without
   the zoom pull a new picture takes over softly once the last one was there for a while. Clips: a new one takes over.

   Pure – the stage asks, it does: tests/js/automake.test.mjs.

     const a = DreamAutoMake.create();
     a.settings({ auto_make }, now)
     a.due({ mode, now, busy })          → 'img' | 'clip' | null    start making this now
     a.started(kind, now)  a.failed(kind, now)
     a.made(kind, item, now, pace)       pace: { idle, busy } – the dream's pictures per second without and while making
     a.swap({ mode, now, travel, pool, current })   → the item to show now, or null
                                         (travel: { deep } or null; pool: the pictures there are [{ id, … }], newest first)
     a.shown(kind, now, id)              it is on the stage now
     a.hand(now, id)                     a choice by hand (a file, the gallery, a clip)
     a.kindOf(mode)                      'img' | 'clip' | null – what this input makes by itself now
     DreamAutoMake.travelling(now)       the stage's camera travel while it moves: { deep, spot, reset } or null

   A global `DreamAutoMake`. */
(function (root) {
  'use strict';
  const GUESS = { img: 6, clip: 90 };                // s: how long making takes until it was measured once
  const REST = { first: 1, min: 0.5, max: 12 };      // the rest after one, in times of how long making took
  const REST_S = { img: [4, 120], clip: [30, 600] }; // … and never shorter or longer than this (s)
  const DROP = 0.9;                                  // the dream ran slower than this share of its pace: a longer rest
  const DWELL = { img: 15, clip: 30 };               // s a picture or clip stays at least when nothing travels
  const DEEP = 0.97;                                 // the camera has arrived in its spot
  const WAIT_DEEP = 60;                              // s: a new picture waits for the camera at most this long
  const RETRY_S = 30;                                // after a failure: the next try
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));

  function create() {
    let on = false;
    const took = { img: GUESS.img, clip: GUESS.clip };
    const st = { img: mk(), clip: mk() };
    const seen = new Map();                           // picture id → when it was last on the stage
    function mk() { return { busy: false, since: 0, ready: null, readyAt: 0, restUntil: -Infinity, rest: REST.first, shownAt: -Infinity }; }
    const kindOf = mode => (!on ? null : mode === 'img' ? 'img' : mode === 'vid' ? 'clip' : null);

    function settings(s, now) {
      if (!s || !('auto_make' in s)) return;
      const was = on;
      on = !!s.auto_make && s.auto_make !== '0' && s.auto_make !== 'false';
      if (!on) { st.img.ready = st.clip.ready = null; return; }
      if (!was) for (const k of ['img', 'clip']) st[k].restUntil = Math.min(st[k].restUntil, now);   // just switched on: the first one at once
    }
    function due({ mode, now, busy }) {
      const k = kindOf(mode);
      if (!k || busy) return null;
      const s = st[k];
      return !s.busy && !s.ready && now >= s.restUntil ? k : null;
    }
    function started(k, now) { st[k].busy = true; st[k].since = now; }
    // pace: how the dream ran – slower while this one was made? then the next rest is longer
    function made(k, item, now, pace) {
      const s = st[k], t = Math.max(0, (now - s.since) / 1000);
      s.busy = false;
      took[k] += (t - took[k]) * 0.5;
      if (pace && pace.idle > 0 && pace.busy > 0) s.rest = clamp(s.rest * (pace.busy < DROP * pace.idle ? 1.6 : 0.7), REST.min, REST.max);
      s.restUntil = now + clamp(t * s.rest, ...REST_S[k]) * 1000;
      if (on && item) { s.ready = item; s.readyAt = now; }
    }
    function failed(k, now) { st[k].busy = false; st[k].restUntil = now + RETRY_S * 1000; }
    // the pictures there are: a new one first (the newest), then the one that was not shown for the longest time
    function next(pool, current) {
      const list = (pool || []).filter(p => p && p.id && p.id !== current);
      const fresh = list.find(p => !seen.has(p.id));
      if (fresh) return fresh;
      return list.slice().sort((a, b) => seen.get(a.id) - seen.get(b.id))[0] || null;
    }
    function swap({ mode, now, travel, pool, current }) {
      const k = kindOf(mode);
      if (!k) return null;
      const s = st[k], take = () => { const item = s.ready; s.ready = null; return item; };
      if (k === 'img' && travel) {
        if (travel.deep >= DEEP) return s.ready ? take() : next(pool, current);
        return s.ready && now - s.readyAt > WAIT_DEEP * 1000 ? take() : null;   // the camera does not get there: it comes anyway
      }
      return s.ready && now - s.shownAt >= DWELL[k] * 1000 ? take() : null;
    }
    function shown(k, now, id) { st[k].shownAt = now; if (id) seen.set(id, now); }
    function hand(now, id) { st.img.shownAt = st.clip.shownAt = now; if (id) seen.set(id, now); }
    const state = () => ({ on, took: { ...took },
      img: { busy: st.img.busy, ready: !!st.img.ready, rest: st.img.rest }, clip: { busy: st.clip.busy, ready: !!st.clip.ready, rest: st.clip.rest } });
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

  const api = { create, travelling, DEEP, DWELL, REST, REST_S, DROP, WAIT_DEEP };
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.DreamAutoMake = api;
})(typeof window !== 'undefined' ? window : globalThis);
