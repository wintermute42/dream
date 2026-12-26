// #372: the panel in three levels – drawn from the table static/panel/levels.js and the settings' schema with the
// building blocks of static/ui/. It talks to Dream over /ctl like every panel: it hears the shared state and sends
// changes and commands; the picture is the output window's (/output in a frame). The stage keeps running in its own
// window (the old panel), which stays as it is.
//
// Level 1 is always in view; "more ›" at an area puts its level-2 rows into the detail tray, a column of its own that
// covers nothing and changes only by the owner's click; level 3 is the settings dialog. A 📌 at a tray row brings it
// onto the surface (kept per device). What has no effect right now stays in place, greyed, with the reason.
import { html, render, signal, computed, effect } from '../ui/ui.js';
import { createStore } from '../ui/store.js';
import { Setting } from '../ui/setting.js';
import { createCards } from './cards.js';
import { AREAS, SECTIONS, ITEMS, BY_PART, placed, rows, flip, idOf, settingOf, areaOf } from './levels.js';

const T = (t, v) => globalThis.I18N.t(t, v);
const pref = globalThis.DreamCommon.prefs('dream-panel-');
const C = globalThis.DreamConsole, Inspire = globalThis.DreamInspire;
globalThis.I18N.apply();

// ---------- the line to Dream ----------
let ws = null;
const send = m => { if (ws && ws.readyState === 1) ws.send(JSON.stringify(m)); };
const store = createStore({ send });
store.role({ can: ['set:all'] });                       // this Mac's page; the server checks every change anyway
// stages: how many stage windows are connected (-1 = not told yet) – the stage paints, plays and makes; without one
// every command waits; making: what the stage says about a picture or clip being made ({text, busy})
const stages = signal(-1), making = signal(null);
const online = signal(false), rec = signal({ on: false }), auto = store.live('autostate', '');
// what the autopilot tells of itself (the message autostate): the settings it leads right now, what it does and plans
const pilot = signal({ on: false, leads: [], now: '', next: '', touch: [] }), tapText = signal(''), relief = signal(null);
const leads = k => pilot.value.on && pilot.value.leads.includes(k);
const v = k => store.value(k).value;
const RecCard = globalThis.RecCard, recTick = signal(0);
const recSecs = () => { recTick.value; const r = rec.value; return (+r.secs || 0) + (performance.now() - (r.at || 0)) / 1000; };
setInterval(() => { if (rec.peek().on) recTick.value++; }, 1000);

// ---------- what the owner arranged on this device ----------
const read = (k, d) => { try { const x = JSON.parse(pref(k)); return x == null ? d : x; } catch (e) { return d; } };
const pins = signal(read('pins', [])), tray = signal(pref('tray') || 'light'), hints = signal(pref('hints') !== '0');
const section = signal(''), items = computed(() => placed(pins.value));
const pin = id => { pins.value = flip(pins.value, id); pref('pins', JSON.stringify(pins.value)); };
const openTray = id => { tray.value = id; pref('tray', id); };

// the values Dream sends as lists of their own, as the page offers them
const OPTIONS = {
  playlist: computed(() => [['', T('– off (free prompt) –')], ...store.list('playlists').value.map(n => [n, globalThis.I18N.name(n)])]),
  // the movement sets and the measured dancers: names that reach only this Mac and Dream Control
  dance_set: computed(() => {
    const sets = store.list('dance_sets').value, cur = v('dance_set') || '';
    return [...sets, ...(cur && !sets.includes(cur) ? [cur] : [])].map(n => [n, globalThis.MoveCard.setLabel(n)]);
  }),
  dance_profile: computed(() => [['', T('– standard ranges –')], ...store.list('dance_profiles').value.map(n => [n, n])]),
  flow_profile: computed(() => [['', T('Performer: no profile')], ...store.list('flow_profiles').value.filter(p => p && typeof p.id === 'string').map(p => [p.id, String(p.name || p.id)])]),
  flow_color: [['', T('Light: anything bright')], ['green', T('Light: green LED')], ['magenta', T('Light: magenta LED')], ['blue', T('Light: blue LED')], ['red', T('Light: red LED')]],
  flow_device: computed(() => {
    const cams = store.list('cams').value, cur = v('flow_device') || '';
    return [['', T('like the picture')], ...cams.map(n => [n, n]), ...(cur && !cams.includes(cur) ? [[cur, cur + T(' (not connected)')]] : [])];
  }),
  cam_device: computed(() => {
    const cams = store.list('cams').value, cur = v('cam_device') || '';
    return [['', T('Default camera')], ...cams.map(n => [n, n]), ['device', T('📱 Live camera of a phone')],
      ...(cur && cur !== 'device' && !cams.includes(cur) ? [[cur, cur + T(' (not connected)')]] : [])];
  }),
};

// ---------- what rests right now, and why (static/resting.js plus the inputs' own rules) ----------
const ONLY = { mix: ['cam', 'img', 'vid'], zoom: ['dream', 'img'], rot: ['dream', 'img'], hue: ['dream', 'img'],
  edges: ['cam', 'img', 'vid'], edges_scale: ['cam', 'img', 'vid'], depth_shape: ['cam', 'img', 'vid'], depth_shape_scale: ['cam', 'img', 'vid'] };
const resting = computed(() => {
  const mode = v('mode'), input = mode !== 'dream', out = {};
  // #345: the dream as material: the input goes through while the AI paints the material beside it
  const material = input && +v('body_amt') > 0 && String(v('body_look') || '').startsWith('dream');
  const r = globalThis.DreamResting.reasons({ ai: material ? 'material' : +v('strength') === 0 ? 'off' : 'paints', input, edges: v('edges'), pose: v('pose'),
    depth: v('depth_shape'), style: !!v('style'), ref: !!v('style_ref') });
  for (const k in r) out[k] = r[k] === 'off' ? T('AI rests') : r[k] === 'switch' ? T('switched off') : T('no effect');
  const e = store.schema.value.mode, name = e && e.names ? T((e.names.find(n => n[0] === mode) || [0, mode])[1]) : mode;
  for (const k in ONLY) if (!ONLY[k].includes(mode)) out[k] = '⊘ ' + name;
  // the autopilot's effects are the stage's own (`fx_amt` stands for them): no word of "none" while it leads them
  if (!String(v('fx') || '') && !(pilot.value.on && pilot.value.leads.includes('fx_amt'))) out.fx_amt = T('no effect is on');
  if (pilot.value.on && v('auto')) out.playlist = T('rests: autopilot');
  // the detection in use decides which of its settings act (the old panel greys them alike)
  const kind = v('move_mode') === 'dance' ? v('dance_kind') : v('flow_kind'), beside = kind === 'hand' && !v('flow_markers');
  if (kind !== 'on') out.flow_color = T('only with Fire/LED');
  if (kind === 'hand') out.flow_short = T('not with Hands (AI)');
  if (kind === 'on' || beside) out.marker_l = out.marker_r = T('only with LED markers');
  if (kind !== 'hand') out.flow_markers = T('only with Hands (AI)');
  if (!v('calib')) out.flow_unproject = T('calibrate first');
  // a player that is off: its finer settings wait
  const off = { music: !v('music') || v('music') === 'off', body: !v('move_mode') || v('move_mode') === 'off' };
  for (const it of ITEMS) if (off[it.where] && settingOf(it) && !['music', 'move_mode', 'clutch'].includes(it.what) && !out[it.what]) out[it.what] = T('switched off');
  return out;
});

