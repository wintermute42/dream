// #343: the card "Transform the motif" of the panel (the settings act on every input): one button that puts the camera on the stage as it is, changed only by
// light, rings and material on the person (the AI rests), and the choice of material and contour style as small pictures.
// The settings are the panel's own (index.html: body_amt, body_material, body_lines); here is only what the card does.
//
//   const card = DreamBodyCard.create({ button, line, choices: [{ box, select, names, folder }], state, live, back })
//   card.show()   everything as it is now;   state() → {cam, rests, amt, webgl, dream}   dream (#345): the dream as material – '' not chosen, 'none' no input,
//   'wait' no picture of it yet, 'on'
(function (root) {
  'use strict';
  const T = (t, v) => (root.T ? root.T(t, v) : t);
  // the one line under the button
  function lineOf({ cam, rests, amt, webgl, dream = '' }) {
    if (!webgl) return 'The stage draws without the graphics card here (WebGL 2) – the motif stays as it is.';
    if (!(amt > 0)) return 'Off – the slider transforms what is on the stage, the button brings the camera there.';
    if (dream === 'none') return 'The dream as material needs an input to lie on: camera, picture or video. Until then: the material of the style world.';
    if (dream === 'wait') return 'The AI paints the first dream picture for the material …';
    if (dream) return 'On – the dream grows over the motif; the input itself stays as it is.';
    if (!cam) return 'On – over what the dream shows right now.';
    return rests ? 'On – the person is changed live, the AI rests.' : 'On – over the picture the AI paints from the camera.';
  }
  // what the button does: from here to the live camera, and from there back to what was before (the slider, too)
  function press(now, before) {
    const on = now.cam && now.rests && now.amt > 0;
    if (on) return { set: before || { mode: 'dream', strength: 0.45, body_amt: 0 }, before: null };
    return { set: { mode: 'cam', strength: 0, body_amt: now.amt > 0 ? now.amt : 0.7 },
      before: { mode: now.mode === 'cam' && now.rests ? 'dream' : now.mode, strength: now.strength > 0 || !now.cam ? now.strength : 0.45, body_amt: now.amt } };
  }
  function create({ button, line, choices, state, apply }) {
    let before = null, said = '';
    button.onclick = () => { const p = press(state(), before); before = p.before; apply(p.set); };
    for (const c of choices) {
      for (const [key, name] of c.names) {
        const b = document.createElement('button'), img = document.createElement('img'), cap = document.createElement('span');
        b.type = 'button'; b.dataset.key = key; b.title = T(name);
        img.alt = ''; img.loading = 'lazy'; img.src = `/static/body/${c.folder}-${key || 'world'}.webp`;
        cap.textContent = T(name); b.append(img, cap);
        b.onclick = () => { c.select.value = key; c.select.dispatchEvent(new Event('change')); show(); };
        c.box.append(b);
        const o = document.createElement('option'); o.value = key; o.textContent = T(name); c.select.append(o);
      }
    }
    function show() {
      const s = state(), on = s.cam && s.rests && s.amt > 0, t = T(lineOf(s));
      button.classList.toggle('on', on); button.setAttribute('aria-pressed', on);
      if (t !== said) line.textContent = said = t;
      for (const c of choices) for (const b of c.box.children) {
        const own = b.dataset.key === c.select.value;
        b.classList.toggle('on', own); b.setAttribute('aria-pressed', own);
      }
    }
    return { show };
  }
  const api = { lineOf, press, create };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.DreamBodyCard = api;
})(typeof window !== 'undefined' ? window : globalThis);
