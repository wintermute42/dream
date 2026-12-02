/* Dream – the star projectors in the panel's Output card (#271): the projectors of the device file (Smart Life / Tuya,
   written once by the setup, README "Star projectors"), each with its switch "dreams along" and how it answers, "Find"
   (Dream listens for their addresses in the Wi-Fi), and the status line that says what to do next. The markup is the
   page's (translated like everything else there); this file gives it its behaviour. Dream (stars.py) does the rest –
   the page never talks to a projector and never learns a key.

     const card = StarCard.mount({ el: id => element, send: msg => … });
     card.show(status);        // {"stars": …} of Dream
     card.choose(sel);         // the setting stars_sel ("<id>+<id>")

   `say`, `rows` and `heardText` are pure (tests/js/starcard.test.mjs). A global `StarCard`. */
(function (root) {
  'use strict';
  const T = (text, vars) => (root.I18N ? root.I18N.t(text, vars) : vars ? text.replace(/\{(\w+)\}/g, (m, k) => (k in vars ? vars[k] : m)) : text);
  // the choice of a list ("a+b", in order, nothing twice): the Hue card's, one helper for both
  const { toggled } = root.HueCard || require('./huecard.js');
  // tables of words are Maps, read through `pick`: a word that came over the connection never reaches an object's own properties
  const pick = (table, key, otherwise = '') => { const f = table.get(key); return typeof f === 'function' ? f() : otherwise; };
  const NOTES = new Map([
    ['noip', () => T('no address – 🔍 Find')],
    ['public', () => T('not in the home network')],
    ['nodps', () => T('model unknown – README: DP mapping')],
    ['down', () => T('does not answer – Dream tries again')],
    ['joining', () => T('connecting …')],
    ['live', () => T('✨ dreams along')]]);

  const chosen = sel => new Set(String(sel || '').split('+').filter(Boolean));

  // the status line: what Dream does with the projectors right now, and what the owner does next. on: the switch.
  function say(st, on, sel) {
    const s = st || {}, known = (s.devices || []).filter(d => d && chosen(sel).has(d.id));
    switch (s.st) {
      case 'nokeys': return T('No star projectors known yet – run the setup once: uv run python tuya.py (README: Star projectors).');
      case 'wait': return T('Waiting for the picture of the stage …');
      case 'trouble': return T('None of the chosen projectors answers – see the list.');
      case 'live': return s.n === 1 ? T('Live: one projector dreams along') : T('Live: {n} projectors dream along', { n: s.n });
      case 'ready':
        if (!known.length) return T('Tick the projectors that dream along.');
        return on ? T('Connecting to the projectors …') : T('Switch on to let the projectors dream along.');
      default: return '';
    }
  }
  // what the last "Find" heard
  function heardText(st) {
    const s = st || {}, all = (s.devices || []).length;
    if (s.finding) return T('Listening for the projectors in the Wi-Fi (about 7 s) …');
    if (typeof s.heard !== 'number') return '';
    return s.heard ? T('Heard {n} of {all} projectors – their addresses are kept.', { n: s.heard, all })
      : T('No projector answered – are they on and in the same Wi-Fi (2.4 GHz)? README: Star projectors.');
  }
  // the list's rows: [{id, name, note, checked}]
  function rows(st, sel) {
    const c = chosen(sel);
    return ((st && st.devices) || []).filter(d => d && typeof d.id === 'string').map(d => ({
      id: d.id, name: String(d.name || d.id), checked: c.has(d.id),
      note: pick(NOTES, d.state, String(d.ip || '')) }));
  }

  function mount({ el, send }) {
    let st = { st: 'off' }, sel = '';
    const list = el('starlist'), stat = el('starstat'), findBtn = el('starfind'), found = el('starfound');
    function drawList() {
      const rs = rows(st, sel), key = rs.map(r => `${r.id}|${r.name}`).join('\n');
      list.hidden = !rs.length;
      if (list.dataset.drawn !== key) {        // rebuilt only when the projectors changed: focus and hover stay
        list.dataset.drawn = key;
        list.replaceChildren(...rs.map(r => {
          const row = document.createElement('label'), box = document.createElement('input'), name = document.createElement('span');
          const small = document.createElement('small');
          row.className = 'starlamp'; box.type = 'checkbox'; box.dataset.id = r.id;
          box.setAttribute('aria-label', T('{name} dreams along', { name: r.name }));
          small.id = `starnote-${r.id}`; box.setAttribute('aria-describedby', small.id);   // how it answers, read out too
          name.textContent = `🌌 ${r.name}`; name.title = r.name; small.className = 'muted';
          row.append(box, name, small);
          box.onchange = () => { sel = toggled(sel, r.id, box.checked); send({ set: { stars_sel: sel } }); update(); };
          return row;
        }));
      }
      for (const r of rs) {
        const row = list.querySelector(`input[data-id="${CSS.escape(r.id)}"]`);
        if (!row) continue;
        row.checked = r.checked;
        const small = row.parentElement.querySelector('small');
        if (small.textContent !== r.note) small.textContent = r.note;
      }
    }
    function update() {
      const on = el('stars').checked;
      el('starrow').classList.toggle('off', !on);
      el('v-stars_amt').textContent = Math.round(+el('stars_amt').value * 100) + ' %';
      findBtn.disabled = !!st.finding || st.st === 'nokeys';
      findBtn.textContent = st.finding ? T('🔍 Listening …') : T('🔍 Find');
      drawList();
      const text = say(st, on, sel), h = heardText(st);
      if (stat.textContent !== text) stat.textContent = text;
      if (found.textContent !== h) found.textContent = h;
    }
    findBtn.onclick = () => { send({ stars_find: true }); findBtn.disabled = true; };
    el('stars').addEventListener('change', update);
    el('stars_amt').addEventListener('input', update);
    return {
      show(s) { if (s && typeof s === 'object') st = s; update(); },
      choose(v) { sel = String(v || ''); update(); },
      update,
    };
  }

  const api = { mount, say, rows, heardText };
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.StarCard = api;
})(typeof window !== 'undefined' ? window : globalThis);
