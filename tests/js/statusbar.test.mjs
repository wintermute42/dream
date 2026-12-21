// #358: the status row (static/statusbar.js) – one symbol per state at a fixed place: the rules in Node, the row in a
// headless Chrome (tests/js/statusbar.html): its size never changes, nothing in it is cut off, the words are in the
// tooltip; and the three pages (old panel, new panel, Dream Control) draw it with the one module.
// Run: node --test tests/js/statusbar.test.mjs   (CHROME_BIN names the browser; KEEP=1 leaves the page open to look at)
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import vm from 'node:vm';
import { findChrome, runPage } from './browser.mjs';

const read = file => readFileSync(new URL('../../static/' + file, import.meta.url), 'utf8');
const ctx = { window: {} };
vm.runInNewContext(read('statusbar.js'), ctx);
const S = ctx.window.DreamStatus;

test('every slot has its place; off is dimmed and says what is off', () => {
  assert.deepEqual([...S.SLOTS], ['pause', 'compute', 'model', 'auto', 'playlist', 'music', 'move', 'relieve', 'rec', 'master', 'output', 'devices', 'phone']);
  const v = S.view([]);
  assert.deepEqual([...v.map(e => e.id)], [...S.SLOTS]);
  assert.ok(v.every(e => e.level === 'off' && e.text && e.icon));
});

test('the items of one slot become one symbol: the strongest level, its icon, every text', () => {
  const v = S.view([['devices', 'on', '🎛 MIDI'], ['devices', 'err', '⌚ Band gone', '⌚'], ['devices', 'warn', 'low'], ['music', 'on', '♪ Music'], ['music', 'on', '♪ Music']]);
  const by = Object.fromEntries(v.map(e => [e.id, e]));
  assert.deepEqual({ ...by.devices }, { id: 'devices', icon: '⌚', level: 'err', text: '🎛 MIDI · ⌚ Band gone · low' });
  assert.equal(by.music.text, '♪ Music', 'the same words once');
  assert.equal(by.music.icon, '♪', 'its own symbol unless an item names one');
});

test('an item may keep the slot dimmed with its own words (the clutch released); an unknown level is "on"', () => {
  const v = S.view([['move', 'off', 'Clutch: released'], ['auto', 'whatever', 'Autopilot']]);
  const by = Object.fromEntries(v.map(e => [e.id, e]));
  assert.deepEqual([by.move.level, by.move.text], ['off', 'Clutch: released']);
  assert.equal(by.auto.level, 'on');
});

test('a page draws only the slots it knows – always in the same order; unknown slots and empty texts are left out', () => {
  const v = S.view([['nope', 'on', 'x'], ['auto', 'on', '']], ['master', 'pause', 'auto', 'nope']);
  assert.deepEqual([...v.map(e => e.id)], ['pause', 'auto', 'master']);
  assert.equal(v[1].level, 'off');
});

test('the old panel, the new panel and Dream Control draw the row with the one module (no chips of their own)', () => {
  const remote = read('remote.html') + read('ui/remote.js');
  for (const [name, page, code] of [['old panel', read('index.html'), read('index.html')], ['new panel', read('console.html'), read('console.js')], ['Dream Control', read('remote.html'), remote]]) {
    assert.ok(page.includes('<script src="/static/statusbar.js"></script>') && page.includes('<link rel="stylesheet" href="/static/statusbar.css">'), name);
    assert.ok(code.includes('DreamStatus.mount('), name);
    assert.ok(!/#chips span|#chips \{/.test(page), name + ': no chip styles left');
  }
  // the slots the smaller pages draw are the panel's, so the same state sits at the same place
  assert.ok(read('ui/remote.js').includes("STATUS_SLOTS = ['pause', 'compute', 'auto', 'playlist', 'music', 'move', 'rec', 'master']"));
  assert.ok(read('console.js').includes("only: ['pause', 'compute', 'auto', 'playlist', 'music', 'move', 'rec', 'master']"));
});

const chrome = findChrome();
test('in a browser: the row keeps its size, nothing is cut off, the words are in the tooltip', { skip: !chrome && 'no Chrome/Chromium found (CHROME_BIN)' }, async () => {
  const r = await runPage(chrome, 'statusbar.html', { gl: false });
  assert.deepEqual(r.full.wide, r.empty.wide, 'the row keeps its size with every state on');
  assert.deepEqual(r.full.narrow, r.empty.narrow);
  assert.equal(r.full.after, r.empty.after, 'nothing below moves');
  assert.ok(r.empty.wide[1] <= 40, 'one low row');
  for (const c of [...r.full.cells, ...r.full.narrowCells]) {
    assert.equal(c.over, false, `${c.slot}: nothing cut off`);
    assert.ok(c.title.endsWith(c.slot) && c.label === c.title, `${c.slot}: the words in the tooltip and for screen readers`);
    assert.ok(c.w >= 24, `${c.slot}: room for a finger (${c.w} px)`);
  }
  assert.equal(new Set(r.full.cells.map(c => c.w)).size <= 2, true, 'every place equally wide');
  assert.deepEqual(r.full.narrowCells.map(c => c.slot), ['pause', 'auto', 'music', 'master']);
  assert.ok(r.empty.cells.every(c => c.cls === 'ds-i off'));
  assert.deepEqual(r.full.cells.slice(0, 3).map(c => c.cls), ['ds-i on', 'ds-i warn', 'ds-i err']);
  assert.deepEqual([r.note.on, r.note.text, r.note.role], [true, true, 'status']);
  assert.deepEqual(r.note.wide, r.empty.wide, 'a short event moves nothing');
  assert.equal(r.note.after, r.empty.after);
  assert.ok(r.tap.endsWith('music'), 'a tap says the words');
  assert.equal(r.same, true, 'updated in place');
  assert.equal(r.back, true);
});
