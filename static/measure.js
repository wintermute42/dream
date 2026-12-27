// #180: during a measurement run a page counts its own frames and reports them: frames per second, the mean and the
// slowest 5 % of frame times, and the share of slow frames (over 33 ms, i.e. below 30 fps). #204: a page that draws
// the dream picture also tells what draws it (renderer() gives "webgl2" or "canvas"). #205: `more` may add numbers of
// the page's own ({start() – the run begins, report() – what to add to the report}).
window.DreamMeasure = function (kind, send, renderer, more) {
  let running = false;
  return function onMessage(m) {
    if (!m || !m.measure || running) return;
    running = true;
    const until = performance.now() + Math.max(1000, Math.min(+m.measure.ms || 60000, 300000)), times = [];
    let last = performance.now();
    if (more) more.start();
    (function frame(t) {
      times.push(t - last); last = t;
      if (t < until) { requestAnimationFrame(frame); return; }
      running = false;
      const n = times.length, sorted = times.slice(1).sort((a, b) => a - b), sum = sorted.reduce((a, b) => a + b, 0);
      const avg = sum / Math.max(1, sorted.length), p95 = sorted[Math.min(sorted.length - 1, Math.floor(sorted.length * 0.95))] || 0;
      send({ measure_report: { ...(more ? more.report() : {}), kind, render: renderer ? renderer() : '', fps: Math.round(n / ((+m.measure.ms || 60000) / 1000) * 10) / 10,
        ms_avg: Math.round(avg * 10) / 10, ms_p95: Math.round(p95 * 10) / 10,
        slow_pct: Math.round(sorted.filter(x => x > 33.4).length / Math.max(1, sorted.length) * 1000) / 10 } });
    })(performance.now());
  };
};

// the result of a measurement run as a table (markup; every word of it escaped) – the old and the new panel show the same
window.DreamMeasureTable = (() => {
  'use strict';
  const esc = v => String(v).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
  const STEP_LABELS = () => ({ queue: T('waiting before rendering'), decode_in: T('decoding the incoming picture'), wait_gpu: T('waiting for the GPU'),
    prompt: T('prompt encoding'), unet: T('UNet (diffusion)'), controlnet: 'ControlNet', decode: T('decoder (latents → picture)'),
    render: T('picture in all'), encode_out: T('JPEG/WebP encoding'), flow: T('flow field (beside the next picture)'), send: T('sending'), server: T('server time per picture') });
  const RENDERERS = () => ({ webgl2: T('graphics card (WebGL 2)'), canvas: T('Canvas 2D (no WebGL 2)'), mixed: T('WebGL 2 and Canvas 2D') });   // #204
  return r => {
    const L = STEP_LABELS(), rows = Object.keys(L).filter(k => r.steps[k] && r.steps[k].n)
      .map(k => `<tr><td>${esc(L[k])}</td><td>${r.steps[k].mean}</td><td>${r.steps[k].p50}</td><td>${r.steps[k].p95}</td></tr>`).join('');
    const dev = Object.entries(r.devices || {}).map(([k, d]) => `<tr><td>${esc(k)} ×${d.n}</td><td colspan="3">${d.render ? esc(RENDERERS()[d.render] || d.render) + ' · ' : ''}${T('{fps} fps · frame {ms} ms (p95 {p95}) · slow {slow} %', { fps: d.fps, ms: d.ms_avg, p95: d.ms_p95, slow: d.slow_pct })}${d.flow_pct == null ? '' : ' · ' + T('flow field for {p} % of the pictures ({ms} ms each)', { p: d.flow_pct, ms: d.flow_ms })}${d.light_ms == null ? '' : ' · ' + T('room light {ms} ms per look', { ms: d.light_ms })}</td></tr>`).join('');
    return `<b>${esc(T('{fps} AI pictures/s', { fps: r.fps }))}</b> · ${esc(r.model)} ${esc(r.size)} · ${esc(T('{n} steps', { n: r.ai_steps }))}`
      + `<table><tr><th>${T('part')}</th><th>${T('mean')}</th><th>p50</th><th>p95 (ms)</th></tr>${rows}${dev}</table>`
      + `<div class="muted">${esc(T('Also in the terminal and saved in ~/.local/state/dream/measure/.'))}</div>`;
  };
})();
