// #366: the autopilot's direction – chapters, a theme with variations, contrast, the whole of Dream within liveliness.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const D = require('../../static/director.js');

// a seeded random, so a run is the same every time
const seeded = s => () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
const CAT = {
  world: ['classic', 'ink', 'glass', 'smoke'],
  layer: ['kaleido', 'mandala', 'mirror', 'tunnel', 'waves', 'feedback', 'trails', 'pixel', 'raster', 'rgb', 'glitch', 'hue'],
  body: ['stone', 'water', 'light'], light: ['wander', 'rings', 'grid', 'breathe'], style: ['watercolour', 'papercut'],
  motifs: Array.from({ length: 30 }, (_, i) => ({ text: `a quiet invented motif number ${i} with soft light and slow shapes`, list: ['One', 'Two', 'Three'][i % 3] })),
};
const make = (seed = 7) => { const d = D.create({ rnd: seeded(seed) }); d.catalog(CAT); return d; };
/** play for `mins` minutes at this liveliness, two steps a second; → every step's result */
function play(d, level, mins, from = 0) {
  const out = [];
  for (let t = from; t < from + mins * 60000; t += 500) out.push({ t, ...d.step({ now: t, level, mood: 0.5, visits: true }) });
  return out;
}
const chaptersOf = run => run.filter(r => r.fresh).map(r => r.chapter);

test('a chapter is a theme with variations: each variation changes exactly one thing', () => {
  for (const level of [0, 0.4, 1]) {
    const d = make(3);
    for (let i = 0; i < 12; i++) {
      const c = d.plan({ level });
      assert.ok(c.motif.split(' ').length >= 6);
      assert.ok(c.variations.length >= 2 && c.variations.length <= 5, 'variations: ' + c.variations.length);
      const cur = { ...c };
      for (const v of c.variations) {
        assert.ok(D.VARY.includes(v.vary));
        assert.notEqual(v.to, cur[v.vary], 'a variation changes something');
        cur[v.vary] = v.to;
        assert.ok(!(cur.body && D.ABSTRACT.includes(cur.layer)), 'never a transformed motif and an abstracting effect at once');
      }
      assert.equal(new Set(c.variations.map(v => v.vary)).size, c.variations.length, 'each variation another kind of change');
      assert.ok(c.secs >= D.SECS[0] && c.secs <= D.SECS[1]);
    }
  }
});

test('liveliness decides the means: calm has no tunnel, no glitch, no glowing colours', () => {
  const calm = chaptersOf(play(make(1), 0.1, 90));
  assert.ok(calm.length >= 10);
  for (const c of calm) {
    const all = [c, ...c.variations.reduce((a, v) => [...a, { ...a[a.length - 1], [v.vary]: v.to }], [c])];
    for (const s of all) {
      assert.ok(D.allowed('move', s.move, 0.1), s.move);
      assert.ok(D.allowed('layer', s.layer, 0.1), s.layer);
      assert.ok(D.allowed('colour', s.colour, 0.1), s.colour);
    }
  }
  const wild = chaptersOf(play(make(1), 1, 90));
  assert.ok(wild.some(c => c.move === 'tunnel' || c.variations.some(v => v.to === 'tunnel')), 'wild flies through the tunnel');
  assert.ok(wild.every(c => c.move !== 'still'), 'wild never stands');
});

