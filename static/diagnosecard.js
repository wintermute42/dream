/* Dream – "Why is it stuttering?" (#305), in the panel and in Dream Control: one button; Claude (or, without it,
   rules) reads Dream's own numbers (diagnose.py) and the line says what is wrong and what to do, the lamp how bad.

     const card = DiagnoseCard.mount({ el: id => element, send: msg => … });
     card.show(diagnose);      // {"diagnose": …} of Dream

   `say` and `lamp` are pure (tests/js/diagnosecard.test.mjs). A global `DiagnoseCard`. */
(function (root) {
  'use strict';
  const T = (text, vars) => (root.I18N ? root.I18N.t(text, vars) : vars ? text.replace(/\{(\w+)\}/g, (m, k) => (k in vars ? vars[k] : m)) : text);

  function say(d) {
    const s = d || {};
    if (s.st === 'asking') return T('Claude looks at the numbers …');
    if (!s.what) return '';
    const tail = s.by === 'rules' ? ' ' + T('(by rules – Claude was not asked or did not answer)') : '';
    return s.what + ' → ' + s.do + tail;
  }

  // the lamp: ok green, tight yellow, bad red, nothing yet grey
  const lamp = d => ({ ok: 'on', tight: 'wait', bad: 'bad' }[(d || {}).level] || 'off');

  function mount({ el, send }) {
    let now = {};
    function show(d) {
      now = d || {};
      if (el('diagsay')) el('diagsay').textContent = say(now);
      if (el('diaglamp')) el('diaglamp').dataset.st = now.st === 'asking' ? 'wait' : lamp(now);
      if (el('diagnose')) el('diagnose').disabled = now.st === 'asking';
    }
    if (el('diagnose')) el('diagnose').onclick = () => { send({ diagnose: true }); show({ ...now, st: 'asking' }); };
    return { show };
  }

  const api = { say, lamp, mount };
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.DiagnoseCard = api;
})(typeof window !== 'undefined' ? window : globalThis);
