// #291: the rules of the new panel (the prototype console, static/console.html) – pure, no DOM, no network: the page
// calls them, the Node tests the same way (tests/js/consolecore.test.mjs). A global `DreamConsole` (or module.exports).
//
// - MAIN: the fixed main sliders and the setting each one moves today (null: no setting yet – the slider is shown,
//   visibly inactive). The camera sliders ("me", "aura") act only with the camera as the input.
// - effect groups: the twelve effects in five groups; at most MAX_GROUPS groups at once (the oldest goes), and of the
//   alike effects one at a time (as the old panel does).
// - ingredients: prompt pieces that are part of the prompt itself (", in soft mist"), so every page that knows the
//   prompt knows which are on; the motif is the prompt without them.
// - players: who moves a slider right now – the hand, the autopilot, the music, the body – from the changes Dream tells
//   (`by`) and the stage's live parts (its bridge).
(function (root) {
  'use strict';
  const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));

  // ---------- the main sliders ----------
  const MAIN = [
    { id: 'room', key: 'strength', stage: 2 },
    { id: 'me', key: null, stage: 2, cam: true },
    { id: 'aura', key: null, stage: 2, cam: true },
    { id: 'live', key: 'drift', stage: 2 },
    { id: 'zoom', key: 'zoom', stage: 2 },
    { id: 'colour', key: 'hue', stage: 2 },
    { id: 'fx', key: 'fx_amt', stage: 3 },
    { id: 'bright', key: 'master', stage: 4 },
  ];
  // Is this main slider in use now? state: the shared state (mode). No setting: never. A camera slider: only with the
  // camera as the input (and even then today it has no setting – see MAIN).
  function sliderActive(s, state = {}) {
    if (!s || !s.key) return false;
    return !s.cam || state.mode === 'cam';
  }
  // value ↔ share of the track (0 … 1) for a setting's range {lo, hi}
  const share = (v, r) => (r && r.hi > r.lo ? clamp((v - r.lo) / (r.hi - r.lo)) : 0);
  const value = (u, r) => (r ? r.lo + clamp(u) * (r.hi - r.lo) : 0);

  // ---------- effect groups ----------
  const GROUPS = [
    { id: 'symmetry', fx: ['kaleido', 'mandala', 'mirror'] },
    { id: 'space', fx: ['tunnel', 'waves'] },
    { id: 'afterglow', fx: ['feedback', 'trails'] },
    { id: 'glitch', fx: ['pixel', 'raster', 'rgb', 'glitch'] },
    { id: 'colour', fx: ['hue'] },
  ];
  const MAX_GROUPS = 3;
  const ALIKE = [['kaleido', 'mandala', 'mirror'], ['pixel', 'raster'], ['feedback', 'trails']];   // one of each at most
  const ALL_FX = GROUPS.flatMap(g => g.fx);
  const groupOf = e => (GROUPS.find(g => g.fx.includes(e)) || {}).id || null;
  const list = fx => [...new Set(String(fx || '').split('+').filter(e => ALL_FX.includes(e)))];
  // the groups that are on, the oldest first (the effects keep the order they came in)
  function groupsOn(fx) {
    const out = [];
    for (const e of list(fx)) { const g = groupOf(e); if (!out.includes(g)) out.push(g); }
    return out;
  }
  // no more than MAX_GROUPS groups: the oldest go, the newest (`keep`) stays
  function capGroups(effects, keep) {
    let on = groupsOn(effects.join('+'));
    while (on.length > MAX_GROUPS) {
      const drop = on.find(g => g !== keep);
      effects = effects.filter(e => groupOf(e) !== drop);
      on = groupsOn(effects.join('+'));
    }
    return effects;
  }
  // a group's tile: on → all its effects off; off → its chosen effect (pick[group], else its first) on
  function toggleGroup(fx, id, pick = {}) {
    const g = GROUPS.find(x => x.id === id);
    if (!g) return list(fx).join('+');
    const cur = list(fx);
    if (cur.some(e => g.fx.includes(e))) return cur.filter(e => !g.fx.includes(e)).join('+');
    const e = g.fx.includes(pick[id]) ? pick[id] : g.fx[0];
    return capGroups(cur.concat(e), id).join('+');
  }
  // one effect (the fine settings): on/off; of alike effects only one; at most MAX_GROUPS groups
  function toggleEffect(fx, e) {
    const cur = list(fx);
    if (!ALL_FX.includes(e)) return cur.join('+');
    if (cur.includes(e)) return cur.filter(x => x !== e).join('+');
    const fam = ALIKE.find(f => f.includes(e)) || [e];
    return capGroups(cur.filter(x => !fam.includes(x)).concat(e), groupOf(e)).join('+');
  }

  // ---------- ingredients ----------
  // the pieces are English (the AI reads English best); the page shows their names translated
  const INGREDIENTS = [
    { id: 'mist', icon: '🌫️', piece: 'in soft drifting mist' },
    { id: 'gold', icon: '✨', piece: 'gilded with warm golden light' },
    { id: 'water', icon: '🌊', piece: 'underwater with floating light rays' },
    { id: 'crystal', icon: '💎', piece: 'made of glowing crystal' },
    { id: 'neon', icon: '🌈', piece: 'neon glow' },
  ];
  const SEP = ', ';
  // the prompt as motif and ingredients: {motif, on: [ids]} – a piece counts wherever it stands, as its own part
  function splitPrompt(prompt) {
    const parts = String(prompt || '').split(',').map(p => p.trim()).filter(Boolean), on = [], rest = [];
    for (const p of parts) {
      const ing = INGREDIENTS.find(i => i.piece === p.toLowerCase());
      if (ing) { if (!on.includes(ing.id)) on.push(ing.id); } else rest.push(p);
    }
    return { motif: rest.join(SEP), on };
  }
  // motif + ingredients → the prompt (the ingredients in their list's order, at the end)
  function joinPrompt(motif, on) {
    const pieces = INGREDIENTS.filter(i => (on || []).includes(i.id)).map(i => i.piece);
    return [String(motif || '').trim().replace(/[,\s]+$/, ''), ...pieces].filter(Boolean).join(SEP);
  }
  function toggleIngredient(prompt, id) {
    const { motif, on } = splitPrompt(prompt);
    if (!INGREDIENTS.some(i => i.id === id)) return joinPrompt(motif, on);
    return joinPrompt(motif, on.includes(id) ? on.filter(x => x !== id) : on.concat(id));
  }

  // ---------- players: who moves a slider ----------
  const PLAYERS = ['hand', 'music', 'body', 'auto'];
  const HAND = new Set(['remote', 'stage', 'midi', 'wear', 'receiver', 'look', 'glide', 'reset']);
  const SHOW_SECS = 1.5;    // how long a change by the hand or the autopilot stays lit
  // Who made a change Dream tells ({set, by}): a hand (a panel, Dream Control, a MIDI controller, a look or a reset
  // it started), the autopilot (no `by` while the autopilot is on), or something else (a playlist's scene, the drift
  // of the worlds) – then nobody is lit.
  function changedBy(by, autoOn) {
    if (by && HAND.has(by)) return 'hand';
    if (!by && autoOn) return 'auto';
    return null;
  }
  // How much each player moves the slider now, 0 … 1: marks = {player: time of its last change of this slider (s)},
  // live = {music, body} – the stage's parts of this slider as a share of its track (may be negative), players =
  // {music, body, auto}: switched on or not. A player that is switched off is never lit.
  function playing({ marks = {}, live = {}, players = {}, now = 0 }) {
    const lit = t => (t == null ? 0 : clamp(1 - (now - t) / SHOW_SECS));
    return {
      hand: lit(marks.hand),
      auto: players.auto ? lit(marks.auto) : 0,
      music: players.music ? clamp(Math.abs(live.music || 0) * 4) : 0,
      body: players.body ? clamp(Math.abs(live.body || 0) * 4) : 0,
    };
  }
  // The bar of the live parts on a slider: from the hand's value, as shares of the track
  function bars(base, live = {}, players = {}) {
    let at = clamp(base);
    const out = [];
    for (const p of ['music', 'body']) {
      const d = players[p] ? +live[p] || 0 : 0;
      if (Math.abs(d) < 0.004) continue;
      const to = clamp(at + d);
      out.push({ player: p, from: Math.min(at, to), to: Math.max(at, to) });
      at = to;
    }
    return out;
  }

  // ---------- looks ----------
  // Has the stand moved away from the look played last? Only the values the look sets count.
  function lookChanged(values, state) {
    if (!values || !state) return false;
    return Object.entries(values).some(([k, v]) => (typeof v === 'number' ? Math.abs((+state[k] || 0) - v) > 1e-3 : state[k] !== v));
  }
  // A name for an own look: the motif's first words
  function lookName(prompt, fallback = 'Look') {
    const words = splitPrompt(prompt).motif.split(/\s+/).filter(Boolean).slice(0, 3).join(' ');
    return (words || fallback).slice(0, 24);
  }
  // A long press: down → up within LONG_MS is a tap, at LONG_MS it is a press (the page keeps the look)
  const LONG_MS = 650;

  const api = { MAIN, sliderActive, share, value, GROUPS, MAX_GROUPS, ALL_FX, groupOf, groupsOn, toggleGroup, toggleEffect,
    INGREDIENTS, splitPrompt, joinPrompt, toggleIngredient, PLAYERS, changedBy, playing, bars, SHOW_SECS, lookChanged,
    lookName, LONG_MS };
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.DreamConsole = api;
})(typeof window !== 'undefined' ? window : globalThis);