test('the whole of Dream is played before anything repeats often: every world, movement and kind of chapter comes', () => {
  const run = play(make(11), 0.6, 120), cs = chaptersOf(run);
  const seen = k => new Set(cs.flatMap(c => [c[k], ...c.variations.filter(v => v.vary === k).map(v => v.to)]).filter(Boolean));
  assert.deepEqual([...seen('world')].sort(), [...CAT.world].sort());
  assert.deepEqual([...seen('body')].sort(), [...CAT.body].sort());
  assert.deepEqual([...seen('light')].sort(), [...CAT.light].sort());
  for (const m of D.MOVES.filter(m => D.allowed('move', m, 0.6))) assert.ok(seen('move').has(m), m);
  for (const l of CAT.layer.filter(l => D.allowed('layer', l, 0.6))) assert.ok(seen('layer').has(l), l);
  // contrast: two chapters in a row never share world and movement, and never the same motif
  for (let i = 1; i < cs.length; i++) {
    assert.ok(cs[i].world !== cs[i - 1].world || cs[i].move !== cs[i - 1].move, 'chapter ' + i + ' is a contrast');
    assert.notEqual(cs[i].motif, cs[i - 1].motif);
  }
  // most chapters begin clear (#364: a scene begins as a scene), yet some take the motif apart from the start
  const clear = cs.filter(c => !D.abstracting(c)).length;
  assert.ok(clear >= cs.length / 4 && clear <= cs.length * 0.9, `clear chapters: ${clear} of ${cs.length}`);
  assert.ok(new Set(cs.map(c => c.motif)).size >= Math.min(cs.length, 25), 'motifs do not repeat while there are new ones');
});

test('within a chapter only what a variation names changes, and it says what it does and what comes', () => {
  const d = make(5), run = play(d, 0.5, 30);
  let sets = 0;
  for (let i = 1; i < run.length; i++) {
    const r = run[i], keys = Object.keys(r.set);
    if (r.fresh) continue;
    if (keys.length) {
      sets++;
      assert.equal(keys.filter(k => k !== 'inspire').length, 1, 'one thing at a time: ' + keys.join());
      assert.ok(r.say.part > 1);
    }
    assert.ok(r.say.now && r.say.title, 'it always says what it does');
    assert.ok(r.say.next, 'and what comes next');
  }
  assert.ok(sets >= 10);
  const last = run[run.length - 1];
  assert.ok(last.say.part >= 1 && last.say.part <= last.say.parts);
});

test('the sliders stay in their ranges, an abstracting chapter keeps the motif under it, the arc is felt', () => {
  for (const level of [0, 0.5, 1]) {
    for (const r of play(make(9), level, 40)) {
      const t = r.targets;
      assert.ok(t.strength >= 0.22 && t.strength <= 0.7, 'strength ' + t.strength);
      assert.ok(t.zoom >= -0.04 && t.zoom <= 0.06 && Math.abs(t.rot) <= 3 && t.hue >= 0 && t.hue <= 20);
      assert.ok(t.fx_amt >= 0 && t.fx_amt <= 1 && t.body_amt >= 0 && t.body_amt <= 1 && t.depth_light <= 1);
    }
  }
  const heavy = D.targets({ move: 'drift', layer: 'kaleido', colour: 'shift' }, 1, 1), clear = D.targets({ move: 'drift', layer: '', colour: 'shift' }, 1, 1);
  assert.ok(heavy.strength < clear.strength && heavy.strength <= 0.58);
  assert.ok(D.arcAt('rise', 0.95) > D.arcAt('rise', 0.1) && D.arcAt('fall', 0.95) < D.arcAt('fall', 0.1));
  assert.ok(D.arcAt('wave', 0.5) > D.arcAt('wave', 0.05) && D.arcAt('wave', 0.5) > D.arcAt('wave', 0.98));
  assert.equal(D.targets({ move: 'still', layer: '', colour: 'calm' }, 0.5, 0.2).zoom, 0);
});

