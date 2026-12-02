// #295: the night's plan in the panel and in Dream Control (static/nightcard.js) – the status line, the arc of the
// night, the acts' rows, an act changed by hand; the panel can make and change the plan, Dream Control only plays it.
// Run: node --test tests/js/nightcard.test.mjs   (the CI runs it too)
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { test } from 'node:test';

const require = createRequire(import.meta.url);
const N = require('../../static/nightcard.js');
const plan = { by: 'claude', acts: [
  { at: '21:00', mins: 90, name: 'Arrival', prompt: 'misty lake', world: 'aurora', colour: '#4a6cff', energy: 0.2, peak: false },
  { at: '23:30', mins: 30, name: 'Fire', prompt: 'copper rings', world: 'etching', colour: '#ff5a1f', energy: 0.95, peak: true },
  { at: '', mins: 0, name: 'Chill', prompt: 'ink clouds', world: 'mars', colour: 'red', energy: 0.1, peak: false }] };

test('the status line: no plan, planning, what plays, why rules made it', () => {
  assert.match(N.say({}), /No plan yet/);
  assert.match(N.say({ st: 'making' }), /plans the night/);
  assert.equal(N.say({ plan, idx: 1 }), 'Planned by Claude · 3 acts · Plays: 2. Fire');
  assert.equal(N.say({ plan: { ...plan, by: 'rules' }, idx: -1, error: 'noauth' }),
    'Claude is not signed in – planned by the lines of your notes. Planned by rules · 3 acts · No act plays.');
  assert.equal(N.say({ plan, idx: -1, error: '__proto__' }), 'Planned by Claude · 3 acts · No act plays.');
});

test('the arc: as wide as each act lasts, the peak marked, the act that plays outlined', () => {
  const a = N.arc({ plan, idx: 1 });
  assert.deepEqual(a.map(p => p.width), [69.23, 23.08, 7.69]);          // 90, 30 and at least 10 minutes
  assert.equal(a[1].left, 69.23);
  assert.deepEqual(a.map(p => [p.peak, p.now]), [[false, false], [true, true], [false, false]]);
  assert.equal(a[2].colour, '#8866ff');                                 // never a colour that is not one
  assert.deepEqual(N.arc({}), []);
});

test('the rows and an act changed by hand', () => {
  const r = N.rows({ plan, idx: 0 });
  assert.deepEqual(r.map(x => [x.at, x.name, x.world, x.now]), [['21:00', 'Arrival', 'aurora', true], ['23:30', 'Fire', 'etching', false], ['', 'Chill', '', false]]);
  assert.equal(r[0].worldName, 'Aurora');
  const p = N.edited(plan, 1, 'energy', '0.5');
  assert.equal(p.acts[1].energy, 0.5);
  assert.equal(plan.acts[1].energy, 0.95);                              // the plan itself is not touched
  assert.equal(N.edited(plan, 0, 'prompt', 'glass lilies').acts[0].prompt, 'glass lilies');
});

test('the panel makes and changes the plan; Dream Control plays it', () => {
  const html = readFileSync(new URL('../../static/index.html', import.meta.url), 'utf8');
  const remote = readFileSync(new URL('../../static/remote.html', import.meta.url), 'utf8');
  for (const page of [html, remote]) {
    assert.ok(page.includes('<script src="/static/nightcard.js">'));
    for (const id of ['nightcard', 'night', 'nightstat', 'nightarc', 'nightprev', 'nightnext', 'nightshade']) assert.ok(page.includes(`id="${id}"`), id);
  }
  for (const id of ['nightnotes', 'nightmake', 'night_follow', 'night_live', 'nightacts', 'nightsave']) {
    assert.ok(html.includes(`id="${id}"`), id);
    assert.ok(!remote.includes(`id="${id}"`), id);
  }
});
