// #256: a probe in Dream Control (static/remote.html) for tests/js/remote.test.mjs – loaded before the page's own
// scripts. It keeps what the page sends over /ctl, then walks every control a person can see: what it is (which
// setting, which kind, range, choices, label), what one touch of it sends, and what it shows when Dream says a value.
// The report is POSTed to /result. The same probe ran on the page before #256 (tests/js/remote-before.json).
(() => {
  'use strict';
  const sent = [], errors = [];
  addEventListener('error', e => errors.push(String(e.message || e)));
  addEventListener('unhandledrejection', e => errors.push(String(e.reason && e.reason.stack || e.reason)));
  let sock = null;
  const Native = window.WebSocket;
  window.WebSocket = class extends Native {
    constructor(url, p) { super(url, p); if (String(url).includes('/ctl')) sock = this; }
    send(d) { if (this === sock) { try { sent.push(JSON.parse(d)); } catch (e) { /* a picture */ } } super.send(d); }
  };
  const wait = ms => new Promise(r => setTimeout(r, ms));
  // the old page's controls that are a setting under another name (#256 marks every control with data-setting)
  const NAMED = { modes: 'mode', flowmode: 'mode', musics: 'music', backends: 'backend', autobtn: 'auto', 'bar-auto': 'auto',
    run: 'running', 'bar-run': 'running', clutchbtn: 'clutch', reseed: 'seed' };
  let schema = {};
  const keyOf = el => el.dataset.setting || (el.closest('[data-setting]') || {}).dataset?.setting || NAMED[el.id]
    || NAMED[el.parentElement && el.parentElement.id] || (el.id in schema ? el.id : null);
  const valueOf = el => el.dataset.value ?? el.dataset.m ?? el.dataset.v ?? el.dataset.b ?? null;
  const seen = el => el.checkVisibility ? el.checkVisibility({ checkVisibilityCSS: true }) : el.offsetParent !== null;
  const labelOf = el => {
    const l = (el.labels && el.labels[0]) || (el.getAttribute('aria-labelledby') && document.getElementById(el.getAttribute('aria-labelledby').split(' ')[0]));
    const text = l ? [...l.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent).join('').trim() || l.textContent.trim() : '';
    return (text || el.getAttribute('aria-label') || (el.tagName === 'BUTTON' ? el.textContent : '')).replace(/\s+/g, ' ').trim();
  };
  function controls() {
    return [...document.querySelectorAll('main input, main select, main textarea, main button')]
      .filter(el => el.type !== 'hidden' && !el.hidden && seen(el) && keyOf(el))
      .map(el => ({ el, key: keyOf(el), what: { key: keyOf(el), tag: el.tagName.toLowerCase(), type: el.type || '', id: el.id, value: valueOf(el),
        min: el.min || null, max: el.max || null, step: el.step || null, options: el.tagName === 'SELECT' ? [...el.options].map(o => o.value) : null,
        label: labelOf(el) } }));
  }
  function shows(el) {
    return el.type === 'checkbox' ? el.checked : el.tagName === 'BUTTON' ? (el.getAttribute('aria-pressed') ?? (el.classList.contains('on') ? 'on' : '')) + '|' + el.textContent.trim() : String(el.value);
  }
  async function touch(el) {
    const before = sent.length;
    if (el.tagName === 'SELECT') {
      const o = [...el.options].reverse().find(o => o.value !== el.value);
      if (!o) return [];
      el.value = o.value; el.dispatchEvent(new Event('change', { bubbles: true }));
    } else if (el.type === 'range') {
      const lo = +el.min, hi = +el.max;
      el.value = String(lo + (hi - lo) * 0.3); el.dispatchEvent(new Event('input', { bubbles: true }));
    } else if (el.type === 'number' || el.type === 'text' || el.tagName === 'TEXTAREA') {
      el.focus(); el.value = el.type === 'number' ? '120' : 'a test prompt';
      el.dispatchEvent(new Event('input', { bubbles: true })); el.dispatchEvent(new Event('change', { bubbles: true }));
      el.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', bubbles: true })); el.blur();
    } else el.click();
    await wait(160);
    return sent.slice(before).filter(m => m.set).map(m => m.set);
  }
  async function run() {
    const q = await (await fetch('/probe-config')).json();
    for (let i = 0; i < 100 && !(sock && sock.readyState === 1); i++) await wait(50);
    schema = q.schema;              // the names of the settings (their defaults)
    await wait(900);                                   // the greeting is applied
    const found = controls();
    const report = { role: q.as, controls: found.map(c => c.what), touched: [], shown: [] };
    for (const c of found) {
      if (!seen(c.el)) continue;                       // a touch before may have hidden it (a mode's part)
      report.touched.push({ key: c.key, id: c.el.id, value: c.what.value, sends: await touch(c.el) });
    }
    // Dream says new values: every control shows them
    sock.dispatchEvent(new MessageEvent('message', { data: JSON.stringify({ set: q.said }) }));
    await wait(400);
    for (const c of controls()) report.shown.push({ key: c.key, id: c.el.id, value: c.what.value, shows: shows(c.el) });
    report.errors = errors;
    await fetch('/result', { method: 'POST', body: JSON.stringify(report) });
  }
  addEventListener('load', () => { run().catch(e => fetch('/result', { method: 'POST', body: JSON.stringify({ error: String(e && e.stack || e) }) })); });
})();
