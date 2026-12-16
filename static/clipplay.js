/* Dream – the clip deck's player (#329): what the stage does with the input "Video". Pure: it knows the video element
   only by a few of its properties (src, currentTime, duration, paused, loop, playbackRate, play(), pause()) and asks
   the stage through hooks for the rest, so the Node tests (tests/js/clipplay.test.mjs) hand in a fake video.

     const p = DreamClipPlay.create({ video, lib: () => snapshot, switchTo: secs => …, show: () => …, dream: secs => …,
                                      state: st => … });
     p.play(clip, from)   p.toggle()   p.step(±s)   p.seek(s)   p.hold(on)   p.next()   p.prev()   p.stop()
     p.ended()            // the video's "ended" event
     p.settings({ clip_fade, clip_speed, clip_order })   // speed 0 (a still picture) … 2; below MIN_RATE by hand
     p.playUrl(url, title) // a video that is not in the library (from the phone): transport, no list

   switchTo(secs): the stage lays its last picture over the new source and lets it go in `secs` (#211's soft switch –
   the AI dreams on over the change). dream(secs): back into the dream, softly. show(): the input is "Video" now.
   The list a clip plays in is the collection it was started from (`from`: "all", "fav", a collection's id, or
   "world:<name>" – the autopilot's clips of the shown style world); "one" plays the same clip again and again,
   "all" the next of that list, "shuffle" one of it by chance – every change crossfaded live.
   A global `DreamClipPlay`. */