// ---------- commands: one-off actions ----------
// #372: "a text other than the prompt" for ✨ (as in the old panel); empty: the prompt with its inspirations
const makeOther = signal('');
const makePrompt = () => makeOther.value.trim() || Inspire.prompt(store.state.prompt, Inspire.track(null, store.state.inspire, 0, false), 0);
const CMDS = {
  restart: ['🎲 ' + T('New'), T('Start the dream anew'), () => send({ cmd: 'restart' })],
  blackout: ['■ ' + T('Blackout'), T('Master to black and back to the brightness before'), () => send({ cmd: 'blackout' }), () => +v('master') === 0],
  // while it records the button shows how long; in the last minute before the automatic stop it stands out (reccard.js)
  rec: [() => (rec.value.on ? '● ' + RecCard.clock(recSecs()) : '● ' + T('Record')), T('Record what the audience sees as a video'), () => send({ cmd: 'rec', arg: 'toggle' }), () => rec.value.on],
  output: ['↗ ' + T('Window'), T('Opens the picture in a window of its own – for a projector or a second screen (F there = fullscreen)'), () => window.open('/output', 'dream-output', 'popup,width=960,height=540')],
  tap: [() => '👆 ' + (tapText.value || T('Tap')), T('Tap on the beat, starting on the one'), () => send({ cmd: 'tap' })],
  tapoff: ['✕', T('End tap tempo: only the music\'s beats again'), () => send({ cmd: 'tapoff' })],
  // on the beat as set under “Snap changes to the beat”: the stage knows the beat
  next: ['⏭ ' + T('Next'), T('Next scene'), () => (link.here ? link.act('next') : send({ cmd: 'next' }))],
  save: ['⤓ ' + T('Save'), T('Save the picture of now (key S)'), () => (link.here ? link.act('save') : say(NO_LINK(), 6000))],
  fxnew: ['🎲', T('A new, fitting mix of 2–3 effects'), () => send({ cmd: 'fx', arg: 'new' })],
  fxoff: ['✕', T('All effects off'), () => store.set('fx', '', { now: true })],
  jolt: ['🌀 ' + T('Jolt'), T('One jolt of rotation through the picture'), () => send({ cmd: 'jolt', arg: 0.7 })],
  flash: ['⚡ ' + T('Flash'), T('One flash of light'), () => send({ cmd: 'flash', arg: 0.7 })],
  makeimg: ['✨ ' + T('Make a picture'), T('Make a picture from the prompt'), () => send({ cmd: 'make', arg: { kind: 'img', prompt: makePrompt() } })],
  makeclip: ['✨ ' + T('Make a clip'), T('Make a clip from the dream'), () => send({ cmd: 'make', arg: { kind: 'clip', prompt: makePrompt() } })],
  imgclear: ['✕ ' + T('Remove the picture'), T('Remove the picture – dreams on from the prompt'), () => send({ cmd: 'imgclear' })],
  vidclear: ['✕ ' + T('Remove the video'), T('Remove the video – dreams on from the prompt'), () => send({ cmd: 'vidclear' })],
  reseed: ['🎲 ' + T('New seed'), T('Another seed, another motif'), () => store.set('seed', Math.floor(Math.random() * 2147483647), { now: true })],
};
// a label as its sign and its word: where a row shows signs only (under the picture), the word is in the hint
const iw = text => { const t = String(text), i = t.indexOf(' '); return i < 0 ? t : html`${t.slice(0, i)}<span class="w">${t.slice(i)}</span>`; };
const NO_LINK = () => T('No live display: the stage runs in another browser or is not open.');
const NO_STAGE = () => T('No stage is open – the stage paints, plays and makes. Open it with “Open the stage”.');
function Cmd({ name }) {
  const [text, title, run, on] = CMDS[name], t = typeof text === 'function' ? text() : text, word = String(t).slice(String(t).indexOf(' ') + 1);
  const busy = (name === 'makeimg' || name === 'makeclip') && making.value && making.value.busy;
  const go = () => { if (stages.value === 0 && name !== 'output') { say(NO_STAGE(), 6000); return; } run(); };
  return html`<button type="button" id=${'cmd-' + name} class=${[on && on() ? 'on' : '', busy ? 'busy' : ''].filter(Boolean).join(' ')} disabled=${busy}
    aria-label=${word} title=${word + ' – ' + title} onClick=${go}>${iw(t)}</button>`;
}

// ---------- parts the page draws itself ----------
const FX_NAMES = { kaleido: T('Kaleidoscope'), mandala: T('Mandala'), mirror: T('Mirror'), tunnel: T('Tunnel'), waves: T('Waves'), feedback: T('Feedback'),
  trails: T('Afterglow'), pixel: T('Pixel'), raster: T('Grid'), rgb: T('RGB shift'), glitch: T('Glitch'), hue: T('Colour rotation') };
const GROUP_NAMES = { symmetry: ['❄️', T('Symmetry')], space: ['🌀', T('Space')], afterglow: ['♾️', T('Afterglow')], glitch: ['👾', T('Glitch')], colour: ['🎨', T('Colour')] };
const fxPick = read('fxpick', {});
// what Dream sends beside the settings: the gallery, the looks, what the clip player plays
const gallery = signal([]), looks = signal(null), note = signal('');
let deck = null, deckState = null;
const say = (t, ms = 4000) => { note.value = t; setTimeout(() => { if (note.value === t) note.value = ''; }, ms); };
// "Deleted. ↶ Undo" for a few seconds (#142): one element, hung under the gallery
const undoBox = Object.assign(document.createElement('div'), { id: 'gundo', className: 'says one' });
const galleryAct = globalThis.DreamCommon.gallery({ say, undoBox, fedIn: T('Fed in.') }).act;
// #352: what the automatic made by itself (the server keeps the last 5 pictures and clips); what the stages show now
const stack = signal([]), media = signal(null);
// what the stage says in its hint lines (the old panel's lines of the same id): {id: {t, warn}} – the message `stagesays`
const nowText = signal('');                       // “Input: … · AI paints: …” (the stage's line “Now running”)
const says = signal({}), feeds = signal({});   // feeds: what another device lends (the camera: who)
let bodyBefore = null;
// the band of worlds: the card itself, the worlds Dream knows, the clock of the drift
let band = null, bandWorlds = null, bandDrift = null;
const bandState = () => Object.fromEntries(['world', 'world_to', 'world_mix', 'world_auto'].map(k => [k, store.state[k]]));
// #372: the playlist editor of the old panel (DreamCommon.playlists): edit, new, AI playlist from a keyword, keep, delete
const pl = signal({ open: false, name: '', text: '', topic: '', busy: false, say: '' });
const plSet = o => { pl.value = { ...pl.value, ...o }; };
async function plOpen(name) {
  plSet({ open: true, name: name || '', text: '', say: '' });
  if (!name) return;
  try {
    const r = await globalThis.DreamCommon.playlists.read(name);
    plSet({ text: r.text || '', say: r.temp ? T('AI playlist (temporary) – Save keeps it for good.') : r.builtin && !r.own ? T('Built in – Save creates your own version.') : T('Your playlist.') });
  } catch (e) { plSet({ say: T('Could not load the playlist.') }); }
}                        // what the motif button gives back when pressed again (bodycard.js)
const sayOf = id => (says.value[id] || {}).t || '';
// one hint line of the stage: always its place (nothing jumps), the whole text under the mouse
const Hint = ({ id, lines = 1 }) => {
  const h = says.value[id] || {};
  return html`<div class=${'says hint' + (lines > 1 ? ' two' : ' one') + (h.warn ? ' warn' : '')} id=${'say-' + id} role="status" title=${h.t || ''}>${h.t || ''}</div>`;
};
const STYLES = [['', T('no style')], ['watercolour', T('🎨 Watercolour')], ['crayon', T('🖍️ Crayon')], ['pixel', T('👾 Pixel art')],
  ['papercut', T('✂️ Paper cut')], ['sticker', T('🏷️ Sticker')], ['illustration', T('🖋️ Illustration')]];
const LOOK_NAMES = { mirror: T('Mirror'), aura: T('Aura'), dreamme: T('Me in the dream'), costume: T('Costume') };
const wish = signal({}), claudeSt = signal(''), apWished = signal('');   // apWished: what went to the autopilot last
const WishCard = globalThis.WishCard;
const trance = signal(12), TRANCE = [[0, T('only by hand')], [25, T('rarely')], [12, T('now and then')], [5, T('often')]];
// a file handed to one of Dream's upload routes; what goes wrong is said in the line at the top
async function upload(route, file, field = 'file') {
  const fd = new FormData(); fd.append(field, file);
  try {
    const r = await fetch(route, { method: 'POST', body: fd }), j = await r.json().catch(() => ({}));
    if (!r.ok) { say(j.error || T('Upload failed.')); return null; }
    return j;
  } catch (e) { say(T('Upload failed.')); return null; }
}
// the spoken prompt: hold the button, speak, let go – Whisper on this Mac writes it (voice.py), as in the old panel
const VOICE_TYPES = ['audio/webm;codecs=opus', 'audio/webm', 'audio/mp4', 'audio/ogg;codecs=opus'];
const VOICE_ERRORS = { too_short: T('Too short – hold the button, speak, then let go.'),
  unreadable: T('The recording could not be read. Please once more, speak a little longer.'), failed: T('Whisper just stumbled. Please try again.') };
const voice = { rec: null, busy: false, stop: false, tapped: false, at: 0, to: 'prompt', on: signal('') };
// what the words are for: the prompt, a wish (to the autopilot or Claude), the keyword of an AI playlist, a mark in the dance lab
const VOICE_TO = {
  prompt: r => { say(r.kept && store.state.rewrite ? T('“{t}” – taken as spoken, without rewriting.', { t: r.text }) : T('“{t}”', { t: r.text })); store.set('prompt', r.prompt || r.text, { now: true }); },
  wish: r => { say(T('“{t}”', { t: r.text })); askWish(r.text); },
  feedback: r => { say(T('“{t}”', { t: r.text })); link.act('feedback', r.text); },
  topic: r => plSet({ topic: r.text.replace(/[.!?]+$/, '') }),
};
async function voiceStart(to = 'prompt') {
  if (voice.rec && voice.tapped) { voice.tapped = false; voice.rec.stop(); return; }    // tapped before: the second tap takes it
  if (voice.busy) return;
  Object.assign(voice, { busy: true, stop: false, tapped: false, to, at: performance.now() });
  let st, chunks = [], t0 = 0;
  try {
    st = await navigator.mediaDevices.getUserMedia({ audio: true });
    const type = window.MediaRecorder && MediaRecorder.isTypeSupported ? VOICE_TYPES.find(t => MediaRecorder.isTypeSupported(t)) : undefined;
    voice.rec = new MediaRecorder(st, type ? { mimeType: type } : undefined);
  } catch (e) {
    if (st) st.getTracks().forEach(t => t.stop());
    voice.busy = false; voice.rec = null; say(T('Microphone not available: {e}', { e: e.message })); return;
  }
  const rec = voice.rec;
  rec.ondataavailable = e => { if (e.data && e.data.size) chunks.push(e.data); };
  rec.onstop = async () => {
    st.getTracks().forEach(t => t.stop());
    const mime = rec.mimeType || 'audio/webm', blob = new Blob(chunks, { type: mime });
    voice.rec = null; voice.busy = false; voice.on.value = '';
    if (performance.now() - t0 < 600 || blob.size < 1000) { say(VOICE_ERRORS.too_short); return; }
    say(T('Listening … (Whisper, local)'), 30000);
    const fd = new FormData();
    fd.append('audio', blob, 'voice.' + (mime.includes('mp4') ? 'mp4' : mime.includes('ogg') ? 'ogg' : 'webm'));
    fd.append('rewrite', store.state.rewrite && to === 'prompt' ? '1' : '0');
    try {
      const res = await fetch('/voice', { method: 'POST', body: fd }), r = await res.json().catch(() => ({}));
      if (r.text) VOICE_TO[to](r);
      else say(r.error ? VOICE_ERRORS[r.error] || VOICE_ERRORS.failed : !res.ok ? T('Speech recognition not reachable (error {s}).', { s: res.status }) : T('Nothing understood.'));
    } catch (e) { say(T('Speech recognition not reachable: {e}', { e: e.message })); }
  };
  rec.start(); t0 = performance.now(); voice.on.value = to; say(T('Recording … let go, or tap again, to take it'), 30000);
  if (voice.stop) voiceStop();
}
// held: letting go takes it; a short tap keeps recording until the second tap
function voiceStop() {
  if (!voice.busy || voice.tapped) return;
  if (performance.now() - voice.at < 400) { voice.tapped = true; return; }
  if (voice.rec && voice.rec.state === 'recording') voice.rec.stop(); else voice.stop = true;
}
const Mic = ({ id, to, word, title }) => html`<button type="button" id=${id} class=${voice.on.value === to ? 'on' : ''} title=${title || T('Hold and speak – or tap, speak, tap again')} aria-label=${T('Speak')}
  onPointerDown=${ev => { ev.preventDefault(); voiceStart(to); }} onPointerUp=${voiceStop} onPointerLeave=${voiceStop}>🎙${word ? ' ' + word : ''}</button>`;
