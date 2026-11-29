// #279: the stick figure of a movement (static/dancefigure.js, .css) – one figure for the movement choice, the
// sentences, the measuring and teaching. It must show what the detection (static/dance.js) expects: a single accent as
// one fast stroke as far as the detection wants it, a rhythmic gesture in a tempo it counts, and only transform and
// opacity move. Run: node --test tests/js/dancefigure.test.mjs
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';

const req = createRequire(import.meta.url);
const F = req('../../static/dancefigure.js'), S = req('../../static/danceslots.js'), D = req('../../static/dance.js'), C = req('../../static/dancecal.js');
const css = readFileSync(new URL('../../static/dancefigure.css', import.meta.url), 'utf8').replace(/\/\*[\s\S]*?\*\//g, '');
const MOVES = [...S.BASE, ...S.ARM_BASE, ...S.ACCENTS, ...S.ARM_ACCENTS, 'g.m0a1b2c3d', 'f.f0a1b2c3d', 'hands'];

test('one figure for every movement and every step of the measuring: two arms of two parts, the right one mirrored, no text', () => {
  for (const src of [...MOVES, ...C.STEPS.map(s => C.figureKey(s.k))]) {
    const svg = F.svg(src);
    assert.match(svg, /^<svg class="dfig" data-k="[a-z]+"[^>]*aria-hidden="true"/, src);
    assert.equal((svg.match(/class="dfg-up"/g) || []).length, 2, src);
    assert.equal((svg.match(/class="dfg-fore"/g) || []).length, 2, src);
    assert.match(svg, /class="dfg-r" transform="translate\(6 -10\) scale\(-1 1\)"/, src);
    assert.ok(!/<text/.test(svg), src);
  }
  // each movement its own figure – no movement borrows another's
  const keys = MOVES.map(F.keyOf);
  assert.equal(new Set(keys).size, keys.length, keys.join(' '));
  // the generic ones: a move and a base movement of one's own, the hands; a step of the measuring has its pose
  assert.equal(F.keyOf('g.m12345678'), 'own'); assert.equal(F.keyOf('f.f12345678'), 'fader'); assert.equal(F.keyOf('nonsense'), 'hands');
  assert.equal(C.figureKey('open'), 'wide'); assert.equal(C.figureKey('result'), ''); assert.equal(C.figureKey(''), '');
  // the arm's own sensor: the stick on the wrist, only where it is what counts
  for (const src of MOVES) assert.equal(/dfg-stick/.test(F.svg(src)), ['spin', 'g.jolt'].includes(src), src);
});

// the rules of the stylesheet: selector → declarations; and the keyframes: name → [[percent, rotation (deg) | null]]
const rules = [...css.replace(/@keyframes[^{]+\{(?:[^{}]*\{[^{}]*\})*[^{}]*\}/g, '').matchAll(/([^{}]+)\{([^{}]*)\}/g)].map(m => [m[1].trim(), m[2]]);
const frames = Object.fromEntries([...css.matchAll(/@keyframes ([\w-]+) \{((?:[^{}]*\{[^{}]*\})*)[^{}]*\}/g)].map(m => [m[1],
  [...m[2].matchAll(/([^{}]+)\{([^{}]*)\}/g)].flatMap(([, at, body]) => at.split(',').map(p => [p.trim() === 'from' ? 0 : p.trim() === 'to' ? 100 : parseFloat(p), (body.match(/rotate\((-?[\d.]+)deg\)/) || [])[1] ?? null, body]))
    .map(([p, r, body]) => [p, r == null ? null : +r, body])]));
const anim = sel => { const r = rules.find(([s]) => s === sel); const m = r && r[1].match(/animation: ([\w-]+) ([\d.]+)s/); return m ? { name: m[1], secs: +m[2] } : null; };
const pose = sel => { const r = rules.find(([s]) => s === sel); const m = r && r[1].match(/transform: rotate\((-?[\d.]+)deg\)/); return m ? +m[1] : null; };

test('only transform and opacity move – and with reduced motion nothing moves, the arrows say it', () => {
  for (const [name, list] of Object.entries(frames)) for (const [, , body] of list) {
    for (const prop of body.split(';').map(d => d.split(':')[0].trim()).filter(Boolean)) assert.ok(['transform', 'opacity', 'animation-timing-function'].includes(prop), `${name}: ${prop}`);
  }
  assert.match(css, /@media \(prefers-reduced-motion: reduce\) \{\s*\.dfig \* \{ animation: none !important; \}\s*\.dfig \.dfg-sign \{ opacity: \.75; \}/);
  // every key that moves has its animation and, standing still, its arrows
  for (const k of F.KEYS) {
    if (!['calm', 'closed', 'wide', 'up'].includes(k)) assert.ok(rules.some(([s, b]) => s.startsWith(`.dfig[data-k="${k}"]`) && /animation:/.test(b)), `${k} moves`);
    if (!['calm', 'hands', 'fader'].includes(k)) assert.match(F.svg(k), /class="dfg-sign"/, k);
  }
});

// where a hand is, in shoulder widths from the middle of the shoulders (up and to the figure's outside +): the figure's
// shoulders are 12 apart, its arm two parts of 11 hanging down, turned by the upper arm's and the forearm's rotation
const SW = 12;
function hand(side, up, fore = 0) {
  const a = up * Math.PI / 180, b = (up + fore) * Math.PI / 180, x = 6 + 11 * Math.sin(a) + 11 * Math.sin(b), y = -11 * Math.cos(a) - 11 * Math.cos(b);
  return side === 'l' ? [-x / SW, y / SW] : [x / SW, y / SW];    // the right arm is the left one mirrored
}
// the start and the end of a stroke's keyframes (rest until the first held percentage, there at the second), and how long it takes
function stroke(name, secs) {
  const f = frames[name], rest = f.find(x => x[0] > 0 && x[1] === f[0][1]), end = f.find(x => x[0] > rest[0]);
  return { from: f[0][1], to: end[1], secs: (end[0] - rest[0]) / 100 * secs };
}

test('a single accent is one fast stroke, as far as the detection wants it: the throw from the hips above the shoulders, the push to one side, the flinging wide', () => {
  const T = D.TOL.normal, [throwWay, throwFast] = D.STROKE.throw, [pushWay, pushFast] = D.STROKE.push, [openWay, openFast] = D.STROKE.accordion;
  // throw: both arms the same
  const th = anim('.dfig[data-k="throw"] .dfg-up'), s = stroke(th.name, th.secs), lo = hand('l', s.from)[1], hi = hand('l', s.to)[1];
  assert.ok(lo < -1 && hi > 1, `from the hips (${lo.toFixed(2)}) to above the shoulders (${hi.toFixed(2)})`);
  assert.ok(hi - lo >= T * throwWay && (hi - lo) / s.secs >= T * throwFast && s.secs <= 0.2, `${(hi - lo).toFixed(2)} shoulder widths in ${s.secs.toFixed(2)} s`);
  assert.equal(pose('.dfig[data-k="throw"] .dfg-up'), s.to, 'standing still it shows where the throw ends');
  // push: both hands from in front of the belly to the figure's right, together
  const p = side => { const u = stroke(anim(`.dfig[data-k="push"] .dfg-${side} .dfg-up`).name, 2.2), f = stroke(anim(`.dfig[data-k="push"] .dfg-${side} .dfg-fore`).name, 2.2); return [hand(side, u.from, f.from), hand(side, u.to, f.to), u.secs]; };
  const [l0, l1, ps] = p('l'), [r0, r1] = p('r'), dl = l1[0] - l0[0], dr = r1[0] - r0[0];
  assert.ok(Math.abs(l0[0] - r0[0]) < 0.2, 'the hands start together in front');
  assert.ok(Math.min(dl, dr) >= 0.5 * (dl + dr) / 2 && (dl + dr) / 2 >= T * pushWay && (dl + dr) / 2 / ps >= T * pushFast, `the push: ${dl.toFixed(2)}, ${dr.toFixed(2)} in ${ps.toFixed(2)} s`);
  // flinging open: the hands from together to wide apart
  const fu = stroke(anim('.dfig[data-k="fling"] .dfg-up').name, 2.2), ff = stroke(anim('.dfig[data-k="fling"] .dfg-fore').name, 2.2);
  const o0 = 2 * hand('r', fu.from, ff.from)[0], o1 = 2 * hand('r', fu.to, ff.to)[0];
  assert.ok(o0 < 0.6 && o1 >= 2 && o1 - o0 >= T * openWay && (o1 - o0) / fu.secs >= T * openFast, `opening ${o0.toFixed(2)} → ${o1.toFixed(2)} in ${fu.secs.toFixed(2)} s`);
});

test('a rhythmic gesture runs in a tempo the detection counts – a circle a second at most, the wave a hundred a minute', () => {
  const circle = anim('.dfig[data-k="circle"] .dfg-r .dfg-fore'), wave = anim('.dfig[data-k="wave"] .dfg-l .dfg-up');
  assert.equal(circle.name, 'dfg-spin'); assert.ok(circle.secs >= 0.6 && circle.secs <= 1.25, `one circle in ${circle.secs} s`);
  // the wave goes there and back (alternate): one repetition is twice the animation – about a hundred a minute, well
  // inside what the detection counts (one repetition in 0.3 … 1.25 s, dance.js LAG)
  assert.ok(2 * wave.secs >= 0.45 && 2 * wave.secs <= 0.9, `a wave every ${2 * wave.secs} s`);
  assert.match(rules.find(([s]) => s === '.dfig[data-k="wave"] .dfg-r .dfg-up')[1], /alternate-reverse/, 'one arm up while the other goes down');
});
