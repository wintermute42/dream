// #355: a new motif shows in "Dream only" (static/keyframe.js) – when the stage asks for a key picture, and how much of
// the next inputs it is. No browser, no pictures: only the decisions the stage makes with it.
// Run: node --test tests/js/keyframe.test.mjs   (the CI runs it too)
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { test } from 'node:test';

const K = createRequire(import.meta.url)('../../static/keyframe.js');
// the stage's watcher runs four times a second
function run(kf, motif, from, to, on = true) { for (let t = from; t <= to; t += 250) kf.watch(motif, t, on); }

test('the first motif is no change: no key picture at the start', () => {
  const kf = K.create();
  run(kf, 'a quiet forest', 0, 5000);
  assert.equal(kf.due('a quiet forest'), false);
  assert.equal(kf.state, '');
});

test('a new motif asks for one key picture once it stands; typing is one change', () => {
  const kf = K.create();
  run(kf, 'forest', 0, 1000);
  // typed letter by letter, a letter every 200 ms: nothing until the typing has stopped
  const word = 'amethyst cave';
  for (let i = 1; i <= word.length; i++) { kf.watch(word.slice(0, i), 1000 + i * 200, true); assert.equal(kf.state, '', `asked while typing (${i})`); }
  const typed = 1000 + word.length * 200;
  run(kf, word, typed, typed + K.CALM_MS + 250);
  assert.ok(kf.due(word), 'the motif stands: a key picture is due');
  assert.equal(kf.due('forest'), false, 'only for the motif now');
  kf.asked(word);
  assert.equal(kf.due(word), false, 'asked once');
  run(kf, word, typed + 2000, typed + 6000);
  assert.equal(kf.due(word), false, 'and only once');
});

test('only in "Dream only" with the AI painting', () => {
  const kf = K.create();
  run(kf, 'forest', 0, 1000, false);
  run(kf, 'aurora', 1250, 4000, false);
  assert.equal(kf.due('aurora'), false, 'camera, picture, video or the AI off: nothing');
  // asked, then the input changes: the key picture that comes is dropped
  const kf2 = K.create();
  run(kf2, 'forest', 0, 1000); run(kf2, 'aurora', 1250, 3000);
  kf2.asked('aurora');
  kf2.watch('aurora', 3250, false);
  assert.equal(kf2.arrived('aurora'), false);
});

test('a key picture that comes for an old motif is dropped', () => {
  const kf = K.create();
  run(kf, 'forest', 0, 1000); run(kf, 'fog', 1250, 3000);
  kf.asked('fog');
  kf.watch('polar light', 3100, true);              // the next scene came while it was on its way
  assert.equal(kf.arrived('fog'), false);
  assert.equal(kf.start(3200, 3), false, 'nothing to blend');
  run(kf, 'polar light', 3250, 5000);
  assert.ok(kf.due('polar light'), 'the new motif gets its own');
});

test('the key picture rises and falls in the inputs over the prompt\'s fade, never a cut', () => {
  const kf = K.create();
  run(kf, 'forest', 0, 1000); run(kf, 'fog', 1250, 3000);
  kf.asked('fog');
  assert.ok(kf.arrived('fog'));
  assert.equal(kf.share(3000), 0, 'nothing before it starts (it waits for the beat)');
  assert.ok(kf.start(4000, 3));
  let prev = 0, top = 0;
  for (let t = 4000; t <= 7000; t += 50) {
    const k = kf.share(t);
    assert.ok(k >= 0 && k <= K.PEAK + 1e-9);
    assert.ok(Math.abs(k - prev) < 0.06, `a jump at ${t}: ${prev} → ${k}`);
    top = Math.max(top, k); prev = k;
  }
  assert.ok(top > K.PEAK - 0.01, 'at its height it leads the input');
  assert.equal(kf.done(6900), false);
  assert.ok(kf.done(7000), 'over after the fade');
  assert.equal(kf.share(7100), 0);
  // a journey's long fade is bounded, a cut (no fade) still blends
  const span = secs => { const k = K.create(); run(k, 'a', 0, 1000); run(k, 'b', 1250, 3000); k.asked('b'); k.arrived('b'); k.start(0, secs); let t = 0; while (!k.done(t)) t += 50; return t / 1000; };
  assert.equal(span(40), K.MAX_S);
  assert.equal(span(0), K.MIN_S);
});

