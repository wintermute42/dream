// #256: the shared state of a control page as signals – one signal per setting, filled from what Dream says over /ctl
// (the greeting's "state", every "set") and changed by the page's controls, which send it back. The settings' schema
// (settings.page_schema(), sent with the greeting) says what each setting is; the role says what this device may
// change. A control reads its own signal, so a change redraws that control only – and a fast live value (the stage's
// pictures per second, the beat) is a signal of its own, never the state of the whole page.
//
//   const store = createStore({ send });          send: the page's /ctl sender (a message object)
//   store.greet({ schema, state }) · store.role(m) · store.apply(set)    from Dream
//   store.value('strength')  → its signal         store.set('strength', 0.6)  from a control: shown at once, sent soon
//   store.may('mode', 'cam') → may this device set it (to that value)?        store.list('playlists') · store.live('fps')
//   store.on(changes => …)   the page's own parts hear every change, from Dream and from the controls
//
// Pure: no DOM, runs in Node (tests/js/ui.test.mjs). Rights are checked in the server; `may` only hides what a guest
// cannot use.
import { signal, batch } from '../vendor/signals-core.js';

export const SEND_DELAY = 70;    // ms: a dragged slider sends at most this often (as the page did before)

// a value in the setting's own type: a number from a slider's text, a switch from anything, a whole number rounded
export function typed(entry, v) {
  if (!entry) return v;
  if (entry.kind === 'bool') return !!v;
  if (entry.kind === 'int' || entry.kind === 'float') {
    const n = typeof v === 'number' ? v : parseFloat(v);
    if (!Number.isFinite(n)) return entry.d;
    const c = Math.min(entry.hi, Math.max(entry.lo, n));
    return entry.kind === 'int' ? Math.round(c) : c;
  }
  return v == null ? '' : String(v);
}

export function createStore({ send = () => {}, delay = SEND_DELAY, timers = globalThis } = {}) {
  const schema = signal({});
  const rights = signal([]);
  const values = new Map(), lists = new Map(), lives = new Map(), heard = new Set(), waiting = new Map();
  const state = {};                                   // a plain copy for the page's own parts

  const value = k => { if (!values.has(k)) values.set(k, signal(k in state ? state[k] : schema.peek()[k]?.d)); return values.get(k); };
  const holder = (map, k, d) => { if (!map.has(k)) map.set(k, signal(d)); return map.get(k); };
  const tell = changes => { for (const fn of heard) fn(changes); };

  function apply(set) {
    if (!set || typeof set !== 'object') return;
    batch(() => { for (const [k, v] of Object.entries(set)) { state[k] = v; value(k).value = v; } });
    tell(set);
  }
  function greet(m) {
    if (m.schema) schema.value = m.schema;
    if (m.state) apply(m.state);
  }
  // from a control: shown at once, sent after `delay` (the last value of a dragged slider); now: at once (a tap)
  function set(k, v, { now = false } = {}) {
    v = typed(schema.peek()[k], v);
    state[k] = v; value(k).value = v;
    tell({ [k]: v });
    timers.clearTimeout(waiting.get(k));
    if (now || !delay) { waiting.delete(k); send({ set: { [k]: v } }); return v; }
    waiting.set(k, timers.setTimeout(() => { waiting.delete(k); send({ set: { [k]: state[k] } }); }, delay));
    return v;
  }
  const can = what => rights.value.includes(what);
  // may this device change it – a guest only its keys (and of a choice only a guest's values); nothing of a part's own
  function may(k, v) {
    const e = schema.value[k];
    if (!e) return false;
    if (can('set:all')) return true;
    if (!can('set:guest') || !e.guest) return false;
    return e.guest === true || v === undefined || e.guest.includes(v);
  }
  return {
    schema, rights, state, value, set, apply, greet, may, can,
    role: m => { rights.value = (m && m.can) || []; },
    entry: k => schema.value[k],
    list: (name, items) => { const s = holder(lists, name, []); if (items) s.value = items; return s; },
    live: (name, v) => { const s = holder(lives, name, undefined); if (v !== undefined) s.value = v; return s; },
    on: fn => { heard.add(fn); return () => heard.delete(fn); },
  };
}