test('a chapter from elsewhere passes the gate, is played first and fitted to the liveliness', () => {
  const good = { title: 'Glass garden', why: 'a calm contrast', motif: 'a garden of glass flowers under a pale morning sky', world: 'glass', move: 'tunnel', layer: 'glitch',
    body: 'stone', light: 'rings', colour: 'vivid', arc: 'rise', secs: 9999, inspire: ['dew', 'x|y', 'third'],
    variations: [{ vary: 'world', to: 'nowhere' }, { vary: 'move', to: 'tunnel' }, { vary: 'layer', to: 'kaleido', say: 'through a kaleidoscope' }, { vary: 'colour', to: 'calm' }, { vary: 'bogus', to: 1 }] };
  const c = D.normalise(good, CAT);
  assert.equal(c.secs, 360);
  assert.equal(c.layer, '', 'a transformed motif and an abstracting effect: the effect goes');
  assert.deepEqual(c.variations.map(v => v.vary), ['colour'], 'unknown values, no change and two-at-a-time fall away');
  assert.equal(c.inspire.length, 2);
  assert.ok(!c.inspire.some(w => /[|]/.test(w)));
  assert.equal(D.normalise({ motif: 'too short' }, CAT), null);
  assert.equal(D.normalise(null, CAT), null);
  assert.equal(D.normalise({ motif: 'a garden of glass flowers under a pale sky', world: '<script>' }, CAT).world, '');
  const calm = D.fit(c, 0.1, CAT);
  assert.ok(D.allowed('move', calm.move, 0.1) && D.allowed('colour', calm.colour, 0.1));

  const d = make(2);
  play(d, 0.5, 1);
  assert.equal(d.offer([good, { motif: 'x' }], 'claude'), 1);
  d.skip(60000);
  const r = d.step({ now: 60001, level: 0.5 });
  assert.ok(r.fresh);
  assert.equal(r.say.title, 'Glass garden');
  assert.equal(r.say.by, 'claude');
  assert.equal(r.set.prompt, c.motif);
});

test('it asks for a plan only when it has none, a new section turns to the next part, the memory survives a restart', () => {
  const d = make(4);
  assert.equal(d.wants(0), false);
  const first = d.step({ now: 0, level: 0.5 });
  assert.ok(first.fresh && first.set.prompt);
  assert.equal(d.wants(1000), false);
  const dur = first.chapter.secs * 1000;
  assert.equal(d.wants(dur * 0.5), true);
  d.offer([{ motif: 'a slow river of light between dark hills at night' }], 'local');
  assert.equal(d.wants(dur * 0.5), false);
  const a = d.step({ now: 1000, level: 0.5 });
  d.turn(1500);
  const b = d.step({ now: 2000, level: 0.5 });
  assert.equal(b.say.part, a.say.part + 1);
  assert.ok(!b.fresh);

  const m = JSON.parse(JSON.stringify(d.memory())), e = D.create({ rnd: seeded(4) });
  e.catalog(CAT); e.restore(m);
  const played = first.chapter.world, next = e.plan({ level: 0.5 });
  assert.notEqual(next.world, played, 'after a restart the world just played does not come first');
  e.restore({ v: 99 }); e.restore(null);                                   // an unknown memory: ignored
});

test('a visit comes at most once per chapter and only when the stage allows it', () => {
  const run = play(make(6), 0.6, 60), cs = run.filter(r => r.fresh).length;
  const visits = run.filter(r => r.visit).length;
  assert.ok(visits >= 1 && visits <= cs, `${visits} visits in ${cs} chapters`);
  const d = make(6);
  let none = 0;
  for (let t = 0; t < 30 * 60000; t += 500) none += d.step({ now: t, level: 0.6, visits: false }).visit ? 1 : 0;
  assert.equal(none, 0);
});

test('it takes over the motif that shows, a hand\'s playlist leads the next chapters, liveliness turned far begins anew', () => {
  const d = make(8), mine = 'a red paper lantern drifting over a quiet lake at dusk';
  const r = d.step({ now: 0, level: 0.5, prompt: mine, keep: true });
  assert.equal(r.set.prompt, mine, 'the first chapter keeps what is there');
  assert.equal(r.cur.motif, mine);
  d.prefer('Two');
  const lists = [];
  for (let i = 1; i <= 5; i++) { d.skip(i * 1000); const c = d.step({ now: i * 1000 + 1, level: 0.5 }).chapter; lists.push(c.list); }
  assert.deepEqual(lists.slice(0, 3), ['Two', 'Two', 'Two'], 'three chapters from the chosen list: ' + lists.join());
  assert.notEqual(lists[3], 'Two', 'then the others have their turn again');

  // wild chapter, then liveliness goes to calm: what calm does not have ends the chapter
  const w = make(12);
  let t = 0, res = w.step({ now: t, level: 1 });
  while (D.allowed('move', res.cur.move, 0.05) && D.allowed('layer', res.cur.layer, 0.05) && D.allowed('colour', res.cur.colour, 0.05)) { w.skip(t += 1000); res = w.step({ now: t += 1, level: 1 }); }
  const calm = w.step({ now: t + 500, level: 0.05 });
  assert.ok(calm.fresh, 'a new chapter');
  assert.ok(D.allowed('move', calm.cur.move, 0.05) && D.allowed('layer', calm.cur.layer, 0.05) && D.allowed('colour', calm.cur.colour, 0.05));
});

