// #256: the building blocks of the control pages (static/ui/): the store – the shared state as signals, what a control
// sends and when, what a guest may change – and how a value is shown, in Node; the controls themselves (every kind of
// setting, the card, the chips; that a change redraws only its own control) in a headless Chrome (tests/js/ui.html).
// And the vendored modules (static/vendor/): listed with their licence, importing only each other.
// Run: node --test tests/js/ui.test.mjs   (CHROME_BIN names the browser; KEEP=1 leaves the page open to look at)
import test from 'node:test';
import assert from 'node:assert/strict';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { readFileSync, readdirSync } from 'node:fs';
import { ROOT, findChrome, runPage } from './browser.mjs';
import { createStore, typed, SEND_DELAY } from '../../static/ui/store.js';
import { shown, nameOf } from '../../static/ui/format.js';
import { effect } from '../../static/vendor/signals-core.js';

const chrome = findChrome();
const py = spawnSync('python3', ['-c', 'import json, settings; print(json.dumps(settings.page_schema()))'], { cwd: ROOT, encoding: 'utf8' });
const SCHEMA = JSON.parse(py.stdout);

// a clock the test steps: what the store sends after a delay
function clock() {
  let now = 0, id = 0;
  const due = new Map();
  return {
    setTimeout: (fn, ms) => { due.set(++id, [now + ms, fn]); return id; },
    clearTimeout: i => due.delete(i),
    tick(ms) { now += ms; for (const [i, [at, fn]] of [...due]) if (at <= now) { due.delete(i); fn(); } },
  };
}

test('a control shows a change at once and sends it once it rests – the last value of a dragged slider', () => {
  const sent = [], timers = clock(), store = createStore({ send: m => sent.push(m), timers });
  store.greet({ schema: SCHEMA, state: { strength: 0.45, auto: false } });
  assert.equal(store.value('strength').value, 0.45);
  for (const v of ['0.5', '0.55', '0.6']) { store.set('strength', v); timers.tick(20); }
  assert.equal(store.value('strength').value, 0.6, 'shown at once, as a number');
  assert.deepEqual(sent, [], 'nothing sent while the slider moves');
  timers.tick(SEND_DELAY);
  assert.deepEqual(sent, [{ set: { strength: 0.6 } }]);
  store.set('auto', true, { now: true });             // a tap goes at once
  assert.deepEqual(sent.at(-1), { set: { auto: true } });
  assert.equal(store.state.strength, 0.6);
  assert.equal(SEND_DELAY, 70, 'as the page did before');
});

test('a value in the setting\'s own type: numbers from a slider\'s text, inside the range, whole where whole', () => {
  const e = SCHEMA;
  assert.equal(typed(e.strength, '0.3'), 0.3);
  assert.equal(typed(e.strength, '7'), e.strength.hi);
  assert.equal(typed(e.strength, 'x'), e.strength.d);
  assert.equal(typed(e.interval, '120.6'), 121);
  assert.equal(typed(e.quality, '3'), 3);
  assert.equal(typed(e.auto, 1), true);
  assert.equal(typed(e.prompt, 5), '5');
  assert.equal(typed(undefined, 'as it is'), 'as it is');
});

test('what Dream says reaches every control of a setting, and the page\'s own parts hear every change', () => {
  const store = createStore();
  store.greet({ schema: SCHEMA });
  const heard = [];
  store.on(c => heard.push(c));
  let runs = 0;
  effect(() => { store.value('mix').value; runs++; });
  store.apply({ strength: 0.7, zoom: 0.01 });
  assert.equal(runs, 1, 'a change of another setting does not touch this one');
  store.apply({ mix: 0.2 });
  assert.equal(runs, 2);
  store.set('mix', 0.3);
  assert.deepEqual(heard, [{ strength: 0.7, zoom: 0.01 }, { mix: 0.2 }, { mix: 0.3 }]);
  assert.equal(store.value('rot').value, SCHEMA.rot.d, 'before Dream says a value: the default');
});

test('a guest may change only a guest\'s settings – and of a choice only a guest\'s values; Dream Control all', () => {
  const store = createStore();
  store.greet({ schema: SCHEMA });
  assert.equal(store.may('strength'), false, 'before the role: nothing');
  store.role({ role: 'guest', can: ['ctl', 'set:guest', 'state', 'view'] });
  assert.equal(store.may('strength'), true);
  assert.equal(store.may('master'), false);
  assert.equal(store.may('mode'), true);
  assert.equal(store.may('mode', 'img'), true);
  assert.equal(store.may('mode', 'cam'), false, 'the Mac\'s camera only on Control\'s word');
  assert.equal(store.may('claude_month'), false);
  assert.equal(store.may('no_such_setting'), false);
  store.role({ role: 'control', can: ['control', 'ctl', 'set:all', 'state'] });
  assert.equal(store.may('mode', 'cam'), true);
  assert.equal(store.may('master'), true);
  for (const [k, e] of Object.entries(SCHEMA)) {      // the schema's word, for every setting
    store.role({ can: ['set:guest'] });
    assert.equal(store.may(k), !!e.guest, k);
  }
});