const pickFile = (accept, then) => { const i = document.createElement('input'); i.type = 'file'; i.accept = accept; i.onchange = () => i.files[0] && then(i.files[0]); i.click(); };
// five fixed places of small pictures (nothing moves when one comes or goes)
function Thumbs({ id, list, acts, none }) {
  const now = media.value && media.value.url, five = list.slice(0, 5);
  return html`<div class="thumbs five" id=${id}>${five.map(g => html`<div class=${'g' + (g.url === now ? ' now' : '')} key=${g.id}>
      <button type="button" class="guse" data-big=${g.url} data-big-kind=${g.kind === 'clip' ? 'clip' : 'img'} title=${(g.url === now ? T('Running now') + ' – ' : '') + (g.kind === 'clip' ? T('Feed in the clip as video: {p}', { p: g.prompt }) : T('Feed in the picture: {p}', { p: g.prompt }))}
        onClick=${() => galleryAct(g.id, 'use')}><img src=${g.thumb} alt="" />${g.kind === 'clip' ? html`<i>▶</i>` : null}</button>
      <span class="gacts">${g.kind === 'img' ? html`<button type="button" disabled=${!!g.saved} title=${g.saved ? T('Saved: {p}', { p: g.saved }) : T('Save for good (~/Pictures/Dream)')}
          onClick=${() => galleryAct(g.id, 'save')}>${g.saved ? '✓' : '💾'}</button>` : null}
        ${acts && g.kind === 'img' ? html`<button type="button" title=${T('Make a clip from this picture')}
          onClick=${() => send({ cmd: 'make', arg: { kind: 'clip', prompt: g.prompt, start: g.url } })}>🎞</button>` : null}
        ${acts ? html`<button type="button" title=${T('Delete from the gallery')} onClick=${() => galleryAct(g.id, 'delete')}>🗑</button>` : null}</span></div>`)}
    ${Array.from({ length: 5 - five.length }, (_, i) => html`<div class="g empty" key=${'e' + i} aria-hidden="true"></div>`)}
    ${five.length ? null : html`<span class="gnone">${none}</span>`}</div>`;
}

const signs = globalThis.DreamSigns.create();              // the moving signs beside the sliders, the shape of the character

// ---------- the stage in this browser: what it shows live and what only its window can do (static/stagelink.js) ----------
const FROM_STAGE = ['status', 'row', 'note', 'window', 'undo', 'effect', 'tempo'];     // always; the rest while a part shows it
const near = signal(false), stageRow = signal(null), stageLine = signal(''), stageWin = signal(null), stageUndo = signal(null), stageEff = signal('');
let noteSeen = 0;
// a stage in a window of its own that lies behind others: browsers draw there once a second or not at all
const covered = computed(() => !!(stageWin.value && stageWin.value.hidden && !stageWin.value.embed));
const link = globalThis.DreamStageLink.panel({
  here: is => { near.value = is; if (!is) { stageRow.value = null; stageLine.value = ''; stageWin.value = null; } },
  picture: (name, blob) => cards.picture(name, blob),
  said(name, x) {
    if (name === 'status') stageLine.value = String(x || '');
    else if (name === 'row') stageRow.value = Array.isArray(x) ? x : null;
    else if (name === 'window') stageWin.value = x;
    else if (name === 'undo') stageUndo.value = x;
    else if (name === 'effect') stageEff.value = String(x || '');
    else if (name === 'tempo') signs.tempo(x || {});
    else if (name === 'note') { if (x && x.t && noteSeen && x.n > noteSeen) say(x.t, 6000); noteSeen = (x && x.n) || 1; }
    else cards.said(name, x);
  },
});
const cards = createCards({ store, send, say, link, fxNames: FX_NAMES, noLink: NO_LINK });

// only what a part in view shows is worked out by the stage and sent (levels 1, the tray's and the open section's rows)
effect(() => {
  const open = items.value.filter(it => it.what.startsWith('part:') && (it.level === 1 || (it.level === 2 && it.where === tray.value) || (it.level === 3 && it.where === section.value)));
  link.want([...FROM_STAGE, ...open.flatMap(it => cards.NEEDS[it.what.slice(5)] || [])]);
});

// a wish, typed or spoken: to the autopilot while it runs, else to Claude (the owner's choice, 2026-12-22)
function askWish(t) {
  if (!t) return false;
  if (pilot.value.on) { send({ cmd: 'wish', arg: { text: t } }); apWished.value = T('To the autopilot: “{t}” – its next chapter takes it up.', { t }); }
  else { apWished.value = ''; send({ wish: t }); wish.value = { ...wish.value, st: 'working', changes: [] }; }
  return true;
}
// a page Claude's answer offers (wish.py): the output window, or the page of a movement mode
const openPage = page => { if (page === 'output') CMDS.output[2](); else { store.set('move_mode', page, { now: true }); setTimeout(() => link.act('page'), 300); } };

