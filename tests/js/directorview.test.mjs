// #371: the window "Direction" – what the autopilot's message becomes on the page
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const ctx = { globalThis: {} }; ctx.globalThis = ctx;
vm.runInNewContext(fs.readFileSync(new URL('../../static/directorview.js', import.meta.url), 'utf8'), ctx);
const V = ctx.DreamDirectorView;

test('the signs: led, held by a hand with its seconds, off – a hand wins within a sign', () => {
  const s = V.signs({ on: true, leads: ['strength', 'mix', 'rot', 'world'], held: { zoom: 42 }, touch: ['world'] });
  const by = Object.fromEntries(s.map(x => [x.id, x]));
  assert.equal(by.change.state, 'lead');
  assert.equal(by.camera.state, 'hand'); assert.equal(by.camera.left, 42);
  assert.equal(by.world.state, 'lead'); assert.equal(by.world.touch, true);
  assert.equal(by.fx.state, 'off'); assert.equal(by.fx.touch, false);
});

test('the autopilot off: nothing is led, whatever the message still lists', () => {
  assert.ok(V.signs({ on: false, leads: ['strength'], held: {} }).every(x => x.state === 'off'));
  assert.ok(V.signs(null).every(x => x.state === 'off'));
});

test('every setting the stage may name has its sign', () => {
  const stage = fs.readFileSync(new URL('../../static/index.html', import.meta.url), 'utf8');
  const marks = stage.slice(stage.indexOf('const AP_MARKS = ['), stage.indexOf('];', stage.indexOf('const AP_MARKS = [')));
  const keys = new Set([...marks.matchAll(/\[\[('[^\]]+)\]/g)].flatMap(m => m[1].split(',').map(k => k.trim().replace(/'/g, ''))));
  const known = new Set(V.SIGNS.flatMap(s => s[3]));
  const shown = [...keys].filter(k => !['fx', 'fx_beat', 'quality', 'size'].includes(k));
  assert.deepEqual(shown.filter(k => !known.has(k)), []);
});

test('the story: a new title is a new entry, the same one only moves on', () => {
  let l = V.story([], { on: true, title: 'A', part: 1, parts: 3, by: 'claude', why: 'x' });
  l = V.story(l, { on: true, title: 'A', part: 2, parts: 3 });
  assert.equal(l.length, 1); assert.equal(l[0].part, 2); assert.equal(l[0].by, 'claude');
  l = V.story(l, { on: true, title: 'B', part: 1, parts: 2 });
  assert.deepEqual(l.map(x => x.title), ['B', 'A']);
  assert.equal(V.story(l, { on: false, title: 'C' }).length, 2);
  for (let i = 0; i < 9; i++) l = V.story(l, { on: true, title: 'T' + i, part: 1, parts: 1 });
  assert.equal(l.length, 6);
});

test('a step of an explanation lights the signs of its settings', () => {
  assert.deepEqual([...V.lit(['zoom', 'rot', 'hue', 'nonsense'])], ['camera', 'colour']);
});
