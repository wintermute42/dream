// Dream's stage without hurry: the stage of a running Dream is opened in a browser whose clock this script holds.
// Every frame the clock goes on by exactly 1/FPS of a second, however long the frame took – so the AI has all the
// time it needs per picture (more steps, a larger picture), nothing stutters, and every frame is kept as a file.
// The music is not played: the stage's analysers get the song's spectrum at the clock's time, computed here from the
// file, so the beat detection and the autopilot hear exactly what they would hear live.
// Usage (Dream running on PORT in a sandbox of its own, with the settings to record):
//   node scripts/slow_stage.cjs <playwright> --song song.mp3 --out frames/ [--from 0] [--to 30] [--fps 30]
//     --wait 250        real milliseconds a frame waits (the slow motion: wait × fps / 1000 times slower than live)
//     --lead 8          seconds the stage runs before the song starts (pictures come, the autopilot settles)
//     --set a=b,c=d     controls of the stage set before the start as by a hand (element id = value; a checkbox: 1 or
//                       0) – the autopilot leaves a control a hand touched alone for a minute or two
//     --reset a=b,c=d   settings (by their names) changed over the control line as Dream itself changes them, before
//                       --set: what the sandbox remembers of an earlier run goes, and no hand has touched the control
//     --eval file.js    a script run in the stage before the start (what a run needs beyond controls)
//     --plan plan.json  the song known ahead: {"breaks": [{"from": s, "to": s}], "chapters": [{…a director's chapter…}]}
//                       – the stage's beat tracker tells a break at its first second and the drop at its last, on time
//                       (its own guesses of breaks and drops are left out), and the stage's question for planned
//                       chapters (#368) is answered from the list, in order, instead of by a language model
//                       a chapter with "at" (seconds) begins there: the stage is given its title as a wish, and the
//                       question that follows gets that chapter. "cues": [{"at": s, …}] do something at a time of the
//                       song: "picture": file (the input "Picture"), "input": dream|cam|img|vid|flow, "click": selector (a
//                       visible one), "set": {id: value}, "eval": JavaScript, "pin": {id: value | "<=value" | "=value" | null} (hold it from
//                       now on, cap it, hold it and keep the music's share away from it, or let it go), "cmd": {name: arg} (a
//                       command as a control panel sends it: flash – a glow –, jolt – a small turn), "write": {file: JSON} (a file beside
//                       the plan, e.g. the one a renderer with DREAM_KEEP_FACES reads)
//     --pin id=value,…  controls held at a value before every frame, whatever the autopilot sets (id<=value: a cap;
//                       id==value: what the music and the body add to that slider stays away too). A pin is no hand:
//                       the moment it goes, the control is the autopilot's again
//     --paint ws://127.0.0.1:7861   another renderer paints: the stage's pictures and stills (/ws, /make) are asked
//                       there instead of from this Dream – a cloud worker behind dream-cloud's tunnel
//     --log file.tsv    the stage's status line, once a second of the song; --watch id,id,…: with the values of these controls
//     --size 1920x1080  the picture;  HEADED=1 a real window;  CHANNEL=chrome the installed Chrome
//   A run whose commands cannot reach the stage is worth nothing (no glow, no planned chapter – and it looks like a
//   run): it stops with exit code 3 when --reset or a cue's command finds no control line, and when the stage's own
//   control line stays down for LINE_DOWN_S seconds of the song.
//   The frames are f000000.jpg …; frame n is the song's second (from + n / fps). Cut them onto the song with ffmpeg.
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
const argv = process.argv.slice(3), opt = {};
for (let i = 0; i < argv.length; i += 2) opt[argv[i].replace(/^--/, '')] = argv[i + 1];
if (!process.argv[2] || !opt.song || !opt.out) { console.error('usage: node scripts/slow_stage.cjs <playwright> --song FILE --out FOLDER'); process.exit(2); }
const { chromium } = require(process.argv[2]);
const PORT = process.env.PORT || 7860, BASE = `http://127.0.0.1:${PORT}`;
const FPS = +opt.fps || 30, WAIT = +(opt.wait ?? 250), LEAD = +(opt.lead ?? 8), FROM = +opt.from || 0, TO = opt.to ? +opt.to : null;
const [W, H] = (opt.size || '1920x1080').split('x').map(Number), RATE = 44100;
const LINE_DOWN_S = 5;
class NoLine extends Error {}

