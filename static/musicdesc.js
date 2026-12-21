/* Dream – what kind of music is playing (#369). The stage already analyses the music (`mu`, `avg`, `beatTr` in
   index.html, static/beat.js); this turns those numbers into a description: tempo, energy and its trend, the weight of
   the sound, how steady the rhythm is, dynamics, breaks and drops, sections – and one character out of a dozen, each with
   a mood the autopilot and a language model can paint from (palette, motifs, moves, layers, light). No sound, only
   numbers; nothing flashes.

   Pure – the stage feeds it, it describes: tests/js/musicdesc.test.mjs.

     const m = DreamMusicDesc.create();
     m.add({ t, energy, dyn, bass, mid, high, beating, period, inBreak })     2–4 times a second
         t ms · energy: the whole spectrum's raw level 0..1 (the stage's `energy`) · dyn: short against long energy
         0..2 (`mu.dyn`) · bass, mid, high: the raw band levels 0..1 (`raw` of bandLevel, not the normalised `band`) ·
         beating: a beat is tracked now · period: ms per beat (`mu.period`) · inBreak: `mu.inBreak`
     m.event('drop' | 'break' | 'beat' | 'hit', t)
         beat: the tracker's beat; hit: a heard bass hit (`mu.lastHit`) – the hits tell how steady the rhythm is
     m.desc(t)  → { heard, bpm, tempo, energy, level, trend, weight, steadiness, dynamics, drops, breaks, section,
                    sectionAt, character }
     DreamMusicDesc.MOODS[character]  → { palette, motifs, moves, layers, light }
     DreamMusicDesc.words(desc)       → a short English sentence for a language model
     DreamMusicDesc.legacy(desc)      → the stage's older keys: '', calm, driving, dark, bright, broken

   Every class (tempo, energy level, weight, steady, rising) has a band around its bounds, and a character changes only
   once the new one held for HOLD ms: the description does not flicker at a border. A global `DreamMusicDesc`. */