const PARTS = {
  ...cards.PARTS,
  playlistedit: () => {
    const p = pl.value, P = globalThis.DreamCommon.playlists, cur = String(v('playlist') || '');
    const save = async () => {
      const { ok, r } = await P.save(p.name, p.text);
      if (ok) { plSet({ open: false, say: T('Saved: “{name}” ({n} scenes).', { name: r.name, n: r.count }) }); store.set('playlist', r.name, { now: true }); }
      else plSet({ say: T('Not saved: a name and at least one scene are needed.') });
    };
    const remove = async () => { const n = p.name.trim(); if (!n) return; await P.remove(n); plSet({ open: false, say: T('Your own version of “{n}” deleted.', { n }) }); };
    const keep = async () => {
      if (!cur.startsWith('AI: ')) { plSet({ say: T('Choose an AI playlist first.') }); return; }
      plSet({ say: await P.keep(cur) ? T('“{name}” is your playlist now (it stays).', { name: cur }) : T('Could not save.') });
    };
    const gen = async ev => {
      ev.preventDefault();
      const topic = p.topic.trim(); if (!topic) { plSet({ say: T('Type or speak a keyword first.') }); return; }
      plSet({ busy: true, say: T('The local language model writes scenes … (up to a minute)') });
      try {
        const { ok, r } = await P.generate(topic);
        if (ok) { plSet({ say: T('New playlist “{name}” with {n} scenes – running (temporary, “📌 Keep” saves it).', { name: r.name, n: r.prompts.length }) }); store.set('playlist', r.name, { now: true }); send({ cmd: 'next' }); }
        else plSet({ say: r.error === 'ollama' ? T('Neither Claude nor the local language model answered (Ollama: install it, get the model once with ollama pull llama3.2:3b).') : T('The language model gave too few usable scenes – try again.') });
      } catch (e) { plSet({ say: T('Error: {e}', { e: e.message }) }); }
      plSet({ busy: false });
    };
    return html`<div class="pled" id="pled">
      <div class="row pledrow"><button type="button" id="pledit" title=${T('Edit the chosen playlist or create a new one')} onClick=${() => plOpen(cur && !cur.startsWith('✨') ? cur : '')}>✎ ${T('Edit')}</button>
        <button type="button" id="plnew" title=${T('New playlist')} onClick=${() => plOpen('')}>＋ ${T('New')}</button>
        <button type="button" id="plkeep" disabled=${!cur.startsWith('AI: ')} title=${T('An AI playlist of this run becomes your own')} onClick=${keep}>📌 ${T('Keep')}</button></div>
      <form class="row pledrow" onSubmit=${gen}><input type="text" id="pltopic" placeholder=${T('✨ AI playlist: a keyword')} value=${p.topic} style="flex:1;min-width:0"
          onInput=${ev => plSet({ topic: ev.currentTarget.value })} /><${Mic} id="pltopicvoice" to="topic" /><button type="submit" id="plgen" disabled=${p.busy}>${T('Make')}</button></form>
      ${p.open ? html`<div id="pleditor"><input type="text" id="plname" placeholder=${T('Name of the playlist')} value=${p.name} onInput=${ev => plSet({ name: ev.currentTarget.value })} />
        <textarea id="pltext" placeholder=${T('One scene per line (in English). Optional: | strength=0.6 drift=0.4 hue=6 pattern=Flow secs=40. First line “# Journey” = dream journey (fixed order, long transitions).')}
          value=${p.text} onInput=${ev => plSet({ text: ev.currentTarget.value })}></textarea>
        <div class="row pledrow"><button type="button" class="on" id="plsave" onClick=${save}>${T('Save')}</button>
          <button type="button" id="pldelete" title=${T('Delete your own version')} onClick=${remove}>${T('Delete')}</button>
          <button type="button" id="plclose" onClick=${() => plSet({ open: false })}>${T('Close')}</button></div></div>` : null}
      <div class="says two hint" id="plstate" title=${p.say}>${p.say}</div></div>`;
  },
  // ✨ with a text of its own instead of the prompt
  makeother: () => html`<input type="text" id="makeprompt" class="makeother" value=${makeOther.value} maxlength="300"
    placeholder=${T('a text other than the prompt …')} title=${T('leave empty = prompt below; e.g. an old lighthouse on a cliff at night')}
    onInput=${ev => { makeOther.value = ev.currentTarget.value; }} />`,
  // a live camera another device lends: who, and "End" (as in the old panel)
  feedend: () => {
    const cam = feeds.value.cam;
    return cam ? html`<div class="row feedrow"><span class="says one">${T('The live camera comes from: {by}', { by: cam.by })}</span>
      <button type="button" id="feedend" title=${T('Ends the live camera this device lends – the input goes back to the Mac')} onClick=${() => send({ feed_end: 'cam' })}>${T('■ End')}</button></div>` : null;
  },
  // "Transform motifs live": the transformation on, the AI resting while there is an input – pressed again: off (bodycard.js)
  bodygo: () => {
    const s = { cam: v('mode') === 'cam', input: v('mode') !== 'dream', rests: !(+v('strength') > 0), strength: +v('strength'), amt: +v('body_amt') };
    const on = s.amt > 0 && (s.rests || !s.input);
    return html`<button type="button" id="bodygo" class=${on ? 'on' : ''} aria-pressed=${on}
      title=${T('Camera, picture or clip stays on the stage as it is and the AI rests; light, rings and material follow the person. The input stays the one you chose. Pressed again: off')}
      onClick=${() => { const p = globalThis.DreamBodyCard.press(s, bodyBefore); bodyBefore = p.before; for (const [k, x] of Object.entries(p.set)) store.set(k, x, { now: true }); }}>${T('Transform motifs live')}</button>`;
  },
  // the stage's hint lines, each where the old panel has it
  autohint: () => html`<${Hint} id="autohint" lines=${2} />`,
  guideline: () => html`<${Hint} id="guideline" />`,
  lookhint: () => html`<${Hint} id="lookhint" lines=${2} />`,
  depthline: () => html`<${Hint} id="depthline" lines=${2} />`,
  bodyline: () => html`<${Hint} id="bodyline" lines=${2} />`,
  movesays: () => html`${['flowwhy', 'clutchnote', 'calibstate', 'posestate'].map(id => html`<${Hint} key=${id} id=${id} lines=${2} />`)}`,
  voice: () => html`<${Mic} id="voice" to="prompt" word=${T('Speak')} title=${T('Hold and speak (key V) – or tap, speak, tap again')} />`,
  // a picture or video of one's own as the input: Dream feeds it in at once
  recreveal: () => html`<button type="button" id="recreveal" title=${T('Opens the folder of the recordings on this Mac')}
    onClick=${() => fetch('/rec/reveal', { method: 'POST' }).then(r => { if (!r.ok) say(T('No recording to show yet.')); }).catch(() => say(T('No recording to show yet.')))}>📂 ${T('Show in Finder')}</button>
    <div class="says" id="recdone" role="status">${rec.value.on ? '● ' + RecCard.clock(recSecs()) : RecCard.say(rec.value) || RecCard.doneText(rec.value.last)}</div>`,
  // what runs now: the picture the AI paints from, the shape of the picture's character (signs.js), the words
  now: () => html`<div class="now" id="nowline">${cards.pictures.input.value ? html`<img id="inthumb" src=${cards.pictures.input.value} alt=${T('Input: the picture the AI is painting from')} />` : html`<i class="nopic" aria-hidden="true"></i>`}
      <div id="character" ref=${el => { if (el && !el.dataset.on) { el.dataset.on = '1'; signs.shape(el); } }}></div></div>
    <div class="says" id="nowtext" title=${nowText.value}>${nowText.value}</div><div class="says" id="streff" title=${stageEff.value}>${stageEff.value}</div>`,
  ownfile: () => html`<button type="button" id="ownfile" title=${T('A picture or a video of your own as the input')}
    onClick=${() => pickFile('image/*,video/*', f => upload('/upload', f))}>📁 ${T('File …')}</button>`,
  // the style reference picture: its look, not its content
  styleref: () => {
    const h = v('style_ref');
    const set = ref => store.set('style_ref', ref, { now: true });
    const take = async f => { if (!f) return; const j = await upload('/style-ref', f); if (j && j.ref) set(j.ref); };
    return html`<label>${T('Style reference picture')}</label><div class="row" id="refrow" title=${T('A picture can also be dropped here')} onDragOver=${ev => { ev.preventDefault(); ev.currentTarget.classList.add('drop'); }}
        onDragLeave=${ev => ev.currentTarget.classList.remove('drop')} onDrop=${ev => { ev.preventDefault(); ev.currentTarget.classList.remove('drop'); take(ev.dataTransfer.files[0]); }}>
      ${h ? html`<img class="refthumb" id="refthumb" src=${'/style-ref/' + h} alt="" />` : null}
      <button type="button" id="refpick" title=${T('Choose a picture whose colours, strokes and textures the AI takes over')}
        onClick=${() => pickFile('image/*', take)}>🖼️ ${h ? T('another …') : T('Picture …')}</button>
      ${h ? html`<button type="button" id="refclear" title=${T('Remove the reference picture')} onClick=${() => set('')}>✕</button>` : null}</div>`;
  },
  // what lies on the motif, as pictures (the names are bodycard.js's; '' = the style world decides)
  bodylooks: () => html`<label>${T('What lies on the motif')}</label><div class="cards" id="bodylooks" role="group">${globalThis.DreamBodyCard.LOOKS.map(([key, name]) => html`<button type="button" key=${key} data-key=${key}
      class=${v('body_look') === key ? 'on' : ''} aria-pressed=${String(v('body_look') === key)} title=${T(name)} onClick=${() => { hold('body_look'); store.set('body_look', key, { now: true }); }}><img src=${'/static/body/' + (key || 'world') + '.webp'} alt="" loading="lazy" /><span>${T(name)}</span></button>`)}</div>`,
  // the band of worlds (worldband.js): a tap fades over, the slider holds a mix, the drift wanders by itself
  worldband: () => html`<div id="worldband" ref=${el => {
    if (!el || el.dataset.on) return;
    el.dataset.on = '1';
    band = globalThis.WorldBand.mount(el, { send: set => { for (const [k, x] of Object.entries(set)) store.set(k, x, { now: true }); } });
    band.set(bandState()); if (bandWorlds) band.worlds(bandWorlds); if (bandDrift) band.drift(bandDrift);
  }}></div>`,
  // the trance of Dreamy Eyes: now, and how often it may come by itself
  trance: () => html`<label>${T('Trance of Dreamy Eyes')}</label><div class="seg" id="trancefreq" role="group" style="--n:4">${TRANCE.map(([n, t]) => html`<button type="button"
      key=${n} class=${trance.value === n ? 'on' : ''} aria-pressed=${String(trance.value === n)} onClick=${() => { trance.value = n; send({ eyes_cfg: { trance_every: n } }); }}>${t}</button>`)}</div>
    <button type="button" id="trance" onClick=${() => { send({ eyes_trance: true }); say(T('The eyes go into trance.')); }}>👁 ${T('Trance now')}</button>`,
  // Claude: asks whether the sign-in works (costs nothing); the answer comes as Claude's state
  claudecheck: () => html`<button type="button" id="claudecheck" title=${T('Asks Anthropic whether the sign-in works – costs nothing')}
    onClick=${() => send({ claude_check: true })}>🔌 ${T('Check the sign-in')}</button><span class="says one" id="claudestat">${claudeSt.value}</span>`,
  // the gallery emptied: asks first, a deletion can be taken back in the old panel only
  galleryclear: () => html`<button type="button" id="gclear" disabled=${!gallery.value.length}
    onClick=${() => { if (confirm(T('Delete all pictures and clips of the gallery? (Saved copies in ~/Pictures/Dream stay.)'))) galleryAct('', 'clear'); }}>🗑 ${T('Gallery: delete all')}</button>`,
  // the Claude field (wish.py): a wish, a new motif or a problem; the answer in the line at the top, ↶ takes it back
  wish: () => {
    // the owner's choice (2026-12-22): while the autopilot runs a wish goes to it (its next chapter, as in the old
    // panel: the stage's `wish`), else to Claude (wish.py), who sets the controls itself
    const w = wish.value, can = WishCard.offer(w, true), ap = pilot.value.on;
    const said = apWished.value || [WishCard.say(w), ...WishCard.chips(w).map(c => c.name + ': ' + c.from + ' → ' + c.to)].filter(Boolean).join(' · ');
    const ask = ev => { ev.preventDefault(); const el = ev.currentTarget.elements.wish; if (askWish(el.value.trim())) el.value = ''; };
    const ph = ap ? T('A wish for the autopilot') : T('Tell Claude');
    return html`<form class="row wishrow" id="wishcard" onSubmit=${ask} data-to=${ap ? 'autopilot' : 'claude'}>
      <input type="text" name="wish" id="wishtext" maxlength="500" style="flex:1" placeholder=${ph} aria-label=${ph} autocomplete="off"
        title=${ap ? T('The autopilot runs: your wish becomes its next chapter. Switched off, Claude sets the controls itself.') : T('Claude sets the controls itself. With the autopilot on, your wish goes to it.')} />
      <${Mic} id="wishvoice" to="wish" /><button type="submit" id="wishgo" disabled=${!ap && w.st === 'working'} title=${T('Do it')}>↵</button>
      ${can && !ap ? html`<button type="button" id="wishdo" title=${T('Does what the answer offers')} onClick=${() => { if (can.page) openPage(can.page); send({ wish_do: true }); wish.value = { ...w, offer: {} }; }}>✓</button>` : null}
      <button type="button" id="wishundo" disabled=${ap || !w.undo} title=${T('Undo')} onClick=${() => send({ wish_undo: true })}>↶</button></form>
      <div class="says" id="wishsay" role="status" aria-live="polite" title=${said}>${said}</div>`;
  },
  // #371: working with the autopilot as with a second VJ – more of this, not this, the next chapter, and its window
  apdo: () => {
    const a = pilot.value, can = a.on && !!(a.title || a.now), off = can ? undefined : T('The autopilot is off or has no chapter yet');
    const b = (id, sign, word, hint, act, ok = can) => html`<button type="button" id=${id} disabled=${!ok}
      title=${ok ? hint : off} aria-label=${word} onClick=${act}>${sign}<span class="w"> ${word}</span></button>`;
    return html`<div class="cmds signs apdo">
      ${b('apmore', '👍', T('More of this'), T('More of this: the chapter goes on (at most twice)'), () => send({ cmd: 'apmore' }))}
      ${b('apless', '👎', T('Not this'), T('Not this: on to something entirely different'), () => send({ cmd: 'apless' }))}
      ${b('apnext', '⏭', T('Next chapter'), T('Next chapter'), () => send({ cmd: 'next' }))}
      ${b('apwin', '🎬', T('Direction'), T('Direction: a window of its own to work with the autopilot as with a second VJ – its plan, more or less of it, and how it does it'),
        () => window.open('/director', 'dream-director', 'popup,width=560,height=820'), true)}</div>`;
  },
  // the style model: a list, its strength beside it
  style: () => html`<${Setting} store=${store} name="style" as="select" options=${STYLES} short=${T('Style model')} />`,
  // the gallery (the last 5 made by hand) and the stack (the last 5 the automatic made): five fixed places each; a tap
  // feeds one in, the one running is framed; 💾 keeps a picture for good, 🎞 makes a clip of it, 🗑 deletes (↶ for 6 s)
  gallery: () => html`<div class="glabel">${T('Gallery (last 5)')}</div>
    ${Thumbs({ id: 'gallery', list: gallery.value, acts: true, none: T('“✨ Make a picture” fills it.') })}
    <div class="gundo" ref=${el => { if (el && !el.contains(undoBox)) el.append(undoBox); }}></div>`,
  stack: () => html`<div class="glabel">${T('Made by itself (last 5)')}</div>
    ${Thumbs({ id: 'autostack', list: stack.value.filter(g => g.kind === 'img'), none: v('auto_make') ? T('The first one is on its way …') : T('Off – “✨ Automatic” above switches it on.') })}`,
  // the clip player of the input Video: Dream's own deck (clipdeck.js), the stage plays
  clip: () => html`<div id="clipdeck" ref=${el => {
    if (!el || el.dataset.on) return;
    el.dataset.on = '1';
    deck = globalThis.DreamClipDeck.mount(el, { send: (op, arg) => send({ cmd: 'clip', arg: { op, ...(arg || {}) } }),
      set: (k, val) => store.set(k, val, { now: true }), make: () => CMDS.makeclip[2]() });
    deck.settings({ clip_fade: store.state.clip_fade, clip_speed: store.state.clip_speed, clip_order: store.state.clip_order });
    if (deckState) deck.state(deckState);
  }}></div>`,
  // the looks on pads: a tap plays one with its transition; ＋ keeps the stand of now on a free pad
  looks: () => {
    const l = looks.value;
    if (!l) return html`<div class="pads three" id="looks"></div>`;
    const free = l.own.findIndex(o => !o);
    return html`<div class="pads three" id="looks">
      ${l.fixed.map(f => html`<button type="button" key=${f.id} data-look=${f.id} class=${l.now && l.now.id === f.id ? 'on' : ''}
        onClick=${() => send({ looks: { play: f.id } })}>${f.icon} ${LOOK_NAMES[f.id] || f.name}</button>`)}
      ${l.own.map((o, i) => (o ? html`<button type="button" key=${'own' + i} data-look=${'own:' + i} class=${l.now && l.now.id === 'own:' + i ? 'on' : ''}
        onClick=${() => send({ looks: { play: 'own:' + i } })}>★ ${o.name}</button>` : null))}
      ${free >= 0 ? html`<button type="button" id="lookkeep" title=${T('Keep the stand of now on a free pad')}
        onClick=${() => { send({ looks: { keep: free, name: C.lookName(store.state.prompt, T('Look {n}', { n: free + 1 })) } }); say(T('Kept on pad {n}.', { n: free + 1 })); }}>＋</button>` : null}</div>`;
  },
  // now and next in two short lines; the sentence only until the autopilot tells more
  autostate: () => {
    const a = pilot.value;
    // the chapter: its title, its parts as a row of lights, now and next – the place keeps its height, nothing to read at length
    const lights = a.parts ? Array.from({ length: Math.min(a.parts, 8) }, (_, i) => html`<u class=${i + 1 < a.part ? 'done' : i + 1 === a.part ? 'on' : ''}></u>`) : null;
    return html`<div class="says" id="autostate" role="status">${a.on && (a.title || a.now || a.next)
      ? html`<div class="chapter" title=${a.why || a.title}><b>${(a.by === 'claude' ? '✦ ' : '') + (a.title || a.now)}</b><i class="parts" aria-hidden="true">${lights}</i></div>
        ${a.title && a.now ? html`<span title=${a.now}>${a.now}</span>` : null}${a.next ? html`<span title=${a.next}>→ ${a.next}</span>` : null}`
      : auto.value || ''}</div>`;
  },
  // the five effect groups: a group's key is lit while one of its effects is on
  fxgroups: () => {
    const fx = v('fx'), on = C.groupsOn(fx);
    return html`<div class="pads" id="fxgroups">${C.GROUPS.map(g => html`<button type="button" key=${g.id} data-group=${g.id}
      class=${on.includes(g.id) ? 'on' : ''} title=${g.fx.map(e => FX_NAMES[e]).join(' · ')}
      onClick=${() => store.set('fx', C.toggleGroup(fx, g.id, fxPick), { now: true })}>${GROUP_NAMES[g.id][0]}<br/>${GROUP_NAMES[g.id][1]}</button>`)}</div>
      <div class="says one" id="fxnow" title=${sayOf('fxstate')}>${sayOf('fxstate') || String(fx || '').split('+').filter(e => FX_NAMES[e]).map(e => FX_NAMES[e]).join(' + ') || '–'}</div>`;
  },
  // the twelve effects one by one (at most three groups at once, of alike effects only one: consolecore.js)
  fxsingle: () => {
    const fx = v('fx'), cur = String(fx || '').split('+');
    const flipFx = e => {
      const next = C.toggleEffect(fx, e);
      if (next.split('+').includes(e)) { fxPick[C.groupOf(e)] = e; pref('fxpick', JSON.stringify(fxPick)); }
      store.set('fx', next, { now: true });
    };
    return html`<label>${T('The twelve effects one by one')}</label><div class="pads wide" id="fxsingle">${C.ALL_FX.map(e => html`<button type="button"
      key=${e} data-fx=${e} class=${cur.includes(e) ? 'on' : ''} onClick=${() => flipFx(e)}>${FX_NAMES[e]}</button>`)}</div>`;
  },
  // inspirations: at most two words, a third replaces the oldest (static/inspire.js)
  inspire: () => {
    const words = Inspire.parse(v('inspire'));
    const add = ev => {
      ev.preventDefault();
      const el = ev.currentTarget.elements.word, w = el.value.trim();
      if (w && !words.some(x => x.toLowerCase() === w.toLowerCase())) store.set('inspire', Inspire.toggle(store.state.inspire, w), { now: true });
      el.value = '';
    };
    return html`<label for="inspword">${T('Inspiration')}</label>
      <form class="row" onSubmit=${add}><input type="text" id="inspword" name="word" style="flex:1" placeholder=${T('a word, then Enter')} autocomplete="off" />
        <button type="submit" id="inspadd" title=${T('A word the dream shows clearly: strongly for a few seconds, then woven in.')}>✦</button></form>
      <div class="chips" id="insplist">${words.length ? words.map(w => html`<button type="button" key=${w} class="on" title=${T('Fade out')}
        onClick=${() => store.set('inspire', Inspire.toggle(store.state.inspire, w), { now: true })}>✦ ${w} ✕</button>`) : T('None active.')}</div>`;
  },
};
const PART_NAMES = { now: T('Now running'), worldband: T('Style world'), bodylooks: T('What lies on the motif'), musicsays: T('What Dream hears'), moving: T('What Dream detects'), sources: T('Sources'), hue: T('Hue Bridge and lamps'), stars: T('Star projectors'), wled: T('Room light: device and state'), claudemoney: T('What Claude cost'), fxgroups: T('Effect groups'), fxsingle: T('The twelve effects one by one'), inspire: T('Inspiration'), autostate: T('Autopilot'), autohint: T('What the automatic does'), guideline: T('What the depth does to the figure'), lookhint: T('Style model: state'), depthline: T('Depth light: state'), bodyline: T('Motif transformed: state'), movesays: T('Movement: what it says'), makeother: T('A text other than the prompt'), feedend: T('End the lent camera'), bodygo: T('Transform motifs live'), stack: T('Made by itself'), apdo: T('Work with the autopilot'),
  outwlan: T('Output over Wi-Fi'), recreveal: T('Show the recording in the Finder'), audiofile: T('Music file and its player'),
  movepages: T('Pages of Dream Dance and Flowtrack'), calibrate: T('Calibrate camera and projector'), dancetable: T('What a movement does (table)'),
  wish: T('Tell Claude'), claudecheck: T('Check the sign-in'), gallery: T('Gallery and your own picture'), clip: T('Clip player and library'),
  voice: T('Speak the prompt'), galleryclear: T('Gallery: delete all'), promptmix: T('What the AI gets'), style: T('Style model'), styleref: T('Style reference picture'),
  depthpicture: T('The depth Dream sees'), looks: T('Scene pads'), playlistedit: T('Edit, new and AI playlist'), cloud: T('Cloud GPU: start and delete'),
  measure: T('Measure'), midi: T('MIDI: learn and forget'), sensors: T('Sensors: learn, hit target'), wearables: T('Wristband and receiver'),
  knobs: T('Knob box'), links: T('Dream Control, Dreamy Eyes, dream windows, guests'), trance: T('Trance of Dreamy Eyes') };
