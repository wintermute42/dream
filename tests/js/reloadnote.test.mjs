// #262: "Dream was updated – reload this page" (static/reloadnote.js) – the decision, pure: which code a page was loaded
// with, when it notices an update, the note on a page someone operates, the quiet reload of a page nobody operates; and
// the pages of the movement modes, which ask the stage for its code (static/movepage.js). Every page loads the script.
// Run: node --test tests/js/reloadnote.test.mjs   (the CI runs it too)
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';

const require = createRequire(import.meta.url);
const R = require('../../static/reloadnote.js'), P = require('../../static/movepage.js');
const read = f => readFileSync(new URL('../../' + f, import.meta.url), 'utf8');

// a Dream whose answer the test sets: dream.build, dream.auto; dream.down: not reachable
function setup({ auto = false, quiet = () => 0 } = {}) {
  const dream = { build: 'aaa', auto: true, down: false }, said = [];
  const r = R.create({
    ask: async () => (dream.down ? null : { build: dream.build, auto: dream.auto }),
    auto, quiet: now => quiet(now), random: () => 0,
    reload: () => said.push('reload'), show: v => said.push(v ? 'note' : 'no note'),
  });
  return { dream, said, r };
}

test('a page knows the code it was loaded with; a restart without an update says nothing', async () => {
  const { dream, said, r } = setup();
  await r.check(0);
  assert.equal(r.loaded, 'aaa'); assert.equal(r.stale, false);
  dream.down = true; await r.check(1000);                       // Dream restarts …
  dream.down = false; await r.check(2000);                      // … with the same code
  assert.equal(r.stale, false); assert.ok(!said.includes('note') && !said.includes('reload'));
});

test('a page someone operates: after an update a note with a button, never a reload by itself', async () => {
  const { dream, said, r } = setup();
  await r.check(0);
  dream.build = 'bbb'; await r.check(R.EVERY);
  assert.equal(r.stale, true); assert.equal(r.current, 'bbb');
  assert.deepEqual(said, ['no note', 'note']);
  for (let t = R.EVERY; t < 10 * R.QUIET; t += 1000) await (r.tick(t) || Promise.resolve());
  assert.ok(!said.includes('reload'), 'the stage is never reloaded by itself');
  r.later(20 * R.QUIET); assert.equal(said.at(-1), 'no note', '"Later" puts it off …');
  await r.check(20 * R.QUIET + R.LATER - 1); assert.equal(said.at(-1), 'no note');
  await r.check(20 * R.QUIET + R.LATER); assert.equal(said.at(-1), 'note', '… for a while');
});

test('it asks again only every so often', async () => {
  let asked = 0;
  const r = R.create({ ask: async () => { asked++; return { build: 'aaa' }; } });
  await r.check(0);
  for (let t = 1000; t < R.EVERY; t += 1000) await (r.tick(t) || Promise.resolve());
  assert.equal(asked, 1);
  await r.tick(R.EVERY); assert.equal(asked, 2);
});

test('a page nobody operates reloads by itself – once Dream is back for good, after its own wait, in a quiet moment', async () => {
  let hand = 0;
  const { dream, said, r } = setup({ auto: true, quiet: now => now - hand });
  await r.check(0);
  dream.build = 'bbb'; await r.check(1000);
  assert.ok(!said.includes('reload'), 'one answer of the new code is not enough: the restart may not be over');
  hand = 1000;                                                  // someone touches it
  await r.check(1000 + R.EVERY);                                // the second answer: Dream is back
  assert.ok(!said.includes('reload'), 'not while a hand is on it');
  r.tick(hand + R.QUIET - 1); assert.ok(!said.includes('reload'));
  r.tick(hand + R.QUIET); assert.deepEqual(said.filter(s => s === 'reload'), ['reload'], 'then by itself – once');
  r.tick(hand + 2 * R.QUIET); assert.equal(said.filter(s => s === 'reload').length, 1);
  assert.ok(!said.includes('note'), 'no note on a page nobody reads');
});

test('a hidden unattended page waits only its own spread; several devices do not all go at once', async () => {
  const at = [];
  for (const k of [0, 0.5, 0.99]) {
    const dream = { build: 'aaa' };
    const r = R.create({ ask: async () => ({ build: dream.build, auto: true }), auto: true, quiet: () => Infinity, random: () => k, reload: () => {} });
    await r.check(0); dream.build = 'bbb'; await r.check(1); await r.check(2);
    let t = 2;
    while (!r.state.gone && t < 120000) { r.tick(t); t += 100; }
    at.push(t);
  }
  assert.ok(at[0] < at[1] && at[1] < at[2], at.join(' < '));
  assert.ok(at[0] >= R.SPREAD[0] && at[2] <= R.SPREAD[1] + 200, at.join(', '));
});

test('DREAM_RELOAD=manual: an unattended page shows the note instead', async () => {
  const { dream, said, r } = setup({ auto: true, quiet: () => Infinity });
  dream.auto = false;
  await r.check(0); dream.build = 'bbb'; await r.check(1); await r.check(2);
  for (let t = 3; t < 2 * R.SPREAD[1]; t += 1000) r.tick(t);
  assert.ok(!said.includes('reload')); assert.equal(said.at(-1), 'note');
});

