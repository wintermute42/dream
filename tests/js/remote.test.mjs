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
  running: false, clutch: true, claude: false, prompt: 'a lighthouse at night', playlist: 'Fire', cam_device: 'Cam B', dance_set: 'mine' };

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