test('a new motif during a blend lets it run until the next key picture starts', () => {
  const kf = K.create();
  run(kf, 'forest', 0, 1000); run(kf, 'fog', 1250, 3000);
  kf.asked('fog'); kf.arrived('fog'); kf.start(3000, 4);
  run(kf, 'cave', 3250, 4500);
  assert.ok(kf.share(4500) > 0.3, 'the blend of fog goes on');
  kf.asked('cave'); kf.arrived('cave');
  assert.ok(kf.start(4600, 3), 'the new one takes over');
  assert.ok(kf.share(4600) < 0.01, 'from the beginning of its own rise');
  kf.cancel();
  assert.equal(kf.share(5000), 0, 'a fresh start forgets it');
});

// acceptance 2026-12-21: between two motifs "Dream only" drifted into abstract shapes – the same motif is refreshed
test('the same motif is refreshed now and then, gentler than a new one', () => {
  const kf = K.create(), m = 'a phoenix';
  let t = 1000;
  const run = (until, on = true) => { for (; t < until; t += 250) kf.watch(m, t, on); };
  run(1000 + K.REFRESH_MS - 500);
  assert.equal(kf.due(m), false, 'not before its time');
  run(1000 + K.REFRESH_MS + 300);
  assert.equal(kf.due(m), true, 'after about REFRESH_MS: a key picture of the same motif');
  kf.asked(m); assert.equal(kf.arrived(m), true);
  assert.equal(kf.start(t, 0.5), true);
  const peak = Math.max(...Array.from({ length: 41 }, (_, i) => kf.share(t + i * K.REFRESH_S * 25)));
  assert.ok(Math.abs(peak - K.REFRESH_PEAK) < 0.01 && peak < K.PEAK, `gentler: ${peak}`);
  assert.equal(kf.share(t + K.REFRESH_S * 1000 * 0.25) > 0, true, 'and slower than the shortest fade');
  const t0 = t;
  run(t0 + K.REFRESH_S * 1000 + 250); assert.equal(kf.done(t), true);
  run(t0 + K.REFRESH_MS - 500); assert.equal(kf.due(m), false, 'the next one counts from this one');
  run(t0 + K.REFRESH_MS + 300); assert.equal(kf.due(m), true);
  // another input in between: it starts counting anew when "Dream only" comes back
  const k2 = K.create(); let u = 0;
  for (; u < 5000; u += 250) k2.watch(m, u, true);
  for (; u < 5000 + K.REFRESH_MS; u += 250) k2.watch(m, u, false);
  k2.watch(m, u, true); assert.equal(k2.due(m), false);
});

test('#367: a key picture of the same motif can be asked for at once – one at a time, gentle like a refresh', () => {
  const kf = K.create(), m = 'a quiet harbour';
  assert.equal(kf.again(500), false, 'no motif seen yet');
  run(kf, m, 1000, 3000);
  assert.equal(kf.due(m), false);
  assert.equal(kf.again(3000), true);
  assert.equal(kf.due(m), true);
  assert.equal(kf.again(3100), false, 'it is wanted already');
  kf.asked(m); assert.equal(kf.arrived(m), true); assert.equal(kf.start(3500, 6), true);
  assert.equal(kf.again(3600), false, 'not while one is laid in');
  const peak = Math.max(...Array.from({ length: 41 }, (_, i) => kf.share(3500 + i * K.REFRESH_S * 25)));
  assert.ok(Math.abs(peak - K.REFRESH_PEAK) < 0.01);
  // the motif just changed: its own key picture comes anyway
  const k2 = K.create(); run(k2, 'one', 0, 2000); k2.watch('two', 2250, true);
  assert.equal(k2.again(2300), false);
});

test('#364: a held motif is refreshed sooner and stronger', () => {
  const first = hold => { const kf = K.create(); kf.hold(hold); kf.watch('m', 0, true);
    for (let t = 250; t < 40000; t += 250) { kf.watch('m', t, true); if (kf.due('m')) { kf.asked('m'); kf.arrived('m'); kf.start(t, 3); return { t, share: kf.share(t + 2000) }; } }
    return null; };
  const loose = first(0), firm = first(1);
  assert.ok(loose && firm && firm.t < loose.t - 5000, `firm ${firm && firm.t} before loose ${loose && loose.t}`);
  assert.ok(firm.share > loose.share, 'and more of the input');
});
