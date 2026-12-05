// #291: the rules of the new panel (static/consolecore.js) – main sliders, effect groups, inspirations, who plays.
import test from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const C = require('../../static/consolecore.js');

test('the folded fine settings show what stands away from home', () => {
  const homes = { playlist: '', style: '', edges: false, drift_prompt: true }, schema = { smooth: { d: 0.3 }, edges_scale: { d: 0.8, needs: 'edges' } };
  const keys = ['playlist', 'style', 'edges', 'edges_scale', 'drift_prompt', 'smooth', 'unknown'];
  assert.deepEqual(C.fineAway(keys, { playlist: '', style: '', edges: false, edges_scale: 1.2, drift_prompt: true, smooth: 0.3 }, homes, schema), [],
    'at home – and a strength whose switch is off does not count');
  assert.deepEqual(C.fineAway(keys, { playlist: 'city', style: 'pixel', edges: true, edges_scale: 1.2, drift_prompt: false, smooth: 0.5, unknown: 1 }, homes, schema),
    ['playlist', 'style', 'edges', 'edges_scale', 'drift_prompt', 'smooth']);
  assert.equal(C.fineText('Smoothing – against flicker', '0.5'), 'Smoothing: 0.5');
  assert.equal(C.fineText('Dream share (how much flows)', ''), 'Dream share');
  assert.equal(C.fineText('Style model', 'Pixel art'), 'Style model: Pixel art');
});

test('the main sliders: ten, fixed, each with the setting it moves today – or none yet', () => {
  assert.deepEqual(C.MAIN.map(s => s.id), ['room', 'me', 'aura', 'live', 'share', 'turn', 'zoom', 'colour', 'fx', 'bright']);
  assert.deepEqual(Object.fromEntries(C.MAIN.map(s => [s.id, s.key])),
    { room: 'strength', me: null, aura: null, live: 'drift', share: 'mix', turn: 'rot', zoom: 'zoom', colour: 'hue', fx: 'fx_amt', bright: 'master' });
  const by = id => C.MAIN.find(s => s.id === id);
  assert.equal(C.sliderActive(by('room'), { mode: 'dream' }), true);
  for (const mode of ['dream', 'cam']) {
    assert.equal(C.sliderActive(by('me'), { mode }), false, 'no setting yet: inactive, with or without the camera');
    assert.equal(C.sliderActive(by('aura'), { mode }), false);
  }
  // a camera slider with a setting would act only with the camera as the input
  assert.equal(C.sliderActive({ key: 'x', cam: true }, { mode: 'dream' }), false);
  assert.equal(C.sliderActive({ key: 'x', cam: true }, { mode: 'cam' }), true);
  const r = { lo: -0.04, hi: 0.06 };
  assert.equal(C.share(-0.04, r), 0); assert.equal(C.share(0.06, r), 1); assert.equal(C.share(9, r), 1);
  assert.ok(Math.abs(C.value(C.share(0.01, r), r) - 0.01) < 1e-12);
});

test('effect groups: a tile switches its group, at most three groups at once – the oldest goes', () => {
  assert.equal(C.ALL_FX.length, 12);
  let fx = '';
  fx = C.toggleGroup(fx, 'symmetry'); assert.equal(fx, 'kaleido');
  fx = C.toggleGroup(fx, 'space', { space: 'waves' }); assert.equal(fx, 'kaleido+waves', 'the chosen effect of a group');
  fx = C.toggleGroup(fx, 'afterglow'); assert.deepEqual(C.groupsOn(fx), ['symmetry', 'space', 'afterglow']);
  fx = C.toggleGroup(fx, 'colour');
  assert.deepEqual(C.groupsOn(fx), ['space', 'afterglow', 'colour'], 'the fourth pushes out the oldest');
  fx = C.toggleGroup(fx, 'space'); assert.deepEqual(C.groupsOn(fx), ['afterglow', 'colour'], 'on → off: all its effects go');
  assert.equal(C.toggleGroup('kaleido', 'nonsense'), 'kaleido');
  assert.equal(C.toggleGroup('kaleido+evil', 'nonsense'), 'kaleido', 'unknown effects never travel on');
});

test('single effects: alike ones one at a time, still at most three groups', () => {
  assert.equal(C.toggleEffect('kaleido', 'mandala'), 'mandala');
  assert.equal(C.toggleEffect('pixel+rgb', 'raster'), 'rgb+raster');
  assert.equal(C.toggleEffect('rgb', 'glitch'), 'rgb+glitch', 'two of the glitch group that are not alike');
  assert.deepEqual(C.groupsOn(C.toggleEffect('kaleido+tunnel+trails', 'hue')), ['space', 'afterglow', 'colour']);
  assert.equal(C.toggleEffect('kaleido+tunnel', 'tunnel'), 'kaleido');
  assert.equal(C.toggleEffect('kaleido', 'nope'), 'kaleido');
});

test('an inspiration pad shows the sign of a known word, ✦ for any other', () => {
  assert.equal(C.inspireIcon('Rainbow'), '🌈');
  assert.equal(C.inspireIcon('lanterns'), '✦');
  assert.equal(C.inspireIcon(null), '✦');
});

test('who plays: the hand and the autopilot by the changes Dream tells, music and body by the stage', () => {
  assert.equal(C.changedBy('remote', false), 'hand');
  assert.equal(C.changedBy('midi', true), 'hand');
  assert.equal(C.changedBy('look', true), 'hand');
  assert.equal(C.changedBy(undefined, true), 'auto');
  assert.equal(C.changedBy(undefined, false), null, 'a playlist scene without the autopilot: nobody lit');
  assert.equal(C.changedBy('drift', true), null);
  const on = { music: true, body: true, auto: true };
  let p = C.playing({ marks: { hand: 10, auto: 9.5 }, live: { music: 0.05, body: -0.5 }, players: on, now: 10.5 });
  assert.ok(p.hand > 0.6 && p.auto > 0.2 && p.music > 0.1 && p.body === 1);
  p = C.playing({ marks: { hand: 10, auto: 10 }, live: { music: 1, body: 1 }, players: {}, now: 10 });
  assert.deepEqual([p.music, p.body, p.auto], [0, 0, 0], 'a player switched off is never lit');
  assert.equal(C.playing({ marks: { hand: 1 }, now: 10 }).hand, 0, 'a change fades out');
});

test('the bars of music and body start at the hand’s value and stay on the track', () => {
  assert.deepEqual(C.bars(0.5, { music: 0.1, body: -0.3 }, { music: true, body: true }).map(b => [b.player, +b.from.toFixed(2), +b.to.toFixed(2)]),
    [['music', 0.5, 0.6], ['body', 0.3, 0.6]]);
  assert.deepEqual(C.bars(0.95, { body: 0.3 }, { body: true }).map(b => +b.to.toFixed(2)), [1]);
  assert.deepEqual(C.bars(0.5, { music: 0.3 }, { music: false }), []);
});

test('looks: changed when a value it sets moved; a name from the motif', () => {
  assert.equal(C.lookChanged({ strength: 0.5, mode: 'cam' }, { strength: 0.5, mode: 'cam', zoom: 1 }), false);
  assert.equal(C.lookChanged({ strength: 0.5 }, { strength: 0.52 }), true);
  assert.equal(C.lookChanged({ mode: 'cam' }, { mode: 'img' }), true);
  assert.equal(C.lookChanged(null, {}), false);
  assert.equal(C.lookName('deep sea jellyfish glowing softly, in soft drifting mist'), 'deep sea jellyfish');
  assert.equal(C.lookName('', 'Look 3'), 'Look 3');
});
