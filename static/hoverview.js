/* Dream – a picture or clip shown large while the mouse rests on its small preview (the gallery, the automatic's stack,
   the clips of the library). An element says what it shows with data-big (a URL of Dream's own, "/…") and
   data-big-kind ("img" or "clip"). The large view floats above the page beside the small one: nothing in the panel
   moves, and it takes no clicks. A clip plays muted, in a loop. Only with a mouse (hover: hover).

     DreamHoverView.mount(document)          once per page
     DreamHoverView.place(rect, vw, vh, w, h)  → { x, y }   where the large view goes (pure: tests/js/hoverview.test.mjs)
     DreamHoverView.size(nw, nh, vw, vh)       → { w, h }   how large it is

   A global `DreamHoverView`. */
(function (root) {
  'use strict';
  const DELAY = 220, GAP = 10, EDGE = 8, WIDE = 520;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  // as large as fits: at most WIDE, half the window's width, 60 % of its height – the picture keeps its shape
  function size(nw, nh, vw, vh) {
    if (!(nw > 0 && nh > 0)) return { w: 0, h: 0 };
    const k = Math.min(WIDE / nw, 0.5 * vw / nw, 0.6 * vh / nh);
    return { w: Math.round(nw * k), h: Math.round(nh * k) };
  }
  // above the small one, centred on it; below when there is no room above; never over the window's edge
  function place(rect, vw, vh, w, h) {
    const x = clamp(rect.left + rect.width / 2 - w / 2, EDGE, Math.max(EDGE, vw - w - EDGE));
    let y = rect.top - h - GAP;
    if (y < EDGE) y = rect.bottom + GAP;
    if (y + h > vh - EDGE) y = Math.max(EDGE, vh - h - EDGE);
    return { x: Math.round(x), y: Math.round(y) };
  }
  const own = url => typeof url === 'string' && /^\/[^/\\]/.test(url);     // only Dream's own files

  function mount(doc) {
    const win = doc.defaultView;
    if (!win || !win.matchMedia || !win.matchMedia('(hover: hover)').matches) return null;
    const box = doc.createElement('div'); box.className = 'hoverview'; box.setAttribute('aria-hidden', 'true'); box.hidden = true;
    const img = doc.createElement('img'); img.alt = '';
    const vid = doc.createElement('video'); vid.muted = true; vid.loop = true; vid.playsInline = true;
    box.append(img, vid); doc.body.append(box);
    let cur = null, timer = 0;
    function hide() {
      clearTimeout(timer); cur = null; box.hidden = true;
      if (vid.getAttribute('src')) { vid.pause(); vid.removeAttribute('src'); vid.load(); }
      img.removeAttribute('src');
    }
    function fit(el, nw, nh) {
      if (el !== cur || !el.isConnected) return hide();
      const { w, h } = size(nw, nh, win.innerWidth, win.innerHeight);
      if (!w) return hide();
      const { x, y } = place(el.getBoundingClientRect(), win.innerWidth, win.innerHeight, w, h);
      Object.assign(box.style, { width: w + 'px', height: h + 'px', left: x + 'px', top: y + 'px' });
      box.hidden = false;
    }
    function show(el) {
      const url = el.dataset.big, clip = el.dataset.bigKind === 'clip';
      if (!own(url)) return;
      img.hidden = clip; vid.hidden = !clip;
      if (clip) { vid.onloadedmetadata = () => { fit(el, vid.videoWidth, vid.videoHeight); vid.play().catch(() => {}); }; vid.src = url; }
      else { img.onload = () => fit(el, img.naturalWidth, img.naturalHeight); img.src = url; }
    }
    doc.addEventListener('mouseover', e => {
      const el = e.target && e.target.closest ? e.target.closest('[data-big]') : null;
      if (el === cur) return;
      hide();
      if (el) { cur = el; timer = setTimeout(() => show(el), DELAY); }
    });
    doc.addEventListener('mouseout', e => { if (cur && !(e.relatedTarget && cur.contains(e.relatedTarget))) hide(); });
    for (const ev of ['scroll', 'mousedown', 'blur']) win.addEventListener(ev, hide, true);
    return { hide };
  }

  const api = { mount, place, size, own, DELAY, WIDE };
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.DreamHoverView = api;
})(typeof window !== 'undefined' ? window : globalThis);
