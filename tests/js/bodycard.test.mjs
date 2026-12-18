// #343: the camera as the motif – the numbers for the chain, the map a camera picture waits for, and the panel's card.
// Run: node --test tests/js/bodycard.test.mjs   (the CI runs it too; what it looks like: gl-stage.test.mjs)
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { test } from 'node:test';

const require = createRequire(import.meta.url);
const DL = require('../../static/depthlight.js'), Card = require('../../static/bodycard.js');
const at = p => new URL('../../' + p, import.meta.url), page = readFileSync(at('static/index.html'), 'utf8'), settings = readFileSync(at('settings.py'), 'utf8');
const run = (light, s, o = {}) => { const out = []; for (let t = 0; t < s; t += 1 / 60) out.push(light.step({ dt: 1 / 60, ...o })); return out; };

test('switched on it grows out of the contours in three seconds, switched off it goes back there – no jump, also when pressed in between', () => {
  const l = DL.create(), o = { world: 'smoke', dress: 'gold' }, seen = [];
  for (const [body, s] of [[0.7, 4], [0, 1.5], [0.7, 1], [0, 4]]) seen.push(run(l, s, { ...o, body }));
  const [on, off, again, gone] = seen;
  assert.ok(on[30].grown[0] < 0.15 && on[30].p < 0.12, 'it begins gently');
  assert.ok(on[90].grown[0] > 0.4 && on[90].grown[0] < 0.6); assert.equal(on.at(-1).grown[0], 1);
  assert.ok(off.every(x => x.mat[0] === DL.MATERIALS.indexOf('gold')), 'while it goes it stays what it was');
  const all = [...on, ...off, ...again, ...gone].map(x => (x ? [x.k, x.p, x.mat[3], x.grown[0]] : [0, 0, 0, 0]));
  for (let i = 1; i < all.length; i++) all[i].forEach((v, n) => {
    if (n < 3 || all[i][2] > 0) assert.ok(Math.abs(v - all[i - 1][n]) < 0.03, `${['light', 'pattern', 'material', 'grown'][n]} jumps at ${i}: ${all[i - 1][n]} → ${v}`); });
  assert.equal(gone.at(-1), null);
});

test('one slider brings light, patterns and material together, and takes them away softly', () => {
  const l = DL.create(), full = run(l, 4, { body: 1 }).at(-1), half = run(DL.create(), 4, { body: 0.3 }).at(-1);
  assert.ok(full.p > 0.99 && full.k > 0.55 && full.mat[1] === 1 && full.mat[3] > 0.55);
  assert.ok(half.p < 0.35 && half.mat[1] < 0.5 && half.mat[3] < 0.2);
  const off = run(l, 4, { body: 0 });
  assert.ok(off[5].p > 0.4, 'not cut off'); assert.equal(off.at(-1), null);
  assert.deepEqual(run(DL.create(), 3, { k: 1, p: 1, world: 'yantra' }).at(-1).mat, [0, 0, 0, 0], 'the depth light alone has no material');
});

test('the style world chooses motif and material, a card takes over; two are never mixed', () => {
  for (const world of Object.keys(DL.LOOKS)) {
    const m = run(DL.create(), 2, { body: 1, world }).at(-1);
    assert.equal(DL.MOTIFS[m.pat2[1]], DL.LOOKS[world].lines[5]);
    assert.equal(DL.MATERIALS[m.mat[0]], DL.MADE_OF[world] || 'light');
  }
  const l = DL.create(); run(l, 2, { body: 1, world: 'yantra' });
  const seq = run(l, 3, { body: 1, world: 'yantra', dress: 'henna' }), turn = seq.findIndex(s => DL.MATERIALS[s.mat[0]] === 'henna');
  assert.ok(turn > 0 && seq[turn].p < 0.01, 'changed while nothing shows');
  assert.equal(DL.MOTIFS[seq.at(-1).pat2[1]], 'leaves');
  const odd = run(DL.create(), 2, { body: 1, world: 'yantra', dress: 'toString' }).at(-1);
  assert.deepEqual([DL.MATERIALS[odd.mat[0]], DL.MOTIFS[odd.pat2[1]]], ['gold', 'lotus'], 'an unknown name: the world decides');
  assert.deepEqual(DL.unpack(JSON.parse(JSON.stringify(odd))).mat, odd.mat, 'the output windows get it');
  const seen = new Set();
  for (const [dress, d] of Object.entries(DL.BODIES)) {
    const m = run(DL.create(), 2, { body: 1, world: 'smoke', dress }).at(-1), light = JSON.stringify(m.ca);
    assert.deepEqual([DL.MATERIALS[m.mat[0]], DL.MOTIFS[m.pat2[1]], light], [d.stuff, d.motif || DL.LOOKS.smoke.lines[5], JSON.stringify(DL.LOOKS[d.world || 'smoke'].a)], dress);
    assert.deepEqual(DL.unpack(JSON.parse(JSON.stringify(m))), m, dress); seen.add(m.mat[0] + ' ' + m.pat2[1]);
  }
  assert.equal(seen.size, Object.keys(DL.BODIES).length, 'no two looks alike');
  assert.equal(run(DL.create(), 2, { p: 1, world: 'yantra', dress: 'ink' }).at(-1).pat2[1], DL.MOTIFS.indexOf('lotus'), 'the depth light alone keeps its world');
});

