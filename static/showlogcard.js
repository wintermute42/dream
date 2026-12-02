/* Dream – the show log and the review after the gig (#299), in the panel: the switch (a setting, `showlog`), what
   tonight's log holds, the nights kept, "✨ Review" (Claude writes one page of a night), open it, delete a night.
   Dream (showlog.py) keeps the log and the stills in the state folder of this Mac.

     const card = ShowlogCard.mount({ el: id => element, send: msg => …, open: url => … });
     card.show(showlog);       // {"showlog": …} of Dream

   `say` and `label` are pure (tests/js/showlogcard.test.mjs). A global `ShowlogCard`. */
(function (root) {
  'use strict';
  const T = (text, vars) => (root.I18N ? root.I18N.t(text, vars) : vars ? text.replace(/\{(\w+)\}/g, (m, k) => (k in vars ? vars[k] : m)) : text);
  const pick = (table, key, otherwise = '') => { const f = table.get(key); return typeof f === 'function' ? f() : otherwise; };
  const WHY = new Map([
    ['off', () => T('Claude is switched off – no review.')], ['noauth', () => T('Claude is not signed in – no review.')],
    ['offline', () => T('Claude cannot be reached – try the review later.')], ['budget', () => T('The Claude budget is spent – no review.')],
    ['busy', () => T('Claude is busy – try the review later.')]]);

  const day = n => `${n.slice(6, 8)}.${n.slice(4, 6)}.${n.slice(0, 4)}`;
  const span = mins => (mins >= 60 ? T('{h} h {m} min', { h: Math.floor(mins / 60), m: mins % 60 }) : T('{m} min', { m: mins }));

  // one night in the list: its date, how long it was logged, the stills, whether it has a review
  function label(n) {
    return day(n.night) + ' · ' + span(n.notes || 0) + ' · ' + T('{n} stills', { n: n.stills || 0 }) + (n.review ? ' · ✓ ' + T('review') : '');
  }

  // the status line
  function say(s, on) {
    const x = s || {}, list = x.nights || [];
    if (x.st === 'writing') return T('Claude writes the review of {d} … (up to two minutes)', { d: day(x.night || '00000000') });
    const why = x.error ? pick(WHY, x.error, T('The review did not work – please try again.')) + ' ' : '';
    if (!on) return why + T('Off – Dream keeps no log of the show.');
    const tonight = list.find(n => n.night === x.tonight);
    return why + (tonight ? T('Tonight: {t} logged, {n} stills.', { t: span(tonight.notes), n: tonight.stills }) : T('Logging – nothing yet tonight.'));
  }

  function mount({ el, send, open }) {
    let now = {};
    const sel = el('shownight');
    function update() {
      const on = !!(el('showlog') && el('showlog').checked);
      if (el('showlogstat')) el('showlogstat').textContent = say(now, on);
      const n = (now.nights || []).find(x => x.night === (sel && sel.value));
      if (el('showreview')) el('showreview').disabled = !n || now.st === 'writing';
      if (el('showopen')) el('showopen').disabled = !n || !n.review;
      if (el('showdelete')) el('showdelete').disabled = !n;
    }
    function show(s) {
      now = s || {};
      if (sel) {
        const keep = sel.value;
        sel.replaceChildren();
        for (const n of now.nights || []) { const o = document.createElement('option'); o.value = n.night; o.textContent = label(n); sel.append(o); }
        if ([...sel.options].some(o => o.value === keep)) sel.value = keep;
      }
      update();
    }
    if (sel) sel.addEventListener('change', update);
    if (el('showlog')) el('showlog').addEventListener('change', update);
    if (el('showreview')) el('showreview').onclick = () => { if (sel.value) { send({ showlog_review: sel.value }); show({ ...now, st: 'writing', night: sel.value, error: '' }); } };
    if (el('showopen')) el('showopen').onclick = () => { if (sel.value) open('/showlog/' + sel.value); };
    if (el('showdelete')) el('showdelete').onclick = () => {
      if (sel.value && root.confirm(T('Delete the log, the stills and the review of {d}?', { d: day(sel.value) }))) send({ showlog_delete: sel.value });
    };
    return { show, update };
  }

  const api = { say, label, mount };
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.ShowlogCard = api;
})(typeof window !== 'undefined' ? window : globalThis);
