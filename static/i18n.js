// Languages of the pages (#132). The code and the markup are written in English; static/i18n/<lang>.json maps an
// English text to its translation (German: de.json). A text missing there stays English (and is reported once in the
// console), so nothing ever shows empty. The language is chosen per device (header switch), first by the browser; #359: a switch never reloads the page.
window.I18N = (() => {
  'use strict';
  const LANGS = { de: 'Deutsch', en: 'English' };
  let lang;
  try { lang = localStorage.getItem('dream-lang'); } catch (e) { lang = null; }
  if (!LANGS[lang]) lang = (navigator.language || 'de').toLowerCase().startsWith('de') ? 'de' : 'en';
  document.documentElement.lang = lang;
  document.cookie = 'dream-lang=' + lang + '; path=/; max-age=31536000; SameSite=Strict';   // the server answers in it too
  // a language's texts, read synchronously on purpose: every script after this one can use T()
  function load(l) {
    let d = {}, n = {};
    if (l === 'en') return { d, n };
    try {
      const r = new XMLHttpRequest();
      r.open('GET', '/static/i18n/' + l + '.json', false); r.send();
      if (r.status === 200) { d = JSON.parse(r.responseText); n = d._names || {}; delete d._names; }   // names of built-in things (playlists) that are German data
    } catch (e) { /* stays English */ }
    return { d, n };
  }
  let { d: dict, n: names } = load(lang);
  const missing = new Set();
  // T('Saved {n} pictures', { n: 3 }) – the English text is the key; {name} fills in values
  function t(text, vars) {
    let s = text;
    if (lang !== 'en') {
      if (Object.prototype.hasOwnProperty.call(dict, text)) s = dict[text];
      else if (!missing.has(text)) { missing.add(text); console.warn('[i18n] no ' + lang + ' text for:', text); }
    }
    return vars ? s.replace(/\{(\w+)\}/g, (m, k) => (k in vars ? vars[k] : m)) : s;
  }
  // the shown name of a built-in playlist ("Feuer" → "Fire"); names of your own stay as they are
  function name(n) {
    if (Object.prototype.hasOwnProperty.call(names, n)) return names[n];
    const pre = Object.keys(names).find(k => k.endsWith(': ') && n.startsWith(k));   // "KI: " → "AI: "
    return pre ? names[pre] + n.slice(pre.length) : n;
  }
  const ATTRS = ['title', 'aria-label', 'placeholder', 'alt', 'label'];
  // translates the page's own texts: every text node and the attributes above whose (trimmed) text is a key
  function apply(root) {
    if (lang === 'en') return;
    if (!root && Object.prototype.hasOwnProperty.call(dict, document.title)) document.title = dict[document.title];
    root = root || document.body;
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode: n => (n.parentNode && (/^(SCRIPT|STYLE|TEXTAREA)$/.test(n.parentNode.nodeName) || n.parentNode.closest('[translate="no"]'))
        ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT) });   // translate="no": a name (the brand)
    const nodes = [];
    while (walker.nextNode()) nodes.push(walker.currentNode);
    for (const n of nodes) {
      const raw = n.nodeValue, key = raw.trim().replace(/\s+/g, ' ');
      if (key && Object.prototype.hasOwnProperty.call(dict, key)) n.nodeValue = raw.replace(raw.trim(), dict[key]);
    }
    (root.querySelectorAll ? [root, ...root.querySelectorAll('*')] : []).forEach(el => {
      for (const a of ATTRS) {
        const v = el.getAttribute && el.getAttribute(a);
        if (v && Object.prototype.hasOwnProperty.call(dict, v)) el.setAttribute(a, dict[v]);
      }
    });
  }
  // #359: a switch of language translates the page where it stands – never a reload: the music, the camera and the
  // dream go on. A text shown in the old language goes back to its English key (the old dictionary read backwards) and
  // forward into the new one; whatever the page writes afterwards in the old language (a text T() gave before the
  // switch and the page kept) is caught the same way as it arrives. Texts with values in them come anew with the next
  // update of the page.
  const back = new Map();                             // a shown text of a language left → its English key
  function forget(d) { for (const k of Object.keys(d)) if (!back.has(d[k])) back.set(d[k], k); }
  function swap(v) {
    const en = back.has(v) ? back.get(v) : v;
    return lang !== 'en' && Object.prototype.hasOwnProperty.call(dict, en) ? dict[en] : en;
  }
  function again(root) {
    if (!root) return;
    if (root.nodeType === 3) {
      const raw = root.nodeValue, key = raw.trim().replace(/\s+/g, ' ');
      if (!key || (root.parentNode && (/^(SCRIPT|STYLE|TEXTAREA)$/.test(root.parentNode.nodeName) || (root.parentNode.closest && root.parentNode.closest('[translate="no"]'))))) return;
      const v = swap(key);
      if (v !== key) root.nodeValue = raw.replace(raw.trim(), v);
      return;
    }
    if (root.nodeType !== 1) return;
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT), nodes = [];
    while (walker.nextNode()) nodes.push(walker.currentNode);
    nodes.forEach(again);
    [root, ...root.querySelectorAll('*')].forEach(el => {
      if (el.closest('[translate="no"]')) return;
      for (const a of ATTRS) {
        const v = el.getAttribute(a);
        if (v) { const w = swap(v); if (w !== v) el.setAttribute(a, w); }
      }
    });
  }
  let watching = null;
  function watch() {                                  // only after a switch: until then every text is in the page's language
    if (watching || typeof MutationObserver === 'undefined') return;
    watching = new MutationObserver(list => {
      for (const m of list) {
        if (m.type === 'childList') m.addedNodes.forEach(again);
        else if (m.type === 'characterData') again(m.target);
        else if (m.type === 'attributes' && m.target.getAttribute) {
          const v = m.target.getAttribute(m.attributeName);
          if (v && back.has(v)) { const w = swap(v); if (w !== v) m.target.setAttribute(m.attributeName, w); }
        }
      }
    });
    watching.observe(document.documentElement, { childList: true, characterData: true, attributes: true, attributeFilter: ATTRS, subtree: true });
  }
  function setLang(l) {
    if (!LANGS[l] || l === lang) return;
    try { localStorage.setItem('dream-lang', l); } catch (e) { /* the cookie still remembers it */ }
    document.cookie = 'dream-lang=' + l + '; path=/; max-age=31536000; SameSite=Strict';   // the server answers in it too
    forget(dict); Object.keys(names).forEach(k => { if (!back.has(names[k])) back.set(names[k], k); });
    const title = back.has(document.title) ? back.get(document.title) : document.title;
    lang = l; ({ d: dict, n: names } = load(l));
    document.documentElement.lang = lang;
    document.title = swap(title);
    if (document.body) again(document.body);
    watch();
    for (let i = 0; i < window.frames.length; i++) {    // a page in a frame of this one (the picture): the same language
      try { const f = window.frames[i]; if (f.I18N && f.I18N.lang !== l) f.I18N.setLang(l); } catch (e) { /* another site */ }
    }
    window.dispatchEvent(new CustomEvent('dream-lang', { detail: lang }));
  }
  // the header switch DE | EN: pressed shows the language in use; a tap translates the page in place
  function buttons(root) {
    const all = () => (root || document).querySelectorAll('[data-lang]');
    const show = () => all().forEach(b => b.setAttribute('aria-pressed', b.dataset.lang === lang));
    all().forEach(b => { b.onclick = () => setLang(b.dataset.lang); });
    show(); window.addEventListener('dream-lang', show);
  }
  // another tab of this browser switched: follow it (the output window, the stage alone)
  window.addEventListener('storage', e => { if (e.key === 'dream-lang' && LANGS[e.newValue]) setLang(e.newValue); });
  return { t, name, apply, setLang, buttons, LANGS, get lang() { return lang; }, get missing() { return [...missing]; } };
})();
window.T = window.I18N.t;
// what comes after the page's scripts (e.g. a dialog at the end of the page) is translated once the page is complete
document.addEventListener('DOMContentLoaded', () => window.I18N.apply());
