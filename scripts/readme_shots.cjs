// Takes the pictures of the README (#190) from a running Dream in a fresh sandbox HOME – never from your own Dream
// (its settings, devices, paths and pictures would show): no QR codes (they carry keys), no real addresses, neutral
// prompts only – never a scene, archetype or picture of your own. Runs without a GPU too (on the CPU a picture takes
// about a minute). Usage (Dream running with --lan on PORT/HTTPS; HOST any address of this machine but 127.0.0.1,
// e.g. 127.0.0.2):
//   DREAM_STATE=<sandbox>/.local/state/dream HOST=127.0.0.2 PORT=7870 HTTPS=7444 node scripts/readme_shots.cjs <playwright> <out dir> [what]
// what: art,panel,console,control,eyes (default all). "art" paints the six pictures of the README's top with Dream's
// own picture maker (/make, SD-Turbo); the stage then dreams from one of them (input "Picture").
// Afterwards: dreams.png and the screenshots → docs/images/*.webp (the panel and the new panel at 1200×750).
const { chromium } = require(process.argv[2]);
const fs = require('fs'), path = require('path');
const OUT = process.argv[3], ST = process.env.DREAM_STATE, HOST = process.env.HOST || '127.0.0.2';
const PORT = process.env.PORT || 7860, HTTPS = process.env.HTTPS || 7443;
const WHAT = (process.argv[4] || 'art,panel,console,control,eyes').split(',');
const key = n => fs.readFileSync(path.join(ST, n), 'utf8').trim();
const C = key('control-token'), E = key('eyes-token');
const ART = [
  ['a glowing jellyfish nebula drifting through a violet ocean, bioluminescent, iridescent, intricate detail, soft light', 7],
  ['an ancient temple of crystal lotus flowers at dusk, golden light, mist, intricate, dreamy oil painting', 42],
  ['a cosmic koi fish swimming through swirling galaxies, ink and watercolour, gold leaf, intricate', 42],
  ['a forest of glowing mushrooms under an aurora, bioluminescent spores, cinematic, magical, detailed', 42],
  ['a giant clockwork whale flying over a sea of clouds at sunset, surreal, dreamy, highly detailed', 42],
  ['a psychedelic kaleidoscope of glowing fractal flowers, vivid neon colors, intricate, dreamy', 42],
];
const START = 1;    // the stage dreams from this picture of ART
const art = (i) => path.join(OUT, `art-${i}.jpg`);