// the areas' and sections' names (the table keeps ids; the words are the page's, so the translation check sees them)
const NAMES = { picture: T('Picture and output'), music: T('Music'), body: T('Body'), auto: T('Autopilot'), input: T('Input and motif'),
  dream: T('Dream'), fx: T('Effects'), light: T('Depth light'), material: T('Transform the motif'), scenes: T('Scenes'),
  compute: T('Computing'), output: T('Output'), devices: T('Devices'), roomlight: T('Room light'), claude: T('Claude'), guests: T('Guests and windows') };


// the words of a setting drawn as one button; settings whose area already names them (no label of their own)
const TEXTS = { running: () => [iw('▶ ' + T('Continue')), iw('⏸ ' + T('Pause'))], clutch: () => ['🔓 ' + T('Clutch'), '🔒 ' + T('Clutch')],
  auto: () => ['🤖 ' + T('OFF'), '🤖 ' + T('ON')],   // the area's title says whose
  auto_make: () => ['✨ ' + T('Automatic: off'), '✨ ' + T('Automatic: on')] };   // the area's title says whose
const PLAIN = ['music', 'move_mode', 'mode', 'playlist'];
// one word where the area already says the rest: nobody reads a sentence during a show (the full label is the hint)
const SHORT = { drift: T('Drift'), smooth: T('Smoothing'), sharpen: T('Sharpen'), morph: T('Morph'), flow: T('Flow'), fx_amt: T('Strength'),
  sens: T('Reaction'), motion_sens: T('Strength'), depth_light: T('Light'), depth_lines: T('Contours'), body_amt: T('Strength'),
  edges: T('Outlines'), edges_scale: T('Strength'), depth_shape: T('Depth'), depth_shape_scale: T('Strength'), fx_beat: '♪ ' + T('on the beat'),
  music_pattern: T('Pattern'), music_patterns: T('Change it by itself'), music_drop: T('Drop → scene'), beat_snap: T('On the beat'),
  dance_set: T('Set'), dance_profile: T('Measures'), flow_auto: T('Automatic'), flow_profile: T('Person'), move_cam: T('Mac camera'), move_now: T('At once'),
  touch_amt: T('Hands'), body_grow: T('Grown'), pose_scale: T('Pose'), flow_unproject: T('Projection'),
  style_amt: T('Style'), style_ref_amt: T('Reference'), drift_prompt: T('Vary the prompt') };
