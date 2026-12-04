/* Dream – the clip library (#316): a small area of its own, the same in the panel and in Dream Control, drawn whole by
   this file into the element the page gives it (so it can move into the new panel later as it is).

     const lib = DreamLibrary.mount(box, { btn: 'btn', finder: true, say: text => … });
     lib.queue(status);      // {"clipq": …} of Dream: the jobs, why the queue waits, held or not
     lib.changed();          // {"library": …}: the clips changed – fetched anew

   Three parts: a new job (motif, method, styles, count – "motif × styles × count" is the batch), the queue (one row per
   job: preview, method, place, state; "Hold"; ✕ per job) and the library (tiles with their picture, filters by style
   and method; a tap plays the clip into the dream as input "Video"; sharpen, roll anew, Finder, delete).
   Dream (library.py, clipqueue.py) keeps the files and the queue and computes only while the live dream rests.
   `why`, `jobText`, `batchCount`, `filter`, `styleName` are pure (tests/js/library.test.mjs). A global `DreamLibrary`. */
(function (root) {
  'use strict';
  const T = (text, vars) => (root.I18N ? root.I18N.t(text, vars) : vars ? text.replace(/\{(\w+)\}/g, (m, k) => (k in vars ? vars[k] : m)) : text);
  // tables of words are Maps, read through `pick`: a word that came over the connection never reaches an object's own properties
  const pick = (table, key, otherwise = '') => { const f = table.get(key); return typeof f === 'function' ? f() : otherwise; };

  const METHODS = [
    { key: 'camera', icon: '🎥', name: () => T('Camera ride'), tip: () => T('Zooms and turns slowly into a picture while the dream paints on (as “✨ Clip”)') },
    { key: 'journey', icon: '🌀', name: () => T('Dream journey'), tip: () => T('The picture wanders from motif to motif – the classic AI morph, computed slowly and finely') },
    { key: 'motion', icon: '🎬', name: () => T('Real motion'), tip: () => T('A video model moves the picture: waves, hair, cloth') },
  ];
  // the style models (#123, SDXL-Turbo) – the rest of the styles are words added to the motif (their own text)
  const STYLE_MODELS = new Map([['watercolour', () => T('Watercolour')], ['crayon', () => T('Crayon')], ['pixel', () => T('Pixel art')],
    ['papercut', () => T('Paper cut')], ['sticker', () => T('Sticker')], ['illustration', () => T('Illustration')]]);
  const MAX_COUNT = 10, MAX_BATCH = 30;

  const WHY = new Map([
    ['dream', () => T('Waits while the dream runs on this Mac – pause it (⏸) or close the stage, then the queue starts.')],
    ['hold', () => T('Held – “▶ Go on” lets it run.')],
    ['memory', () => T('Waits: too little free memory on this Mac – close other programs.')]]);
  const ERRORS = new Map([
    ['method', () => T('This method is not there yet.')], ['prompt', () => T('First type a motif (or give the dream a prompt).')],
    ['style', () => T('Unknown style.')], ['count', () => T('1 to 10 clips per style.')],
    ['batch', () => T('At most 30 clips at once.')], ['full', () => T('The queue is full (100 jobs).')],
    ['ffmpeg', () => T('ffmpeg is missing (brew install ffmpeg).')], ['gone', () => T('No longer there.')],
    ['stations', () => T('A dream journey needs 2 to 4 motifs.')]]);

  const styleName = key => (!key ? T('As the dream') : pick(STYLE_MODELS, key, String(key)));
  // #326: the dream workshop's scenes are made outside Dream (dream-dreams) – shown and played here, never queued here
  const SCENE = { key: 'scene', icon: '🌙', name: () => T('Dream scene'), tip: () => '' };
  const methodOf = key => METHODS.find(m => m.key === key) || (key === 'scene' ? SCENE : { key, icon: '✨', name: () => T('Sharpen'), tip: () => '' });

  // the line above the queue: why it waits, or what it does
  function why(q) {
    const s = q || {}, jobs = Array.isArray(s.jobs) ? s.jobs : [];
    if (s.why) return pick(WHY, s.why, '');
    if (s.running) return T('Computing on this Mac – the dream has priority: ▶ in the dream stops this at once.');
    if (!jobs.length) return T('Empty – new jobs go here. Computed on this Mac while the dream is paused or closed.');
    if (jobs.every(j => j.state === 'failed')) return T('Only failed jobs – remove them with ✕.');
    return '';
  }
  // the words of one row: what, and how far
  function jobText(j) {
    const s = j || {};
    const what = s.method === 'sharpen' ? T('Sharpen to 1080p') : `${methodOf(s.method).name()} · ${styleName(s.style)}`;
    const state = s.state === 'running' && s.note ? T('downloads the video model: {gb}', { gb: s.note })
      : s.state === 'running' ? `${Math.round((+s.progress || 0) * 100)} %`
      : s.state === 'failed' ? T('failed') : T('waits');
    return { what, motif: journeyWay(s), state };
  }
  // the motif, or a journey's way through its motifs
  const journeyWay = c => (Array.isArray(c.stations) && c.stations.length > 1 ? c.stations.join(' → ') : String(c.prompt || ''));
  const batchCount = (styles, count) => Math.max(1, (styles || []).length) * Math.max(1, Math.min(MAX_COUNT, +count || 1));
  // the clips the filters let through (style "" = every style, "-" = as the dream; method "" = every method)
  function filter(clips, style, method) {
    return (clips || []).filter(c => (!style || (style === '-' ? !c.style : c.style === style)) && (!method || c.method === method));
  }

  function mount(box, opts = {}) {
    const btn = opts.btn || '', say = opts.say || (() => {});
    const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
    const button = (text, tip, onclick, extra = '') => {
      const b = el('button', [btn, extra].filter(Boolean).join(' '), text); b.type = 'button';
      if (tip) { b.title = tip; b.setAttribute('aria-label', tip); }
      if (onclick) b.onclick = onclick;
      return b;
    };
    const post = async (path, body) => {
      try {
        const r = await fetch(path, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body || {}) });
        const j = await r.json().catch(() => ({}));
        if (!r.ok) { note(pick(ERRORS, j.error, T('Did not work.'))); return null; }
        return j;
      } catch (e) { note(T('Dream cannot be reached.')); return null; }
    };
    let queueNow = { jobs: [], ready: ['camera'] }, clipsNow = [], chosen = new Set(['']), method = 'camera', count = 1;
    const view = { style: '', method: '' };

    box.classList.add('lib'); box.textContent = '';
    // ---- a new job ----
    const make = el('div', 'libnew');
    const motif = el('textarea'); motif.rows = 2; motif.placeholder = T("Motif – leave empty = the dream's prompt"); motif.setAttribute('aria-label', T('Motif of the clips'));
    const methods = el('div', 'libmethods');
    // #317: a dream journey wanders through 2 to 4 motifs – the first is the motif above, these are the next ones
    const stationBox = el('div', 'libstations');
    const stations = [1, 2, 3].map(n => {
      const i = el('input', 'libstation'); i.type = 'text';
      i.placeholder = T('Motif {n}', { n: n + 1 }); i.setAttribute('aria-label', T('Motif {n} of the journey', { n: n + 1 }));
      i.oninput = () => paintNew();
      return i;
    });
    stationBox.append(el('div', 'libhint', T('The journey goes from the motif above through these and back to the start.')), ...stations);
    // #318: what real motion costs – said once, before the first job
    const motionHint = el('div', 'libhint', T('Real motion: a video model moves the picture – slow on a Mac (see the README); the first clip downloads the model (34 GB).'));
    const styleBox = el('div', 'libstyles'), more = el('details', 'libmore'), moreSum = el('summary', '', T('more styles (words)'));
    const moreBox = el('div', 'libstyles');
    more.append(moreSum, moreBox);
    const countBox = el('div', 'libcount');
    const minus = button('−', T('One clip less per style'), () => { count = Math.max(1, count - 1); paintNew(); });
    const plus = button('+', T('One clip more per style'), () => { count = Math.min(MAX_COUNT, count + 1); paintNew(); });
    const countNum = el('span', 'libnum');
    const add = button('', '', async () => {
      add.disabled = true;
      const body = { prompt: motif.value.trim(), method, styles: [...chosen], count };
      if (method === 'journey') body.stations = stations.map(i => i.value.trim()).filter(Boolean);
      const r = await post('/library/jobs', body);
      add.disabled = false;
      if (r) note(r.added === 1 ? T('1 clip into the queue.') : T('{n} clips into the queue.', { n: r.added }));
    }, 'libadd');
    countBox.append(minus, countNum, plus, add);
    const noteLine = el('div', 'libnote'); noteLine.setAttribute('role', 'status'); noteLine.setAttribute('aria-live', 'polite');
    make.append(motif, methods, stationBox, motionHint, styleBox, more, countBox, noteLine);

    // ---- the queue ----
    const qBox = el('div', 'libq');
    const qHead = el('div', 'libhead');
    const qTitle = el('span', 'libtitle', T('Queue'));
    const hold = button('', '', () => post('/library/hold', { hold: !queueNow.hold }), 'libhold');
    qHead.append(qTitle, hold);
    const qWhy = el('div', 'libwhy'); qWhy.setAttribute('role', 'status'); qWhy.setAttribute('aria-live', 'polite');
    const qRows = el('div', 'librows');
    qBox.append(qHead, qWhy, qRows);

    // ---- the library ----
    const lBox = el('div', 'libclips');
    const lHead = el('div', 'libhead');
    const lTitle = el('span', 'libtitle');
    const fStyle = el('select'); fStyle.setAttribute('aria-label', T('Show the clips of one style'));
    const fMethod = el('select'); fMethod.setAttribute('aria-label', T('Show the clips of one method'));
    fStyle.onchange = () => { view.style = fStyle.value; paintClips(); };
    fMethod.onchange = () => { view.method = fMethod.value; paintClips(); };
    lHead.append(lTitle, fStyle, fMethod);
    const grid = el('div', 'libgrid');
    lBox.append(lHead, grid);
    box.append(make, qBox, lBox);

    function note(text) { noteLine.textContent = text; say(text); }

    function chip(key, label, into) {
      const c = button(label, key ? (STYLE_MODELS.has(key) ? T('Style model (SDXL-Turbo): {s}', { s: label }) : T('Added to the motif: {s}', { s: key })) : T('No style of its own – as the dream paints'), () => {
        if (chosen.has(key)) chosen.delete(key); else chosen.add(key);
        if (!chosen.size) chosen.add('');
        paintNew();
      }, 'libchip');
      c.dataset.style = key;
      into.append(c);
    }
    // the styles Dream offers (clipqueue.py: the style models, the words) – drawn again only when they change
    let chipsFor = null;
    function paintChips(st) {
      const key = JSON.stringify(st || null);
      if (key === chipsFor) return;
      chipsFor = key;
      styleBox.textContent = ''; moreBox.textContent = '';
      chip('', styleName(''), styleBox);
      for (const k of (st && st.models) || [...STYLE_MODELS.keys()]) chip(k, styleName(k), styleBox);
      for (const k of (st && st.words) || []) chip(k, k, moreBox);
      more.hidden = !moreBox.childElementCount;
      for (const k of [...chosen]) if (k && !box.querySelector(`.libchip[data-style="${CSS.escape(k)}"]`)) chosen.delete(k);
      if (!chosen.size) chosen.add('');
    }
    paintChips(null);

    function paintNew() {
      const ready = new Set(queueNow.ready || ['camera']);
      if (!ready.has(method)) method = 'camera';
      methods.textContent = '';
      for (const m of METHODS) {
        const on = ready.has(m.key);
        const b = button(`${m.icon} ${m.name()}`, on ? m.tip() : T('{m} – comes in a later version', { m: m.name() }), () => { method = m.key; paintNew(); }, 'libmethod');
        b.disabled = !on; b.setAttribute('aria-pressed', String(method === m.key)); b.classList.toggle('on', method === m.key);
        methods.append(b);
      }
      for (const c of box.querySelectorAll('.libchip')) {
        const on = chosen.has(c.dataset.style);
        c.classList.toggle('on', on); c.setAttribute('aria-pressed', String(on));
      }
      stationBox.hidden = method !== 'journey';
      motionHint.hidden = method !== 'motion';
      // one empty field more than filled ones, at most three
      const filled = stations.filter(i => i.value.trim()).length;
      stations.forEach((i, k) => { i.hidden = k > filled; });
      countNum.textContent = `× ${count}`;
      const n = batchCount([...chosen], count);
      add.textContent = n === 1 ? T('➕ 1 clip into the queue') : T('➕ {n} clips into the queue', { n });
      add.title = T('Motif × styles × count – computed on this Mac while the dream rests');
      add.disabled = n > MAX_BATCH || (method === 'journey' && !filled);
      if (opts.onNew) opts.onNew({ method, box: make });
    }

    function paintQueue() {
      const q = queueNow, jobs = Array.isArray(q.jobs) ? q.jobs : [];
      hold.textContent = q.hold ? T('▶ Go on') : T('⏸ Hold');
      hold.title = q.hold ? T('Let the queue run again') : T('Hold the queue (the clip under way goes back to the queue)');
      hold.setAttribute('aria-label', hold.title);
      hold.classList.toggle('on', !!q.hold);
      qTitle.textContent = jobs.length ? T('Queue ({n})', { n: jobs.length }) : T('Queue');
      const w = why(q);
      if (qWhy.textContent !== w) qWhy.textContent = w;
      qWhy.dataset.why = q.why || (q.running ? 'running' : '');
      qRows.textContent = '';
      for (const j of jobs) {
        const t = jobText(j), row = el('div', 'librow');
        row.dataset.state = j.state || 'waiting';
        const pv = el('div', 'libpv');
        if (j.state === 'running') {
          const im = el('img'); im.alt = ''; im.src = `/library/jobs/${encodeURIComponent(j.id)}/preview.jpg?p=${j.progress || 0}`;
          im.onerror = () => { im.remove(); pv.textContent = methodOf(j.method).icon; };
          pv.append(im);
        } else pv.textContent = methodOf(j.method).icon;
        const mid = el('div', 'libmid');
        const top = el('div', 'libwhat', t.what), motifLine = el('div', 'libmotif', t.motif);
        motifLine.title = t.motif;
        const bar = el('div', 'libbar'), fill = el('i'); fill.style.width = `${Math.round((+j.progress || 0) * 100)}%`; bar.append(fill);
        mid.append(top, motifLine, bar);
        const place = el('span', 'libplace', '💻 Mac'); place.title = T('Computed on this Mac');
        const st = el('span', 'libstate', t.state);
        if (j.state === 'failed') row.title = T('failed: {e}', { e: String(j.error || '') });
        const side = el('div', 'libside'); side.append(st, place);
        const del = button('✕', T('Remove from the queue'), () => post(`/library/jobs/${encodeURIComponent(j.id)}/delete`), 'libx');
        row.append(pv, mid, side, del);
        qRows.append(row);
      }
    }

    function fillFilters() {
      const styles = [...new Set(clipsNow.map(c => c.style || ''))];
      const keep = [fStyle.value, fMethod.value];
      fStyle.textContent = ''; fMethod.textContent = '';
      const opt = (sel, v, label) => { const o = el('option', '', label); o.value = v; sel.append(o); };
      opt(fStyle, '', T('all styles'));
      for (const s of styles) opt(fStyle, s || '-', styleName(s));
      opt(fMethod, '', T('all methods'));
      for (const m of [...METHODS, SCENE]) if (clipsNow.some(c => c.method === m.key)) opt(fMethod, m.key, `${m.icon} ${m.name()}`);
      fStyle.value = [...fStyle.options].some(o => o.value === keep[0]) ? keep[0] : '';
      fMethod.value = [...fMethod.options].some(o => o.value === keep[1]) ? keep[1] : '';
      view.style = fStyle.value; view.method = fMethod.value;
    }

    function paintClips() {
      lTitle.textContent = T('Library ({n})', { n: clipsNow.length });
      grid.textContent = '';
      const shown = filter(clipsNow, view.style, view.method);
      if (!clipsNow.length) grid.append(el('div', 'libempty', T('No clips yet – the queue fills the library.')));
      for (const c of shown) {
        const it = el('div', 'libtile');
        const play = button('', T('Play into the dream as video: {p}', { p: c.prompt }), () => post(`/library/${encodeURIComponent(c.id)}/use`), 'libplay');
        const im = el('img'); im.src = c.thumb; im.alt = ''; im.loading = 'lazy'; play.append(im);
        const badges = el('div', 'libbadges');
        badges.append(el('span', '', methodOf(c.method).icon));
        if (c.style) badges.append(el('span', '', styleName(c.style)));
        if (c.sharp) { const hd = el('span', 'libhd', 'HD'); hd.title = T('Sharpened to 1080p'); badges.append(hd); }
        const acts = el('div', 'libacts');
        if (!c.sharp) acts.append(button('✨', T('Sharpen: upscale to 1080p on this Mac (a few minutes, while the dream rests)'), () => post(`/library/${encodeURIComponent(c.id)}/sharpen`).then(r => r && note(T('Sharpening is in the queue.')))));
        if (c.method !== 'scene') acts.append(button('↻', T("Roll anew: the same motif and style, the new clip takes this one's place"), () => post(`/library/${encodeURIComponent(c.id)}/replace`).then(r => r && note(T('A new version is in the queue.')))));
        if (opts.finder) acts.append(button('📂', T('Show in the Finder (for Resolume)'), () => post(`/library/${encodeURIComponent(c.id)}/reveal`)));
        acts.append(button('🗑', T('Delete from the library'), () => { if (confirm(T('Delete this clip for good?'))) post(`/library/${encodeURIComponent(c.id)}/delete`); }));
        it.title = `${journeyWay(c)}\n${(c.date || '').replace('T', ' ')} · ${c.model || ''}`;
        it.append(play, badges, acts);
        grid.append(it);
      }
    }

    async function fetchClips() {
      try {
        const r = await fetch('/library');
        if (!r.ok) return;
        const j = await r.json();
        clipsNow = Array.isArray(j.clips) ? j.clips : [];
        fillFilters(); paintClips();
      } catch (e) { /* offline: the next change brings them */ }
    }

    paintNew(); paintQueue(); paintClips(); fetchClips();
    return {
      queue(q) { queueNow = q || {}; paintChips(queueNow.styles); paintQueue(); paintNew(); },
      changed: fetchClips,
      get method() { return method; },
      motif: () => motif.value.trim(),
    };
  }

  const api = { mount, why, jobText, journeyWay, batchCount, filter, styleName, METHODS };
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.DreamLibrary = api;
})(typeof window !== 'undefined' ? window : globalThis);
