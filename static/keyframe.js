// #355: a new motif shows in "Dream only". The image-to-image loop keeps the shapes it has: after a while a new scene
// or a new prompt only changes the colours. So when the motif changes (a scene of the playlist, typing, Dream Control),
// the stage asks the renderer once for a fresh key picture painted from the prompt alone (the live model at full
// transformation – nothing of the input is left, like "✨ Picture" without its finishing pass) and lays it into the
// next inputs for a while, rising and falling again: the dream takes on the new motif within a few seconds and goes on
// painting from there – no cut, the stage's own cross-fades carry it.
//
// Pure computation, no DOM: the stage (index.html) feeds it the motif and the time and asks what to do; the Node tests
// (tests/js/keyframe.test.mjs) do the same.
//
//   const kf = DreamKeyframe.create();
//   kf.watch(motif, now, on)  // a few times a second; on: the input is "Dream only" and the AI paints
//   kf.due(motif)             // true: the next request is the key picture (then kf.asked(motif))
//   kf.arrived(motif)         // the key picture came: true if it is still wanted (else it is dropped)
//   kf.start(now, secs)       // its blend begins (on the beat grid, if the stage snaps changes); true: the stage
//                             // swaps the picture it lays in for this one
//   kf.share(now)             // how much of the next input is the key picture, 0…PEAK
//   kf.done(now)              // its blend is over: the picture can go
//   kf.hold(v)                // #364: 0…1 – how firmly a motif is held: its refreshes come sooner and stronger
//   kf.again(now)             // #367: a key picture of the same motif now (true: it is wanted)
//   kf.cancel()               // forget all (a fresh start)
//
// Acceptance 2026-12-21: "Dream only" still drifted into abstract shapes between two motifs. So the same motif is
// refreshed too: every REFRESH_MS (about 17 s) of one motif, one more key picture of it is laid in – gentler and
// slower than a new motif's (REFRESH_PEAK, REFRESH_S), so the dream is pulled back to its motif without a jolt.
(function (root) {
  'use strict';
  const CALM_MS = 900;          // the motif must stand this long: typing is one change, not one per letter
  const PEAK = 0.75;            // the most of an input the key picture is – the dream's own motion stays in it
  const MIN_S = 1.5, MAX_S = 8; // how long the blend runs: the prompt's own fade (a journey's is slow), within these
  const REFRESH_MS = 17000;     // the same motif: another key picture after this long (from the last one's start)
  const REFRESH_PEAK = 0.5, REFRESH_S = 4;   // … laid in gentler and slower than a new motif's
  const HOLD_MS = 8000, HOLD_PEAK = 0.7;     // #364: with a hold of 1 (a scene that must stay a scene) this often and this much
  const unit = t => Math.min(1, Math.max(0, t));

  function create() {
    // motif: what was seen last; since: when it changed (0: settled); ask: the key picture on its way – want: its motif,
    // state '' | 'want' | 'asked' | 'ready'; blend: the key picture now laid into the inputs {t0, dur} or null. A new
    // motif during a blend lets that blend run on until the next key picture starts its own
    // last: when the last key picture started (or the motif settled); refresh: the one wanted is a refresh
    const s = { motif: null, since: 0, want: '', state: '', blend: null, last: 0, refresh: false, hold: 0 };
    const drop = () => Object.assign(s, { want: '', state: '', refresh: false });
    return {
      watch(motif, now, on) {
        motif = String(motif || '');
        if (s.motif === null) { s.motif = motif; s.last = now || 1; return; }   // the first motif is no change
        if (motif !== s.motif) { s.motif = motif; s.since = now || 1; drop(); return; }
        if (s.since && now - s.since >= CALM_MS) {
          s.since = 0;
          if (on) Object.assign(s, { want: motif, state: 'want' });
          s.last = now;
        }
        // the same motif for a while: refresh it (not while a key picture is wanted, on its way or laid in)
        if (on && !s.since && !s.state && !s.blend && now - s.last >= REFRESH_MS + (HOLD_MS - REFRESH_MS) * s.hold) Object.assign(s, { want: motif, state: 'want', refresh: true });
        if (!on) { drop(); s.blend = null; s.last = now; }          // another input, the AI off: no key picture
      },
      due(motif) { return s.state === 'want' && s.want === String(motif || ''); },
      asked(motif) { if (this.due(motif)) s.state = 'asked'; },
      arrived(motif) {
        if (s.state !== 'asked' || s.want !== String(motif || '')) return false;
        s.state = 'ready'; return true;
      },
      start(now, secs) {
        if (s.state !== 'ready') return false;
        const refresh = s.refresh;
        drop();
        s.blend = { t0: now, dur: (refresh ? REFRESH_S : Math.min(MAX_S, Math.max(MIN_S, +secs || 0))) * 1000, peak: refresh ? REFRESH_PEAK + (HOLD_PEAK - REFRESH_PEAK) * s.hold : PEAK };
        s.last = now;
        return true;
      },
      // rises and falls again (half a sine): the dream takes the new shapes, then paints on from them by itself
      share(now) {
        if (!s.blend) return 0;
        const u = unit((now - s.blend.t0) / s.blend.dur);
        return u >= 1 ? 0 : s.blend.peak * Math.sin(Math.PI * u);
      },
      done(now) {
        if (s.blend && now - s.blend.t0 >= s.blend.dur) { s.blend = null; return true; }
        return false;
      },
      // #367: the autopilot saw the picture go flat or come back again and again – a key picture of the same motif now,
      // not only when its time has come (true: it is wanted; false: one is on its way or laid in already)
      hold(v) { s.hold = unit(+v || 0); },            // #364: how firmly the motif is held, 0 (as ever) … 1
      again(now) {
        if (s.motif === null || s.since || s.state || s.blend) return false;
        Object.assign(s, { want: s.motif, state: 'want', refresh: true }); s.last = now;
        return true;
      },
      cancel() { drop(); s.blend = null; },
      get state() { return s.blend ? 'blend' : s.state; },
    };
  }

  const api = { create, CALM_MS, PEAK, MIN_S, MAX_S, REFRESH_MS, REFRESH_PEAK, REFRESH_S };
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.DreamKeyframe = api;
})(typeof window !== 'undefined' ? window : globalThis);
