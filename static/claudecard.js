/* Dream – the card "Claude" of the panel and of Dream Control (#294): whether Dream may ask Claude, a lamp and one
   sentence for what Claude does right now (or why it cannot), and what it cost this month and today against the
   budgets. The markup is the page's (translated like everything else there); this file gives it its behaviour. Dream
   (claude.py) keeps the sign-in, the ledger and the budget – the page never sees a key.

     const card = ClaudeCard.mount({ el: id => element, send: msg => … });
     card.show(status);        // {"claude": …} of Dream
     card.update();            // after the switch or a budget slider moved

   `say`, `lamp` and `money` are pure (tests/js/claudecard.test.mjs). A global `ClaudeCard`. */
(function (root) {
  'use strict';
  const T = (text, vars) => (root.I18N ? root.I18N.t(text, vars) : vars ? text.replace(/\{(\w+)\}/g, (m, k) => (k in vars ? vars[k] : m)) : text);
  // tables of words are Maps, read through `pick`: a word that came over the connection never reaches an object's own properties
  const pick = (table, key, otherwise = '') => { const f = table.get(key); return typeof f === 'function' ? f() : otherwise; };

  const WHAT = new Map([
    ['check', () => T('the sign-in check')], ['covj', () => T('the co-VJ')], ['words', () => T('speaking instead of sliders')],
    ['plan', () => T('planning the night')], ['act', () => T('the act on stage')], ['world', () => T('a new style world')],
    ['review', () => T('the look back')]]);
  const SAY = new Map([
    ['off', () => T('Off – Dream asks no one; voice and playlists use the local model.')],
    ['unknown', () => T('Not asked yet. “Check the sign-in” tries it without cost.')],
    ['nolib', () => T('The Claude SDK is missing on this Mac – run “uv sync” in the Dream folder, then start Dream again.')],
    ['noauth', () => T('Not signed in – run “ant auth login” in the Terminal (or put DREAM_ANTHROPIC_API_KEY into dream.env), then check again.')],
    ['offline', () => T('Claude cannot be reached (no network?) – Dream carries on without it.')],
    ['busy', () => T('Claude is busy right now – Dream carries on without it and tries again later.')],
    ['budget', () => T('The budget is spent – Dream carries on without Claude. Raise the budget to go on.')],
    ['refused', () => T('Claude declined the last request – Dream carries on without it.')],
    ['error', () => T('The last request went wrong – Dream carries on without it.')]]);

  const usd = v => (v >= 10 ? v.toFixed(0) : v.toFixed(2)) + ' $';

  // the sentence under the switch: what Claude does, or why it cannot
  function say(c) {
    const s = c || {};
    if (s.st === 'ready') {
      const what = pick(WHAT, s.what, '');
      if (s.what === 'check') return T('Signed in – ready.');
      return what ? T('Ready · last: {what}', { what }) : T('Ready.');
    }
    return pick(SAY, s.st, '');
  }
  // the lamp beside the switch: on (green), waits (yellow), cannot (red), off (grey)
  function lamp(c) {
    const st = (c || {}).st;
    if (st === 'ready') return 'on';
    if (st === 'busy' || st === 'unknown' || st === 'refused') return 'wait';
    if (st === 'off') return 'off';
    return 'bad';
  }
  // what it cost against the budgets: the bars' fill (0..1) and the words beside them
  function money(c) {
    const s = c || {}, m = +s.month || 0, d = +s.day || 0, mc = +s.month_cap || 0, dc = +s.day_cap || 0;
    return {
      month: mc > 0 ? Math.min(1, m / mc) : 1, day: dc > 0 ? Math.min(1, d / dc) : 1,
      text: T('This month {m} of {mc} · today {d} of {dc}', { m: usd(m), mc: usd(mc), d: usd(d), dc: usd(dc) }),
    };
  }

  function mount({ el, send }) {
    let now = {};
    function update() {
      const on = el('claude').checked, st = on ? now : { ...now, st: 'off' };
      const row = el('claudecard');
      if (row) row.classList.toggle('off', !on);
      const lampEl = el('claudelamp');
      if (lampEl) lampEl.dataset.st = lamp(st);
      const stat = el('claudestat'), words = say(st);
      if (stat && stat.textContent !== words) stat.textContent = words;
      const mo = money({ ...now, month_cap: +(el('claude_month') || {}).value || now.month_cap, day_cap: +(el('claude_day') || {}).value || now.day_cap });
      for (const [id, v] of [['claudemonthbar', mo.month], ['claudedaybar', mo.day]]) { const b = el(id); if (b) b.value = v; }
      const mt = el('claudemoney');
      if (mt && mt.textContent !== mo.text) mt.textContent = mo.text;
      for (const k of ['claude_month', 'claude_day']) { const v = el('v-' + k), s = el(k); if (v && s) v.textContent = usd(+s.value); }
    }
    const check = el('claudecheck');
    if (check) check.onclick = () => { now = { ...now, st: 'unknown' }; send({ claude_check: true }); update(); };
    for (const id of ['claude', 'claude_month', 'claude_day']) { const e = el(id); if (e) e.addEventListener('input', update); }
    return { show(c) { now = c || {}; update(); }, update };
  }

  const api = { say, lamp, money, mount };
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.ClaudeCard = api;
})(typeof window !== 'undefined' ? window : globalThis);
