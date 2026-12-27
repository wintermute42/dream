// #372: the table of the panel in three levels (static/panel/levels.js) – every row has a place, pins move only
// level-2 rows, and nothing of the table is drawn twice.
import test from 'node:test';
import assert from 'node:assert/strict';
import * as L from '../../static/panel/levels.js';

test('every row names an area or a section that exists, and a level that fits it', () => {
  const areas = new Set(L.AREAS.map(a => a.id)), sections = new Set(L.SECTIONS.map(s => s.id || s));
  for (const it of L.ITEMS) {
    assert.ok([1, 2, 3].includes(it.level), `${it.what}: level ${it.level}`);
    if (it.level === 3) assert.ok(sections.has(it.where), `${it.what}: section ${it.where}`);
    else assert.ok(areas.has(it.where), `${it.what}: area ${it.where}`);
  }
});

test('no row twice: an id is one control', () => {
  const ids = L.ITEMS.map(L.idOf);
  assert.deepEqual(ids.filter((id, i) => ids.indexOf(id) !== i), []);
});

test('a pin brings a level-2 row onto the surface, and only such a row', () => {
  const two = L.ITEMS.find(it => it.level === 2), one = L.ITEMS.find(it => it.level === 1), three = L.ITEMS.find(it => it.level === 3);
  const id = L.idOf(two);
  let pins = L.flip([], id);
  assert.deepEqual(pins, [id]);
  const row = L.placed(pins).find(it => L.idOf(it) === id);
  assert.equal(row.level, 1); assert.equal(row.pinned, true); assert.equal(row.where, two.where, 'it stays in its own area');
  assert.equal(L.rows(L.placed(pins), two.where, 2).some(it => L.idOf(it) === id), false, 'and leaves the tray');
  assert.deepEqual(L.flip(pins, id), [], 'a second flip puts it back');
  assert.deepEqual(L.flip([], L.idOf(one)), [], 'a surface row has no pin');
  assert.deepEqual(L.flip([], L.idOf(three)), [], 'a setting of the settings page has no pin');
  assert.deepEqual(L.flip([], 'no-such-row'), []);
  assert.equal(L.placed([L.idOf(three)]).find(it => L.idOf(it) === L.idOf(three)).level, 3, 'a stale pin moves nothing');
  assert.equal(L.placed().length, L.ITEMS.length);
});

test('missing names the settings without a place', () => {
  const some = L.ITEMS.map(L.settingOf).filter(Boolean).slice(0, 5);
  assert.deepEqual(L.missing([...some, ...L.INTERNAL, ...Object.keys(L.DROPPED), ...Object.keys(L.BY_PART)]), []);
  assert.deepEqual(L.missing([...some, 'not_a_setting']), ['not_a_setting']);
});

test('what is not built yet is told by its id', () => {
  const todo = L.todo();
  assert.equal(todo.length, L.ITEMS.filter(it => it.todo).length);
  for (const id of todo) assert.ok(L.ITEMS.some(it => L.idOf(it) === id));
});
