// #369: what kind of music is playing (static/musicdesc.js) – tempo, energy, weight, steadiness, sections and the
// character, on simulated streams of the stage's numbers (no sound). No browser.
// Run: node --test tests/js/musicdesc.test.mjs
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { test } from 'node:test';

const require = createRequire(import.meta.url);
const M = require('../../static/musicdesc.js');
const S = 1000, STEP = 250;

// a small seeded random, so every run hears the same music
function rnd(seed) { let s = seed >>> 0; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }

// plays `ms` of music into m from `from`: `kind(t, r)` gives the sample's numbers; beats add hits and beat events
function play(m, from, ms, kind, seed = 1) {
  const r = rnd(seed);
  let nextHit = from;
  for (let t = from; t < from + ms; t += STEP) {
    const s = { t, inBreak: false, dyn: 1, ...kind(t, r) };
    m.add(s);
    if (s.beating && s.period) {
      while (nextHit <= t) {
        m.event('beat', nextHit);
        m.event('hit', nextHit + (s.jitter ? (r() - 0.5) * s.jitter * s.period : 0));
        nextHit += s.period;
      }
    } else nextHit = t + STEP;
  }
  return from + ms;
}
const noise = (r, a) => (r() - 0.5) * a;
const silence = () => ({ energy: 0.002, bass: 0.001, mid: 0.001, high: 0.001, beating: false, period: 500 });
const ambient = (t, r) => ({ energy: 0.09 + noise(r, 0.01), bass: 0.12, mid: 0.1, high: 0.04 + noise(r, 0.005), beating: false, period: 500 });
const house = bpm => (t, r) => ({ energy: 0.32 + noise(r, 0.02), bass: 0.5 + noise(r, 0.05), mid: 0.3, high: 0.12, beating: true, period: 60000 / bpm });
const dnb = (t, r) => ({ energy: 0.34 + noise(r, 0.02), bass: 0.45, mid: 0.32, high: 0.14, beating: true, period: 60000 / 174 });
const broken = (t, r) => ({ energy: 0.3 + noise(r, 0.03), bass: 0.4, mid: 0.3, high: 0.12, beating: true, period: 60000 / 130 + noise(r, 60), jitter: 0.9 });

test('silence: nothing heard, no tempo, the character is silence, words say so', () => {
  const m = M.create(), t = play(m, 0, 20 * S, silence);
  const d = m.desc(t - STEP);
  assert.equal(d.heard, false); assert.equal(d.bpm, 0); assert.equal(d.tempo, 'none'); assert.equal(d.character, 'silence');
  assert.equal(M.words(d), 'silence'); assert.equal(M.legacy(d), '');
  assert.equal(m.desc(t + 10 * S).heard, false, 'no samples for a while: nothing heard either');
});

test('ambient without a beat: heard, no tempo, calm', () => {
  const m = M.create(), t = play(m, 0, 40 * S, ambient);
  const d = m.desc(t - STEP);
  assert.equal(d.heard, true); assert.equal(d.tempo, 'none'); assert.equal(d.bpm, 0);
  assert.equal(d.character, 'ambient'); assert.equal(M.legacy(d), 'calm');
  assert.match(M.words(d), /^no beat, .*feels ambient$/);
});

test('124 bpm steady with heavy bass: the tempo, steady, bassy, a driving character', () => {
  const m = M.create(), t = play(m, 0, 40 * S, house(124));
  const d = m.desc(t - STEP);
  assert.equal(d.bpm, 124); assert.equal(d.tempo, 'fast');
  assert.ok(d.steadiness > 0.8, `steady: ${d.steadiness}`);
  assert.equal(d.weight, 'balanced', 'bass against highs about 4: balanced');
  assert.ok(['driving', 'pounding'].includes(d.character), d.character);
  assert.equal(M.legacy(d), 'driving');
  assert.match(M.words(d), /^124 bpm, steady, /);
});

test('174 bpm: rush, frantic', () => {
  const m = M.create(), t = play(m, 0, 40 * S, dnb);
  const d = m.desc(t - STEP);
  assert.equal(d.bpm, 174); assert.equal(d.tempo, 'rush'); assert.equal(d.character, 'frantic');
});

test('half time: a tracked 82 bpm is read as 164, as the stage does', () => {
  const m = M.create(), t = play(m, 0, 30 * S, (t, r) => ({ ...dnb(t, r), period: 60000 / 82 }));
  assert.equal(m.desc(t - STEP).bpm, 164);
});

