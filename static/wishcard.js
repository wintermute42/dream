/* Dream – the Claude field (#296, #307), in the panel and in Dream Control: a line to type (or, in the panel, hold 🎙
   and speak) a wish, a new motif or a problem. For a wish Claude sets the settings (wish.py), one sentence comes back
   with what changed – a chip per setting, an arrow up or down – and "Undo" brings the values from before; a new motif
   also paints a fresh picture. For a problem ("it stutters") a lamp and one line: what is wrong → what to do. Without
   Claude the words become the prompt, or the rules answer a problem. #308: a question is answered from the README
   with the section's name; what Dream can do itself is offered as chips and one "Do that" (settings over the control
   line, a page of this Mac through `open` – Dream Control passes none, so it offers settings only). Without Claude the
   line names the sections that may tell.

     const card = WishCard.mount({ el: id => element, send: msg => …, open: page => … });
     card.show(wish);          // {"wish": …} of Dream
     card.ask(text);           // send a wish (the panel's voice)

   `say`, `chips` and `lamp` are pure (tests/js/wishcard.test.mjs). A global `WishCard`. */
(function (root) {
  'use strict';
  const T = (text, vars) => (root.I18N ? root.I18N.t(text, vars) : vars ? text.replace(/\{(\w+)\}/g, (m, k) => (k in vars ? vars[k] : m)) : text);
  const pick = (table, key, otherwise = '') => { const f = table.get(key); return typeof f === 'function' ? f() : otherwise; };
  const NAMES = new Map([
    ['prompt', () => T('Prompt')], ['strength', () => T('Transformation')], ['mix', () => T('Source mix')],
    ['zoom', () => T('Zoom')], ['rot', () => T('Rotation')], ['hue', () => T('Colour drift')], ['drift', () => T('Drift')],
    ['drift_prompt', () => T('Prompt drift')], ['smooth', () => T('Smoothing')], ['morph', () => T('Morph')],
    ['flow', () => T('Shape flow')], ['sens', () => T('Music sensitivity')], ['music_pattern', () => T('Music pattern')],
    ['motion_sens', () => T('Movement sensitivity')], ['fx', () => T('Effects')], ['fx_amt', () => T('Effect strength')],
    ['fx_beat', () => T('Effects on the beat')], ['style', () => T('Style')], ['style_amt', () => T('Style strength')],
    ['world', () => T('Style world')], ['world_to', () => T('Crossfade to')], ['world_mix', () => T('Crossfade')],
    ['master', () => T('Master brightness')], ['mode', () => T('Input')], ['running', () => T('Running')],
    ['quality', () => T('Quality')], ['aspect', () => T('Format')], ['music', () => T('Music')],
    ['move_mode', () => T('Movement')], ['clutch', () => T('Clutch')], ['auto', () => T('Autopilot')],
    ['auto_level', () => T('Liveliness')], ['wled', () => T('LED chain')], ['hue_lamps', () => T('Hue lamps')],
    ['syphon', () => T('Syphon')], ['interval', () => T('Scene every')], ['shuffle', () => T('Random')]]);
  const WHY = new Map([
    ['off', () => T('Claude is switched off')], ['noauth', () => T('Claude is not signed in')],
    ['offline', () => T('Claude cannot be reached')], ['budget', () => T('the Claude budget is spent')],
    ['busy', () => T('Claude is busy')], ['local', () => T('Words only on this Mac')]]);

  // the status line: what happened to the last wish (and what words may not change, so it never claims more)
  function say(w) {
    const s = w || {};
    const line = said(s);
    const no = Array.isArray(s.refused) && s.refused.length ? s.refused.map(k => pick(NAMES, k, k)).join(', ') : '';
    const held = Array.isArray(s.held) && s.held.length ? s.held.map(k => pick(NAMES, k, k)).join(', ') : '';
    const out = no ? (line ? line + ' ' : '') + T('Not possible by words: {k}.', { k: no }) : line;
    return held ? (out ? out + ' ' : '') + T('Left as it is: {k} – pause and blackout stay your buttons.', { k: held }) : out;
  }
  function said(s) {
    if (s.st === 'working') return T('Claude is on it …');
    if (s.st === 'done') return (s.said || T('Done.')) + (s.picture ? ' ' + T('A fresh picture is being painted …') : '');
    if (s.st === 'diagnose') return s.said + (s.do ? ' → ' + s.do : '');
    if (s.st === 'rules') return s.said + (s.do ? ' → ' + s.do : '') + ' ' + T('(by rules – without Claude)');
    if (s.st === 'answer') return s.said + (s.section ? ' ' + T('More in the manual: “{s}”.', { s: s.section }) : '');
    if (s.st === 'hint') {
      const why = pick(WHY, s.error, T('Without Claude'));
      return why.charAt(0).toUpperCase() + why.slice(1) + ' – ' + (s.section ? T('perhaps in the manual: “{s}”.', { s: s.section })
        : T('the manual has no section that fits.'));
    }
    if (s.st === 'nothing') return s.said || T('Nothing changed.');
    if (s.st === 'undone') return T('Undone – everything as before.');
    if (s.st === 'fallback') {
      const why = pick(WHY, s.error, T('Without Claude'));
      return T('{why} – your words became the prompt.', { why: why.charAt(0).toUpperCase() + why.slice(1) });
    }
    return '';
  }

  const short = v => (typeof v === 'number' ? String(+v.toFixed(3)) : typeof v === 'boolean' ? (v ? T('on') : T('off'))
    : v === '' ? '–' : String(v).length > 40 ? String(v).slice(0, 39) + '…' : String(v));

  // a chip per changed setting: its name, from → to, and which way a number went
  function chips(w) {
    const src = w && w.st === 'answer' ? (w.offer || {}).changes : w && w.changes;   // an answer: what "Do that" would set
    const list = Array.isArray(src) ? src : [];
    return list.filter(c => Array.isArray(c) && c.length === 3).map(([key, from, to]) => ({
      key, name: pick(NAMES, key, key), from: short(from), to: short(to),
      dir: typeof from === 'number' && typeof to === 'number' ? (to > from ? 'up' : to < from ? 'down' : 'same') : 'set' }));
  }

  // the lamp beside the line: only for an answer to a problem (ok green, tight yellow, bad red)
  const lamp = w => ({ ok: 'on', tight: 'wait', bad: 'bad' }[(w || {}).level] || 'off');

  // what "Do that" under an answer does here: the settings it offers, and a page – only where the page can open one
  function offer(w, canOpen) {
    const o = (w && w.st === 'answer' && w.offer) || {};
    const changes = Array.isArray(o.changes) && o.changes.length > 0;
    const page = canOpen && typeof o.open === 'string' && o.open ? o.open : '';
    return changes || page ? { changes, page } : null;
  }

  function mount({ el, send, open }) {
    let now = {};
    const ask = text => { const t = String(text || '').trim(); if (!t) return; send({ wish: t }); show({ ...now, st: 'working', changes: [] }); };
    function show(w) {
      now = w || {};
      const stat = el('wishsay');
      if (stat) stat.textContent = say(now);
      const box = el('wishchanges');
      if (box) {
        box.replaceChildren();
        for (const c of chips(now)) {
          const d = document.createElement('span');
          d.className = 'wishchip ' + c.dir;
          d.textContent = (c.dir === 'up' ? '▲ ' : c.dir === 'down' ? '▼ ' : '') + c.name + ': ' + c.from + ' → ' + c.to;
          d.title = d.textContent;
          box.append(d);
        }
      }
      const lampEl = el('wishlamp');
      if (lampEl) { lampEl.hidden = !now.level; lampEl.dataset.st = lamp(now); }
      if (el('wishundo')) el('wishundo').disabled = !now.undo;
      const can = offer(now, !!open);
      if (el('wishdo')) el('wishdo').hidden = !can;
      if (el('wishgo')) el('wishgo').disabled = now.st === 'working';
    }
    const text = el('wishtext');
    if (el('wishgo')) el('wishgo').onclick = () => ask(text && text.value);
    if (text) text.addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); ask(text.value); } });
    if (el('wishundo')) el('wishundo').onclick = () => send({ wish_undo: true });
    if (el('wishdo')) el('wishdo').onclick = () => {
      const can = offer(now, !!open);
      if (!can) return;
      if (can.page) open(can.page);
      if (can.changes) send({ wish_do: true });
      show({ ...now, offer: {} });
    };
    show({});
    return { show, ask };
  }

  const api = { say, chips, lamp, offer, mount };
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.WishCard = api;
})(typeof window !== 'undefined' ? window : globalThis);
