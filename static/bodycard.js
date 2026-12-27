// #343: the card "Transform the motif" of the panel (the settings act on every input): one button that changes what is on the stage live, the input
// (camera, picture, clip) as it is with light, rings and material on it (the AI rests) – it never changes the input –, and the choice of looks as small pictures.
// The settings are the panel's own (index.html: body_amt, body_look); here is only what the card does.
//
//   const card = DreamBodyCard.create({ button, line, box, select, names, state, apply })
//   card.show()   everything as it is now;   state() → {input, rests, strength, amt, webgl, dream}   input: a camera, picture or clip is on the stage;   dream (#345): the dream as material – '' not chosen, 'none' no input,
//   'wait' no picture of it yet, 'on'
(function (root) {
  'use strict';
  const T = (t, v) => (root.T ? root.T(t, v) : t);
  // the looks: key, name (the picture is static/body/<key>.webp, '' = world.webp)
  const LOOKS = [['', 'As the style world'], ['rings', 'Rings of light'], ['deepsea', 'Deep sea'], ['aurora', 'Aurora'], ['gold', 'Gold lotus'],
    ['henna', 'Henna leaves'], ['ink', 'Ink brush'], ['dream', 'Dream, painted'], ['dreamlight', 'Dream as light']];
  // the one line under the button
  function lineOf({ cam, input, rests, amt, webgl, dream = '' }) {
    if (!webgl) return 'The stage draws without the graphics card here (WebGL 2) – the motif stays as it is.';
    if (!(amt > 0)) return 'Off – the button or the slider transforms what is on the stage.';
    if (dream === 'none') return 'The dream as material needs an input to lie on: camera, picture or video. Until then: the material of the style world.';
    if (dream === 'wait') return 'The AI paints the first dream picture for the material …';
    if (dream) return 'On – the dream grows over the motif; the input itself stays as it is.';
    if (input && rests) return 'On – the motif is changed live, the AI rests.';
    return !cam ? 'On – over what the dream shows right now.' : 'On – over the picture the AI paints from the camera.';
  }
  // what the button does: the transformation on and off again. With an input the AI rests meanwhile (its strength comes back
  // afterwards); the dream itself needs the AI and keeps it. The input is the user's choice and never touched here
  const isOn = s => s.amt > 0 && (s.rests || !s.input);
  function press(now, before) {
    if (isOn(now)) return { set: { body_amt: 0, ...(before && before.strength > 0 ? { strength: before.strength } : {}) }, before: { strength: 0, amt: now.amt } };
    return { set: { body_amt: now.amt || (before && before.amt) || 0.7, ...(now.input ? { strength: 0 } : {}) }, before: { strength: now.input ? now.strength : 0, amt: 0 } };
  }
  function create({ button, line, box, select, names, state, apply }) {
    let before = null, said = '';
    button.onclick = () => { const p = press(state(), before); before = p.before; apply(p.set); };
    for (const [key, name] of names) {
      const b = document.createElement('button'), img = document.createElement('img'), cap = document.createElement('span');
      b.type = 'button'; b.dataset.key = key; b.title = T(name);
      img.alt = ''; img.loading = 'lazy'; img.src = `/static/body/${key || 'world'}.webp`;
      cap.textContent = T(name); b.append(img, cap);
      b.onclick = () => { select.value = key; select.dispatchEvent(new Event('change')); show(); };
      box.append(b);
      const o = document.createElement('option'); o.value = key; o.textContent = T(name); select.append(o);
    }
    function show() {
      const s = state(), on = isOn(s), t = T(lineOf(s));
      button.classList.toggle('on', on); button.setAttribute('aria-pressed', on);
      if (t !== said) line.textContent = said = t;
      for (const b of box.children) {
        const own = b.dataset.key === select.value;
        b.classList.toggle('on', own); b.setAttribute('aria-pressed', own);
      }
    }
    return { show };
  }
  const api = { LOOKS, lineOf, press, create };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.DreamBodyCard = api;
})(typeof window !== 'undefined' ? window : globalThis);