test('a broken rhythm: the hits fall off the grid – broken', () => {
  const m = M.create(), t = play(m, 0, 40 * S, broken, 7);
  const d = m.desc(t - STEP);
  assert.ok(d.steadiness < 0.45, `steadiness ${d.steadiness}`);
  assert.equal(d.character, 'broken'); assert.equal(M.legacy(d), 'broken');
  assert.match(M.words(d), /broken rhythm/);
});

test('a build-up with a drop: swelling while it rises, then a drop and a break are counted, the energy is high', () => {
  const m = M.create();
  let t = play(m, 0, 20 * S, (t, r) => ({ ...house(126)(t, r), energy: 0.12 + noise(r, 0.01) }));
  t = play(m, t, 30 * S, (u, r) => ({ ...house(126)(u, r), energy: 0.12 + 0.2 * (u - 20 * S) / (30 * S) + noise(r, 0.01) }));
  const up = m.desc(t - STEP);
  assert.ok(up.trend > 0.4, `rising: ${up.trend}`);
  assert.equal(up.character, 'swelling');
  assert.match(M.words(up), /and rising/);
  m.event('break', t); t = play(m, t, 4 * S, (u, r) => ({ ...house(126)(u, r), energy: 0.06, inBreak: true, beating: false }));
  m.event('drop', t); t = play(m, t, 20 * S, (u, r) => ({ ...house(126)(u, r), energy: 0.4 + noise(r, 0.02) }));
  const d = m.desc(t - STEP);
  assert.equal(d.drops, 1); assert.equal(d.breaks, 1);
  assert.equal(d.level, 'high'); assert.ok(d.dynamics > 0.4, `dynamics ${d.dynamics}`);
  assert.match(M.words(d), /one drop and one break in the last minute/);
  assert.equal(m.desc(t + 70 * S).drops, 0, 'a minute later: no longer counted');
});

test('calm turns driving: the section counts exactly once, the character follows after its hold', () => {
  const m = M.create();
  let t = play(m, 0, 60 * S, ambient);
  const a = m.desc(t - STEP);
  assert.equal(a.section, 0); assert.equal(a.character, 'ambient');
  const at = t;
  t = play(m, t, 90 * S, house(128), 3);
  const d = m.desc(t - STEP);
  assert.equal(d.section, 1, 'exactly one new section');
  assert.ok(d.sectionAt >= at + 8 * S && d.sectionAt <= at + 20 * S, `the change was found 8 s after it lasted: ${d.sectionAt - at}`);
  assert.ok(['driving', 'pounding'].includes(d.character), d.character);
  assert.equal(M.legacy(d), 'driving');
});

test('a steady track: no sections from noise; a break does not start a section', () => {
  const m = M.create();
  let t = play(m, 0, 60 * S, house(124), 5);
  m.event('break', t); t = play(m, t, 12 * S, (u, r) => ({ ...house(124)(u, r), energy: 0.08, beating: false, inBreak: true }));
  t = play(m, t, 60 * S, house(124), 6);
  const d = m.desc(t - STEP);
  assert.equal(d.section, 0); assert.equal(d.breaks, 0, 'the break was over a minute ago');
  assert.ok(['driving', 'pounding'].includes(d.character), 'the character held through the break');
});

test('a tempo change of more than 8 % that lasts is a new section; a short wobble is not', () => {
  const m = M.create();
  let t = play(m, 0, 30 * S, house(124));
  t = play(m, t, 5 * S, house(140));
  t = play(m, t, 20 * S, house(124));
  assert.equal(m.desc(t - STEP).section, 0, 'five seconds are no section');
  t = play(m, t, 30 * S, house(140));
  assert.equal(m.desc(t - STEP).section, 1);
});

test('hysteresis: a tempo around a bound does not flip the class', () => {
  const m = M.create();
  let t = play(m, 0, 20 * S, house(122));
  assert.equal(m.desc(t - STEP).tempo, 'fast');
  t = play(m, t, 20 * S, house(118.5));
  assert.equal(m.desc(t - STEP).tempo, 'fast', 'within the band: still fast');
  t = play(m, t, 20 * S, house(114));
  assert.equal(m.desc(t - STEP).tempo, 'mid');
});

