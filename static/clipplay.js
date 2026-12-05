/* Dream – the clip deck's player (#329): what the stage does with the input "Video". Pure: it knows the video element
   only by a few of its properties (src, currentTime, duration, paused, loop, playbackRate, play(), pause()) and asks
   the stage through hooks for the rest, so the Node tests (tests/js/clipplay.test.mjs) hand in a fake video.

     const p = DreamClipPlay.create({ video, lib: () => snapshot, switchTo: secs => …, show: () => …, dream: secs => …,
                                      state: st => … });
     p.play(clip, from)   p.toggle()   p.step(±s)   p.seek(s)   p.hold(on)   p.next()   p.prev()   p.stop()
     p.ended()            // the video's "ended" event
     p.settings({ clip_fade, clip_speed, clip_order })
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

  /** seconds as a page shows them: 7.5 → "7.5 s", 75 → "1:15" (the decimal sign is the page's) */
  function fmt(s, comma) {
    if (!(s >= 0)) return '–';
    if (s >= 60) { const m = Math.floor(s / 60), r = Math.floor(s % 60); return `${m}:${String(r).padStart(2, '0')}`; }
    const t = (Math.floor(s * 10) / 10).toFixed(1);
    return (comma ? t.replace('.', ',') : t) + ' s';
  }

  function create(o) {
    const v = o.video;
    let cur = null, from = 'all', held = false, wasPlaying = false;
    const cfg = { clip_fade: 3, clip_speed: 1, clip_order: 'all' };
    const lib = () => (o.lib && o.lib()) || { clips: [] };
    const list = () => members(lib(), from);
    const loopNow = () => !cur || !cur.id || cfg.clip_order === 'one' || after(list(), cur.id, cfg.clip_order) === null;

    function state() {
      return { id: cur ? cur.id || '' : '', title: cur ? cur.title || '' : '', thumb: cur ? cur.thumb || '' : '',
        temp: !!(cur && cur.temp), from, t: cur ? +(v.currentTime || 0).toFixed(2) : 0,
        dur: cur && isFinite(v.duration) ? +(+v.duration).toFixed(2) : (cur && cur.secs) || 0,
        paused: !cur || (v.paused && !held) || (held && !wasPlaying), held, order: cfg.clip_order, speed: cfg.clip_speed };
    }
    const tell = () => o.state && o.state(state());

    function start(clip, src) {
      if (o.switchTo) o.switchTo(cfg.clip_fade);
      cur = clip; held = false;
      v.src = clip.url;
      v.loop = loopNow();
      v.playbackRate = cfg.clip_speed;
      const p = v.play(); if (p && p.catch) p.catch(() => {});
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
      else { v.currentTime = 0; const p = v.play(); if (p && p.catch) p.catch(() => {}); tell(); }
    }
    function toggle() {
      if (!cur) return;
      if (held) { wasPlaying = !wasPlaying; tell(); return; }
      if (v.paused) { const p = v.play(); if (p && p.catch) p.catch(() => {}); } else v.pause();
      tell();
    }
    const clampT = t => Math.max(0, Math.min(isFinite(v.duration) ? v.duration : t, t));
    function seek(t) { if (cur && isFinite(+t)) { v.currentTime = clampT(+t); tell(); } }
    function step(d) { if (cur) seek((v.currentTime || 0) + (+d || 0)); }
    function hold(on) {                              // the position slider held: the video stands still
      if (!cur || !!on === held) return;
      if (on) { wasPlaying = !v.paused; held = true; v.pause(); }
      else { held = false; if (wasPlaying) { const p = v.play(); if (p && p.catch) p.catch(() => {}); } }
      tell();
    }
    function stop() {                                // ☾ back into the dream
      if (!cur) { if (o.dream) o.dream(cfg.clip_fade); return; }
      cur = null; held = false;
      if (o.dream) o.dream(cfg.clip_fade);
      tell();
    }
    function settings(s) {
      for (const k of Object.keys(cfg)) if (s && k in s) cfg[k] = s[k];
      if (!ORDERS.includes(cfg.clip_order)) cfg.clip_order = 'all';
      cfg.clip_speed = Math.min(2, Math.max(0.25, +cfg.clip_speed || 1));
      cfg.clip_fade = Math.min(6, Math.max(0, +cfg.clip_fade || 0));
      if (cur) { v.playbackRate = cfg.clip_speed; v.loop = loopNow(); }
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
    function cleared() { if (cur) { cur = null; held = false; tell(); } }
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

  const api = { ORDERS, members, search, neighbour, after, pickWorld, fmt, create };
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.DreamClipPlay = api;
})(typeof window !== 'undefined' ? window : globalThis);