(function (root) {
  'use strict';
  const KEEP = 70000;                 // ms of samples kept
  const STALE = 3000;                 // ms without a sample: nothing is heard
  const SILENT = 0.01;                // raw energy below this is silence …
  const SILENT_REL = 0.08;            // … and so is anything below this share of the recent loudness
  const REF_FLOOR = 0.15;             // raw energy that counts as loud at least (quiet music never reads as loud)
  const REF_HALF = 300000;            // ms: the remembered loudness halves in five minutes
  const TEMPO = [95, 120, 150];       // bpm: slow | mid | fast | rush
  const TEMPO_BAND = 3;               // bpm around each bound
  const LEVEL = [0.3, 0.7];           // energy: low | mid | high
  const LEVEL_BAND = 0.05;
  const WEIGHT = [2, 6];              // bass against highs (raw levels): airy below, bassy above (as the stage's CHAR)
  const WEIGHT_BAND = 1.2;            // times
  const STEADY = [0.45, 0.55];        // steadiness: broken below the first, steady again above the second
  const RISING = [0.2, 0.4];          // trend: rising above the second, no longer below the first
  const HOLD = 6000;                  // ms a new character holds before it is the character
  const HOLD_SILENCE = 2500;          // … into and out of silence quicker
  const BREAK_HOLD = 30000;           // ms a character is held through a break
  const SECTION_HOLD = 8000;          // ms a clear change must last to be a new section
  const SECTION_TEMPO = 0.08;         // share of the tempo that is a clear change
  const SECTION_LEVEL = 0.2;          // energy that is a clear change (with a change of its class)
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const mean = a => a.length ? a.reduce((s, x) => s + x, 0) / a.length : 0;
  const median = a => { if (!a.length) return 0; const s = a.slice().sort((x, y) => x - y), m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2; };
  const quant = (a, q) => { if (!a.length) return 0; const s = a.slice().sort((x, y) => x - y); return s[Math.min(s.length - 1, Math.floor(q * s.length))]; };

  // a class with a band around its bounds: stays in `cur` until the value is clearly beyond the bound
  function banded(v, bounds, names, cur, band, ratio) {
    const i = names.indexOf(cur);
    let k = 0; while (k < bounds.length && v >= bounds[k]) k++;
    if (i < 0 || k === i) return names[k];
    const b = k > i ? bounds[k - 1] : bounds[k];            // the bound just crossed
    const far = ratio ? (k > i ? v >= b * band : v < b / band) : (k > i ? v >= b + band : v < b - band);
    return far || Math.abs(k - i) > 1 ? names[k] : cur;
  }

  const BEAT_CHARS = ['sparse', 'groovy', 'driving', 'pounding', 'frantic', 'broken', 'dark', 'glittering', 'flowing'];

  // the character from the classes (all of them banded already), the current one for what a break holds
  function classify(c) {
    if (!c.heard) return 'silence';
    if (c.rising) return 'swelling';
    if (c.tempo === 'none') {
      if (c.level === 'low') return 'ambient';
      if (c.weight === 'airy') return 'glittering';
      if (c.weight === 'bassy') return 'dark';
      return c.level === 'high' ? 'flowing' : 'ambient';
    }
    if (!c.steady) return 'broken';
    if (c.level === 'low') return 'sparse';
    if (c.tempo === 'rush') return c.weight === 'bassy' && c.level === 'high' ? 'pounding' : 'frantic';
    if (c.tempo === 'fast') return c.weight === 'bassy' && c.level === 'high' ? 'pounding' : 'driving';
    if (c.weight === 'bassy') return 'dark';
    if (c.weight === 'airy') return 'glittering';
    return c.tempo === 'slow' ? 'flowing' : 'groovy';
  }

  function create() {
    const S = [];                       // samples { t, e, dyn, bass, mid, high, beating, period, inBreak }
    const ev = { drop: [], break: [], beat: [], hit: [] };
    let ref = 0, refAt = 0, lastT = -Infinity, lastBeatingAt = -Infinity;
    const cls = { tempo: 'none', level: 'mid', weight: 'balanced', steady: true, rising: false };
    let char = 'silence', cand = 'silence', candAt = 0;
    let section = 0, sectionAt = null, sref = null, scand = null, settleTill = 0;
    let cache = null;

    function since(a, t, ms) { return a.filter(x => x.t > t - ms && x.t <= t); }

    function add(s) {
      const t = +s.t || 0;
      if (t < lastT) { S.length = 0; for (const k in ev) ev[k].length = 0; ref = 0; }   // the clock went back: start over
      lastT = t;
      const x = { t, e: clamp(+s.energy || 0, 0, 1), dyn: clamp(+s.dyn || 0, 0, 2), bass: clamp(+s.bass || 0, 0, 1),
        mid: clamp(+s.mid || 0, 0, 1), high: clamp(+s.high || 0, 0, 1), beating: !!s.beating,
        period: +s.period > 0 ? +s.period : 0, inBreak: !!s.inBreak };
      S.push(x);
      while (S.length && S[0].t < t - KEEP) S.shift();
      for (const k in ev) while (ev[k].length && ev[k][0] < t - KEEP) ev[k].shift();
      if (x.beating) lastBeatingAt = t;
      const e1 = mean(since(S, t, 1000).map(y => y.e));
      ref = Math.max(ref * Math.pow(0.5, (t - refAt) / REF_HALF), e1); refAt = t;
      cache = measure(t);
      step(t, cache);
    }

    function event(kind, t) { if (ev[kind]) { ev[kind].push(+t || 0); cache = null; } }

    // the numbers at t (classes are updated in step, only by add)
    function measure(t) {
      const R = Math.max(ref, REF_FLOOR);
      const last4 = since(S, t, 4000).map(y => y.e), e4 = mean(last4);
      const heard = t - lastT <= STALE && S.length > 0 && mean(since(S, t, 2000).map(y => y.e)) >= Math.max(SILENT, SILENT_REL * ref);
      const energy = heard ? clamp(e4 / R, 0, 1) : 0;
      // trend: the last 10 s against 20–30 s ago
      let trend = 0;
      if (S.length && S[0].t <= t - 25000) {
        const a = mean(since(S, t, 10000).map(y => y.e)), b = mean(S.filter(y => y.t > t - 30000 && y.t <= t - 20000).map(y => y.e));
        trend = clamp((a - b) / R * 2.5, -1, 1);
      }
      // dynamics: the spread of the second-long loudness over the last minute
      const secs = [];
      for (let u = t; u > t - 60000 && u >= (S.length ? S[0].t : t); u -= 1000) {
        const w = S.filter(y => y.t > u - 1000 && y.t <= u); if (w.length) secs.push(mean(w.map(y => y.e)));
      }
      const dynamics = secs.length >= 10 ? clamp((quant(secs, 0.9) - quant(secs, 0.1)) / R * 1.5, 0, 1) : 0;
      // tempo: the beat must be there most of the last 4 s (a break holds it)
      const w4 = since(S, t, 4000), share = w4.length ? w4.filter(y => y.beating || y.inBreak).length / w4.length : 0;
      const beating = heard && share >= 0.6;
      const periods = since(S, t, 8000).filter(y => y.beating && y.period).map(y => y.period);
      let bpm = beating && periods.length ? 60000 / median(periods) : 0;
      if (bpm && bpm < 85) bpm *= 2;                 // every other beat missed (a microphone in a room): half time, as the stage
      // steadiness: the heard hits against the tempo's grid; without hits how still the tempo holds
      let steadiness = 0;
      if (beating && bpm) {
        const P = 60000 / bpm, hits = ev.hit.filter(h => h > t - 12000 && h <= t);
        if (hits.length >= 6) {
          const ivs = hits.slice(1).map((h, i) => h - hits[i]).filter(iv => iv < 4 * P);
          const off = ivs.length ? mean(ivs.map(iv => { const r = iv / P; return Math.abs(r - Math.max(1, Math.round(r))); })) : 0.5;
          steadiness = clamp(1 - off / 0.4, 0, 1);
        } else {
          const ps = since(S, t, 15000).filter(y => y.beating && y.period).map(y => y.period), m = mean(ps);
          const cv = m ? Math.sqrt(mean(ps.map(p => (p - m) ** 2))) / m : 1;
          steadiness = clamp(1 - cv * 6, 0, 1);
        }
        const w15 = since(S, t, 15000);
        steadiness *= clamp((w15.filter(y => y.beating || y.inBreak).length / Math.max(1, w15.length)) / 0.8, 0, 1);
      }
      const bal = mean(since(S, t, 10000).map(y => y.bass)) / (mean(since(S, t, 10000).map(y => y.high)) + 1e-3);
      const inBreak = S.length ? S[S.length - 1].inBreak : false;
      return { t, heard, bpm, energy, trend, dynamics, beating, steadiness, bal, inBreak };
    }

    function step(t, m) {
      // classes, each with its band
      cls.tempo = !m.beating ? 'none' : banded(m.bpm, TEMPO, ['slow', 'mid', 'fast', 'rush'], cls.tempo === 'none' ? '' : cls.tempo, TEMPO_BAND);
      cls.level = banded(m.energy, LEVEL, ['low', 'mid', 'high'], cls.level, LEVEL_BAND);
      cls.weight = banded(m.bal, WEIGHT, ['airy', 'balanced', 'bassy'], cls.weight, WEIGHT_BAND, true);
      cls.steady = cls.steady ? m.steadiness >= STEADY[0] || !m.beating : m.steadiness > STEADY[1] || !m.beating;
      cls.rising = cls.rising ? m.trend > RISING[0] : m.trend > RISING[1];
      // the character: a new one must hold; a break (or a short gap in the beat) keeps a beat character
      let c = classify({ heard: m.heard, ...cls });
      const gap = !m.beating && (m.inBreak || t - lastBeatingAt < BREAK_HOLD);
      if (m.heard && gap && BEAT_CHARS.includes(char) && t - lastBeatingAt < BREAK_HOLD) c = char;
      if (c !== cand) { cand = c; candAt = t; }
      const hold = c === 'silence' || char === 'silence' ? HOLD_SILENCE : HOLD;
      if (c !== char && t - candAt >= hold) char = c;
      // sections: a clear change of tempo, energy or sound that lasts
      const now = { beating: m.beating, bpm: m.bpm, energy: m.energy, level: cls.level, weight: cls.weight, heard: m.heard };
      if (sectionAt === null) { if (m.heard) { sectionAt = t; sref = now; settleTill = t + SECTION_HOLD; } return; }
      if (m.inBreak) return;                         // a break is a break, not a section
      if (t < settleTill) { sref = now; scand = null; return; }   // just changed: the numbers still settle
      const differs = now.heard !== sref.heard || now.beating !== sref.beating ||
        (now.beating && Math.abs(now.bpm / sref.bpm - 1) > SECTION_TEMPO) ||
        (now.level !== sref.level && Math.abs(now.energy - sref.energy) > SECTION_LEVEL) ||
        now.weight !== sref.weight;
      if (!differs) { scand = null; return; }
      if (scand === null) scand = t;
      if (t - scand >= SECTION_HOLD) { section += 1; sectionAt = t; sref = now; scand = null; settleTill = t + SECTION_HOLD; }
    }

    function desc(t = lastT) {
      const m = cache && cache.t === t ? cache : measure(t);
      const heard = m.heard && t - lastT <= STALE;
      const count = k => ev[k].filter(x => x > t - 60000 && x <= t).length;
      return {
        heard, bpm: heard && m.beating ? Math.round(m.bpm) : 0, tempo: heard ? cls.tempo : 'none',
        energy: heard ? +m.energy.toFixed(3) : 0, level: heard ? cls.level : 'low', trend: heard ? +m.trend.toFixed(3) : 0,
        weight: cls.weight, steadiness: heard ? +m.steadiness.toFixed(3) : 0, dynamics: +m.dynamics.toFixed(3),
        drops: count('drop'), breaks: count('break'), section, sectionAt: sectionAt === null ? t : sectionAt,
        character: heard ? char : 'silence',
      };
    }

    return { add, event, desc };
  }

  // what each character paints: palette words, motif ideas, camera moves, layers and light patterns of the stage
  const MOODS = {
    silence: { palette: ['ink black', 'moon grey', 'faint silver'],
      motifs: ['an empty room holding its breath', 'dust floating in a beam', 'a still lake at night'],
      moves: ['still', 'drift'], layers: [''], light: ['breathe'] },
    ambient: { palette: ['mist blue', 'pearl', 'pale lilac', 'soft teal'],
      motifs: ['fog over slow water', 'clouds folding into each other', 'a glowing horizon', 'floating seeds of light'],
      moves: ['drift', 'still', 'travel'], layers: ['', 'waves', 'trails'], light: ['breathe', 'water'] },
    flowing: { palette: ['ocean teal', 'warm amber', 'soft rose', 'deep green'],
      motifs: ['a river through a forest', 'silk unfolding in wind', 'jellyfish drifting', 'fern fronds unfurling', 'sand dunes in motion'],
      moves: ['drift', 'travel', 'turn'], layers: ['', 'waves', 'trails', 'mirror'], light: ['water', 'waves', 'breathe'] },
    groovy: { palette: ['sunset orange', 'magenta', 'gold', 'turquoise'],
      motifs: ['dancing figures of light', 'a street at dusk', 'spinning records turning into flowers', 'palm leaves swaying', 'a crowd in warm haze'],
      moves: ['pull', 'turn', 'drift'], layers: ['', 'mirror', 'hue', 'trails'], light: ['circle', 'rings', 'waves'] },
    driving: { palette: ['electric blue', 'neon pink', 'acid green', 'chrome'],
      motifs: ['a night highway of light', 'a city racing past', 'a tunnel of patterns', 'engines of glass', 'pulsing towers'],
      moves: ['tunnel', 'push', 'travel'], layers: ['kaleido', 'tunnel', 'rgb', 'feedback'], light: ['scan', 'rings', 'grid'] },
    pounding: { palette: ['blood red', 'black', 'molten orange', 'steel grey'],
      motifs: ['a forge with sparks', 'giant drums of stone', 'a beating heart of metal', 'industrial halls', 'magma under a crust'],
      moves: ['push', 'tunnel', 'pull'], layers: ['tunnel', 'feedback', 'raster', 'mandala'], light: ['rings', 'circle', 'grid'] },
    frantic: { palette: ['ultraviolet', 'acid yellow', 'cyan', 'hot pink'],
      motifs: ['a swarm of fireflies', 'shattering mirrors', 'a storm of particles', 'a city seen from a racing train', 'lightning frozen in glass'],
      moves: ['travel', 'turn', 'tunnel'], layers: ['kaleido', 'glitch', 'rgb', 'pixel'], light: ['scan', 'grid', 'waves'] },
    dark: { palette: ['deep indigo', 'oil black', 'bruised violet', 'ember red'],
      motifs: ['a cathedral underwater', 'roots in the dark', 'a shadow forest', 'smoke around a lantern', 'the deep sea floor'],
      moves: ['pull', 'drift', 'still'], layers: ['', 'feedback', 'trails', 'mirror'], light: ['breathe', 'water', 'circle'] },
    glittering: { palette: ['ice white', 'opal', 'champagne gold', 'prism colours'],
      motifs: ['crystals growing', 'snow in sunlight', 'a chandelier of stars', 'frost on glass', 'a shoal of silver fish'],
      moves: ['turn', 'drift', 'travel'], layers: ['kaleido', 'mandala', 'mirror', 'hue'], light: ['rings', 'circle', 'scan'] },
    broken: { palette: ['concrete grey', 'signal orange', 'toxic green', 'washed blue'],
      motifs: ['a collapsing building of tiles', 'a torn poster wall', 'machines out of step', 'scattered puzzle pieces', 'a cracked screen'],
      moves: ['turn', 'push', 'still'], layers: ['glitch', 'pixel', 'raster', 'rgb'], light: ['grid', 'scan'] },
    swelling: { palette: ['dawn orange', 'rising gold', 'deepening red', 'white heat'],
      motifs: ['a wave about to break', 'a sun rising behind mountains', 'a flower opening fast', 'storm clouds gathering', 'a spiral staircase upwards'],
      moves: ['pull', 'tunnel', 'travel'], layers: ['tunnel', 'mandala', 'feedback', ''], light: ['rings', 'circle', 'breathe'] },
    sparse: { palette: ['bone white', 'slate', 'single red', 'graphite'],
      motifs: ['a lone tree on a plain', 'footsteps in snow', 'a single lamp in a window', 'stones on a beach'],
      moves: ['still', 'drift', 'pull'], layers: ['', 'trails', 'raster'], light: ['breathe', 'circle'] },
  };

  const NUM = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten'];
  const num = n => NUM[n] || String(n);
  function words(d) {
    if (!d || !d.heard) return 'silence';
    const p = [];
    p.push(d.bpm ? `${d.bpm} bpm` : 'no beat');
    if (d.bpm) p.push(d.steadiness >= 0.75 ? 'steady' : d.steadiness >= 0.45 ? 'loose' : 'broken rhythm');
    p.push(d.weight === 'bassy' ? 'heavy bass' : d.weight === 'airy' ? 'bright highs' : 'balanced sound');
    const lv = d.energy >= 0.7 ? 'high' : d.energy >= 0.3 ? 'medium' : 'low';
    p.push(`energy ${lv}` + (d.trend > 0.25 ? ' and rising' : d.trend < -0.25 ? ' and falling' : ''));
    if (d.dynamics >= 0.6) p.push('wide dynamics');
    const ev = [];
    if (d.drops) ev.push(`${num(d.drops)} drop${d.drops > 1 ? 's' : ''}`);
    if (d.breaks) ev.push(`${num(d.breaks)} break${d.breaks > 1 ? 's' : ''}`);
    if (ev.length) p.push(ev.join(' and ') + ' in the last minute');
    p.push(`feels ${d.character}`);
    return p.join(', ');
  }

  const LEGACY = { silence: '', ambient: 'calm', flowing: 'calm', sparse: 'calm', groovy: '', driving: 'driving',
    pounding: 'driving', frantic: 'driving', dark: 'dark', glittering: 'bright', broken: 'broken' };
  function legacy(d) {
    if (!d || !d.heard) return '';
    if (d.character === 'swelling') return d.tempo === 'fast' || d.tempo === 'rush' ? 'driving' : '';
    return LEGACY[d.character] || '';
  }

  const CHARACTERS = Object.keys(MOODS);
  const api = { create, MOODS, CHARACTERS, words, legacy, classify, TEMPO, LEVEL, WEIGHT, HOLD, SECTION_HOLD };
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.DreamMusicDesc = api;
})(typeof window !== 'undefined' ? window : globalThis);