test('the character does not change before it held for a while', () => {
  const m = M.create();
  let t = play(m, 0, 40 * S, house(124));
  const c = m.desc(t - STEP).character;
  t = play(m, t, 3 * S, dnb);
  assert.equal(m.desc(t - STEP).character, c, 'three seconds: still the old one');
  t = play(m, t, 20 * S, dnb);
  assert.equal(m.desc(t - STEP).character, 'frantic');
});

test('weight: bass against highs, banded', () => {
  const m = M.create();
  let t = play(m, 0, 30 * S, (u, r) => ({ ...house(110)(u, r), bass: 0.7, high: 0.08 }));
  assert.equal(m.desc(t - STEP).weight, 'bassy');
  assert.equal(m.desc(t - STEP).character, 'dark');
  t = play(m, t, 30 * S, (u, r) => ({ ...house(110)(u, r), bass: 0.2, high: 0.15 }));
  assert.equal(m.desc(t - STEP).weight, 'airy');
  assert.equal(m.desc(t - STEP).character, 'glittering');
  assert.equal(M.legacy(m.desc(t - STEP)), 'bright');
});

test('the classification covers its rules', () => {
  const c = (o) => M.classify({ heard: true, tempo: 'mid', level: 'mid', weight: 'balanced', steady: true, rising: false, ...o });
  assert.equal(M.classify({ heard: false }), 'silence');
  assert.equal(c({}), 'groovy');
  assert.equal(c({ rising: true }), 'swelling');
  assert.equal(c({ tempo: 'none', level: 'low' }), 'ambient');
  assert.equal(c({ tempo: 'none', level: 'high' }), 'flowing');
  assert.equal(c({ tempo: 'slow' }), 'flowing');
  assert.equal(c({ level: 'low' }), 'sparse');
  assert.equal(c({ tempo: 'fast' }), 'driving');
  assert.equal(c({ tempo: 'fast', weight: 'bassy', level: 'high' }), 'pounding');
  assert.equal(c({ tempo: 'rush' }), 'frantic');
  assert.equal(c({ steady: false }), 'broken');
  assert.equal(c({ weight: 'bassy' }), 'dark');
  assert.equal(c({ weight: 'airy' }), 'glittering');
});

test('moods: one per character, only the stage\'s moves, layers and lights, nothing that flashes', () => {
  const MOVES = ['still', 'drift', 'pull', 'push', 'turn', 'tunnel', 'travel'];
  const LAYERS = ['', 'kaleido', 'mandala', 'mirror', 'tunnel', 'waves', 'feedback', 'trails', 'pixel', 'raster', 'rgb', 'glitch', 'hue'];
  const LIGHT = ['circle', 'rings', 'breathe', 'scan', 'water', 'grid', 'waves'];
  assert.ok(M.CHARACTERS.length >= 10);
  for (const k of M.CHARACTERS) {
    const o = M.MOODS[k];
    assert.ok(o.palette.length >= 2, k);
    assert.ok(o.motifs.length >= 3 && o.motifs.length <= 6, k);
    assert.ok(o.moves.length && o.moves.every(x => MOVES.includes(x)), k);
    assert.ok(o.layers.length && o.layers.every(x => LAYERS.includes(x)), k);
    assert.ok(o.light.length && o.light.every(x => LIGHT.includes(x)), k);
    assert.doesNotMatch(JSON.stringify(o), /strob|flash|blink|flicker/i, k);
  }
  for (const k of ['silence', 'ambient', 'flowing', 'groovy', 'driving', 'pounding', 'frantic', 'dark', 'glittering', 'broken', 'swelling', 'sparse'])
    assert.ok(M.MOODS[k], k);
});

test('words: a short sentence a language model can read', () => {
  const d = { heard: true, bpm: 128, tempo: 'fast', energy: 0.8, trend: 0.5, weight: 'bassy', steadiness: 0.9, dynamics: 0.2, drops: 0, breaks: 2, character: 'pounding' };
  assert.equal(M.words(d), '128 bpm, steady, heavy bass, energy high and rising, two breaks in the last minute, feels pounding');
});

test('the clock going back starts over', () => {
  const m = M.create();
  play(m, 100 * S, 30 * S, house(124));
  const t = play(m, 0, 20 * S, ambient);
  const d = m.desc(t - STEP);
  assert.equal(d.tempo, 'none'); assert.equal(d.bpm, 0);
});
