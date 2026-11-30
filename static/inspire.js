// #291: the inspirations – a word or two (leaves, rainbow) that the dream shows clearly. Pure computation, no DOM: the
// stage weaves them into the prompt it sends, the new panel toggles them, the Node tests ask the same way
// (tests/js/inspire.test.mjs).
//
// - The setting `inspire` holds them as "leaves|rainbow", oldest first; at most MAX – a third pushes the oldest out
//   (settings.py cleans it the same way).
// - The motif stays the one prompt; the stage adds the inspirations to it, strongly weighted: for STRONG_SECS after a
//   word comes in it leads the prompt and is repeated (clearly visible), then it stays woven in at the end. Each change
//   of the woven prompt blends over in the stage's soft prompt fade (static/soft.js), so a word fades in, settles and –
//   tapped again – fades out softly.
// - A word that was already there when the stage started (or a look brought back) is woven in at once, not shown
//   strongly first.
(function (root) {
  'use strict';
  const MAX = 2;
  const STRONG_SECS = 8;
  const DROP = /[\x00-\x1f\x7f<>|,;()[\]{}]/g;

  const word = w => String(w || '').replace(DROP, ' ').split(/\s+/).filter(Boolean).join(' ').slice(0, 32).trim();
  /** "leaves|rainbow" → ['leaves', 'rainbow'] (cleaned, no doubles, the newest MAX) */
  function parse(v) {
    const out = [];
    for (const w of String(v || '').split('|').map(word)) if (w && !out.some(x => x.toLowerCase() === w.toLowerCase())) out.push(w);
    return out.slice(-MAX);
  }
  const join = list => parse((list || []).join('|')).join('|');
  const has = (list, w) => list.some(x => x.toLowerCase() === word(w).toLowerCase());
  /** a tap on a word: off if it is on, else on – a third pushes the oldest out */
  function toggle(v, w) {
    const list = parse(v), x = word(w);
    if (!x) return join(list);
    return has(list, x) ? join(list.filter(y => y.toLowerCase() !== x.toLowerCase())) : join(list.concat(x));
  }

  /** the stage's record of when each word came in: {since: {word: ms}}; fresh: the words just set by someone */
  function track(prev, v, nowMs, fresh) {
    const since = {}, old = (prev && prev.since) || {};
    for (const w of parse(v)) since[w] = w in old ? old[w] : fresh ? nowMs : -Infinity;
    return { since };
  }
  const strong = (t, w, nowMs) => nowMs - t.since[w] < STRONG_SECS * 1000;

  /** what the AI gets: the motif with the inspirations woven in – leading and repeated while strong, at the end after */
  function prompt(motif, t, nowMs) {
    const m = String(motif || '').trim().replace(/[,\s]+$/, ''), words = Object.keys((t && t.since) || {});
    if (!words.length) return m;
    const lead = words.filter(w => strong(t, w, nowMs)), tail = words.filter(w => !strong(t, w, nowMs));
    const parts = [];
    for (const w of lead) parts.push(`${w}, ${w} everywhere`);
    if (m) parts.push(m);
    for (const w of lead) parts.push(w);
    for (const w of tail) parts.push(`with ${w}`, w);
    return parts.join(', ');
  }
  /** each word and whether it is shown strongly right now (the panels' "What the AI gets") */
  const shown = (t, nowMs) => Object.keys((t && t.since) || {}).map(w => ({ word: w, strong: strong(t, w, nowMs) }));

  const api = { MAX, STRONG_SECS, parse, join, toggle, track, prompt, shown };
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.DreamInspire = api;
})(typeof window !== 'undefined' ? window : globalThis);