test('the material grows as far as the slider says, or comes and goes by itself (#345)', () => {
  const grown = o => run(DL.create(), 3, { body: 1, ...o }).at(-1).grown[0];
  assert.deepEqual([grown({}), grown({ grow: 0 }), grown({ grow: 0.4 }), grown({ grow: 'x' })], [1, 0, 0.4, 1]);
  const l = DL.create(), all = run(l, 2 * DL.GROWS[3], { body: 1, grow: 0.8, self: true }).map(s => s.grown[0]);
  assert.ok(all[5] < 0.02 && Math.max(...all) === 0.8 && all.slice(60 * DL.GROWS[2]).some(v => v === 0), 'from nothing as far as the slider, and back');
  for (let i = 1; i < all.length; i++) assert.ok(Math.abs(all[i] - all[i - 1]) < 0.02, 'never a jump');
  run(l, 0.1, { body: 1, grow: 0.8 }); const back = run(l, 3, { body: 1, grow: 0.8 }).map(s => s.grown[0]);
  assert.equal(back.at(-1), 0.8, 'switched off: where the slider stands');
});

test('the dream as material: the input goes through, the AI paints beside it and never into it (#345)', () => {
  const part = page.slice(page.indexOf('const layer = {'), page.indexOf('  function tick() {'));
  assert.match(part, /mode === 'cam' \|\| \(mode === 'img' && !!srcImage\) \|\| \(mode === 'vid' && !!\$\('vid'\)\.src\)/, 'only with an input to lie on');
  assert.match(page, /const passThrough = \(\) => \+ui\.strength\.value <= 0\.001 \|\| layered\(\);/);
  assert.match(page, /if \(sentNear\[0\] === layer\.SENT \|\| layered\(\)\)/, 'a picture for the material is never shown as the stage');
  assert.ok(!/drawImage\((?!bmp)/.test(part), 'nothing of the input goes into the dream');
});

test('a camera picture gets its own map; one at a time, and a Dream without depth is left alone', async () => {
  let now = 0, status = 200; const asked = [];
  const fetch = async url => { asked.push(url); return { ok: status === 200, status, blob: async () => 'map', headers: { get: n => (n === 'X-Near' ? '0.4,0.5' : '0.5,0.4,0.1,0.2') } }; };
  const f = DL.feed({ put: () => assert.fail('handed back, not put'), fetch, now: () => now });
  const [one, two] = await Promise.all([f.pair('a'), f.pair('b')]);
  assert.deepEqual(one, { blob: 'map', near: [0.4, 0.5], faces: [[0.5, 0.4, 0.1, 0.2]] }); assert.equal(two, null);
  assert.equal(f.from, 'live');
  status = 503; assert.equal(await f.pair('c'), null); assert.equal(await f.pair('d'), null); assert.equal(asked.length, 2);
  now = 6000; status = 200; assert.ok(await f.pair('e'));
  asked.length = 0; assert.ok(await f.pair('f', { key: 'k', i: 7 }));
  assert.deepEqual([asked, f.from], [['/depth/ahead/k/7'], 'own'], 'a clip with its depth ready: its own map');
  assert.equal(await DL.feed({ put: () => {}, fetch: async () => { throw new Error('gone'); } }).pair('x'), null);
});

test('the button: on and off, and never another input', () => {
  const clip = { input: true, rests: false, strength: 0.6, amt: 0 }, on = Card.press(clip, null);
  assert.deepEqual(on.set, { body_amt: 0.7, strength: 0 });
  const off = Card.press({ input: true, rests: true, strength: 0, amt: 0.4 }, on.before);
  assert.deepEqual(off.set, { body_amt: 0, strength: 0.6 }, 'the AI as strong as before');
  assert.equal(Card.press(clip, off.before).set.body_amt, 0.4, 'on again: as much as last time');
  assert.equal(Card.press({ ...clip, amt: 0.3 }, null).set.body_amt, 0.3, 'the amount chosen before stays');
  const dream = { input: false, rests: false, strength: 0.45, amt: 0 }, d = Card.press(dream, null);
  assert.deepEqual(d.set, { body_amt: 0.7 }, 'the dream itself needs the AI');
  assert.deepEqual(Card.press({ ...dream, amt: 0.7 }, d.before).set, { body_amt: 0 });
  assert.deepEqual(Card.press({ input: true, rests: true, strength: 0, amt: 0.4 }, null).set, { body_amt: 0 }, 'the AI was off already: it stays off');
  const set = page.match(/apply: set => \{.*/)[0];
  assert.ok(!/mode/i.test(set), 'the page changes no input either');
});

test('one line for every state, with its German', () => {
  const de = JSON.parse(readFileSync(at('static/i18n/de.json'), 'utf8')), s = { cam: true, input: true, rests: true, amt: 0.5, webgl: true };
  const lines = [s, { ...s, webgl: false }, { ...s, cam: false, input: false, rests: false }, { ...s, amt: 0 }, { ...s, rests: false },
    ...['none', 'wait', 'on'].map(dream => ({ ...s, dream }))].map(Card.lineOf);
  assert.equal(new Set(lines).size, 8);
  assert.match(page, /const bodyAmt = \(\) => \+\$\('body_amt'\)\.value;/, 'the slider acts on every input');
  for (const t of lines) assert.ok(de[t], t);
});

test('the choices are the same in the settings, the stage and the cards, each with its picture', () => {
  const listed = name => [...settings.match(new RegExp(name + ' = \\(([^)]*)\\)'))[1].matchAll(/"(\w+)"/g)].map(m => m[1]);
  const cards = [...page.match(/box: \$\('bodylooks'\)[\s\S]*?names: (\[\[[\s\S]*?\]\])/)[1].matchAll(/\['(\w*)'/g)].map(m => m[1]);
  assert.deepEqual(listed('BODY_LOOKS'), Object.keys(DL.BODIES)); assert.deepEqual(cards, ['', ...Object.keys(DL.BODIES)]);
  for (const n of ['world', ...Object.keys(DL.BODIES)]) assert.ok(existsSync(at(`static/body/${n}.webp`)), n);
});
