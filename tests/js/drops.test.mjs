// #377: break and drop detection (static/beat.js) on real electronic tracks – the owner's own files, which never come
// into this repository (they are copyrighted). Skipped unless DREAM_DROP_TRACKS names a folder with:
//   <name>.mp3 (or .wav, .flac, or already decoded <name>.f32: mono float32 at 48 kHz) for every track, and
//   reference.json: { "<name>": { "bpm": 138, "breaks": [{ "start": 210.0, "drop": 240.1, "bars": 17.3 }, …] }, …,
//                     "expect": { "main": 0.55, "clean": 0.5, "early": 0.15 } }   (seconds in the track; optional goals)
// Every track runs several times (DREAM_DROP_RUNS, default 3) with slightly uneven frames, as a page does live: single
// runs vary. A main break is one of 8 bars or more; "clean" is a main drop heard without a false drop before it in the
// same break. Decoding needs ffmpeg.
// Run: DREAM_DROP_TRACKS=<folder> node --test tests/js/drops.test.mjs
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { test } from 'node:test';

const require = createRequire(import.meta.url);
const { BeatTracker } = require('../../static/beat.js');
const DIR = process.env.DREAM_DROP_TRACKS, RUNS = Math.max(1, +process.env.DREAM_DROP_RUNS || 3);
const SR = 48000, N = 2048;

function fft(re, im) {
  const n = re.length;
  for (let i = 1, j = 0; i < n; i++) {
    let bit = n >> 1; for (; j & bit; bit >>= 1) j ^= bit; j ^= bit;
    if (i < j) { [re[i], re[j]] = [re[j], re[i]]; [im[i], im[j]] = [im[j], im[i]]; }
  }
  for (let len = 2; len <= n; len <<= 1) {
    const a = -2 * Math.PI / len, wr = Math.cos(a), wi = Math.sin(a), h = len / 2;
    for (let i = 0; i < n; i += len) {
      let cr = 1, ci = 0;
      for (let k = 0; k < h; k++) {
        const vr = re[i + k + h] * cr - im[i + k + h] * ci, vi = re[i + k + h] * ci + im[i + k + h] * cr;
        re[i + k + h] = re[i + k] - vr; im[i + k + h] = im[i + k] - vi; re[i + k] += vr; im[i + k] += vi;
        const t = cr * wr - ci * wi; ci = cr * wi + ci * wr; cr = t;
      }
    }
  }
}
/** the track as mono float32 at 48 kHz */
function audioOf(name) {
  const f32 = path.join(DIR, name + '.f32');
  let file = fs.existsSync(f32) ? f32 : null;
  if (!file) {
    const src = ['.mp3', '.wav', '.flac', '.m4a'].map(e => path.join(DIR, name + e)).find(f => fs.existsSync(f));
    assert.ok(src, `no audio file for “${name}”`);
    file = path.join(os.tmpdir(), `dream-drops-${process.pid}-${Object.keys(ref).indexOf(name)}.f32`);
    execFileSync('ffmpeg', ['-loglevel', 'error', '-y', '-i', src, '-ac', '1', '-ar', String(SR), '-f', 'f32le', file]);
  }
  const buf = fs.readFileSync(file);
  if (file !== f32) fs.rmSync(file, { force: true });
  return new Float32Array(buf.buffer, buf.byteOffset, buf.length / 4);
}
/** the tracker's events for one run: an AnalyserNode stand-in (Blackman, dB), 60 frames/s with jitter */
function listen(audio, seed) {
  let s = seed >>> 0; const r = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
  const win = Float64Array.from({ length: N }, (_, i) => 0.42 - 0.5 * Math.cos(2 * Math.PI * i / N) + 0.08 * Math.cos(4 * Math.PI * i / N));
  const re = new Float64Array(N), im = new Float64Array(N), db = new Float32Array(N / 2);
  const bt = new BeatTracker({ sampleRate: SR, fftSize: N }), ev = [];
  for (let t = N / SR * 1000; t < audio.length / SR * 1000; t += 1000 / 60 + (r() - 0.5) * 3) {
    const end = Math.floor(t / 1000 * SR / 128) * 128;
    for (let i = 0; i < N; i++) { re[i] = (audio[end - N + i] || 0) * win[i]; im[i] = 0; }
    fft(re, im);
    for (let k = 0; k < N / 2; k++) db[k] = 20 * Math.log10(Math.hypot(re[k], im[k]) / N + 1e-12);
    for (const e of bt.push(db, t)) if (e.type !== 'beat') ev.push({ ...e, at: t / 1000 });
  }
  return ev;
}

const ref = DIR ? JSON.parse(fs.readFileSync(path.join(DIR, 'reference.json'), 'utf8')) : {};
const goal = { main: 0.55, clean: 0.5, early: 0.15, ...(ref.expect || {}) };
const names = Object.keys(ref).filter(k => k !== 'expect');

test('real tracks: main drops heard, on time, without false drops in the break', { skip: !DIR && 'DREAM_DROP_TRACKS is not set' }, () => {
  const tot = { main: 0, hit: 0, clean: 0, early: 0, delays: [] }, lines = [];
  for (const name of names) {
    const audio = audioOf(name), { breaks } = ref[name];
    for (let run = 1; run <= RUNS; run++) {
      const drops = listen(audio, 7 + run).filter(e => e.type === 'drop');
      for (const b of breaks.filter(x => x.bars >= 8)) {
        const hit = drops.find(d => d.at >= b.drop - 0.5 && d.at <= b.drop + 4);
        const early = drops.some(d => d.at > b.start + 0.5 && d.at < b.drop - 0.5);
        tot.main++; tot.hit += !!hit; tot.clean += !!hit && !early; tot.early += early;
        if (hit) tot.delays.push(hit.at - b.drop);
      }
    }
    lines.push(name);
  }
  const pc = x => Math.round(100 * x / tot.main);
  const med = tot.delays.sort((a, b) => a - b)[Math.floor(tot.delays.length / 2)] || 0;
  console.log(`main drops ${tot.hit}/${tot.main} (${pc(tot.hit)} %), clean ${pc(tot.clean)} %, false drop in the break ${pc(tot.early)} %, heard ${med.toFixed(2)} s after (median); ${RUNS} runs of ${names.length} tracks`);
  assert.ok(tot.main > 0, 'the reference names main breaks');
  assert.ok(tot.hit / tot.main >= goal.main, `main drops ${pc(tot.hit)} % < ${Math.round(100 * goal.main)} %`);
  assert.ok(tot.clean / tot.main >= goal.clean, `clean ${pc(tot.clean)} % < ${Math.round(100 * goal.clean)} %`);
  assert.ok(tot.early / tot.main <= goal.early, `false drops in the break ${pc(tot.early)} % > ${Math.round(100 * goal.early)} %`);
  assert.ok(med < 1, `heard on time: ${med.toFixed(2)} s`);
});
