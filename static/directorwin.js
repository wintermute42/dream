// #371: the window "Direction" – the wiring of static/directorwin.html (its rules: static/directorview.js). It hears
// the autopilot's message `autostate` over /ctl and sends only commands every panel may send.
(function () {
  'use strict';
  const $ = id => document.getElementById(id), T = I18N.t, V = DreamDirectorView;
  I18N.apply(); I18N.buttons(document.querySelector('.langsw'));
  let ws = null, st = { on: false }, story = [], askId = 0, waiting = 0, lesson = null, lessonTimer = 0, litUntil = 0, lit = [];
  const send = m => { if (ws && ws.readyState === 1) ws.send(JSON.stringify(m)); };
  const cmd = (c, arg) => send(arg === undefined ? { cmd: c } : { cmd: c, arg });

  function show() {
    const on = !!st.on;
    $('off').hidden = on; $('chapter').hidden = !on;
    for (const id of ['more', 'less', 'skip', 'how']) $(id).disabled = !on || !st.title || (id === 'how' && performance.now() < waiting);
    if (on) {
      $('title').textContent = st.title ? (st.by === 'claude' ? '✦ ' : '') + st.title : st.text || '';
      $('why').textContent = st.why || '';
      $('now').textContent = st.now || ''; $('next').textContent = st.next || '';
      const row = $('parts'), n = +st.parts || 0;
      while (row.children.length < n) row.append(document.createElement('u'));
      while (row.children.length > n) row.lastChild.remove();
      [...row.children].forEach((u, i) => { u.className = i + 1 < st.part ? 'done' : i + 1 === st.part ? 'on' : ''; });
    }
    const box = $('signs'), now = performance.now();
    V.signs(st).forEach((s, i) => {
      let el = box.children[i];
      if (!el) { el = box.appendChild(document.createElement('div')); el.append(document.createElement('b'), document.createElement('span'), document.createElement('em')); el.children[0].textContent = s.icon; }
      el.children[1].textContent = T(s.name);
      el.children[2].textContent = s.state === 'hand' ? `✋ ${s.left}` : '';
      const isLit = now < litUntil && lit.includes(s.id);
      const cls = s.state === 'off' ? '' : s.state;
      el.className = cls + (isLit ? ' lit' : s.touch && !el.classList.contains('touch') ? ' touch' : el.classList.contains('touch') && s.touch ? ' touch' : '');
      el.title = s.state === 'lead' ? T('The autopilot leads this') : s.state === 'hand' ? T('Your hand holds this – the autopilot takes it back in {s} s', { s: s.left }) : '';
    });
    const list = $('story');
    list.replaceChildren(...story.map(c => { const li = document.createElement('li'); li.textContent = (c.by === 'claude' ? '✦ ' : '') + c.title; li.title = c.why || ''; return li; }));
  }

  // an explanation plays as a short lesson: step by step the signs light here and the controls flash on the panel
  function play(i) {
    clearTimeout(lessonTimer);
    if (!lesson || i >= lesson.steps.length) return;
    const step = lesson.steps[i];
    [...$('steps').children].forEach((li, j) => li.classList.toggle('on', j === i));
    lit = V.lit(step.keys); litUntil = performance.now() + 2600;
    cmd('apshow', { keys: step.keys });
    show();
    lessonTimer = setTimeout(() => play(i + 1), 3200);
  }
  function teach(d) {
    lesson = d && Array.isArray(d.steps) && d.steps.length ? d : null;
    waiting = 0; $('heard').textContent = '';
    $('lesson').hidden = !lesson;
    if (!lesson) { $('heard').textContent = T('Nothing to show right now.'); return; }
    $('lesson_say').textContent = (d.by === 'claude' ? '✦ ' : '') + (d.say || '');
    $('steps').replaceChildren(...lesson.steps.map((s, i) => { const li = document.createElement('li'); li.textContent = s.say; li.addEventListener('click', () => play(i)); return li; }));
    play(0);
  }

  function wish(text) {
    text = String(text || '').trim();
    if (!text) return;
    cmd('wish', { text }); $('wish').value = '';
    $('heard').textContent = T('wish: {t}', { t: text });
  }
  $('wish').addEventListener('keydown', e => { if (e.key === 'Enter') wish($('wish').value); });
  $('more').addEventListener('click', () => cmd('apmore'));
  $('less').addEventListener('click', () => cmd('apless'));
  $('skip').addEventListener('click', () => cmd('next'));
  $('how').addEventListener('click', () => {
    if (performance.now() < waiting) return;
    waiting = performance.now() + 35000; $('how').disabled = true; $('heard').textContent = '…';
    send({ director: { explain: { id: ++askId, lang: I18N.lang, q: $('wish').value.trim(), title: st.title || '', now: st.now || '', why: st.why || '', leads: st.leads || [] } } });
  });

  // a spoken wish: recorded here, understood on this Mac (Whisper), never sent anywhere else
  let rec = null, chunks = [];
  $('voice').addEventListener('click', async () => {
    if (rec) { rec.stop(); return; }
    let stream;
    try { stream = await navigator.mediaDevices.getUserMedia({ audio: true }); }
    catch (e) { $('heard').textContent = T('Microphone not available: {e}', { e: e.message }); return; }
    chunks = []; rec = new MediaRecorder(stream);
    rec.ondataavailable = e => { if (e.data && e.data.size) chunks.push(e.data); };
    rec.onstop = async () => {
      stream.getTracks().forEach(t => t.stop());
      const mime = rec.mimeType || 'audio/webm', blob = new Blob(chunks, { type: mime });
      rec = null; $('voice').classList.remove('rec');
      const fd = new FormData();
      fd.append('audio', blob, 'voice.' + (mime.includes('mp4') ? 'mp4' : mime.includes('ogg') ? 'ogg' : 'webm')); fd.append('rewrite', '0');
      $('heard').textContent = T('Listening … (Whisper, local)');
      try { const r = await (await fetch('/voice', { method: 'POST', body: fd })).json(); if (r.text) wish(r.text); else $('heard').textContent = T('Nothing understood.'); }
      catch (e) { $('heard').textContent = T('Speech recognition not reachable: {e}', { e: e.message }); }
    };
    rec.start(); $('voice').classList.add('rec'); $('heard').textContent = T('Recording … tap again to take it');
  });

  function connect() {
    ws = new WebSocket(`${location.protocol === 'https:' ? 'wss' : 'ws'}://${location.host}/ctl`);
    ws.onmessage = ev => {
      if (typeof ev.data !== 'string') return;
      let m; try { m = JSON.parse(ev.data); } catch (e) { return; }
      if (m.cmd === 'autostate' && m.arg && typeof m.arg === 'object') { st = m.arg; story = V.story(story, st); show(); }
      if (m.director && m.director.explain && m.director.id === askId) teach(m.director.explain);
    };
    ws.onclose = () => { st = { on: false }; show(); setTimeout(connect, 1500); };
  }
  setInterval(show, 1000);                               // a hand's seconds and a lit sign run out
  show(); connect();
})();
