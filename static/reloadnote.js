/* Dream – "Dream was updated – reload this page" (#262). Every page of Dream loads this script (one line in its head):

     <script src="/static/reloadnote.js" data-page="stage"></script>     (after i18n.js where the page has it)

   It asks Dream which code it runs (`GET /build`, build.py: a fingerprint of the code) when the page loads, and again
   every EVERY ms, when the page comes back into view and when the network is back. When the answer differs from the
   one the page was loaded with, Dream was updated and restarted since: the page still runs the old code, and parts of
   it may not fit the new Dream (an empty camera list, a choice that jumps).

   - A page someone operates (the stage with its panel, Dream Control, the remote, the pages of the movement modes)
     shows a calm note with a button – small, in a corner, never over the whole screen and never while the stage is in
     full screen (the audience's picture); it can be put off for a while. Never reloaded by itself: not in the middle
     of a show.
   - A page nobody operates (the output window, Dreamy Eyes, a dream window: `data-auto`) reloads by itself in a quiet
     moment – no hand on it for QUIET ms (or hidden), after a short wait of its own (so several devices do not all go
     dark at once) and only once Dream has answered with the new code twice: the restart is over. DREAM_RELOAD=manual
     (build.py: `auto` false) or `?reload=manual` in its address makes it show the note instead.
   - The pages of the movement modes ask the stage which code it was loaded with (`DreamReload.loaded` of the window
     that opened them; static/movepage.js): an older stage is asked to reload.

   The decision is pure (`create`, tests/js/reloadnote.test.mjs); the note is drawn by `mount`. A global `DreamReload`. */