// how long the autopilot leaves a control to the hand that moved it (the stage's rule, told here so the hand is seen)
const HOLD = { prompt: 120, playlist: 120, world: 120, world_to: 120, world_mix: 120, mode: 120, inspire: 120, depth_move: 120, body_look: 120, style: 120 };
const held = signal({}), tick = signal(0);
setInterval(() => { if (Object.keys(held.value).length) tick.value++; }, 1000);   // the seconds beside a held control
const hold = k => {
  if (!pilot.value.on || !v('auto')) return;
  const until = Date.now() + (HOLD[k] || 60) * 1000;
  held.value = { ...held.value, [k]: until };
  setTimeout(() => { if (held.value[k] === until) { const h = { ...held.value }; delete h[k]; held.value = h; } }, (HOLD[k] || 60) * 1000);
};
for (const type of ['input', 'change']) document.addEventListener(type, ev => {
  const el = ev.target.closest && ev.target.closest('[data-setting]');
  if (!el || !ev.isTrusted) return;
  hold(el.dataset.setting);
  // “Music file” chosen: which one? (the stage plays it, so only in its browser)
  if (type === 'change' && el.dataset.setting === 'music' && ev.target.value === 'file') { if (link.here) cards.musicFile(); else say(NO_LINK(), 6000); }
}, true);

// ---------- one row of the table ----------
function label(it) {
  const k = settingOf(it), e = k && store.schema.value[k];
  if (e) return T(e.label || k);
  const name = it.what.split(':')[1];
  if (it.what.startsWith('cmd:')) return typeof CMDS[name][0] === 'function' ? CMDS[name][0]() : CMDS[name][0];
  return PART_NAMES[name] || name;
}
function Item({ it, inTray }) {
  const id = idOf(it), k = settingOf(it), why = k ? resting.value[k] : '';
  const part = it.what.startsWith('part:') ? Object.keys(BY_PART).find(s => BY_PART[s] === it.what.slice(5)) : null;
  const mine = !!held.value[k || part] && pilot.value.on, led = !mine && leads(k || part), touched = pilot.value.on && pilot.value.touch.includes(k || part);
  const secs = mine ? (tick.value, Math.max(0, Math.ceil((held.value[k || part] - Date.now()) / 1000))) : 0;
  const cls = ['it', PLAIN.includes(k) ? 'plain' : '', it.big ? 'big' : '', it.wide ? 'wide' : '', it.pinned ? 'pinned' : '', why !== undefined && why !== '' ? 'rests' : '', led ? 'led' : '', mine ? 'held' : '', touched ? 'touched' : '', inTray || it.pinned ? 'haspin' : ''].filter(Boolean).join(' ');
  const pinBtn = (inTray || it.pinned) && !it.todo ? html`<button type="button" class=${'pin' + (pins.value.includes(id) ? ' on' : '')} data-pin=${id}
    title=${pins.value.includes(id) ? T('On the surface. Put it back into the detail tray') : T('Bring onto the surface: then it is always in view')}
    onClick=${() => pin(id)}>📌</button>` : null;
  if (it.todo) return html`<div class="it todo" data-item=${id} title=${T('Not in this panel yet – the old panel has it.')}><span>${label(it)}</span><small>${T('old panel')}</small></div>`;
  let body;
  if (it.what.startsWith('cmd:')) body = html`<${Cmd} name=${it.what.slice(4)} />`;
  else if (it.what.startsWith('part:')) body = PARTS[it.what.slice(5)]();
  else body = html`<${Setting} store=${store} name=${k} as=${it.as} only=${it.only} options=${OPTIONS[k]} short=${SHORT[k]} texts=${TEXTS[k] && TEXTS[k]()} live=${it.live} />`;
  return html`<div class=${cls} data-item=${id} style=${mine ? { '--secs': secs } : undefined} title=${why ? T('No effect right now: {why}. The control keeps its value.', { why })
      : led ? T('The autopilot leads this. Move it and it leaves it to you for a while.')
      : mine ? T('Yours for now: the autopilot takes it back after a minute or two.') : undefined}>
    ${body}${why ? html`<small class="why">${why}</small>` : null}${pinBtn}</div>`;
}
const list = (where, level, test = () => true) => rows(items.value, where, level).filter(test).map(it => html`<${Item} key=${idOf(it)} it=${it} />`);

