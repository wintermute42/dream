/* Dream – the clip deck (#329): the small player of the input "Video" in the card "Input" (the panel and Dream Control
   alike) and the library as a window over the page. Drawn whole by this file into the element the page gives it:

     const deck = DreamClipDeck.mount(box, { send: (op, arg) => …, set: (key, value) => …, make: () => …, finder: true });
     deck.state(st)        // what plays now (DreamClipPlay's state – on the Mac from the player, on the phone from the stage)
     deck.settings(s)      // clip_fade, clip_speed, clip_order
     deck.changed(extra)   // {"library": …}: the clips changed – fetched anew
     deck.lib()            // the library as last fetched ({ clips, favs, colls })
     deck.open()           // the library window
     deck.making(text, busy)   // ✨ a clip is being made: how far it is, in the mini player

   The mini player: picture, title, the list and its order, progress, ⏮ ⏯ ⏭ (▶ with nothing running plays straight
   from the library), the order (🔂 🔁 🔀), every clip in one list to pick from, "🎞 Library …", ✨ a clip from the dream
   (how far it is shows here), ☾ back into the dream. The window (a tap outside it or Esc closes it): search, the
   collections ("All clips", "⭐ Favourites", the owner's own), the list – a small picture per clip that moves only while
   the pointer is on it –, ⭐, ＋ (collections, Finder, delete), 💾 keep for the clips made from the dream (⌛ until then),
   and the whole transport: position (held, the video stands still), ±2 s, speed, crossfade.
   The player itself is DreamClipPlay (clipplay.js); the server's part is library.py. A global `DreamClipDeck`. */
