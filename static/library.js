/* Dream – the clip library (#316): a small area of its own, the same in the panel and in Dream Control, drawn whole by
   this file into the element the page gives it.

     const lib = DreamLibrary.mount(box, { btn: 'btn', finder: true, say: text => … });
     lib.changed();          // {"library": …}: the clips changed – fetched anew

   Only the library: tiles with their picture, a filter by method; a tap plays the clip into the dream as input "Video";
   Finder, delete. Clips are never made here: the subconscious makes them in the background (#326, `dream-subconscious`),
   Dream (library.py) keeps the files. `filter`, `styleName`, `journeyWay` are pure (tests/js/library.test.mjs).
   A global `DreamLibrary`. */
(function (root) {
  'use strict';
  const T = (text, vars) => (root.I18N ? root.I18N.t(text, vars) : vars ? text.replace(/\{(\w+)\}/g, (m, k) => (k in vars ? vars[k] : m)) : text);
  // tables of words are Maps, read through `pick`: a word that came over the connection never reaches an object's own properties
  const pick = (table, key, otherwise = '') => { const f = table.get(key); return typeof f === 'function' ? f() : otherwise; };

  // clips of earlier versions (#316–#318) keep their sign; new ones are the subconscious's scenes
  const METHODS = [
    { key: 'scene', icon: '🌙', name: () => T('Dream scene') },
    { key: 'motion', icon: '🎬', name: () => T('Real motion') },
    { key: 'camera', icon: '🎥', name: () => T('Camera ride') },
    { key: 'journey', icon: '🌀', name: () => T('Dream journey') }];
  const STYLE_MODELS = new Map([['watercolour', () => T('Watercolour')], ['crayon', () => T('Crayon')], ['pixel', () => T('Pixel art')],
    ['papercut', () => T('Paper cut')], ['sticker', () => T('Sticker')], ['illustration', () => T('Illustration')]]);
  const ERRORS = new Map([['gone', () => T('No longer there.')]]);

  const styleName = key => (!key ? T('As the dream') : pick(STYLE_MODELS, key, String(key)));
  const methodOf = key => METHODS.find(m => m.key === key) || { key, icon: '✨', name: () => String(key || '') };
  // the motif, or a journey's way through its motifs
  const journeyWay = c => (Array.isArray(c.stations) && c.stations.length > 1 ? c.stations.join(' → ') : String(c.prompt || ''));
  // the clips the filters let through (style "" = every style, "-" = as the dream; method "" = every method)
  function filter(clips, style, method) {
    return (clips || []).filter(c => (!style || (style === '-' ? !c.style : c.style === style)) && (!method || c.method === method));
  }

  function mount(box, opts = {}) {
    const btn = opts.btn || '', say = opts.say || (() => {});
    const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
    const button = (text, tip, onclick, extra = '') => {
      const b = el('button', [btn, extra].filter(Boolean).join(' '), text); b.type = 'button';
      if (tip) { b.title = tip; b.setAttribute('aria-label', tip); }
      if (onclick) b.onclick = onclick;
      return b;
    };
    const post = async (path, body) => {
      try {
        const r = await fetch(path, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body || {}) });
        const j = await r.json().catch(() => ({}));
        if (!r.ok) { note(pick(ERRORS, j.error, T('Did not work.'))); return null; }
        return j;
      } catch (e) { note(T('Dream cannot be reached.')); return null; }
    };
    let clipsNow = [];
    const view = { style: '', method: '' };
    box.classList.add('lib'); box.textContent = '';
    const noteLine = el('div', 'libnote'); noteLine.setAttribute('role', 'status'); noteLine.setAttribute('aria-live', 'polite');

    // ---- the library ----
    const lBox = el('div', 'libclips');
    const lHead = el('div', 'libhead');
    const lTitle = el('span', 'libtitle');
    const fStyle = el('select'); fStyle.setAttribute('aria-label', T('Show the clips of one style'));
    const fMethod = el('select'); fMethod.setAttribute('aria-label', T('Show the clips of one method'));
    fStyle.onchange = () => { view.style = fStyle.value; paintClips(); };
    fMethod.onchange = () => { view.method = fMethod.value; paintClips(); };
    lHead.append(lTitle, fStyle, fMethod);
    const grid = el('div', 'libgrid');
    lBox.append(lHead, grid);
    box.append(lBox, noteLine);

    function note(text) { noteLine.textContent = text; say(text); }

    function fillFilters() {
      const styles = [...new Set(clipsNow.map(c => c.style || ''))];
      const keep = [fStyle.value, fMethod.value];
      fStyle.textContent = ''; fMethod.textContent = '';
      const opt = (sel, v, label) => { const o = el('option', '', label); o.value = v; sel.append(o); };
      opt(fStyle, '', T('all styles'));
      for (const s of styles) opt(fStyle, s || '-', styleName(s));
      opt(fMethod, '', T('all methods'));
      for (const m of METHODS) if (clipsNow.some(c => c.method === m.key)) opt(fMethod, m.key, `${m.icon} ${m.name()}`);
      fStyle.value = [...fStyle.options].some(o => o.value === keep[0]) ? keep[0] : '';
      fMethod.value = [...fMethod.options].some(o => o.value === keep[1]) ? keep[1] : '';
      view.style = fStyle.value; view.method = fMethod.value;
    }

    function paintClips() {
      lTitle.textContent = T('Library ({n})', { n: clipsNow.length });
      grid.textContent = '';
      const shown = filter(clipsNow, view.style, view.method);
      if (!clipsNow.length) grid.append(el('div', 'libempty', T('No clips yet – the subconscious fills the library (dream-subconscious).')));
      for (const c of shown) {
        const it = el('div', 'libtile');
        const play = button('', T('Play into the dream as video: {p}', { p: c.prompt }), () => post(`/library/${encodeURIComponent(c.id)}/use`), 'libplay');
        const im = el('img'); im.src = c.thumb; im.alt = ''; im.loading = 'lazy'; play.append(im);
        const badges = el('div', 'libbadges');
        badges.append(el('span', '', methodOf(c.method).icon));
        if (c.style) badges.append(el('span', '', styleName(c.style)));
        if (c.sharp) { const hd = el('span', 'libhd', 'HD'); hd.title = T('Sharpened to 1080p'); badges.append(hd); }
        const acts = el('div', 'libacts');
        if (opts.finder) acts.append(button('📂', T('Show in the Finder (for Resolume)'), () => post(`/library/${encodeURIComponent(c.id)}/reveal`)));
        acts.append(button('🗑', T('Delete from the library'), () => { if (confirm(T('Delete this clip for good?'))) post(`/library/${encodeURIComponent(c.id)}/delete`); }));
        it.title = `${journeyWay(c)}\n${(c.date || '').replace('T', ' ')} · ${c.model || ''}`;
        it.append(play, badges, acts);
        grid.append(it);
      }
    }

    async function fetchClips() {
      try {
        const r = await fetch('/library');
        if (!r.ok) return;
        const j = await r.json();
        clipsNow = Array.isArray(j.clips) ? j.clips : [];
        fillFilters(); paintClips();
      } catch (e) { /* offline: the next change brings them */ }
    }

    paintClips(); fetchClips();
    return { changed: fetchClips };
  }

  const api = { mount, journeyWay, filter, styleName, METHODS };
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.DreamLibrary = api;
})(typeof window !== 'undefined' ? window : globalThis);
