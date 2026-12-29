// Controls of the panel that have no effect right now are greyed, with the reason beside them. They still move: what is
// set here acts as soon as the reason is gone.
//
//   DreamResting.reasons({ ai, input, edges, pose, depth, style, ref, people })  → { setting: why }, only those without effect
//     ai: 'paints' | 'off' (transformation 0: the input goes straight to the stage) | 'material' (#345: it paints the
//     material, the input goes through);   input: a camera, picture, clip or light trail is on the stage;
//     people (#380, keeppeople.js `resting`): why the persons of the input cannot be kept – 'noinput', 'novision', 'nowebgl' – or null
//   DreamResting.mark(doc, reasons)       greys them; a control in a part that is greyed as a whole is left to that part
(function (root) {
  'use strict';
  const T = (t, v) => (root.T ? root.T(t, v) : t);
  const GUIDES = ['edges', 'edges_scale', 'pose', 'pose_scale', 'depth_shape', 'depth_shape_scale'];
  const BETWEEN = ['morph', 'flow'];                              // between two pictures of the AI
  const PAINTED = ['style', 'style_amt', 'refpick', 'style_ref_amt', 'quality', 'drift_prompt', 'inspword', 'inspadd'];
  const LOOP = ['mix', 'zoom', 'rot', 'hue', 'smooth', 'sharpen'];   // the last picture flowing on: not with an input that goes through
  const WHY = {                                                    // [beside the control, on hovering]
    off: ['AI rests', 'No effect while the AI rests. Raise “Transformation” and it paints again.'],
    material: ['no effect', 'No effect while the AI paints the material: the input goes through unchanged.'],
    switch: ['', 'No effect: what it belongs to is switched off.'],
    noinput: ['no input', 'No effect without a camera, picture or clip: there is nobody to keep.'],
    novision: ['not here', 'Needs Apple’s Vision on this Mac (macOS 12 or later) to find the people in the picture.'],
    nowebgl: ['needs WebGL 2', 'Needs the graphics card’s drawing (WebGL 2); the Canvas 2D drawing shows the dream without it.'],
  };
  function reasons({ ai, input, edges, pose, depth, style, ref, people = null }) {
    const out = {}, put = (keys, why) => keys.forEach(k => { out[k] = why; });
    if (people) put(['keep_people'], people);
    if (!edges) put(['edges_scale'], 'switch');
    if (!pose) put(['pose_scale'], 'switch');
    if (!depth) put(['depth_shape_scale'], 'switch');
    if (!style) put(['style_amt'], 'switch');
    if (!ref) put(['style_ref_amt'], 'switch');
    if (ai === 'paints') return out;
    put([...GUIDES, ...BETWEEN], ai);
    if (!people) put(['keep_people'], ai);                       // #380: the input goes through as it is anyway
    if (input) put(LOOP, ai);
    if (ai === 'off') { put(PAINTED, ai); if (input) put(['drift'], ai); }      // the slider itself wakes the AI: it stays
    else put(['strength', 'quality'], ai);
    return out;
  }
  // a control's own label: the one around it, for it, or before it in its row
  function partsOf(doc, el) {
    if (el.type === 'checkbox') return { box: el.closest('label'), label: null };
    const box = el.closest('.sl') || el;
    let label = doc.querySelector(`label[for="${el.id}"]`);
    for (let e = box.previousElementSibling; !label && e && !e.matches('.sl, input, select, button'); e = e.previousElementSibling) if (e.tagName === 'LABEL' && !e.htmlFor) label = e;
    return { box, label };
  }
  const titles = new WeakMap();
  function set(node, why, beside) {
    if (!node) return;
    const now = why ? T(WHY[why][0]) : '', is = why ? why + now : '';
    if ((node.dataset.rest || '') === is) return;
    if (!node.dataset.rest) titles.set(node, node.title);
    node.classList.toggle('rest', !!why);
    if (why) { node.dataset.rest = is; node.title = T(WHY[why][1]); } else { delete node.dataset.rest; node.title = titles.get(node) || ''; }
    // in place of the value, so that nothing moves; the slider still shows where it stands
    const at = (node.querySelector && node.querySelector('.val')) || node;
    if (why && beside && now) at.dataset.why = now; else if (!node.closest || !node.closest('.modepart.off')) delete at.dataset.why;
  }
  let marked = new Set();
  function mark(doc, why) {
    const next = new Set(Object.keys(why));
    for (const key of new Set([...marked, ...next])) {
      const el = doc.getElementById(key); if (!el) continue;
      const { box, label } = partsOf(doc, el), reason = el.closest('.modepart.off, .lookrow.dim') ? null : why[key];
      set(box, reason, !label && el.type === 'checkbox'); set(label, reason, true);
    }
    marked = next;
  }
  const api = { reasons, mark, WHY };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.DreamResting = api;
})(typeof window !== 'undefined' ? window : globalThis);
