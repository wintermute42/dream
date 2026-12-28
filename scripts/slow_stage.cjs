// Dream's stage without hurry: the stage of a running Dream is opened in a browser whose clock this script holds.
// Every frame the clock goes on by exactly 1/FPS of a second, however long the frame took – so the AI has all the
// time it needs per picture (more steps, a larger picture), nothing stutters, and every frame is kept as a file.
// The music is not played: the stage's analysers get the song's spectrum at the clock's time, computed here from the
// file, so the beat detection and the autopilot hear exactly what they would hear live.
// Usage (Dream running on PORT in a sandbox of its own, with the settings to record):
//   node scripts/slow_stage.cjs <playwright> --song song.mp3 --out frames/ [--from 0] [--to 30] [--fps 30]
//     --wait 250        real milliseconds a frame waits (the slow motion: wait × fps / 1000 times slower than live)
//     --lead 8          seconds the stage runs before the song starts (pictures come, the autopilot settles)
//     --set a=b,c=d     controls of the stage set before the start (element id = value; a checkbox: 1 or 0)
//     --eval file.js    a script run in the stage before the start (what a run needs beyond controls)
//     --size 1920x1080  the picture;  HEADED=1 a real window;  CHANNEL=chrome the installed Chrome
//   The frames are f000000.jpg …; frame n is the song's second (from + n / fps). Cut them onto the song with ffmpeg.
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
const argv = process.argv.slice(3), opt = {};
for (let i = 0; i < argv.length; i += 2) opt[argv[i].replace(/^--/, '')] = argv[i + 1];
if (!process.argv[2] || !opt.song || !opt.out) { console.error('usage: node scripts/slow_stage.cjs <playwright> --song FILE --out FOLDER'); process.exit(2); }
const { chromium } = require(process.argv[2]);
const PORT = process.env.PORT || 7860, BASE = `http://127.0.0.1:${PORT}`;
const FPS = +opt.fps || 30, WAIT = +(opt.wait ?? 250), LEAD = +(opt.lead ?? 8), FROM = +opt.from || 0, TO = opt.to ? +opt.to : null;
const [W, H] = (opt.size || '1920x1080').split('x').map(Number), RATE = 44100;

// what the page runs before any of its own code: the held clock and the analysers that read the song
function shim(RATE) {
  let vt = 0, rafs = [], seq = 0;
  const timers = new Map(), t0 = Date.now();
  performance.now = () => vt;
  Date.now = () => t0 + vt;
  window.requestAnimationFrame = cb => { rafs.push([++seq, cb]); return seq; };
  window.cancelAnimationFrame = id => { rafs = rafs.filter(r => r[0] !== id); };
  const timer = (cb, ms, every, args) => { timers.set(++seq, { at: vt + Math.max(0, +ms || 0), cb, every, args }); return seq; };
  window.setTimeout = (cb, ms, ...args) => timer(cb, ms, 0, args);
  window.setInterval = (cb, ms, ...args) => timer(cb, ms, Math.max(1, +ms || 0), args);
  window.clearTimeout = window.clearInterval = id => { timers.delete(id); };
  const run = (cb, ...args) => { try { typeof cb === 'function' && cb(...args); } catch (e) { console.error('slow_stage:', e && e.stack || e); } };
  window.__slow = {
    song: null, songAt: Infinity, errors: 0,
    get now() { return vt; },
    step(dt) {                                         // the clock goes on: the timers due, then one frame of the page
      const end = vt + dt;
      for (let guard = 0; guard < 10000; guard++) {
        let next = null;
        for (const [id, t] of timers) if (t.at <= end && (!next || t.at < next[1].at)) next = [id, t];
        if (!next) break;
        const [id, t] = next;
        vt = Math.max(vt, t.at);
        if (t.every) t.at += t.every; else timers.delete(id);
        run(t.cb, ...t.args);
      }
      vt = end;
      const due = rafs; rafs = [];
      for (const [, cb] of due) run(cb, vt);
    },
  };
  // ----- the song's spectrum at the clock's time, as an AnalyserNode gives it -----
  const fft = (re, im) => {
    const n = re.length;
    for (let i = 1, j = 0; i < n; i++) {
      let bit = n >> 1;
      for (; j & bit; bit >>= 1) j ^= bit;
      j ^= bit;
      if (i < j) { [re[i], re[j]] = [re[j], re[i]]; [im[i], im[j]] = [im[j], im[i]]; }
    }
    for (let len = 2; len <= n; len <<= 1) {
      const ang = -2 * Math.PI / len, wr = Math.cos(ang), wi = Math.sin(ang);
      for (let i = 0; i < n; i += len) {
        let cr = 1, ci = 0;
        for (let k = 0; k < len / 2; k++) {
          const a = i + k, b = a + len / 2, xr = re[b] * cr - im[b] * ci, xi = re[b] * ci + im[b] * cr;
          re[b] = re[a] - xr; im[b] = im[a] - xi; re[a] += xr; im[a] += xi;
          [cr, ci] = [cr * wr - ci * wi, cr * wi + ci * wr];
        }
      }
    }
  };
  class Analyser {
    constructor() { this.fftSize = 2048; this.smoothingTimeConstant = 0.8; this.minDecibels = -100; this.maxDecibels = -30; this._s = null; this._at = -1; }
    get frequencyBinCount() { return this.fftSize / 2; }
    connect() {} disconnect() {}
    _mags() {
      const n = this.fftSize, half = n / 2;
      if (!this._s || this._s.length !== half) this._s = new Float32Array(half);
      if (this._at === vt) return this._s;
      this._at = vt;
      const re = new Float32Array(n), im = new Float32Array(n), song = window.__slow.song;
      const end = Math.round((vt - window.__slow.songAt) / 1000 * RATE);
      if (song && end > 0) for (let i = 0; i < n; i++) {
        const k = end - n + i, a = 2 * Math.PI * i / n;
        re[i] = (k >= 0 && k < song.length ? song[k] : 0) * (0.42 - 0.5 * Math.cos(a) + 0.08 * Math.cos(2 * a));
      }
      fft(re, im);
      const tau = this.smoothingTimeConstant;
      for (let i = 0; i < half; i++) this._s[i] = tau * this._s[i] + (1 - tau) * Math.hypot(re[i], im[i]) / n;
      return this._s;
    }
    getFloatFrequencyData(out) { const m = this._mags(); for (let i = 0; i < out.length; i++) out[i] = 20 * Math.log10(m[i] || 1e-12); }
    getByteFrequencyData(out) {
      const m = this._mags(), lo = this.minDecibels, span = this.maxDecibels - lo;
      for (let i = 0; i < out.length; i++) out[i] = Math.max(0, Math.min(255, 255 * (20 * Math.log10(m[i] || 1e-12) - lo) / span));
    }
  }
  const Real = window.AudioContext;
  if (Real) {
    window.AudioContext = class extends Real { constructor() { super({ sampleRate: RATE }); } createAnalyser() { return new Analyser(); } };
    const connect = AudioNode.prototype.connect;
    AudioNode.prototype.connect = function (to, ...rest) { return to instanceof Analyser ? to : connect.call(this, to, ...rest); };
  }
}

