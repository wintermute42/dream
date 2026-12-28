/* Dream – the autopilot's direction (#366). The autopilot does not roll dice: it plays the show in chapters. A chapter
   is one artistic idea – a motif, a style world, a movement of the camera, at most one layer that takes the motif
   apart (an effect or a transformation of the motif), a way of the depth light, how the colours behave – played as a
   theme with variations: each variation changes exactly one thing and keeps the rest, and the chapter has an arc
   (builds up, rises and falls, calms down). The next chapter is a contrast: what was used longest ago comes first, so
   everything Dream can do is played before anything repeats.

   Liveliness (0 calm … 1 wild) decides which means there are and how far they go: calm is light, depth and a slow
   camera; wild is the pull, the kaleidoscope, the tunnel. Nothing here flashes.

   Pure – the stage asks twice a second and does what comes back: tests/js/director.test.mjs.

     const d = DreamDirector.create({ rnd });
     d.catalog(cat)        what there is right now: { world: [..], layer: [..], body: [..], light: [..], style: [..],
                           motifs: [{ text, list }], names: { world: { key: label }, … }, bodyFor: world => [looks] }
     d.step(ctx)           ctx: { music ({ motifs, palette, moves, layers, light } of the music's character, #369), now (ms), level, mood (0..1, the music's or the autopilot's own wave), visits (bool),
                                  prompt (the motif that shows now), keep (true: the next chapter keeps that motif –
                                  the autopilot takes over what is there), brk (#374: in a break – { k: 0..1 how
                                  near the drop is }: the chapter's time stands, nothing changes, the picture thins
                                  out and tightens towards the drop; falsy: no break) }
                           → { targets: { strength, mix, zoom, rot, hue, drift, depth_light, depth_lines, depth_tempo, depth_gobo,
                                          body_amt, fx_amt },          numbers the sliders glide to
                               set: { prompt, inspire, world, style, depth_move, body_look, fx },   only what changed
                               visit: true once per chapter when a clip (or the camera) may come for a while,
                               fresh: true when a new chapter began (a fresh picture of the motif),
                               say: { title, why, now, next, part, parts, by }, chapter,
                               cur: the chapter as it stands now (after its variations so far) }
     d.prefer(list, n)     the next n chapters take their motifs from this list (a playlist a hand chose)
     d.offer(chapters, by) chapters planned elsewhere (Claude, the local model) – played before the rules plan again
     d.wants(now)          → true when a plan from elsewhere would be taken now (the queue is empty, the chapter half over)
     d.drop(now, { big })  the music's drop (#374) – big (after a break of six bars or more): the next part on the
                           drop, or the next chapter when this one is past its middle or has no part left, with a
                           peak that lifts the arc for a few seconds; a short drop: nothing changes here (an accent
                           is the stage's) → 'part' | 'chapter' | ''
     d.dropAhead(now)      → { how, motif }: what a big drop would bring now (the stage paints its still in the break)
     d.turn(now)           a new section of the music: the next variation now (never in a break)
     d.skip(now)           the next chapter now
     d.sees(advice)        what the look at the picture advises: 'key' | 'less_layer' | 'less_strength' | … (#367)
     d.memory() / d.restore(m)   what was played – kept by the stage across restarts
     DreamDirector.normalise(chapter, cat)   the gate for a chapter from elsewhere (as director.py's): repaired or null
     DreamDirector.fit(chapter, level, cat)  the same chapter with only the means this liveliness has

   A global `DreamDirector`. */
