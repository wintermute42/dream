// #256: the building blocks of the control pages, drawn from the settings' schema (settings.page_schema()):
//
//   <Setting store name="strength" />            the control a setting has: a slider for a number, a list for a number
//                                                 or a text with named values, a switch for a bool, a text field for a text
//   <Setting … as="seg" only=${['dream', 'img']} />   a row of buttons (of some of its values)
//   <Setting … as="toggle" texts=${[off, on]} />  a bool as one big button
//   <Setting … as="number" /> · as="select" · as="check" · as="area" (a text with "Apply"; live: sent while typing, ✕ empties it)
//   <Card store title sec idle remember>…</Card>  a card that folds (remembered per device)
//   <Chips items=${signal} />                     status chips: [tone, text] each
//
// Every control has its label (the schema's, translated) and the page's hover and press styles; what a guest may not
// change is not drawn for a guest (the server refuses it anyway). A control reads only its own setting's signal: a
// change of one setting redraws that one control, never the page.
// Sliders are drawn the way static/sliders.js draws them (box, track, zero button), so its colours, zero mark, double
// tap and moving signs (#216, #217) hang into these too (`sliders.scan()` after a mount).
import { html, useComputed, useEffect, useRef, useSignal } from './ui.js';
import { shown, nameOf } from './format.js';

const T = (t, v) => (globalThis.I18N ? globalThis.I18N.t(t, v) : t);

// the values a control offers: [value, label] – a page's own list for a setting whose values Dream sends besides
// (options), else the schema's names, else its choices or steps as they are
function offered(e, options) {
  if (options) return options;
  if (e.names) return e.names.map(([v, l]) => [v, T(l)]);
  return (e.choices || e.steps || []).map(v => [v, String(v)]);
}

export function Setting({ store, name, as, id = name, only, texts, options, cls, short, live }) {
  const e = store.schema.value[name];
  if (!e || !store.may(name)) return null;
  const sig = store.value(name);
  // a page with little room names a control with one word (short); the full label then leads the hint
  const full = T(e.label || name), label = short || full, help = e.help ? T(e.help) : short ? full : undefined;
  const kind = as || (e.kind === 'bool' ? 'check' : e.kind === 'text' ? (e.names || e.choices || e.listed ? 'select' : 'text')
    : e.names || e.steps ? 'select' : 'slider');
  if (kind === 'slider') return html`<${Slider} store=${store} name=${name} e=${e} id=${id} sig=${sig} label=${label} help=${help} />`;
  if (kind === 'check') {
    return html`<label class=${'check' + (cls ? ' ' + cls : '')} title=${help}>
      <input type="checkbox" id=${id} data-setting=${name} checked=${sig} onChange=${ev => store.set(name, ev.currentTarget.checked)} /> ${label}</label>`;
  }
  if (kind === 'toggle') {
    const [off, on] = texts || [label + ': ' + T('OFF'), label + ': ' + T('ON')];
    return html`<${Toggle} store=${store} name=${name} id=${id} sig=${sig} off=${off} on=${on} help=${help} cls=${cls} />`;
  }
  if (kind === 'seg') {
    const all = offered(e, options).filter(([v]) => (!only || only.includes(v)) && store.may(name, v));
    if (!all.length) return null;
    return html`<div class=${'seg' + (cls ? ' ' + cls : '')} id=${id} role="group" aria-label=${label} title=${help} style=${{ '--n': all.length }}>
      ${all.map(([v, l]) => html`<${SegButton} key=${v} store=${store} name=${name} v=${v} l=${l} sig=${sig} />`)}</div>`;
  }
  if (kind === 'select') return html`<${Select} store=${store} name=${name} e=${e} id=${id} sig=${sig} label=${label} help=${help} options=${options} />`;
  if (kind === 'number') {
    return html`<label for=${id} title=${help}>${label}</label>
      <span class="ui-num"><input type="number" id=${id} data-setting=${name} min=${e.lo} max=${e.hi} step=${e.step} inputmode="numeric" value=${sig}
        onInput=${ev => ev.currentTarget.value !== '' && store.set(name, ev.currentTarget.value)} />${e.fmt === 's' ? html`<span aria-hidden="true">s</span>` : null}</span>`;
  }
  return html`<${Text} store=${store} name=${name} id=${id} sig=${sig} label=${label} help=${help} area=${kind === 'area'} live=${live} />`;
}

function Slider({ store, name, e, id, sig, label, help }) {
  const val = useComputed(() => shown(e, sig.value, T));
  return html`<label for=${id} title=${help}>${label} <span class="val">${val}</span></label>
    <span class="sl"><span class="sl-run"><input type="range" id=${id} data-setting=${name} min=${e.lo} max=${e.hi} step=${e.step}
      value=${sig} onInput=${ev => store.set(name, ev.currentTarget.value)} /><span class="sl-mark"></span><span class="sl-shine"></span></span>
      <button type="button" class="sl-zero" disabled>0</button></span>`;
}

