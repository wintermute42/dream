// #256: Dream Control (static/remote.html) drawn from the settings' schema. The page marks where controls stand, and
// this part draws them:
//
//   <div data-ui="strength mix zoom"></div>      the controls of these settings, in this order
//     data-as="seg|toggle|check|select|number|area"   how (else as the schema says: slider, switch, list, text);
//                                                one word for all of them, or one per setting ("number check")
//     data-ids="bar-strength bar-master"         the controls' ids, where they differ from the settings' names
//     data-values="dream cam img vid"            of a choice only these values (a guest sees only a guest's values)
//     data-wrap                                  each control in a box of its own (several lists in one row)
//   <div class="cardslot" data-ui-card="auto"></div>   a whole card drawn here (CARDS below)
//
// A guest gets only what a guest may change; what the page's own parts need (the state, a change, a list Dream sends,
// a live value) they get from the store this returns. Nothing of a setting – its label, range, values, who may change
// it – is written here or in the page: it comes from settings.py.
import { html, render, computed, effect } from './ui.js';
import { createStore } from './store.js';
import { Setting, Card } from './setting.js';

const T = (t, v) => (globalThis.I18N ? globalThis.I18N.t(t, v) : t);

// the values of a setting that Dream sends as a list of its own, as the page offers them
function lists(store) {
  return {
    playlist: computed(() => [['', T('– off (free prompt) –')],
      ...store.list('playlists').value.map(n => [n, globalThis.I18N ? globalThis.I18N.name(n) : n])]),
    // the Mac's cameras by name (#87), a phone's live camera (#146); a chosen one that is unplugged stays, marked
    cam_device: computed(() => {
      const cams = store.list('cams').value, cur = store.value('cam_device').value || '';
      return [['', T('Default camera')], ...cams.map(n => [n, n]), ['device', T('📱 Live camera of a phone')],
        ...(cur && cur !== 'device' && !cams.includes(cur) ? [[cur, cur + T(' (not connected)')]] : [])];
    }),
    // #251, #265: the movement sets
    dance_set: computed(() => {
      const sets = store.list('dance_sets').value, cur = store.value('dance_set').value || '';
      const name = n => (globalThis.MoveCard && globalThis.MoveCard.setLabel ? globalThis.MoveCard.setLabel(n) : n);
      return [...sets, ...(cur && !sets.includes(cur) ? [cur] : [])].map(n => [n, T('Set: {s}', { s: name(n) })]);
    }),
  };
}

// the words of a setting drawn as one big button
const TEXTS = { auto: () => [T('🤖 Autopilot: OFF'), T('🤖 Autopilot: ON')] };

// the cards drawn here as a whole
const CARDS = {
  // the autopilot: its switch, how lively, what it may use – and what it says it does
  auto: ({ store, remember }) => html`<${Card} title=${T('Autopilot')} sec="auto" only="control" remember=${remember}
      idle=${computed(() => !store.value('auto').value)}>
    <${Setting} store=${store} name="auto" as="toggle" id="autobtn" texts=${TEXTS.auto()} cls="keep" />
    <div id="autostate" class="hint" role="status" aria-live="polite">${store.live('autostate', T('Runs Dream by itself, led by the music.'))}</div>
    <${Setting} store=${store} name="auto_level" />
    <${Setting} store=${store} name="auto_media" />
    <${Setting} store=${store} name="auto_cam" />
    <${Setting} store=${store} name="auto_flow" />
    <div class="hint">${T('What you change here, it leaves alone for 1 minute (input and prompt 2 minutes).')}</div>
  </${Card}>`,
};

function island(box, store, options) {
  const names = box.dataset.ui.split(/\s+/).filter(Boolean), ids = (box.dataset.ids || '').split(/\s+/);
  const as = (box.dataset.as || '').split(/\s+/), only = box.dataset.values ? box.dataset.values.split(/\s+/) : undefined;
  const one = (name, i) => html`<${Setting} store=${store} name=${name} as=${(as.length > 1 ? as[i] : as[0]) || undefined} id=${ids[i] || name} only=${only}
    options=${options[name]} texts=${TEXTS[name] && TEXTS[name]()} />`;
  render(html`${names.map((name, i) => ('wrap' in box.dataset ? html`<div key=${name}>${one(name, i)}</div>` : one(name, i)))}`, box);
}

// draws every marked place of the page; send: the page's /ctl sender; remember: the page's memory per device
export function mountRemote({ send, remember, root = document } = {}) {
  const store = createStore({ send });
  const options = lists(store);
  for (const box of root.querySelectorAll('[data-ui]')) island(box, store, options);
  for (const box of root.querySelectorAll('[data-ui-card]')) render(CARDS[box.dataset.uiCard]({ store, remember }), box);
  return store;
}

// #358: the status row – the same symbols at the same places as in the panel (statusbar.js); the words only in the
// tooltip and on a tap. Redrawn when one of the states changes, nothing else.
export const STATUS_SLOTS = ['pause', 'compute', 'auto', 'playlist', 'music', 'move', 'rec', 'master'];
export function mountChips(box, store) {
  const v = k => store.value(k).value;
  const bar = globalThis.DreamStatus.mount(box, { only: STATUS_SLOTS });
  return effect(() => {
    const c = [], add = (slot, level, text, icon) => c.push([slot, level, text, icon]);
    const cloud = store.live('cloud').value || {}, move = v('move_mode'), rec = store.live('rec').value || {};
    if (store.live('online').value === false) add('pause', 'err', T('no connection'), '⚠');
    else if (v('running') === false) add('pause', 'warn', '⏸ Pause');
    if (cloud.busy || cloud.work) add('compute', 'warn', T('☁ Cloud GPU'), '☁');   // #238: it costs, whoever computes
    else if (v('backend') === 'cloud') add('compute', 'warn', T('☁ Cloud: not started'), '☁');
    else add('compute', 'on', T('Computing now: Mac'));
    if (v('auto')) add('auto', 'on', '🤖 Autopilot');
    if (v('playlist')) add('playlist', 'on', '▶ ' + (globalThis.I18N ? globalThis.I18N.name(v('playlist')) : v('playlist')));
    if (v('music') && v('music') !== 'off') add('music', 'on', T('♪ Music'));
    if (move && move !== 'off') add('move', 'on', { mood: T('Mood'), flowtrack: 'Flowtrack', dance: 'Dream Dance' }[move] || move);
    if (move === 'dance') add('move', v('clutch') ? 'on' : 'off', v('clutch') ? T('Clutch: engaged') : T('Clutch: released'));
    if (rec.on) add('rec', 'on', T('● recording'));
    const m = +v('master');
    if (m <= 0.05) add('master', 'warn', '■ Blackout'); else if (m < 0.98) add('master', 'on', 'Master ' + Math.round(m * 100) + ' %', '◧');
    bar.show(c);
  });
}

// after the controls were drawn anew (a role, the schema): fn runs once they stand in the page
export function afterDrawn(store, fn) {
  let timer = 0;
  return effect(() => { store.schema.value; store.rights.value; clearTimeout(timer); timer = setTimeout(fn, 0); });
}

// the status line under the chips: one live value – what Dream says now redraws this line and nothing else
export function mountLine(box, store) {
  const line = store.live('line', box.textContent.trim());
  render(html`${line}`, box);
  return text => store.live('line', text);
}