test('every movement of the camera moves it its own way: the journey and the tunnel are the fastest', () => {
  const zoom = move => D.targets({ move, layer: '', body: '', light: '', colour: 'shift' }, 0.8, 0.8).zoom;
  assert.ok(zoom('tunnel') > zoom('travel') && zoom('travel') > zoom('pull') && zoom('pull') > zoom('drift'), D.MOVES.map(zoom).join(' '));
  assert.equal(new Set(D.MOVES.map(m => JSON.stringify(D.targets({ move: m, layer: '', body: '', light: '', colour: 'shift' }, 0.8, 0.8)))).size, D.MOVES.length);
});

test('what the owner had set stays: no picture style and no inspirations are taken away that the director did not set', () => {
  const d = make(5), first = d.step({ now: 0, level: 0.5, prompt: 'an invented motif that shows right now on the stage', keep: true });
  assert.ok(!('inspire' in first.set), 'the inspirations stay');
  if (!first.chapter.style) assert.ok(!('style' in first.set), 'the picture style stays');
  // a chapter with a style sets it, the next one without takes it away again; forgotten (a hand's), it stays
  const styled = { motif: 'an invented motif of glass towers over a quiet sea', style: 'papercut', secs: 60, variations: [] };
  const plain = { motif: 'an invented motif of red dunes under a pale moon', secs: 60, variations: [] };
  const e = make(5); e.offer([styled, plain], 'test');
  assert.equal(e.step({ now: 0, level: 0.5 }).set.style, 'papercut');
  let t = 0, r; do { t += 500; r = e.step({ now: t, level: 0.5 }); } while (!r.fresh);
  assert.equal(r.set.style, '', 'its own style goes with its chapter');
  // a hand moved it: the chapter takes its own up again, and a chapter without one leaves the hand's
  const f = make(5); f.offer([styled, plain], 'test'); f.step({ now: 0, level: 0.5 }); f.forget('style');
  assert.equal(f.step({ now: 500, level: 0.5 }).set.style, 'papercut');
  t = 500; do { t += 500; r = f.step({ now: t, level: 0.5 }); } while (!r.fresh);
  f.forget('style');
  assert.ok(!('style' in f.step({ now: t + 500, level: 0.5 }).set));
  // switched off and on: everything is told again
  const g = make(5); g.step({ now: 0, level: 0.5 }); g.reset();
  assert.ok('prompt' in g.step({ now: 500, level: 0.5 }).set);
});

test('a playlist chosen by hand leads at once, also when the next chapter was already planned', () => {
  const d = make(9);
  let t = 0, r; do { t += 500; r = d.step({ now: t, level: 0.5 }); } while (r.progress < 0.7);   // the next chapter is planned
  assert.ok(d.played().next);
  d.prefer('Two'); d.skip(t);
  r = d.step({ now: t + 500, level: 0.5 });
  assert.ok(r.fresh && CAT.motifs.some(m => m.list === 'Two' && m.text === r.chapter.motif), r.chapter.motif);
});

test('fitted to another liveliness a chapter still has one thing at a time', () => {
  for (const layer of D.ABSTRACT.concat('trails', 'waves', 'hue')) for (const L of [0, 0.3, 0.5, 0.7, 0.9, 1]) {
    const c = D.fit({ motif: 'm', move: 'drift', colour: 'shift', layer, body: 'stone', variations: [{ vary: 'layer', to: 'glitch' }, { vary: 'layer', to: 'trails' }] }, L, CAT);
    const cur = { ...c };
    assert.ok(!(cur.body && D.ABSTRACT.includes(cur.layer)), `${layer} at ${L}: ${cur.layer}`);
    for (const v of c.variations) { cur[v.vary] = v.to; assert.ok(!(cur.body && D.ABSTRACT.includes(cur.layer)), `${layer} at ${L}: variation ${v.to}`); }
  }
});

