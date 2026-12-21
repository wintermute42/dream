/* Dream – the card "Claude" of the panel and of Dream Control (#294, #307): whether Dream may ask Claude, a lamp and one
   sentence for what Claude does right now (or why it cannot), and what it cost this month and today against the
   budgets. #207: the switch "Words only on this Mac" and one line for which way wrote the last words (spoken prompt,
   AI playlist, calm/wild): Claude, the local model (Ollama) or none – with a lamp. The markup is the page's (translated like everything else there); this file gives it its behaviour. Dream
   (claude.py) keeps the sign-in, the ledger and the budget – the page never sees a key.

     const card = ClaudeCard.mount({ el: id => element, send: msg => … });
     card.show(status);        // {"claude": …} of Dream
     card.update();            // after the switch or a budget slider moved
     card.words(route);        // {"words": …} of Dream (#207)

   `say`, `lamp`, `money` and `way` are pure (tests/js/claudecard.test.mjs). A global `ClaudeCard`. */
(function (root) {
  'use strict';
  const T = (text, vars) => (root.I18N ? root.I18N.t(text, vars) : vars ? text.replace(/\{(\w+)\}/g, (m, k) => (k in vars ? vars[k] : m)) : text);
  // tables of words are Maps, read through `pick`: a word that came over the connection never reaches an object's own properties
  const pick = (table, key, otherwise = '') => { const f = table.get(key); return typeof f === 'function' ? f() : otherwise; };

  const WHAT = new Map([['check', () => T('the sign-in check')], ['wish', () => T('the Claude field')], ['question', () => T('the Claude field')],
    ['voice', () => T('spoken prompt')], ['playlist', () => T('AI playlist')], ['energy', () => T('calm and wild')],
    ['director', () => T('the director')]]);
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

  // #207: which way wrote the words – the request, why not Claude, how Ollama is
  const FOR = new Map([['voice', () => T('spoken prompt')], ['playlist', () => T('AI playlist')], ['energy', () => T('calm and wild')],
    ['director', () => T('the director')]]);   // #368
  const OLLAMA = new Map([
    ['starting', () => T('Language model starting …')],
    ['noinstall', () => T('Ollama is not installed (brew install ollama).')],
    ['down', () => T('Ollama does not answer.')]]);
  function way(w) {
    const s = w || {}, model = String(s.model || 'llama3.2:3b');
    const what = pick(FOR, s.what, '');
    const tail = what ? ' · ' + what : '';
    const problem = s.ollama === 'nomodel' ? T('The local model is missing: ollama pull {m}', { m: model }) : pick(OLLAMA, s.ollama, '');
    if (s.ollama === 'starting') return { lamp: 'wait', text: problem };
    if (s.way === 'claude') return { lamp: 'on', text: T('Words by: Claude') + tail };
    if (s.way === 'local') return { lamp: 'on', text: T('Words by: the local model (Ollama)') + tail };
    if (s.way === 'none') return { lamp: 'bad', text: T('Words by: none – kept as said') + tail + (problem ? ' · ' + problem : '') };
    if (s.local) return { lamp: 'off', text: T('Words by: the local model (Ollama)') + ' · ' + T('nothing asked yet') };
    return { lamp: 'off', text: T('Words by: Claude, else the local model') + ' · ' + T('nothing asked yet') };
  }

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
    let route = {};
    function words(r) {
      if (r) route = { ...route, ...r };
      const local = el('words_local');
      const w = way({ ...route, local: local ? local.checked : route.local });
      const lampEl = el('wordslamp');
      if (lampEl) lampEl.dataset.st = w.lamp;
      const line = el('wordsway');
      if (line && line.textContent !== w.text) line.textContent = w.text;
    }
    const localEl = el('words_local');
    if (localEl) localEl.addEventListener('input', () => words());
    return { show(c) { now = c || {}; update(); }, update, words };
  }

  const api = { say, lamp, money, way, mount };
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.ClaudeCard = api;
})(typeof window !== 'undefined' ? window : globalThis);
