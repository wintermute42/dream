// #372: the line between the stage and the new panel (static/stagelink.js) – only what the panel shows is worked out and
// sent, only changes travel, an act reaches one stage, and a stage that goes away is noticed.
// Run: node --test tests/js/stagelink.test.mjs   (the CI runs it too)
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { test } from 'node:test';

const L = createRequire(import.meta.url)('../../static/stagelink.js');

// two ends of a channel: what one posts the other hears, at once; the clock is ours
function line(stages = 1) {
  const ends = [], clock = { t: 10000 };
  const end = () => { const e = { posted: [], postMessage(m) { e.posted.push(m); for (const o of ends) if (o !== e && o.onmessage) o.onmessage({ data: structuredClone(m) }); }, close() {} }; ends.push(e); return e; };
  return { end, clock, now: () => clock.t };
}
function pair(opts = {}) {
  const l = line(), said = [], here = [], asked = { a: 0, b: 0 }, did = [];
  let a = 1;
  const se = l.end(), pe = l.end();
  const stage = L.stage({ read: { a: () => { asked.a++; return a; }, b: () => { asked.b++; throw new Error('not there yet'); }, ...opts.read }, pictures: opts.pictures || {},
    acts: { save: x => did.push(x) }, leads: opts.leads, channel: se, now: l.now, every: 1e9 });
  const panel = L.panel({ said: (n, v) => said.push([n, v]), here: x => here.push(x), picture: opts.picture, channel: pe, now: l.now, ask: 1e9 });
  return { l, se, pe, stage, panel, said, here, asked, did, set: x => { a = x; }, close() { stage.close(); panel.close(); } };
}

test('only what the panel wants is worked out, and only changes are sent', () => {
  const p = pair();
  p.stage.step(); assert.equal(p.asked.a, 0);
  p.panel.want(['a']); p.stage.step(); p.stage.step();
  assert.deepEqual(p.said, [['a', 1]]);
  p.set(2); p.stage.step(); assert.deepEqual(p.said.at(-1), ['a', 2]);
  assert.equal(p.asked.b, 0);
  p.close();
});

test('a part of the stage that is not there yet says nothing instead of stopping the line', () => {
  const p = pair();
  p.panel.want(['b', 'a']); p.stage.step();
  assert.deepEqual(p.said, [['b', null], ['a', 1]]);
  p.close();
});

test('what nobody asks for any more is forgotten, and told again when it is asked for anew', () => {
  const p = pair();
  p.panel.want(['a']); p.stage.step(); p.l.clock.t += L.KEEP + 1; p.stage.step();
  const n = p.asked.a; p.stage.step(); assert.equal(p.asked.a, n); assert.equal(p.stage.wants('a'), false);
  p.panel.want([]); p.panel.want(['a']); p.stage.step();
  assert.deepEqual(p.said.at(-1), ['a', 1]);
  p.close();
});

test('an act reaches the stage; unknown names, also those of an object itself, do nothing', () => {
  const p = pair();
  p.panel.act('save', 7); p.panel.act('constructor'); p.panel.act('__proto__', {}); p.panel.want(['constructor', 'toString']); p.stage.step();
  assert.deepEqual(p.did, [7]); assert.deepEqual(p.said, []);
  p.close();
});

test('of several stage windows only the one that feeds the outputs answers', () => {
  const p = pair({ leads: () => false });
  p.panel.want(['a']); p.panel.act('save', 1); p.stage.step();
  assert.deepEqual([p.said, p.did, p.panel.here], [[], [], false]);
  p.close();
});

test('the panel knows whether a stage is here, and notices when it goes', () => {
  const p = pair();
  assert.equal(p.panel.here, false);
  p.panel.want(['a']); assert.equal(p.panel.here, true);
  p.l.clock.t += L.KEEP + 1; assert.equal(p.panel.here, false);
  assert.deepEqual(p.here, [false, true, false].slice(p.here.length === 2 ? 1 : 0));
  p.close();
});

test('a picture is sent as a small JPEG, one at a time, and none while there is none', async () => {
  const got = []; let done = null, n = 0, cv = null;
  const p = pair({ pictures: { depth: () => cv }, picture: (name, blob) => got.push([name, blob.size]) });
  p.panel.want(['depth']); p.stage.step(); p.stage.step(); assert.equal(n, 0);
  cv = { width: 4, height: 4, toBlob(f, type) { n++; assert.equal(type, 'image/jpeg'); done = () => f(new Blob(['abc'])); } };
  for (let i = 0; i < 6; i++) p.stage.step();
  assert.equal(n, 1);                                    // the one before is not finished
  done(); assert.deepEqual(got, [['depth', 3]]);
  p.stage.step(); p.stage.step(); assert.equal(n, 2);
  p.close();
});
