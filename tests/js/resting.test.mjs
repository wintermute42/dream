// Which controls of the panel have no effect right now, and why (static/resting.js).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
const { reasons, WHY } = createRequire(import.meta.url)('../../static/resting.js');
const all = { ai: 'paints', input: true, edges: true, pose: true, depth: true, style: true, ref: true };

test('while the AI paints, only a strength whose switch is off has no effect', () => {
  assert.deepEqual(reasons(all), {});
  assert.deepEqual(reasons({ ...all, edges: false, ref: false }), { edges_scale: 'switch', style_ref_amt: 'switch' });
});

test('the AI rests: what shapes its pictures is greyed, the slider that wakes it is not', () => {
  const r = reasons({ ...all, ai: 'off' });
  for (const k of ['edges', 'edges_scale', 'pose', 'depth_shape', 'mix', 'smooth', 'morph', 'flow', 'quality', 'style', 'drift']) assert.equal(r[k], 'off', k);
  assert.ok(!('strength' in r) && !('prompt' in r));                 // the prompt still makes pictures
});

test('without an input the last picture flows on by itself: zoom, turn and colour still act', () => {
  const r = reasons({ ...all, ai: 'off', input: false });
  for (const k of ['mix', 'zoom', 'rot', 'hue', 'smooth', 'drift']) assert.ok(!(k in r), k);
  assert.equal(r.flow, 'off');
});

test('the AI paints the material: the transformation has no effect, style and drift of the prompt do', () => {
  const r = reasons({ ...all, ai: 'material' });
  assert.equal(r.strength, 'material'); assert.equal(r.mix, 'material');
  for (const k of ['style', 'style_ref_amt', 'drift', 'drift_prompt', 'inspword']) assert.ok(!(k in r), k);
});

test('every control named is on the panel, and every reason is there in German', () => {
  const page = readFileSync(new URL('../../static/index.html', import.meta.url), 'utf8');
  const de = JSON.parse(readFileSync(new URL('../../static/i18n/de.json', import.meta.url), 'utf8'));
  const keys = new Set(['off', 'material'].flatMap(ai => Object.keys(reasons({ ai, input: true }))));
  for (const k of keys) assert.ok(page.includes(`id="${k}"`), k);
  for (const t of Object.values(WHY).flat().filter(Boolean)) assert.ok(t in de, t);
});

test('the shadow patterns are the depth light\'s: greyed while it is off, with the reason (#354)', () => {
  assert.deepEqual(reasons({ ...all, light: false }), { depth_gobo: 'light', depth_gobo_look: 'light' });
  assert.deepEqual(reasons({ ...all, light: true }), {});
  assert.ok(!('depth_gobo' in reasons(all)), 'not told: nothing greyed');
  assert.equal(reasons({ ...all, ai: 'off', light: false }).depth_gobo, 'light', 'whatever the AI does');
  assert.ok(WHY.light[0] && WHY.light[1].includes('depth light'));
});
