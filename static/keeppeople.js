// #380 "People stay real": the persons of the input (camera, picture, clip) stay as it shows them, only what is around
// them dreams. The stage hands in what the input shows right now (as it lays it into the AI's picture: `cover`) and gets
// back where the persons are (depthfeed.py, POST /depth/people – Apple's Vision on this Mac, nothing kept). The very
// picture it asked about and its mask travel together (a pair), so the outline never trails behind the person; the
// picture chain lays the pair's persons over the dream (gl-stage.js `people`). One question at a time, at most every
// EVERY ms: the person moves at that pace, whatever the AI's.
//   const keep = DreamKeepPeople.create({ fetch });
//   keep.step(src, w, h)          src: { id, el, w, h } as the stage's input is now (null: none) – called often
//   keep.view(dt, k)              → { frame, mask, n, k } for the chain, or null; k: the slider (0…1)
//   DreamKeepPeople.says({ … })   what the line below the slider says (see there)
(function (root) {
  const EVERY = 60;                         // ms between two questions (about 16 a second at most)
  const ASK = 512;                          // the input goes to Vision this wide at most
  const HOLD = 400;                         // ms: a person Vision missed once stays that long (no flicker)
  const FADE = 0.25;                        // s: a person who comes or goes fades over this long
  const REST = 5000;                        // ms: Dream cannot outline (no Vision, the process failed): asked again then
  // where a picture of sw × sh lies so that it fills w × h (as the stage lays its input)
  function cover(sw, sh, w, h) {
    const s = Math.max(w / sw, h / sh);
    return [(w - sw * s) / 2, (h - sh * s) / 2, sw * s, sh * s];
  }
  function create({ fetch = root.fetch && root.fetch.bind(root), to = '/depth/people', now = () => performance.now(),
    canvas = () => document.createElement('canvas'), bitmap = b => createImageBitmap(b, { colorSpaceConversion: 'none' }),
    blob = (c, q) => new Promise(r => c.toBlob(r, 'image/jpeg', q)), put = () => {} } = {}) {
    const cv = canvas(), small = canvas();
    let busy = false, askedAt = -1e9, restUntil = 0, pair = null, shown = null, level = 0, n = 0, of = null, state = '', seenAt = -1e9;
    const close = p => { if (p) for (const b of [p.frame, p.mask]) if (b && b.close) b.close(); };
    function drop() {                                    // the input changed: what was kept of the one before goes at once
      if (shown && shown !== pair) close(shown);
      close(pair); pair = shown = null; level = 0;
      put(null);
    }
    async function ask(src, w, h) {
      busy = true; askedAt = now();
      try {
        if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; }
        cv.getContext('2d').drawImage(src.el, ...cover(src.w, src.h, w, h));
        const frame = await bitmap(cv);                  // this very moment, before the input moves on
        const k = Math.min(1, ASK / Math.max(w, h)), sw = Math.max(16, Math.round(w * k)), sh = Math.max(16, Math.round(h * k));
        if (small.width !== sw || small.height !== sh) { small.width = sw; small.height = sh; }
        small.getContext('2d').drawImage(cv, 0, 0, sw, sh);
        const body = await blob(small, 0.8);
        let r = null;
        try { r = await fetch(to, { method: 'POST', body, headers: { 'Content-Type': 'application/octet-stream' } }); } catch (e) { r = null; }
        if (!r || r.status === 503) { restUntil = now() + REST; state = r ? 'failed' : 'gone'; close(frame); return; }
        if (src.id !== of) { close(frame); return; }     // another input meanwhile
        if (r.status === 204) {                          // nobody: a person missed once stays a moment
          close(frame); state = 'nobody';
          if (pair && now() - seenAt > HOLD) { pair = null; put(null); }
          return;
        }
        if (!r.ok) { close(frame); return; }              // busy, or not a picture: the next question
        const mb = await r.blob(), mask = await bitmap(mb).catch(() => null);
        if (!mask || src.id !== of) { close(frame); if (mask && mask.close) mask.close(); return; }
        const old = pair;
        pair = { frame, mask, maskBlob: mb, n: ++n, id: src.id };
        seenAt = now(); state = 'works';
        if (old && old !== shown) close(old);
        put(pair);
      } finally { busy = false; }
    }
    return {
      step(src, w, h) {
        const id = src ? src.id : null;
        if (id !== of) { of = id; drop(); state = ''; }
        if (!src || busy || now() < restUntil || now() - askedAt < EVERY || !(w > 0 && h > 0)) return;
        ask(src, w, h).catch(() => { busy = false; });
      },
      // off (the slider at 0, no input): nothing is kept and nothing asked
      off() { if (of !== null || pair || shown) { of = null; drop(); } state = ''; },
      // what the chain draws this frame: the newest pair, or the last one while it fades out
      view(dt, k) {
        level = Math.max(0, Math.min(1, level + (pair ? 1 : -1) * Math.max(0, dt) / FADE));
        if (pair && shown !== pair) { if (shown) close(shown); shown = pair; }
        if (!pair && level <= 0 && shown) { close(shown); shown = null; }
        const amt = Math.max(0, Math.min(1, +k || 0)) * level;
        return shown && amt > 0 ? { frame: shown.frame, mask: shown.mask, n: shown.n, k: amt } : null;
      },
      // 'works' (a person outlined lately), 'nobody', 'failed' / 'gone' (Dream cannot outline right now), '' (not asked)
      get state() { return state === 'works' && now() - seenAt > 3000 ? 'nobody' : state; },
      get pair() { return pair; },
    };
  }
  // what the line below the slider says: '' (off), or what is missing, the most basic thing first
  function says({ amt, input, rests, webgl, people, state }) {
    if (!(amt > 0)) return '';
    if (!input) return 'input';
    if (rests) return 'rests';
    if (!webgl) return 'canvas';
    if (people === 'none') return 'none';
    if (state === 'failed' || state === 'gone' || people === 'failed') return 'failed';
    if (state === 'works') return 'works';
    return state === 'nobody' ? 'nobody' : 'wait';
  }
  // the reason the slider is greyed with (static/resting.js), or null: it acts
  function resting({ input, webgl, people }) {
    if (!input) return 'noinput';
    if (people === 'none') return 'novision';
    if (!webgl) return 'nowebgl';
    return null;
  }
  const api = { create, says, resting, cover, EVERY, HOLD, FADE };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.DreamKeepPeople = api;
})(typeof window !== 'undefined' ? window : globalThis);
