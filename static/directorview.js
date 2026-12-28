/* Dream – the window "Direction" (#371), its rules (pure, tests/js/directorview.test.mjs): what the autopilot's message
   `autostate` (static/index.html, apState) becomes on the page. The controls it leads are shown as a few signs, one
   per thing a VJ would name – never a list of settings. A global `DreamDirectorView`. */
(function (root) {
  'use strict';
  // the signs in their order: id, symbol, name, the settings it stands for
  const SIGNS = [
    ['motif', '✎', 'Motif', ['prompt', 'inspire', 'playlist']],
    ['world', '◐', 'World', ['world', 'world_to', 'world_mix', 'style']],
    ['change', '✺', 'Transformation', ['strength', 'mix', 'drift']],
    ['camera', '⤢', 'Camera', ['zoom', 'rot']],
    ['colour', '◍', 'Colours', ['hue']],
    ['light', '☼', 'Depth light', ['depth_light', 'depth_lines', 'depth_tempo', 'depth_gobo', 'depth_move']],
    ['body', '❖', 'Material', ['body_amt', 'body_look']],
    ['fx', '✦', 'Effects', ['fx_amt']],
    ['input', '▣', 'Input', ['mode']],
  ];
  const SIGN_OF = {};
  for (const [id, , , keys] of SIGNS) for (const k of keys) SIGN_OF[k] = id;

  // the message → one entry per sign: { id, icon, name, state: 'lead' | 'hand' | 'off', left (s, a hand's), touch }
  function signs(st) {
    const s = st && typeof st === 'object' ? st : {};
    const leads = Array.isArray(s.leads) ? s.leads : [], held = s.held && typeof s.held === 'object' ? s.held : {};
    const touch = Array.isArray(s.touch) ? s.touch : [];
    return SIGNS.map(([id, icon, name, keys]) => {
      const left = Math.max(0, ...keys.map(k => +held[k] || 0));
      const lead = s.on && keys.some(k => leads.includes(k));
      return { id, icon, name, keys, state: left > 0 ? 'hand' : lead ? 'lead' : 'off', left, touch: keys.some(k => touch.includes(k)) };
    });
  }
  // the chapters that were: a new title is a new entry (the newest first, at most `max`)
  function story(list, st, max = 6) {
    const out = Array.isArray(list) ? list.slice() : [];
    if (!st || !st.on || !st.title) return out;
    if (out[0] && out[0].title === st.title) { out[0] = { ...out[0], part: st.part, parts: st.parts }; return out; }
    out.unshift({ title: st.title, by: st.by || 'rules', why: st.why || '', part: st.part, parts: st.parts });
    return out.slice(0, max);
  }
  // an explanation's step → the signs it lights
  const lit = keys => [...new Set((Array.isArray(keys) ? keys : []).map(k => SIGN_OF[k]).filter(Boolean))];

  root.DreamDirectorView = { SIGNS, signs, story, lit };
})(typeof window !== 'undefined' ? window : globalThis);
