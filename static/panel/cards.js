// #372: the parts of the new panel that belong to devices, the cloud GPU and to what only the stage's window sees or can do.
// What a card says and does is the shared module's of the same name (huecard.js, starcard.js, wearcard.js, knobbox.js,
// dancepanel.js, compute.js, measure.js, linkbox.js …) – the old panel uses the same ones, so nothing is written twice.
//
//   const cards = createCards({ store, send, say, link, fxNames, noLink });   fxNames: the effects; noLink(): no stage here
//   cards.hear(m)          a message of Dream (/ctl)
//   cards.said(name, v)    a word of the stage (stagelink.js); cards.picture(name, blob) a picture of it
//   cards.PARTS            the parts by their names in levels.js; cards.NEEDS: which words of the stage a part shows
import { html, useEffect, useRef, signal, effect } from '../ui/ui.js';
import { MIDI, SENSOR, IMPULSE } from './targets.js';

const T = (t, v) => globalThis.I18N.t(t, v);
const obj = m => !!m && typeof m === 'object' && !Array.isArray(m);

export function createCards({ store, send, say, link, fxNames, noLink }) {
  const v = k => store.value(k).value;
  // the last word of Dream per kind, so a card that opens later knows it at once
  const KINDS = ['midi', 'sensors', 'wear', 'hue', 'stars', 'wled', 'cloud', 'dance', 'claude', 'words', 'live'];
  const now = Object.fromEntries(KINDS.map(k => [k, signal({})]));
  const found = { hue: signal(null), wled: signal(null) }, looking = signal(false);
  const learn = { midi: signal(false), sensors: signal(false) };
  const measuring = signal(null), measured = signal(null);          // ms of a run, its result
  const heard = signal({});                                         // what the stage says, by name
  const pictures = { depth: signal(null), diag: signal(null), input: signal(null) };
  const wearTap = signal(null);
  const stage = k => heard.value[k];
  const nameOf = (list, id) => { const f = list.find(x => x[0] === id); return f ? f[1].replace(T('Button: '), '') : ''; };
  // a change made by a shared card: through the store, so the page's own controls follow (Dream does not echo it here)
  const tell = m => { if (obj(m.set)) for (const [k, x] of Object.entries(m.set)) store.set(k, x, { now: true }); else send(m); };

  function hear(m) {
    for (const k of KINDS) {
      if (!obj(m[k])) continue;
      const { found: f, learned, impulse, ...rest } = m[k];
      if (f !== undefined && found[k]) { found[k].value = Array.isArray(f) ? f : []; if (k === 'wled') looking.value = false; }
      now[k].value = { ...now[k].value, ...rest };
      if (k === 'midi' && learned) { learn.midi.value = false; say(T('MIDI learned: {k} → {t}', { k: learned.key, t: nameOf(MIDI, learned.target || learned.action) }), 6000); }
      if (k === 'sensors') {
        if (impulse) say(T('Sensor: hit {p} %', { p: Math.round(impulse * 100) }));
        if (learned) { learn.sensors.value = false; say(learned.key ? T('Sensor learned: {k} → {t}', { k: learned.key, t: nameOf(SENSOR, learned.target) }) : T('Sensor: no clear movement detected – again, stronger.'), 6000); }
      }
    }
    if (obj(m.measure)) { measuring.value = +m.measure.ms || 60000; measured.value = null; }
    if (obj(m.measure_result)) { measuring.value = null; measured.value = m.measure_result; }
    if (m.set && 'clutch' in m.set && (m.by === 'wear' || m.by === 'receiver')) {
      const by = m.by === 'receiver', on = m.set.clutch;
      wearTap.value = { by: by ? 'receiver' : 'sticks3', n: Date.now() };
      say(by ? (on ? T('📡 Clutch engaged on the receiver') : T('📡 Clutch released on the receiver')) : (on ? T('⌚ Clutch engaged on the wrist') : T('⌚ Clutch released on the wrist')), 5000);
    }
    if (m.guest_renewed) { say(T('New guest code: the guests scan the QR code again.'), 6000); if (globalThis.QrBox.showing === 'output') globalThis.QrBox.refresh(); }
  }
  function said(name, value) { heard.value = { ...heard.value, [name]: value }; }
  function picture(name, blob) {
    const p = pictures[name]; if (!p) return;
    const url = URL.createObjectURL(blob), old = p.value;
    p.value = url; if (old) setTimeout(() => URL.revokeObjectURL(old), 400);
  }

  // a card drawn by a shared module: its markup stands still, `mount` binds the module once and returns what follows Dream
  function Bound({ mount, children }) {
    const box = useRef(null);
    useEffect(() => { const stops = mount(id => box.current.querySelector('#' + id)); return () => stops.forEach(s => s()); }, []);
    return html`<div class="bound" ref=${box}>${children}</div>`;
  }
  // what a shared card reads of a control that this page draws itself (its switch, its slider, its address)
  const control = k => ({ get checked() { return !!store.state[k]; }, get value() { return String(store.state[k] ?? ''); }, set value(x) { store.set(k, x, { now: true }); },
    addEventListener() {}, focus() { const e = document.getElementById(k); if (e) e.focus(); } });
  const nothing = () => ({ classList: { toggle() {} }, textContent: '' });
  const offStage = () => html`<div class="says one">${link.here ? '…' : noLink()}</div>`;   // just opened: the stage answers within a moment

  // ---------- the cloud GPU ----------
  let starting = false;
  const stopping = signal('');
  const cloudAsk = () => fetch('/cloud').then(r => r.json()).then(c => hear({ cloud: c })).catch(() => { /* Dream pushes it again */ });
  async function cloudStart() {
    const gpu = document.getElementById('gpu').value, choice = await globalThis.DreamCommon.askCloudStart(gpu, {
      community: T('Community Cloud: your pictures are processed on a private provider\'s computer.'),
      costs: T('It costs money while it runs. It is deleted automatically after 2 hours at the latest; “Delete” ends it at once.') }, true);
    if (!choice) return;                               // cancelled: nothing starts
    const fd = new FormData(); fd.append('gpu', gpu); fd.append('model', store.state.model); fd.append('fallback', choice.fallback);
    starting = true; say(T('Starting …'));
    await fetch('/cloud/start', { method: 'POST', body: fd }).catch(() => {});
    cloudAsk();
  }
  async function cloudStop() {
    if (!confirm(T('Delete the cloud GPU now? Then Dream computes locally again.'))) return;
    stopping.value = T('Deleting …');
    await fetch('/cloud/stop', { method: 'POST' }).catch(() => {});
    store.set('backend', 'local', { now: true }); cloudAsk();
  }
  let cloudWas = {};
  effect(() => {                                       // a start that failed goes back to the Mac; a deletion is confirmed; ready is said once
    const c = now.cloud.value;
    if (globalThis.DreamCompute.becameReady(cloudWas, c)) say(store.state.backend === 'cloud' ? T('☁ The cloud GPU is ready – it computes now.') : T('☁ The cloud GPU is ready – switch to it under “Computing”.'), 10000);
    cloudWas = c;
    if (starting && 'state' in c && !c.busy) { starting = false; if (c.fail) { say(globalThis.DreamCompute.failText(c.fail), 12000); if (store.state.backend === 'cloud') store.set('backend', 'local', { now: true }); } }
    if (stopping.peek() === T('Deleting …') && c.state === 'off' && !c.busy) { stopping.value = T('Deleted ✓'); setTimeout(() => { stopping.value = ''; }, 3000); }
  });
  function Cloud() {
    const c = now.cloud.value, D = globalThis.DreamCompute, badge = useRef(null), known = 'state' in c, nothingRuns = c.state === 'off' && !c.busy;
    const backend = v('backend'), bridge = v('cloud_bridge');
    useEffect(() => { D.draw(badge.current, D.now(backend, c, bridge), () => store.set('backend', 'cloud', { now: true })); }, [c, backend, bridge]);
    useEffect(() => { if (!known) cloudAsk(); }, []);
    const line = known ? D.line(c) : T('Loading status …');
    return html`<label>${T('Cloud GPU')}</label><div id="computing" class="compute" ref=${badge}></div>
      <div class="row" id="cloudbox"><select id="gpu" aria-label="Cloud GPU" ref=${el => { if (el && !el.options.length) globalThis.DreamCommon.fillGpus(el); }}></select>
        <button type="button" id="cloudstart" disabled=${!known || !D.canStart(c)} title=${T('Asks first: it costs money while it runs')} onClick=${cloudStart}>${T('Start')}</button>
        <button type="button" id="cloudstop" disabled=${!known || nothingRuns || !!stopping.value} title=${nothingRuns ? T('No cloud GPU is running – nothing to delete.') : T('Delete the cloud GPU now (costs end)')} onClick=${cloudStop}>${stopping.value || T('Delete')}</button></div>
      <div class="says" id="cloudstate" role="status" aria-live="polite">${line}</div>`;
  }

  // ---------- numbers: what the stage and this computer do, and a measurement run ----------
  function Measure() {
    const run = measuring.value, r = measured.value, tiles = stage('stats');
    const start = async () => {
      const a = await fetch('/measure', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ seconds: 60, fixed: true }) }).then(x => x.json()).catch(() => ({}));
      if (a.error) say(a.error, 8000); else if (a.started) { measuring.value = a.seconds * 1000; measured.value = null; }
    };
    return html`<label>${T('Measure')}</label><div class="stats" id="stats">${Array.isArray(tiles) && tiles.length ? tiles.map(([l, x, hot]) => html`<div key=${l} class=${hot ? 'hot' : ''}><b>${x}</b><span>${l}</span></div>`) : offStage()}</div>
      <button type="button" id="measure" disabled=${!!run} title=${T('Measure for 60 s with fixed settings where the time of a picture goes (the dream changes meanwhile)')} onClick=${start}>${T('📏 Measure')}</button>
      <div id="measureout" role="status" aria-live="polite" dangerouslySetInnerHTML=${{ __html: run ? globalThis.DreamCommon.esc(T('Measuring for {s} s with fixed settings …', { s: Math.round(run / 1000) })) : r ? globalThis.DreamMeasureTable(r) : '' }}></div>`;
  }

  // ---------- MIDI, the knob box, sensors, what is worn ----------
  const options = list => list.map(([x, l]) => html`<option key=${x} value=${x}>${l}</option>`);
  const pick = { midi: 'strength', sensors: 'strength' };
  function Midi() {
    const m = now.midi.value, map = Object.entries(obj(m.map) ? m.map : {}).filter(([k]) => !k.startsWith('box:'));
    return html`<label for="miditarget">${T('MIDI controller')}</label>
      <div class="says one" id="midistate" role="status">${m.error || ((m.ports || []).length ? T('Connected: {p}', { p: m.ports.join(', ') }) : T('no MIDI device (plugging it in is enough)'))}</div>
      <div class="row"><select id="miditarget" style="flex:1" onChange=${ev => { pick.midi = ev.currentTarget.value; }}>${options(MIDI)}</select>
        <button type="button" id="midilearn" class=${learn.midi.value ? 'on' : ''} title=${T('Choose a target, click, then turn or press on the controller')}
          onClick=${() => { send({ midi_learn: pick.midi }); learn.midi.value = true; say(T('MIDI: now turn or press on the controller (or a knob of the knob box) …'), 8000); }}>${T('🎛 Learn')}</button></div>
      <div class="maps" id="midimap">${map.map(([k, x]) => html`<div key=${k}><span>${nameOf(MIDI, x.target || x.action) || '?'} ← ${k}</span>
        <button type="button" data-forget=${k} title=${T('Delete the mapping')} onClick=${() => send({ midi_forget: k })}>✕</button></div>`)}</div>`;
  }
  const Knobs = () => html`<label>${T('Knob box (8 knobs on the receiver)')}</label><${Bound} mount=${el => {
    const names = Object.fromEntries(MIDI.map(([x, l]) => [x, l.replace(T('Button: '), '')]));
    const box = globalThis.KnobBox.mount({ line: el('knobstate'), tiles: el('knobtiles'), names, send,
      valueOf: t => { const e = store.entry(t); return e && Number.isFinite(e.lo) && Number.isFinite(e.hi) ? (+store.state[t] - e.lo) / ((e.hi - e.lo) || 1) : null; } });
    const timer = setInterval(() => box.tick(), 300);
    return [effect(() => box.show(now.midi.value.box)), () => clearInterval(timer)];
  }}><div class="says one" id="knobstate"></div><div class="knobtiles" id="knobtiles"></div><//>`;
  function Sensors() {
    const m = now.sensors.value, map = obj(m.map) ? m.map : {}, sens = map.sensitivity || 1;
    const line = m.rate ? T('{n} values/s from {s}', { n: m.rate, s: m.source }) + (m.swing != null ? T(' · swing {p} %', { p: Math.round(m.swing * 100) }) : '') + (m.strikes ? T(' · strikes {n}', { n: m.strikes }) : '')
      : T('no sensor data (OSC port {p})', { p: m.port || 7020 });
    return html`<label for="senstarget">${T('Sensor input (phone on the arm, wristband)')}</label>
      <div class="says one" id="sensstate" role="status">${line}</div>
      <div class="bars" id="sensbars">${Object.entries(obj(m.channels) ? m.channels : {}).map(([k, x]) => html`<div key=${k}><span>${k}</span><i style=${{ width: Math.round(x * 80) + 'px' }}></i></div>`)}</div>
      <div class="row"><select id="senstarget" style="flex:1" onChange=${ev => { pick.sensors = ev.currentTarget.value; }}>${options(SENSOR)}</select>
        <button type="button" id="senslearn" class=${learn.sensors.value ? 'on' : ''} title=${T('Choose a target, click, then make the wanted movement for 2 seconds')}
          onClick=${() => { send({ sensor_learn: pick.sensors }); learn.sensors.value = true; say(T('Sensor: now make the wanted movement for 2 seconds …'), 8000); }}>${T('📡 Learn')}</button></div>
      <div class="maps" id="sensmap">${Object.entries(map).filter(([, x]) => x && x.target).map(([k, x]) => html`<div key=${k}><span>${nameOf(SENSOR, x.target) || x.target} ← ${k}${x.invert ? ' ⇅' : ''}</span>
        <button type="button" data-invert=${k} title=${T('Reverse the direction')} onClick=${() => send({ sensor_invert: k })}>⇅</button>
        <button type="button" data-forget=${k} title=${T('Delete the mapping')} onClick=${() => send({ sensor_forget: k })}>✕</button></div>`)}</div>
      <label for="sensimpulse">${T('Hit →')}</label><select id="sensimpulse" value=${(map.impulse && map.impulse.action) || ''} onChange=${ev => send({ sensor_impulse: ev.currentTarget.value })}>${options(IMPULSE)}</select>
      <label for="senssens">${T('Hit sensitivity')} <span class="val">${(+sens).toFixed(1)}×</span></label>
      <input type="range" id="senssens" min="0.2" max="3" step="0.1" value=${sens} onChange=${ev => { const x = +ev.currentTarget.value; now.sensors.value = { ...m, map: { ...map, sensitivity: x } }; send({ sensor_sens: x }); }} />`;
  }
  const Wear = () => html`<label>${T('Worn devices (StickS3 on the wrist, USB receiver)')}</label><${Bound} mount=${el => {
    const card = globalThis.WearCard.mount({ list: el('wearlist'), stat: el('wearstat'), send });
    return [effect(() => card.show(now.wear.value)), effect(() => { const t = wearTap.value; if (t && Date.now() - t.n < 1000) card.pressed(t.by); })];
  }}><div class="wearlist" id="wearlist" role="list" aria-label=${T('Worn devices')} hidden></div><div class="says" id="wearstat" role="status"></div><//>`;

  // ---------- the room light: WLED, Hue lamps, star projectors ----------
  // the lamp glows in the colour the device gets (with its strength and the master)
  const Lamp = ({ of }) => { const g = (stage('glow') || {})[of] || {}; return html`<i class="ledlamp" id=${of} aria-hidden="true" style=${{ background: g.c || '#000', color: g.c || '#000', opacity: g.o || .25 }}></i>`; };
  function Wled() {
    const st = now.wled.value, f = found.wled.value;
    return html`<div class="row"><${Lamp} of="ledlamp" /><button type="button" id="wledfind" disabled=${looking.value} title=${T('Look for WLED devices in the Wi-Fi (mDNS, about two seconds)')}
        onClick=${() => { looking.value = true; found.wled.value = null; send({ wled_find: true }); setTimeout(() => { looking.value = false; }, 10000); }}>${looking.value ? T('🔍 Looking …') : T('🔍 Find')}</button>
      ${f && f.map(d => html`<button type="button" key=${d.ip || d.host} data-found=${d.ip || d.host} title=${T('Use this device')} onClick=${() => { store.set('wled_host', d.ip || d.host, { now: true }); found.wled.value = null; }}>💡 ${d.name} · ${d.ip || d.host}</button>`)}</div>
      ${f && !f.length ? html`<div class="says">${T('No WLED device answered – enter its IP address (README: room light).')}</div>` : null}
      <div class="says" id="wledstat" role="status">${globalThis.DreamLed.say(st, !!v('wled'), st.host || v('wled_host'))}</div>`;
  }
  // a card of huecard.js or starcard.js: the page's own controls stand in for its switch, slider and address
  const Light = ({ card, kind, sel, own, children }) => html`<${Bound} mount=${find => {
    const c = card.mount({ el: id => (own.includes(id) ? control(id) : find(id) || nothing()), send: tell });
    return [effect(() => { own.forEach(k => store.value(k).value); c.show(now[kind].value); }), effect(() => c.choose(store.value(sel).value)),
      ...(c.found ? [effect(() => { if (found[kind].value) c.found(found[kind].value); })] : [])];
  }}>${children}<//>`;
  const Hue = () => html`<${Lamp} of="hueglow" /><${Light} card=${globalThis.HueCard} kind="hue" sel="hue_lamps_sel" own=${['hue_lamps', 'hue_lamps_amt', 'hue_bridge']}>
    <div class="row"><button type="button" id="huefind" title=${T('Look for the Hue Bridge in the Wi-Fi (mDNS, about two seconds)')}>${T('🔍 Find')}</button>
      <button type="button" id="huepair" title=${T('Pairs Dream with the bridge: press this, then the round button on the bridge')}>${T('🔗 Pair')}</button>
      <button type="button" id="hueunpair" hidden title=${T('Dream forgets the bridge\'s key; the lamps get their own light back')}>${T('Unpair')}</button></div>
    <div class="row" id="huefound" hidden role="group" aria-label=${T('Hue Bridges found')}></div>
    <div class="lamps" id="huelist" hidden role="group" aria-label=${T('Rooms and lamps that dream along')}></div>
    <div class="says" id="huestat" role="status"></div><//>`;
  const Stars = () => html`<${Lamp} of="starglow" /><${Light} card=${globalThis.StarCard} kind="stars" sel="stars_sel" own=${['stars', 'stars_amt']}>
    <div class="lamps" id="starlist" hidden role="group" aria-label=${T('Star projectors that dream along')}></div>
    <div class="row"><button type="button" id="starfind" title=${T('Listen for the projectors\' addresses in the Wi-Fi (about seven seconds)')}>${T('🔍 Find')}</button><span class="says one" id="starfound" role="status"></span></div>
    <div class="says" id="starstat" role="status"></div><//>`;

  // ---------- links for other devices ----------
  const renew = signal(false);
  const count = l => { const n = (+l.viewers || 0) - (+l.windows || 0), w = +l.windows || 0;
    return [n > 0 ? T(n === 1 ? '{n} output connected' : '{n} outputs connected', { n }) : '', w > 0 ? T(w === 1 ? '{n} dream window' : '{n} dream windows', { n: w }) : ''].filter(Boolean).join(' · '); };
  const L = () => globalThis.DreamLinks;
  const Outwlan = () => html`<div class="row"><button type="button" id="outwlan" aria-haspopup="dialog" title=${T('Show the output on a second device in the Wi-Fi (notebook, mini PC, TV box at the projector)')}
    onClick=${ev => L().output(ev.currentTarget, say)}>${T('📶 Output over Wi-Fi')}</button><span class="says one" id="outcount" role="status">${count(now.live.value)}</span></div>`;
  const Links = () => html`<label>${T('Dream Control, Dreamy Eyes, dream windows, guests')}</label><div class="row">
      <button type="button" id="ctlshow" aria-haspopup="dialog" title=${T('Your own remote with all settings (only for you, not for the audience)')} onClick=${ev => L().control(ev.currentTarget)}>${T('🎛 Dream Control')}</button>
      <button type="button" id="eyesshow" aria-haspopup="dialog" title=${T('A phone of its own as dreaming eyes: show the code for it')} onClick=${ev => L().eyes(ev.currentTarget)}>${T('👀 Dreamy Eyes')}</button>
      <button type="button" id="winshow" aria-haspopup="dialog" title=${T('Old phones and tablets as extra windows to the dream: show the code for them')} onClick=${ev => L().windows(ev.currentTarget)}>${T('🪟 Dream windows')}</button>
      <button type="button" id="qrbtn" title=${T('Shows the guests’ QR code small in a corner of the picture; again: off (key Q)')} onClick=${() => send({ cmd: 'qr' })}>${T('📱 Guests’ code on the stage')}</button>
      <button type="button" id="guestnew" title=${T('The phones of the guests lose access and need the new QR code')} onClick=${() => { renew.value = true; }}>${T('↻ New guest code')}</button></div>
    ${renew.value ? html`<div class="row" id="guestnewq" role="group" aria-label=${T('New guest code?')}><span class="says">${T('All guests lose access and need the new QR code. Renew it?')}</span>
      <button type="button" id="guestyes" onClick=${() => { send({ renew_guest: true }); renew.value = false; }}>${T('Renew')}</button><button type="button" id="guestno" onClick=${() => { renew.value = false; }}>${T('Cancel')}</button></div>` : null}`;

  // ---------- Claude: what it cost, which way wrote the words ----------
  function Money() {
    const c = now.claude.value, m = globalThis.ClaudeCard.money({ ...c, month_cap: +v('claude_month') || c.month_cap, day_cap: +v('claude_day') || c.day_cap });
    return html`<label>${T('What Claude cost')}</label><progress id="claudemonthbar" max="1" value=${m.month}></progress><progress id="claudedaybar" max="1" value=${m.day}></progress>
      <span class="says" id="claudemoney">${m.text}</span><span class="says" id="wordsway">${globalThis.ClaudeCard.way({ ...now.words.value, local: v('words_local') }).text}</span>`;
  }

  // ---------- what the stage says and does ----------
  const pickFile = then => { const i = document.createElement('input'); i.type = 'file'; i.accept = 'audio/*'; i.onchange = () => i.files[0] && then(i.files[0]); i.click(); };
  const musicFile = () => pickFile(f => { link.act('music', f); if (store.state.music !== 'file') store.set('music', 'file', { now: true }); });
  const clock = s => Math.floor(s / 60) + ':' + String(Math.floor(s % 60)).padStart(2, '0');
  function Music() {
    const m = stage('music'); if (!m) return html`<label>${T('Music')}</label>${offStage()}`;
    return html`<label>${T('What Dream hears')}</label><div class="meter" id="meter" aria-hidden="true"><i style=${{ transform: `scaleX(${m.level / 100})` }}></i></div>
      <div class=${'says' + (m.warn ? ' warn' : '')} id="musicstate" role="status">${m.line}</div>
      <div class="beatline"><span id="beatdots" aria-hidden="true">${m.dots.map((on, i) => html`<i key=${i} class=${on ? 'on' : ''}></i>`)}</span><span class="says one" id="beatstate"
        title=${T('How sure the beat detection is about the tempo and beat, the one (first beat of the bar) and the phrases. Unsure? Tap along, starting on the one.')}>${m.beat}</span></div>`;
  }
  function Audio() {
    const m = stage('music'); if (!m) return html`<label>${T('Music file and its player')}</label>${offStage()}`;
    const f = m.file;
    return html`<label>${T('Music file')}</label><div class="row"><button type="button" id="pickaudio" title=${T('A music file from this computer; the stage plays it')} onClick=${musicFile}>${T('File …')}</button>
        <button type="button" id="audioplay" disabled=${!f} aria-label=${f && !f.paused ? T('Pause') : T('Play')} onClick=${() => link.act('play')}>${f && !f.paused ? '⏸' : '▶'}</button>
        <span class="says one" id="audioname" title=${f ? f.name : ''}>${f ? f.name + ' · ' + clock(f.at) + ' / ' + clock(f.of) : T('none chosen')}</span></div>
      <input type="range" id="audioseek" aria-label=${T('Place in the music file')} min="0" max=${f ? f.of || 1 : 1} step="1" value=${f ? f.at : 0} disabled=${!f} onChange=${ev => link.act('seek', +ev.currentTarget.value)} />
      <label for="audiovol">${T('Loudness')}</label><input type="range" id="audiovol" min="0" max="1" step="0.05" value=${f ? f.vol : 1} disabled=${!f} onInput=${ev => link.act('volume', +ev.currentTarget.value)} />`;
  }
  function Moving() {
    const m = stage('moving'), mode = v('move_mode'), lamp = useRef(null), l = stage('lamp'), clutch = v('clutch');
    useEffect(() => { if (lamp.current) { lamp.current.card = lamp.current.card || globalThis.MoveCard.lamp(lamp.current); lamp.current.card.show({ mode, clutch }, l); } }, [l, mode, clutch]);
    return html`${m ? html`<div class="says" id="moveinfo" role="status">${mode === 'mood' && m.room ? T('Energy of the room: {w}', { w: m.room.word }) : m.info || (mode === 'off' ? T('Movement off') : m.flow)}</div>
        ${mode === 'mood' ? html`<div class="meter" id="moveenergy" aria-hidden="true"><i style=${{ transform: `scaleX(${m.room ? m.room.energy : 0})` }}></i></div>` : null}
        ${[m.profile, m.clutchwear].filter(Boolean).map(t => html`<div class="says" key=${t}>${t}</div>`)}
        ${m.fingers ? html`<div class="says one" id="fingersshow">✓ ${T('Fingers (hand AI, 21 points per hand)')}</div>` : null}` : offStage()}
      <div id="movelight" ref=${lamp} hidden=${mode !== 'dance' || !m}></div>`;
  }
  const PAGES = { dance: 'Dream Dance', flowtrack: 'Flowtrack' };
  const movePage = () => { if (!PAGES[store.state.move_mode]) { say(T('This mode has no page of its own')); return; } link.act('page'); };
  function Pages() {
    const mode = v('move_mode'), m = stage('moving'), lab = m && m.lab;
    return html`<label>${T('Pages of Dream Dance and Flowtrack')}</label><div class="row"><button type="button" id="movepage" disabled=${!PAGES[mode] || !m}
        title=${PAGES[mode] ? T('Open the page of {m} in its own window', { m: PAGES[mode] }) : T('This mode has no page of its own')} onClick=${movePage}>${PAGES[mode] ? PAGES[mode] + ' ↗' : T('Page ↗')}</button>
      ${lab && lab.open ? html`<button type="button" id="labrec" class=${lab.rec ? 'on' : ''} aria-pressed=${String(!!lab.rec)} title=${T('Records a session of the dance (key R)')} onClick=${() => send({ cmd: 'dance_rec' })}>${T('● Record')}</button>` : null}</div>`;
  }
  function Sources() {
    const list = stage('sources');
    const flip = r => { const out = new Set(String(store.state.move_off || '').split('+').filter(Boolean)); if (r.on) out.add(r.kind); else out.delete(r.kind);
      store.set('move_off', ['camera', 'eyes', 'phone', 'band'].filter(k => out.has(k)).join('+'), { now: true }); };
    return html`<label>${T('Sources')}</label>${Array.isArray(list) ? html`<div class="row" id="movesources" role="group" aria-label=${T('Sources')}>${list.map(r => html`<button type="button" key=${r.kind} data-kind=${r.kind}
      class=${(r.live ? 'live' : '') + (r.used ? '' : ' unused') + (r.on ? '' : ' out')} aria-pressed=${String(r.on)} title=${r.state + ' – ' + (r.on ? T('tap to switch this kind of source off') : T('tap to switch it on again'))}
      onClick=${() => flip(r)}><i class="dot" aria-hidden="true"></i>${r.label}${r.live ? ' ' + T('{n}/s', { n: r.rate }) : ''}</button>`)}</div>` : offStage()}`;
  }
  const diagOn = signal(false);
  const diag = on => { diagOn.value = on; link.act('diag', on); };
  function Calibrate() {
    const m = stage('moving') || {}, text = stage('diagtext'), img = pictures.diag.value;
    const at = ev => { const r = ev.currentTarget.getBoundingClientRect(); link.act('calibclick', [(ev.clientX - r.left) / r.width, (ev.clientY - r.top) / r.height]); };
    return html`<label>${T('Calibrate camera and projector')}</label><div class="row">
        <button type="button" id="calibgo" class=${m.calibrating ? 'on' : ''} title=${T('Match camera and projector: the projector shows four points one after another')} onClick=${() => link.act('calibrate')}>${m.calibrating ? T('✕ Cancel') : T('📐 Calibrate')}</button>
        <button type="button" id="calibreset" disabled=${!m.calibrated || m.calibrating} title=${T('Delete the calibration: positions in the camera picture again')} onClick=${() => link.act('uncalibrate')}>${T('Reset')}</button></div>
      <label class="check"><input type="checkbox" id="diagon" checked=${diagOn.value || text != null} onChange=${ev => diag(ev.currentTarget.checked)} /> ${T('Diagnostics: what the detection sees (D)')}</label>
      ${text != null ? html`<div id="diagbox">${img ? html`<img id="diag" src=${img} alt=${T('Movement diagnostics: detected points, trail and pivot in the picture')} onClick=${at} />` : null}<div class="says" id="diagtext">${text}</div></div>` : null}`;
  }
  const TableBox = () => html`<${Bound} mount=${el => {
    let panel = null, mode = '';
    const rows = () => ((now.dance.peek().tables || {})[mode]) || [];
    const put = r => { if (!mode) return; if (Array.isArray(r)) now.dance.value = { ...now.dance.peek(), tables: { ...now.dance.peek().tables, [mode]: r } }; send({ dance_map: r, mode }); };
    return [effect(() => {                             // the names of what moves and what is steered are the stage's
      const names = heard.value.tablenames; if (panel || !names) return;
      panel = globalThis.DancePanel.mount(el('dancepanel'), { send: put, sources: names.sources, targets: names.targets, fxNames: fxNames });
    }), effect(() => {
      heard.value.tablenames; const d = now.dance.value, m = v('move_mode');
      mode = m === 'mood' || m === 'flowtrack' ? m : '';
      if (!panel) return;
      if (Array.isArray(d.moves)) globalThis.DancePanel.setNames(d.moves);
      panel.table(!!mode); panel.map(rows());
    }), effect(() => { const f = heard.value.dance, h = heard.value.held || {}; if (panel) panel.show(f && f.v ? f : null, id => +h[id] || 0); })];
  }}><div id="dancepanel"></div><//>`;
  function Table() {
    const m = stage('moving');
    return html`<label>${T('What a movement does (table)')}</label><div class="says" id="movetable" role="status">${m ? m.table : ''}</div><${TableBox} />
      <div class="says" id="energystate">${stage('energywords') || ''}</div>`;
  }
  function Mix() {
    const m = stage('mix');
    return html`<label>${T('What the AI gets')}</label><div class="mix" id="promptmix" role="status" aria-live="off">${m ? html`<span class="base">${m.base}</span>${m.parts.length ? m.parts.map(p => html`<span key=${p.src + p.word} class=${'add ' + p.src} title=${p.name}>+ ${p.text}${
      p.src === 'insp' ? html`<button type="button" data-insp=${p.word} title=${T('Fade out')} onClick=${() => store.set('inspire', globalThis.DreamInspire.toggle(store.state.inspire, p.word), { now: true })}>✕</button>`
        : p.off ? html`<button type="button" data-off=${p.src} title=${T('Switch off')} onClick=${() => link.act('mixoff', p.src)}>✕</button>` : null}</span>`) : html`<span>${T('– exactly the prompt above, nothing added.')}</span>`}` : offStage()}</div>`;
  }
  const Depth = () => html`<label>${T('The depth Dream sees')}</label>${pictures.depth.value ? html`<img id="depthview" src=${pictures.depth.value} width="112" height="63" alt=${T('The depth Dream sees: near is bright; the two lights on their way')} />` : html`<div class="says">${T('Black until light or patterns are on and a picture is there.')}</div>`}`;

  const draw = C => () => html`<${C} />`;
  const PARTS = { cloud: draw(Cloud), measure: draw(Measure), midi: draw(Midi), knobs: draw(Knobs), sensors: draw(Sensors), wearables: draw(Wear), wled: draw(Wled), hue: draw(Hue), stars: draw(Stars),
    outwlan: draw(Outwlan), links: draw(Links), claudemoney: draw(Money), musicsays: draw(Music), audiofile: draw(Audio), moving: draw(Moving), movepages: draw(Pages), sources: draw(Sources),
    calibrate: draw(Calibrate), dancetable: draw(Table), promptmix: draw(Mix), depthpicture: draw(Depth) };
  const NEEDS = { measure: ['stats'], musicsays: ['music'], audiofile: ['music'], moving: ['moving', 'lamp'], movepages: ['moving'], sources: ['sources'], calibrate: ['moving', 'diagtext', 'diag'],
    dancetable: ['moving', 'tablenames', 'dance', 'held', 'energywords'], promptmix: ['mix'], depthpicture: ['depth'], now: ['input'],
    wled: ['glow'], hue: ['glow'], stars: ['glow'] };
  return { PARTS, NEEDS, hear, said, picture, pictures, now, heard, musicFile, movePage, diag, diagOn };
}