// ---------- the areas of the surface ----------
function Area({ id, player, children }) {
  const a = areaOf(id), more = ITEMS.some(it => it.where === id && it.level === 2);
  const style = a.colour ? { '--c': `var(--c-${a.colour})` } : undefined;
  return html`<section class=${'area' + (player ? ' player' : '')} data-area=${id} style=${style}>
    <h3>${NAMES[a.id]}${more ? html`<button type="button" class=${'btn more' + (tray.value === id ? ' on' : '')} data-more=${id}
      title=${T('The rarer settings of “{a}” in the detail tray', { a: NAMES[a.id] })} onClick=${() => openTray(id)}>${T('more ›')}</button>` : null}</h3>
    ${children || (player ? html`<div class="cmdrow">${list(id, 1, isCmd)}</div>${list(id, 1, it => !isCmd(it))}` : html`${list(id, 1, it => !isCmd(it))}<div class="cmdrow">${list(id, 1, isCmd)}</div>`)}</section>`;
}
const isCmd = it => it.what.startsWith('cmd:') || it.as === 'toggle';
// The stage itself runs here, in the picture's place, while no other window holds it (#372): one window is enough, and
// a stage that is in view is never slowed down by the browser as a covered window is. Another stage (the old panel, a
// second screen) goes first: then this one ends and the frame shows what the outputs show. A lock lets one panel window
// of this browser hold it, never two.
const STAGE_W = 960, STAGE_H = 540;                        // the embedded stage's own window; shown smaller by a transform
const own = signal(false);
let ownWait = 0, ownFree = null, everStage = false;
const takeStage = () => {
  if (own.peek() || ownFree || stages.peek() !== 0 || !online.peek()) return;
  const hold = () => new Promise(done => { ownFree = done; own.value = true; });
  if (navigator.locks) navigator.locks.request('dream-panel-stage', { ifAvailable: true }, lock => (lock && stages.peek() === 0 ? hold() : null)).catch(() => {});
  else hold();
};
const leaveStage = () => { own.value = false; if (ownFree) ownFree(); ownFree = null; };
effect(() => {
  const n = stages.value, on = online.value;
  clearTimeout(ownWait);
  if (own.peek()) { if (n > 1) { leaveStage(); say(T('Another stage is open: it plays now.'), 6000); } return; }
  if (n > 0) everStage = true;
  if (on && n === 0) ownWait = setTimeout(takeStage, everStage ? 3000 : 400);   // a stage that is only reloading comes back first
});
function Picture() {
  const mine = own.value;
  return html`<div class="framebox" ref=${el => { if (el && !el.fitted) { el.fitted = new ResizeObserver(() => el.style.setProperty('--k', el.clientWidth / STAGE_W)); el.fitted.observe(el); } }}>
      ${mine ? html`<iframe class="stagein" key="stage" id="stagein" src="/?embed=1" allow="camera; microphone; midi; autoplay; display-capture; fullscreen" tabindex="-1" style=${{ width: STAGE_W + 'px', height: STAGE_H + 'px' }} title=${T('The stage: it paints and shows the picture')}></iframe>`
        : html`<iframe class="frame" key="out" id="out" src="/output?preview" tabindex="-1" title=${T('The picture the audience sees')}></iframe>`}</div>
    <div class="cmds signs">${list('picture', 1, isCmd)}</div>${list('picture', 1, it => !isCmd(it))}`;
}
function Input() {
  const mode = v('mode'), inTray = list('input', 1, it => [].concat(it.tray).includes(mode));
  return html`<${Area} id="input">
    ${list('input', 1, it => it.what === 'mode')}
    <div class="trayslot" id="inputtray" data-mode=${mode}>${(says.value.srchint || {}).warn ? (v('auto_make') && (mode === 'img' || mode === 'vid')
      ? html`<div class="says hint one" id="say-srchint" role="status">${mode === 'vid' ? T('✨ The automatic is making the first clip …') : T('✨ The automatic is painting the first picture …')}</div>`
      : html`<${Hint} id="srchint" />`) : null}${inTray.length ? inTray
      : html`<span class="none">${sayOf('srchint') || T('Paints only from the prompt and the last picture.')}</span>`}</div>
    ${list('input', 1, it => it.what !== 'mode' && !it.tray)}<//>`;
}
function Dream() {
  return html`<${Area} id="dream">${list('dream', 1, it => it.big)}<div class="two">${list('dream', 1, it => !it.big && it.what !== 'part:now')}</div><div class="spacer"></div>${list('dream', 1, it => it.what === 'part:now')}<//>`;
}
function Tray() {
  const a = areaOf(tray.value) || areaOf('light'), all = rows(items.value, a.id, 2).concat(rows(items.value, a.id, 1).filter(it => it.pinned));
  const style = { '--c': a.colour ? `var(--c-${a.colour})` : 'var(--accent)' };
  const ordered = ITEMS.filter(it => it.where === a.id && it.level === 2).map(it => all.find(x => x.what === it.what)).filter(Boolean);
  return html`<div class="col tray" id="tray" data-tray=${a.id} style=${style}>
    <section class="area"><h3>${T('Detail')}</h3>
      <select id="traypick" aria-label=${T('Detail of')} value=${a.id} onChange=${ev => openTray(ev.currentTarget.value)}>
        ${AREAS.filter(x => ITEMS.some(it => it.where === x.id && it.level === 2)).map(x => html`<option key=${x.id} value=${x.id}>${NAMES[x.id]}</option>`)}</select></section>
    <div class="traybody">${ordered.map(it => (it.pinned
      ? html`<div class="it todo" key=${idOf(it)} data-item=${'tray-' + idOf(it)}><span>${label(it)}</span><button type="button" class="pin on" style="position:static"
          data-pin=${idOf(it)} title=${T('On the surface. Put it back into the detail tray')} onClick=${() => pin(idOf(it))}>📌</button></div>`
      : html`<${Item} key=${idOf(it)} it=${it} inTray=${true} />`))}</div>
    <p class="hint">${T('Stays until you choose another one. Covers nothing. 📌 brings a setting onto the surface.')}</p></div>`;
}
function Settings() {
  const cur = section.value;
  if (!cur) return null;
  return html`<dialog id="settings" ref=${el => { if (el && !el.open) el.showModal(); }} onClose=${() => { section.value = ''; }}
      onClick=${ev => { if (ev.target === ev.currentTarget) ev.currentTarget.close(); }}>
    <div class="dhead"><h2>⚙ ${T('Settings')}</h2><button type="button" class="btn" id="settingsclose" aria-label=${T('Close')} onClick=${ev => ev.currentTarget.closest('dialog').close()}>✕</button></div>
    <div class="setpage"><nav class="setnav" aria-label=${T('Sections')}>${SECTIONS.map(s => html`<button type="button" key=${s.id} data-section=${s.id}
      aria-current=${String(s.id === cur)} onClick=${() => { section.value = s.id; }}>${NAMES[s.id]}</button>`)}</nav>
      <div class="setbody" key=${cur}>${list(cur, 3)}</div></div></dialog>`;
}
function App() {
  const lang = globalThis.I18N.lang;
  return html`<header class="top"><b ref=${el => { if (el) { el.setAttribute('translate', 'no'); el.textContent = 'Dream'; } }}></b><div id="status"></div>
      <span class=${'sp' + (online.value ? (stages.value === 0 || covered.value ? ' offline' : making.value && making.value.busy ? ' busy' : '') : ' offline')} role="status">${!online.value ? T('Dream not reachable – trying again …')
        : stages.value === 0 ? T('The stage is starting …') : making.value && making.value.busy ? making.value.text : note.value || (covered.value ? T('The stage’s window is covered: the browser slows the picture and the music down. Bring it to the front, or close it – then it runs here.') : stageLine.value)}</span>
      <span class="seg" role="group" aria-label="Language">${['de', 'en'].map(l => html`<button type="button" key=${l} class=${'btn' + (l === lang ? ' on' : '')}
        aria-pressed=${String(l === lang)} onClick=${() => globalThis.I18N.setLang(l)}>${l.toUpperCase()}</button>`)}</span>
      <button type="button" class="btn" id="relieve" title=${T('Relieve: takes back, step by step and softly, what costs the most – until Dream runs smoothly again')}
        onClick=${() => send({ cmd: 'relieve' })}>${relief.value ? relief.value.face : '🔮'} ${relief.value && relief.value.busy ? relief.value.step + '/' + relief.value.total : T('Relieve')}</button>
      <button type="button" class="btn" id="relieveundo" disabled=${!(stageUndo.value && stageUndo.value.relieve)} title=${T('Take back what “Relieve” changed')} onClick=${() => send({ cmd: 'relieve_undo' })}>↶</button>
      <button type="button" class="btn" id="reset" title=${T('Sliders, effects, style and master back to their home values')} onClick=${() => send({ reset: true })}>↺ ${T('Reset')}</button>
      <button type="button" class="btn" id="resetundo" title=${T('Undo the reset')} onClick=${() => send({ reset: 'undo' })}>↶</button>
      <button type="button" class="btn" id="opensettings" title=${T('What you hardly ever change')} onClick=${() => { section.value = SECTIONS[0].id; }}>⚙ ${T('Settings')}</button>
      <a class="btn" id="oldpanel" href="/" target="dream-stage" title=${T('The old panel, with the stage in its own window')}>${T('Old panel')}</a>
      <button type="button" class=${'btn' + (hints.value ? ' on' : '')} id="hints" aria-pressed=${String(hints.value)}
        title=${T('Hints while the mouse is over a control: on or off')} onClick=${() => { hints.value = !hints.value; pref('hints', hints.value ? '1' : '0'); }}>💬 ${T('Hints')}</button>
    </header>
    <div class="cols">
      <div class="col" data-col="picture"><${Picture} /><${Area} id="music" player=${true} /><${Area} id="body" player=${true} /><${Area} id="auto" player=${true} /></div>
      <div class="col" data-col="input"><${Input} /></div>
      <div class="col" data-col="dream"><${Dream} /></div>
      <div class="col" data-col="fx"><${Area} id="fx" /><${Area} id="light" /><${Area} id="material" /><div class="spacer"></div><${Area} id="scenes" /></div>
      <${Tray} />
    </div><${Settings} />`;
}
render(html`<${App} />`, document.getElementById('app'));

