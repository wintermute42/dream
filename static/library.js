/* Dream – the clip library (#316): a small area of its own, the same in the panel and in Dream Control, drawn whole by
   this file into the element the page gives it (so it can move into the new panel later as it is).

     const lib = DreamLibrary.mount(box, { btn: 'btn', finder: true, say: text => … });
     lib.queue(status);      // {"clipq": …} of Dream: the jobs, why the queue waits, held or not
     lib.changed();          // {"library": …}: the clips changed – fetched anew

   Three parts: a new job (motif, method, styles, count – "motif × styles × count" is the batch), the queue (one row per
   job: preview, method, place, state; "Hold"; ✕ per job) and the library (tiles with their picture, filters by style
   and method; a tap plays the clip into the dream as input "Video"; sharpen, roll anew, Finder, delete).
   Dream (library.py, clipqueue.py) keeps the files and the queue and computes only while the live dream rests.
   #320: the start clips – the owner's private scene book (scenebook.json in the config folder, "Import" puts one there):
   one row per scene with its clip, "Make the missing ones" queues every scene without a clip, ↻ rolls one anew, and an
   own clip of the library can take a scene's place. Every clip shows its style world; the filter has the worlds.
   `why`, `jobText`, `batchCount`, `filter`, `styleName`, `sceneSum` are pure (tests/js/library.test.mjs). A global `DreamLibrary`. */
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
    ['stations', () => T('A dream journey needs 2 to 4 motifs.')],
    // #320: what is wrong with a scene book
    ['book', () => T('Not a scene book (JSON with a list "scenes").')], ['id', () => T('Every scene needs its own id (a-z, 0-9, -).')],
    ['world', () => T('A scene names no world (a-z, 0-9, -).')], ['scene', () => T('A scene is not an object.')],
    ['nobook', () => T('No scene book yet – import one first.')], ['scenes', () => T('A scene book has 1 to 200 scenes.')],
    ['smethod', () => T('A scene has an unknown method (camera, journey, motion).')], ['sprompt', () => T('A scene has no motif.')],
    ['sstations', () => T('A scene has more than 3 further motifs.')], ['sstyle', () => T('A scene has an unknown style.')]]);
  const worldName = w => (root.WorldBand ? root.WorldBand.name(w) : String(w || ''));

  const styleName = key => (!key ? T('As the dream') : pick(STYLE_MODELS, key, String(key)));
  const methodOf = key => METHODS.find(m => m.key === key) || { key, icon: '✨', name: () => T('Sharpen'), tip: () => '' };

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
    const state = s.state === 'running' ? `${Math.round((+s.progress || 0) * 100)} %`
      : s.state === 'failed' ? T('failed') : T('waits');
    return { what, motif: journeyWay(s), state };
  }
  // the motif, or a journey's way through its motifs
  const journeyWay = c => (Array.isArray(c.stations) && c.stations.length > 1 ? c.stations.join(' → ') : String(c.prompt || ''));
  const batchCount = (styles, count) => Math.max(1, (styles || []).length) * Math.max(1, Math.min(MAX_COUNT, +count || 1));
  // the clips the filters let through (style "" = every style, "-" = as the dream; method "" = every method;
  // #320: world "" = every world, "-" = none)
  function filter(clips, style, method, world = '') {
    return (clips || []).filter(c => (!style || (style === '-' ? !c.style : c.style === style)) && (!method || c.method === method)
      && (!world || (world === '-' ? !c.world : c.world === world)));
  }
  // #320: the scene book at a glance – how many scenes, how many have their clip, wait in the queue, are missing
  function sceneSum(scenes) {
    const s = Array.isArray(scenes) ? scenes : [];
    const made = s.filter(x => x.clip).length, queued = s.filter(x => !x.clip && x.queued).length;
    return { total: s.length, made, queued, missing: s.length - made - queued };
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
    let book = { book: false, scenes: [] }, jobsSeen = -1;
    const view = { style: '', method: '', world: '' };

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
    make.append(motif, methods, stationBox, styleBox, more, countBox, noteLine);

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
    const fWorld = el('select'); fWorld.setAttribute('aria-label', T('Show the clips of one style world'));
    fStyle.onchange = () => { view.style = fStyle.value; paintClips(); };
    fMethod.onchange = () => { view.method = fMethod.value; paintClips(); };
    fWorld.onchange = () => { view.world = fWorld.value; paintClips(); };
    lHead.append(lTitle, fWorld, fStyle, fMethod);
    const grid = el('div', 'libgrid');
    lBox.append(lHead, grid);

    // ---- #320: the start clips of the scene book ----
    const sBox = el('details', 'libscenes'), sSum = el('summary', '', T('📖 Start clips (scene book)'));
    const sLine = el('div', 'libwhy'); sLine.setAttribute('role', 'status');
    const sActs = el('div', 'libcount');
    const sMake = button('', '', async () => {
      sMake.disabled = true;
      const r = await post('/library/scenes/make');
      if (r) note(r.added ? T('{n} start clips into the queue.', { n: r.added }) : T('Every scene has its clip.'));
      fetchScenes();
    }, 'libadd');
    const pickFile = el('input'); pickFile.type = 'file'; pickFile.accept = '.json,application/json'; pickFile.hidden = true;
    const sImport = button(T('📥 Import'), T('Import a scene book (JSON) – it stays private in the config folder of this Mac'), () => pickFile.click());
    pickFile.onchange = async () => {
      const f = pickFile.files && pickFile.files[0]; pickFile.value = '';
      if (!f) return;
      let data;
      try { data = JSON.parse(await f.text()); } catch (e) { note(pick(ERRORS, 'book')); return; }
      const r = await post('/library/scenes/import', data);
      if (r) note(T('Scene book with {n} scenes imported.', { n: r.scenes }));
      fetchScenes();
    };
    sActs.append(sImport, pickFile, sMake);
    const sRows = el('div', 'librows');
    sBox.append(sSum, sLine, sActs, sRows);
    box.append(make, qBox, lBox, sBox);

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
      const worlds = [...new Set(clipsNow.map(c => c.world || ''))];
      const keep = [fStyle.value, fMethod.value, fWorld.value];
      fStyle.textContent = ''; fMethod.textContent = ''; fWorld.textContent = '';
      const opt = (sel, v, label) => { const o = el('option', '', label); o.value = v; sel.append(o); };
      opt(fWorld, '', T('all worlds'));
      for (const w of worlds) opt(fWorld, w || '-', w ? worldName(w) : T('no world'));
      fWorld.hidden = worlds.length < 2 && !worlds[0];
      fWorld.value = [...fWorld.options].some(o => o.value === keep[2]) ? keep[2] : '';
      view.world = fWorld.value;
      opt(fStyle, '', T('all styles'));
      for (const s of styles) opt(fStyle, s || '-', styleName(s));
      opt(fMethod, '', T('all methods'));
      for (const m of METHODS) if (clipsNow.some(c => c.method === m.key)) opt(fMethod, m.key, `${m.icon} ${m.name()}`);
      fStyle.value = [...fStyle.options].some(o => o.value === keep[0]) ? keep[0] : '';
      fMethod.value = [...fMethod.options].some(o => o.value === keep[1]) ? keep[1] : '';
      view.style = fStyle.value; view.method = fMethod.value;
    }

    function paintClips() {
      lTitle.textContent = T('Library ({n})', { n: clipsNow.length });
      grid.textContent = '';
      const shown = filter(clipsNow, view.style, view.method, view.world);
      if (!clipsNow.length) grid.append(el('div', 'libempty', T('No clips yet – the queue fills the library.')));
      for (const c of shown) {
        const it = el('div', 'libtile');
        const play = button('', T('Play into the dream as video: {p}', { p: c.prompt }), () => post(`/library/${encodeURIComponent(c.id)}/use`), 'libplay');
        const im = el('img'); im.src = c.thumb; im.alt = ''; im.loading = 'lazy'; play.append(im);
        const badges = el('div', 'libbadges');
        badges.append(el('span', '', methodOf(c.method).icon));
        if (c.world) { const w = el('span', 'libworld', worldName(c.world)); w.title = T('Style world: {w} – the autopilot plays it in this world', { w: worldName(c.world) }); badges.append(w); }
        if (c.style) badges.append(el('span', '', styleName(c.style)));
        if (c.sharp) { const hd = el('span', 'libhd', 'HD'); hd.title = T('Sharpened to 1080p'); badges.append(hd); }
        const acts = el('div', 'libacts');
        if (!c.sharp) acts.append(button('✨', T('Sharpen: upscale to 1080p on this Mac (a few minutes, while the dream rests)'), () => post(`/library/${encodeURIComponent(c.id)}/sharpen`).then(r => r && note(T('Sharpening is in the queue.')))));
        acts.append(button('↻', T("Roll anew: the same motif and style, the new clip takes this one's place"), () => post(`/library/${encodeURIComponent(c.id)}/replace`).then(r => r && note(T('A new version is in the queue.')))));
        if (opts.finder) acts.append(button('📂', T('Show in the Finder (for Resolume)'), () => post(`/library/${encodeURIComponent(c.id)}/reveal`)));
        acts.append(button('🗑', T('Delete from the library'), () => { if (confirm(T('Delete this clip for good?'))) post(`/library/${encodeURIComponent(c.id)}/delete`); }));
        it.title = `${journeyWay(c)}\n${(c.date || '').replace('T', ' ')} · ${c.model || ''}`;
        it.append(play, badges, acts);
        grid.append(it);
      }
    }

    // #320: one row per scene – its clip (or what it waits for), ↻ roll anew, or an own clip of the library in its place
    function paintScenes() {
      const scenes = book.scenes || [], sum = sceneSum(scenes);
      sBox.hidden = false;
      sLine.textContent = !book.book ? (book.broken ? T('The scene book in the config folder cannot be read – import it again.')
        : T('No scene book yet. Import your own (JSON): it stays on this Mac, the clips are made here while the dream rests.'))
        : T('{n} scenes · {m} with clip · {q} in the queue · {x} missing', { n: sum.total, m: sum.made, q: sum.queued, x: sum.missing });
      sMake.textContent = sum.missing ? T('➕ Make the missing ({n})', { n: sum.missing }) : T('➕ Make the missing');
      sMake.title = T('Every scene without a clip into the queue – computed on this Mac while the dream rests');
      sMake.disabled = !book.book || !sum.missing;
      sRows.textContent = '';
      const own = clipsNow.filter(c => !c.scene);
      for (const s of scenes) {
        const row = el('div', 'librow libscene'); row.dataset.state = s.clip ? 'made' : s.queued ? 'waiting' : 'missing';
        const pv = el('div', 'libpv');
        if (s.clip) {
          const play = button('', T('Play into the dream as video: {p}', { p: s.prompt }), () => post(`/library/${encodeURIComponent(s.clip.id)}/use`), 'libplay');
          const im = el('img'); im.src = s.clip.thumb; im.alt = ''; im.loading = 'lazy'; play.append(im); pv.append(play);
        } else pv.textContent = methodOf(s.made_as || s.method).icon;
        const mid = el('div', 'libmid');
        mid.append(el('div', 'libwhat', `${worldName(s.world)} · ${methodOf(s.made_as || s.method).name()}`));
        const motifLine = el('div', 'libmotif', journeyWay({ prompt: s.prompt, stations: [s.prompt, ...(s.stations || [])] }));
        motifLine.title = motifLine.textContent; mid.append(motifLine);
        const side = el('div', 'libside');
        side.append(el('span', 'libstate', s.clip ? '✓' : s.queued ? T('waits') : T('missing')));
        const acts = el('div', 'libacts');
        if (s.clip) acts.append(button('↻', T("Roll anew: the same scene, the new clip takes this one's place"), () => post(`/library/${encodeURIComponent(s.clip.id)}/replace`).then(r => r && note(T('A new version is in the queue.')))));
        if (own.length) {
          const sel = el('select', 'libown'); sel.setAttribute('aria-label', T('Use an own clip of the library for this scene'));
          sel.title = sel.getAttribute('aria-label');
          const o0 = el('option', '', T('own clip …')); o0.value = ''; sel.append(o0);
          for (const c of own) { const o = el('option', '', String(c.prompt || c.id).slice(0, 40)); o.value = c.id; sel.append(o); }
          sel.onchange = () => { if (sel.value) post(`/library/${encodeURIComponent(sel.value)}/scene`, { scene: s.id }).then(r => r && note(T('Your clip now stands for this scene.'))); };
          acts.append(sel);
        }
        row.append(pv, mid, side, acts);
        sRows.append(row);
      }
    }

    async function fetchScenes() {
      try {
        const r = await fetch('/library/scenes');
        if (!r.ok) return;
        book = await r.json();
        paintScenes();
      } catch (e) { /* offline */ }
    }

    async function fetchClips() {
      try {
        const r = await fetch('/library');
        if (!r.ok) return;
        const j = await r.json();
        clipsNow = Array.isArray(j.clips) ? j.clips : [];
        fillFilters(); paintClips();
      } catch (e) { /* offline: the next change brings them */ }
      fetchScenes();
    }

    paintNew(); paintQueue(); paintClips(); fetchClips();
    return {
      queue(q) {
        queueNow = q || {}; paintChips(queueNow.styles); paintQueue(); paintNew();
        const n = (queueNow.jobs || []).length;
        if (n !== jobsSeen) { jobsSeen = n; fetchScenes(); }   // #320: a scene went into the queue or out of it
      },
      changed: fetchClips,
      get method() { return method; },
      motif: () => motif.value.trim(),
    };
  }

  const api = { mount, why, jobText, journeyWay, batchCount, filter, styleName, sceneSum, METHODS };
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.DreamLibrary = api;
})(typeof window !== 'undefined' ? window : globalThis);
