// #256: Dream Control (static/remote.html) is drawn from the settings table – and does what it did before. This test is
// the page's Dream: it serves the real page with its modules, speaks /ctl by hand (the greeting of a guest and of Dream
// Control: role, state, the settings' schema, playlists, cameras, movement sets), and the probe
// (tests/js/remote-probe.js) walks every control a person sees: what it is, what one touch sends, what it shows when
// Dream says a value. tests/js/remote-before.json is that report of the page before #256 (written with WRITE=1 on the
// old page); the page now must match it, apart from the differences named below with their reason.
// Run: node --test tests/js/remote.test.mjs   (CHROME_BIN names the browser; KEEP=1 leaves the page open to look at)
import test from 'node:test';
import assert from 'node:assert/strict';
import http from 'node:http';
import os from 'node:os';
import path from 'node:path';
import { spawn, spawnSync } from 'node:child_process';
import { existsSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { ROOT, findChrome, wsAccept, wsFrame } from './browser.mjs';

const HERE = path.join(ROOT, 'tests', 'js');
const BEFORE = path.join(HERE, 'remote-before.json');
const TYPES = { '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.html': 'text/html', '.json': 'application/json', '.svg': 'image/svg+xml', '.png': 'image/png' };
const chrome = findChrome();

// the settings table as the server has it (settings.py needs no package)
const py = spawnSync('python3', ['-c', 'import json, settings; print(json.dumps({"state": settings.DEFAULT_STATE, "schema": settings.page_schema()}))'], { cwd: ROOT, encoding: 'utf8' });
const TABLE = py.status === 0 ? JSON.parse(py.stdout) : null;
const CAN = {
  guest: ['ctl', 'state', 'set:guest', 'view'],
  control: ['beat', 'control', 'ctl', 'eyes', 'faces', 'feed', 'names', 'pair_eyes', 'render', 'set:all', 'state', 'take_over', 'view'],
};
// what Dream says after the touches: every control must show it
const SAID = { strength: 0.62, mix: 0.5, zoom: -0.01, rot: 1.5, hue: 7, drift: 0.25, smooth: 0.6, sens: 1.4, master: 0.4,
  motion_sens: 2, auto_level: 0.9, auto: true, auto_media: false, auto_cam: true, auto_flow: true, drift_prompt: false,
  music_patterns: false, music_drop: false, syphon: true, shuffle: true, interval: 90, beat_snap: 'phrase', music_pattern: 'Flow',
  model: 'sdxl-turbo', quality: 3, size: 768, aspect: 'wide', mode: 'img', music: 'mic', backend: 'cloud', cloud_bridge: false,
  running: false, clutch: true, claude: false, words_local: true, prompt: 'a lighthouse at night', playlist: 'Fire', cam_device: 'Cam B', dance_set: 'mine' };

function remote(role) {
  return new Promise((resolve, reject) => {
    const profile = mkdtempSync(path.join(os.tmpdir(), 'dream-remote-'));
    const socks = [];
    let browser = null;
    const server = http.createServer((req, res) => {
      if (req.method === 'POST' && req.url === '/result') {
        let body = '';
        req.on('data', d => { body += d; });
        req.on('end', () => { res.end('ok'); if (!process.env.KEEP) finish(); try { resolve(JSON.parse(body)); } catch (e) { reject(e); } });
        return;
      }
      const url = req.url.split('?')[0];
      if (url === '/probe-config') { res.writeHead(200, { 'Content-Type': 'application/json' }); res.end(JSON.stringify({ as: role, schema: TABLE.state, said: SAID })); return; }
      if (url === '/remote') {
        res.writeHead(200, { 'Content-Type': 'text/html' });
        res.end(readFileSync(path.join(ROOT, 'static', 'remote.html'), 'utf8').replace('<head>', '<head><script src="/tests/remote-probe.js"></script>'));
        return;
      }
      if (url === '/remote-info' || url === '/cloud') { res.writeHead(200, { 'Content-Type': 'application/json' }); res.end(url === '/cloud' ? '{"state":"off"}' : '{}'); return; }
      const file = url === '/tests/remote-probe.js' ? path.join(HERE, 'remote-probe.js')
        : /^\/static\/[\w./-]+$/.test(url) && !url.includes('..') ? path.join(ROOT, url.slice(1)) : '';
      if (!file || !existsSync(file)) { res.writeHead(404); res.end(); return; }
      res.writeHead(200, { 'Content-Type': TYPES[path.extname(file)] || 'application/octet-stream' });
      res.end(readFileSync(file));
    });
    server.on('upgrade', (req, socket) => {
      if (!req.url.startsWith('/ctl')) { socket.destroy(); return; }
      wsAccept(req, socket);
      socks.push(socket);
      const say = msg => socket.write(wsFrame(JSON.stringify(msg)));
      say({ role, can_take: false, can: CAN[role] });
      say({ dance: { slots: { sets: ['standard', 'mine'], use: 'standard' }, lab: {} } });
      say({ state: { ...TABLE.state, playlist: '' }, playlists: ['Fire', 'Water'], gallery: [], cams: ['Cam A', 'Cam B'], lan: true,
        schema: TABLE.schema, worlds: ['classic', 'ink'] });
    });
    const timer = process.env.KEEP ? null : setTimeout(() => { finish(); reject(new Error('no report from the browser within 90 s')); }, 90000);
    function finish() {
      clearTimeout(timer);
      for (const s of socks) s.destroy();
      server.close(); server.closeAllConnections();
      if (browser) { browser.once('exit', () => { try { rmSync(profile, { recursive: true, force: true, maxRetries: 10, retryDelay: 200 }); } catch (e) { /* stays in the temp folder */ } }); browser.kill(); }
    }
    server.listen(0, '127.0.0.1', () => {
      const url = `http://127.0.0.1:${server.address().port}/remote`;
      if (process.env.KEEP) console.log(`open ${url} – Ctrl-C ends`);
      browser = spawn(chrome, [...(process.env.KEEP ? [] : ['--headless=new']), '--no-sandbox', '--no-first-run', '--no-default-browser-check', '--disable-gpu',
        '--lang=en', '--accept-lang=en', '--force-device-scale-factor=1', '--window-size=500,900', `--user-data-dir=${profile}`, url], { stdio: 'ignore' });
      browser.once('error', e => { finish(); reject(e); });
    });
  });
}

const reports = {};
async function report(role) {
  if (!reports[role]) reports[role] = await remote(role);
  assert.ok(!reports[role].error, reports[role].error);
  return reports[role];
}

test('the probe of the page before #256 is kept (WRITE=1 writes it anew)', { skip: !chrome || !TABLE || !process.env.WRITE }, async () => {
  writeFileSync(BEFORE, JSON.stringify({ guest: await report('guest'), control: await report('control') }, null, 1) + '\n');
});

// what the page before #256 did, and what is allowed to differ now (each with its reason)
const OLD = existsSync(BEFORE) ? JSON.parse(readFileSync(BEFORE, 'utf8')) : null;
const RANDOM = new Set(['seed']);                      // "🎲 New seed" sends a random number, before and now
const pressed = shows => {                             // a button: pressed or not, and its words (before: the class "on")
  if (typeof shows !== 'string' || !shows.includes('|')) return shows;
  const [p, text] = shows.split('|');
  return (p === 'true' || p === 'on') + '|' + text;
};
const id = c => `${c.key}${c.value == null ? '' : '=' + c.value}`;

for (const role of ['guest', 'control']) {
  test(`${role}: the same controls as before #256, each with its label, nothing a ${role} may not change`, { skip: !chrome || !TABLE || !OLD || !!process.env.WRITE }, async () => {
    const r = await report(role);
    assert.deepEqual(r.errors, [], 'the page runs without an error');
    assert.deepEqual([...new Set(r.controls.map(id))].sort(), [...new Set(OLD[role].controls.map(id))].sort());
    for (const c of r.controls) {
      assert.ok(c.label && c.label.length > 1, `${id(c)} has a label`);   // never a control without one
      const e = TABLE.schema[c.key];
      if (role === 'guest') assert.ok(e.guest === true || (Array.isArray(e.guest) && (c.value == null || e.guest.includes(c.value))), `a guest sees ${id(c)}`);
      if (c.type === 'range') assert.deepEqual([+c.min, +c.max, +c.step], [e.lo, e.hi, e.step], `${c.key}: the range of settings.py`);
      if (c.tag === 'select' && e.names && !e.listed) assert.deepEqual(c.options, e.names.map(n => String(n[0])), `${c.key}: the values of settings.py`);
    }
  });

  test(`${role}: one touch of each control sends what it sent before #256`, { skip: !chrome || !TABLE || !OLD || !!process.env.WRITE }, async () => {
    const r = await report(role), was = new Map(OLD[role].touched.map(t => [id(t), t.sends]));
    assert.equal(r.touched.length, OLD[role].touched.length);
    for (const t of r.touched) {
      const before = was.get(id(t));
      assert.ok(before, `${id(t)} was there before`);
      assert.deepEqual(t.sends.map(Object.keys), before.map(Object.keys), id(t));
      if (RANDOM.has(t.key)) continue;
      // a number goes as a number now (before, "Liveliness" and "Smoothing" went as text, and the server made a number of it)
      const same = (a, b) => (typeof a === 'number' || typeof b === 'number' ? +a === +b : a === b);
      t.sends.forEach((m, i) => { for (const k of Object.keys(m)) assert.ok(same(m[k], before[i][k]), `${id(t)}: ${JSON.stringify(m)} – before ${JSON.stringify(before[i])}`); });
    }
  });

  test(`${role}: every control shows what Dream says, as before #256`, { skip: !chrome || !TABLE || !OLD || !!process.env.WRITE }, async () => {
    const r = await report(role), was = new Map(OLD[role].shown.map(t => [id(t), pressed(t.shows)]));
    for (const t of r.shown) assert.equal(pressed(t.shows), was.get(id(t)), id(t));
    assert.equal(new Set(r.shown.map(id)).size, new Set(OLD[role].shown.map(id)).size);
  });
}