(function (root) {
  'use strict';
  const T = (text, vars) => (root.I18N ? root.I18N.t(text, vars) : vars ? text.replace(/\{(\w+)\}/g, (m, k) => (k in vars ? vars[k] : m)) : text);
  const EVERY = 20000;        // ms between two questions (and at once when the page comes back into view)
  const QUIET = 60000;        // ms without a hand on an unattended page before it reloads by itself
  const SPREAD = [5000, 45000];   // ms: an unattended page waits a time of its own in this range before it reloads
  const LATER = 30 * 60000;   // ms: "Later" puts the note off for this long

  // The decision. ask(): a promise of Dream's answer ({build, auto}) or null (not reachable). auto: an unattended page
  // (it may reload itself while Dream allows it). quiet(now): ms since the last hand on the page (Infinity: hidden).
  // Calls show(true | false) for the note and reload() once.
  function create({ ask, auto = false, quiet = () => 0, reload = () => {}, show = () => {}, random = Math.random } = {}) {
    const st = { loaded: null, now: null, newSeen: 0, allowed: true, stale: false, later: -Infinity, at: -Infinity,
      wait: SPREAD[0] + random() * (SPREAD[1] - SPREAD[0]), staleAt: null, gone: false, shown: null };
    let busy = false;
    const say = v => { if (st.shown !== v) { st.shown = v; show(v); } };
    function decide(now) {
      if (!st.stale || st.gone) { say(false); return; }
      if (auto && st.allowed) {                         // unattended: by itself, in a quiet moment, once Dream is back
        say(false);
        if (st.newSeen >= 2 && now - st.staleAt >= st.wait && quiet(now) >= QUIET) { st.gone = true; reload(); }
        return;
      }
      say(now >= st.later);
    }
    // one question to Dream (now: ms); resolves when it is answered and decided
    async function check(now) {
      if (busy) { decide(now); return; }               // still waiting for the last answer (a stalled network)
      busy = true; st.at = now;
      let got = null;
      try { got = await ask(); } catch (e) { got = null; }
      busy = false;
      const b = got && typeof got.build === 'string' && got.build ? got.build : null;
      if (b) {
        if (got.auto === false) st.allowed = false; else if (got.auto === true) st.allowed = true;
        if (st.loaded == null) st.loaded = b;           // the code this page was loaded with
        else if (b !== st.loaded) {
          st.newSeen = b === st.now ? st.newSeen + 1 : 1;
          if (!st.stale) { st.stale = true; st.staleAt = now; }
        } else st.newSeen = 0;
        st.now = b;
      }
      decide(now);
    }
    return {
      check,
      // every second or so: asks again when it is time, and lets an unattended page go when the moment is quiet
      tick(now) { if (now - st.at >= EVERY) return check(now); decide(now); return null; },
      later(now) { st.later = now + LATER; say(false); },
      get loaded() { return st.loaded; },
      get current() { return st.now; },
      get stale() { return st.stale; },
      get state() { return { ...st }; },
    };
  }

  // Does a stage loaded with build `stage` fit a page loaded with `page`? true / false; null: one of them does not know
  // (a stage from before #262) – the page then looks at what it needs of the stage itself (MovePage.missing).
  function fits(page, stage) { return page && stage ? page === stage : null; }

  // ---------- the note on the page ----------
  const CSS = `.dream-reload{position:fixed;left:12px;bottom:12px;z-index:2147483000;display:flex;gap:8px;align-items:center;
    max-width:min(420px,calc(100vw - 24px));padding:8px 10px;border-radius:10px;background:rgba(20,22,30,.92);color:#eef;
    border:1px solid rgba(160,190,255,.45);font:13px/1.35 system-ui,sans-serif;box-shadow:0 2px 10px rgba(0,0,0,.35)}
    .dream-reload[hidden]{display:none}.dream-reload span{flex:1}
    .dream-reload button{font:inherit;padding:5px 10px;border-radius:7px;border:1px solid rgba(160,190,255,.6);background:#2b3550;color:#fff;cursor:pointer}
    .dream-reload button:hover{background:#3a4870}.dream-reload button:active{background:#22293d}
    .dream-reload button.later{background:transparent;border-color:rgba(255,255,255,.25)}
    .dream-reload button.later:hover{background:rgba(255,255,255,.08)}`;

  function mount(doc, opts) {
    const box = doc.createElement('div');
    box.className = 'dream-reload'; box.hidden = true; box.setAttribute('role', 'status');
    const msg = doc.createElement('span');
    msg.textContent = T('Dream was updated – reload this page so that everything fits.');
    const go = doc.createElement('button'); go.type = 'button'; go.textContent = T('Reload page');
    if (opts.stage) go.title = T('The picture pauses for a moment.');
    const later = doc.createElement('button'); later.type = 'button'; later.className = 'later'; later.textContent = T('Later');
    go.addEventListener('click', opts.reload);
    later.addEventListener('click', opts.later);
    box.append(msg, go, later);
    const style = doc.createElement('style'); style.textContent = CSS;
    let want = false;
    const full = () => !!(opts.stage && doc.fullscreenElement);   // the stage in full screen: the audience's picture
    const paint = () => { box.hidden = !want || full(); };
    const add = () => { doc.head.appendChild(style); doc.body.appendChild(box); };
    if (doc.body) add(); else doc.addEventListener('DOMContentLoaded', add);
    doc.addEventListener('fullscreenchange', paint);
    return { box, show(v) { want = v; paint(); } };
  }

  function start(win, doc) {
    const tag = doc.currentScript, page = (tag && tag.dataset.page) || 'page';
    const manual = /[?&]reload=manual\b/.test(win.location.search);
    const auto = !!(tag && 'auto' in tag.dataset) && !manual;
    let lastHand = Date.now(), note = null, r = null;
    for (const ev of ['pointerdown', 'keydown', 'touchstart', 'wheel']) win.addEventListener(ev, () => { lastHand = Date.now(); }, { passive: true, capture: true });
    const reload = () => win.location.reload();
    r = create({
      ask: () => win.fetch('/build', { cache: 'no-store', credentials: 'same-origin' }).then(res => (res.ok ? res.json() : null)).catch(() => null),
      auto, reload,
      quiet: now => (doc.hidden ? Infinity : now - lastHand),
      show: v => {
        if (!note && v) note = mount(doc, { stage: page === 'stage', reload, later: () => r.later(Date.now()) });
        if (note) note.show(v);
      },
    });
    r.check(Date.now());
    win.setInterval(() => r.tick(Date.now()), 1000);
    doc.addEventListener('visibilitychange', () => { if (!doc.hidden) r.check(Date.now()); });
    win.addEventListener('online', () => r.check(Date.now()));
    return r;
  }

  const api = { create, fits, EVERY, QUIET, SPREAD, LATER };
  if (typeof module === 'object' && module.exports) module.exports = api;
  if (typeof window !== 'undefined' && typeof document !== 'undefined' && document.currentScript) {
    const r = start(window, document);
    Object.defineProperty(api, 'loaded', { get: () => r.loaded });   // the code this page was loaded with
    Object.defineProperty(api, 'stale', { get: () => r.stale });
    api.page = r;
  }
  root.DreamReload = api;
})(typeof window !== 'undefined' ? window : globalThis);
