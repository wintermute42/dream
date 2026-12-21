/* Dream – the status row (#358): every state that matters during a show is one symbol at a fixed place of fixed width,
   in the old panel (index.html), the new panel (console.html) and Dream Control (remote.html) alike. Off is dimmed,
   on is coloured, a warning is amber and an error red; the words stand only in the tooltip, on a tap (or Enter) and
   for screen readers. The row never changes its height or width, however many states are on, and nothing in it is
   cut off. A short event ("Reset", "The dream starts anew") shows for a moment as a note laid over the row: it moves
   nothing.

     const bar = DreamStatus.mount(box, { only: ['pause', 'auto', …] });   // a page draws the slots it knows
     bar.show([['pause', 'warn', '⏸ Pause'], ['music', 'on', '♪ Music'], …]); // [slot, level, text, icon?] each
     bar.say('↺ The dream starts anew', 3000);                               // a short event over the row
     bar.pulse('music');                                                      // the beat: the note blinks once

   `view` is pure (tests/js/statusbar.test.mjs): several items of one slot become one symbol – the strongest level, the
   texts joined. The styles are statusbar.css. A global `DreamStatus`. */
(function (root) {
  'use strict';
  const T = (text, vars) => (root.I18N ? root.I18N.t(text, vars) : vars ? text.replace(/\{(\w+)\}/g, (m, k) => (k in vars ? vars[k] : m)) : text);
  // the slots in their order: id, symbol, what the slot says while it is off
  const SLOTS = [
    ['pause', '⏸', () => T('Dream runs')],
    ['compute', '💻', () => T('Computing now: Mac')],
    ['model', '⏳', () => T('Image model ready')],
    ['auto', '🤖', () => T('Autopilot off')],
    ['playlist', '▶', () => T('No playlist')],
    ['music', '♪', () => T('Music reaction off')],
    ['move', '🕺', () => T('Movement off')],
    ['relieve', '🐢', () => T('Nothing relieved')],
    ['rec', '●', () => T('No recording')],
    ['master', '■', () => T('Master brightness 100 %')],
    ['output', '⧉', () => T('The outputs show this stage')],
    ['devices', '🎛', () => T('No controller connected')],
    ['phone', '📱', () => T('No phone lends its camera or motion')],
  ];
  const IDS = SLOTS.map(s => s[0]);
  const LEVELS = ['off', 'on', 'warn', 'err'];
  const rank = l => Math.max(0, LEVELS.indexOf(l));

  // items → one entry per slot of `only` (all slots if not given), in the slots' order:
  // { id, icon, level, text } – the strongest level wins, its icon (if an item names one), every text joined
  function view(items, only) {
    const want = (only && only.length ? only : IDS).filter(id => IDS.includes(id));
    const by = new Map(want.map(id => [id, []]));
    for (const it of items || []) if (it && by.has(it[0]) && it[2]) by.get(it[0]).push(it);
    return SLOTS.filter(s => by.has(s[0])).map(([id, icon, off]) => {
      const got = by.get(id);
      if (!got.length) return { id, icon, level: 'off', text: off() };
      const top = got.reduce((a, b) => (rank(b[1]) > rank(a[1]) ? b : a));
      const level = LEVELS.includes(top[1]) ? top[1] : 'on';   // an item without a known level is simply "on"
      return { id, icon: top[3] || icon, level, text: [...new Set(got.map(g => g[2]))].join(' · ') };
    });
  }

  function mount(box, opts = {}) {
    const doc = box.ownerDocument, only = opts.only;
    box.classList.add('dstatus');
    box.textContent = '';
    const row = doc.createElement('div'), note = doc.createElement('div');
    row.className = 'ds-row'; row.setAttribute('role', 'list');
    note.className = 'ds-note'; note.setAttribute('role', 'status'); note.setAttribute('aria-live', 'polite');
    box.append(row, note);
    const cells = new Map();
    for (const e of view([], only)) {
      const c = doc.createElement('span');
      c.className = 'ds-i off'; c.dataset.slot = e.id; c.tabIndex = 0; c.setAttribute('role', 'listitem');
      const g = doc.createElement('b'); g.setAttribute('aria-hidden', 'true'); c.append(g);
      // a tap (or Enter) says the words of the symbol as a short note
      const tell = () => say(c.title, 4000);
      c.addEventListener('click', tell);
      c.addEventListener('keydown', ev => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); tell(); } });
      row.append(c); cells.set(e.id, c);
    }
    let noteTimer = 0;
    function say(text, ms = 3000) {
      clearTimeout(noteTimer);
      note.textContent = text || ''; note.title = text || '';
      note.classList.toggle('on', !!text);
      if (text) noteTimer = setTimeout(() => note.classList.remove('on'), ms);
    }
    function show(items) {
      for (const e of view(items, only)) {
        const c = cells.get(e.id);
        if (!c) continue;
        const cls = 'ds-i ' + e.level + (c.classList.contains('beat') ? ' beat' : '');
        if (c.className !== cls) c.className = cls;
        if (c.firstChild.textContent !== e.icon) c.firstChild.textContent = e.icon;
        if (c.title !== e.text) { c.title = e.text; c.setAttribute('aria-label', e.text); }
      }
    }
    function pulse(id) {
      const c = cells.get(id);
      if (!c) return;
      c.classList.remove('beat'); void c.offsetWidth; c.classList.add('beat');
    }
    show([]);
    return { show, say, pulse, cell: id => cells.get(id) };
  }

  root.DreamStatus = { SLOTS: IDS, LEVELS, view, mount };
})(typeof window !== 'undefined' ? window : globalThis);
