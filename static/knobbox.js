/* Dream – the knob box in the panel (#336): an M5Stack Unit 8Encoder on the USB receiver. One line whether it is plugged
   in, then a tile per knob and one for the switch – what it moves (the name of the MIDI target), the value as a bar in
   the colour its LED glows in, and ✕ to unassign it. Learning goes as for MIDI: choose the target in the card's list,
   "Learn", then turn the knob (or flip the switch). Dream (knobs.py, receiver.py) does the rest.

     const box = KnobBox.mount({ line, tiles, names, valueOf, send: msg => … });
     box.show(midi.box);       // {"midi": {"box": …}} of Dream
     box.tick();               // the bars follow the values (the panel calls it now and then)

   `tiles` and `stateText` are pure (tests/js/knobbox.test.mjs). A global `KnobBox`. */
(function (root) {
  'use strict';
  const T = (text, vars) => (root.I18N ? root.I18N.t(text, vars) : vars ? text.replace(/\{(\w+)\}/g, (m, k) => (k in vars ? vars[k] : m)) : text);
  const KNOBS = 8;

  // the line above the tiles
  function stateText(box) {
    if (!box || !box.there) return T('Knob box: not connected – plug it into the receiver’s Grove port');
    return T('Knob box: connected') + (box.switch ? ' · ' + T('switch on') : '');
  }

  // what the tiles show: [{key, label, what, colour, target, off}] – knobs 1 … 8, then the switch
  function tiles(box, names) {
    const map = (box && box.map) || {};
    const out = [];
    for (let n = 1; n <= KNOBS + 1; n++) {
      const key = n <= KNOBS ? 'box:k' + n : 'box:sw';
      const e = map[key];
      const name = e && (e.target || e.action);
      out.push({
        key, label: n <= KNOBS ? String(n) : T('Switch'),
        what: name ? (names[name] || name) : T('nothing'),
        colour: (e && e.colour) || '', target: (e && e.target) || '', off: !name,
      });
    }
    return out;
  }

  function mount({ line, tiles: box, names, valueOf, send }) {
    let now = null;
    const show = b => {
      now = b || null;
      line.textContent = stateText(now);
      box.classList.toggle('gone', !(now && now.there));
      box.textContent = '';
      for (const t of tiles(now, names)) {
        const el = document.createElement('div');
        el.className = 'knob' + (t.off ? ' off' : '');
        el.title = t.off ? T('Unassigned – choose a target above, “Learn”, then turn this knob') : t.what;
        const num = document.createElement('b'); num.textContent = t.label;
        const what = document.createElement('span'); what.textContent = t.what;
        const bar = document.createElement('i'); bar.dataset.target = t.target;
        if (t.colour) bar.style.background = t.colour;
        el.append(num, what, bar);
        if (!t.off) {
          const x = document.createElement('button'); x.className = 'btn'; x.textContent = '✕';
          x.title = T('Unassign this knob'); x.onclick = () => send({ midi_forget: t.key });
          el.append(x);
        }
        box.append(el);
      }
      tick();
    };
    const tick = () => {
      for (const bar of box.querySelectorAll('i[data-target]')) {
        const v = bar.dataset.target ? valueOf(bar.dataset.target) : null;
        bar.style.width = (v == null ? 0 : Math.round(Math.max(0, Math.min(1, v)) * 100)) + '%';
      }
    };
    return { show, tick };
  }

  const api = { mount, tiles, stateText };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.KnobBox = api;
})(typeof window !== 'undefined' ? window : globalThis);
