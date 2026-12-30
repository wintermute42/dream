// #381: scripts/slow_stage.cjs stops a run whose commands cannot reach the stage. This test is the stage's Dream: it
// serves a page that stands for the stage and speaks /ctl (a WebSocket by hand – Node brings no server for it).
// It needs Playwright with its Chrome (DREAM_PLAYWRIGHT, or where Node finds it) and ffmpeg; without them it is skipped.
// Run: node --test tests/js/slowstage.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import http from 'node:http';
import os from 'node:os';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { createRequire } from 'node:module';
import { spawn, spawnSync } from 'node:child_process';
import { mkdtempSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url)), ROOT = path.resolve(HERE, '..', '..');
const PAGE = `<!doctype html><title>stage</title><div id="modes"></div><input id="ap_wish"><input id="mix" value="0.2">
<script>window.stageLine = new WebSocket('ws://' + location.host + '/ctl?stage=1');</script>`;

function playwright() {
  if (process.env.DREAM_PLAYWRIGHT) return process.env.DREAM_PLAYWRIGHT;
  try { return createRequire(import.meta.url).resolve('playwright'); } catch (e) { /* asked of node below */ }
  const r = spawnSync('node', ['-e', "process.stdout.write(require.resolve('playwright'))"], { encoding: 'utf8' });
  return r.status === 0 ? r.stdout.trim() : '';
}
const PW = playwright(), FFMPEG = spawnSync('ffmpeg', ['-version']).status === 0;
const skip = !PW ? 'Playwright is not installed' : !FFMPEG ? 'ffmpeg is not installed' : false;

// what a client sent in one frame (masked, text, shorter than 64 KiB)
function told(buf) {
  let len = buf[1] & 127, at = 2;
  if (len === 126) { len = buf.readUInt16BE(2); at = 4; }
  const mask = buf.subarray(at, at + 4), data = buf.subarray(at + 4, at + 4 + len);
  return Buffer.from(data.map((b, i) => b ^ mask[i % 4])).toString('utf8');
}

// the stage's Dream: `harness` and `stage` say what happens to each of the two control lines ('open', 'refuse', or
// milliseconds after which it is cut)
function dream({ harness = 'open', stage = 'open' } = {}) {
  const got = [];
  const server = http.createServer((req, res) => { res.writeHead(200, { 'content-type': 'text/html' }); res.end(PAGE); });
  server.on('upgrade', (req, socket) => {
    const how = req.url.includes('stage=1') ? stage : harness;
    if (how === 'refuse') return socket.destroy();
    const accept = createHash('sha1').update(req.headers['sec-websocket-key'] + '258EAFA5-E914-47DA-95CA-C5AB0DC85B11').digest('base64');
    socket.write(`HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: ${accept}\r\n\r\n`);
    socket.on('data', buf => { if ((buf[0] & 15) === 1) got.push(told(buf)); });
    socket.on('error', () => {});
    if (typeof how === 'number') setTimeout(() => socket.destroy(), how);
  });
  return new Promise(resolve => server.listen(0, '127.0.0.1', () => resolve({ server, got, port: server.address().port })));
}

function film(port, dir, more) {
  return new Promise(resolve => {
    const p = spawn('node', [path.join(ROOT, 'scripts', 'slow_stage.cjs'), PW, '--song', path.join(dir, 'tone.wav'), '--out', path.join(dir, 'frames'),
      '--fps', '2', '--wait', '0', '--lead', '0.5', '--size', '320x180', ...more], { env: { ...process.env, PORT: String(port) } });
    let out = '';
    p.stdout.on('data', d => { out += d; });
    p.stderr.on('data', d => { out += d; });
    p.on('close', code => resolve({ code, out, frames: readdirSync(path.join(dir, 'frames')).filter(f => f.endsWith('.jpg')).length }));
  });
}

function folder(seconds) {
  const dir = mkdtempSync(path.join(os.tmpdir(), 'slowstage-'));
  spawnSync('ffmpeg', ['-v', 'error', '-y', '-f', 'lavfi', '-i', `sine=frequency=110:duration=${seconds}`, path.join(dir, 'tone.wav')]);
  return dir;
}

test('a run whose commands reach the stage films every frame', { skip }, async () => {
  const d = await dream(), dir = folder(2);
  writeFileSync(path.join(dir, 'plan.json'), JSON.stringify({ chapters: [{ at: 0, title: 'Paper harbour', motif: 'boats of paper' }], cues: [{ at: 0.5, cmd: { flash: 0.4 } }, { at: 1, pin: { mix: '<=0.45' } }] }));
  try {
    const run = await film(d.port, dir, ['--reset', 'style=,edges=false', '--plan', path.join(dir, 'plan.json')]);
    assert.equal(run.code, 0, run.out);
    assert.equal(run.frames, 4);
    assert.deepEqual(d.got.map(m => JSON.parse(m)), [{ set: { style: '', edges: false }, auto: true }, { cmd: 'flash', arg: 0.4 }]);
  } finally { d.server.close(); rmSync(dir, { recursive: true, force: true }); }
});

test('without a control line the run stops before a frame is filmed', { skip }, async () => {
  const d = await dream({ harness: 'refuse' }), dir = folder(2);
  try {
    const run = await film(d.port, dir, ['--reset', 'style=']);
    assert.equal(run.code, 3, run.out);
    assert.match(run.out, /stopped: --reset could not be sent: no control line to the stage/);
    assert.equal(run.frames, 0);
  } finally { d.server.close(); rmSync(dir, { recursive: true, force: true }); }
});

test('a command that finds its line cut gets a new one', { skip }, async () => {
  const d = await dream({ harness: 300 }), dir = folder(2);
  writeFileSync(path.join(dir, 'plan.json'), JSON.stringify({ cues: [{ at: 1, cmd: { jolt: 0.4 } }] }));
  try {
    const run = await film(d.port, dir, ['--plan', path.join(dir, 'plan.json')]);
    assert.equal(run.code, 0, run.out);
    assert.deepEqual(d.got.map(m => JSON.parse(m)), [{ cmd: 'jolt', arg: 0.4 }]);
  } finally { d.server.close(); rmSync(dir, { recursive: true, force: true }); }
});

test('a stage that loses its own control line stops the run', { skip }, async () => {
  const d = await dream({ stage: 200 }), dir = folder(12);
  writeFileSync(path.join(dir, 'plan.json'), JSON.stringify({ chapters: [{ at: 0, title: 'Paper harbour', motif: 'boats of paper' }] }));
  try {
    const run = await film(d.port, dir, ['--plan', path.join(dir, 'plan.json')]);
    assert.equal(run.code, 3, run.out);
    assert.match(run.out, /stopped: \d+\.0 s: the stage has had no control line for 5 s/);
    assert.ok(run.frames >= 10 && run.frames < 24, `${run.frames} frames`);
  } finally { d.server.close(); rmSync(dir, { recursive: true, force: true }); }
});