test('#367: what the look at the picture advises acts for the rest of the chapter, in bounds, and says when nothing is left', () => {
  const ch = { motif: 'an invented motif of a lighthouse above slow grey waves', move: 'still', layer: 'kaleido', colour: 'calm', secs: 120, variations: [] };
  const d = make(4); d.offer([ch], 'test');
  const at = t => d.step({ now: t, level: 0.3, mood: 0.5 });
  const base = at(0);
  assert.equal(base.cur.layer, 'kaleido');
  // the effect goes (and stays away for this chapter), then nothing of the kind is left
  assert.equal(d.sees('less_layer'), true); assert.equal(at(500).cur.layer, '');
  assert.equal(d.sees('less_layer'), false);
  // more and less transformation: a step at a time, never beyond the bound
  const s0 = at(1000).targets.strength;
  assert.equal(d.sees('more_strength'), true); const s1 = at(1500).targets.strength; assert.ok(s1 > s0);
  assert.equal(d.sees('more_strength'), true); assert.equal(d.sees('more_strength'), false, 'the bound');
  for (let i = 0; i < 4; i++) d.sees('less_strength');
  assert.equal(d.sees('less_strength'), false);
  assert.ok(at(2000).targets.strength < s0 && at(2000).targets.strength >= 0.22);
  // the camera stood: it moves now, whatever the chapter said
  assert.equal(at(2500).targets.zoom, 0);
  assert.equal(d.sees('more_move'), true); assert.ok(at(3000).targets.zoom > 0 && at(3000).targets.drift >= 0.7);
  assert.equal(d.sees('more_move'), true); assert.equal(d.sees('more_move'), false);
  // unknown advice and the stage's own ("key") change nothing here
  assert.equal(d.sees('key'), false); assert.equal(d.sees('dance'), false);
  // a new chapter begins without what was taken away
  assert.equal(d.sees('new_chapter'), true);
  const next = at(3500);
  assert.ok(next.fresh);
  const plain = D.targets(next.cur, 0.5, 0.5, 1), biased = D.targets(next.cur, 0.5, 0.5, 1, { strength: 0.14, move: 1 });
  assert.ok(biased.strength >= plain.strength && Math.abs(biased.zoom) >= Math.abs(plain.zoom));
  // a transformed motif goes when the picture is too dark, then more transformation helps
  const e = make(4); e.offer([{ ...ch, layer: '', body: 'stone' }], 'test'); e.step({ now: 0, level: 0.3 });
  assert.equal(e.sees('brighter'), true); assert.equal(e.step({ now: 500, level: 0.3 }).cur.body, '');
  assert.equal(e.sees('brighter'), true); assert.equal(e.sees('brighter'), true); assert.equal(e.sees('brighter'), false);
});

test('#368: it remembers the last chapters for whoever plans the next ones, and plays a plan from elsewhere first', () => {
  const d = make(6);
  let t = 0; const seen = [];
  for (; seen.length < 14; t += 500) { const r = d.step({ now: t, level: 0.6 }); if (r.fresh) seen.push(r.chapter.title); }
  const h = d.history();
  assert.equal(h.length, 12, 'the last twelve');
  assert.deepEqual(h.map(c => c.title), seen.slice(-12));
  assert.deepEqual(Object.keys(h[0]).sort(), ['body', 'layer', 'move', 'title', 'world']);
  // a plan with a value this stage does not have and a body with an abstracting layer: repaired at the gate
  assert.equal(d.offer([{ title: 'Glass', why: 'an idea', motif: 'an invented motif of glass towers over a quiet sea', world: 'nowhere', body: 'stone', layer: 'kaleido', variations: [{ vary: 'layer', to: 'glitch', say: 'x' }] }, { motif: 'short' }], 'claude'), 1);
  let r; do { t += 500; r = d.step({ now: t, level: 0.6 }); } while (!r.fresh);
  assert.equal(r.say.by, 'claude'); assert.equal(r.say.why, 'an idea'); assert.equal(r.chapter.world, ''); assert.equal(r.chapter.layer, '');
  assert.equal(r.chapter.variations.length, 0);
});