// ---------- the status row (#358) ----------
globalThis.DreamHoverView.mount(document);   // the gallery, the stack and the library's clips: large under the mouse
const bar = globalThis.DreamStatus.mount(document.getElementById('status'), {});
effect(() => {
  // the stage tells its own row, as the old panel shows it; without its line (another browser) what /ctl says
  if (stageRow.value) { bar.show(stageRow.value); return; }
  const it = [], move = v('move_mode');
  if (v('running') === false) it.push(['pause', 'warn', '⏸ ' + T('Pause')]);
  if (v('auto')) it.push(['auto', 'on', '🤖 ' + T('Autopilot')]);
  if (v('playlist')) it.push(['playlist', 'on', '▶ ' + globalThis.I18N.name(v('playlist'))]);
  if (v('music') && v('music') !== 'off') it.push(['music', 'on', T('♪ Music')]);
  if (move && move !== 'off') it.push(['move', 'on', { mood: T('Mood'), flowtrack: 'Flowtrack', dance: 'Dream Dance' }[move] || move]);
  if (rec.value.on) it.push(['rec', 'warn', '● ' + T('Recording')]);
  if (+v('master') < 1) it.push(['master', 'warn', T('Master brightness {p} %', { p: Math.round(+v('master') * 100) })]);
  bar.show(it);
});

// ---------- hints: short pop-up texts instead of a help page; one switch turns them on or off ----------
const tip = document.getElementById('tip');
let tipWait = 0;
document.addEventListener('mouseover', ev => {
  const el = ev.target.closest && ev.target.closest('[title], [data-tip]');
  if (el && el.hasAttribute('title')) { if (el.title) el.dataset.tip = el.title; el.removeAttribute('title'); }
  clearTimeout(tipWait); tip.style.display = 'none';
  if (!hints.value || !el || !el.dataset.tip) return;
  tipWait = setTimeout(() => {                             // only for a mouse that rests: never in the way of a quick hand
    tip.textContent = el.dataset.tip; tip.style.display = 'block';
    const r = el.getBoundingClientRect(), w = tip.offsetWidth, h = tip.offsetHeight;
    tip.style.left = Math.max(6, Math.min(innerWidth - w - 6, r.left)) + 'px';
    tip.style.top = (r.bottom + h + 10 > innerHeight ? r.top - h - 6 : r.bottom + 6) + 'px';
  }, 700);
});
document.addEventListener('pointerdown', () => { clearTimeout(tipWait); tip.style.display = 'none'; }, true);
// the keys of the old panel: space pauses, T taps, V held speaks, S saves, E trance, K clutch, L the movement page, Q the
// guests' code, D the diagnostics; in the dance lab G/B mark good and bad and R records
const typing = el => el.tagName === 'TEXTAREA' || el.tagName === 'SELECT' || (el.tagName === 'INPUT' && !['checkbox', 'range', 'radio', 'button'].includes(el.type));
const labOpen = () => !!((cards.heard.value.moving || {}).lab || {}).open;
const KEYS = {
  ' ': () => store.set('running', !store.state.running, { now: true }), t: () => send({ cmd: 'tap' }), v: () => voiceStart(labOpen() ? 'feedback' : 'prompt'),
  s: () => CMDS.save[2](), e: () => send({ eyes_trance: true }), l: () => cards.movePage(), q: () => send({ cmd: 'qr' }), d: () => cards.diag(!cards.diagOn.value),
  k: () => { if (store.state.move_mode === 'dance') store.set('clutch', !store.state.clutch, { now: true }); },
  g: () => labOpen() && send({ cmd: 'dance_fb', arg: 'good' }), b: () => labOpen() && send({ cmd: 'dance_fb', arg: 'bad' }), r: () => labOpen() && send({ cmd: 'dance_rec' }),
};
document.addEventListener('keydown', ev => {
  if (typing(ev.target) || ev.target.closest('dialog') || ev.metaKey || ev.ctrlKey || ev.altKey) return;
  const k = ev.key.toLowerCase();
  if (!Object.hasOwn(KEYS, k)) return;
  if (k === ' ') ev.preventDefault();
  if (!ev.repeat) KEYS[k]();
});
document.addEventListener('keyup', ev => { if (ev.key.toLowerCase() === 'v') voiceStop(); });
effect(() => { if (!hints.value) tip.style.display = 'none'; });
effect(() => { for (const k of ['world', 'world_to', 'world_mix', 'world_auto']) v(k); if (band) band.set(bandState()); });

// ---------- the sliders' own drawing (sliders.js), as in the old panel: zero mark and "0" button, the fill's colour
// for how much a setting shapes the picture, a double click brings a slider home ----------
const sliders = globalThis.DreamSliders.create({ painted: signs.paint, on: k => !!store.state[k] && store.state[k] !== 'off' });
let scanWait = 0;
effect(() => {                                            // after rows were drawn or moved: take them in
  store.schema.value; items.value; tray.value; section.value; v('mode');
  clearTimeout(scanWait); scanWait = setTimeout(() => { sliders.scan(); sliders.paint(); }, 0);
});
store.on(() => queueMicrotask(sliders.paint));

// ---------- connect ----------
function connect() {
  ws = new WebSocket(`${location.protocol === 'https:' ? 'wss' : 'ws'}://${location.host}/ctl`);
  ws.onmessage = ev => {
    if (typeof ev.data !== 'string') return;
    let m; try { m = JSON.parse(ev.data); } catch (e) { return; }
    if (m.playlists) store.list('playlists', m.playlists);
    if (m.cams) store.list('cams', m.cams);
    if (m.can) store.role(m);
    if (m.schema) { store.greet({ schema: m.schema }); sliders.schema(m.schema); }
    if (m.state) store.apply(m.state);
    if (m.set) store.apply(m.set);
    if (m.rec && typeof m.rec === 'object') {
      const was = rec.value, r = rec.value = { ...m.rec, on: !!m.rec.on, at: performance.now() };
      const bad = RecCard.say(r), done = was.on && !r.on ? RecCard.doneText(r.last) : '';
      if (bad && bad !== RecCard.say(was)) say(bad, 10000); else if (done) say(done, 10000);
    }
    if (m.cmd === 'now' && m.arg) nowText.value = String(m.arg.text || '');
    if (m.cmd === 'autostate' && m.arg) {
      store.live('autostate', m.arg.text);
      const a = m.arg;
      // a message that only carries the sentence changes nothing of what was told before
      if (a.on === false) { pilot.value = { on: false, leads: [], now: '', next: '', touch: [] }; held.value = {}; }
      if (a.held && typeof a.held === 'object') {
        const now = Date.now(), h = {};
        for (const k in a.held) h[k] = now + (+a.held[k] || 0) * 1000;
        held.value = h;
      }
      if (a.on !== false && Array.isArray(a.leads)) pilot.value = { on: true, leads: a.leads, now: a.now || '', next: a.next || '', title: a.title || '', part: +a.part || 0, parts: +a.parts || 0, by: a.by || '', why: a.why || '',
        touch: Array.isArray(a.touch) ? a.touch : a.touch ? [a.touch] : [] };   // a list of the keys just set (one key in an earlier form)
    }
    cards.hear(m);
    if (m.live) stages.value = +m.live.stages || 0;
    if (m.cmd === 'makestate' && m.arg) { const was = making.value; making.value = { text: String(m.arg.text || ''), busy: !!m.arg.busy };
      if (!m.arg.busy && was && was.busy && m.arg.text) say(String(m.arg.text), 8000); }
    if (m.cmd === 'stagesays' && m.arg && typeof m.arg === 'object') says.value = { ...says.value, ...m.arg };
    if (m.stagesays && typeof m.stagesays === 'object') says.value = m.stagesays;
    if (m.feeds && typeof m.feeds === 'object') feeds.value = m.feeds;
    if (m.gallery) gallery.value = m.gallery;
    if (Array.isArray(m.stack)) stack.value = m.stack;
    if (m.cmd === 'media' && m.arg) media.value = m.arg;
    if (m.media !== undefined) media.value = m.media;
    if (m.eyes_cfg) trance.value = +m.eyes_cfg.trance_every || 0;
    if (m.claude) claudeSt.value = globalThis.ClaudeCard.say(m.claude);
    if (m.dance && m.dance.slots && Array.isArray(m.dance.slots.sets)) store.list('dance_sets', m.dance.slots.sets);
    if (m.dance && m.dance.profiles && Array.isArray(m.dance.profiles.names)) store.list('dance_profiles', m.dance.profiles.names);
    if (m.dance && Array.isArray(m.dance.performers)) store.list('flow_profiles', m.dance.performers);
    if (m.wish) {
      wish.value = m.wish; apWished.value = '';
    }
    if (m.worlds) { bandWorlds = m.worlds; if (band) band.worlds(m.worlds); }
    if (m.world_drift) { bandDrift = m.world_drift; if (band) band.drift(m.world_drift); }
    if (m.looks) looks.value = { ...(looks.value || {}), ...m.looks };
    if (m.cmd === 'clipdeck' && m.arg) { deckState = m.arg; if (deck) deck.state(m.arg); }
    if (m.library && deck) deck.changed(m.library);
    if (m.cmd === 'tapstate' && m.arg) tapText.value = m.arg.on ? String(m.arg.text || '').replace(/^Tap:\s*/, '') : '';
    if (m.cmd === 'relievestate' && m.arg) relief.value = m.arg;
  };
  ws.onopen = () => {
    online.value = true;
    fetch('/flow/profiles').then(r => (r.ok ? r.json() : null)).then(d => { if (d && Array.isArray(d.profiles)) store.list('flow_profiles', d.profiles); }).catch(() => { /* comes with the next change */ });
  };
  ws.onclose = () => { ws = null; online.value = false; setTimeout(connect, 2000); };
}
connect();
link.start();