(function (root) {
  'use strict';
  const T = (text, vars) => (root.I18N ? root.I18N.t(text, vars) : vars ? text.replace(/\{(\w+)\}/g, (m, k) => (k in vars ? vars[k] : m)) : text);
  const P = root.DreamClipPlay || (typeof require === 'function' ? require('./clipplay.js') : null);
  const ORDER = { one: { icon: '🔂', name: () => T('One clip in a loop') }, all: { icon: '🔁', name: () => T('All of the list in turn') },
    shuffle: { icon: '🔀', name: () => T('By chance from the list') } };
  const comma = () => (root.I18N && root.I18N.lang && root.I18N.lang !== 'en');
  const num = v => (comma() ? String(v).replace('.', ',') : String(v));

  /** the name of a list: "All clips", "⭐ Favourites", a collection's, a style world's (the autopilot's) */
  function listName(lib, key) {
    if (!key || key === 'all') return T('All clips');
    if (key === 'fav') return '⭐ ' + T('Favourites');
    if (key.startsWith('world:')) return T('Clips of the world');
    const k = ((lib && lib.colls) || []).find(x => x.id === key);
    return k ? k.name : T('All clips');
  }

  const SVG = {
    prev: 'M6 5h2v14H6zM20 5v14L9 12z', next: 'M16 5h2v14h-2zM4 5v14l11-7z', play: 'M7 5v14l12-7z',
    pause: 'M6 5h4v14H6zM14 5h4v14h-4z', back: 'M11 6v12l-8-6zM20 6v12l-8-6z', fwd: 'M4 6v12l8-6zM13 6v12l8-6z',
    star: 'M12 3.5l2.6 5.3 5.8.8-4.2 4.1 1 5.8-5.2-2.7-5.2 2.7 1-5.8-4.2-4.1 5.8-.8z',
    glass: 'M7 3h10M7 21h10M8 3c0 5 8 5 8 9s-8 4-8 9M16 3c0 5-8 5-8 9s8 4 8 9'
  };
  const NS = 'http://www.w3.org/2000/svg';
  function icon(name, filled = true) {
    const s = document.createElementNS(NS, 'svg'); s.setAttribute('viewBox', '0 0 24 24'); s.setAttribute('aria-hidden', 'true');
    const p = document.createElementNS(NS, 'path'); p.setAttribute('d', SVG[name]);
    if (!filled) { p.setAttribute('fill', 'none'); p.setAttribute('stroke', 'currentColor'); p.setAttribute('stroke-width', '1.7');
      p.setAttribute('stroke-linecap', 'round'); p.setAttribute('stroke-linejoin', 'round'); }
    s.append(p); return s;
  }

  function mount(box, opts = {}) {
    const send = opts.send || (() => {}), set = opts.set || (() => {});
    const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
    const button = (content, tip, onclick, cls = '') => {
      const b = el('button', cls); b.type = 'button';
      if (typeof content === 'string') b.textContent = content; else if (content) b.append(content);
      if (tip) { b.title = tip; b.setAttribute('aria-label', tip); }
      if (onclick) b.onclick = onclick;
      return b;
    };
    const post = async (path, body) => {
      try {
        const r = await fetch(path, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body || {}) });
        const j = await r.json().catch(() => ({}));
        if (!r.ok) { note(j.error === 'gone' ? T('No longer there.') : T('Did not work.')); return null; }
        return j;
      } catch (e) { note(T('Dream cannot be reached.')); return null; }
    };
    let lib = { clips: [], favs: [], colls: [] }, cfg = { clip_fade: 3, clip_speed: 1, clip_order: 'one' };
    let view = 'all', query = '', menuFor = null, dragging = false;
    let now = { id: '', title: '', paused: true, t: 0, dur: 0, from: 'all' };

    /* the speed (owner 2026-12-05): one slider without steps, mostly slow motion – far left a still picture, finer and
       finer towards it, 1× at four fifths (it snaps there), the last fifth up to 2×; the same in the mini player and
       the window */
    const speeds = [];
    function speedSlider(cls) {
      const wrap = el('label', 'cdspeed ' + (cls || '')); wrap.title = T('Speed: far left a still picture, slow motion finer and finer, 1× at the mark, up to 2×');
      const inp = el('input'); inp.type = 'range'; inp.min = '0'; inp.max = '1000'; inp.step = '1';
      inp.setAttribute('aria-label', T('Speed'));
      const marks = el('datalist'); marks.id = 'cdspeedmarks' + Math.random().toString(36).slice(2, 8);
      const one = el('option'); one.value = String(Math.round(P.posOf(1) * 1000)); marks.append(one);
      inp.setAttribute('list', marks.id);
      const val = el('span', 'cdtime cdspeedval');
      let at = 0, timer = 0;
      const out = () => { const v = P.speedAt(+inp.value / 1000); cfg.clip_speed = v; at = Date.now(); set('clip_speed', v); paintSpeed(inp); };
      inp.addEventListener('input', () => {
        val.textContent = speedLabel(P.speedAt(+inp.value / 1000));
        clearTimeout(timer);
        if (Date.now() - at > 80) out(); else timer = setTimeout(out, 80);
      });
      inp.addEventListener('dblclick', () => { inp.value = String(Math.round(P.posOf(1) * 1000)); out(); });
      wrap.append(el('span', 'cdspeedicon', '🐢'), inp, val, marks);
      speeds.push([inp, val]);
      return wrap;
    }
    const speedLabel = v => (v <= 0 ? T('Still') : P.speedText(v, comma()));
    function paintSpeed(except) {
      for (const [inp, val] of speeds) {
        if (inp !== except && document.activeElement !== inp) inp.value = String(Math.round(P.posOf(cfg.clip_speed) * 1000));
        val.textContent = speedLabel(cfg.clip_speed);
      }
    }

    // ---- the mini player ----
    box.classList.add('cd'); box.textContent = '';
    const mini = el('div', 'cdmini');
    const mThumb = el('div', 'cdthumb');
    const mText = el('div', 'cdtext');
    const mTitle = el('div', 'cdtitle'), mSub = el('div', 'cdsub'), mBar = el('div', 'cdbar'), mFill = el('i');
    mBar.append(mFill); mText.append(mTitle, mSub, mBar);
    const mPrev = button(icon('prev'), T('Previous clip'), () => send('prev'), 'cdsq');
    // ▶ with nothing running plays straight from the library: the list last played, its first clip (by chance with 🔀)
    const mPlay = button(icon('play'), T('Play'), () => { if (running()) send('toggle'); else playFrom(lastList()); }, 'cdsq cdmain');
    const mNext = button(icon('next'), T('Next clip'), () => send('next'), 'cdsq');
    const mOrder = button('', '', () => { const o = P.ORDERS[(P.ORDERS.indexOf(cfg.clip_order) + 1) % 3]; set('clip_order', o); settings({ clip_order: o }); }, 'cdsq cdorder');
    mini.append(mThumb, mText, mPrev, mPlay, mNext, mOrder);
    // every clip of the library, by its lists: picking one plays it, without the window
    const mPick = el('select', 'cdpick'); mPick.setAttribute('aria-label', T('Play a clip from the library')); mPick.title = T('Play a clip from the library');
    mPick.onchange = () => { const i = mPick.value.indexOf('|'); if (i > 0) send('play', { from: mPick.value.slice(0, i), id: mPick.value.slice(i + 1) }); };
    const row = el('div', 'cdrow');
    const bLib = button('🎞 ' + T('Library …'), T('All clips: search, collections, favourites'), () => open(), 'cdwide');
    const bMake = button('✨ ' + T('Clip from the dream'), T('A short clip from the running dream – temporary until you keep it'), () => opts.make && opts.make(), 'cdwide');
    const bDream = button('☾', T('Back into the dream: the video ends, softly'), () => send('stop'), 'cdsq');
    // 💾 the clip just made stays: into the library for good (greyed while nothing temporary runs)
    const bKeep = button('💾', '', async () => { const id = now.id; if (!bKeep.disabled && id && await post('/library/keep', { id })) { note(T('Kept in the library.')); fetchLib(); } }, 'cdsq');
    row.append(bLib, bMake, bKeep, bDream);
    const noteLine = el('div', 'cdnote'); noteLine.setAttribute('role', 'status'); noteLine.setAttribute('aria-live', 'polite');
    box.append(mini, mPick, speedSlider('cdminispeed'), row, noteLine);
    let noteTimer = 0;
    function note(text) { noteLine.textContent = text; clearTimeout(noteTimer); noteTimer = setTimeout(() => { noteLine.textContent = ''; }, 6000); }
    /** a clip is being made (✨): how far it is stays in the mini player until it is done; no second one meanwhile */
    function making(text, busy) {
      bMake.disabled = !!busy; box.classList.toggle('cdmaking', !!busy);
      clearTimeout(noteTimer); noteLine.textContent = text || '';
      if (!busy) noteTimer = setTimeout(() => { noteLine.textContent = ''; }, 8000);
    }
    const running = () => !!(now.title || now.dur);
    const lastList = () => (now.from && P.members(lib, now.from).length ? now.from : 'all');
    function playFrom(key) {
      const clips = P.members(lib, key);
      if (!clips.length) return;
      send('play', { id: (cfg.clip_order === 'shuffle' ? clips[Math.floor(Math.random() * clips.length)] : clips[0]).id, from: key });
    }
    let pickSig = '';
    function paintPick() {
      const groups = [['all', T('All clips'), lib.clips || []], ['fav', '⭐ ' + T('Favourites'), P.members(lib, 'fav')],
        ...(lib.colls || []).map(k => [k.id, k.name, P.members(lib, k.id)])].filter(g => g[2].length);
      const sig = JSON.stringify(groups.map(g => [g[0], g[1], g[2].map(c => [c.id, c.title, !!c.temp])]));
      if (sig !== pickSig) {
        pickSig = sig; mPick.textContent = '';
        const first = el('option', '', groups.length ? '▶ ' + T('Play a clip from the library …') : T('The library is empty – make a clip with ✨')); first.value = '';
        mPick.append(first);
        for (const [key, name, clips] of groups) {
          const g = el('optgroup'); g.label = name;
          for (const c of clips) { const o = el('option', '', (c.temp ? '⌛ ' : '') + (c.title || c.id)); o.value = key + '|' + c.id; g.append(o); }
          mPick.append(g);
        }
        mPick.disabled = !groups.length;
      }
      const cur = now.id ? (now.from || 'all') + '|' + now.id : '';
      if (document.activeElement !== mPick) mPick.value = [...mPick.options].some(o => o.value === cur) ? cur : now.id && [...mPick.options].some(o => o.value === 'all|' + now.id) ? 'all|' + now.id : '';
    }

    // ---- the library window ----
    const veil = el('div', 'cdveil'); veil.hidden = true;
    const dlg = el('div', 'cddlg'); dlg.setAttribute('role', 'dialog'); dlg.setAttribute('aria-modal', 'true'); dlg.setAttribute('aria-label', T('Library'));
    const head = el('div', 'cdhead');
    const hTitle = el('h2', 'cdh'); const hCount = el('span', 'cdcount');
    const qBox = el('input', 'cdq'); qBox.type = 'search'; qBox.placeholder = T('Search …'); qBox.setAttribute('aria-label', T('Search the clips'));
    qBox.oninput = () => { query = qBox.value; paintList(); };
    // ▶ the whole list in turn (owner 2026-12-05): the first clip – by chance with 🔀 – and 🔂 becomes 🔁
    const hPlay = button('▶ ' + T('Play'), '', () => playList(view), 'cdtext cdmain');
    head.append(hTitle, hPlay, qBox);
    if (opts.finder) head.append(button('📂 ' + T('Folder'), T('The library folder in the Finder: every video you put there is in this list'), () => post('/library/folder'), 'cdtext'));
    head.append(button('✕', T('Close'), () => close(), 'cdsq'));
    const body = el('div', 'cdbody');
    const side = el('div', 'cdside'), list = el('div', 'cdlist');
    const selBar = el('div', 'cdselbar');
    const listBox = el('div', 'cdlistbox'); listBox.append(selBar, list);
    body.append(side, listBox);
    /* the selection: ⌘/Ctrl-click one, ⇧-click a range, ⌘A all shown (the search's result), a long press on a tablet
       starts it (then a tap adds or takes away); a plain click still plays. Clips from the dream (temporary) are not
       selected: they are no files yet. */
    const sel = new Set(); let anchor = null, selMenu = false;
    /* "＋ Choose clips" of an empty collection (owner 2026-12-05): all clips with their boxes, a tap ticks, "Add" puts
       the ticked ones in */
    let addTo = null;
    const listKey = () => (addTo ? 'all' : view);
    const shownNow = () => P.search(P.members(lib, listKey()), query).filter(c => !c.temp);
    function playList(key) {
      const clips = P.members(lib, key);
      if (!clips.length) return;
      if (cfg.clip_order === 'one') { set('clip_order', 'all'); settings({ clip_order: 'all' }); }
      const first = cfg.clip_order === 'shuffle' ? clips[Math.floor(Math.random() * clips.length)] : clips[0];
      send('play', { id: first.id, from: key });
    }
    // what was taken out of a collection, for a short "Undo"
    let undo = null, undoTimer = 0;
    async function removeSel(coll, name) {
      const ids = [...sel];
      if (!ids.length) return;
      const j = await post('/library/colls', { op: 'put', coll, ids, on: false });
      if (!j) return;
      sel.clear(); anchor = null; selMenu = false;
      undo = { coll, ids, name }; clearTimeout(undoTimer); undoTimer = setTimeout(() => { undo = null; paintList(); }, 10000);
      fetchLib(); paintList();
    }
    async function undoRemove() {
      const u = undo; undo = null; clearTimeout(undoTimer);
      if (u && await post('/library/colls', { op: 'put', coll: u.coll, ids: u.ids, on: true })) fetchLib();
      paintList();
    }
    function chooseFor(key, name) { addTo = { id: key, name }; sel.clear(); anchor = null; menuFor = null; selMenu = false; paintAll(); }
    function endChoose() { addTo = null; sel.clear(); anchor = null; paintAll(); }
    function selectAll() { for (const c of shownNow()) sel.add(c.id); anchor = null; paintList(); }
    function clearSel() { sel.clear(); anchor = null; selMenu = false; paintList(); }
    function pick(c, e) {
      if (c.temp) return false;
      if (e && e.shiftKey && anchor) {
        const ids = shownNow().map(x => x.id), a = ids.indexOf(anchor), b = ids.indexOf(c.id);
        if (a >= 0 && b >= 0) { for (const id of ids.slice(Math.min(a, b), Math.max(a, b) + 1)) sel.add(id); paintList(); return true; }
      }
      if (sel.has(c.id)) sel.delete(c.id); else sel.add(c.id);
      anchor = c.id; paintList(); return true;
    }
    async function putSel(coll, name) {
      const ids = [...sel].filter(id => (lib.clips || []).some(c => c.id === id && !c.temp));
      if (!ids.length) return;
      const j = await post('/library/colls', { op: 'put', coll, ids, on: true });
      if (j) {
        note(T('{n} clips in “{c}”', { n: j.n || ids.length, c: name })); sel.clear(); anchor = null; selMenu = false;
        if (addTo) { view = addTo.id; addTo = null; }
        fetchLib(); paintAll();
      }
    }
    function paintSel() {
      for (const id of [...sel]) if (!(lib.clips || []).some(c => c.id === id && !c.temp)) sel.delete(id);
      selBar.textContent = '';
      // one box for all shown clips: ticked, empty, or half (some of them)
      const shown = shownNow(), on = shown.filter(c => sel.has(c.id)).length;
      const all = el('input', 'cdcheck'); all.type = 'checkbox'; all.setAttribute('aria-label', T('Select all clips shown'));
      all.checked = !!shown.length && on === shown.length; all.indeterminate = on > 0 && on < shown.length; all.disabled = !shown.length;
      all.onchange = () => { if (all.checked) selectAll(); else clearSel(); };
      const allLab = el('label', 'cdall'); allLab.title = T('Select all clips shown (⌘A)'); allLab.append(all, el('span', 'cdselnum', sel.size ? T('{n} selected', { n: sel.size }) : T('All of them')));
      selBar.append(allLab);
      selBar.classList.toggle('cdselon', !!sel.size || !!addTo);
      if (addTo) {
        selBar.append(el('span', 'cdsmall', T('Tick the clips for “{c}”', { c: addTo.name })),
          button('＋ ' + T('Add'), T('Put the ticked clips into “{c}”', { c: addTo.name }), () => putSel(addTo.id, addTo.name), 'cdtext cdmain'),
          button(T('Cancel'), '', () => endChoose(), 'cdtext cdghost'));
        selBar.lastChild.previousSibling.disabled = !sel.size;
        return;
      }
      const coll = (lib.colls || []).find(x => x.id === view);
      if (!sel.size) {
        if (undo && coll && undo.coll === coll.id) {
          selBar.classList.add('cdselon');
          selBar.append(el('span', 'cdsmall', (undo.ids.length === 1 ? T('1 clip taken out of “{c}”', { c: undo.name }) : T('{n} clips taken out of “{c}”', { n: undo.ids.length, c: undo.name }))),
            button('↶ ' + T('Undo'), T('Put them back into “{c}”', { c: undo.name }), () => undoRemove(), 'cdtext'));
        }
        return;
      }
      const more = el('div', 'cdmore');
      more.append(button('＋ ' + T('Into a collection …'), T('Put the selected clips into a collection'), () => { selMenu = !selMenu; paintList(); }, 'cdtext cdmain'));
      if (selMenu) {
        const m = el('div', 'cdmenu'); m.setAttribute('role', 'menu');
        for (const k of lib.colls || []) { const b = button(k.name, '', () => putSel(k.id, k.name), 'cditem'); b.setAttribute('role', 'menuitem'); m.append(b); }
        if (!(lib.colls || []).length) m.append(el('div', 'cdsmall', T('No collection yet – make one on the left.')));
        more.append(m);
      }
      selBar.append(more);
      if (coll) selBar.append(button('− ' + T('Out of the collection'), T('Take the ticked clips out of “{c}” – they stay in the library', { c: coll.name }), () => removeSel(coll.id, coll.name), 'cdtext'));
      selBar.append(button(T('Clear the selection'), T('Clear the selection (Esc)'), () => clearSel(), 'cdtext cdghost'));
      selBar.append(el('span', 'cdsmall cdselhint', T('or drag them onto a collection on the left')));
    }

    // the transport
    const foot = el('div', 'cdfoot');
    const fNow = el('div', 'cdnow'), fLabel = el('div', 'cdlabel'), fTitle = el('div', 'cdtitle');
    fNow.append(fLabel, fTitle);
    const fPlay = button(icon('play'), T('Play'), () => send('toggle'), 'cdsq cdmain');
    const pos = el('input', 'cdpos'); pos.type = 'range'; pos.min = '0'; pos.max = '1'; pos.step = '0.01'; pos.value = '0';
    pos.setAttribute('aria-label', T('Position in the clip'));
    const holdOn = () => { if (!dragging) { dragging = true; send('hold', { on: true }); } };
    const holdOff = () => { if (dragging) { dragging = false; send('hold', { on: false }); } };
    pos.addEventListener('pointerdown', holdOn);
    pos.addEventListener('pointerup', holdOff); pos.addEventListener('pointercancel', holdOff); pos.addEventListener('blur', holdOff);
    pos.addEventListener('change', holdOff);
    let seekAt = 0, seekTimer = 0;
    pos.addEventListener('input', () => {                // the video follows the mouse, at most 20 times a second
      clearTimeout(seekTimer);
      const go = () => { seekAt = Date.now(); send('seek', { t: +pos.value }); fPos.textContent = P.fmt(+pos.value, comma()); };
      if (Date.now() - seekAt > 50) go(); else seekTimer = setTimeout(go, 50);
    });
    const fPos = el('span', 'cdtime'), fDur = el('span', 'cdtime');
    const segOrder = el('div', 'cdseg'); segOrder.setAttribute('role', 'group'); segOrder.setAttribute('aria-label', T('Playback'));
    const orderBtns = P.ORDERS.map(k => { const b = button(ORDER[k].icon, ORDER[k].name(), () => { set('clip_order', k); settings({ clip_order: k }); }); segOrder.append(b); return [k, b]; });
    const segSpeed = speedSlider();
    const fade = el('label', 'cdfade'); fade.title = T('Crossfade softly: from the dream into the clip, from clip to clip and back – the AI dreams on meanwhile');
    const fadeIn = el('input'); fadeIn.type = 'range'; fadeIn.min = '0'; fadeIn.max = '6'; fadeIn.step = '0.5'; fadeIn.value = '3';
    const fadeVal = el('span', 'cdtime');
    fadeIn.oninput = () => { fadeVal.textContent = num(fadeIn.value) + ' s'; };
    fadeIn.onchange = () => { set('clip_fade', +fadeIn.value); cfg.clip_fade = +fadeIn.value; };
    fade.append(el('span', '', T('Crossfade')), fadeIn, fadeVal);
    foot.append(fNow, button(icon('prev'), T('Previous clip'), () => send('prev'), 'cdsq'),
      button(icon('back'), T('2 s back'), () => send('step', { d: -2 }), 'cdsq'), fPlay,
      button(icon('fwd'), T('2 s on'), () => send('step', { d: 2 }), 'cdsq'),
      button(icon('next'), T('Next clip'), () => send('next'), 'cdsq'),
      fPos, pos, fDur, segOrder, segSpeed, fade,
      button('☾ ' + T('Back into the dream'), T('Back into the dream: the video ends, softly'), () => send('stop'), 'cdtext'));
    dlg.append(head, body, foot);
    veil.append(dlg);
    veil.addEventListener('pointerdown', e => {
      if (e.target === veil) { close(); return; }
      // an open ＋ menu goes away with a click anywhere beside it (owner 2026-12-05)
      if ((menuFor || selMenu) && !(e.target.closest && e.target.closest('.cdmore'))) { menuFor = null; selMenu = false; paintList(); }
    });
    (document.body || box).append(veil);
    const onKey = e => {
      if (veil.hidden) return;
      if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); if (menuFor || selMenu) { menuFor = null; selMenu = false; paintList(); } else if (addTo) endChoose(); else if (sel.size) clearSel(); else close(); }
      else if ((e.key === 'a' || e.key === 'A') && (e.metaKey || e.ctrlKey) && !/^(INPUT|TEXTAREA)$/.test((document.activeElement || {}).tagName || '')) { e.preventDefault(); selectAll(); }
    };
    document.addEventListener('keydown', onKey, true);

    function open() { veil.hidden = false; fetchLib(); paintAll(); setTimeout(() => qBox.focus(), 0); }
    function close() { veil.hidden = true; menuFor = null; sel.clear(); anchor = null; selMenu = false; addTo = null; holdOff(); }

    // ---- painting ----
    function paintSide() {
      side.textContent = '';
      side.append(el('div', 'cdsmall', T('Collections')));
      const entries = [['all', T('All clips')], ['fav', '⭐ ' + T('Favourites')], ...(lib.colls || []).map(k => [k.id, k.name])];
      for (const [key, name] of entries) {
        const r = el('div', 'cdcoll');
        const b = button('', '', () => { view = key; menuFor = null; selMenu = false; addTo = null; sel.clear(); paintAll(); }, 'cdcollbtn');
        b.setAttribute('aria-pressed', String(view === key));
        b.append(el('span', 'cdcname', name), el('span', 'cdcnum', String(P.members(lib, key).length)));
        b.title = name;                                       // a long name in full
        r.append(b);
        r.append(button('▶', T('Play “{n}” in turn', { n: name }), () => { view = key; addTo = null; sel.clear(); paintAll(); playList(key); }, 'cdx cdcplay'));
        if (key !== 'all' && key !== 'fav') {                // the selection dragged onto a collection
          b.addEventListener('dragover', e => { if (dragIds) { e.preventDefault(); b.classList.add('cddrop'); } });
          b.addEventListener('dragleave', () => b.classList.remove('cddrop'));
          b.addEventListener('drop', e => { e.preventDefault(); b.classList.remove('cddrop'); if (dragIds) { for (const id of dragIds) sel.add(id); dragIds = null; putSel(key, name); } });
        }
        if (key !== 'all' && key !== 'fav') {
          r.append(button('×', T('Delete the collection “{n}” (the clips stay)', { n: name }), async () => {
            if (!confirm(T('Delete the collection “{n}”? The clips stay in the library.', { n: name }))) return;
            if (await post('/library/colls', { op: 'remove', coll: key })) { if (view === key) view = 'all'; fetchLib(); }
          }, 'cdx'));
        }
        side.append(r);
      }
      const add = el('form', 'cdadd');
      const name = el('input'); name.placeholder = T('New collection'); name.setAttribute('aria-label', T('Name of the new collection')); name.maxLength = 40;
      const plus = button('+', T('Make the collection'), null, 'cdsq cdmain'); plus.type = 'submit';
      add.onsubmit = async e => { e.preventDefault(); const n = name.value.trim(); if (!n) return;
        const j = await post('/library/colls', { op: 'add', name: n }); if (j && j.id) { view = j.id; name.value = ''; fetchLib(); } };
      add.append(name, plus);
      side.append(add);
    }

    function thumbOf(c, w) {
      const t = el('span', 'cdthumbi'); if (w) t.style.width = w;
      const im = el('img'); im.alt = ''; im.loading = 'lazy'; im.decoding = 'async'; im.src = P.sameOrigin(c.thumb) || '';
      im.onerror = () => { im.remove(); };
      if (c.url) { t.dataset.big = c.url; t.dataset.bigKind = 'clip'; }   // the mouse on it: the clip plays large (hoverview.js)
      t.append(im);
      return t;
    }

    let dragIds = null;
    function paintList() {
      paintSel();
      const shown = P.search(P.members(lib, listKey()), query).filter(c => !addTo || !c.temp);
      hTitle.textContent = T('Library'); hCount.textContent = T('{n} clips', { n: shown.length }); hTitle.append(' ', hCount);
      const ln = listName(lib, view);
      hPlay.disabled = !P.members(lib, view).length || !!addTo;
      hPlay.title = T('Play “{n}” in turn', { n: ln }); hPlay.setAttribute('aria-label', hPlay.title);
      list.textContent = '';
      const favs = new Set(lib.favs || []);
      const isColl = !addTo && view !== 'all' && view !== 'fav' && !view.startsWith('world:');
      if (!shown.length) {
        const e = el('div', 'cdempty', (lib.clips || []).length ? (isColl && !query ? T('This collection is still empty.') : T('No clips here.'))
          : T('No clips yet – the subconscious fills the library, or put your own videos into its folder.'));
        if (isColl && !query && (lib.clips || []).some(c => !c.temp)) {
          const k = (lib.colls || []).find(x => x.id === view);
          e.append(el('br'), button('＋ ' + T('Choose clips'), T('Choose clips for this collection'), () => chooseFor(view, k ? k.name : ''), 'cdtext cdmain cdchoose'));
        }
        list.append(e);
      }
      for (const c of shown) {
        const r = el('div', 'cdclip'); r.dataset.id = c.id;
        let pressed = 0, longDone = false, touchSel = false;
        const play = button('', T('Play: {t}', { t: c.title }), e => {
          if (longDone) { longDone = false; return; }                       // the long press already selected it
          if (addTo || (e && (e.metaKey || e.ctrlKey || e.shiftKey))) { pick(c, e); return; }
          if (touchSel && sel.size) { pick(c); return; }                    // on a tablet a tap adds to a started selection
          send('play', { id: c.id, from: view });
        }, 'cdplay');
        if (sel.has(c.id)) r.classList.add('sel');
        const box = el('input', 'cdcheck'); box.type = 'checkbox'; box.checked = sel.has(c.id);
        box.setAttribute('aria-label', T('Select “{t}”', { t: c.title })); box.title = box.getAttribute('aria-label');
        if (c.temp) { box.disabled = true; box.title = T('Keep it first (💾) – then it can go into a collection'); }
        box.addEventListener('click', e => { e.stopPropagation(); e.preventDefault(); pick(c, e); });
        const boxCell = el('span', 'cdcheckcell'); boxCell.append(box);
        boxCell.addEventListener('click', e => { if (e.target === boxCell && !c.temp) pick(c, e); });
        r.append(boxCell);
        if (!c.temp) {
          play.addEventListener('pointerdown', e => {
            touchSel = e.pointerType === 'touch' || e.pointerType === 'pen';
            if (!touchSel) return;
            clearTimeout(pressed);
            pressed = setTimeout(() => { longDone = true; if (!sel.has(c.id)) pick(c); }, 500);
          });
          for (const ev of ['pointerup', 'pointercancel', 'pointermove']) play.addEventListener(ev, e => { if (ev !== 'pointermove' || Math.abs(e.movementX) + Math.abs(e.movementY) > 6) clearTimeout(pressed); });
          play.addEventListener('contextmenu', e => { if (touchSel) e.preventDefault(); });
          r.draggable = true;
          r.addEventListener('dragstart', e => {
            dragIds = sel.has(c.id) ? [...sel] : [c.id];
            e.dataTransfer.effectAllowed = 'copy'; e.dataTransfer.setData('text/plain', dragIds.join('\n'));
          });
          r.addEventListener('dragend', () => { setTimeout(() => { dragIds = null; }, 0); });
        }
        const pic = thumbOf(c);
        const mark = el('span', 'cdmark'); mark.append(icon('play'));
        pic.append(mark);
        play.append(pic, el('span', 'cdctitle', c.title), el('span', 'cdsecs', c.secs ? P.fmt(c.secs, comma()) : ''));
        play.title = c.title;
        // the picture moves only while the pointer is on its row (#329: moving previews only for what is looked at)
        play.addEventListener('pointerenter', () => {
          if (pic.querySelector('video')) return;
          const v = el('video'); v.muted = true; v.loop = true; v.playsInline = true; v.preload = 'none'; v.src = P.sameOrigin(c.url) || '';
          v.setAttribute('aria-hidden', 'true'); pic.append(v); v.play().catch(() => {});
        });
        play.addEventListener('pointerleave', () => { const v = pic.querySelector('video'); if (v) { v.pause(); v.removeAttribute('src'); v.load(); v.remove(); } });
        r.append(play);
        if (c.temp) {
          r.append(button('💾 ' + T('Keep'), T('Keep: into the library for good'), async () => { await post('/library/keep', { id: c.id }); fetchLib(); }, 'cdkeep'));
          const g = el('span', 'cdglass'); g.setAttribute('role', 'img'); g.setAttribute('aria-label', T('Temporary'));
          g.title = T('Temporary: gone when Dream restarts, unless you keep it'); g.append(icon('glass', false));
          r.append(g);
        } else {
          const more = el('div', 'cdmore');
          more.append(button('＋', T('Into a collection …'), () => { menuFor = menuFor === c.id ? null : c.id; paintList(); }, 'cdsq cdghost'));
          if (menuFor === c.id) more.append(menu(c));
          const fav = button(icon('star', false), T('Favourite'), async () => { await post('/library/fav', { id: c.id, on: !favs.has(c.id) }); fetchLib(); }, 'cdsq cdghost cdfav');
          fav.setAttribute('aria-pressed', String(favs.has(c.id)));
          r.append(more, fav);
        }
        list.append(r);
      }
      markPlaying();
    }

    function menu(c) {
      const m = el('div', 'cdmenu'); m.setAttribute('role', 'menu');
      for (const k of lib.colls || []) {
        const inIt = k.clips.includes(c.id);
        const b = button((inIt ? '✓ ' : '   ') + k.name, '', async () => { menuFor = null; await post('/library/colls', { op: 'put', coll: k.id, id: c.id, on: !inIt }); fetchLib(); paintList(); }, 'cditem');
        b.setAttribute('role', 'menuitemcheckbox'); b.setAttribute('aria-checked', String(inIt)); m.append(b);
      }
      if (!(lib.colls || []).length) m.append(el('div', 'cdsmall', T('No collection yet – make one on the left.')));
      m.append(el('hr'));
      if (opts.finder) m.append(button('📂 ' + T('Show in the Finder'), '', () => { menuFor = null; post('/library/reveal', { id: c.id }); paintList(); }, 'cditem'));
      m.append(button('🗑 ' + T('Delete'), '', async () => {
        if (!confirm(T('Delete “{t}” for good?', { t: c.title }))) return;
        menuFor = null; await post('/library/delete', { id: c.id }); fetchLib();
      }, 'cditem'));
      return m;
    }

    function markPlaying() {
      for (const r of list.children) if (r.dataset && 'id' in r.dataset) r.classList.toggle('on', !!now.id && r.dataset.id === now.id);
    }

    function paintAll() { paintSide(); paintList(); paintState(); }

    function paintState() {
      const c = now.id ? (lib.clips || []).find(x => x.id === now.id) : null;
      const title = now.title || (c && c.title) || '';
      const has = !!(title || now.dur);
      mTitle.textContent = has ? title || T('Video') : T('No clip');
      mTitle.title = mTitle.textContent;
      const any = (lib.clips || []).length > 0;
      mSub.textContent = has ? (now.id ? listName(lib, now.from) + ' · ' : '') + ORDER[cfg.clip_order].name() : any ? T('▶ plays from the library') : T('The library is empty');
      mThumb.textContent = '';
      const th = now.thumb || (c && c.thumb);
      const thUrl = P.sameOrigin(th);                    // only Dream's own pictures: always a path of this address
      if (thUrl) { const im = el('img'); im.alt = ''; im.src = '/./' + thUrl.slice(1); mThumb.append(im); }
      const f = now.dur ? Math.min(1, now.t / now.dur) : 0;
      mFill.style.width = (100 * f).toFixed(1) + '%';
      const playing = has && !now.paused;
      for (const b of [mPlay, fPlay]) { b.textContent = ''; b.append(icon(playing ? 'pause' : 'play')); b.title = playing ? T('Pause') : T('Play'); b.setAttribute('aria-label', b.title); b.disabled = !has; }
      if (!has) { mPlay.disabled = !any; mPlay.title = any ? T('Play from the library: {l}', { l: listName(lib, lastList()) }) : T('The library is empty'); mPlay.setAttribute('aria-label', mPlay.title); }
      paintPick();
      for (const b of [mPrev, mNext]) b.disabled = !now.id;
      bDream.disabled = !has;
      const temp = !!(now.temp || (c && c.temp));
      bKeep.disabled = !temp; bKeep.title = temp ? T('Keep: into the library for good') : T('Keeps a clip made with ✨ – none is running'); bKeep.setAttribute('aria-label', bKeep.title);
      mOrder.textContent = ORDER[cfg.clip_order].icon; mOrder.title = T('Playback: {o}', { o: ORDER[cfg.clip_order].name() }); mOrder.setAttribute('aria-label', mOrder.title);
      fLabel.textContent = has ? (now.held ? T('Held') : now.paused ? T('Paused') : T('Runs in the dream')) : T('Input: the dream');
      fTitle.textContent = has ? title || T('Video') : T('No clip');
      if (!dragging) { pos.max = String(Math.max(0.1, now.dur || 0)); pos.value = String(now.t || 0); fPos.textContent = P.fmt(now.t || 0, comma()); }
      pos.disabled = !has;
      fDur.textContent = P.fmt(now.dur || 0, comma());
      for (const [k, b] of orderBtns) b.setAttribute('aria-pressed', String(cfg.clip_order === k));
      paintSpeed();
      if (document.activeElement !== fadeIn) { fadeIn.value = String(cfg.clip_fade); fadeVal.textContent = num(cfg.clip_fade) + ' s'; }
      box.classList.toggle('cdon', has);
    }

    let lastId = null;
    function state(s) {
      now = { ...now, ...(s || {}) };
      if (s && 'order' in s) cfg.clip_order = s.order;
      if (s && 'speed' in s) cfg.clip_speed = s.speed;
      paintState();
      if (now.id !== lastId) { lastId = now.id; markPlaying(); }
    }
    function settings(s) {
      for (const k of Object.keys(cfg)) if (s && s[k] != null) cfg[k] = s[k];
      paintState();
    }

    let fetching = null, again = false;
    async function fetchLib() {
      if (fetching) { again = true; return fetching; }
      fetching = (async () => {
        try {
          const r = await fetch('/library');
          if (r.ok) {
            const j = await r.json();
            lib = { clips: Array.isArray(j.clips) ? j.clips : [], favs: j.favs || [], colls: j.colls || [] };
            if (view !== 'all' && view !== 'fav' && !lib.colls.some(k => k.id === view)) view = 'all';
            if (!veil.hidden) paintAll(); else paintState();
            if (opts.onLib) opts.onLib(lib);
          }
        } catch (e) { /* offline: the next change brings them */ }
      })();
      await fetching; fetching = null;
      if (again) { again = false; return fetchLib(); }
    }
    let kept = null;
    function changed(extra) {
      if (extra && extra.kept) kept = extra.kept;
      return fetchLib().then(() => { if (kept && opts.onKept) opts.onKept(kept); kept = null; });
    }

    paintAll(); fetchLib();
    return { state, settings, changed, open, close, lib: () => lib, note, making };
  }

  const api = { mount, listName };
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.DreamClipDeck = api;
})(typeof window !== 'undefined' ? window : globalThis);