test('#369: the music inspires – its motifs, moves and lights come more often than not, within the liveliness', () => {
  const d = make(9);
  const music = { motifs: ['a night highway of light', 'a tunnel of patterns'], palette: ['electric blue', 'neon pink'], moves: ['tunnel', 'push'], layers: ['kaleido'], light: ['rings'] };
  let t = 0, tunes = 0, moves = 0, n = 0, calmTunnel = 0;
  for (; n < 30; t += 500) { const r = d.step({ now: t, level: 0.8, music }); if (r.fresh) { n++; if (/highway|tunnel of patterns/.test(r.chapter.motif)) tunes++; if (music.moves.includes(r.chapter.move)) moves++; } }
  assert.ok(tunes >= 5 && tunes <= 25, 'some chapters paint the music, not all: ' + tunes);
  assert.ok(moves >= 15, 'the music\'s moves lead: ' + moves);
  const calm = make(9);
  for (n = 0, t = 0; n < 20; t += 500) { const r = calm.step({ now: t, level: 0.1, music }); if (r.fresh) { n++; if (r.chapter.move === 'tunnel') calmTunnel++; } }
  assert.equal(calmTunnel, 0, 'a calm autopilot flies through no tunnel, whatever the music');
});

test('#364: the rules paint scenes in changing picture languages, and hold a clear scene firmer than an ornament', () => {
  const d = make(4);
  const motifs = new Set(), holds = { clear: [], hard: [] };
  let t = 0, n = 0;
  for (; n < 40; t += 500) {
    const r = d.step({ now: t, level: 0.5 });
    if (r.fresh) { n++; motifs.add(r.chapter.motif); }
    if (!r.cur.layer && !r.cur.body) holds.clear.push(r.hold); else if (D.abstracting && ['kaleido', 'mandala', 'tunnel'].includes(r.cur.layer)) holds.hard.push(r.hold);
  }
  assert.ok(motifs.size >= 36, 'hardly a motif twice in forty chapters: ' + motifs.size);
  const scenes = [...motifs].filter(m => /,/.test(m) && m.split(' ').length >= 10);
  assert.ok(scenes.length >= 12, 'many are a scene with its picture language: ' + scenes.length);
  assert.ok(Math.min(...holds.clear) > 0.8, 'a clear scene is held');
  if (holds.hard.length) assert.ok(Math.max(...holds.hard) < 0.3, 'an ornament may wander');
});

test('#370: a wish goes first – before what waits and before a chapter already taken as the next', () => {
  const d = make(3);
  const ch = t => ({ title: t, why: '', motif: `${t} standing in a wide field under a grey sky`, variations: [{ vary: 'colour', to: 'vivid', say: 'x' }] });
  let t = 0; d.step({ now: t, level: 0.5 });
  assert.equal(d.offer([ch('Early one'), ch('Early two')], 'claude'), 2);
  for (; t < 400000; t += 500) { const r = d.step({ now: t, level: 0.5 }); if (r.progress > 0.7) break; }   // the next one is taken
  assert.equal(d.offer([ch('The wish')], 'claude', true), 1);
  assert.equal(d.offer([{ motif: 'short' }], 'claude', true), 0, 'nothing that passed: nothing changes');
  d.skip(t); let r; do { t += 500; r = d.step({ now: t, level: 0.5 }); } while (!r.fresh);
  assert.equal(r.chapter.title, 'The wish');
  d.skip(t); do { t += 500; r = d.step({ now: t, level: 0.5 }); } while (!r.fresh);
  assert.match(r.chapter.title, /Early/, 'what waited comes after it');
});