// one picture from Dream's picture maker (Node 22 has WebSocket built in)
// (the server may close the line right after the picture, before "done": the picture is what counts)
const make = (prompt, seed, file) => new Promise((ok, fail) => {
  let got = false;
  const w = new WebSocket(`ws://127.0.0.1:${PORT}/make`); w.binaryType = 'arraybuffer';
  w.onopen = () => w.send(JSON.stringify({ kind: 'img', prompt, model: 'sd-turbo', w: 768, h: 432, seed }));
  w.onmessage = (m) => {
    if (typeof m.data !== 'string') { fs.writeFileSync(file, Buffer.from(m.data)); got = true; return; }
    const d = JSON.parse(m.data);
    if (d.error) fail(new Error(d.error));
  };
  w.onclose = () => (got ? ok() : fail(new Error(`no picture for: ${prompt}`)));
});
const set = (p, msg, role = 'stage') => p.evaluate(([m, r]) => new Promise(done => {
  const w = new WebSocket(`ws://${location.host}/ctl?role=${r}`);
  w.onopen = () => { w.send(JSON.stringify(m)); setTimeout(() => { w.close(); done(); }, 500); };
}), [msg, role]);

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  if (WHAT.includes('art')) {
    for (let i = 0; i < ART.length; i++) await make(ART[i][0], ART[i][1], art(i));
    // the six as one picture, 3 × 2
    const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1548, height: 582 } });
    const img = (i) => `data:image/jpeg;base64,${fs.readFileSync(art(i)).toString('base64')}`;
    await p.setContent(`<body style="margin:0;background:#11111b;display:grid;grid-template-columns:repeat(3,512px);gap:6px">${
      ART.map((_, i) => `<img src="${img(i)}" style="width:512px;height:288px;display:block">`).join('')}</body>`);
    await p.screenshot({ path: path.join(OUT, 'dreams.png') }); await b.close();
  }
  const b = await chromium.launch({ args: ['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream', '--no-proxy-server'] });
  for (const lang of ['en', 'de']) {
    const ctx = async (o = {}) => {
      const c = await b.newContext({ deviceScaleFactor: 1, ignoreHTTPSErrors: true, permissions: ['camera'], ...o });
      await c.addInitScript(l => { try { localStorage.setItem('dream-lang', l); } catch (e) {} }, lang);
      await c.addCookies([`http://127.0.0.1:${PORT}`, `http://${HOST}:${PORT}`, `https://${HOST}:${HTTPS}`].map(url => ({ name: 'dream-lang', value: lang, url })));
      return c.newPage();
    };
    const hideQr = p => p.evaluate(() => { document.body.classList.remove('show-qr'); document.querySelectorAll('img[src*="qr.svg"]').forEach(i => i.removeAttribute('src')); });
    // the panel is the stage: it dreams from a neutral picture of ART (the load numbers depend on the machine: hidden)
    const panel = await ctx({ viewport: { width: 1600, height: 1000 } });
    await panel.goto(`http://127.0.0.1:${PORT}/`); await panel.waitForTimeout(3000);
    await set(panel, { set: { prompt: ART[START][0], playlist: '', auto: false, fx: '', world_auto: 0, aspect: 'wide', strength: 0.3, mix: 0.2, zoom: 0.004, rot: 0.1, hue: 0 } });
    if (fs.existsSync(art(START))) await panel.setInputFiles('#imgfile', art(START));
    if (WHAT.includes('panel')) {
      await panel.waitForTimeout(150000); await hideQr(panel);
      await panel.evaluate(() => { document.getElementById('stats').style.display = 'none'; document.getElementById('status').style.visibility = 'hidden'; });
      await panel.screenshot({ path: path.join(OUT, `panel-${lang}.png`) });
    }
    if (WHAT.includes('console')) {      // the new panel, opened from the stage (only then it shows the picture)
      const [con] = await Promise.all([panel.waitForEvent('popup'), panel.click('#consolebtn')]);
      await con.setViewportSize({ width: 1600, height: 1000 }); await con.waitForTimeout(90000); await hideQr(con);
      for (const f of con.frames()) await f.evaluate(() => { const h = document.getElementById('hint'); if (h) h.style.display = 'none'; }).catch(() => {});
      await con.screenshot({ path: path.join(OUT, `console-${lang}.png`) }); await con.close();
    }
    if (WHAT.includes('control')) {      // Dream Control on a phone
      const phone = await ctx({ viewport: { width: 390, height: 844 } });
      await phone.goto(`http://${HOST}:${PORT}/control?k=${C}`); await phone.waitForTimeout(6000); await hideQr(phone);
      await phone.screenshot({ path: path.join(OUT, `control-${lang}.png`) }); await phone.context().close();
    }
    if (WHAT.includes('eyes')) {         // Dreamy Eyes, and their trance (sent as Dream Control does)
      const eyes = await ctx({ viewport: { width: 844, height: 390 } });
      await eyes.goto(`https://${HOST}:${HTTPS}/eyes?k=${E}`); await eyes.click('#go'); await eyes.waitForTimeout(8000);
      await eyes.screenshot({ path: path.join(OUT, `eyes-${lang}.png`) });
      await set(panel, { eyes_trance: true }, 'remote'); await eyes.waitForTimeout(9000);
      await eyes.screenshot({ path: path.join(OUT, `trance-${lang}.png`) }); await eyes.context().close();
    }
    await panel.context().close();
  }
  await b.close(); process.exit(0);
})().catch(e => { console.error(e); process.exit(1); });