test('an odd answer is no answer', async () => {
  const answers = [null, {}, { build: '' }, { build: 7 }, 'x'];
  let i = 0;
  const r = R.create({ ask: async () => (i < answers.length ? answers[i++] : { build: 'aaa' }) });
  for (let t = 0; t < 5; t++) await r.check(t);
  assert.equal(r.loaded, null);
  await r.check(9); assert.equal(r.loaded, 'aaa');
  const broken = R.create({ ask: () => { throw new Error('offline'); } });
  await broken.check(0); assert.equal(broken.loaded, null);
});

test('every page of Dream loads the note; the unattended ones reload by themselves', () => {
  const pages = { 'static/index.html': 'stage', 'static/remote.html': 'remote', 'static/dance.html': 'dance', 'static/flowtrack.html': 'flowtrack',
    'static/output.html': 'output', 'static/eyes.html': 'eyes', 'static/window.html': 'window', 'static/console.html': 'console' };
  for (const [f, page] of Object.entries(pages)) {
    const html = read(f), m = html.match(/<script src="\/static\/reloadnote\.js" data-page="(\w+)"( data-auto)?><\/script>/);
    assert.ok(m, `${f} loads static/reloadnote.js`);
    assert.equal(m[1], page);
    assert.equal(!!m[2], ['output', 'eyes', 'window'].includes(page), `${f}: ${m[2] ? 'reloads by itself' : 'shows the note'}`);
    assert.ok(html.indexOf('reloadnote.js') > html.indexOf('/static/i18n.js'), `${f}: after i18n.js (its texts are translated)`);
  }
});

test('the note never covers the stage: a small corner, hidden in full screen', () => {
  const src = read('static/reloadnote.js');
  assert.match(src, /position:fixed;left:12px;bottom:12px/);
  assert.match(src, /fullscreenElement/);
  assert.ok(!/inset:0|width:100vw|height:100vh/.test(src), 'no layer over the whole page');
});

// ---------- the pages of the movement modes ask the stage for its code ----------
function moveWin(pageCode, stageCode, bridge, { pageStale = false } = {}) {
  const timers = [];
  return { timers, win: {
    DreamReload: { loaded: pageCode, stale: pageStale },
    opener: { closed: false, DreamBridge: { dance: bridge }, DreamReload: stageCode === undefined ? undefined : { loaded: stageCode } },
    setInterval: f => { timers.push(f); return 1; }, clearInterval() {} } };
}

test('a movement page: the stage with older code is asked to reload, whatever its bridge offers', () => {
  const needs = { calls: ['state'], state: [] }, bridge = { state: () => ({}) }, said = [];
  const { win } = moveWin('bbb', 'aaa', bridge);
  assert.equal(P.stageCode(win), 'old');
  const link = P.link('dance', { win, needs, on: () => said.push('on'), old: n => said.push('old ' + n.join()) });
  assert.deepEqual(said, ['old build']); assert.equal(link.bridge, null);
});

test('a movement page: the same code fits, without looking at the bridge', () => {
  const needs = { calls: ['setKind'], state: ['kind'] }, said = [];
  const { win } = moveWin('aaa', 'aaa', { state: () => ({}) });
  assert.equal(P.stageCode(win), 'fits');
  P.link('dance', { win, needs, on: () => said.push('on'), old: () => said.push('old') });
  assert.deepEqual(said, ['on']);
});

test('a movement page: a stage from before #262, or codes not known yet – what the page needs decides', () => {
  const needs = { calls: ['setKind'], state: [] }, said = [];
  for (const [page, stage] of [['aaa', undefined], [null, 'aaa'], ['aaa', null]]) {
    const { win } = moveWin(page, stage, { state: () => ({}) });
    assert.equal(P.stageCode(win), null);
  }
  const { win } = moveWin('aaa', undefined, { state: () => ({}) });
  P.link('dance', { win, needs, on: () => said.push('on'), old: n => said.push('old ' + n.join()) });
  assert.deepEqual(said, ['old setKind']);
  const pageOld = moveWin('aaa', 'bbb', { state: () => ({}) }, { pageStale: true });
  assert.equal(P.stageCode(pageOld.win), null, 'the page itself is the old one: its own note says so');
});

test('a movement page handed over before the codes were known: told once when they turn out to differ', () => {
  const said = [], bridge = { state: () => ({}) };
  const { win, timers } = moveWin(null, 'aaa', bridge);
  const link = P.link('dance', { win, on: () => said.push('on'), old: n => said.push('old ' + n.join()) });
  assert.deepEqual(said, ['on']);
  win.DreamReload.loaded = 'bbb'; timers[0]();
  assert.deepEqual(said, ['on', 'old build']); assert.equal(link.bridge, null);
  timers[0](); assert.deepEqual(said, ['on', 'old build'], 'said once');
});