test('#371: more of this – twice per chapter, and only ever longer', () => {
  const d = make(5);
  let t = 0, r = d.step({ now: t, level: 0.5 });
  t += 2000; d.step({ now: t, level: 0.5 });
  const before = d.step({ now: t, level: 0.5 }).progress;
  assert.equal(d.again(t), true);
  assert.ok(d.step({ now: t, level: 0.5 }).progress <= before + 1e-9, 'early in the chapter nothing is cut');
  assert.equal(d.again(t), true); assert.equal(d.again(t), false);
  d.skip(t); do { t += 500; r = d.step({ now: t, level: 0.5 }); } while (!r.fresh);
  assert.equal(d.again(t), true, 'a new chapter counts anew');
});

// ---------- #374: the autopilot stages drops ----------
const firstHalf = (d, level = 0.6) => { const r = d.step({ now: 0, level, mood: 0.5 }); return r; };

test('in a break the chapter stands still: no part is used up, nothing is set, the picture thins out', () => {
  const d = make(11), level = 0.7;
  const r0 = firstHalf(d, level), dur = r0.chapter.secs * 1000 * (1.25 - 0.5 * level);
  const before = d.step({ now: 1000, level, mood: 0.5 });
  let r;
  for (let t = 1500; t <= 1500 + dur * 2; t += 500) {                       // a break twice as long as the chapter
    r = d.step({ now: t, level, mood: 0.5, brk: { k: (t - 1500) / (dur * 2) } });
    assert.equal(r.say.part, before.say.part, 'no part in the break');
    assert.ok(!r.fresh, 'no new chapter in the break');
    assert.deepEqual(r.set, {}, 'nothing new is set in the break');
  }
  for (const k of ['fx_amt', 'depth_light', 'body_amt', 'hue']) assert.ok(r.targets[k] <= before.targets[k] + 1e-9, k + ' thins out');
  assert.ok(Math.abs(r.targets.rot) <= Math.abs(before.targets.rot) + 1e-9, 'a quieter camera');
  assert.ok(r.targets.strength < before.targets.strength, 'less transformation');
  // it tightens towards the drop: the pull inwards grows with k
  const t = D.targets(r.cur, 0.5, level), early = D.sparse(t, level, 0), late = D.sparse(t, level, 1);
  assert.ok(late.zoom > early.zoom, 'the pull grows towards the drop');
  // after the break the chapter goes on where it stood
  const after = d.step({ now: 2000 + dur * 2, level, mood: 0.5 });
  assert.equal(after.say.part, before.say.part);
});

test('liveliness decides how far the break thins out: calm hardly changes anything', () => {
  const cur = { move: 'turn', layer: 'kaleido', light: 'rings', colour: 'vivid', body: '' };
  const t0 = D.targets(cur, 0.6, 0), t1 = D.targets(cur, 0.6, 1);
  const calm = D.sparse(t0, 0, 0.5), wild = D.sparse(t1, 1, 0.5);
  const kept = (s, t) => s.fx_amt / t.fx_amt;
  assert.ok(kept(calm, t0) > 0.85, 'calm: the effect almost stays ' + kept(calm, t0));
  assert.ok(kept(wild, t1) < 0.3, 'wild: the effect almost goes ' + kept(wild, t1));
});

