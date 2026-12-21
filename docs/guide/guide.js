// The short guide: films run only while they are on screen (and never by themselves with "Reduce motion"), and the
// language is the reader's: the browser's the first time, then whatever was chosen. Nothing is sent anywhere.
(() => {
  const here = document.documentElement.lang, store = {
    get() { try { return localStorage.getItem('dream-guide-lang'); } catch (e) { return null; } },
    set(v) { try { localStorage.setItem('dream-guide-lang', v); } catch (e) { /* private window */ } },
  };
  const other = document.getElementById('lang');
  const chosen = store.get() || ((navigator.language || 'en').startsWith('de') ? 'de' : 'en');
  if (here === 'en' && chosen === 'de') { location.replace(other.getAttribute('href') + location.hash); return; }
  other.addEventListener('click', () => {
    store.set(other.hreflang);
    const at = [...document.querySelectorAll('section[id]')].filter(s => s.getBoundingClientRect().top < innerHeight / 2).pop();
    if (at) other.href = other.getAttribute('href').split('#')[0] + '#' + at.id;
  });

  // the mixer: each pair of positions is one real picture (guide/media/mix-<transformation><dream share>.webp)
  const $ = id => document.getElementById(id), box = document.querySelector('.mixer');
  if (box) {
    const say = JSON.parse(box.dataset.say), t = $('mix-t'), m = $('mix-m'), pic = $('mixpic');
    const pos = (v, n) => Math.min(n - 1, Math.max(0, Math.round(+v) || 0));   // only the positions there are pictures for
    const url = (a, b) => `guide/media/mix-${pos(a, 4)}${pos(b, 3)}.webp`;
    const show = () => {
      pic.src = url(t.value, m.value);
      $('mix-tv').textContent = say.sv[t.value]; $('mix-mv').textContent = say.mv[m.value];
      t.setAttribute('aria-valuetext', say.sv[t.value]); m.setAttribute('aria-valuetext', say.mv[m.value]);
      $('mix-ts').textContent = say.st[t.value]; $('mix-ms').textContent = say.mt[m.value];
    };
    t.oninput = m.oninput = show; show();      // a reload may have kept the sliders where they were
    const fetchAll = () => { for (let a = 0; a < 4; a++) for (let b = 0; b < 3; b++) new Image().src = url(a, b); };
    new IntersectionObserver((list, o) => { if (list.some(e => e.isIntersecting)) { o.disconnect(); fetchAll(); } }, { rootMargin: '400px' }).observe(box);
  }

  const films = document.querySelectorAll('video');
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) { films.forEach(v => { v.controls = true; }); return; }
  const seen = new IntersectionObserver(list => list.forEach(e => {
    if (e.isIntersecting) e.target.play().catch(() => { e.target.controls = true; }); else e.target.pause();
  }), { threshold: 0.2 });
  films.forEach(v => seen.observe(v));
})();
