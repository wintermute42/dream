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
//   kf.cancel()               // forget all (a fresh start)
(function (root) {
  'use strict';
  const CALM_MS = 900;          // the motif must stand this long: typing is one change, not one per letter
  const PEAK = 0.75;            // the most of an input the key picture is – the dream's own motion stays in it
  const MIN_S = 1.5, MAX_S = 8; // how long the blend runs: the prompt's own fade (a journey's is slow), within these
  const unit = t => Math.min(1, Math.max(0, t));

  function create() {
    // motif: what was seen last; since: when it changed (0: settled); ask: the key picture on its way – want: its motif,
    // state '' | 'want' | 'asked' | 'ready'; blend: the key picture now laid into the inputs {t0, dur} or null. A new
    // motif during a blend lets that blend run on until the next key picture starts its own
    const s = { motif: null, since: 0, want: '', state: '', blend: null };
    const drop = () => Object.assign(s, { want: '', state: '' });
    return {
      watch(motif, now, on) {
        motif = String(motif || '');
        if (s.motif === null) { s.motif = motif; return; }          // the first motif is no change
        if (motif !== s.motif) { s.motif = motif; s.since = now || 1; drop(); return; }
        if (s.since && now - s.since >= CALM_MS) {
          s.since = 0;
          if (on) Object.assign(s, { want: motif, state: 'want' });
        }
        if (!on) { drop(); s.blend = null; }                        // another input, the AI off: no key picture
      },
      due(motif) { return s.state === 'want' && s.want === String(motif || ''); },
      asked(motif) { if (this.due(motif)) s.state = 'asked'; },
      arrived(motif) {
        if (s.state !== 'asked' || s.want !== String(motif || '')) return false;
        s.state = 'ready'; return true;
      },
      start(now, secs) {
        if (s.state !== 'ready') return false;
        drop();
        s.blend = { t0: now, dur: Math.min(MAX_S, Math.max(MIN_S, +secs || 0)) * 1000 };
        return true;
      },
      // rises and falls again (half a sine): the dream takes the new shapes, then paints on from them by itself
      share(now) {
        if (!s.blend) return 0;
        const u = unit((now - s.blend.t0) / s.blend.dur);
        return u >= 1 ? 0 : PEAK * Math.sin(Math.PI * u);
      },
      done(now) {
        if (s.blend && now - s.blend.t0 >= s.blend.dur) { s.blend = null; return true; }
        return false;
      },
      cancel() { drop(); s.blend = null; },
      get state() { return s.blend ? 'blend' : s.state; },
    };
  }

  const api = { create, CALM_MS, PEAK, MIN_S, MAX_S };
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.DreamKeyframe = api;
})(typeof window !== 'undefined' ? window : globalThis);
