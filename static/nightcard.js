/* Dream – the night's plan in the panel and in Dream Control (#295): the owner's notes, "Plan the night" (Claude, or
   rules without it), the arc of the night as a band of colours with its peaks, the acts – each with its time, name,
   energy, world and motif, changeable by hand – the act that plays, and what Claude's shading did last. The markup is
   the page's; this file gives it its behaviour. Dream (dramaturgy.py) keeps and plays the plan.

     const card = NightCard.mount({ el: id => element, send: msg => …, full: true });   // full: the panel (acts editable)
     card.show(night);         // {"night": …} of Dream
     card.update();            // after the switch moved

   `say`, `arc`, `rows` and `edited` are pure (tests/js/nightcard.test.mjs). A global `NightCard`. */
(function (root) {
  'use strict';
  const T = (text, vars) => (root.I18N ? root.I18N.t(text, vars) : vars ? text.replace(/\{(\w+)\}/g, (m, k) => (k in vars ? vars[k] : m)) : text);
  const pick = (table, key, otherwise = '') => { const f = table.get(key); return typeof f === 'function' ? f() : otherwise; };
  const WORLDS = ['classic', 'deepsea', 'ink', 'etching', 'aurora'];
  const WORLD_NAMES = new Map([['classic', () => T('Classic')], ['deepsea', () => T('Bioluminescence')], ['ink', () => T('Ink & watercolour')],
    ['etching', () => T('Engraving')], ['aurora', () => T('Aurora')]]);
  const WHY = new Map([
    ['off', () => T('Claude is switched off – planned by the lines of your notes.')],
    ['noauth', () => T('Claude is not signed in – planned by the lines of your notes.')],
    ['offline', () => T('Claude cannot be reached – planned by the lines of your notes.')],
    ['budget', () => T('The Claude budget is spent – planned by the lines of your notes.')],
    ['busy', () => T('Claude is busy – planned by the lines of your notes.')],
    ['empty', () => T('Nothing to plan – write one line per part of the night.')]]);

  const color = c => (/^#[0-9a-f]{6}$/i.test(c || '') ? c : '#8866ff');

  // the status line: what the plan is and what plays
  function say(n) {
    const s = n || {}, p = s.plan, acts = p ? p.acts : [];
    if (s.st === 'making') return T('Claude plans the night … (up to a minute)');
    if (!p) return s.error ? pick(WHY, s.error, '') : T('No plan yet – write down how the night runs, then “Plan the night”.');
    const why = s.error && pick(WHY, s.error, '') ? pick(WHY, s.error, '') + ' ' : '';
    const by = p.by === 'claude' ? T('Planned by Claude') : p.by === 'rules' ? T('Planned by rules') : T('Changed by hand');
    const now = s.idx >= 0 && acts[s.idx] ? T('Plays: {n}. {name}', { n: s.idx + 1, name: acts[s.idx].name }) : T('No act plays.');
    return why + T('{by} · {k} acts · {now}', { by, k: acts.length, now });
  }

  // the arc of the night: a band of the acts' colours, each as wide as it lasts (or all alike), the peaks marked,
  // the act that plays outlined. [{left, width, colour, peak, now}] in per cent.
  function arc(n) {
    const s = n || {}, acts = (s.plan && s.plan.acts) || [];
    if (!acts.length) return [];
    const len = acts.map(a => Math.max(10, +a.mins || 0));
    const total = len.reduce((a, b) => a + b, 0);
    let left = 0;
    return acts.map((a, i) => {
      const w = 100 * len[i] / total, part = { left: +left.toFixed(2), width: +w.toFixed(2), colour: color(a.colour), peak: !!a.peak, now: i === s.idx, energy: +a.energy || 0 };
      left += w;
      return part;
    });
  }

  // the rows of the acts' list
  function rows(n) {
    const s = n || {}, acts = (s.plan && s.plan.acts) || [];
    return acts.map((a, i) => ({ i, at: a.at || '', name: a.name || '', energy: +a.energy || 0, world: WORLDS.includes(a.world) ? a.world : '',
      worldName: pick(WORLD_NAMES, a.world, ''), prompt: a.prompt || '', colour: color(a.colour), peak: !!a.peak, now: i === s.idx,
      mood: a.mood || '' }));
  }

  // the plan with one field of one act changed (what "Save changes" sends)
  function edited(plan, i, key, value) {
    const acts = plan.acts.map((a, j) => (j === i ? { ...a, [key]: key === 'energy' ? +value : key === 'peak' ? !!value : String(value) } : a));
    return { ...plan, acts };
  }

  function mount({ el, send, full }) {
    let now = {}, draft = null;
    const opt = (v, text) => { const o = document.createElement('option'); o.value = v; o.textContent = text; return o; };
    function drawArc() {
      const box = el('nightarc');
      if (!box) return;
      box.replaceChildren();
      for (const p of arc(now)) {
        const d = document.createElement('span');
        d.className = 'nightpart' + (p.peak ? ' peak' : '') + (p.now ? ' now' : '');
        d.style.left = p.left + '%'; d.style.width = p.width + '%'; d.style.background = p.colour;
        d.style.setProperty('--e', p.energy);
        box.append(d);
      }
    }
    function drawActs() {
      const box = el('nightacts');
      if (!box || !full) return;
      box.replaceChildren();
      const plan = draft || (now.plan && now.plan);
      for (const r of rows({ ...now, plan })) {
        const row = document.createElement('div');
        row.className = 'nightact' + (r.now ? ' now' : '');
        const sw = document.createElement('span'); sw.className = 'nightswatch' + (r.peak ? ' peak' : ''); sw.style.background = r.colour;
        sw.title = r.peak ? T('Peak') : r.mood;
        const at = document.createElement('input'); at.type = 'text'; at.value = r.at; at.placeholder = '21:00'; at.className = 'nightat';
        at.setAttribute('aria-label', T('Start (HH:MM)'));
        const name = document.createElement('input'); name.type = 'text'; name.value = r.name; name.className = 'nightname';
        name.setAttribute('aria-label', T('Name of the act'));
        const play = document.createElement('button'); play.className = 'btn'; play.textContent = '▶'; play.title = T('Play this act now');
        play.onclick = () => send({ night_go: r.i });
        const head = document.createElement('div'); head.className = 'nighthead'; head.append(sw, at, name, play);
        const en = document.createElement('input'); en.type = 'range'; en.min = 0; en.max = 1; en.step = 0.05; en.value = r.energy;
        const enl = document.createElement('label'); enl.className = 'nightenergy'; enl.textContent = T('Energy');
        enl.append(en);
        const world = document.createElement('select'); world.setAttribute('aria-label', T('Style world'));
        for (const w of WORLDS) world.append(opt(w, pick(WORLD_NAMES, w, w)));
        world.value = r.world || WORLDS[0];
        const mid = document.createElement('div'); mid.className = 'nightmid'; mid.append(enl, world);
        const prompt = document.createElement('textarea'); prompt.value = r.prompt; prompt.rows = 2; prompt.className = 'nightprompt';
        prompt.setAttribute('aria-label', T('Motif (prompt)'));
        const change = (key, v) => { draft = edited(draft || now.plan, r.i, key, v); el('nightsave').disabled = false; };
        at.onchange = () => change('at', at.value.trim());
        name.onchange = () => change('name', name.value.trim());
        en.oninput = () => change('energy', en.value);
        world.onchange = () => change('world', world.value);
        prompt.onchange = () => change('prompt', prompt.value.trim());
        row.append(head, mid, prompt);
        box.append(row);
      }
    }
    function update() {
      const on = el('night') && el('night').checked;
      const card = el('nightcard');
      if (card) card.classList.toggle('off', !on);
      const stat = el('nightstat'), words = say(now);
      if (stat && stat.textContent !== words) stat.textContent = words;
      const sh = el('nightshade');
      if (sh) sh.textContent = now.shade && on ? T('🎚 Claude shades the act: {why}', { why: now.shade.why || '…' }) : '';
      const acts = (now.plan && now.plan.acts) || [];
      for (const id of ['nightprev', 'nightnext']) { const b = el(id); if (b) b.disabled = !acts.length; }
      const make = el('nightmake');
      if (make) make.disabled = now.st === 'making';
    }
    if (el('nightmake')) el('nightmake').onclick = () => { const t = el('nightnotes').value.trim(); if (t) { send({ night_make: t }); now = { ...now, st: 'making' }; update(); } };
    if (el('nightsave')) el('nightsave').onclick = () => { if (draft) send({ night_edit: draft }); draft = null; el('nightsave').disabled = true; };
    if (el('nightprev')) el('nightprev').onclick = () => send({ night_go: 'prev' });
    if (el('nightnext')) el('nightnext').onclick = () => send({ night_go: 'next' });
    if (el('night')) el('night').addEventListener('change', update);
    return {
      show(n) {
        now = n || {};
        const notes = el('nightnotes');
        if (notes && now.plan && now.plan.notes && !notes.value && document.activeElement !== notes) notes.value = now.plan.notes;
        if (!draft || now.st === 'making') { draft = null; if (el('nightsave')) el('nightsave').disabled = true; drawActs(); }
        drawArc(); update();
      },
      update,
    };
  }

  const api = { say, arc, rows, edited, mount, WORLDS };
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.NightCard = api;
})(typeof window !== 'undefined' ? window : globalThis);