(function (root) {
  'use strict';
  const ORDERS = ['one', 'all', 'shuffle'];

  /** the clips of a list of the library snapshot { clips, favs, colls } */
  function members(lib, key) {
    const clips = (lib && lib.clips) || [];
    if (!key || key === 'all') return clips;
    if (key === 'fav') { const f = new Set(lib.favs || []); return clips.filter(c => !c.temp && f.has(c.id)); }
    if (key.startsWith('world:')) { const w = key.slice(6); return clips.filter(c => !c.temp && c.world === w); }
    const k = (lib.colls || []).find(x => x.id === key);
    if (!k) return [];
    const by = new Map(clips.map(c => [c.id, c]));
    return k.clips.map(id => by.get(id)).filter(Boolean);
  }

  /** the clips whose title or scene text holds every word of `q` */
  function search(list, q) {
    const words = String(q || '').toLowerCase().split(/\s+/).filter(Boolean);
    if (!words.length) return list;
    return list.filter(c => { const t = `${c.title || ''} ${c.text || ''}`.toLowerCase(); return words.every(w => t.includes(w)); });
  }

  /** the clip before (dir -1) or after (+1) `id` in `list`; "shuffle": another one by chance */
  function neighbour(list, id, dir, order, rnd = Math.random) {
    if (!list.length) return null;
    if (order === 'shuffle' && list.length > 1) {
      const others = list.filter(c => c.id !== id);
      return others[Math.floor(rnd() * others.length) % others.length];
    }
    const at = list.findIndex(c => c.id === id);
    if (at < 0) return dir < 0 ? list[list.length - 1] : list[0];
    return list[(at + dir + list.length) % list.length];
  }

  /** what follows when a clip ends: null = the same clip again */
  function after(list, id, order, rnd = Math.random) {
    if (order === 'one' || list.length < 2 || !list.some(c => c.id === id)) return null;
    return neighbour(list, id, 1, order, rnd);
  }

  /** the world the autopilot's clips come from: while two worlds are crossfaded, the one the picture is nearer to */
  function worldOf(st) {
    const s = st || {};
    return String((+s.world_mix >= 0.5 && s.world_to) ? s.world_to : (s.world || 'classic'));
  }

  /** one clip of the shown world, favourites three times as likely (the autopilot); null when there is none */
  function pickWorld(lib, world, rnd = Math.random) {
    const list = members(lib, 'world:' + world);
    if (!list.length) return null;
    const f = new Set((lib && lib.favs) || []);
    const weights = list.map(c => (f.has(c.id) ? 3 : 1));
    let r = rnd() * weights.reduce((a, b) => a + b, 0);
    for (let i = 0; i < list.length; i++) { r -= weights[i]; if (r < 0) return list[i]; }
    return list[list.length - 1];
  }

  /** the speed slider (0…1): mostly slow motion – 0 stands still, finer and finer towards it (squared), 1× at ONE
      (it snaps there), the last fifth up to 2× (owner 2026-12-05) */
  const ONE = 0.8, SNAP = 0.02, FASTEST = 2;
  function speedAt(pos) {
    const x = Math.min(1, Math.max(0, +pos || 0));
    if (Math.abs(x - ONE) <= SNAP) return 1;
    if (x < ONE) return Math.round((x / ONE) ** 2 * 1000) / 1000;
    return Math.round((1 + (x - ONE) / (1 - ONE) * (FASTEST - 1)) * 100) / 100;
  }
  function posOf(speed) {
    const v = Math.min(FASTEST, Math.max(0, +speed || 0));
    return v <= 1 ? ONE * Math.sqrt(v) : ONE + (v - 1) / (FASTEST - 1) * (1 - ONE);
  }
  /** a speed as a page shows it: "1×", "0.25×", "0.05×"; 0 is a still picture */
  function speedText(v, comma) {
    const t = v >= 1 ? String(+(+v).toFixed(2)) : v >= 0.1 ? String(+(+v).toFixed(2)) : String(+(+v).toFixed(3));
    return (comma ? t.replace('.', ',') : t) + '×';
  }
  /* below this the browser does not play a video slower (playbackRate): the player pauses it and moves it on itself,
     picture by picture over currentTime */
  const MIN_RATE = 0.0625, FPS = 24;

  /** a URL the player may load: a path of this Dream only ("/…", never "//…" or another scheme) – else null */
  function sameOrigin(u) {
    return typeof u === 'string' && u.startsWith('/') && !u.startsWith('//') && !u.includes('\\') ? u : null;
  }

  /** seconds as a page shows them: 7.5 → "7.5 s", 75 → "1:15" (the decimal sign is the page's) */
  function fmt(s, comma) {
    if (!(s >= 0)) return '–';
    if (s >= 60) { const m = Math.floor(s / 60), r = Math.floor(s % 60); return `${m}:${String(r).padStart(2, '0')}`; }
    const t = (Math.floor(s * 10) / 10).toFixed(1);
    return (comma ? t.replace('.', ',') : t) + ' s';
  }

  function create(o) {
    const v = o.video;
    let cur = null, from = 'all', held = false, want = false;
    const cfg = { clip_fade: 3, clip_speed: 1, clip_order: 'one' };
    const now = o.now || (() => (typeof performance !== 'undefined' ? performance.now() : Date.now()));
    const every = o.every || ((fn, ms) => { const id = setInterval(fn, ms); return () => clearInterval(id); });
    let crawlStop = null, crawlAt = 0, crawlT = 0;
    const lib = () => (o.lib && o.lib()) || { clips: [] };
    const list = () => members(lib(), from);
    const loopNow = () => !cur || !cur.id || cfg.clip_order === 'one' || after(list(), cur.id, cfg.clip_order) === null;

    function state() {
      return { id: cur ? cur.id || '' : '', title: cur ? cur.title || '' : '', thumb: cur ? cur.thumb || '' : '',
        temp: !!(cur && cur.temp), from, t: cur ? +(v.currentTime || 0).toFixed(2) : 0,
        dur: cur && isFinite(v.duration) ? +(+v.duration).toFixed(2) : (cur && cur.secs) || 0,
        paused: !cur || !want, held, order: cfg.clip_order, speed: cfg.clip_speed };
    }
    const tell = () => o.state && o.state(state());

    /* playing slower than the browser can: the video stands, the player moves it on picture by picture */
    function crawl() {
      const t = now(), dt = Math.max(0, Math.min(1, (t - crawlAt) / 1000)); crawlAt = t;
      crawlT += dt * cfg.clip_speed;
      const end = isFinite(v.duration) ? v.duration : Infinity;
      if (crawlT >= end) {
        if (loopNow()) crawlT = 0;
        else { stopCrawl(); ended(); return; }
      }
      const frame = Math.floor(crawlT * FPS) / FPS;
      if (Math.abs((v.currentTime || 0) - frame) >= 1 / FPS / 2) v.currentTime = frame;
    }
    function stopCrawl() { if (crawlStop) { crawlStop(); crawlStop = null; } }
    /** the video does what is wanted: playing at the speed, slower than the browser by hand, standing */
    function apply() {
      if (!cur || held || !want || cfg.clip_speed <= 0) { stopCrawl(); if (!v.paused) v.pause(); return; }
      if (cfg.clip_speed >= MIN_RATE) {
        stopCrawl(); v.playbackRate = cfg.clip_speed;
        if (v.paused) { const p = v.play(); if (p && p.catch) p.catch(() => {}); }
        return;
      }
      if (!v.paused) v.pause();
      if (!crawlStop) { crawlAt = now(); crawlT = v.currentTime || 0; crawlStop = every(crawl, 40); }
    }

    function start(clip, src) {
      const url = sameOrigin(clip.url);
      if (!url) return;                                // only Dream's own files play
      if (o.switchTo) o.switchTo(cfg.clip_fade);
      stopCrawl();
      cur = clip; held = false; want = true;
      v.src = url;
      v.loop = loopNow();
      v.playbackRate = Math.max(MIN_RATE, cfg.clip_speed);
      apply();
      if (o.show) o.show(src);
      tell();
    }
    function play(clip, key) {
      if (!clip || !clip.url) return;
      from = key || 'all';
      start(clip, 'library');
    }
    function playUrl(url, title) {                   // a video that is not in the library: no list, a loop
      from = 'all';
      start({ id: '', url, title: title || '' }, 'other');
    }
    function go(dir) {
      if (!cur || !cur.id) return;
      const n = neighbour(list(), cur.id, dir, cfg.clip_order);
      if (n) start(n, 'library');
    }
    function ended() {
      if (!cur) return;
      const n = cur.id ? after(list(), cur.id, cfg.clip_order) : null;
      if (n) start(n, 'library');
      else { v.currentTime = 0; crawlT = 0; apply(); tell(); }
    }
    function toggle() {
      if (!cur) return;
      want = !want; apply(); tell();
    }
    const clampT = t => Math.max(0, Math.min(isFinite(v.duration) ? v.duration : t, t));
    function seek(t) { if (cur && isFinite(+t)) { v.currentTime = clampT(+t); crawlT = v.currentTime; tell(); } }
    function step(d) { if (cur) seek((v.currentTime || 0) + (+d || 0)); }
    function hold(on) {                              // the position slider held: the video stands still
      if (!cur || !!on === held) return;
      held = !!on;
      if (!held) { crawlT = v.currentTime || 0; crawlAt = now(); }
      apply(); tell();
    }
    function stop() {                                // ☾ back into the dream
      if (!cur) { if (o.dream) o.dream(cfg.clip_fade); return; }
      stopCrawl(); cur = null; held = false; want = false;
      if (o.dream) o.dream(cfg.clip_fade);
      tell();
    }
    function settings(s) {
      for (const k of Object.keys(cfg)) if (s && k in s) cfg[k] = s[k];
      if (!ORDERS.includes(cfg.clip_order)) cfg.clip_order = 'one';
      const sp = +cfg.clip_speed;
      cfg.clip_speed = Math.min(FASTEST, Math.max(0, isFinite(sp) ? sp : 1));
      cfg.clip_fade = Math.min(6, Math.max(0, +cfg.clip_fade || 0));
      if (cur) { v.loop = loopNow(); apply(); }
      tell();
    }
    /** the library changed: a kept clip has a new id; a clip that left it is no longer current */
    function libraryChanged(kept) {
      if (cur && kept && cur.id === kept.from) {
        const c = (lib().clips || []).find(x => x.id === kept.to);
        cur = c ? { ...c } : { ...cur, id: kept.to, temp: false };
      }
      if (cur) v.loop = loopNow();
      tell();
    }
    /** the stage took the video away (✕, another input, a deletion): nothing plays */
    function cleared() { stopCrawl(); if (cur) { cur = null; held = false; want = false; tell(); } }
    /** a command from Dream Control: { op, … } */
    function command(a) {
      if (!a || typeof a !== 'object') return;
      if (a.op === 'play') { const c = (lib().clips || []).find(x => x.id === a.id); if (c) play(c, typeof a.from === 'string' ? a.from : 'all'); }
      else if (a.op === 'toggle') toggle();
      else if (a.op === 'next') go(1);
      else if (a.op === 'prev') go(-1);
      else if (a.op === 'step') step(a.d);
      else if (a.op === 'seek') seek(a.t);
      else if (a.op === 'hold') hold(!!a.on);
      else if (a.op === 'stop') stop();
    }
    return { play, playUrl, toggle, step, seek, hold, stop, ended, settings, command, libraryChanged, cleared, state,
      next: () => go(1), prev: () => go(-1), get current() { return cur; } };
  }

  const api = { ORDERS, members, search, neighbour, after, worldOf, pickWorld, fmt, speedAt, posOf, speedText, MIN_RATE, sameOrigin, create };
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.DreamClipPlay = api;
})(typeof window !== 'undefined' ? window : globalThis);
