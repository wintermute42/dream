(() => {
  // the page's texts come translated in TX (see js_texts in dreambook.py); {x} is filled from v
  const T = (s, v) => String((typeof TX !== 'undefined' && TX[s]) || s).replace(/\{(\w+)\}/g, (m, k) => (v && k in v ? v[k] : m));
  document.querySelector('.tolink.lang')?.addEventListener('click', ev => {
    document.cookie = 'dream-lang=' + ev.currentTarget.dataset.lang + '; path=/; max-age=31536000; samesite=lax'; location.reload(); });
  const tip = document.getElementById('tip');
  document.addEventListener('mouseover', ev => {
    const t = ev.target.closest('[data-tip]');
    if (!t) { tip.classList.remove('on'); return; }
    tip.textContent = t.dataset.tip;
    const r = t.getBoundingClientRect();
    tip.classList.add('on');
    const w = tip.offsetWidth, h = tip.offsetHeight;
    let x = Math.min(innerWidth - w - 8, Math.max(8, r.left + r.width / 2 - w / 2));
    let y = r.bottom + 8; if (y + h > innerHeight - 8) y = r.top - h - 8;
    tip.style.left = x + 'px'; tip.style.top = y + 'px';
  });
  // cards: play on hover
  document.querySelectorAll('.dream').forEach(c => {
    const v = c.querySelector('video');
    c.addEventListener('mouseenter', () => { if (!v.src) v.src = v.dataset.src; v.play().then(() => v.classList.add('playing')).catch(() => {}); });
    c.addEventListener('mouseleave', () => { v.pause(); v.classList.remove('playing'); });
  });
  // filters, kept in the address
  const chips = [...document.querySelectorAll('.fchip')];
  const want = new Set(new URLSearchParams(location.hash.slice(1)).getAll('f'));
  function apply() {
    chips.forEach(c => c.classList.toggle('on', want.has(c.dataset.f)));
    document.body.classList.toggle('early', want.has('early'));
    const tags = [...want].filter(f => f !== 'early');
    document.querySelectorAll('.dream').forEach(c => {
      const has = c.dataset.tags.split(' ');
      c.classList.toggle('hide', !tags.every(t => has.includes(t)));
    });
    document.querySelectorAll('.night').forEach(s => s.style.display =
      [...s.querySelectorAll('.dream')].some(c => getComputedStyle(c).display !== 'none') ? '' : 'none');
    let k = 0;
    document.querySelectorAll('.dream').forEach(c => {
      if (getComputedStyle(c).display === 'none') return;
      c.classList.toggle('l', k % 2 === 0); c.classList.toggle('r', k % 2 === 1); k++;
    });
    history.replaceState(null, '', want.size ? '#' + [...want].map(f => 'f=' + encodeURIComponent(f)).join('&') : location.pathname);
    // a filter without a chip of its own (from a leaf's recipe) gets one to take it away
    document.querySelectorAll('.fchip.extra').forEach(c => c.remove());
    const nav = document.querySelector('.filters');
    [...want].filter(f => !chips.some(c => c.dataset.f === f)).forEach(f => {
      const b = document.createElement('button'); b.className = 'fchip on extra'; b.dataset.tip = 'Filter aus der Rezeptur – klick: weg';
      b.textContent = f.replace(':', ' · ').replace(/_/g, ' ') + ' ×';
      b.addEventListener('click', () => { want.delete(f); apply(); }); nav?.append(b);
    });
    // the thread the leaves follow: the dreams as shown, in this order
    const seen = [...document.querySelectorAll('.dream')].filter(c => !c.classList.contains('hide') && getComputedStyle(c).display !== 'none' && getComputedStyle(c.closest('.night')).display !== 'none')
      .map(c => decodeURIComponent(c.getAttribute('href').slice(3)));
    const label = [...want].filter(f => f !== 'early').map(f => (chips.find(c => c.dataset.f === f)?.textContent || f.split(':').pop()).trim().replace(/_/g, ' ')).join(' + ');
    sessionStorage.setItem('seq', JSON.stringify({ ids: seen, label, hash: location.hash }));
  }
  chips.forEach(c => c.addEventListener('click', () => { want.has(c.dataset.f) ? want.delete(c.dataset.f) : want.add(c.dataset.f); apply(); }));
  if (chips.length) apply();
  // detail: keys, modal
  document.addEventListener('keydown', ev => {
    if (document.querySelector('dialog[open]')) return;
    if (ev.target.closest('input,textarea')) return;
    const a = document.querySelector(`[data-k="${ev.key}"]`);
    if (a) { ev.preventDefault(); a.click(); }
  });
  document.querySelectorAll('[data-open]').forEach(b => b.addEventListener('click', () => document.getElementById(b.dataset.open).showModal()));
  document.querySelectorAll('dialog').forEach(d => d.addEventListener('click', ev => { if (ev.target === d) d.close(); }));

  // player: one dream, a night, or all
  const pl = document.getElementById('player');
  if (pl) {
    const v = pl.querySelector('video'), t = pl.querySelector('.ptitle'), pn = pl.querySelector('.pn');
    let list = [], i = 0, seq = false;
    const visible = root => [...root.querySelectorAll('.dream')].filter(c => c.getClientRects().length && !c.classList.contains('hide'));
    const show = () => { const c = list[i]; v.src = c.dataset.v; v.loop = !seq; v.play().catch(() => {});
      t.textContent = c.dataset.title; t.href = c.getAttribute('href'); pn.textContent = list.length > 1 ? `${i + 1} / ${list.length}` : ''; };
    const open = (l, at, s) => { list = l; i = at; seq = s; if (!list.length) return; show(); if (!pl.open) pl.showModal(); };
    const step = d => { i = (i + d + list.length) % list.length; show(); };
    v.addEventListener('ended', () => { if (seq && i + 1 < list.length) step(1); });
    pl.querySelectorAll('[data-p]').forEach(b => b.addEventListener('click', () => step(+b.dataset.p)));
    pl.addEventListener('close', () => { v.pause(); v.removeAttribute('src'); v.load(); });
    pl.addEventListener('click', ev => { if (ev.target === pl) pl.close(); });
    pl.addEventListener('keydown', ev => { if (ev.key === 'ArrowRight') step(1); if (ev.key === 'ArrowLeft') step(-1); });
    document.querySelectorAll('.play').forEach(b => b.addEventListener('click', ev => {
      ev.preventDefault(); ev.stopPropagation(); const all = visible(document); open(all, all.indexOf(b.closest('.dream')), false); }));
    document.querySelectorAll('.nplay').forEach(b => b.addEventListener('click', () =>
      open(visible(b.classList.contains('all') ? document : b.closest('.night')), 0, true)));
  }
  // pictures large
  const zoom = document.getElementById('zoom');
  document.querySelectorAll('[data-zoom]').forEach(img => img.addEventListener('click', () => {
    zoom.querySelector('img').src = img.src; zoom.showModal(); }));
  // archetypes: changes through the page's own API
  const api = (path, body, type = 'application/json') => fetch(path, { method: 'POST', headers: { 'X-Dreambook': '1', 'Content-Type': type },
    body: type === 'application/json' ? JSON.stringify(body) : body }).then(async r => { const j = await r.json().catch(() => ({})); if (!r.ok) throw new Error(j.error || T('did not work')); return j; });
  const say = (form, text) => { const m = form.querySelector('.msg'); if (!m) return; m.textContent = text; m.style.opacity = 1; setTimeout(() => m.style.opacity = 0, 2600); };
  document.querySelectorAll('form.edit').forEach(f => {
    f.querySelectorAll('textarea').forEach(ta => { const c = ta.parentElement.querySelector('.cnt');
      const upd = () => c && (c.textContent = `${ta.value.length} / ${ta.maxLength}`); ta.addEventListener('input', upd); upd(); });
    f.addEventListener('submit', ev => { ev.preventDefault();
      const d = Object.fromEntries(new FormData(f));
      (f.hasAttribute('data-new') ? api('/api/a/new', d).then(j => location.href = '/a/' + j.key)
        : api(`/api/a/${f.dataset.key}/save`, d).then(() => say(f, '✓ gespeichert')))
        .catch(e => say(f, e.message)); });
  });
  const key = document.querySelector('.soulpage')?.dataset.key;
  if (key) {
    const upload = async (kind, files, lab) => { lab.classList.add('busy');
      try { for (const file of files) await api(`/api/a/${key}/${kind === 'refs' ? 'pic' : 'face'}`, file, file.type || 'image/jpeg'); }
      catch (e) { alert(e.message === T('full') ? T('At most 12 pictures.') : e.message); }
      location.reload(); };
    document.querySelectorAll('[data-up]').forEach(inp => {
      const lab = inp.parentElement;
      inp.addEventListener('change', () => upload(inp.dataset.up, inp.files, lab));
      lab.addEventListener('dragover', ev => { ev.preventDefault(); lab.classList.add('over'); });
      lab.addEventListener('dragleave', () => lab.classList.remove('over'));
      lab.addEventListener('drop', ev => { ev.preventDefault(); lab.classList.remove('over'); upload(inp.dataset.up, ev.dataTransfer.files, lab); });
    });
    document.querySelectorAll('[data-del]').forEach(b => b.addEventListener('click', () => {
      const fig = b.closest('figure'); fig.style.opacity = .3;
      api(`/api/a/${key}/del`, { file: b.dataset.del }).then(() => fig.remove()).catch(e => { fig.style.opacity = 1; alert(e.message); }); }));
    document.querySelector('[data-kill]')?.addEventListener('click', () => api(`/api/a/${key}/kill`, {}).then(() => location.href = '/a'));
  }
  // the queue
  const qp = document.querySelector('.queuepage');
  if (qp) {
    const esc = t => String(t ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
    const wd = document.getElementById('wdetail'), wr = document.getElementById('wremove');
    let doomed = null;
    const act = (card, what) => { card.classList.add('busy');
      return api(`/api/q/${card.dataset.id}/${what}`, {}).then(() => location.reload())
        .catch(e => { card.classList.remove('busy'); alert(e.message); }); };
    qp.querySelectorAll('.wait').forEach(card => card.addEventListener('click', ev => {
      const b = ev.target.closest('button[data-act]');
      if (b) { ev.stopPropagation(); if (b.dataset.act === 'remove') { doomed = card;
          wr.querySelector('.wr').textContent = card.querySelector('h3').textContent; wr.showModal(); } else act(card, b.dataset.act); return; }
      const d = JSON.parse(card.dataset.detail);
      wd.querySelector('.wd').innerHTML = `<h2>${esc(d.title)}</h2>` + (d.meaning ? `<p class="m">${esc(d.meaning)}</p>` : '')
        + (d.error ? `<p class="err">✖ ${esc(d.error)}</p>` : '')
        + (d.impressions.length ? `<div class="k">${T('Impressions')}</div>` + d.impressions.map(t => `<q class="imp">${esc(t)}</q>`).join('') : '')
        + (d.story ? `<div class="k">${T('Story')}</div><p>${esc(d.story)}</p>` : '')
        + (d.reading && d.reading !== d.meaning ? `<div class="k">${T('Reading')}</div><p><em>${esc(d.reading)}</em></p>` : '')
        + (d.symbols.length ? `<div class="k">${T('Symbols')}</div><p>${d.symbols.map(esc).join(' · ')}</p>` : '')
        + (d.feeling ? `<div class="k">${T('Feeling')}</div><p>♡ ${esc(d.feeling)}</p>` : '')
        + (d.start ? `<div class="k">${T('Start picture')}</div><p>${esc(d.start)}</p>` : '')
        + (d.acts.length ? `<div class="k">${T('Acts')}</div><ol>${d.acts.map(a => `<li>${esc(a)}</li>`).join('')}</ol>` : '');
      wd.showModal(); }));
    wr.querySelector('[data-remove]').addEventListener('click', () => { wr.close(); if (doomed) act(doomed, 'remove'); });
    const pb = qp.querySelector('[data-plan]');
    pb?.addEventListener('click', () => { pb.disabled = true; pb.textContent = 'plant gerade …';
      api('/api/q/plan', {}).then(() => setTimeout(() => location.reload(), 4000)).catch(e => { pb.disabled = false; alert(e.message); }); });
  }
  // a leaf: the act bar and the making follow the clip; a click jumps
  const main = document.getElementById('main');
  if (main) {
    const marks = [...document.querySelectorAll('.seg, .step.act, .step.start')];
    main.addEventListener('timeupdate', () => {
      const f = main.duration ? main.currentTime / main.duration : 0;
      marks.forEach(m => { const a = +m.dataset.seek, b = +(m.dataset.end || 0.0001);
        const on = f >= a && f < b; m.classList.toggle(m.classList.contains('seg') ? 'on' : 'playing', on);
        if (m.classList.contains('seg')) m.style.setProperty('--k', on ? (f - a) / (b - a) : (f >= b ? 1 : 0)); });
    });
    document.querySelectorAll('[data-seek]').forEach(m => m.addEventListener('click', ev => {
      if (ev.target.closest('.chip')) return;
      const go = () => { main.currentTime = (+m.dataset.seek + 0.002) * main.duration; main.play().catch(() => {}); };
      main.duration ? go() : main.addEventListener('loadedmetadata', go, { once: true });
      if (!m.classList.contains('seg')) main.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }));
    const here = document.querySelector('.bead.here');
    if (here) { const t = here.parentElement; t.scrollLeft = here.offsetLeft - t.clientWidth / 2 + here.offsetWidth / 2; }
    motes();
  }
  // the dream's air: what floats through its world, in its colours
  function motes() {
    const cv = document.getElementById('motes'); if (!cv || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const w = (document.body.dataset.world || '').toLowerCase();
    const kind = /fire|ember|spark|flame|lava|burn/.test(w) ? 'embers' : /snow|frost|ice|winter|aurora/.test(w) ? 'snow'
      : /sea|water|plankton|bubble|rain|deep|ocean|river/.test(w) ? 'plankton' : /ink|smoke|mist|fog|cloud|steam/.test(w) ? 'smoke'
      : /geometr|yantra|fractal|mandala|crystal/.test(w) ? 'geometry' : /star|cosmic|night|space|light|glow/.test(w) ? 'stars' : 'dust';
    const css = getComputedStyle(document.body), col = [css.getPropertyValue('--c2').trim() || '#c9a2ff', css.getPropertyValue('--c3').trim() || '#fff'];
    const ctx = cv.getContext('2d'); let W, H;
    const size = () => { W = cv.width = innerWidth; H = cv.height = innerHeight; }; size(); addEventListener('resize', size);
    const N = { smoke: 14, geometry: 12, snow: 70, embers: 55, plankton: 60, stars: 80, dust: 45 }[kind];
    const R = Math.random, ps = Array.from({ length: N }, () => ({ x: R() * W, y: R() * H, r: R(), v: R(), a: R() * 6.28, c: col[R() < .7 ? 0 : 1] }));
    let last = 0;
    const step = t => {
      requestAnimationFrame(step); if (document.hidden || t - last < 33) return; last = t;
      ctx.clearRect(0, 0, W, H);
      for (const p of ps) {
        if (kind === 'snow') { p.y += .4 + p.v; p.x += Math.sin(t / 2000 + p.a) * .4; }
        else if (kind === 'embers') { p.y -= .5 + p.v * 1.4; p.x += Math.sin(t / 700 + p.a) * .6; }
        else if (kind === 'plankton') { p.y -= .15 + p.v * .3; p.x += Math.sin(t / 3000 + p.a) * .3; }
        else if (kind === 'smoke') { p.x += .15 + p.v * .2; p.y += Math.sin(t / 5000 + p.a) * .2; }
        else if (kind === 'geometry') { p.a += .002 + p.v * .003; p.y -= .08; }
        else { p.x += Math.sin(t / 4000 + p.a) * .15; p.y -= .05 + p.v * .1; }
        if (p.y < -60) p.y = H + 60; if (p.y > H + 60) p.y = -60; if (p.x > W + 60) p.x = -60; if (p.x < -60) p.x = W + 60;
        ctx.globalAlpha = kind === 'stars' ? .25 + .6 * Math.abs(Math.sin(t / 1500 + p.a)) : kind === 'smoke' ? .06 : .55;
        ctx.fillStyle = ctx.strokeStyle = p.c; ctx.shadowColor = p.c; ctx.shadowBlur = kind === 'snow' || kind === 'smoke' ? 0 : 10;
        ctx.beginPath();
        if (kind === 'smoke') { ctx.arc(p.x, p.y, 80 + p.r * 160, 0, 6.28); ctx.fill(); }
        else if (kind === 'geometry') { const n = 3 + (p.r * 4 | 0), rad = 20 + p.v * 50; ctx.lineWidth = .7; ctx.globalAlpha = .3;
          for (let k = 0; k <= n; k++) { const q = p.a + k * 6.283 / n; ctx[k ? 'lineTo' : 'moveTo'](p.x + rad * Math.cos(q), p.y + rad * Math.sin(q)); } ctx.stroke(); }
        else { ctx.arc(p.x, p.y, kind === 'snow' ? 1 + p.r * 2.4 : kind === 'embers' ? .8 + p.r * 1.8 : .6 + p.r * 1.6, 0, 6.28); ctx.fill(); }
      }
    };
    requestAnimationFrame(step);
  }
  // the surreal layer: depth that follows the hand, a lantern, letters that float
  const root = document.documentElement;
  document.querySelectorAll('.dream').forEach(c => c.style.setProperty('--z', (.25 + Math.random() * .9).toFixed(2)));
  let raf = 0;
  addEventListener('pointermove', ev => { if (raf) return; raf = requestAnimationFrame(() => { raf = 0;
    root.style.setProperty('--mx', (ev.clientX / innerWidth - .5).toFixed(3)); root.style.setProperty('--my', (ev.clientY / innerHeight - .5).toFixed(3));
    root.style.setProperty('--lx', ev.clientX + 'px'); root.style.setProperty('--ly', ev.clientY + 'px'); }); });
  document.querySelectorAll('.night h2 > span, .title h1, .sp-title .t2').forEach(el => {
    el.classList.add('float-letters'); const t = el.textContent; el.textContent = '';
    let i = 0;
    t.split(/(\s+)/).forEach(part => {
      if (!part) return;
      if (/^\s+$/.test(part)) { el.append(' '); i++; return; }
      const w = document.createElement('span'); w.className = 'w';
      [...part].forEach(ch => { const sp = document.createElement('span'); sp.textContent = ch; sp.style.setProperty('--i', i++); w.append(sp); });
      el.append(w);
    });
  });
  // waking up: once per visit, or when started with ?start
  const splash = document.getElementById('splash');
  if (splash) {
    const fresh = location.search.includes('start') || !sessionStorage.getItem('awake');
    const last = +(localStorage.getItem('lastVisit') || 0);
    const news = [...document.querySelectorAll('.dream')].filter(c => c.dataset.when && Date.parse(c.dataset.when) > last && last);
    news.forEach(c => c.classList.add('new'));
    localStorage.setItem('lastVisit', Date.now());
    if (fresh) {
      document.body.classList.add('waking'); sessionStorage.setItem('awake', 1);
      const msg = splash.querySelector('.sp-msg'), t0 = performance.now();
      const done = () => { msg.textContent = news.length === 1 ? T('1 new dream since your last visit') : news.length ? T('{n} new dreams since your last visit', { n: news.length }) : T('all dreamt');
        setTimeout(() => { splash.classList.add('open'); setTimeout(() => document.body.classList.remove('waking'), 1700); }, 1100); };
      const poll = () => fetch('/warm').then(r => r.json()).then(w => {
        if (w.running && w.total) msg.textContent = T('remembering … {done} / {total}', { done: w.done, total: w.total });
        const el = performance.now() - t0; if ((!w.running && el > 3800) || el > 6500) done(); else setTimeout(poll, 400);
      }).catch(() => done());
      poll();
      if (location.search.includes('start')) history.replaceState(null, '', '/');
    }
  }

  // passages: remember what kind of step this is and where it starts, the head script plays it
  document.querySelectorAll('.dream').forEach((d, i) => d.style.setProperty('--n', i));
  document.addEventListener('click', ev => {
    const a = ev.target.closest('a[href]'); if (!a || ev.defaultPrevented || ev.metaKey || ev.ctrlKey || a.target) return;
    if (ev.target.closest('.play')) return;
    const href = a.getAttribute('href'), S = sessionStorage, r = a.getBoundingClientRect();
    const leaf = document.body.classList.contains('leaf');
    let vt = '';
    if (a.classList.contains('dream')) { const o = a.querySelector('.orb').getBoundingClientRect(); vt = 'open';
      S.setItem('ox', (o.left + o.width / 2) + 'px'); S.setItem('oy', (o.top + o.height / 2) + 'px'); }
    else if (leaf && (href === '/' || href.startsWith('/#'))) vt = 'home';
    else if (leaf && href.startsWith('/d/')) {
      const beads = [...document.querySelectorAll('.bead')], here = beads.findIndex(b => b.classList.contains('here'));
      const there = beads.findIndex(b => b.getAttribute('href') === href);
      vt = a.classList.contains('prev') ? 'prev' : a.classList.contains('next') ? 'next' : there >= 0 && here >= 0 ? (there < here ? 'prev' : 'next') : 'next';
    }
    if (vt) { S.setItem('vt', vt); S.setItem('from', location.pathname); } else S.removeItem('vt');
  }, true);
  // a touch leaves rings like a drop in still water
  if (!matchMedia('(prefers-reduced-motion: reduce)').matches) addEventListener('pointerdown', ev => {
    if (ev.target.closest('input,textarea,select,video')) return;
    ['a', 'b'].forEach(k => { const d = document.createElement('i'); d.className = 'drop ' + k; d.style.left = ev.clientX + 'px'; d.style.top = ev.clientY + 'px';
      document.body.append(d); setTimeout(() => d.remove(), 1300); });
  });
  // the clip turns into its next act: a ripple and the act's numeral rise over the picture
  const mv = document.getElementById('main');
  if (mv) {
    const fr = mv.closest('.frame'), segs = [...document.querySelectorAll('.seg')];
    fr.insertAdjacentHTML('beforeend', '<div class="wave"></div><div class="actname"></div>');
    const nm = fr.querySelector('.actname'); let cur = -1, tm = 0;
    mv.addEventListener('timeupdate', () => {
      const f = mv.duration ? mv.currentTime / mv.duration : 0;
      const k = segs.findIndex(s => f >= +s.dataset.seek && f < +(s.dataset.end || 1));
      if (k === cur || k < 0) return;
      const first = cur < 0; cur = k; if (first && f > .02) return;
      nm.textContent = segs[k].textContent.trim();
      fr.classList.remove('turn'); void fr.offsetWidth; fr.classList.add('turn');
      clearTimeout(tm); tm = setTimeout(() => fr.classList.remove('turn'), 1900);
    });
  }

  // ---- moving between dreams: the thread you came along, chance, a journey, a swipe ----
  const leaf = document.body.classList.contains('leaf') && document.getElementById('main');
  if (leaf) {
    const me = decodeURIComponent(location.pathname.slice(3));
    const beads = [...document.querySelectorAll('.bead')].map(b => decodeURIComponent(b.getAttribute('href').slice(3))).reverse();
    let seq = null; try { seq = JSON.parse(sessionStorage.getItem('seq') || 'null'); } catch (e) {}
    const filtered = seq && seq.label && seq.ids.includes(me);
    const ids = filtered ? seq.ids.filter(x => beads.includes(x)) : beads;
    const i = ids.indexOf(me), go = (id, vt) => { sessionStorage.setItem('vt', vt); sessionStorage.setItem('from', location.pathname); location.href = '/d/' + encodeURIComponent(id); };
    const prevId = i > 0 ? ids[i - 1] : null, nextId = i >= 0 && i < ids.length - 1 ? ids[i + 1] : null;
    // the edges follow the thread (a filter from the sky stays on)
    const fixEdge = (cls, id, key, word) => {
      let a = document.querySelector('.edge.' + cls);
      if (!id) { a?.remove(); return; }
      if (!a) { a = document.createElement('a'); a.className = 'edge ' + cls; a.dataset.k = key; a.innerHTML = `<img alt=""><span>${cls === 'prev' ? '‹' : '›'}</span>`; document.body.append(a); }
      a.href = '/d/' + encodeURIComponent(id); a.querySelector('img').src = '/p/' + encodeURIComponent(id);
      const t = document.querySelector(`.bead[href="/d/${CSS.escape(encodeURIComponent(id))}"]`)?.dataset.tip || '';
      a.dataset.tip = (filtered ? T('{way} in “{thread}”', { way: word, thread: seq.label }) : word) + ': ' + t;
    };
    if (filtered) { fixEdge('prev', prevId, 'ArrowLeft', T('newer dream (←)')); fixEdge('next', nextId, 'ArrowRight', T('older dream (→)')); }
    const pos = document.querySelector('.compass .pos');
    if (pos && i >= 0) {
      pos.textContent = `${i + 1} / ${ids.length}`;
      if (filtered) {
        const f = document.createElement('a'); f.className = 'thread-f'; f.href = '/' + (seq.hash || '');
        f.textContent = seq.label + ' '; const x = document.createElement('b'); x.textContent = '×'; x.dataset.tip = T('leave the filter: all dreams'); f.append(x);
        f.dataset.tip = T('you follow this thread – click: back to the filtered sky');
        f.querySelector('b').addEventListener('click', ev => { ev.preventDefault(); ev.stopPropagation(); sessionStorage.removeItem('seq'); location.reload(); });
        pos.before(f);
      }
    }
    // back home into the same filtered sky
    const home = document.querySelector('.home'); if (home && filtered && seq.hash) home.href = '/' + seq.hash;
    document.querySelectorAll('.bead').forEach(b => { if (filtered && !seq.ids.includes(decodeURIComponent(b.getAttribute('href').slice(3)))) b.classList.add('off'); });
    // the neighbours wait ready, so a step is instant
    if (HTMLScriptElement.supports?.('speculationrules')) {
      const sr = document.createElement('script'); sr.type = 'speculationrules';
      sr.textContent = JSON.stringify({ prerender: [{ source: 'list', urls: [prevId, nextId].filter(Boolean).map(x => '/d/' + encodeURIComponent(x)), eagerness: 'eager' }] });
      document.head.append(sr);
    }
    // chance
    document.querySelector('.compass .rnd')?.addEventListener('click', () => {
      const pool = ids.filter(x => x !== me); if (pool.length) go(pool[Math.random() * pool.length | 0], 'open');
    });
    // a journey: every dream twice, then the next
    const trip = document.querySelector('.compass .trip');
    const on = () => sessionStorage.getItem('journey') === '1';
    const showTrip = () => { trip?.classList.toggle('on', on()); document.body.classList.toggle('journey', on()); };
    trip?.addEventListener('click', () => { sessionStorage.setItem('journey', on() ? '0' : '1'); showTrip(); });
    showTrip();
    let loops = 0, last = 0;
    leaf.addEventListener('timeupdate', () => {
      const t = leaf.currentTime, d = leaf.duration || 1;
      if (t + .3 < last) loops++;
      last = t;
      const need = d > 12 ? 1 : 2;
      trip?.style.setProperty('--p', on() ? Math.min(1, (loops + t / d) / need).toFixed(3) : 0);
      if (on() && loops >= need && nextId) { loops = -99; go(nextId, 'next'); }
      else if (on() && loops >= need && !nextId && ids[0] !== me) { loops = -99; go(ids[0], 'next'); }
    });
    // a swipe (trackpad or finger) turns the page
    let acc = 0, quiet = 0;
    addEventListener('wheel', ev => {
      if (Math.abs(ev.deltaX) < Math.abs(ev.deltaY) * 1.5 || document.querySelector('dialog[open]') || ev.target.closest('.dreamthread')) return;
      acc += ev.deltaX; clearTimeout(quiet); quiet = setTimeout(() => acc = 0, 220);
      if (acc > 160 && nextId) { acc = -1e9; go(nextId, 'next'); } else if (acc < -160 && prevId) { acc = 1e9; go(prevId, 'prev'); }
    }, { passive: true });
    let tx = null;
    addEventListener('touchstart', ev => { tx = ev.touches[0].clientX; }, { passive: true });
    addEventListener('touchend', ev => { if (tx == null) return; const dx = ev.changedTouches[0].clientX - tx; tx = null;
      if (dx < -80 && nextId) go(nextId, 'next'); else if (dx > 80 && prevId) go(prevId, 'prev'); }, { passive: true });
  }
  // ---- resonance: the owner's word on a dream, into the dream memory ----
  const reso = document.getElementById('resonance');
  if (reso) {
    const pick = (sel, multi) => reso.querySelectorAll(sel).forEach(b => b.addEventListener('click', () => {
      if (!multi) reso.querySelectorAll(sel).forEach(x => x !== b && x.classList.remove('on'));
      b.classList.toggle('on', multi ? !b.classList.contains('on') : true);
    }));
    pick('.seg-pick button'); pick('.weigh button'); pick('.tag', true);
    reso.querySelectorAll('.mot').forEach(b => b.addEventListener('click', () => { const was = b.classList.contains('on'); reso.querySelectorAll('.mot').forEach(x => x.classList.remove('on')); b.classList.toggle('on', !was); }));
    const setAct = n => reso.querySelectorAll('.seg-pick button').forEach(b => b.classList.toggle('on', +b.dataset.act === n));
    document.querySelectorAll('[data-say]').forEach(b => b.addEventListener('click', ev => { ev.stopPropagation(); setAct(+b.dataset.say); reso.showModal(); }));
    // opened from the button: the act now on the screen
    document.querySelector('.echo[data-open]')?.addEventListener('click', () => setAct(0));
    const ctx = JSON.parse(reso.dataset.ctx || '{}');
    reso.querySelector('.send').addEventListener('click', () => {
      const act = reso.querySelector('.seg-pick .on'), n = +(act?.dataset.act || 0);
      const roman = act && n ? act.textContent.trim() : '';
      const on = [...reso.querySelectorAll('.tag.on')], tags = on.map(b => b.textContent);
      const free = reso.querySelector('textarea').value.trim();
      if (!free && !tags.length) { reso.querySelector('textarea').focus(); reso.querySelector('textarea').classList.add('want'); return; }
      const craft = on.some(b => b.hasAttribute('data-craft')) || n;
      const actName = roman ? (ctx.act || 'Act {n}').replace('{n}', roman) : '';
      const way = n ? act.dataset.way : '';
      const why = craft ? ' [' + [actName, way, ctx.model, ctx.look && 'Look ' + ctx.look, ctx.lora && 'LoRA ' + ctx.lora].filter(Boolean).join(' · ') + ']' : '';
      const text = [free, tags.join(', ')].filter(Boolean).join(' – ') + why;
      const motif = reso.querySelector('.mot.on')?.textContent || (actName || (craft ? T('craft') : ''));
      const send = reso.querySelector('.send'), label = send.textContent; send.disabled = true; send.textContent = T('writing …');
      fetch('/api/n/' + encodeURIComponent(reso.dataset.stem), { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Dreambook': '1' },
        body: JSON.stringify({ text, motif, fades: reso.querySelector('.weigh .on')?.dataset.w === 'fade' }) })
        .then(r => r.json().then(j => { if (!r.ok) throw new Error(j.error || r.status); }))
        .then(() => { send.textContent = '✓ ' + T('in the dream memory'); reso.classList.add('sent'); setTimeout(() => location.reload(), 1100); })
        .catch(e => { send.disabled = false; send.textContent = label; alert(T('did not work') + ': ' + e.message); });
    });
  }

  // ---- a new impression: text, kind, maybe a picture (dropped, pasted or chosen) ----
  const ni = document.getElementById('newimp');
  if (ni) {
    let kind = '', pic = '';
    ni.querySelectorAll('[data-kind]').forEach(b => b.addEventListener('click', () => {
      kind = b.dataset.kind; ni.querySelectorAll('[data-kind]').forEach(x => x.classList.toggle('on', x === b)); }));
    const dz = ni.querySelector('.drop-pic'), inp = dz.querySelector('input'), img = dz.querySelector('img');
    const take = file => { if (!file || !file.type.startsWith('image/')) return;
      // made smaller here: the subconscious keeps at most 1536 px anyway
      const r = new FileReader(); r.onload = () => { const im = new Image(); im.onload = () => {
        const k = Math.min(1, 1600 / Math.max(im.width, im.height)), c = document.createElement('canvas');
        c.width = im.width * k | 0; c.height = im.height * k | 0; c.getContext('2d').drawImage(im, 0, 0, c.width, c.height);
        pic = c.toDataURL('image/jpeg', .9); img.src = pic; img.hidden = false; dz.classList.add('has'); ni.querySelector('.ai-pic').hidden = false; }; im.src = r.result; }; r.readAsDataURL(file); };
    inp.addEventListener('change', () => take(inp.files[0]));
    ['dragenter', 'dragover'].forEach(t => dz.addEventListener(t, ev => { ev.preventDefault(); dz.classList.add('over'); }));
    ['dragleave', 'drop'].forEach(t => dz.addEventListener(t, ev => { ev.preventDefault(); dz.classList.remove('over'); }));
    dz.addEventListener('drop', ev => take(ev.dataTransfer.files[0]));
    ni.addEventListener('paste', ev => { const f = [...ev.clipboardData.files].find(x => x.type.startsWith('image/')); if (f) take(f); });
    const send = ni.querySelector('.send');
    send.addEventListener('click', () => {
      const text = ni.querySelector('textarea').value.trim(), ai = !!pic && ni.querySelector('.ai-pic input').checked;
      if (!text && !pic) { ni.querySelector('textarea').classList.add('want'); return; }
      const label = send.textContent; send.disabled = true; send.textContent = T('storing …');
      fetch('/api/i/add', { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Dreambook': '1' }, body: JSON.stringify({ text, kind, picture: pic, ai }) })
        .then(r => r.json().then(j => { if (!r.ok) throw new Error(j.error || r.status); }))
        .then(() => { send.textContent = '✓'; ni.classList.add('sent'); setTimeout(() => location.reload(), 900); })
        .catch(e => { send.disabled = false; send.textContent = label; alert(T('did not work') + ': ' + e.message); });
    });
  }
  document.querySelectorAll('.pimp .x-imp').forEach(b => b.addEventListener('click', () => {
    const card = b.closest('.pimp'); if (!confirm(T('Delete this impression?'))) return;
    fetch(`/api/i/${card.dataset.iid}/remove`, { method: 'POST', headers: { 'X-Dreambook': '1' } })
      .then(r => { if (!r.ok) throw new Error(r.status); card.classList.add('gone'); setTimeout(() => location.reload(), 500); })
      .catch(e => alert(T('did not work') + ': ' + e.message));
  }));
})();