// what the page runs before any of its own code: the held clock and the analysers that read the song
function shim(RATE, PLAN, PAINT) {
  // ----- another renderer paints (--paint): the stage's /ws and /make go there -----
  if (PAINT) {
    const Real = window.WebSocket;
    window.WebSocket = class extends Real {
      constructor(url, ...more) {
        const u = new URL(String(url), location.href);
        super(/^\/(ws|make)$/.test(u.pathname) ? PAINT.replace(/\/+$/, '') + u.pathname + u.search : url, ...more);
      }
    };
  }
  // ----- which stills the stage asks for (the log tells them: a drop's still painted ahead, a chapter's ground) -----
  {
    const Real = window.WebSocket;
    window.WebSocket = class extends Real {
      constructor(...a) { super(...a); if (/\/ctl(\?|$)/.test(this.url) && window.__slow) window.__slow.lines.push(this); }   // (the control lines: the stage's own and this script's)
      send(data) {
        if (/\/make(\?|$)/.test(this.url) && typeof data === 'string') {
          try { const m = JSON.parse(data); if (m && m.prompt && window.__slow) (window.__slow.stills = window.__slow.stills || []).push({ s: +((performance.now() - window.__slow.songAt) / 1000).toFixed(1), prompt: String(m.prompt).slice(0, 48) }); } catch (e) { /* not ours */ }
        }
        return super.send(data);
      }
    };
  }
  // ----- the song known ahead (--plan) -----
  if (PLAN) {
    const songS = t => (t - window.__slow.songAt) / 1000;
    let Beat;
    Object.defineProperty(window, 'DreamBeat', { configurable: true, get: () => Beat, set(v) {
      Beat = v;
      const proto = v.BeatTracker.prototype, push = proto.push, breaks = PLAN.breaks || [];
      const inside = s => breaks.find(b => s >= b.from && s < b.to);
      Object.defineProperty(proto, 'inBreak', { configurable: true, get() { return !!this.__planned; }, set() {} });
      proto.push = function (spec, t) {
        const evs = (push.call(this, spec, t) || []).filter(e => !['break', 'breakend', 'drop'].includes(e.type));
        const s = songS(t), b = inside(s);
        if (b && !this.__planned) { this.__planned = b; evs.push({ type: 'break' }); }
        else if (!b && this.__planned) {
          const was = this.__planned; this.__planned = null;
          evs.push({ type: 'drop', t, beat: this.beat, late: false, bars: Math.round((was.to - was.from) * 1000 / (4 * (this.period || 500))), off: 0 });
        }
        return evs;
      };
    } });
    const Real = window.WebSocket; let given = 0;
    window.WebSocket = class extends Real {
      send(data) {
        let m = null;
        if (/\/ctl(\?|$)/.test(this.url) && typeof data === 'string' && data.includes('"director"')) { try { m = JSON.parse(data); } catch (e) { m = null; } }
        const ask = m && m.director && m.director.ask;
        if (!ask) return super.send(data);
        // chapters with a time ("at", seconds of the song) are told by the song's clock, the others in order
        const all = PLAN.chapters || [], timed = all.some(c => c.at != null), s = (performance.now() - window.__slow.songAt) / 1000;
        let i = given;
        if (timed) { i = 0; all.forEach((c, k) => { if (+c.at <= Math.max(s, PLAN.from || 0) + 1) i = k; }); }
        // … and the chapter a planned drop brings goes along with the one before it: the director then knows what the
        // drop turns to, paints it ahead and cuts it in itself
        const onDrop = c => c && (PLAN.breaks || []).some(b => +b.to === +c.at);
        const plan = all.slice(i, i + (timed ? (onDrop(all[i + 1]) ? 2 : 1) : 2)); given = i + plan.length;
        window.__slow.asked = (window.__slow.asked || 0) + 1;
        setTimeout(() => this.dispatchEvent(new MessageEvent('message', { data: JSON.stringify({ director: { id: ask.id, plan, by: 'claude' } }) })), 50);
      }
    };
  }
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
    song: null, songAt: Infinity, errors: 0, pins: {}, lines: [],
    get now() { return vt; },
    // the pinned controls, held before every frame without a hand's event: the autopilot leaves a control a hand
    // touched alone for a minute – a pin is no hand, so the control is the autopilot's again the moment the pin goes.
    // `hard`: what the stage adds to that slider by itself (the music's and the body's share) stays away
    hold() {
      for (const [id, p] of Object.entries(this.pins)) {
        const el = document.getElementById(id);
        if (!el) continue;
        if (p.hard && window.DreamBridge && window.DreamBridge.console) window.DreamBridge.console.hand(id);
        if (el.type === 'checkbox') el.checked = p.value === '1';
        else if (p.cap ? +el.value > +p.value : String(el.value) !== String(p.value)) el.value = p.value;
      }
    },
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
        this.hold();                                   // (after each timer: the autopilot writes its sliders in one, the stage
      }                                                //  builds the AI's next picture in another – that one must read the pin)
      vt = end;
      this.hold();                                     // (… and before the frame is drawn)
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
  const PLAN = opt.plan ? JSON.parse(fs.readFileSync(opt.plan, 'utf8')) : null;
  if (PLAN) PLAN.from = FROM;
  await ctx.addInitScript(`(${shim})(${RATE}, ${JSON.stringify(PLAN)}, ${JSON.stringify(opt.paint || '')})`);
  const page = await ctx.newPage();
  page.on('console', m => { if (m.type() === 'error') console.error('  page:', m.text().slice(0, 300)); });
  await page.route('**/__slow_song.f32', r => r.fulfill({ body: pcm, contentType: 'application/octet-stream' }));
  await page.goto(`${BASE}/?stage=1`, { waitUntil: 'load' });
  await page.evaluate(async () => { window.__slow.song = new Float32Array(await (await fetch('/__slow_song.f32')).arrayBuffer()); });
  await page.evaluate(() => { try { window.__slow.ctl = new WebSocket(`ws://${location.host}/ctl`); window.__slow.ctl.onerror = () => {}; } catch (e) { /* no commands then */ } });
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const step = async (n = 1) => { for (let i = 0; i < n; i++) { await page.evaluate(dt => window.__slow.step(dt), 1000 / FPS); if (WAIT) await sleep(WAIT); } };
  await step(FPS);                                     // a second for the page to come up
  // --pin, and a cue's "pin": a control held in every frame, whatever the autopilot or the music does with it –
  // "id=value", "id<=value" (no higher than that), "id==value" (… and the stage adds nothing of its own to it: the
  // music's share of the zoom stays away). Held in the page (window.__slow.hold), without a hand's event.
  const pinOf = v => { v = String(v); return v.startsWith('<=') ? { value: v.slice(2), cap: true } : v.startsWith('=') ? { value: v.slice(1), hard: true } : { value: v }; };
  const pin = async (id, value) => {
    const ok = await page.evaluate(([id, p]) => {
      if (!document.getElementById(id)) return false;
      if (p) window.__slow.pins[id] = p; else delete window.__slow.pins[id];
      window.__slow.hold();
      return true;
    }, [id, value === null ? null : pinOf(value)]);
    if (!ok) throw new Error('no control ' + id);
  };
  for (const p of (opt.pin || '').split(',').filter(Boolean)) { const i = p.search(/<=|=/); await pin(p.slice(0, i), p[i] === '<' ? p.slice(i) : p.slice(i + 1)); }
  // --set, and a cue's "set": as a hand sets it (the autopilot then leaves that control alone for a minute or two)
  const set = (id, value) => page.evaluate(([id, value]) => {
    const el = document.getElementById(id);
    if (!el) throw new Error('no control ' + id);
    if (el.type === 'checkbox') { if (el.checked !== (value === '1')) el.click(); }
    else { el.value = value; el.dispatchEvent(new Event('input', { bubbles: true })); el.dispatchEvent(new Event('change', { bubbles: true })); }
  }, [id, String(value)]);
  // --reset: settings (by their names) as Dream itself changes them, over the control line – what the sandbox remembers
  // of an earlier run goes, and no hand has touched the control
  // (a line that is not open is given five real seconds, opened anew once it has closed: sockets live in real time)
  const told = async m => {
    for (let k = 0; k < 20; k++) {
      const ok = await page.evaluate(m => {
        const s = window.__slow, w = s.ctl;
        if (w && w.readyState === 1) { w.send(m); return true; }
        if (!w || w.readyState > 1) { try { s.ctl = new WebSocket(`ws://${location.host}/ctl`); s.ctl.onerror = () => {}; } catch (e) { /* tried again */ } }
        return false;
      }, JSON.stringify(m));
      if (ok) return true;
      await sleep(250);
    }
    return false;
  };
  // the stage's own control line (its planned chapters are asked over it, its state comes over it)
  const stageLine = () => page.evaluate(() => { const s = window.__slow, own = s.lines.filter(w => w !== s.ctl); return own.length ? own.some(w => w.readyState === 1) : null; });
  const typed = v => (v === 'true' ? true : v === 'false' ? false : /^-?\d+(\.\d+)?$/.test(v) ? +v : v);
  if (opt.reset) {
    const to = Object.fromEntries(opt.reset.split(',').filter(Boolean).map(p => { const i = p.indexOf('='); return [p.slice(0, i), typed(p.slice(i + 1))]; }));
    if (!await told({ set: to, auto: true })) throw new NoLine('--reset could not be sent: no control line to the stage');
    await step(4);
  }
  for (const pair of (opt.set || '').split(',').filter(Boolean)) { const [id, value] = pair.split('='); await set(id, value); await step(2); }
  // what the plan does at a time of the song: its chapters begin (a wish), its cues act
  const dropAt = at => PLAN && (PLAN.breaks || []).some(b => +b.to === +at && +b.to > FROM);   // (the drop brings that chapter itself)
  const begun = PLAN ? (PLAN.chapters || []).filter(c => c.at != null && !dropAt(c.at)).map(c => ({ at: +c.at, wish: c.title || c.motif })) : [];
  const before = begun.filter(c => c.at < FROM).pop();   // a run from the middle begins in the chapter that plays there
  const cues = PLAN ? [...(PLAN.cues || []), ...begun].filter(c => +c.at >= FROM).concat(before ? [before] : []).sort((a, b) => a.at - b.at) : [];
  const cue = async c => {
    if (c.picture) await page.setInputFiles('#imgfile', path.resolve(path.dirname(opt.plan), c.picture));
    for (const [file, value] of Object.entries(c.write || {})) fs.writeFileSync(path.resolve(path.dirname(opt.plan), file), JSON.stringify(value));
    for (const [id, value] of Object.entries(c.pin || {})) await pin(id, value);
    for (const [name, arg] of Object.entries(c.cmd || {})) {   // a command as a control panel sends it (a glow: flash, a turn: jolt)
      if (!await told({ cmd: name, arg })) throw new NoLine(`${(+c.at).toFixed(1)} s: the command ${name} could not be sent: no control line to the stage`);
    }
    if (c.input) await page.evaluate(m => document.querySelector(`#modes button[data-m="${m}"]`).click(), c.input);
    if (c.click) await page.click(c.click);
    for (const [id, value] of Object.entries(c.set || {})) await set(id, value);
    if (c.wish) await page.evaluate(t => {              // as typed into the wish field: the stage's functions are its own
      const el = document.getElementById('ap_wish'); el.value = t;
      el.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', bubbles: true }));
    }, c.wish);
    if (c.eval) await page.evaluate(c.eval);
    console.log(`  ${(+c.at).toFixed(1)} s: ${c.wish ? 'chapter ' + c.wish : c.picture ? 'picture ' + path.basename(c.picture) : c.input ? 'input ' + c.input : c.click || c.eval || JSON.stringify(c.cmd || c.set || c.pin || c.write)}`);
  };
  if (opt.eval) { await page.evaluate(fs.readFileSync(opt.eval, 'utf8')); await step(2); }
  // the song starts LEAD seconds from now, `from` seconds in: before, the stage hears what came before (or silence)
  await page.evaluate(([lead, from]) => { window.__slow.songAt = window.__slow.now + lead * 1000 - from * 1000; }, [LEAD, FROM]);
  // a run from the middle begins in the state the plan has left there: the last picture and input, what is pinned, set
  // and written by then (a command and a click are moments: they are not repeated)
  const state = { pin: {}, set: {}, write: {} };
  for (const c of PLAN ? (PLAN.cues || []).filter(c => +c.at < FROM).sort((a, b) => a.at - b.at) : []) {
    Object.assign(state.pin, c.pin); Object.assign(state.set, c.set); Object.assign(state.write, c.write);
    if (c.picture) { state.picture = c.picture; delete state.input; }
    if (c.input) state.input = c.input;
  }
  for (const [id, value] of Object.entries(state.pin)) if (value == null) delete state.pin[id];
  if (state.picture || state.input || [state.pin, state.set, state.write].some(o => Object.keys(o).length)) {
    console.log(`  the plan's state at ${FROM} s: ${JSON.stringify(state)}`);
    await cue({ at: FROM, ...state });
    await step(2);
  }
  if (before) { await cue(before); cues.splice(cues.indexOf(before), 1); }   // the lead already plays the chapter the run begins in
  await step(Math.round(LEAD * FPS));
  const total = Math.round((last - FROM) * FPS), began = Date.now();
  let down = 0;
  for (let n = 0; n < total; n++) {
    if (n % FPS === 0) {                               // once a second of the song: is the stage still on its line?
      const up = await stageLine();
      down = up === false || (up === null && PLAN && (PLAN.chapters || []).length) ? down + 1 : 0;
      if (down > LINE_DOWN_S) throw new NoLine(`${(FROM + n / FPS).toFixed(1)} s: the stage has had no control line for ${LINE_DOWN_S} s – its planned chapters and its state do not reach it`);
    }
    await page.screenshot({ path: path.join(opt.out, `f${String(n).padStart(6, '0')}.jpg`), type: 'jpeg', quality: 93 });
    await step();
    while (cues.length && cues[0].at <= FROM + n / FPS) await cue(cues.shift());
    if (opt.log && n % FPS === 0) {
      const line = await page.evaluate(watch => {
        const of = id => ((document.getElementById(id) || {}).textContent || '').replace(/\s+/g, ' ').trim();
        const input = (document.querySelector('#modes button.on') || { dataset: {} }).dataset.m || '';
        const seen = watch.map(id => { const el = document.getElementById(id); return el ? `${id}=${el.type === 'checkbox' ? +el.checked : String(el.value).slice(0, 48)}` : `${id}=?`; }).join(' ');
        const stills = window.__slow.stills || [], last = stills[stills.length - 1];
        // where the camera of the input "Picture" stands (travel.js): its place and how far it is in
        const cam = (window.DreamTravel && window.DreamTravel.stage && window.DreamTravel.stage.last) || null;
        return [of('status'), of('musicstate'), of('beatstate'), of('autostate'), input, window.__slow.asked || 0, seen, `stills=${stills.length}${last ? ` last@${last.s}: ${last.prompt}` : ''}`,
          `cam=${cam ? [cam.x, cam.y, cam.scale].map(v => (+v).toFixed(3)).join(',') : '-'}`].join('\t');
      }, (opt.watch || '').split(',').filter(Boolean));
      fs.appendFileSync(opt.log, `${(FROM + n / FPS).toFixed(1)}\t${line}\n`);
    }
    if (n % (FPS * 5) === 0) console.log(`  ${(FROM + n / FPS).toFixed(1)} s of ${last.toFixed(1)}  (${Math.round((Date.now() - began) / 1000)} s)`);
  }
  await browser.close();
  console.log(`${total} frames in ${opt.out}`);
})().catch(e => { console.error(e instanceof NoLine ? 'stopped: ' + e.message : e); process.exit(e instanceof NoLine ? 3 : 1); });