test('a big drop brings the next part in a chapter\'s first half, the next chapter later or in its last part', () => {
  const level = 0.6;
  const d = make(5), r0 = firstHalf(d, level), n = r0.say.parts;
  assert.ok(n >= 3);
  const ahead = d.dropAhead(1000);
  assert.equal(ahead.how, 'part');
  assert.equal(d.drop(1000, { big: true }), 'part');
  const r1 = d.step({ now: 1200, level, mood: 0.5 });
  assert.equal(r1.say.part, 2); assert.ok(!r1.fresh);
  assert.equal(r1.cur.motif, ahead.motif, 'the drop brings the motif it announced');
  assert.ok(r1.peak > 0.9, 'and lifts the arc');
  // a short drop: nothing changes
  assert.equal(d.drop(1500, { big: false }), '');
  assert.equal(d.step({ now: 1700, level, mood: 0.5 }).say.part, 2);
  // the last part: the next chapter begins on the drop, with the motif painted ahead
  const e = make(6), s0 = firstHalf(e, level), dur = s0.chapter.secs * 1000 * (1.25 - 0.5 * level);
  const late = Math.floor(dur * 0.97);
  const last = e.step({ now: late, level, mood: 0.5 });
  assert.equal(last.say.part, last.say.parts);
  const want = e.dropAhead(late + 100);
  assert.equal(want.how, 'chapter');
  assert.equal(e.drop(late + 100, { big: true }), 'chapter');
  const s1 = e.step({ now: late + 300, level, mood: 0.5 });
  assert.ok(s1.fresh, 'a new chapter on the drop');
  assert.equal(s1.cur.motif, want.motif, 'the chapter painted ahead is the one that comes');
  assert.ok(s1.peak > 0.9);
  const sPeak = s1.targets.strength, s2 = e.step({ now: late + 300 + 12000, level, mood: 0.5 });
  assert.equal(s2.peak, 0, 'the peak is over after a few seconds');
  assert.ok(sPeak >= s2.targets.strength - 0.05);
});

test('what a drop will bring stays the same through the break', () => {
  const d = make(8), level = 0.8, r0 = firstHalf(d, level), dur = r0.chapter.secs * 1000 * (1.25 - 0.5 * level);
  d.step({ now: dur * 0.7, level, mood: 0.5 });
  const a = d.dropAhead(dur * 0.7 + 100);
  for (let t = dur * 0.7 + 500; t < dur * 0.7 + 40000; t += 500) d.step({ now: t, level, mood: 0.5, brk: { k: 0.5 } });
  const b = d.dropAhead(dur * 0.7 + 40000);
  assert.deepEqual(b, a);
  assert.equal(d.drop(dur * 0.7 + 40000, { big: true }), a.how);
});

test('a new section of the music turns nothing in a break', () => {
  const d = make(9), level = 0.5, r0 = firstHalf(d, level);
  d.step({ now: 500, level, mood: 0.5, brk: { k: 0 } });
  d.turn(600);
  assert.equal(d.step({ now: 1000, level, mood: 0.5, brk: { k: 0.1 } }).say.part, r0.say.part);
  d.step({ now: 1500, level, mood: 0.5 });
  d.turn(1600);
  assert.equal(d.step({ now: 2000, level, mood: 0.5 }).say.part, r0.say.part + 1);
});

test('a skip in a break still starts the next chapter; the time the autopilot was away does not stand', () => {
  const d = make(12), level = 0.5, r0 = firstHalf(d, level);
  d.step({ now: 500, level, mood: 0.5, brk: { k: 0 } });
  d.skip(900);
  assert.ok(d.step({ now: 1000, level, mood: 0.5, brk: { k: 0.1 } }).fresh, 'a hand let go of the motif: the new chapter comes');
  const e = make(13), s0 = firstHalf(e, level), dur = s0.chapter.secs * 1000 * (1.25 - 0.5 * level);
  e.step({ now: 500, level, mood: 0.5, brk: { k: 0 } });
  const back = e.step({ now: 500 + dur * 0.8, level, mood: 0.5, brk: { k: 0.5 } });   // a long gap (off, stopped)
  assert.ok(back.progress > 0.7, 'the gap is not taken back: ' + back.progress);
  assert.ok(r0.fresh);
});

test('the shadow patterns come with the calm ways of the light, never with the busy ones or without light (#354)', () => {
  const t = light => D.targets({ move: 'drift', layer: '', body: '', light, colour: 'shift' }, 0.6, 0.5).depth_gobo;
  for (const w of ['circle', 'breathe', 'water']) assert.ok(t(w) > 0.25 && t(w) <= 0.6, `${w}: ${t(w)}`);
  for (const w of ['rings', 'grid', 'waves', 'scan', '']) assert.equal(t(w), 0, w || 'no light');
});