function Toggle({ store, name, id, sig, off, on, help, cls }) {
  const text = useComputed(() => (sig.value ? on : off));
  const pressed = useComputed(() => String(!!sig.value));
  const classes = useComputed(() => ['big', cls, sig.value ? 'on' : ''].filter(Boolean).join(' '));
  return html`<button type="button" id=${id} data-setting=${name} class=${classes} aria-pressed=${pressed} title=${help}
    onClick=${() => store.set(name, !sig.peek(), { now: true })}>${text}</button>`;
}

function SegButton({ store, name, v, l, sig }) {
  const on = useComputed(() => String(sig.value) === String(v));
  const pressed = useComputed(() => String(on.value));
  const classes = useComputed(() => (on.value ? 'on' : ''));
  return html`<button type="button" data-setting=${name} data-value=${v} class=${classes} aria-pressed=${pressed}
    onClick=${() => store.set(name, v)}>${l}</button>`;
}

function Select({ store, name, e, id, sig, label, help, options }) {
  // a page's own list may be a signal (playlists, cameras, sets: Dream sends them besides)
  const list = options && 'value' in options ? options.value : options;
  const all = offered(e, list), cur = sig.value;
  const has = all.some(([v]) => String(v) === String(cur));
  return html`<label for=${id} title=${help}>${label}</label>
    <select id=${id} data-setting=${name} title=${help} value=${has ? String(cur) : undefined}
      onChange=${ev => store.set(name, ev.currentTarget.value)}>
      ${all.map(([v, l]) => html`<option key=${v} value=${String(v)}>${l}</option>`)}
      ${!has && cur != null && cur !== '' ? html`<option value=${String(cur)}>${nameOf(e, cur, T)}</option>` : null}</select>`;
}

// a text: sent on "Apply" or Enter, never overwritten while it is being typed in. live: sent while typing too (a pause
// of 400 ms, as the old panel's prompt), with a short "✓ taken" and ✕ to empty it at once – no "Apply" then
function Text({ store, name, id, sig, label, help, area, live }) {
  const ref = useRef(null), wait = useRef(0), took = useSignal(false);
  useEffect(() => {
    const el = ref.current;
    const put = () => { if (el && document.activeElement !== el) el.value = sig.peek() ?? ''; };
    put();
    return sig.subscribe(put);
  }, [sig]);
  useEffect(() => () => clearTimeout(wait.current), []);
  const taken = () => { took.value = true; clearTimeout(taken.t); taken.t = setTimeout(() => { took.value = false; }, 1500); };
  const send = () => { clearTimeout(wait.current); store.set(name, ref.current.value.trim(), { now: true }); if (live) taken(); };
  const apply = () => { send(); ref.current.blur(); };
  const keys = ev => { if (ev.key === 'Enter' && !ev.shiftKey) { ev.preventDefault(); apply(); } };
  const typed = () => { if (!live) return; clearTimeout(wait.current); wait.current = setTimeout(send, 400); };
  const empty = () => { ref.current.value = ''; send(); ref.current.focus(); };
  const field = area ? html`<textarea id=${id} ref=${ref} data-setting=${name} enterkeyhint="done" placeholder=${help} onKeyDown=${keys} onInput=${typed}></textarea>`
    : html`<input type="text" id=${id} ref=${ref} data-setting=${name} enterkeyhint="done" placeholder=${help} onKeyDown=${keys} onInput=${typed} />`;
  if (live) {
    return html`<div class="ui-textline"><label for=${id} title=${help}>${label}</label>
      <span class=${'ui-taken' + (took.value ? ' on' : '')} role="status" aria-live="polite">${took.value ? '✓ ' + T('taken') : ''}</span>
      <button type="button" class="ui-empty" data-empty=${name} title=${T('Empty the field')} aria-label=${T('Empty the field')} onClick=${empty}>✕</button></div>
      ${field}`;
  }
  return html`<label for=${id} title=${help}>${label}</label>
    ${field}
    <div class="row" style="margin-top:10px"><button type="button" data-apply=${name} onClick=${apply}>${T('Apply')}</button></div>`;
}

// a card that folds; `remember(key, value?)`: the page's memory per device (DreamCommon.prefs); idle: a signal
export function Card({ title, sec, idle, only, keep, remember, children }) {
  const closed = useSignal(remember ? remember('sec-' + sec) === '0' : false);
  const flip = () => { closed.value = !closed.value; if (remember) remember('sec-' + sec, closed.value ? '0' : '1'); };
  const classes = useComputed(() => [closed.value ? 'closed' : '', idle && idle.value ? 'idle' : ''].filter(Boolean).join(' '));
  const expanded = useComputed(() => String(!closed.value));
  return html`<section data-sec=${sec} data-card="" data-only=${only} data-key=${keep ? '' : undefined} class=${classes}>
    <h2 role="button" tabindex="0" aria-expanded=${expanded} onClick=${flip}
      onKeyDown=${ev => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); flip(); } }}>${title}</h2>
    ${children}</section>`;
}

// status chips: what matters during a show, at a glance – items: a signal of [tone, text] ("ok", "warn" or "")
export function Chips({ items }) {
  return html`${items.value.map(([tone, text]) => html`<span key=${text} class=${tone || undefined}>${text}</span>`)}`;
}
