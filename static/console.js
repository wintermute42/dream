// #291, #357: the panel – the wiring of static/console.html, Dream's start page. It talks to Dream over /ctl like every
// panel: it hears the shared state and every change of it, and sends changes; the looks are Dream's (looks.py). The
// picture is the stage itself, held in a frame (/setup?embed=1): it computes there, and lends what the music and the
// body add to the sliders right now (`DreamBridge.console`). Its own (old) panel is shown over this one as the setup
// (`DreamHost`: the frame asks back through it). The rules are static/consolecore.js (tested in Node).
(() => {
  'use strict';
  const T = I18N.t;
  const C = window.DreamConsole;
  const $ = id => document.getElementById(id);
  const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
  const pref = DreamCommon.prefs('dream-console-');
  const num = (v, d = 0) => { const s = (+v).toFixed(d); return I18N.lang === 'de' ? s.replace('.', ',') : s; };
  I18N.apply();
  document.querySelectorAll('.langsw button').forEach(b => {
    b.setAttribute('aria-pressed', b.dataset.lang === I18N.lang); b.onclick = () => I18N.setLang(b.dataset.lang); });

  // ---------- the line to Dream ----------
  let ws = null, state = {}, schema = {}, homes = {}, looks = null, recOn = false, fps = 0;
  const send = m => { if (ws && ws.readyState === 1) ws.send(JSON.stringify(m)); };
  const setKey = (k, v) => { state[k] = v; send({ set: { [k]: v } }); };
  let sayTimer = 0;
  function say(t, box = $('say')) { box.textContent = t; clearTimeout(sayTimer); if (box === $('say')) sayTimer = setTimeout(() => { box.textContent = ''; }, 4000); }

  // ---------- the stage: in the frame, it computes here (#357) ----------
  const stageWin = () => { try { return $('stage').contentWindow; } catch (e) { return null; } };
  function bridge() {
    try { const w = stageWin(); return (w && w.DreamBridge && w.DreamBridge.console) || null; } catch (e) { return null; }
  }
  // the view: the panel, the picture alone (H) or the setup (the stage's own panel over this one)
  let view = 'panel';
  function setView(v) {
    view = v;
    document.body.classList.toggle('picture-only', v === 'picture');
    document.body.classList.toggle('setup', v === 'setup');
    $('stage').tabIndex = v === 'panel' ? -1 : 0;
    const b = bridge();
    if (b && b.setup) b.setup(v === 'setup');
    if (v === 'setup') { try { $('stage').focus(); } catch (e) { /* still loading */ } } else window.focus();
  }
  const fullscreen = () => (document.fullscreenElement ? document.exitFullscreen() : $('frame').requestFullscreen()).catch(() => {});
  // what the stage in the frame asks of this page: its keys H and F, and "back" from the setup
  window.DreamHost = {
    key: k => { if (k === 'f') fullscreen(); else if (k === 'h') setView(view === 'panel' ? 'picture' : 'panel'); },
    back: () => setView('panel'),
  };
  $('stage').src = '/setup?embed=1';
  $('setup').onclick = () => setView('setup');
  $('back').onclick = () => setView('panel');
  const openOut = () => window.open('/output', 'dream-output', 'popup,width=960,height=540');
  $('openout').onclick = openOut; $('openout2').onclick = openOut;
  // the stage's keys work here as on the stage: H and F are this page's, Escape leaves the setup or the picture, the
  // rest goes to the stage (Space, T, S, Q, D, K, L, E – and V, held, with its release)
  const typing = e => { const t = e.target; return t && (t.tagName === 'TEXTAREA' || t.tagName === 'SELECT' || (t.tagName === 'INPUT' && !['checkbox', 'range', 'radio', 'button'].includes(t.type)) || t.isContentEditable); };
  function forward(e) {
    const w = stageWin();
    if (!w || !w.document) return;
    try { w.document.dispatchEvent(new w.KeyboardEvent(e.type, { key: e.key, code: e.code, repeat: e.repeat, bubbles: true, cancelable: true })); } catch (err) { /* the stage is loading */ }
  }
  addEventListener('keydown', e => {
    if (e.metaKey || e.ctrlKey || e.altKey || typing(e) || $('finedlg').open) return;
    const k = e.key.toLowerCase();
    if (k === 'escape') { if (view !== 'panel') setView('panel'); return; }
    if (e.repeat && k !== 'v') return;
    if (k === 'h') { window.DreamHost.key('h'); return; }
    if (k === 'f') { fullscreen(); return; }
    if (k === ' ') e.preventDefault();               // not a scroll, not a press of the button in focus
    forward(e);
  });
  addEventListener('keyup', e => { if ((e.key === 'v' || e.key === 'V') && !typing(e)) forward(e); });

  // ---------- the fine settings: a window over the panel (#357: the layout never changes) ----------
  let fineOpen = null;
  document.querySelectorAll('details.fine').forEach(d => {
    d.querySelector('summary').addEventListener('click', e => {
      e.preventDefault();
      const row = d.querySelector('.row');
      if (!row) return;
      fineOpen = { d, row };
      $('finedlg-h').textContent = T('Fine settings') + ' · ' + T(d.dataset.title || '');
      $('finedlg-body').append(row);
      $('finedlg').showModal();
    });
  });
  $('finedlg').addEventListener('close', () => { if (fineOpen) { fineOpen.d.append(fineOpen.row); fineOpen = null; } });
  $('finedlg-x').onclick = () => $('finedlg').close();
  $('finedlg').addEventListener('click', e => { if (e.target === $('finedlg')) $('finedlg').close(); });   // a click outside

  // ---------- generic controls: an element whose id is a setting ----------
  // a range, a checkbox, a select or a number input with the id of a setting sends it and shows what Dream says
  const plain = [...document.querySelectorAll('input[id], select[id]')].filter(e => !['motif', 'insp-word', 'tile-word', 'move_mode'].includes(e.id) && !e.closest('.mains'));
  for (const e of plain) {
    const ev = e.type === 'range' ? 'input' : 'change';
    e.addEventListener(ev, () => {
      if (!(e.id in state)) return;
      const v = e.type === 'checkbox' ? e.checked : (e.type === 'range' || e.type === 'number') ? +e.value : e.value;
      setKey(e.id, v);
      showAll();          // Dream does not echo a change to its sender: what depends on it (the folds' lines, the playlist's note) shows now
    });
  }
  function showPlain() {
    for (const e of plain) {
      if (!(e.id in state) || document.activeElement === e && e.type !== 'checkbox') continue;
      if (e.type === 'checkbox') e.checked = !!state[e.id];
      else if (String(e.value) !== String(state[e.id])) e.value = state[e.id];
    }
  }
  const sliders = DreamSliders.create({ on: k => k === 'move_mode' ? state.move_mode !== 'off' : k === 'music' ? state.music !== 'off' : !!state[k] });

  // ---------- the main sliders ----------
  const NAMES = { room: T('Transform the room'), me: T('Transform me'), aura: T('Aura'), live: T('Liveliness'), share: T('Dream share'), turn: T('Rotation'), zoom: T('Zoom'),
    colour: T('Colour'), fx: T('Effects'), bright: T('Brightness') };
  const HINTS = {
    room: T('How much the AI transforms the picture (today: “Transformation”)'),
    live: T('How alive the dream stays on its own (today: “Drift”)'),
    share: T('Dream share (how much of the last picture flows along)'),
    turn: T('How the picture turns – left of the middle the other way'),
    zoom: T('Into the picture or out of it (today: “Zoom pull”)'),
    colour: T('How fast the colours wander (today: “Colour drift”)'),
    fx: T('How strongly the effect groups act'),
    bright: T('Master brightness of the output'),
  };
  const PLAYER_NAMES = { hand: T('hand'), music: T('music'), body: T('body'), auto: T('autopilot') };
  const mains = {};
  for (const s of C.MAIN.filter(m => m.key)) {        // #357: a slider without a setting yet is not shown
    const box = el('div', 'ms'), head = el('div', 'mshead'), name = el('label', 'msname', NAMES[s.id]), val = el('span', 'msval');
    const dots = el('span', 'msdots');
    dots.setAttribute('aria-hidden', 'true');
    const dot = {};
    for (const p of C.PLAYERS) { dot[p] = el('i', 'p-' + p); dot[p].title = PLAYER_NAMES[p]; dots.append(dot[p]); }
    head.append(name, dots, val);
    const track = el('div', 'mstrack'), input = el('input'), mods = el('div', 'msmods');
    input.type = 'range'; input.min = 0; input.max = 1; input.step = 0.005; input.id = 'main-' + s.id;
    name.htmlFor = input.id; box.title = HINTS[s.id];
    track.append(mods, input); box.append(head, track);
    $('mains' + s.stage).append(box);
    const item = mains[s.id] = { s, box, input, val, dot, mods, marks: {}, bars: '' };
    input.addEventListener('input', () => {
      const r = schema[s.key];
      if (!s.key || !r) return;
      const v = C.value(+input.value, r);
      item.marks.hand = performance.now() / 1000;
      const b = bridge(); if (b && b.hand) b.hand(s.key);
      setKey(s.key, s.key === 'master' ? +v.toFixed(3) : v);
      showMain(item);
    });
  }
  function mainValue(item) {
    if (item.s.key) return state[item.s.key];
    return looks && looks.now ? looks.now[item.s.id] || 0 : 0;     // no setting yet: what the last look set
  }
  function showMain(item) {
    const { s, input, box, val } = item, r = s.key ? schema[s.key] : { lo: 0, hi: 1 };
    const active = C.sliderActive(s, state), v = mainValue(item);
    box.classList.toggle('inactive', !active);
    input.disabled = !active;
    const u = C.share(+v || 0, r);
    if (document.activeElement !== input || !active) input.value = u;
    val.textContent = s.id === 'turn' ? num(v, 1) : s.id === 'zoom' ? (v > 0 ? T('in {v}', { v: num(v * 1000) }) : v < 0 ? T('out {v}', { v: num(-v * 1000) }) : '0')
      : num(u * 100) + ' %';
  }
  const showMains = () => Object.values(mains).forEach(showMain);

  // who moves it now – the dots and the bars of the music and the body (about 15 times a second, only while visible)
  function players() { return { music: state.music && state.music !== 'off', body: state.move_mode && state.move_mode !== 'off', auto: !!state.auto }; }
  function tick() {
    if (document.hidden) return;
    const b = bridge(), live = b ? safeLive(b) : null, now = performance.now() / 1000, pl = players();
    if (!!b !== stageSeen) { stageSeen = !!b; showStatus(); }
    for (const item of Object.values(mains)) {
      const { s } = item, r = s.key && schema[s.key];
      const part = live && s.key && live[s.key] ? live[s.key] : {};
      const spread = r ? r.hi - r.lo : 1;
      const rel = { music: (part.music || 0) / spread, body: (part.body || 0) / spread };
      const on = C.playing({ marks: item.marks, live: rel, players: pl, now });
      for (const p of C.PLAYERS) { item.dot[p].style.opacity = (0.15 + 0.85 * on[p]).toFixed(2); item.dot[p].classList.toggle('lit', on[p] > 0.05); }
      const bars = r ? C.bars(+item.input.value, rel, pl) : [];
      const key = bars.map(x => x.player + x.from.toFixed(3) + x.to.toFixed(3)).join('|');
      if (key !== item.bars) {
        item.bars = key; item.mods.textContent = '';
        for (const x of bars) { const i = el('i', 'p-' + x.player); i.style.left = (x.from * 100) + '%'; i.style.width = Math.max(0.6, (x.to - x.from) * 100) + '%'; item.mods.append(i); }
      }
    }
    const lit = (id, on) => $(id).classList.toggle('lit', on);
    lit('lamp-music', pl.music && !!live && Math.abs(live.beat || 0) > 0.3);
    lit('lamp-body', !!state.clutch && state.move_mode === 'dance' || (pl.body && state.move_mode !== 'dance'));
    lit('lamp-auto', pl.auto);
    $('frame').classList.toggle('clutch', !!state.clutch && state.move_mode === 'dance');
  }
  function safeLive(b) { try { return b.live(); } catch (e) { return null; } }
  setInterval(tick, 66);

  // ---------- the players ----------
  function showPlayers() {
    const pl = players(), press = (id, on) => { $(id).setAttribute('aria-pressed', String(on)); $(id).classList.toggle('on', on); };
    press('sw-music', pl.music); press('sw-auto', pl.auto);
    const dance = state.move_mode === 'dance';
    press('sw-body', dance ? !!state.clutch : pl.body);
    $('sw-body').textContent = '';
    $('sw-body').append(el('span', 'dot'), dance ? T('🕺 Body · clutch') : T('🕺 Body'));
    $('pl-music').classList.toggle('inactive', !pl.music); $('pl-auto').classList.toggle('inactive', !pl.auto);
    $('pl-body').classList.toggle('inactive', !pl.body || (dance && !state.clutch));
    // #357: greyed with the reason – in the tooltip of the row
    $('pl-music').title = pl.music ? '' : T('Off – the music moves nothing. 🎵 Music switches it on.');
    $('pl-auto').title = pl.auto ? '' : T('Off – 🤖 Autopilot switches it on.');
    $('pl-body').title = !pl.body ? T('Off – choose who reads the body.') : dance && !state.clutch ? T('Clutch released: only the hand acts.') : '';
    if (document.activeElement !== $('move_mode')) $('move_mode').value = state.move_mode || 'off';
    $('bodyhint').textContent = state.move_mode === 'off' ? T('Choose who reads the body.')
      : dance ? (state.clutch ? T('Clutch engaged: the dance acts. Released, the values glide back to the hand.') : T('Clutch released: only the hand acts.'))
        : T('{m} acts without the clutch.', { m: state.move_mode === 'mood' ? T('Mood') : 'Flowtrack' });
  }
  let musicWas = 'mic';
  $('sw-music').onclick = () => { if (state.music !== 'off') { musicWas = state.music; setKey('music', 'off'); } else setKey('music', musicWas || 'mic'); showPlayers(); };
  $('sw-auto').onclick = () => { setKey('auto', !state.auto); showPlayers(); };
  let bodyWas = pref('body') || 'dance';
  $('sw-body').onclick = () => {
    if (state.move_mode === 'dance') setKey('clutch', !state.clutch);
    else if (state.move_mode === 'off') setKey('move_mode', bodyWas);
    else { bodyWas = state.move_mode; pref('body', bodyWas); setKey('move_mode', 'off'); }
    showPlayers();
  };
  $('move_mode').onchange = () => { const m = $('move_mode').value; if (m !== 'off') { bodyWas = m; pref('body', m); } setKey('move_mode', m); showPlayers(); };
  [['auto', T('Automatic')], ['Pulse', T('Pulse – flash and push on the beat')], ['Jolt', T('Jolt – spin jolt on the beat')],
    ['Jump', T('Jump – new motif every 2nd beat')], ['Flow', T('Flow – soft, lots of colour')]]
    .forEach(([v, t]) => { const o = el('option', null, t); o.value = v; $('music_pattern').append(o); });
  $('tap').onclick = () => send({ cmd: 'tap' });
  $('tapoff').onclick = () => send({ cmd: 'tapoff' });

  // ---------- the looks ----------
  const FIXED_NAMES = { mirror: T('Mirror'), aura: T('Aura'), dreamme: T('Me in the dream'), costume: T('Costume') };
  const TRANS_NAMES = s => (s === 0 ? T('Cut') : s + ' s');
  let disarm = {};
  function renderLooks() {
    const pads = $('pads'); pads.textContent = '';
    if (!looks) return;
    const cur = looks.now && looks.now.id;
    const pad = (id, icon, name, opts = {}) => {
      const b = el('button', 'btn pad' + (opts.fixed ? ' fixed' : '') + (opts.empty ? ' empty' : '')), wrap = el('div', 'padbox');
      b.append(el('span', 'ic', icon), el('span', 'nm', name));
      b.dataset.id = id;
      const playing = id === cur;
      b.classList.toggle('on', playing);
      b.setAttribute('aria-pressed', String(playing));
      const what = opts.empty ? T('Free pad: hold to keep the stand of now here') : opts.fixed ? T('Fixed look: sets only the sliders and switches the camera on – motif, inspirations and effects stay. Cannot be changed or deleted.')
        : T('Tap: play · hold: keep the stand of now here');
      const changed = playing && opts.values && C.lookChanged(opts.values, state);
      b.classList.toggle('changed', !!changed);
      b.title = (opts.empty ? '' : name + ' – ') + (changed ? T('changed since it was played') + ' · ' : '') + what;
      press(b, opts);
      wrap.append(b);
      if (opts.slot != null && !opts.empty) {
        const x = el('button', 'btn del', disarm[opts.slot] ? T('Delete?') : '✕');
        x.setAttribute('aria-label', T('Delete the look “{n}”', { n: name }));
        x.onclick = () => {
          if (!disarm[opts.slot]) { disarm[opts.slot] = setTimeout(() => { delete disarm[opts.slot]; renderLooks(); }, 3000); renderLooks(); return; }
          clearTimeout(disarm[opts.slot]); delete disarm[opts.slot];
          send({ looks: { delete: opts.slot } }); say(T('Look deleted.'));
        };
        wrap.append(x);
      }
      pads.append(wrap);
    };
    for (const f of looks.fixed) pad(f.id, f.icon, FIXED_NAMES[f.id] || f.name, { fixed: true, values: f.values });
    looks.own.forEach((o, i) => pad('own:' + i, o ? '★' : '＋', o ? o.name : T('free'), { slot: i, empty: !o, values: o && o.values }));
    const tr = $('trans'); tr.textContent = '';
    tr.append(el('span', 'seglabel', T('Transition')));
    for (const s of looks.transitions) {
      const b = el('button', s === looks.secs ? 'on' : '', TRANS_NAMES(s));
      b.setAttribute('aria-pressed', String(s === looks.secs));
      b.onclick = () => send({ looks: { secs: s } });
      tr.append(b);
    }
  }
  // a tap plays, a long press keeps (only on an own pad); Enter plays, Shift+Enter keeps
  function press(b, opts) {
    let timer = 0, long = false;
    const keep = () => {
      if (opts.fixed) { say(T('A fixed look cannot be changed – hold a free pad or one of your own.')); return; }
      // the input picture or clip as the stage that opened this panel knows it; without the stage Dream takes the one it fed in last
      const b = bridge(), live = b ? safeLive(b) : null, m = { keep: opts.slot, name: C.lookName(state.prompt, T('Look {n}', { n: opts.slot + 1 })) };
      if (live && 'src' in live) m.media = live.src;
      send({ looks: m });
      say(T('Kept on pad {n}.', { n: opts.slot + 1 }));
    };
    const play = () => {
      if (opts.empty) { say(T('Free pad – hold it to keep the stand of now here.')); return; }
      send({ looks: { play: b.dataset.id } });
    };
    b.addEventListener('pointerdown', e => { if (e.button !== 0) return; long = false; b.classList.add('holding'); timer = setTimeout(() => { long = true; b.classList.remove('holding'); keep(); }, C.LONG_MS); });
    const stop = () => { clearTimeout(timer); b.classList.remove('holding'); };
    b.addEventListener('pointerup', stop); b.addEventListener('pointerleave', stop); b.addEventListener('pointercancel', stop);
    b.addEventListener('click', e => { if (long) { long = false; return; } if (e.detail === 0) return; play(); });
    b.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); if (e.shiftKey) keep(); else play(); } });
    b.addEventListener('contextmenu', e => e.preventDefault());
  }

  // ---------- 1 source ----------
  const INPUT_NAMES = { dream: T('🌙 Dream only'), cam: T('📷 Camera'), img: T('🖼 Picture'), vid: T('🎞 Video'), flow: T('✨ Light trails') };
  $('inputs').querySelectorAll('button').forEach(b => { b.onclick = () => { setKey('mode', b.dataset.m); showSource(); }; });
  // inspirations (static/inspire.js): the setting `inspire` holds the words; the motif is the prompt alone
  const INSP_NAMES = { leaves: T('Leaves'), flowers: T('Flowers'), rainbow: T('Rainbow'), butterflies: T('Butterflies'), stars: T('Stars'), crystals: T('Crystals') };
  const inspName = w => INSP_NAMES[w.toLowerCase()] || w;
  const inspire = w => { setKey('inspire', DreamInspire.toggle(state.inspire, w)); showSource(); };
  const padWords = () => ((looks && looks.tiles) || []).filter(Boolean).map(w => w.toLowerCase());
  // a word that is on but on no pad (typed in the field) shows as a tile of its own while it is on
  const shownWords = () => DreamInspire.parse(state.inspire).filter(w => !padWords().includes(w.toLowerCase()));
  // the six pads: a tap brings the word in or fades it out; a long press (or a tap on an empty pad) edits the pad
  let editing = -1;
  function editTile(i) {
    editing = i; $('tile-edit').hidden = false;
    $('tile-l').textContent = T('Pad {n}', { n: i + 1 });
    $('tile-word').value = (looks.tiles || [])[i] || ''; $('tile-word').focus(); $('tile-word').select();
  }
  const closeEdit = () => { editing = -1; $('tile-edit').hidden = true; };
  const saveTile = word => { if (editing < 0) return; send({ looks: { tile: editing, word } }); closeEdit(); };
  $('tile-ok').onclick = () => { const w = $('tile-word').value.trim(); if (w) saveTile(w); };
  $('tile-clear').onclick = () => saveTile('');
  $('tile-cancel').onclick = closeEdit;
  $('tile-word').addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); $('tile-ok').click(); } if (e.key === 'Escape') closeEdit(); });
  function tilePress(b, i, word) {
    let timer = 0, long = false;
    b.addEventListener('pointerdown', e => { if (e.button !== 0) return; long = false; b.classList.add('holding'); timer = setTimeout(() => { long = true; b.classList.remove('holding'); editTile(i); }, C.LONG_MS); });
    const stop = () => { clearTimeout(timer); b.classList.remove('holding'); };
    b.addEventListener('pointerup', stop); b.addEventListener('pointerleave', stop); b.addEventListener('pointercancel', stop);
    b.addEventListener('click', e => { if (long) { long = false; return; } if (e.detail === 0) return; if (word) inspire(word); else editTile(i); });
    b.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); if (e.shiftKey || !word) editTile(i); else inspire(word); } });
    b.addEventListener('contextmenu', e => e.preventDefault());
  }
  function renderInspirations() {
    $('ings').textContent = '';
    ((looks && looks.tiles) || []).forEach((w, i) => {
      const b = el('button', 'btn tile' + (w ? '' : ' free')); b.dataset.word = w || ''; b.dataset.tile = String(i);
      b.append(el('span', 'ic', w ? C.inspireIcon(w) : '＋'), el('span', null, w ? inspName(w) : T('free')));
      b.title = w ? T('Brings “{w}” into the dream – tap again to fade it out. Hold: another word or empty.', { w }) : T('Free pad – tap to give it a word');
      tilePress(b, i, w);
      $('ings').append(b);
    });
    for (const w of shownWords()) {
      const b = el('button', 'btn tile'); b.dataset.word = w; b.append(el('span', 'ic', '✦'), el('span', null, w));
      b.title = T('Brings “{w}” into the dream – tap again to fade it out', { w });
      b.onclick = () => inspire(w);
      $('ings').append(b);
    }
  }
  let ownShown = '';
  const addWord = () => { const w = $('insp-word').value.trim(); if (!w) return; inspire(w); $('insp-word').value = ''; };
  $('insp-add').onclick = addWord;
  $('insp-word').addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); addWord(); } });
  const sendMotif = () => {
    const next = $('motif').value.trim();
    if (next && next !== state.prompt) setKey('prompt', next);
  };
  $('motif').addEventListener('change', sendMotif);
  $('motif').addEventListener('keydown', e => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendMotif(); $('motif').blur(); } });
  function showSource() {
    $('inputs').querySelectorAll('button').forEach(b => { const on = b.dataset.m === state.mode; b.classList.toggle('on', on); b.setAttribute('aria-pressed', String(on)); });
    const motif = String(state.prompt || ''), on = DreamInspire.parse(state.inspire).map(w => w.toLowerCase());
    if (document.activeElement !== $('motif')) $('motif').value = motif;
    const own = shownWords().join('|') + '/' + JSON.stringify((looks && looks.tiles) || []);
    if (own !== ownShown) { ownShown = own; renderInspirations(); }
    $('ings').querySelectorAll('button').forEach(b => { const o = !!b.dataset.word && on.includes(b.dataset.word.toLowerCase()); b.classList.toggle('on', o); b.setAttribute('aria-pressed', String(o)); });
    $('sg-src').textContent = INPUT_NAMES[state.mode] || '';
    const words = DreamInspire.parse(state.inspire), sign = motif.length > 48 ? motif.slice(0, 47) + '…' : motif;
    $('sg-motif').textContent = (sign ? '“' + sign + '”' : '') + (words.length ? ' ✦ ' + words.join(' · ') : '');
    $('sg-motif').title = motif;
  }
  // "Make": the motif is the one prompt – with the inspirations woven in, as the dream has them settled
  const askMake = kind => {
    const prompt = DreamInspire.prompt(state.prompt, DreamInspire.track(null, state.inspire, 0, false), 0);
    send({ cmd: 'make', arg: { kind, prompt } }); say(T('Sent to the stage …'), $('makestate'));
  };
  $('makeimg').onclick = () => askMake('img');
  $('makeclip').onclick = () => askMake('clip');
  $('srcclear').onclick = () => send({ cmd: state.mode === 'vid' ? 'vidclear' : 'imgclear' });
  const { act: galleryAct } = DreamCommon.gallery({ say: t => say(t, $('makestate')), undoBox: $('gundo'), fedIn: T('Fed in.') });
  function renderGallery(list) {
    const box = $('gallery'); box.textContent = '';
    if (!list.length) box.append(el('div', 'hint', T('Empty – “Make a picture” fills it.')));
    // only what Dream itself makes: an id of letters and digits, a picture under /media/ – anything else is not shown
    for (const g of list) {
      const id = String((g && g.id) || ''), thumb = String((g && g.thumb) || '');
      if (!/^[\w-]{1,64}$/.test(id) || !/^\/media\/[\w.-]{1,128}$/.test(thumb)) continue;
      const it = el('div', 'gitem'), use = el('button', 'btn guse'), im = el('img');
      im.src = '/media/' + encodeURIComponent(thumb.slice(7)); im.alt = ''; use.append(im);
      use.setAttribute('aria-label', g.kind === 'clip' ? T('Feed in the clip as video: {p}', { p: g.prompt }) : T('Feed in the picture: {p}', { p: g.prompt }));
      use.title = g.prompt; use.onclick = () => galleryAct(id, 'use');
      const acts = el('div', 'gacts');
      const sv = el('button', 'btn', g.saved ? '✓' : '💾'); sv.disabled = !!g.saved; sv.setAttribute('aria-label', g.saved ? T('Saved: {p}', { p: g.saved }) : T('Save for good'));
      sv.onclick = () => galleryAct(id, 'save');
      const del = el('button', 'btn', '🗑'); del.setAttribute('aria-label', T('Delete from the gallery')); del.onclick = () => galleryAct(id, 'delete');
      acts.append(el('span', 'gkind', g.kind === 'clip' ? '▶' : '🖼'), sv, del);
      it.append(use, acts); box.append(it);
    }
  }
  function fillCams(names) {
    const sel = $('cam_device'), keep = state.cam_device || '';
    sel.textContent = '';
    const add = (v, t) => { const o = el('option', null, t); o.value = v; sel.append(o); };
    add('', T('Default camera')); (names || []).forEach(n => add(n, n)); add('device', T('📱 Live camera of a phone'));
    if (keep && keep !== 'device' && !(names || []).includes(keep)) add(keep, keep + T(' (not connected)'));
    sel.value = keep;
  }

  // ---------- 2 dream ----------
  let seedBefore = null;
  $('hold').onclick = () => { setKey('running', !state.running); showDream(); };
  $('variant').onclick = () => { seedBefore = state.seed; setKey('seed', 1 + Math.floor(Math.random() * 99998)); $('variantback').disabled = false; say(T('🎲 Another version – ↩ takes it back.')); };
  $('variantback').onclick = () => { if (seedBefore == null) return; setKey('seed', seedBefore); seedBefore = null; $('variantback').disabled = true; };
  function showDream() {
    const held = state.running === false;
    $('hold').setAttribute('aria-pressed', String(held)); $('hold').classList.toggle('on', held);
  }

  // ---------- 3 effects ----------
  const GROUP_NAMES = { symmetry: T('Symmetry'), space: T('Space'), afterglow: T('Afterglow'), glitch: T('Glitch'), colour: T('Colour') };
  const GROUP_ICONS = { symmetry: '❄️', space: '🌀', afterglow: '♾️', glitch: '👾', colour: '🎨' };
  const FX_NAMES = { kaleido: T('Kaleidoscope'), mandala: T('Mandala'), mirror: T('Mirror'), tunnel: T('Tunnel'), waves: T('Waves'),
    feedback: T('Feedback'), trails: T('Afterglow'), pixel: T('Pixel'), raster: T('Grid'), rgb: T('RGB shift'), glitch: T('Glitch'), hue: T('Colour rotation') };
  let pick = {};
  try { pick = JSON.parse(pref('pick') || '{}') || {}; } catch (e) { pick = {}; }
  for (const g of C.GROUPS) {
    const b = el('button', 'btn tile'); b.dataset.group = g.id; b.append(el('span', 'ic', GROUP_ICONS[g.id]), el('span', null, GROUP_NAMES[g.id]));
    b.title = g.fx.map(e => FX_NAMES[e]).join(' · ');
    b.onclick = () => { setKey('fx', C.toggleGroup(state.fx, g.id, pick)); showEffects(); };
    $('groups').append(b);
  }
  for (const e of C.ALL_FX) {
    const b = el('button', 'btn tile', FX_NAMES[e]); b.dataset.fx = e;
    b.onclick = () => { const next = C.toggleEffect(state.fx, e); if (next.split('+').includes(e)) { pick[C.groupOf(e)] = e; pref('pick', JSON.stringify(pick)); } setKey('fx', next); showEffects(); };
    $('effects').append(b);
  }
  // the triggers: one-off events – what Dream has today (#357: what is still to come is not shown)
  const TRIGGERS = [
    { id: 'swirl', icon: '🌀', name: T('Swirl'), cmd: { cmd: 'jolt', arg: 0.7 } },
    { id: 'flash', icon: '⚡', name: T('Light pulse'), cmd: { cmd: 'flash', arg: 0.7 } },
    { id: 'new', icon: '🎲', name: T('New'), cmd: { cmd: 'restart' }, why: T('The dream starts anew – from fresh colours') },
  ];
  for (const t of TRIGGERS) {
    const b = el('button', 'btn tile trig'); b.append(el('span', 'ic', t.icon), el('span', null, t.name));
    b.title = t.why || t.name;
    b.onclick = () => { send(t.cmd); b.classList.remove('fired'); void b.offsetWidth; b.classList.add('fired'); };
    $('triggers').append(b);
  }
  $('fxnew').onclick = () => send({ cmd: 'fx', arg: 'new' });
  $('fxoff').onclick = () => { setKey('fx', ''); showEffects(); };
  function showEffects() {
    const on = C.groupsOn(state.fx), list = String(state.fx || '').split('+');
    $('groups').querySelectorAll('button').forEach(b => { const o = on.includes(b.dataset.group); b.classList.toggle('on', o); b.setAttribute('aria-pressed', String(o)); });
    $('effects').querySelectorAll('button').forEach(b => { const o = list.includes(b.dataset.fx); b.classList.toggle('on', o); b.setAttribute('aria-pressed', String(o)); });
    mains.fx.box.classList.toggle('idle', !on.length);
    mains.fx.box.title = on.length ? HINTS.fx : T('No effect group is on – tap one below.');
  }

  // ---------- 4 output ----------
  $('blackout').onclick = () => send({ cmd: 'blackout' });
  $('rec').onclick = () => send({ cmd: 'rec', arg: 'toggle' });
  function showOutput() {
    const dark = (+state.master || 0) <= 0.05;
    $('blackout').setAttribute('aria-pressed', String(dark)); $('blackout').classList.toggle('on', dark);
    $('rec').setAttribute('aria-pressed', String(recOn)); $('rec').classList.toggle('rec', recOn);
  }

  // ---------- #358: the status row – the same symbols at the same places as in the old panel and Dream Control ----------
  const statusBar = DreamStatus.mount($('status'), { only: ['pause', 'compute', 'auto', 'playlist', 'music', 'move', 'rec', 'master'] });
  let stageSeen = false, online = false;
  function showStatus() {
    const c = [], add = (slot, level, text, icon) => c.push([slot, level, text, icon]);
    const noStage = T('The stage is starting …');
    if (!online) add('pause', 'err', T('Dream not reachable – trying again …'), '⚠');
    else if (state.running === false) add('pause', 'warn', T('📌 held'), '📌');
    add('compute', fps ? 'on' : 'off', fps ? T('AI {n} pictures/s', { n: num(fps, 1) }) : T('AI –'));
    if (state.auto) add('auto', 'on', '🤖 Autopilot');
    if (state.playlist) add('playlist', 'on', '▶ ' + (I18N.name ? I18N.name(state.playlist) : state.playlist));
    if (state.music && state.music !== 'off') add('music', stageSeen ? 'on' : 'warn', stageSeen ? T('♪ Music') : noStage);
    const move = state.move_mode;
    if (move && move !== 'off') add('move', stageSeen ? 'on' : 'warn', stageSeen ? ({ mood: T('Mood'), flowtrack: 'Flowtrack', dance: 'Dream Dance' }[move] || move) : noStage);
    if (move === 'dance') add('move', state.clutch ? 'on' : 'off', state.clutch ? T('Clutch: engaged') : T('Clutch: released'));
    if (recOn) add('rec', 'on', T('● recording'));
    const m = +state.master;
    if (m <= 0.05) add('master', 'warn', '■ Blackout'); else if (m < 0.98) add('master', 'on', 'Master ' + Math.round(m * 100) + ' %', '◧');
    statusBar.show(c);
  }

  // ---------- the playlist (fine settings of the looks) ----------
  $('nextscene').onclick = () => send({ cmd: 'next' });

  // ---------- header ----------
  const resetMsg = DreamSliders.resetButton($('reset'), send, t => say(t));
  $('relieve').onclick = () => { send({ cmd: 'relieve' }); say(T('Sent to the stage …')); };
  $('helpbtn').onclick = () => { const h = $('help'); h.hidden = !h.hidden; $('helpbtn').setAttribute('aria-expanded', String(!h.hidden)); };
  // what stands away from home in a fold shows on its line, open or folded, with ✕ back home (owner, 2026-12-04)
  const FINE_SKIP = ['cam_device', 'interval', 'shuffle'];          // a device, and how a playlist runs (shown with it)
  const FINE_NEEDS = { style_amt: 'style', style_ref_amt: 'style_ref' };   // acts only with the other one
  const folds = [...document.querySelectorAll('details.fine')].map(d => {
    const line = el('span', 'fineon');
    d.querySelector('summary').append(line);
    return { line, keys: [...d.querySelectorAll('input[id], select[id]')].map(e => e.id).filter(k => !FINE_SKIP.includes(k)), shown: '' };
  });
  function labelOf(e) {
    const l = document.querySelector(`label[for="${e.id}"]`) || e.closest('label');
    return l ? [...l.childNodes].filter(n => n.nodeType === 3 || n.tagName !== 'INPUT').map(n => n.textContent).join('').trim() : e.id;
  }
  function valueOf(e) {
    if (e.type === 'checkbox') return state[e.id] ? '' : T('off');
    if (e.tagName === 'SELECT') { const o = [...e.options].find(x => x.value === String(state[e.id])); return o ? o.textContent.trim() : String(state[e.id]); }
    return num(+state[e.id], 2);
  }
  function home(k) { return schema[k] ? schema[k].d : homes[k]; }
  function showFolds() {
    const sch = { ...schema };
    for (const [k, n] of Object.entries(FINE_NEEDS)) if (sch[k]) sch[k] = { ...sch[k], needs: n };
    for (const f of folds) {
      const away = C.fineAway(f.keys, state, homes, sch), key = away.map(k => k + '=' + state[k]).join('|');
      if (key === f.shown) continue;
      f.shown = key; f.line.textContent = '';
      for (const k of away) {
        const e = $(k), full = C.fineText(labelOf(e), valueOf(e)), chip = el('span', 'finechip');
        chip.title = full; chip.append(el('span', 'finet', full));
        const x = el('button', 'finex', '✕');
        x.title = T('Back to the default'); x.setAttribute('aria-label', T('{what} – back to the default', { what: full }));
        x.onclick = ev => { ev.preventDefault(); ev.stopPropagation(); setKey(k, home(k)); showAll(); };
        chip.append(x); f.line.append(chip);
      }
    }
    // the playlist steers motif and source from outside: say so where they are
    const pl = state.playlist ? valueOf($('playlist')) : '';
    $('plsteer').hidden = !pl;
    $('motif').closest('.motifbox').classList.toggle('steered', !!pl);   // greyed, with the reason over it
    $('inputs').classList.toggle('steered', !!pl);
    if (pl) $('plsteer-t').textContent = T('▶ Playlist “{name}” changes motif and source every {n} s', { name: pl, n: num(+state.interval || 0, 0) });
  }
  $('plstop').onclick = () => { setKey('playlist', ''); showAll(); };

  // ---------- everything shown anew ----------
  function showAll() {
    showPlain(); showMains(); showPlayers(); showSource(); showDream(); showEffects(); showOutput(); renderLooks(); showFolds(); sliders.paint();
    showStatus();
  }
  function onSet(set, by) {
    Object.assign(state, set);
    const who = C.changedBy(by, state.auto), now = performance.now() / 1000;
    if (who) for (const item of Object.values(mains)) if (item.s.key && item.s.key in set) item.marks[who] = now;
    showAll();
  }

  function connect() {
    ws = new WebSocket(`${location.protocol === 'https:' ? 'wss' : 'ws'}://${location.host}/ctl`);
    ws.onmessage = ev => {
      if (typeof ev.data !== 'string') return;
      let m; try { m = JSON.parse(ev.data); } catch (e) { return; }
      if (m.state) {
        state = { ...m.state };
        if (m.schema) { schema = m.schema; sliders.schema(schema); }
        if (m.homes) homes = m.homes;
        if (m.playlists) DreamCommon.fillPlaylists($('playlist'), m.playlists);
        if (m.gallery) renderGallery(m.gallery);
        fillCams(m.cams || []);
        if (state.music && state.music !== 'off') musicWas = state.music;
      }
      if (m.set) onSet(m.set, m.by);
      if (m.looks) looks = { ...(looks || {}), ...m.looks };
      if (m.rec) recOn = !!m.rec.on;
      if (m.live && 'fps' in m.live) fps = +m.live.fps || 0;
      if (m.gallery && !m.state) renderGallery(m.gallery);
      if (m.playlists && !m.state) { DreamCommon.fillPlaylists($('playlist'), m.playlists); $('playlist').value = state.playlist || ''; }
      if (m.cams && !m.state) fillCams(m.cams);
      if (m.reset) resetMsg(m.reset);
      if (m.cmd === 'makestate' && m.arg) { $('makestate').textContent = m.arg.text || ''; $('makestate').classList.toggle('busy', !!m.arg.busy); }
      if (m.state || m.looks || m.rec || m.live) showAll();
    };
    ws.onopen = () => { online = true; showStatus(); };
    ws.onclose = () => { ws = null; online = false; showStatus(); setTimeout(connect, 2000); };
  }
  connect();
})();
