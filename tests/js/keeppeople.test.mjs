// #380: the persons of the input stay as it shows them (static/keeppeople.js) – no browser, no Vision: the answers are
// made up here, the pictures are names.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const K = createRequire(import.meta.url)('../../static/keeppeople.js');
const page = readFileSync(new URL('../../static/index.html', import.meta.url), 'utf8');
const out = readFileSync(new URL('../../static/output.html', import.meta.url), 'utf8');

function keeper(answer, opts = {}) {
  let now = 0, made = 0;
  const drawn = [], asked = [], put = [], closed = [];
  const canvas = () => ({ width: 0, height: 0, getContext: () => ({ drawImage: (...a) => drawn.push(a) }) });
  const bitmap = async b => { const bmp = { width: 96, height: 54, of: typeof b === 'string' ? b : 'frame', id: ++made, close() { closed.push(this.id); } }; return bmp; };
  const fetch = async (to, o) => { asked.push([to, o.body]); const r = await answer(asked.length); return r; };
  const k = K.create({ fetch, canvas, bitmap, blob: async c => `jpeg ${c.width}x${c.height}`, now: () => now, put: p => put.push(p), ...opts });
  return { k, drawn, asked, put, closed, go: ms => { now += ms; }, settle: () => new Promise(r => setTimeout(r, 0)) };
}
const ok = () => ({ status: 200, ok: true, blob: async () => 'mask' });
const nobody = () => ({ status: 204, ok: true });
const cam = { id: 'cam', el: 'video', w: 1280, h: 720 };
const settle = async () => { for (let i = 0; i < 6; i++) await new Promise(r => setTimeout(r, 0)); };

test('the very picture that was outlined goes with its mask, laid as the stage lays its input', async () => {
  const t = keeper(ok);
  t.k.step(cam, 896, 512); await settle();
  assert.equal(t.asked.length, 1);
  assert.equal(t.asked[0][0], '/depth/people');
  assert.equal(t.asked[0][1], 'jpeg 512x293', 'Vision gets it small');
  const [el, x, y, w, h] = t.drawn[0];
  assert.equal(el, 'video'); assert.equal(y, 0); assert.ok(Math.abs(h - 512) < 1e-6 && Math.abs(w - 1280 * 512 / 720) < 1e-6 && Math.abs(x + (w - 896) / 2) < 1e-6);
  const p = t.put.filter(Boolean)[0];
  assert.equal(p.frame.of, 'frame'); assert.equal(p.mask.of, 'mask'); assert.equal(p.maskBlob, 'mask'); assert.equal(p.n, 1);
  assert.equal(t.k.state, 'works');
});

test('one question at a time, not more often than EVERY', async () => {
  let open = null;
  const t = keeper(() => new Promise(r => { open = r; }));
  t.k.step(cam, 896, 512); t.k.step(cam, 896, 512); await settle();
  assert.equal(t.asked.length, 1, 'busy: no second question');
  open(ok()); await settle();
  t.go(K.EVERY / 2); t.k.step(cam, 896, 512); await settle();
  assert.equal(t.asked.length, 1, 'too soon');
  t.go(K.EVERY); t.k.step(cam, 896, 512); await settle();
  assert.equal(t.asked.length, 2);
});

test('the persons fade in and out, a person missed once stays a moment', async () => {
  let answer = ok;
  const t = keeper(() => answer());
  assert.equal(t.k.view(0.1, 1), null, 'nothing before the first mask');
  t.k.step(cam, 896, 512); await settle();
  const first = t.k.view(K.FADE / 2, 1);
  assert.ok(first && Math.abs(first.k - 0.5) < 1e-6, 'fades in');
  assert.equal(t.k.view(K.FADE, 0.8).k, 0.8, 'then as strong as the slider');
  answer = nobody; t.go(K.EVERY); t.k.step(cam, 896, 512); await settle();
  assert.ok(t.k.pair, 'missed once: kept');
  t.go(K.HOLD + 1); t.k.step(cam, 896, 512); await settle();
  assert.equal(t.k.pair, null); assert.equal(t.put.at(-1), null);
  const going = t.k.view(K.FADE / 2, 1);
  assert.ok(going && going.k > 0 && going.k < 1, 'the last persons fade out');
  assert.equal(t.k.view(K.FADE, 1), null);
  assert.ok(t.closed.length >= 2, 'their pictures are let go');
});