(async () => {
  fs.mkdirSync(opt.out, { recursive: true });
  const pcm = execFileSync('ffmpeg', ['-v', 'error', '-i', opt.song, '-ac', '1', '-ar', String(RATE), '-f', 'f32le', '-'], { maxBuffer: 1 << 30 });
  const seconds = pcm.length / 4 / RATE, last = Math.min(TO ?? seconds, seconds);
  const browser = await chromium.launch({ headless: !process.env.HEADED, channel: process.env.CHANNEL || undefined,
    args: ['--autoplay-policy=no-user-gesture-required', '--ignore-gpu-blocklist', '--enable-gpu', '--use-angle=default'] });
  const ctx = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  await ctx.addInitScript(shim, RATE);
  const page = await ctx.newPage();
  page.on('console', m => { if (m.type() === 'error') console.error('  page:', m.text().slice(0, 300)); });
  await page.route('**/__slow_song.f32', r => r.fulfill({ body: pcm, contentType: 'application/octet-stream' }));
  await page.goto(`${BASE}/?stage=1`, { waitUntil: 'load' });
  await page.evaluate(async () => { window.__slow.song = new Float32Array(await (await fetch('/__slow_song.f32')).arrayBuffer()); });
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const step = async (n = 1) => { for (let i = 0; i < n; i++) { await page.evaluate(dt => window.__slow.step(dt), 1000 / FPS); if (WAIT) await sleep(WAIT); } };
  await step(FPS);                                     // a second for the page to come up
  for (const pair of (opt.set || '').split(',').filter(Boolean)) {
    const [id, value] = pair.split('=');
    await page.evaluate(([id, value]) => {
      const el = document.getElementById(id);
      if (!el) throw new Error('no control ' + id);
      if (el.type === 'checkbox') { if (el.checked !== (value === '1')) el.click(); }
      else { el.value = value; el.dispatchEvent(new Event('input', { bubbles: true })); el.dispatchEvent(new Event('change', { bubbles: true })); }
    }, [id, value]);
    await step(2);
  }
  if (opt.eval) { await page.evaluate(fs.readFileSync(opt.eval, 'utf8')); await step(2); }
  // the song starts LEAD seconds from now, `from` seconds in: before, the stage hears what came before (or silence)
  await page.evaluate(([lead, from]) => { window.__slow.songAt = window.__slow.now + lead * 1000 - from * 1000; }, [LEAD, FROM]);
  await step(Math.round(LEAD * FPS));
  const total = Math.round((last - FROM) * FPS), began = Date.now();
  for (let n = 0; n < total; n++) {
    await page.screenshot({ path: path.join(opt.out, `f${String(n).padStart(6, '0')}.jpg`), type: 'jpeg', quality: 93 });
    await step();
    if (n % (FPS * 5) === 0) console.log(`  ${(FROM + n / FPS).toFixed(1)} s of ${last.toFixed(1)}  (${Math.round((Date.now() - began) / 1000)} s)`);
  }
  await browser.close();
  console.log(`${total} frames in ${opt.out}`);
})().catch(e => { console.error(e); process.exit(1); });
