// #348 "Depth shapes the figure": with every input picture its depth map goes to the renderer, where a depth ControlNet
// paints along it – who stands where, in which posture, what is in front. The map is made of the input itself (camera,
// picture or clip as it is, without the dream laid over it), by the one source of depth there is (depth.py): a clip's or
// picture's own map where it exists, else the live model. It travels with its picture, so the cloud needs no depth model.
//   const guide = DreamDepthGuide.create({ feed });   feed: DreamDepthLight.feed({ to: '/depth?of=input' })
//   const map = await guide.map({ id, el, w, h }, 896, 512, ref);   a JPEG, or null: the picture is painted without
(function (root) {
  const WAIT = 250, HOLD = 1000;           // ms: a picture waits that long for its map; the map before counts that long
  const WIDE = 640;                        // the input is handed in that wide: more than the depth model looks at
  const ACTS_FROM = 1;                     // below this transformation the AI keeps to the input picture, and neither depth nor pose shows (measured)
  const MAGIC = [68, 82, 77, 51];          // "DRM3"
  // where a picture of sw × sh lies so that it fills w × h (as the stage lays its input)
  function cover(sw, sh, w, h) {
    const s = Math.max(w / sw, h / sh);
    return [(w - sw * s) / 2, (h - sh * s) / 2, sw * s, sh * s];
  }
  function create({ feed, now = () => performance.now(), canvas = () => document.createElement('canvas'), bitmap = b => createImageBitmap(b, { colorSpaceConversion: 'none' }), wait = WAIT }) {
    const input = canvas(), fitted = canvas();
    let held = null;
    const jpeg = (c, q) => new Promise(r => c.toBlob(r, 'image/jpeg', q));
    function draw(c, el, sw, sh, w, h) {
      if (c.width !== w || c.height !== h) { c.width = w; c.height = h; }
      c.getContext('2d').drawImage(el, ...cover(sw, sh, w, h));
    }
    async function ask(w, h, ref) {
      const got = await feed.pair(() => jpeg(input, 0.85), ref);
      if (!got || !got.own) return got && got.blob;
      const bmp = await bitmap(got.blob);              // the source's own map has the source's shape: cut as the stage cuts the source
      draw(fitted, bmp, bmp.width, bmp.height, 384, Math.round(384 * h / w));
      if (bmp.close) bmp.close();
      return jpeg(fitted, 0.9);
    }
    return {
      // src: { id: which input, el, w, h }; called while `el` still shows the picture that is sent
      async map(src, w, h, ref = null) {
        draw(input, src.el, src.w, src.h, WIDE, Math.round(WIDE * h / w));
        const got = await Promise.race([ask(w, h, ref).catch(() => null), new Promise(r => setTimeout(r, wait, null))]);
        if (got) { held = { id: src.id, at: now(), blob: got }; return got; }
        return held && held.id === src.id && now() - held.at < HOLD ? held.blob : null;   // one that came too late: no picture without guidance in between
      },
      get on() { return !!held && now() - held.at < 3000; },
    };
  }
  // b"DRM3" + the lengths of the frame and of the skeleton + frame, skeleton (may be missing) and depth map
  function pack(frame, pose, map) {
    const head = new Uint8Array(12), v = new DataView(head.buffer);
    head.set(MAGIC); v.setUint32(4, frame.size); v.setUint32(8, pose ? pose.size : 0);
    return new Blob(pose ? [head, frame, pose, map] : [head, frame, map]);
  }
  // what the line below the switch says: '' (off), or what is missing, the most basic thing first
  function says({ on, input, rests, model, shape, strength, has }) {
    if (!on) return '';
    if (!input) return 'input';
    if (rests) return 'rests';
    if (model === 'none') return 'none';
    if (shape === 'failed') return 'failed';
    if (shape === 'loading') return 'loading';
    if (!has) return model === 'failed' ? 'nodepth' : 'wait';
    return strength < ACTS_FROM ? 'weak' : 'works';
  }
  const api = { create, pack, says, cover, ACTS_FROM };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.DreamDepthGuide = api;
})(typeof window !== 'undefined' ? window : globalThis);
