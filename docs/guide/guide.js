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

  const films = document.querySelectorAll('video');
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) { films.forEach(v => { v.controls = true; }); return; }
  const seen = new IntersectionObserver(list => list.forEach(e => {
    if (e.isIntersecting) e.target.play().catch(() => { e.target.controls = true; }); else e.target.pause();
  }), { threshold: 0.2 });
  films.forEach(v => seen.observe(v));
})();