test('lists Dream sends besides and fast live values are signals of their own', () => {
  const store = createStore();
  let runs = 0;
  effect(() => { store.list('playlists').value; runs++; });
  store.live('fps', 12); store.live('fps', 13);
  assert.equal(runs, 1);
  store.list('playlists', ['Fire']);
  assert.equal(runs, 2);
  assert.deepEqual(store.list('playlists').value, ['Fire']);
  assert.equal(store.live('fps').value, 13);
});

test('how a value is shown: by the schema\'s format, a word at zero where the table says so', () => {
  const T = t => `«${t}»`;
  assert.equal(shown(SCHEMA.strength, 0.456), '0.46');
  assert.equal(shown(SCHEMA.strength, 0, T), '«off (picture direct)»');
  assert.equal(shown(SCHEMA.mix, 0.35), '35 %');
  assert.equal(shown(SCHEMA.rot, -1.25), '-1.3°');
  assert.equal(shown(SCHEMA.sens, 1.2), '1.20×');
  assert.equal(shown(SCHEMA.zoom, 0.008), '0.008');
  assert.equal(shown(SCHEMA.auto_level, 0.9, T), '«wild»');
  assert.equal(shown(SCHEMA.auto_level, 0.1, T), '«calm»');
  assert.equal(shown(SCHEMA.interval, 45), '45 s');
  assert.equal(shown(SCHEMA.claude_day, 5), '5.00 $');
  assert.equal(shown(SCHEMA.drift, 0, T), '«off»');
  assert.equal(shown(SCHEMA.seed, 17), '17');
  assert.equal(shown(SCHEMA.strength, undefined), '');
  assert.equal(nameOf(SCHEMA.quality, 3, T), '«Detailed»');
  assert.equal(nameOf(SCHEMA.model, 'unknown'), 'unknown');
  for (const [k, e] of Object.entries(SCHEMA)) if (e.fmt) assert.ok(shown(e, e.d, T).length > 0, k);
});

test('the vendored modules: each listed with its version and licence, importing only each other', () => {
  const dir = path.join(ROOT, 'static', 'vendor'), files = readdirSync(dir);
  const readme = readFileSync(path.join(dir, 'README.md'), 'utf8'), licences = readFileSync(path.join(ROOT, 'README.md'), 'utf8');
  for (const f of files.filter(n => n.endsWith('.js'))) {
    assert.ok(readme.includes('`' + f + '`'), `${f} is listed in static/vendor/README.md`);
    const src = readFileSync(path.join(dir, f), 'utf8');
    for (const [, spec] of src.matchAll(/(?:from|import)\s*"([^"]+)"/g)) assert.match(spec, /^\.\/[\w-]+\.js$/, `${f} imports ${spec}`);
    assert.doesNotMatch(src, /sourceMappingURL/, f);
  }
  for (const l of ['LICENSE-preact', 'LICENSE-htm', 'LICENSE-preact-signals', 'LICENSE-preact-signals-core']) assert.ok(files.includes(l), l);
  for (const name of ['Preact', 'htm', 'Preact Signals']) assert.ok(licences.includes(name), `README "Licences" names ${name}`);
  // the control pages import the vendored files only through static/ui/ui.js
  for (const f of readdirSync(path.join(ROOT, 'static', 'ui'))) {
    const src = readFileSync(path.join(ROOT, 'static', 'ui', f), 'utf8');
    if (f !== 'ui.js' && f !== 'store.js') assert.doesNotMatch(src, /vendor\//, f);
  }
});

test('in a browser: every kind of control, labelled, sending and showing – and a change redraws only its own control', { skip: !chrome }, async () => {
  const r = await runPage(chrome, 'ui.html', { gl: false });
  assert.deepEqual(r.errors, []);
  for (const [name, ok] of Object.entries(r.checks)) assert.ok(ok === true, `${name}: ${JSON.stringify(ok)}`);
});

test('the drawn controls answer the hand: hover, press and a ring for the keyboard – on every page that draws them', () => {
  const css = readFileSync(path.join(ROOT, 'static', 'ui', 'ui.css'), 'utf8');
  for (const sel of ['button[data-setting]:hover', 'button[data-setting]:active', 'button[data-apply]:hover', 'button[data-apply]:active',
    'select[data-setting]:hover', 'label.check:hover', '[data-setting]:focus-visible', '[data-card] > h2:focus-visible']) assert.ok(css.includes(sel), sel);
  assert.match(css, /prefers-reduced-motion/);
  assert.doesNotMatch(css.replace(/\/\*[\s\S]*?\*\//g, ''), /animation|@keyframes/);
  const remote = readFileSync(path.join(ROOT, 'static', 'remote.html'), 'utf8');
  assert.ok(remote.includes('<link rel="stylesheet" href="/static/ui/ui.css">') && remote.includes("from '/static/ui/remote.js'"));
});
