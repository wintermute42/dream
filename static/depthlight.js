// #344: the depth light – two soft lights that wander around and behind what the dream shows, haze they glow in, and now
// and then a wave of light through the room. This file says where the lights are and what they look like; the picture
// chain (gl-stage.js) draws them with the depth of the picture, which Dream works out (depth.py) and `feed` fetches.
//
//   const light = DreamDepthLight.create();
//   light.step({ dt, k, p, world, beat, near, faces, body, dress, grow, self, way, drop, gobo, shape })   the numbers for the chain, or null while it is off
//   const feed = DreamDepthLight.feed({ put, fetch });   the depth map for every picture the stage shows
//
// Everything here is pure but `feed` (which asks Dream over http): tests/js/depthlight.test.mjs.
(function (root) {
  'use strict';
  const STEP = 1 / 30;                                  // the lights move thirty times a second: nothing more is drawn for them
  // what the lights look like in each style world: the two lights, the haze (its colour and how thick), how fast they
  // wander, how strong the wave is. Light in a room, not paint: never a pure colour. lines: the patterns along the
  // contours – how many, how broad, how fast they wander, how much they waver, how fine the motif is, and the motif.
  // tone (#352): the colours of the patterns – three that run into each other, then how often the run repeats from
  // near to far, how fast it wanders with the pattern (whole numbers: its way starts over unseen), how much of the
  // colour comes from the dream's own picture at that place, how much from the lamps
  const MOTIFS = ['lines', 'glimmer', 'brush', 'graver', 'curtain', 'smoke', 'nested', 'lotus', 'facets', 'spores', 'leaves'];   // their numbers in the shader
  const LOOKS = {
    classic:   { a: [1.00, 0.80, 0.58], b: [0.56, 0.70, 1.00], haze: [0.70, 0.74, 1.00, 0.34], pace: 1.0, wave: 0.55, lines: [9, 0.22, 0.1, 0.35, 1, 'lines'],
      tone: [[1.00, 0.80, 0.45], [1.00, 0.50, 0.66], [0.45, 0.74, 1.00], 1.5, 1, 0.45, 0.2] },
    deepsea:   { a: [0.45, 0.95, 0.90], b: [0.40, 0.58, 1.00], haze: [0.30, 0.72, 0.86, 0.50], pace: 0.7, wave: 0.80, lines: [9, 0.2, 0.07, 0.6, 8, 'glimmer'],
      tone: [[0.20, 1.00, 0.88], [0.25, 0.52, 1.00], [0.72, 0.42, 1.00], 1.2, 1, 0.2, 0.1] },
    ink:       { a: [1.00, 0.95, 0.86], b: [0.66, 0.74, 0.86], haze: [0.82, 0.84, 0.88, 0.26], pace: 0.7, wave: 0.35, lines: [6, 0.34, 0.05, 0.9, 1, 'brush'],
      tone: [[1.00, 0.97, 0.90], [0.95, 0.26, 0.18], [0.62, 0.72, 0.88], 0.7, 0, 0.1, 0.1] },
    etching:   { a: [1.00, 0.90, 0.72], b: [0.80, 0.76, 0.70], haze: [0.90, 0.82, 0.68, 0.20], pace: 0.8, wave: 0.35, lines: [18, 0.3, 0.06, 0.12, 46, 'graver'],
      tone: [[1.00, 0.86, 0.58], [0.92, 0.58, 0.32], [0.78, 0.82, 0.66], 0.6, 0, 0.1, 0.15] },
    aurora:    { a: [0.52, 1.00, 0.72], b: [0.72, 0.56, 1.00], haze: [0.44, 0.92, 0.76, 0.46], pace: 0.8, wave: 0.85, lines: [5, 0.3, 0.12, 0.7, 34, 'curtain'],
      tone: [[0.30, 1.00, 0.52], [0.28, 0.88, 1.00], [0.82, 0.40, 1.00], 2, 1, 0.1, 0.05] },
    smoke:     { a: [1.00, 0.84, 0.66], b: [0.72, 0.80, 0.80], haze: [0.80, 0.80, 0.78, 0.56], pace: 0.6, wave: 0.40, lines: [5, 0.3, 0.07, 0.3, 1, 'smoke'],
      tone: [[1.00, 0.74, 0.46], [0.74, 0.82, 0.94], [0.94, 0.58, 0.80], 0.8, 1, 0.4, 0.2] },
    fractal:   { a: [1.00, 0.66, 0.86], b: [0.50, 0.86, 1.00], haze: [0.78, 0.66, 1.00, 0.32], pace: 1.3, wave: 0.80, lines: [7, 0.14, 0.07, 0.1, 5.5, 'nested'],
      tone: [[1.00, 0.30, 0.80], [0.20, 0.92, 1.00], [1.00, 0.90, 0.28], 3, 2, 0.15, 0.05] },
    yantra:    { a: [1.00, 0.80, 0.46], b: [1.00, 0.60, 0.56], haze: [1.00, 0.78, 0.50, 0.34], pace: 0.8, wave: 0.70, lines: [6, 0.16, 0.1, 0, 12, 'lotus'],
      tone: [[1.00, 0.78, 0.28], [1.00, 0.38, 0.22], [1.00, 0.52, 0.76], 2, 0, 0.1, 0.1] },
    geometry:  { a: [0.92, 0.94, 1.00], b: [0.60, 0.76, 1.00], haze: [0.74, 0.80, 1.00, 0.22], pace: 1.0, wave: 0.50, lines: [7, 0.14, 0.08, 0, 6, 'facets'],
      tone: [[0.90, 0.95, 1.00], [0.36, 0.68, 1.00], [1.00, 0.48, 0.90], 2, 1, 0.2, 0.1] },
    mushroom:  { a: [1.00, 0.70, 0.60], b: [0.62, 0.90, 0.66], haze: [0.84, 0.72, 0.92, 0.42], pace: 1.0, wave: 0.65, lines: [7, 0.1, 0.07, 0.4, 11, 'spores'],
      tone: [[1.00, 0.48, 0.34], [0.58, 1.00, 0.50], [0.80, 0.50, 1.00], 1.5, 1, 0.3, 0.1] },
    organic:   { a: [1.00, 0.82, 0.56], b: [0.66, 0.92, 0.66], haze: [0.84, 0.88, 0.62, 0.38], pace: 0.8, wave: 0.50, lines: [6, 0.09, 0.06, 0.4, 9, 'leaves'],
      tone: [[0.58, 1.00, 0.40], [1.00, 0.86, 0.38], [1.00, 0.54, 0.50], 1, 1, 0.35, 0.15] },
  };
  const TURN = 0.7;                                     // another world: its patterns come when the last ones have faded (s each)
  // #343: what the motifs are made of on a body (their numbers in the shader); which one a style world takes by itself
  const MATERIALS = ['light', 'gold', 'henna', 'ink', 'glass', 'dream', 'dreamlight'];   // (#345: the last two are a picture of the dream, painted or as light)
  const MADE_OF = { ink: 'ink', etching: 'ink', yantra: 'gold', organic: 'henna', fractal: 'glass', geometry: 'glass' };
  // the looks to choose from instead of the world's own: what it is made of, which motif, and the world whose light it
  // has (none: those of the world that is on) – few, and no two alike
  const BODIES = {
    rings:      { stuff: 'light',      motif: 'lines',   world: 'classic' },
    deepsea:    { stuff: 'light',      motif: 'glimmer', world: 'deepsea' },
    aurora:     { stuff: 'light',      motif: 'curtain', world: 'aurora' },
    gold:       { stuff: 'gold',       motif: 'lotus',   world: 'yantra' },
    henna:      { stuff: 'henna',      motif: 'leaves',  world: 'organic' },
    ink:        { stuff: 'ink',        motif: 'brush',   world: 'ink' },
    dream:      { stuff: 'dream',      motif: '',        world: '' },
    dreamlight: { stuff: 'dreamlight', motif: '',        world: '' },    // (the dream itself is what one sees: around it the world's own pattern)
  };
  // #345: the material grows over the motif from its contours and recedes again by itself: the seconds until it is all
  // there, until it goes, until it has gone, until it comes again
  const GROWS = [9, 20, 27, 31];
  const ease = x => x * x * (3 - 2 * x);
  function grownAt(t) {
    t %= GROWS[3];
    return t < GROWS[0] ? ease(t / GROWS[0]) : t < GROWS[1] ? 1 : t < GROWS[2] ? 1 - ease((t - GROWS[1]) / (GROWS[2] - GROWS[1])) : 0;
  }
  const SWITCH_S = 3;                                   // s: the transformation switched on grows out of the contours, switched off it goes back
  const LIVELY = 1.2, PUSH = 1.4, BROADER = 0.7;        // #349: how much faster at the loudest, lines per second at a beat's peak, how much broader with full bass
  const worldOf = motif => Object.keys(LOOKS).find(w => LOOKS[w].lines[5] === motif);
  const WAVE_EVERY = 11, WAVE_S = 4.2;                  // seconds from wave to wave, and for its way from far to near
  // #350: how the light moves (the setting depth_move). circle: the two lights go round the motif (and the wave now and
  // then); rings: rings of light run from the motif out through the depth, one at every beat; breathe: the lights stay
  // and swell with the beat; scan: sheets of light go through the depth of the room; water: a net of light as under
  // water plays over everything; grid: lines of light lie over the room and bend over what is nearer; waves: rings from
  // three places cross each other. All but circle and breathe take the world's three colours (`tone`), a drop turns
  // them on by one; the patterns of the world light up where they pass.
  const WAYS = ['circle', 'rings', 'breathe', 'scan', 'water', 'grid', 'waves'];
  const OFF_S = 1.1;                                    // s: the lights glide to where a way wants them
  const WAY_S = 0.6;                                    // s: one way fades out, then the next fades in – never a cut
  const RINGS = 4, RING_PACE = 0.42, RING_END = 1.6, RING_SELF = 1.8;   // rings at once, reach per second, where a ring has gone, s between rings without music
  const BREATH_SELF = 4.5;                              // s a breath without music
  const TEMPO = [0.5, 4];                               // the setting depth_tempo: half as fast … four times as fast
  const perBeat = tempo => (tempo < 0.75 ? 0.5 : tempo >= 3 ? 4 : tempo >= 1.5 ? 2 : 1);
  const BREATHS = 2;                                    // … the breath at most twice a beat: the whole light swells, faster it would flicker
  // water, grid, waves: light that plays over the motif and the room and follows their depth. A beat gives it a push
  // (KICK) that fades in KICK_S. Their flow is told as turns (0…1, they come round): the windows draw it without a jump.
  const KICK = 0.9, KICK_S = 0.3;
  const WATER = [0.045, 0.031];                         // water: two currents, turns a second
  // grid: lines of light lie over the room and bend where something is nearer. At every beat they turn to the next
  // figure: [angle (rad), shape (0 honeycomb, 1 triangles, 2 nested diamonds, 3 rings; neighbours in the list are
  // neighbours here, the one fades into the other)]. GRID_S: s they take to get there; GRID_FLOW: turns a second
  const FIGURES = [[0.35, 0], [-0.3, 1], [0.785, 2], [0.2, 3], [-0.8, 2], [0.1, 1], [1.0, 0], [0, 1]], GRID_S = 0.22, GRID_FLOW = 0.5 / 3;   // (a turn of the flow is three cells: the lines' three colours come round with it)
  const WAVES = 0.42;                                   // waves: rings run out from three places at once and cross (rings a second)
  // scan: a sheet of light goes through the depth of the room, one at every beat, in turn from near to far and back
  const SCAN_PACE = 0.75;
  const QUIET = 2.5;                                    // s without a beat: the light keeps a calm time of its own
  const DIM = { circle: [1, 1], rings: [0.45, 0.35], breathe: [1, 1], scan: [0.45, 0.35], water: [0.5, 0.45], grid: [0.45, 0.4], waves: [0.7, 0.7] };   // the two lights beside the light that moves
  // #354: shadow patterns – the light falls through a stencil (a gobo), as before a spotlight. The pattern lies in the
  // room: a projector above and in front of the motif throws it, so what is nearer catches it smaller and shifted – it
  // follows a body instead of lying flat on the picture. Their numbers in the shader; which one a style world takes.
  const GOBOS = ['stripes', 'lattice', 'canopy', 'rays', 'dots', 'ripples'];
  const GOBO_OF = { classic: 'stripes', deepsea: 'ripples', ink: 'canopy', etching: 'lattice', aurora: 'ripples', smoke: 'canopy',
    fractal: 'rays', yantra: 'rays', geometry: 'lattice', mushroom: 'dots', organic: 'canopy' };
  // how each pattern changes on the beat: its angle at rest (rad), a step of its wandering (cells, x and y), a turn (rad).
  // The steps go wander, turn, wander, turn back – it stays near where it was. A drop changes its size (GOBO_SIZES).
  // Every change is a movement that glides (GOBO_GLIDE), never a cut, never a flash: the brightness of the whole stays.
  const GOBO_MOVES = {
    stripes: [0.5, [0.25, 0], 0.3], lattice: [0.12, [0.2, 0.2], 0.2], canopy: [0, [0.3, 0.12], 0],
    rays: [0, [0.25, 0], 0.12], dots: [0.4, [0.25, 0.25], 0.25], ripples: [0.3, [0.2, 0.1], 0.15],
  };
  const GOBO_SIZES = [1, 1.35], GOBO_GLIDE = 0.13, GOBO_SELF = 4, GOBO_MIN = 0.45, GOBO_DRIFT = 0.035, GOBO_WRAP = 32;   // s: glide, a step without music, at least between steps; cells a second it drifts; its pattern repeats after GOBO_WRAP cells
  const goboOf = (shape, world) => (GOBOS.includes(shape) ? shape : GOBO_OF[world] || 'stripes');
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), r3 = v => Math.round(v * 1000) / 1000 + 0, r5 = v => Math.round(v * 1e5) / 1e5 + 0;
  const lookOf = world => LOOKS[world] || LOOKS.classic;
  // the round a light makes around the middle of what is near: phi 0 beside it, a quarter on in front of it, three
  // quarters on behind it – between it and what is far: the figure hides the light, its glow shows around the edges
  function place(phi, near, wide, lift) {
    const s = Math.sin(phi);                            // in front it keeps its distance: no glare on a face
    return [near[0] + wide * Math.cos(phi), near[1] - lift + 0.2 * Math.sin(phi * 0.61 + 1), 0.6 + (s > 0 ? 0.95 : 0.48) * s];
  }
  function create() {
    let k = 0, p = 0, went = 0, phi = 0.6, owed = 0, clock = 3, out = null, shown = null, lines = null, tone = null, stuff = 0, there = 1, deep = 0, grew = 0, grown = null, low = 0, asked = 0, turn = null, over = 0;
    // #350: the way shown and how far it is there, the rings on their way, the beat as it was, the colours' turn
    // #354: the shadow pattern shown, how far it is there, where it is (angle, wandering, size) and where it glides to
    let gob = '', gobThere = 0, gobK = 0, gobStep = 0, gobAt = -1e9, gobHits = 0, gobSize = 0, dropWas2 = 0;
    const gobNow = [0, 0, 0, 1], gobTo = [0, 0, 0, 1];
    let way = 'circle', wayK = 0, offA = [0, 0, 0], offB = [0, 0, 0], rings = [], ringN = 0, beatWas = 0, hitAt = -1e9, gap = 0.5, selfAt = 0, breath = 0, shift = 0, dropWas = 0, hits = 0, between = 0, figure = 0, kick = 0, flowA = 0, flowB = 0;
    const grid = [...FIGURES[0]];
    const near = [0.5, 0.5];
    const glide = (list, goal, s) => list.forEach((v, i) => { list[i] = v + (goal[i] - v) * s; });
    return {
      // dt (s), k and p (the sliders of the light and of the patterns, 0…1), world (the style world), beat (0…1), near ([x, y]: where the near things are),
      // bass, level (0…1, #349: the music's bass and how loud it is against itself),
      // faces ([x, y, half width, half height], the largest first: hardly any pattern there);
      // #343, the camera as the motif: body (0…1, how much a person is changed: light, patterns and material together),
      // dress (one of BODIES, else as the world has it), quick (pictures come fast);
      // #345: grow (0…1, how far the material has grown over the motif), self (it grows and recedes by itself, that far);
      // #350: way (how the light moves, WAYS), drop (0…1: the music's drop, it turns the colours on);
      // tempo (TEMPO: how fast lights and patterns move – with music the rings and the breath in multiples of the beat);
      // #354: gobo (0…1, how strong the shadow pattern is), shape (one of GOBOS, else the style world's)
      step({ dt, k: want = 0, p: wantP = 0, world = 'classic', beat = 0, bass = 0, level = 0, near: at = null, faces = [], body = 0, dress = '', quick = false, grow = 1, self = false, way: wantWay = 'circle', drop = 0, tempo = 1, gobo = 0, shape = '' }) {
        want = clamp(+want || 0, 0, 1); wantP = clamp(+wantP || 0, 0, 1);
        body = clamp(+body || 0, 0, 1); want = Math.max(want, 0.6 * body); wantP = Math.max(wantP, body);
        const own = body > 0 && Object.hasOwn(BODIES, dress) ? BODIES[dress] : null; world = own && own.world || world;
        // switched on or off at once (the button, not a slider drawn along): everything comes out of the contours in SWITCH_S, or goes back there
        if (Math.abs(body - asked) > 0.25 && (body <= 0 || asked <= 0)) turn = { t: 0, k, p, deep, over: deep > 0.004 ? over : 0 };
        asked = body;
        const going = turn && body <= 0 && lines;         // while it goes it stays what it was
        const line = going ? lines : own && own.motif ? LOOKS[worldOf(own.motif)].lines : lookOf(world).lines;
        const hue = going ? tone : (own && own.motif ? LOOKS[worldOf(own.motif)] : lookOf(world)).tone;
        const made = going ? stuff : body > 0 ? Math.max(0, MATERIALS.indexOf(own ? own.stuff : MADE_OF[world])) : 0;
        if (!turn && want <= 0 && k < 0.004 && wantP <= 0 && p < 0.004) { k = p = deep = grew = 0; grown = null; out = shown = lines = tone = null; return null; }
        tempo = clamp(+tempo || 1, TEMPO[0], TEMPO[1]);
        const per = perBeat(tempo);                      // with music: rings per beat (½, 1, 2 or 4)
        owed += clamp(dt, 0, 0.25);
        if (out && owed < STEP - 0.002) return out;
        const d = owed, look = lookOf(world); owed = 0;
        const soft = 1 - Math.exp(-d / 0.35);
        let came = 1, from = 0;                         // how far the switch has come, and what it had grown over before
        if (turn) {
          turn.t += d; from = turn.over; const e = came = ease(Math.min(1, turn.t / SWITCH_S));
          k = turn.k + (want - turn.k) * e; p = turn.p + (wantP - turn.p) * e; deep = turn.deep + (body - turn.deep) * e;
          if (e >= 1) turn = null;
        } else { k += (want - k) * soft; deep += (body - deep) * soft; p += (wantP - p) * soft; }
        if (want <= 0 && k < 0.004) k = 0;
        if (wantP <= 0 && p < 0.004) p = 0;
        if (!shown) shown = { a: [...look.a], b: [...look.b], haze: [...look.haze], pace: [look.pace], wave: [look.wave] };
        const s = 1 - Math.exp(-d / 2);                 // another world: its light comes over a few seconds
        glide(shown.a, look.a, s); glide(shown.b, look.b, s); glide(shown.haze, look.haze, s); glide(shown.pace, [look.pace], s); glide(shown.wave, [look.wave], s);
        if (at && at.every(Number.isFinite)) glide(near, [clamp(at[0], 0.2, 0.8), clamp(at[1], 0.25, 0.75)], 1 - Math.exp(-d / 2.5));
        phi += d * 0.42 * shown.pace[0] * tempo * (way === 'breathe' ? 1 - ease(wayK) : 1); clock += d;   // (#350: the breath holds the lights)
        if (!lines) { lines = line; tone = hue; stuff = made; there = 1; }
        there = clamp(there + (lines === line && stuff === made ? d : -d) / TURN, 0, 1);      // two motifs are never mixed
        if (there <= 0) { lines = line; tone = hue; stuff = made; }
        grew = self ? grew + d : 0;
        const far = clamp(Number.isFinite(+grow) ? +grow : 1, 0, 1) * (self ? grownAt(grew) : 1); grown = grown === null ? far : grown + (far - grown) * soft;
        if (Math.abs(far - grown) < 0.002) grown = far;
        over = came < 1 ? from + ((body > 0 ? grown : 0) - from) * came : grown;
        const [n, broad, flow, waver, fine, motif] = lines;
        // #349, the music: loud passages let the pattern flow faster, every beat pushes it on, the bass makes it broader
        low += (clamp(+bass || 0, 0, 1) - low) * (1 - Math.exp(-d / 0.12));
        went = (went + d * tempo * (flow * n / 4 * (1 + LIVELY * clamp(+level || 0, 0, 1)) + PUSH * clamp(beat, 0, 1))) % 2;           // the pattern repeats (the lotus every second ring): its way starts over unseen
        let more = 1 + 0.35 * clamp(beat, 0, 1); const w = (clock % WAVE_EVERY) / WAVE_S;
        // #350: the way of the light – the beat as moments (a hit: the envelope jumps up), the music's own time or a calm one
        if (!WAYS.includes(wantWay)) wantWay = 'circle';
        wayK = clamp(wayK + (wantWay === way ? d : -d) / WAY_S, 0, 1);
        if (wayK <= 0) { way = wantWay; rings = []; }
        const hit = beat > 0.6 && beat > beatWas + 0.2; beatWas = beat;
        if (hit) { if (clock - hitAt < 2) gap = clamp(clock - hitAt, 0.25, 2); hitAt = clock; hits++; between = 0; }
        const music = clock - hitAt < QUIET;
        // a ring: on the beat (every second one when slow, one or three more in between when fast), without music in its own time
        let beatNow = music ? hit && (per >= 1 || hits % 2 === 0) : clock - selfAt >= RING_SELF / tempo;
        if (music && per > 1 && !hit && between < per - 1 && clock - hitAt >= (between + 1) * gap / per) { beatNow = true; between++; }
        if (beatNow) selfAt = clock;
        if (drop > 0.8 && dropWas <= 0.5) shift = (shift + 1) % 3;     // a drop: the colours turn on by one
        dropWas = drop;
        const pace = (1 + 0.4 * clamp(+level || 0, 0, 1)) * tempo;
        const scans = way === 'scan';
        rings = rings.map(r => ({ ...r, r: r.r + d * (scans ? SCAN_PACE : RING_PACE) * pace })).filter(r => r.r < (scans ? 1 : RING_END));
        if ((way === 'rings' || scans) && beatNow) { rings.push({ r: 0, c: ringN % 3, back: ringN % 2 === 1 }); ringN++; if (rings.length > RINGS) rings.shift(); }
        // a beat pushes the light that plays over the room; the grid turns to its next figure
        if (hit) kick = 1;
        kick *= Math.exp(-d / KICK_S);
        if (beatNow && way === 'grid') figure = (figure + 1) % FIGURES.length;
        glide(grid, FIGURES[figure], 1 - Math.exp(-d / GRID_S));
        const push = 1 + KICK * 3 * kick, rate = way === 'water' ? WATER : way === 'grid' ? [GRID_FLOW, 0] : [WAVES, 0];
        flowA = (flowA + d * pace * rate[0] * push) % 1; flowB = (flowB + d * pace * rate[1]) % 1;
        // #354: the shadow pattern – another one: this one fades out first, then the new one comes (never two at once)
        const gWant = clamp(+gobo || 0, 0, 1), gKind = goboOf(shape, world);
        if (!gob) { gob = gKind; gobTo[0] = gobNow[0] = GOBO_MOVES[gob][0]; }
        gobThere = clamp(gobThere + (gob === gKind ? d : -d) / TURN, 0, 1);
        if (gobThere <= 0) { gob = gKind; gobTo[0] = gobNow[0] = GOBO_MOVES[gob][0]; }
        gobK += (gWant - gobK) * soft; if (gWant <= 0 && gobK < 0.004) gobK = 0;
        // on the beat (every second one when slow, never faster than GOBO_MIN), without music in a calm time of its own: wander, turn, wander, turn back
        if (hit) gobHits++;
        const gobGo = music ? hit && (per >= 1 || gobHits % 2 === 0) && clock - gobAt >= GOBO_MIN : clock - gobAt >= GOBO_SELF / tempo;
        if (gobK > 0 && gobGo) {
          const [, go, tw] = GOBO_MOVES[gob], s4 = gobStep % 4;
          if (s4 === 1 && tw) gobTo[0] += tw; else if (s4 === 3 && tw) gobTo[0] -= tw;
          else { gobTo[1] += go[0]; gobTo[2] += go[1]; }
          gobStep++; gobAt = clock;
        }
        if (drop > 0.8 && dropWas2 <= 0.5) { gobSize = 1 - gobSize; gobTo[3] = GOBO_SIZES[gobSize]; }   // the drop: the pattern changes its size
        dropWas2 = drop;
        if (gobK > 0) gobTo[1] += d * GOBO_DRIFT * tempo;   // and it drifts on slowly all the time
        const gs = 1 - Math.exp(-d / GOBO_GLIDE);
        for (let i = 0; i < 4; i++) gobNow[i] += (gobTo[i] - gobNow[i]) * (i === 3 ? 1 - Math.exp(-d / 0.5) : gs);
        for (const i of [1, 2]) if (gobNow[i] > GOBO_WRAP && gobTo[i] > GOBO_WRAP) { gobNow[i] -= GOBO_WRAP; gobTo[i] -= GOBO_WRAP; }   // (the pattern repeats: unseen)
        // a breath takes two beats: it is fullest on one, emptiest on the next (the beat pulls it into step)
        breath = (breath + d / (music ? 2 * gap / Math.min(per, BREATHS) : BREATH_SELF / tempo)) % 1;
        if (hit && way === 'breathe') breath += (Math.round(breath * 2) / 2 - breath) * 0.5;
        const swell = 0.5 - 0.5 * Math.cos(2 * Math.PI * breath);
        const src = [near[0], near[1] - 0.18, 0.95];
        const ca = place(phi, near, 0.4, 0.14), cb = place(-phi * 0.73 + 2.4, near, 0.46, 0.02), wk = ease(wayK);
        const goalA = way === 'breathe' ? place(2.2, near, 0.4, 0.14) : ca, goalB = way === 'breathe' ? place(4.4, near, 0.46, 0.02) : cb;
        // the breath holds the lights where they are fine to see
        // (they go there gliding, a second or so: never a swoop across the room)
        const go = 1 - Math.exp(-d / OFF_S);
        glide(offA, ca.map((v, i) => (goalA[i] - v) * wk), go); glide(offB, cb.map((v, i) => (goalB[i] - v) * wk), go);
        const a = ca.map((v, i) => v + offA[i]), b = cb.map((v, i) => v + offB[i]);
        if (way === 'breathe') more = 1 + (more - 1) * (1 - wk);   // the breath swells softly: no push on the beat
        const [dimA, dimB] = DIM[way], breathes = way === 'breathe' ? 0.3 + 1.0 * swell : 1;
        const fA = 1 + (dimA * breathes - 1) * wk, fB = 1 + (dimB * breathes - 1) * wk, still = way === 'circle' ? 1 : 1 - wk;   // the wave is the circle's
        out = { k: r3(k), a: [...a.map(r3), r3(1.0 * more * fA)], b: [...b.map(r3), r3(0.72 * more * fB)], ca: shown.a.map(r3), cb: shown.b.map(r3),
          haze: shown.haze.map(r3), wave: w < 1 ? [r3(-0.3 + 1.6 * w), 0.16, r3(shown.wave[0] * Math.sin(Math.PI * w) * more * still), 0] : [0, 0.16, 0, 0],
          move: [WAYS.indexOf(way), r3(way === 'circle' || way === 'breathe' ? 0 : wk), r3(near[0]), r3(near[1])],
          // ways – rings: how far each has run (-1: none); scan: where each sheet is in the depth (0 far … 1 near, a little
          // beyond both; -1: none); water: its two currents (turns), the beat's push; grid: its flow (turns), its angle,
          // the push, how far it is crossed; waves: their flow (turns), the push
          ways: way === 'water' ? [r5(flowA), r5(flowB), r3(kick), 0] : way === 'grid' ? [r5(flowA), r3(grid[0]), r3(kick), r3(grid[1])] : way === 'waves' ? [r5(flowA), r3(kick), 0, 0]
            : Array.from({ length: 4 }, (_, i) => (!rings[i] ? -1 : scans ? r3(rings[i].back ? 0.01 + rings[i].r * 1.1 : 1.1 - rings[i].r * 1.09) : r3(rings[i].r))),
          hues: way === 'water' || way === 'grid' || way === 'waves' ? [shift, 0, 0, 0] : Array.from({ length: 4 }, (_, i) => (rings[i] ? (rings[i].c + shift) % 3 : 0)),
          src: [...src.map(r3), 0],
          p: r3(p * there * there * (3 - 2 * there)), pat: [r3(n), r3(Math.min(1, broad * (1 + BROADER * low))), r3(went), r3(waver)], pat2: [fine, MOTIFS.indexOf(motif), r3(near[0]), r3(near[1])],
          tone: [...tone[0], ...tone[1], ...tone[2]], how: tone.slice(3),
          // #354: the shadow pattern – which (GOBOS), how strong, its angle and size; where it has wandered (cells)
          gobo: [GOBOS.indexOf(gob), r3(gobK * ease(gobThere)), r3(gobNow[0]), r3(gobNow[3])], gobo2: [r3(gobNow[1]), r3(gobNow[2]), 0, 0],
          mat: [stuff, r3(Math.min(1, deep * 1.5)), quick ? 1 : 0, r3(0.6 * deep)], grown: [r3(over)],
          faces: Array.from({ length: 16 }, (_, i) => r3(+(faces[i >> 2] || [])[i % 4] || 0)) };
        return out;
      },
    };
  }
  // the numbers as an output window takes them from a message: anything else is no light
  // (#354: gobo, gobo2 – the shadow pattern; #350: move – the way, how far it is there, where the motif is; ways – the rings' reach, the sheets' depth or how water, grid and waves flow;
  // hues – their colours' turn; src – where that light comes from, for its shadow)
  const SHAPE = { a: 4, b: 4, ca: 3, cb: 3, haze: 4, wave: 4, pat: 4, pat2: 4, tone: 9, how: 4, faces: 16, mat: 4, grown: 1, move: 4, ways: 4, hues: 4, src: 4, gobo: 4, gobo2: 4 };
  const BEFORE = { move: [0, 0, 0.5, 0.5], ways: [-1, -1, -1, -1], hues: [0, 0, 0, 0], src: [0.5, 0.3, 0.95, 0], gobo: [0, 0, 0, 1], gobo2: [0, 0, 0, 0] };   // a window that is not told: the circle, no shadow pattern
  function unpack(m) {
    if (!m || typeof m !== 'object' || !(m.k >= 0) || !(m.p >= 0) || !(m.k + m.p > 0)) return null;
    const out = { k: Math.min(1, m.k), p: Math.min(1, m.p) };
    for (const [n, len] of Object.entries(SHAPE)) {
      if (m[n] === undefined && BEFORE[n]) { out[n] = [...BEFORE[n]]; continue; }
      if (!Array.isArray(m[n]) || m[n].length !== len || !m[n].every(Number.isFinite)) return null;
      const far = n === 'mat' || n.startsWith('pat') || n.startsWith('gobo') ? 99 : 4; out[n] = m[n].map(v => clamp(v, -far, far));
    }
    out.wave[1] = Math.max(0.01, out.wave[1]);
    return out;
  }

  // ---------- which depth a picture gets ----------
  // A clip or picture of Dream's own has its depth worked out ahead. It fits the dream as long as the dream keeps its
  // shapes: up to these settings (measured with the real model, README "Depth light"); beyond them the dream's own
  // picture is asked live.
  const KEEPS = { strength: 0.6, mix: 0.5 };
  const keeps = (strength, mix) => strength <= KEEPS.strength && mix <= KEEPS.mix;
  // which map of a clip belongs to a moment: n maps, fps a second (0: a still picture)
  const indexAt = (info, t) => (info.fps > 0 ? clamp(Math.round((+t || 0) * info.fps), 0, info.n - 1) : 0);

  // o: {put(id, blob, near, faces): the map for the picture `id`, fetch, now}
  function feed({ put, to = '/depth', fetch = root.fetch && root.fetch.bind(root), now = () => performance.now() }) {
    const src = { url: '', info: null, at: -1e9, asking: false };
    let busy = false, waitUntil = 0, from = '', gotAt = -1e9, newest = 0;
    const nearOf = r => { const v = (r.headers.get('X-Near') || '').split(',').map(Number); return v.length === 2 && v.every(Number.isFinite) ? v : null; };
    const facesOf = r => (r.headers.get('X-Faces') || '').split(';').map(f => f.split(',').map(Number)).filter(f => f.length === 4 && f.every(Number.isFinite)).slice(0, 4);
    async function take(id, kind, ask) {
      const r = await ask();
      if (!r.ok) return r.status;
      const blob = await r.blob();
      if (id < newest) return 200;                      // a later picture has its map already
      newest = id; from = kind; gotAt = now();
      put(id, blob, nearOf(r), facesOf(r));
      return 200;
    }
    return {
      // the clip or picture that is the input now ('' for none); asked for again every few seconds until its maps are there
      source(url) {
        if (url !== src.url) Object.assign(src, { url, info: null, at: -1e9 });
        if (!url || src.info || src.asking || now() - src.at < 4000) return;
        src.asking = true; src.at = now();
        fetch('/depth/ahead?src=' + encodeURIComponent(url)).then(r => (r.ok ? r.json() : null))
          .then(info => { if (src.url === url && info && info.n > 0) src.info = info; })
          .catch(() => {}).finally(() => { src.asking = false; });
      },
      // the map that belongs to the source at this moment (s), or null
      at(t) { return src.info ? { key: src.info.key, i: indexAt(src.info, t) } : null; },
      // the stage shows the picture `id` (counted up): ref – the source's own map, or null: ask live
      async picture(id, blob, ref) {
        try {
          if (ref) {
            const s = await take(id, 'own', () => fetch(`/depth/ahead/${ref.key}/${ref.i}`));
            if (s === 200) return;
            src.info = null;                            // gone meanwhile: the live depth
          }
          if (busy || now() < waitUntil) return;
          busy = true;
          try {
            const s = await take(id, 'live', () => fetch(to, { method: 'POST', body: blob, headers: { 'Content-Type': 'application/octet-stream' } }));
            if (s === 503) waitUntil = now() + 5000;
          } finally { busy = false; }
        } catch (e) { waitUntil = now() + 5000; }       // Dream is gone for a moment
      },
      // #343: the map of this very picture, waited for ({blob, near, faces}; null: none) – with the AI off the input is
      // shown together with it. ref: the source's own map, as in `picture`; blob may be a function that makes it when it is needed
      async pair(blob, ref = null) {
        if (ref) {
          try {
            const r = await fetch(`/depth/ahead/${ref.key}/${ref.i}`);
            if (r.ok) { const got = { blob: await r.blob(), near: nearOf(r), faces: facesOf(r), own: true }; from = 'own'; gotAt = now(); return got; }
          } catch (e) { /* the live depth below */ }
          src.info = null;
        }
        if (busy || now() < waitUntil) return null;
        busy = true;
        try {
          const r = await fetch(to, { method: 'POST', body: typeof blob === 'function' ? await blob() : blob, headers: { 'Content-Type': 'application/octet-stream' } });
          if (r.status === 503) waitUntil = now() + 5000;
          if (!r.ok) return null;
          const got = { blob: await r.blob(), near: nearOf(r), faces: facesOf(r) };
          from = 'live'; gotAt = now();
          return got;
        } catch (e) { waitUntil = now() + 5000; return null; } finally { busy = false; }
      },
      // where the depth comes from right now: 'own', 'live' or '' (none for a while)
      get from() { return now() - gotAt < 3000 ? from : ''; },
    };
  }
  const api = { STEP, WAYS, GOBOS, GOBO_OF, GOBO_MOVES, GOBO_SIZES, GOBO_SELF, GOBO_MIN, goboOf, FIGURES, TEMPO, perBeat, RING_SELF, BREATH_SELF, LOOKS, MOTIFS, MATERIALS, MADE_OF, BODIES, GROWS, grownAt, WAVE_EVERY, WAVE_S, KEEPS, place, create, unpack, keeps, indexAt, feed };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.DreamDepthLight = api;
})(typeof window !== 'undefined' ? window : globalThis);
