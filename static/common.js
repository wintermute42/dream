// What the pages share (#189): the stage (index.html), the remote (remote.html), Dreamy Eyes (eyes.html), the dream
// windows and the output window. No build step, like fx.js: a page loads this file and calls DreamCommon.…; the texts
// go through T() of i18n.js, which the pages load before they call anything here.
//
//   <script src="/static/common.js" data-hide-key></script>   in the head: also takes the key out of the address
window.DreamCommon = (() => {
  'use strict';
  const $ = id => document.getElementById(id);

  // #175: the key stays in the cookie, not in the address bar, history or a shared link
  function hideKey() {
    try {
      const u = new URL(location.href);
      if (u.searchParams.has('k')) { u.searchParams.delete('k'); history.replaceState(history.state, '', u.pathname + u.search + u.hash); }
    } catch (e) { /* the address stays as it is */ }
  }
  if (document.currentScript && document.currentScript.dataset.hideKey !== undefined) hideKey();

  // a text as HTML: nothing in it is taken as markup
  const esc = t => String(t).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);

  // the playlists as options of a select, after its first option ("off"); #132: shown in the page's language
  function fillPlaylists(select, names) {
    select.innerHTML = select.options[0].outerHTML + names.map(n => `<option value="${esc(n)}">${esc(I18N.name(n))}</option>`).join('');
  }

  // #247: the picture sizes Dream has (settings.SIZES: the server turns any other number into the nearest of these) and
  // the picture built for one: the size is the height, 16:9 widens it to a multiple of 64, as the model likes it.
  // Whatever a page's list says – nothing chosen, a value it does not offer – this is always a picture with a size.
  const SIZES = [384, 512, 768, 1024], SIZE_DEFAULT = 512;
  function picSize(size, wide) {
    const want = Number.isFinite(+size) && +size > 0 ? +size : SIZE_DEFAULT;
    const h = SIZES.reduce((best, s) => Math.abs(s - want) < Math.abs(best - want) ? s : best);
    return { w: wide ? Math.round(h * 16 / 9 / 64) * 64 : h, h };
  }

  // what a device remembers about its own view (text size, open cards …): prefs('dream-ui-')('fs') reads, …('fs', 18) writes
  const prefs = prefix => (k, v) => { try { if (v === undefined) return localStorage.getItem(prefix + k); localStorage.setItem(prefix + k, v); } catch (e) { return null; } };

  // ---------- the cloud GPU ----------
  // #231: the cloud GPUs the pages offer, in this one place. Scaleway accepts no new GPU instances for the time being,
  // so its types are not offered (./dream-cloud start --type L4-1-24G still works): true shows them again.
  const SCALEWAY_OFFERED = false;
  const CLOUD_DEFAULT = 'runpod:RTX-4090';
  const cloudGpus = () => [
    [T('RunPod (Europe, own data centres)'), [['runpod:RTX-4090', T('RunPod · RTX 4090 · about $0.70/h')],
      ['runpod:RTX-5090', T('RunPod · RTX 5090 · about $1.39/h')], ['runpod:H100', T('RunPod · H100 · about $4.39/h')]]],
    [T('RunPod Community – private computers, cheaper (pictures at the outside provider)'), [
      ['runpod:RTX-4090-community', T('RunPod Community · RTX 4090 · from about $0.35/h')],
      ['runpod:RTX-5090-community', T('RunPod Community · RTX 5090 · from about $0.70/h')],
      ['runpod:H100-community', T('RunPod Community · H100 · from about $2.70/h')]]],
    ...(SCALEWAY_OFFERED ? [[T('Scaleway (Paris)'), [['L4-1-24G', T('Scaleway · L4 · about €0.79/h')],
      ['L40S-1-48G', T('Scaleway · L40S · about €1.47/h')], ['H100-1-80G', T('Scaleway · H100 · about €2.87/h')]]]] : [])];
  // the offered GPUs as the options of a select, the default chosen
  function fillGpus(select) {
    select.innerHTML = cloudGpus().map(([group, gpus]) => `<optgroup label="${esc(group)}">`
      + gpus.map(([v, text]) => `<option value="${v}">${esc(text)}</option>`).join('') + '</optgroup>').join('');
    select.value = CLOUD_DEFAULT;
  }
  // #110: if the chosen RunPod GPU is not free, the other RTX one – only with consent, its price shown first
  const CLOUD_FALLBACK = { 'runpod:RTX-4090': 'runpod:RTX-5090', 'runpod:RTX-5090': 'runpod:RTX-4090',
    'runpod:RTX-4090-community': 'runpod:RTX-5090-community', 'runpod:RTX-5090-community': 'runpod:RTX-4090-community' };
  const gpuText = v => { const o = [...document.querySelectorAll('#gpu option')].find(x => x.value === v); return o ? o.textContent : v; };
  // #135: one question before a cloud GPU starts (the page's dialog #startdlg) – with the way out (another GPU) as its
  // own button, and "Cancel" (or Esc) always means: nothing starts. Resolves to { fallback } or null.
  // say: { community, costs } – the page's own words for the note; focus: put the focus on the main button
  function askCloudStart(gpu, say, focus) {
    const alt = CLOUD_FALLBACK[gpu], d = $('startdlg');
    $('startdlg-text').textContent = T('Start the cloud GPU: {gpu}?', { gpu: gpuText(gpu) });
    $('startdlg-note').textContent = (gpu.endsWith('-community') ? say.community + ' ' : '') + say.costs;
    $('startdlg-alt').hidden = !alt;
    if (alt) $('startdlg-alt').textContent = T('Start – if not free: {gpu}', { gpu: gpuText(alt) });
    $('startdlg-only').textContent = alt ? T('Try only {gpu}', { gpu: gpuText(gpu).split(' · ').slice(0, 2).join(' · ') }) : T('Start');
    return new Promise(res => {
      const done = v => { d.close(); res(v); };
      $('startdlg-alt').onclick = () => done({ fallback: alt });
      $('startdlg-only').onclick = () => done({ fallback: '' });
      $('startdlg-cancel').onclick = () => done(null);
      d.oncancel = e => { e.preventDefault(); done(null); };     // Esc
      d.showModal();
      if (focus) (alt ? $('startdlg-alt') : $('startdlg-only')).focus();
    });
  }

  // ---------- playlists: what the server offers (the owner's own file on the Mac) ----------
  const json = body => ({ method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
  const playlists = {
    read: async name => (await fetch('/playlists/' + encodeURIComponent(name))).json(),
    // both answer { ok, r }: r is the server's answer ({ name, count } / { name, prompts } or { error })
    save: async (name, text) => { const res = await fetch('/playlists', json({ name, text })); return { ok: res.ok, r: await res.json().catch(() => ({})) }; },
    generate: async topic => { const res = await fetch('/playlists/generate', json({ topic })); return { ok: res.ok, r: await res.json().catch(() => ({})) }; },
    remove: name => fetch('/playlists/' + encodeURIComponent(name), { method: 'DELETE' }),
    // an AI playlist of this run becomes the owner's own; true when it is saved
    keep: async name => (await fetch('/playlists', json({ name, text: (await playlists.read(name)).text }))).ok,
  };

  // ---------- the gallery: feed in, save, delete – and take a deletion back for a few seconds (#142) ----------
  // say(text): the page's status line; undoBox: where "Deleted. ↶ Undo" appears; buttonClass: the page's button style;
  // fedIn: what to say when a picture was fed in (the stage says nothing: one sees it)
  function gallery({ say, undoBox, buttonClass, fedIn }) {
    let undoTimer = 0;
    function undo(j) {
      const box = undoBox; box.textContent = '';
      box.append(T(j.count === 1 ? 'Deleted.' : '{n} deleted.', { n: j.count }) + ' ');
      const b = document.createElement('button'); if (buttonClass) b.className = buttonClass; b.textContent = T('↶ Undo');
      b.onclick = async () => { clearTimeout(undoTimer); box.textContent = ''; const r = await fetch('/gallery/undo/' + j.undo, { method: 'POST' });
        if (!r.ok) say(((await r.json().catch(() => ({}))).error) || T('Did not work.')); };
      box.append(b);
      clearTimeout(undoTimer); undoTimer = setTimeout(() => { box.textContent = ''; }, (j.secs || 6) * 1000 - 300);
    }
    // only a gallery id and one of the known actions ever reach the URL
    const ACTS = { use: 1, save: 1, delete: 1, clear: 1 };
    async function act(id, what) {
      id = String(id || '');
      if (!ACTS[what] || (id && !/^[\w-]{1,64}$/.test(id))) return;
      const r = await fetch(id ? '/gallery/' + encodeURIComponent(id) + '/' + what : '/gallery/' + what, { method: 'POST' });
      const j = await r.json().catch(() => ({}));
      if (!r.ok) say(j.error || T('Did not work.'));
      else if (j.undo) undo(j);
      else if (what === 'save') say(T('Saved: {p}', { p: j.saved }));
      else if (fedIn) say(fedIn);
    }
    return { act, undo };
  }

  // ---------- a device lends its camera (#146, #156): about 12 pictures a second, 640 px wide – smooth in the Wi-Fi ----------
  // video: the element that plays the camera; socket(): the open /ctl line (or null); lent(): is the camera still lent?
  // Returns the function to call for every picture (setInterval(send, 1000 / 12)).
  function cameraSender(video, socket, lent) {
    const cv = document.createElement('canvas');
    let encoding = false;
    return function frame() {
      const ws = socket();
      if (!ws || ws.readyState !== 1 || ws.bufferedAmount > 300000 || encoding || !video.videoWidth) return;
      const W = 640, H = Math.round(W * video.videoHeight / video.videoWidth);
      if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; }
      cv.getContext('2d').drawImage(video, 0, 0, W, H);
      encoding = true;
      cv.toBlob(b => { encoding = false; const now = socket(); if (b && now && now.readyState === 1 && lent()) now.send(b); }, 'image/jpeg', 0.7);
    };
  }

  // ---------- the screen stays on: the Wake Lock API where the browser offers it (https) ----------
  // videoFallback: otherwise a tiny silent video loop, which keeps Android's screen awake as well (started by a tap).
  // Returns the function that asks for it (again): call it at the start, on a tap, when the page is shown again.
  function wakeLock(videoFallback) {
    let lock = null, vid = null;
    return async function keepAwake() {
      try { if ('wakeLock' in navigator && !lock) { lock = await navigator.wakeLock.request('screen'); lock.addEventListener('release', () => { lock = null; }); return; } } catch (e) { /* fall back */ }
      if (lock || !videoFallback) return;
      if (!vid) {
        vid = Object.assign(document.createElement('video'), { muted: true, loop: true, playsInline: true, src: '/static/awake.webm' });
        vid.setAttribute('aria-hidden', 'true');
        Object.assign(vid.style, { position: 'fixed', width: '2px', height: '2px', opacity: '0.01', left: '0', bottom: '0', pointerEvents: 'none' });
        document.body.append(vid);
      }
      vid.play().catch(() => {});
    };
  }

  // ---------- #291: inspirations – a word the dream shows clearly (static/inspire.js: at most two, a third pushes the
  // oldest out). word: the input, add: its button, list: where the words that are on show, each with ✕ to fade it out.
  // get(): the setting `inspire` now; set(v): send it. Returns show() – call it when the setting changes.
  function inspireBox({ word, add, list, get, set }) {
    const put = w => set(DreamInspire.toggle(get(), w));
    const take = () => { const w = word.value.trim(); if (!w) return; if (!DreamInspire.parse(get()).some(x => x.toLowerCase() === w.toLowerCase())) put(w); word.value = ''; show(); };
    add.onclick = take;
    word.addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); take(); } });
    let shown = null;
    function show() {
      const v = get() || '';
      if (v === shown) return;
      shown = v; list.textContent = '';
      for (const w of DreamInspire.parse(v)) {
        const b = document.createElement('button'); b.type = 'button'; b.className = 'inspchip';
        b.textContent = '✦ ' + w + ' ✕'; b.title = T('Fade out'); b.setAttribute('aria-label', T('Switch off: {x}', { x: w }));
        b.onclick = () => { put(w); show(); };
        list.append(b);
      }
    }
    show();
    return show;
  }

  return { hideKey, esc, fillPlaylists, inspireBox, SIZES, picSize, prefs, CLOUD_FALLBACK, fillGpus, askCloudStart, playlists, gallery, cameraSender, wakeLock };
})();
