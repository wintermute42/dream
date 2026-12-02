/* Dream – the co-VJ (#297) in the panel and in Dream Control: a lamp beside the switch and one line of what it did
   last or why it waits (covj.py). The switch and the pace are settings (`covj`, `covj_every`) the pages bind as usual.

     const card = CovjCard.mount({ el: id => element });
     card.show(covj);          // {"covj": …} of Dream
     card.update();            // after the switch moved

   `say` and `lamp` are pure (tests/js/covjcard.test.mjs). A global `CovjCard`. */
(function (root) {
  'use strict';
  const T = (text, vars) => (root.I18N ? root.I18N.t(text, vars) : vars ? text.replace(/\{(\w+)\}/g, (m, k) => (k in vars ? vars[k] : m)) : text);
  const pick = (table, key, otherwise = '') => { const f = table.get(key); return typeof f === 'function' ? f() : otherwise; };
  const WAITS = new Map([
    ['hand', () => T('Waits – your hand was on a slider just now.')],
    ['clutch', () => T('Waits – the clutch is engaged, the dance steers.')],
    ['auto', () => T('Waits – the autopilot steers.')],
    ['night', () => T('Waits – the night’s plan shades the act.')],
    ['still', () => T('Waits – the dream is paused.')]]);
  const PAUSED = new Map([
    ['off', () => T('Paused – Claude is switched off.')], ['noauth', () => T('Paused – Claude is not signed in.')],
    ['offline', () => T('Paused – Claude cannot be reached; tries again in 2 minutes.')],
    ['budget', () => T('Paused – the Claude budget is spent.')], ['busy', () => T('Paused – Claude is busy; tries again in 2 minutes.')]]);

  function say(c) {
    const s = c || {};
    if (s.st === 'off' || !s.st) return T('Off – switch it on, and Claude looks at the picture and steers along.');
    if (s.st === 'waits') return pick(WAITS, s.why, T('Waits.'));
    if (s.st === 'paused') return pick(PAUSED, s.error, T('Paused – Claude did not answer; tries again in 2 minutes.'));
    const eye = s.picture ? '👁 ' : '♪ ';
    if (s.st === 'asking') return eye + T('Looks …');
    if (s.said) return eye + T('{said} · energy {e}', { said: s.said, e: s.energy == null ? '–' : Math.round(s.energy * 100) + ' %' });
    return eye + T('Steers along.');
  }

  // the lamp: on (steers) · wait (waits, looks) · bad (paused) · off
  function lamp(c) {
    const st = (c || {}).st;
    return st === 'on' ? 'on' : st === 'asking' || st === 'waits' ? 'wait' : st === 'paused' ? 'bad' : 'off';
  }

  function mount({ el }) {
    let now = {};
    function update() {
      const on = el('covj') && el('covj').checked;
      const s = on ? now : { ...now, st: 'off' };
      if (el('covjstat')) el('covjstat').textContent = say(s);
      if (el('covjlamp')) el('covjlamp').dataset.st = lamp(s);
      if (el('covjcard')) el('covjcard').classList.toggle('off', !on);
    }
    if (el('covj')) el('covj').addEventListener('change', update);
    return { show(c) { now = c || {}; update(); }, update };
  }

  const api = { say, lamp, mount };
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.CovjCard = api;
})(typeof window !== 'undefined' ? window : globalThis);