(function (root) {
  'use strict';
  const T = (text, vars) => (root.I18N ? root.I18N.t(text, vars) : vars ? text.replace(/\{(\w+)\}/g, (m, k) => (k in vars ? vars[k] : m)) : text);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const V = 1;
  const MOVES = ['still', 'drift', 'pull', 'push', 'turn', 'travel', 'tunnel'];
  const COLOURS = ['calm', 'shift', 'vivid'];
  const ARCS = ['rise', 'wave', 'fall'];
  const VARY = ['world', 'move', 'layer', 'body', 'light', 'colour', 'motif', 'style'];
  const OPTIONAL = ['world', 'style', 'layer', 'body', 'light'];
  const SECS = [60, 360], MAX_VARIATIONS = 5, MOTIF_WORDS = [6, 30];
  // where each means sits on liveliness: [from, to]
  const RANGE = {
    move: { still: [0, 0.45], drift: [0, 0.7], pull: [0, 1], push: [0.2, 1], turn: [0.25, 1], travel: [0.3, 1], tunnel: [0.55, 1] },
    layer: { '': [0, 1], waves: [0, 1], trails: [0, 0.8], mirror: [0.25, 0.9], mandala: [0.25, 1], hue: [0.2, 1], kaleido: [0.3, 1], feedback: [0.3, 1],
      tunnel: [0.45, 1], raster: [0.45, 1], rgb: [0.55, 1], pixel: [0.6, 1], glitch: [0.7, 1] },
    colour: { calm: [0, 0.6], shift: [0, 1], vivid: [0.45, 1] },
  };
  // layers that take the motif apart: of these and a transformed motif (body) a chapter has one at a time, never two
  const ABSTRACT = ['kaleido', 'mandala', 'mirror', 'tunnel', 'feedback', 'raster', 'rgb', 'pixel', 'glitch'];
  const PEAK_MS = 9000;                 // #374: how long the peak of a big drop lifts the arc
  const SEE_STRENGTH = [0.07, 0.14];   // #367: one step of more or less transformation after a look at the picture, and the most
  const LINE_WAYS = ['rings', 'grid', 'waves', 'scan'];   // ways of the light that also draw the patterns along the contours
  const GOBO_WAYS = ['circle', 'breathe', 'water'];       // #354: ways of the light that also throw the shadow patterns
  const MOVE_NAMES = { still: () => T('the camera stands'), drift: () => T('a slow drift'), pull: () => T('a pull inwards'), push: () => T('a push outwards'),
    turn: () => T('the picture turns'), travel: () => T('a journey inwards'), tunnel: () => T('a flight through the tunnel') };
  const COLOUR_NAMES = { calm: () => T('the colours rest'), shift: () => T('the colours wander'), vivid: () => T('the colours glow') };
  const allowed = (kind, v, L) => { const r = (RANGE[kind] || {})[v]; return !r || (L >= r[0] - 1e-9 && L <= r[1] + 1e-9); };
  const abstracting = c => !!c.body || ABSTRACT.includes(c.layer);

  // ---------- the gate: a chapter from elsewhere ----------
  const text = (v, n) => (typeof v === 'string' ? v.replace(/[\x00-\x1f\x7f<>{}[\]`\\]/g, ' ').split(/\s+/).filter(Boolean).join(' ').slice(0, n).trim() : '');
  function motifOf(v) {
    const ws = text(v, 400).split(' ').filter(Boolean);
    return ws.length < MOTIF_WORDS[0] ? '' : ws.slice(0, MOTIF_WORDS[1]).join(' ').replace(/[ ,;:–-]+$/, '');
  }
  const has = (cat, kind, v) => typeof v === 'string' && ((OPTIONAL.includes(kind) && v === '') || ((cat && cat[kind]) || []).includes(v));
  function value(kind, v, cat) {
    if (kind === 'motif') return motifOf(v) || null;
    if (kind === 'move') return MOVES.includes(v) ? v : null;
    if (kind === 'colour') return COLOURS.includes(v) ? v : null;
    return has(cat, kind, v) ? v : null;
  }
  /** a chapter as the format says, every value one the catalog has – or null */
  function normalise(ch, cat) {
    if (!ch || typeof ch !== 'object') return null;
    const motif = motifOf(ch.motif);
    if (!motif) return null;
    const pick = (kind, v, d) => { const x = value(kind, v, cat); return x === null ? d : x; };
    const out = { v: V, title: text(ch.title, 60) || titleOf(motif), why: text(ch.why, 140), motif,
      inspire: (Array.isArray(ch.inspire) ? ch.inspire : []).map(w => text(w, 32).replace(/[|,;()]/g, ' ').trim()).filter(Boolean).slice(0, 2),
      world: pick('world', ch.world, ''), style: pick('style', ch.style, ''), move: pick('move', ch.move, 'drift'), layer: pick('layer', ch.layer, ''),
      body: pick('body', ch.body, ''), light: pick('light', ch.light, ''), colour: pick('colour', ch.colour, 'shift'),
      arc: ARCS.includes(ch.arc) ? ch.arc : 'wave', secs: clamp(Math.round(+ch.secs) || 180, SECS[0], SECS[1]), variations: [] };
    if (out.body && ABSTRACT.includes(out.layer)) out.layer = '';          // one at a time
    const cur = { ...out };
    for (const va of Array.isArray(ch.variations) ? ch.variations : []) {
      if (out.variations.length >= MAX_VARIATIONS || !va || !VARY.includes(va.vary)) continue;
      const to = value(va.vary, va.to, cat);
      if (to === null || to === cur[va.vary]) continue;                     // nothing changes: no variation
      const then = { ...cur, [va.vary]: to };
      if (then.body && ABSTRACT.includes(then.layer)) continue;             // would be two at a time
      cur[va.vary] = to;
      out.variations.push({ vary: va.vary, to, say: text(va.say, 80) });
    }
    return out;
  }
  // a chapter without a title is called after its motif: its first clause, a few words, never ending on a small word
  const SMALL = ['a', 'an', 'the', 'of', 'in', 'on', 'at', 'to', 'from', 'with', 'and', 'or', 'by', 'for', 'into', 'over', 'under', 'above', 'full', 'made'];
  // #364: picture ideas of the rules' own – a scene one can name (concrete, strange, sometimes drastic: as dreams
  // are), and a picture language to paint it in. Every chapter of the rules pairs one of each, the one used longest
  // ago first: a dozens-by-dozens grid of looks instead of one. All invented for this file.
  const SCENES = [
    'a whale swimming through the nave of a flooded cathedral', 'a giant hand rising out of a wheat field holding a small house',
    'a staircase of open books spiralling into storm clouds', 'a deer with antlers of burning candles standing in a kitchen',
    'a city growing upside down from the ceiling of a cave', 'an old woman knitting a river that flows out of the window',
    'a horse made of smoke galloping across a frozen lake', 'a bathtub sailing on a sea of red poppies',
    'a tower of stacked chairs reaching to the moon', 'a man with a birdcage for a head and a bird flying out of it',
    'a forest of giant teeth under a pink sky', 'a train crossing a desert on the back of a sleeping giant',
    'a crowd of faceless dancers in a ballroom filling with water', 'an octopus conducting an orchestra of empty suits',
    'a child pulling the sun on a string like a balloon', 'a house with long bird legs walking through fog',
    'a wolf wearing a wedding dress on a rooftop at dawn', 'a library where the shelves are waterfalls',
    'a heart-shaped fruit cut open with a small city inside', 'two giant chess pieces kissing on a salt plain',
    'a swarm of keys flying out of an open mouth', 'a lighthouse standing in a field of sunflowers with eyes',
    'a snail carrying a tiny lit theatre on its back', 'a skeleton watering flowers that grow from its ribs',
    'a road of piano keys leading into a mountain', 'a woman whose hair is a black thundercloud with lightning',
    'a fish market in the sky with boats moored to chimneys', 'an elephant on stilts crossing a mirror lake',
    'a room where the furniture melts into the floor like wax', 'a diver floating among the stars holding a red umbrella',
    'a fox asleep inside a broken clock in the snow', 'a carnival carousel overgrown by a jungle',
    'a pair of giant scissors cutting the horizon in two', 'a bride and groom made of bees on a church step',
    'a moth the size of a house resting on a street lamp', 'a ladder leaning against a huge eye in the night sky',
  ];
  // the dark side of dreaming: what frightens, disgusts or shames – now and then, as in a night's dreams (one chapter in
  // six or so), never as the rule
  const DARK = [
    'a dentist with too many hands pulling glowing teeth from a screaming mouth', 'a dinner party where the guests wear the skinned faces of animals',
    'a naked mannequin family burning at a breakfast table', 'a child standing at the foot of a bed where a huge black dog with human eyes sits',
    'a bathtub overflowing with eels and a drowned wedding dress', 'a surgeon sewing a second mouth onto a sleeping man',
    'a crowd of faceless people in grey coats pointing at one screaming child', 'a porcelain doll with a cracked face and spiders crawling out of its eye',
    'a butcher with a pig head selling bouquets of raw meat', 'a woman vomiting a river of black birds in a white tiled room',
    'an endless school corridor where every door is a mouth with teeth', 'a man falling past the windows of a tower made of his own faces',
    'a bedroom slowly filling with black water while someone sleeps floating', 'a giant baby with an old man face crawling over a motorway',
    'a priest with a goat skull head blessing a supermarket aisle', 'a row of hanged puppets above a birthday cake with too many candles',
    'a mother made of wasps holding a pram', 'a staircase of human backs leading down into a red glowing cellar',
    'a clown weeping blood in an empty swimming pool', 'a forest where the trees are giant fingers with rotting nails',
  ];
  const DARK_SHARE = 0.15;
  const IMPROVISE = 0.75;                             // most scenes and languages are improvised, the rest thrown from the lists
  // scenes in motion – the livelier the autopilot, the more often one of these: bodies, faces, nature, weather and forms
  // that move by themselves, so that the dream has something to carry on moving
  const MOVING = [
    'a dancer spinning so fast her silk dress becomes a whirlpool of petals', 'a crowd dancing barefoot in warm summer rain on a rooftop',
    'two acrobats flying between swings high above a desert canyon', 'a beautiful face slowly turning while butterflies land on its eyelashes',
    'a goddess with many arms juggling small planets above a lotus pond', 'a horned forest deity walking while moss and flowers grow in each footprint',
    'a herd of wild horses galloping through surf at sunrise', 'a flock of starlings forming a giant face in the evening sky',
    'a whale breaching out of a sea of clouds', 'a cheetah leaping across a river in slow motion, spray frozen in the air',
    'a coral reef breathing, its polyps opening and closing in colour waves', 'jellyfish rising like lanterns through a sunlit lagoon',
    'ferns unfurling in fast time lapse on a rainforest floor', 'a giant flower opening and releasing a storm of glowing pollen',
    'a tornado made of autumn leaves crossing a golden field', 'lightning branching into the shape of a tree over a black sea',
    'a waterfall falling upwards into a rainbow', 'a volcano erupting ribbons of molten gold under the northern lights',
    'snow falling on a cherry tree in full blossom at night', 'sand dunes rippling like a living animal in a strong wind',
    'an iridescent geometric flower folding and unfolding in the sky', 'a cathedral of soap bubbles drifting and merging over a meadow',
    'liquid mercury drops dancing on a drum skin', 'a kinetic sculpture of brass rings turning around a sleeping lion',
    'paper birds unfolding from a book and flying out of a window', 'ink dropped into water blooming into a forest',
    'a skateboarder flying through a tunnel of ocean wave', 'a drummer whose beats throw out rings of coloured sand',
    'a giant koi swimming through the streets of a flooded lantern-lit city', 'a dragon kite made of fire wheeling over a beach festival',
    'a face made of flowing water smiling as fish swim through it', 'a peacock fanning a tail of tiny mirrors that reflect galaxies',
    'a city folding up like origami while people keep walking', 'dandelion seeds carrying tiny people over a valley',
    'hands made of smoke shaping a bowl of light on a potter wheel', 'a breakdancer frozen mid spin above a crowd, motion trails behind',
    'a forest of tall grasses waving in a wind made visible as silver lines', 'a sea turtle gliding over the ruins of a sunken temple',
    'a carnival parade of giant puppets dancing through a narrow street', 'a mountain range breathing under a blanket of fast moving clouds',
  ];
  const TONGUES = [
    'bold comic book panel, halftone dots and speech of colour', 'thick oil paint with visible palette knife strokes', 'medieval woodcut print, black ink on rough paper',
    'cut paper collage from old magazines, torn edges', 'stop motion clay figures on a miniature set, shallow depth of field', 'japanese woodblock print, flat colours and fine outlines',
    'baroque painting, dramatic candle light and deep shadows', 'hand embroidered tapestry, coloured wool threads', 'paper cut silhouette theatre, backlit layers',
    'stained glass window, lead lines and glowing colours', 'soviet space poster, limited colours, bold shapes', 'charcoal drawing, smudged and rough on grey paper',
    'screen print poster in three flat colours', 'ceramic tile mosaic, cracked glaze', 'scientific engraving from an old encyclopedia, fine hatching',
    'tarot card illustration with an ornate border', 'renaissance fresco, cracked plaster and pale pigments', 'expressionist film still, tilted sets and painted shadows',
    'linocut in two colours, red and black', 'surreal matte painting, wide lens, sharp long shadows', 'naive folk art on wood, bright flat colours',
    'chalk drawing on a blackboard, dusty lines', 'ink wash on wet paper, bleeding edges', 'puppet theatre scene with painted cardboard scenery',    // (a painted still grounds the dream: photographs and film hold now too)
    'harsh flash photograph, 1970s press photo, grain', 'technicolor film still from a 1950s melodrama', 'black and white horror film still, hard light, deep fog',
    'polaroid photograph, faded colours, light leaks', 'hyperrealistic oil painting, cold light, uncanny detail', 'dutch still life painting, dark background, rotting fruit and insects',
    'wide angle street photograph at night, neon and wet asphalt', 'anatomical wax model in a museum showcase', 'giallo film poster, saturated red and green',
    'grotesque etching in the manner of old war prints, aquatint', 'dark fairy tale book illustration, ink and watercolour', 'surreal collage of vintage medical illustrations',
    // not only paintings: photography, film, sculpture, light, matter – whatever makes the picture strong
    'high speed photograph, frozen splash, crisp detail', 'macro photograph, shallow depth of field, dew drops', 'underwater photograph, sun rays through the surface',
    'nature documentary still, telephoto lens, golden hour', 'long exposure dance photograph, motion blur and sharp faces', 'cinematic wide shot, anamorphic lens, dramatic sky',
    'fashion editorial photograph, bold colours, studio flash', 'aerial drone photograph looking straight down', 'infrared photograph, white foliage, dark sky',
    'iridescent glass sculpture, light refracting in rainbow edges', 'holographic foil, shifting rainbow sheen', 'polished chrome and liquid metal, studio reflections',
    'claymation with thumbprints, bright plasticine colours', 'paper craft diorama, layered cut paper, soft shadows', 'scanning electron microscope image, false colour',
    'thermal camera image, heat colours', 'music video still, smoke and coloured spotlights', 'bas relief carved in white marble, raking light',
    'woven textile of iridescent threads, close up texture', 'botanical illustration come alive, fine lines and watercolour', 'tilt shift photograph, tiny world, saturated',
    // styles and movements: from anime to surrealism
    'hand drawn anime film still, soft cel shading, painted sky', 'manga page, bold ink lines and screentone', 'surrealist painting, melting forms and long shadows on an endless plain',
    'pop art, bold outlines and flat bright colours', 'art nouveau poster, flowing lines and ornamental frame', 'cubist painting, broken planes and several views at once',
    'impressionist painting, dabs of light and colour', 'pointillism, tiny dots of pure colour', 'psychedelic 1960s concert poster, warped letters of colour',
    'art deco poster, gold and black, streamlined shapes', 'retro sci-fi pulp magazine cover, painted', 'pixel art, limited palette, crisp pixels',
    'low poly 3d render, faceted shapes, soft light', 'vaporwave, pastel gradients and marble busts', 'graffiti mural on a concrete wall, spray paint',
    'children book illustration, gouache, warm and soft', 'gothic cathedral painting, dark gold and deep red', 'bauhaus composition, primary colours and simple forms',
    'expressionist woodcut, jagged black shapes', 'dreamy 3d animated film still, big eyes, soft volumetric light',
  ];
  // improvising: the rules put a scene together out of building blocks – who or what, doing what, where, with which
  // turn and in which light – and a picture language out of a medium and a manner. Tens of thousands of scenes and
  // hundreds of languages, none of them written down whole; the fixed lists above are only an occasional throw
  const WHO = ['a dancer', 'a crowd of dancers', 'an old fisherman', 'a child', 'two lovers', 'a giant', 'a goddess', 'a masked figure',
    'a beautiful face', 'a choir', 'a herd of horses', 'a whale', 'a fox', 'a tiger', 'a swarm of birds', 'a shoal of fish', 'a snake',
    'a moth', 'an octopus', 'a jellyfish', 'a stag', 'an owl', 'a tree', 'a field of flowers', 'a coral reef', 'a mushroom forest',
    'a mountain', 'a river', 'a storm', 'a cloud', 'a wave', 'a volcano', 'a glass sphere', 'a spiral of mirrors', 'a paper boat',
    'a clockwork bird', 'a house', 'a lighthouse', 'a staircase', 'a carousel', 'a kite', 'a ribbon of silk', 'a crystal flower'];
  const DOES_CALM = ['floating', 'sleeping', 'slowly turning', 'breathing', 'drifting', 'growing', 'unfolding', 'listening', 'melting slowly', 'standing still'];
  const DOES_WILD = ['dancing', 'spinning', 'leaping', 'galloping', 'flying', 'exploding into petals', 'shattering into birds', 'running',
    'swirling', 'bursting out of the ground', 'diving', 'breaking into a thousand pieces', 'rising', 'tumbling', 'whirling'];
  const WHERE = ['in a flooded ballroom', 'over a desert of salt', 'in a night market', 'through a forest of glass', 'on a frozen lake',
    'inside a giant seashell', 'above the clouds', 'in an empty swimming pool', 'on the roof of a city at dawn', 'in a field of sunflowers',
    'at the bottom of the sea', 'in a hall of mirrors', 'on a train through the snow', 'in a greenhouse at night', 'on the surface of the moon',
    'in a cathedral made of trees', 'on a beach of black sand', 'in a tiny kitchen', 'between skyscrapers', 'in a cave of crystals',
    'over a waterfall', 'in a bamboo grove in the rain', 'on a stage with red curtains', 'in a library without walls', 'in a valley of fog'];
  const TURN = ['made of water', 'made of smoke', 'made of glass', 'made of flowers', 'made of paper', 'made of light', 'made of sand',
    'covered in moss', 'as big as a building', 'as small as a thumb', 'upside down', 'with wings of fire', 'with a city on its back',
    'with eyes all over', 'with roots instead of feet', 'trailing ribbons of colour', 'reflected a hundred times', 'turning into birds',
    'turning into waves', 'wrapped in silk', 'with a halo of insects', 'in many copies', '', '', ''];
  const AIR = ['at golden hour', 'in heavy rain', 'under a storm with lightning', 'in falling snow', 'in thick fog', 'under the northern lights',
    'in harsh midday sun', 'at blue hour', 'by candle light', 'in a sandstorm', 'under a rainbow', 'in moonlight', 'in a whirl of leaves', ''];
  const MEDIUM = ['oil painting', 'watercolour', 'ink drawing', 'woodcut', 'linocut', 'etching', 'collage', 'photograph', 'film still',
    'anime film still', 'manga panel', 'comic panel', 'poster', 'mosaic', 'stained glass', 'tapestry', 'clay animation', 'paper cut',
    '3d render', 'pixel art', 'chalk drawing', 'fresco', 'screen print', 'marble relief', 'glass sculpture', 'embroidery'];
  const MANNER = ['surrealist', 'baroque', 'art nouveau', 'art deco', 'cubist', 'impressionist', 'expressionist', 'pop art', 'bauhaus',
    'japanese', 'medieval', 'renaissance', 'soviet', 'psychedelic', '1970s', '1950s', 'victorian', 'futurist', 'minimal', 'naive',
    'gothic', 'vaporwave', 'high speed', 'macro', 'underwater', 'infrared', 'long exposure', 'black and white', 'hand drawn', 'iridescent'];
  const FINISH = ['bold colours', 'muted colours', 'two colours', 'deep shadows', 'soft light', 'grain and dust', 'sharp detail',
    'visible brush strokes', 'flat shapes', 'fine lines', 'gold leaf', 'rainbow sheen', 'motion blur', 'shallow depth of field'];
  function titleOf(motif) {
    const ws = String(motif).split(/[,.;:(]/)[0].trim().split(/\s+/).slice(0, 6);
    while (ws.length > 1 && SMALL.includes(ws[ws.length - 1].toLowerCase())) ws.pop();
    const t = ws.join(' ');
    return t.charAt(0).toUpperCase() + t.slice(1);
  }
  /** the same chapter with only what this liveliness has: a means out of range becomes the nearest that is in */
  function fit(ch, L, cat) {
    const near = (kind, v) => {
      if (allowed(kind, v, L)) return v;
      const list = kind === 'move' ? MOVES : kind === 'colour' ? COLOURS : ['', ...((cat && cat.layer) || [])];
      const ok = list.filter(x => allowed(kind, x, L));
      const at = list.indexOf(v);
      return ok.sort((a, b) => Math.abs(list.indexOf(a) - at) - Math.abs(list.indexOf(b) - at))[0] ?? (kind === 'layer' ? '' : v);
    };
    const out = { ...ch, move: near('move', ch.move), layer: near('layer', ch.layer), colour: near('colour', ch.colour), variations: [] };
    if (out.body && ABSTRACT.includes(out.layer)) out.layer = '';          // the nearest must not make it two at a time
    const cur = { ...out };
    for (const va of ch.variations || []) {
      const to = RANGE[va.vary] ? near(va.vary, va.to) : va.to;
      if (to === cur[va.vary]) continue;
      const then = { ...cur, [va.vary]: to };
      if (then.body && ABSTRACT.includes(then.layer)) continue;
      cur[va.vary] = to; out.variations.push({ ...va, to });
    }
    return out;
  }

  // ---------- where the sliders go: the chapter as it stands now, its arc (0..1) and liveliness ----------
  function arcAt(arc, p) {
    p = clamp(p, 0, 1);
    if (arc === 'rise') return 0.2 + 0.8 * p * p;
    if (arc === 'fall') return 1 - 0.75 * p * p;
    return 0.3 + 0.7 * Math.sin(Math.PI * clamp(p * 1.05, 0, 1));           // wave: up, and down again towards the end
  }
  function targets(cur, a, L, sign = 1, bias = null) {
    const w = 0.4 + 0.9 * L, heavy = abstracting(cur), more = (bias && bias.strength) || 0, go = (bias && bias.move) || 0;
    let M = {
      still: [0, 0, 0.75], drift: [0.003, 0.1 + 0.25 * a, 0.7], pull: [0.006 + 0.022 * a * w, 0.1, 0.5], push: [-(0.005 + 0.018 * a * w), 0.15, 0.5],
      turn: [0.004, 0.3 + 1.0 * a * w, 0.45],   // (faster and the motif is lost in the turning)
      travel: [0.012 + 0.02 * a, 0.2 + 0.5 * a, 0.45], tunnel: [0.035 + 0.025 * a, 0.2 + 0.8 * a * L, 0.35],
    }[cur.move] || [0.003, 0.1, 0.6];
    // #367: the picture stood still – the camera moves at least a little, whatever the chapter's movement is
    if (go > 0) M = [(M[0] < 0 ? -1 : 1) * Math.max(Math.abs(M[0]), 0.012 * go), Math.max(M[1], 0.25 * go), Math.max(M[2], 0.7)];
    return {
      // a layer already takes the motif apart: the transformation stays lower, so the motif is still there under it
      strength: clamp(0.3 + 0.26 * a * (0.5 + 0.8 * L) - (heavy ? 0.06 : 0) + more, 0.22, heavy ? 0.58 : 0.7),
      mix: clamp(0.5 - 0.22 * a, 0.15, 0.6),
      zoom: clamp(M[0], -0.04, 0.06), rot: clamp(sign * M[1], -3, 3), drift: M[2],
      // the colours wander only as far as the motif keeps its own (the colour rotation of the effects is for more)
      hue: cur.colour === 'calm' ? 0.6 : cur.colour === 'vivid' ? 3 + 5 * a * (0.5 + 0.5 * L) : 1.5 + 2.5 * a,
      depth_light: cur.light ? 0.2 + 0.55 * a : 0,
      depth_lines: cur.light && LINE_WAYS.includes(cur.light) ? 0.15 + 0.4 * a : 0,
      depth_tempo: clamp(0.7 + 1.6 * L * a, 0.5, 4),
      // #354: the shadow patterns with the calm ways of the light (the others draw enough over the motif)
      depth_gobo: cur.light && GOBO_WAYS.includes(cur.light) ? 0.25 + 0.35 * a : 0,
      body_amt: cur.body ? 0.3 + 0.5 * a : 0,
      fx_amt: cur.layer ? 0.3 + 0.6 * a * (0.5 + 0.5 * L) : 0,
    };
  }

  // #374: the break – the picture thins out (fewer effects, less light, a quieter camera, less transformation) and a
  // slow pull inwards tightens towards the drop (k: 0 the break began … 1 the drop is due). Liveliness says how far:
  // calm hardly changes anything. Only numbers – nothing flashes.
  function sparse(t, L, k) {
    const s = 0.1 + 0.8 * clamp(L, 0, 1), q = clamp(+k || 0, 0, 1);
    return { ...t,
      strength: clamp(t.strength - 0.12 * s, 0.2, 0.7), mix: clamp(t.mix + 0.2 * s, 0.15, 0.75),
      zoom: clamp(t.zoom * (1 - 0.8 * s) + s * (0.002 + 0.008 * q), -0.04, 0.06), rot: t.rot * (1 - 0.85 * s), drift: t.drift * (1 - 0.5 * s),
      hue: t.hue * (1 - 0.7 * s), depth_light: t.depth_light * (1 - 0.7 * s), depth_lines: t.depth_lines * (1 - 0.8 * s),
      depth_tempo: Math.max(0.5, t.depth_tempo * (1 - 0.5 * s)), body_amt: t.body_amt * (1 - 0.6 * s), fx_amt: t.fx_amt * (1 - 0.85 * s) };
  }

  function create(o = {}) {
    const rnd = o.rnd || Math.random;
    let cat = { world: [], layer: [], body: [], light: [], style: [], motifs: [], names: {}, bodyFor: null };
    const st = { ch: null, by: '', at: 0, dur: 0, part: -1, cur: null, sign: 1, n: 0, sent: {}, gave: {}, queue: [], next: null, visited: false,
      used: {}, motifs: [], less: {}, bias: { strength: 0, move: 0 }, prefer: null, hist: [], stepAt: 0, brkWas: false, peak: -Infinity, ctx: {} };
    const name = (kind, v) => ((cat.names || {})[kind] || {})[v] || v;
    // what was used longest ago comes first; never-used first of all; among equals the dice
    const age = (kind, v) => { const u = (st.used[kind] || {})[v]; return u === undefined ? 1e9 : st.n - u; };
    function oldest(kind, list, not = []) {
      const c = list.filter(v => !not.includes(v));
      if (!c.length) return list[0];
      const top = Math.max(...c.map(v => age(kind, v)));
      const best = c.filter(v => age(kind, v) >= Math.min(top, Math.max(2, top - 1)));
      return best[Math.floor(rnd() * best.length) % best.length];
    }
    const mark = (kind, v) => { (st.used[kind] = st.used[kind] || {})[v] = st.n; };
    const bodies = world => (cat.bodyFor ? cat.bodyFor(world) : cat.body) || [];
    // a scene improvised from the blocks (the livelier, the more it moves), the block used longest ago first
    function improvise(L) {
      const pick = (kind, list) => { const v = oldest(kind, list); mark(kind, v); return v; };
      const who = pick('who', WHO), does = pick('does', rnd() < 0.2 + 0.7 * L ? DOES_WILD : DOES_CALM), where = pick('where', WHERE);
      const turn = rnd() < 0.7 ? pick('turn', TURN) : '', air = rnd() < 0.6 ? pick('air', AIR) : '';
      return [who, turn, does, where, air].filter(Boolean).join(' ');
    }
    function language() {
      const pick = (kind, list) => { const v = oldest(kind, list); mark(kind, v); return v; };
      return `${pick('manner', MANNER)} ${pick('medium', MEDIUM)}, ${pick('finish', FINISH)}`;
    }
    function motif(L, list) {
      const pool = (cat.motifs || []).filter(m => m && m.text && !st.motifs.includes(m.text) && (!list || m.list === list));
      const all = pool.length ? pool : (cat.motifs || []).filter(m => m && m.text && (!list || m.list === list));
      if (!all.length) return null;
      if (list) return all[Math.floor(rnd() * all.length) % all.length];
      const lists = [...new Set(all.map(m => m.list || ''))];
      const l = oldest('list', lists), of = all.filter(m => (m.list || '') === l);
      return of[Math.floor(rnd() * of.length) % of.length];
    }

    /** the rules plan a chapter: a contrast to what was, a theme with variations */
    function plan(ctx) {
      const L = clamp(+ctx.level || 0, 0, 1), own = ctx.keep && ctx.prompt ? String(ctx.prompt) : '';
      const from = !own && st.prefer && st.prefer.left > 0 && (cat.motifs || []).some(x => x && x.list === st.prefer.list) ? st.prefer.list : undefined;
      if (from) st.prefer.left--;
      const m = own ? null : motif(L, from);
      // #369: the music inspires – its character brings motifs, colours, moves, layers and lights of its own; the rules
      // take them more often than not, within what the liveliness allows, and still what was used longest ago first
      const mus = ctx.music && typeof ctx.music === 'object' ? ctx.music : null;
      const lean = (kind, list, of) => { const l = mus && Array.isArray(of) ? list.filter(v => of.includes(v)) : []; return l.length && rnd() < 0.7 ? l : list; };
      const scene = !own && !from && (!m || rnd() < (mus ? 0.45 : 0.85)) ? (rnd() < DARK_SHARE ? oldest('dark', DARK) : rnd() < IMPROVISE ? improvise(L) : rnd() < 0.25 + 0.6 * L ? oldest('moving', MOVING) : oldest('scene', SCENES)) : '';
      if (scene) mark('scene', scene);
      const made = rnd() < IMPROVISE, tongue = made ? language() : oldest('tongue', TONGUES); if (!made && (scene || mus)) mark('tongue', tongue);
      const tune = !own && !from && !scene && mus && Array.isArray(mus.motifs) && mus.motifs.length && (!m || rnd() < 0.4) ? oldest('tune', mus.motifs) : '';
      if (tune) mark('tune', tune);
      const hues = tune && Array.isArray(mus.palette) ? mus.palette.slice().sort(() => rnd() - 0.5).slice(0, 2).join(' and ') : '';
      const text0 = own || (scene ? scene + ', ' + tongue : tune ? tune + (hues ? ', ' + hues : '') + ', ' + tongue : m ? m.text : (ctx.prompt || 'slow flowing shapes of light in the dark, soft colours'));
      const ok = (kind, list) => lean(kind, list.filter(v => allowed(kind, v, L)), mus && { move: mus.moves, layer: mus.layers }[kind]);
      const c = { v: V, motif: motifOf(text0) || text0, list: m && !tune && !scene ? m.list || '' : '', title: titleOf(text0), why: '', inspire: [],
        world: cat.world.length ? oldest('world', cat.world) : '', style: '', move: oldest('move', ok('move', MOVES)),
        colour: oldest('colour', ok('colour', COLOURS)), arc: oldest('arc', ARCS), layer: '', body: '', light: '' };
      // one thing that takes the motif apart, or none: a clear chapter, an effect, a transformed motif – in turn
      const kinds = ['clear', 'layer', ...(bodies(c.world).length ? ['body'] : [])];
      const kind = scene && rnd() < 0.5 ? 'clear' : oldest('kind', kinds);
      mark('kind', kind);
      const soft = ok('layer', cat.layer).filter(l => !ABSTRACT.includes(l)), hard = ok('layer', cat.layer).filter(l => ABSTRACT.includes(l));
      if (kind === 'layer' && hard.length && !scene) c.layer = oldest('layer', hard);   // a scene begins as a scene: what takes it apart comes as a variation
      else if (kind === 'body') { c.body = oldest('body', bodies(c.world)); if (soft.length && rnd() < 0.4) c.layer = oldest('layer', soft); }
      else if (soft.length && rnd() < 0.5) c.layer = oldest('layer', soft);
      if (cat.light.length && rnd() < 0.75) c.light = oldest('light', lean('light', cat.light, mus && mus.light));
      if (cat.style.length && rnd() < 0.3) c.style = oldest('style', cat.style);
      c.secs = clamp(Math.round((250 - 130 * L) * (0.85 + 0.3 * rnd())), SECS[0], SECS[1]);
      // variations: 2 calm … 4 wild, each another kind of change, the kind used longest ago first
      const cur = { ...c }, n = 2 + Math.round(2 * L), vs = [], done = [];
      for (let i = 0; i < n; i++) {
        const can = VARY.filter(k => !done.includes(k) && option(k, cur, L, c.list) !== null);
        if (!can.length) break;
        const k = oldest('vary', can), to = option(k, cur, L, c.list);
        done.push(k); mark('vary', k); cur[k] = to;
        vs.push({ vary: k, to, say: '' });
      }
      c.variations = vs;
      return c;
    }
    /** another value of this kind for the chapter as it stands – or null when there is none */
    function option(kind, cur, L, list) {
      const others = l => l.filter(v => v !== cur[kind]);
      if (kind === 'world') {                            // a world shows in the depth light and in the transformed motif: only with one of them
        const l = others(cat.world).filter(w => !cur.body || bodies(w).includes(cur.body));
        return l.length && (cur.light || cur.body) ? oldest('world', l) : null;
      }
      if (kind === 'move') { const l = others(MOVES.filter(v => allowed('move', v, L))); return l.length ? oldest('move', l) : null; }
      if (kind === 'colour') { const l = others(COLOURS.filter(v => allowed('colour', v, L))); return l.length ? oldest('colour', l) : null; }
      if (kind === 'light') { const l = others(['', ...cat.light]); return cat.light.length ? (cur.light && rnd() < 0.25 ? '' : oldest('light', l.filter(Boolean)) ?? null) : null; }
      if (kind === 'style') return cat.style.length ? (cur.style ? '' : oldest('style', cat.style)) : null;
      if (kind === 'layer') {
        const l = others(cat.layer.filter(v => allowed('layer', v, L) && !(cur.body && ABSTRACT.includes(v))));
        if (cur.layer && (rnd() < 0.3 || !l.length)) return '';
        return l.length ? oldest('layer', l) : null;
      }
      if (kind === 'body') {
        if (cur.body) return '';
        const l = bodies(cur.world);
        return l.length && !ABSTRACT.includes(cur.layer) ? oldest('body', l) : null;
      }
      if (kind === 'motif') { const m = motif(L, list || undefined); return m && m.text !== cur.motif ? motifOf(m.text) || null : null; }
      return null;
    }
    function sayOf(va) {
      if (va.say) return va.say;
      const k = va.vary, v = va.to;
      if (k === 'world') return T('the same motif in the world “{w}”', { w: name('world', v) });
      if (k === 'move') return MOVE_NAMES[v]();
      if (k === 'colour') return COLOUR_NAMES[v]();
      if (k === 'layer') return v ? T('through the effect “{e}”', { e: name('layer', v) }) : T('without the effect');
      if (k === 'body') return v ? T('the motif becomes “{b}”', { b: name('body', v) }) : T('the motif as it is');
      if (k === 'light') return v ? T('the light moves as “{l}”', { l: name('light', v) }) : T('without the depth light');
      if (k === 'style') return v ? T('painted as “{s}”', { s: name('style', v) }) : T('without the picture style');
      return T('a related motif');
    }
    const themeSay = c => [MOVE_NAMES[c.move](), c.body ? T('the motif as “{b}”', { b: name('body', c.body) }) : c.layer ? name('layer', c.layer) : T('the motif clear'),
      c.world ? T('world “{w}”', { w: name('world', c.world) }) : ''].filter(Boolean).join(' · ');

    function begin(c, by, now, ctx) {
      st.n++; st.ch = c; st.by = by || ''; st.at = now; st.part = -1; st.again = 0; st.visited = false; st.less = {}; st.bias = { strength: 0, move: 0 };
      st.hist = st.hist.concat({ title: c.title, world: c.world, layer: c.layer, move: c.move, body: c.body }).slice(-12);
      st.dur = c.secs * 1000 * (1.25 - 0.5 * clamp(+ctx.level || 0, 0, 1));   // calm: longer chapters
      st.sign = -st.sign;
      st.cur = { motif: c.motif, world: c.world, style: c.style, move: c.move, layer: c.layer, body: c.body, light: c.light, colour: c.colour, inspire: c.inspire || [] };
      for (const k of ['world', 'move', 'layer', 'body', 'light', 'colour', 'style', 'arc']) if (c[k]) mark(k, c[k]);
      if (c.list !== undefined) mark('list', c.list || '');
      st.motifs = st.motifs.concat(c.motif).slice(-40);
      st.next = null;
    }
    function ahead(ctx) {                                // the chapter after this one, known early: "next" can name it
      if (st.next) return;
      const q = st.queue.shift();
      st.next = q ? { c: fit(q.c, clamp(+ctx.level || 0, 0, 1), cat), by: q.by } : { c: plan(ctx), by: 'rules' };
    }
    const parts = () => (st.ch ? st.ch.variations.length + 1 : 1);
    function nextPart(now) {
      if (!st.ch) return;
      const n = parts(), into = (st.part + 1) / n;
      if (st.part + 1 < n) st.at = now - into * st.dur - 1;
    }
    // #374: what a big drop does now – the next part while the chapter is in its first half and has one left, else
    // the next chapter
    function dropHow(now) {
      if (!st.ch) return '';
      const p = clamp((now - st.at) / st.dur, 0, 1);
      return st.part + 1 < parts() && p < 0.5 ? 'part' : 'chapter';
    }
    const fits = L => ['move', 'layer', 'colour'].every(k => allowed(k, st.cur[k], L) && st.ch.variations.slice(Math.max(0, st.part)).every(v => v.vary !== k || allowed(k, v.to, L)));
    function step(ctx) {
      const now = ctx.now, L = clamp(+ctx.level || 0, 0, 1);
      let fresh = false;
      // #374: in a break the chapter's time stands – no part is used up before the drop (only from one step in the
      // break to the next, a tick at most: a skip just before, or the time the autopilot was off, stays as it is)
      if (ctx.brk && st.brkWas && st.ch && now > st.stepAt && now - st.at < st.dur) st.at += Math.min(now - st.stepAt, 1000);
      st.stepAt = now; st.brkWas = !!ctx.brk; st.ctx = ctx;
      // liveliness was turned so far that the chapter uses what it no longer has (or lacks what it now asks for): a new one
      if (st.ch && !fits(L)) { st.at = -Infinity; if (st.next && st.next.by === 'rules') st.next = null; }
      if (!st.ch || now - st.at >= st.dur) {
        if (ctx.keep && st.next && st.next.by === 'rules') st.next = null;
        ahead(ctx);
        begin(fit(st.next.c, L, cat), st.next.by, now, ctx); fresh = true;
      }
      const c = st.ch, n = parts(), p = clamp((now - st.at) / st.dur, 0, 0.9999), part = Math.min(n - 1, Math.floor(p * n));
      while (st.part < part) {                           // a new part: its one change
        st.part++;
        if (st.part > 0) { const va = c.variations[st.part - 1]; st.cur[va.vary] = va.to; mark(va.vary, va.to); if (va.vary === 'motif') st.motifs = st.motifs.concat(va.to).slice(-40); }
      }
      if (p > 0.6) ahead(ctx);
      const cur = { ...st.cur, ...st.less };            // what the look at the picture took away for this chapter
      let a = clamp(arcAt(c.arc, p) * (0.8 + 0.4 * clamp(ctx.mood === undefined ? 0.5 : +ctx.mood, 0, 1)), 0, 1);
      // #374: a big drop is the chapter's peak for a few seconds – the livelier, the higher
      const pk = clamp(1 - (now - st.peak) / PEAK_MS, 0, 1);
      if (pk > 0) a += (1 - a) * pk * (0.3 + 0.7 * L);
      const want = { prompt: cur.motif, inspire: (cur.inspire || []).join('|'), world: cur.world, style: cur.style, depth_move: cur.light, body_look: cur.body, fx: cur.layer };
      const set = {};
      for (const [k, v] of Object.entries(want)) {
        if (st.sent[k] === v) continue;
        st.sent[k] = v;
        if (v === '' && (k === 'world' || k === 'depth_move' || k === 'body_look')) continue;   // none named: it stays as it is, its amount goes to 0
        // no picture style, no inspirations: taken away only if this director had set some – the owner's own stay
        if (v === '' && (k === 'style' || k === 'inspire') && !st.gave[k]) continue;
        if (v !== '') st.gave[k] = true; else delete st.gave[k];
        set[k] = v;
      }
      // once per chapter, in a calm part after its middle: a clip of the world (or the camera) may come for a while
      let visit = false;
      if (!st.visited && ctx.visits && p > 0.45 && p < 0.8 && a < 0.75) { st.visited = true; visit = rnd() < 0.25 + 0.25 * L; }
      const va = st.part > 0 ? c.variations[st.part - 1] : null, nx = c.variations[st.part] || null;
      const say = { title: c.title, why: c.why || '', by: st.by, part: st.part + 1, parts: n,
        now: va ? sayOf(va) : themeSay(c),
        next: nx ? sayOf(nx) : st.next ? T('next chapter: {t}', { t: st.next.c.title }) : '' };
      // #364: how firmly the stage holds the motif – a clear scene must stay a scene, an effect or a transformed motif
      // may wander further; a calm autopilot holds firmer than a wild one
      const hold = clamp((ABSTRACT.includes(cur.layer) ? 0.2 : cur.body ? 0.45 : cur.layer ? 0.7 : 1) * (1.1 - 0.4 * L), 0, 1);
      const t = targets(cur, a, L, st.sign, st.bias);
      return { targets: ctx.brk ? sparse(t, L, ctx.brk.k) : t, set, visit, fresh, say, chapter: c, cur, progress: p, hold, peak: pk };
    }
    return {
      catalog(c) { cat = { ...cat, ...c }; },
      step, plan,
      // → how many of them passed the gate. first (#370, a wish): they go before everything that waits, also before
      // a chapter that was already taken as the next one
      offer(chapters, by, first = false) {
        const got = [];
        for (const ch of Array.isArray(chapters) ? chapters : []) { const c = normalise(ch, cat); if (c) got.push({ c, by: by || '' }); }
        if (first && got.length) {
          if (st.next && st.next.by !== 'rules') st.queue.unshift(st.next);
          st.next = null; st.queue = got.concat(st.queue).slice(0, 4);
          return got.length;
        }
        const room = Math.max(0, 4 - st.queue.length);
        st.queue.push(...got.slice(0, room));
        if (st.queue.length && st.next && st.next.by === 'rules') st.next = null;   // a plan from elsewhere goes before the rules' next chapter
        return Math.min(got.length, room);
      },
      prefer(list, n = 3) {
        st.prefer = list ? { list, left: n } : null;
        if (st.next && st.next.by === 'rules') st.next = null;              // the chapter the rules had ready was planned without it
      },
      replan() {
        if (!st.next || st.next.by !== 'rules') return;
        if (st.prefer && st.next.c.list === st.prefer.list) st.prefer.left++;      // its turn of the chosen playlist comes back
        st.next = null;
      },   // #369: the music changed – the rules' next chapter is planned anew
      wants: now => !!st.ch && !st.queue.length && (!st.next || st.next.by === 'rules') && (now - st.at) / st.dur > 0.35,
      // #374: a big drop turns it over – the next part, or the next chapter when this one is past its middle or used
      // up (before, a drop in the last part did nothing); a short drop changes nothing here
      drop(now, o = {}) {
        const how = o.big ? dropHow(now) : '';
        if (how === 'part') nextPart(now);
        else if (how === 'chapter') st.at = now - st.dur;
        if (how) st.peak = now;
        return how;
      },
      dropAhead(now) {
        const how = dropHow(now);
        if (!how) return { how: '', motif: '' };
        if (how === 'part') { const va = st.ch.variations[st.part]; return { how, motif: va && va.vary === 'motif' ? va.to : st.cur.motif }; }
        ahead({ ...st.ctx, now });
        return { how, motif: st.next.c.motif };
      },
      turn(now) { if (!st.ctx.brk) nextPart(now); },   // a new section of the music: the next part (never past the chapter)
      skip(now) { if (st.ch) st.at = now - st.dur; },
      // #371: more of this – the chapter goes on from its second part once more (at most twice per chapter)
      again(now) {
        if (!st.ch || (st.again || 0) >= 2) return false;
        st.again = (st.again || 0) + 1;
        st.at = parts() < 2 ? now : Math.max(st.at, now - st.dur / parts() - 1);   // only ever longer
        return true;
      },
      // #367: what the look at the picture advises (static/apsight.js), for the rest of this chapter – true: it helps
      // here (false: nothing of the kind is left to do, the stage tries the next advice)
      sees(advice) {
        if (!st.ch) return false;
        const cur = { ...st.cur, ...st.less }, b = st.bias;
        if (advice === 'less_layer' || advice === 'brighter') {          // what takes the motif apart goes: the effect, else the transformed motif
          if (cur.layer) { st.less.layer = ''; return true; }
          if (cur.body) { st.less.body = ''; return true; }
          if (advice === 'less_layer') return false;
        }
        if (advice === 'less_strength') { if (b.strength <= -SEE_STRENGTH[1]) return false; b.strength -= SEE_STRENGTH[0]; return true; }
        if (advice === 'more_strength' || advice === 'brighter') { if (b.strength >= SEE_STRENGTH[1]) return false; b.strength += SEE_STRENGTH[0]; return true; }
        if (advice === 'more_move') { if (b.move >= 1) return false; b.move = Math.min(1, b.move + 0.5); return true; }
        if (advice === 'new_chapter') { st.at = -Infinity; return true; }
        return false;
      },
      played: () => ({ n: st.n, chapter: st.ch, by: st.by, cur: st.cur ? { ...st.cur } : null, queue: st.queue.length, next: st.next ? st.next.c : null }),
      history: () => st.hist.slice(),                    // #368: the last chapters, for whoever plans the next ones
      forget(k) { delete st.sent[k]; delete st.gave[k]; },   // a hand moved it: when the hand lets go, the chapter sets it again
      reset() { st.sent = {}; st.gave = {}; },           // switched off or on: nothing is known of what the controls show
      memory: () => ({ v: V, n: st.n, used: st.used, motifs: st.motifs }),
      restore(m) { if (m && m.v === V && m.used && typeof m.used === 'object') { st.n = +m.n || 0; st.used = m.used; st.motifs = Array.isArray(m.motifs) ? m.motifs.slice(-40) : []; } },
    };
  }

  const api = { create, normalise, fit, targets, sparse, arcAt, allowed, abstracting, V, MOVES, COLOURS, ARCS, VARY, RANGE, ABSTRACT, SECS };
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.DreamDirector = api;
})(typeof window !== 'undefined' ? window : globalThis);