test('another input: what was kept of the one before goes at once', async () => {
  const t = keeper(ok);
  t.k.step(cam, 896, 512); await settle();
  assert.ok(t.k.view(1, 1));
  t.k.step({ ...cam, id: 'clip' }, 896, 512);
  assert.equal(t.k.view(0.01, 1), null);
  t.k.off(); assert.equal(t.k.pair, null);
});

test('Dream cannot outline: it rests and says so', async () => {
  const t = keeper(() => ({ status: 503, ok: false }));
  t.k.step(cam, 896, 512); await settle();
  assert.equal(t.k.state, 'failed');
  t.go(1000); t.k.step(cam, 896, 512); await settle();
  assert.equal(t.asked.length, 1, 'rests a few seconds');
  t.go(6000); t.k.step(cam, 896, 512); await settle();
  assert.equal(t.asked.length, 2);
  const gone = keeper(() => { throw new Error('offline'); });
  gone.k.step(cam, 896, 512); await settle();
  assert.equal(gone.k.state, 'gone');
});

test('what the line says, the most basic thing first, and why the slider is greyed', () => {
  const all = { amt: 1, input: true, rests: false, webgl: true, people: 'ready', state: 'works' };
  assert.equal(K.says({ ...all, amt: 0 }), '');
  assert.equal(K.says({ ...all, input: false }), 'input');
  assert.equal(K.says({ ...all, rests: true }), 'rests');
  assert.equal(K.says({ ...all, webgl: false }), 'canvas');
  assert.equal(K.says({ ...all, people: 'none' }), 'none');
  assert.equal(K.says({ ...all, state: 'failed' }), 'failed');
  assert.equal(K.says({ ...all, state: 'nobody' }), 'nobody');
  assert.equal(K.says({ ...all, state: '' }), 'wait');
  assert.equal(K.says(all), 'works');
  assert.equal(K.resting({ input: false, webgl: true, people: 'ready' }), 'noinput');
  assert.equal(K.resting({ input: true, webgl: true, people: 'none' }), 'novision');
  assert.equal(K.resting({ input: true, webgl: false, people: 'ready' }), 'nowebgl');
  assert.equal(K.resting({ input: true, webgl: true, people: 'off' }), null);
});

test('the stage hands the persons to its chain, the output windows and Syphon; the autopilot never sets it', () => {
  assert.match(page, /<input type="range" id="keep_people"/);
  assert.match(page, /keep_people: 'keep_people'/);
  assert.match(page, /keepStep\(dt0\);[^\n]*\n\s*view\.draw\(/);
  assert.match(page, /\{"people": \{"f": /);
  assert.match(out, /view\.people\(/);
  const director = readFileSync(new URL('../../static/director.js', import.meta.url), 'utf8');
  assert.ok(!/keep_people/.test(director), 'the director plans nothing with it');
  const ap = page.slice(page.indexOf('function apDirect'), page.indexOf('function apDirect') + 20000);
  assert.ok(!/keep_people/.test(ap));
});

test('a window opened later hears how much is kept: told once a second while it acts, not only at a change', () => {
  const step = page.slice(page.indexOf('function keepStep('), page.indexOf('function keepStep(') + 1200);
  assert.match(step, /k !== keepOut\.k/, 'at a change');
  assert.match(step, /k && now - \(keepOut\.toldAt \|\| 0\) > 1000/, 'and again every second while k > 0');
  assert.match(step, /keepOut\.toldAt = now/);
  assert.match(out, /if \('keep' in m\)/, 'the output window takes it whenever it comes');
});

