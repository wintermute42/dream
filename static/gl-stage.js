// #204: the picture chain of the stage (index.html) and the output windows (output.html), drawn on the graphics card.
// One WebGL 2 canvas takes the place of the stacked pictures and canvases: the last two AI pictures with their motion
// (#194), morphed into each other along the flow field between them (#205) or cross-faded → smoothing → the effects of
// fx.js as shaders (same names, same numbers) → the touch layers → colour rotation and negative → #284 the poi's colour
// and light painting → brightness, saturation and master. Without WebGL 2, or when the context is lost, the same call draws with Canvas 2D as before
// (fx.js; there the two pictures cross-fade, without the field); `renderer` tells which one is at work.
// #210: the chain shares the graphics card with the AI, so it draws sparingly – its canvas is only as fine as what it
// shows (an AI picture of 512 px stays 512 px on a Retina screen; the browser scales it up as it does a picture
// element), a frame in which nothing moves is not drawn, the smoothing rests once it has caught up, and a preview
// beside the real output draws at a lower rate.
window.DreamStage = (() => {
  'use strict';
  const Fx = window.DreamFx;
  const PAINT_N = 16;                                   // #284: strips of the light painting drawn in one pass

  // ---------- shaders: v runs 0…1 with the picture's top at 0, P = v * R are canvas pixels as fx.js counts them ----------
  const VERT = `#version 300 es
in vec2 pos; out vec2 v; uniform float flip;
void main() { v = pos * .5 + .5; if (flip > .5) v.y = 1. - v.y; gl_Position = vec4(pos, 0., 1.); }`;
  const HEAD = `#version 300 es
precision highp float;
in vec2 v; out vec4 o;
float inside(vec2 u) { return u.x >= 0. && u.y >= 0. && u.x <= 1. && u.y <= 1. ? 1. : 0.; }
`;
  // one effect: fx(P) is the picture with the effect drawn over it at strength a – what FX[name] in fx.js leaves behind
  const EFFECT = body => `${HEAD}
uniform sampler2D src, prev, small;
uniform vec2 R, c, grid;
uniform float a, pulse, bass, spin, t, dir, loc, ang, opt, ns;
uniform vec3 sl[9];
#define S(P) texture(src, (P) / R).rgb
${body}
void main() { o = vec4(fx(v * R), 1.); }`;
  // kaleidoscope: n mirrored wedges around the centre, turned by sp; rgb and whether the wedge covers this pixel
  const WEDGE = `
vec4 wedge(vec2 P, float n, float sp, float scale) {
  vec2 q = P - c; float rad = length(max(c, R - c)) + 2., r = length(q);
  if (r > rad * scale) return vec4(0.);
  float A = 6.28318530718 / n, th = atan(q.y, q.x) - sp, i = floor(th / A + .5), ph = th - i * A;
  vec2 l = r * vec2(cos(ph), sin(ph));
  if (mod(i, 2.) > .5) l.y = -l.y;
  float cs = cos(sp * .5), sn = sin(sp * .5), k = scale * 2. * rad / min(R.x, R.y);
  vec2 u = vec2(l.x * cs - l.y * sn, l.x * sn + l.y * cs) / (R * k) + .5;
  return vec4(texture(src, u).rgb, 1.) * inside(u);
}`;
  // where a point comes from in a picture turned and scaled around m.xy (m: pivot, angle, scale; box: its size in pixels)
  const BODILY = `
// #343: how much a place belongs to somebody standing there: near, and nearer than the same height of the picture has it
// elsewhere – so the floor does not count, however near it is
float bodily(vec2 ud) {
  float z = texture(tD, ud).r, low = 1., next = 1.;
  for (int i = 0; i < 9; i++) {
    float s = texture(tD, vec2(.03 + .1175 * float(i), ud.y)).r;
    if (s < low) { next = low; low = s; } else next = min(next, s);
  }
  return smoothstep(.14, .4, z) * smoothstep(.05, .16, z - next);
}`;
  const MOVED = `
uniform vec2 box;
vec2 moved(vec2 u, vec4 m) {
  vec2 q = (u - m.xy) * box; float cs = cos(m.z), sn = sin(m.z);
  return m.xy + vec2(q.x * cs + q.y * sn, q.y * cs - q.x * sn) / (m.w * box);
}`;
  // #205: the old picture on its way into the new one. u is a place in the picture's box; each picture lies there as
  // the camera shows it (#215: turned and scaled around m.xy, mOld and mNew). The field says where a point of the old
  // picture is in the new one; d is the way that point still has to go on the screen – what the field tells beyond
  // the camera's own motion. The old picture is pulled forward along it by the share of the way that is done (mixv),
  // the new one back by the rest, and the two are blended: shapes travel instead of appearing twice. Without a field
  // (flowK 0) d is nothing and the two simply cross-fade. A picture ends where its motion puts its edge (the new one
  // lies under the old one's edges); the field only reaches as far as the picture goes (its edge repeats).
  // #282: sharp > 0 sharpens a picture as it is read (a contrast-limited unsharp mask over its four neighbours, px: one
  // of its pixels in texture coordinates) – an AI picture rendered small comes out crisp when the screen enlarges it;
  // never brighter or darker than its neighbourhood, so no halos. Only the frame on the screen is sharpened, never
  // what the smoothing or the effects keep.
  const MORPH = `${MOVED}
uniform sampler2D tOld, tNew, tFlow;
uniform vec4 cOld, cNew, mOld, mNew;
uniform float mixv, hasOld, flowK, sharp;
uniform vec2 pxOld, pxNew;
vec3 pic(sampler2D t, vec2 uv, vec2 px) {
  vec3 c = texture(t, uv).rgb;
  if (sharp <= 0.) return c;
  vec3 a = texture(t, uv + vec2(px.x, 0.)).rgb, b = texture(t, uv - vec2(px.x, 0.)).rgb;
  vec3 d = texture(t, uv + vec2(0., px.y)).rgb, e = texture(t, uv - vec2(0., px.y)).rgb;
  vec3 lo = min(c, min(min(a, b), min(d, e))), hi = max(c, max(max(a, b), max(d, e)));
  return clamp(c + sharp * (4. * c - a - b - d - e) * .5, lo, hi);
}
vec2 placed(vec2 p, vec4 m) {                          // the other way round than moved(): where a point of that picture lies in the box
  vec2 q = (p - m.xy) * m.w * box; float cs = cos(m.z), sn = sin(m.z);
  return m.xy + vec2(q.x * cs - q.y * sn, q.x * sn + q.y * cs) / box;
}
vec3 morphed(vec2 u) {
  vec2 d = vec2(0.);
  if (flowK > 0.) {
    vec2 p = moved(u, mOld);
    d = placed(p + texture(tFlow, p * cOld.xy + cOld.zw).xy * flowK / cOld.xy, mNew) - u;
  }
  vec2 un = clamp(moved(u + (1. - mixv) * d, mNew), 0., 1.);
  vec3 n = pic(tNew, un * cNew.xy + cNew.zw, pxNew) * inside(moved(u, mNew)) * (hasOld > .5 ? 1. : mixv);   // the very first picture comes out of the black
  if (hasOld > .5 && mixv < 1.) {
    vec2 uo = clamp(moved(u - mixv * d, mOld), 0., 1.);
    n = mix(mix(n, pic(tOld, uo * cOld.xy + cOld.zw, pxOld), inside(moved(u, mOld))), n, mixv);
  }
  return n;
}`;
  const FRAG = {
    // the picture covering the buffer as the new picture lies in it, coming from the one before it (the cross-fade or
    // morph stays visible in the effects); #215: the one before lies as it was shown against the new one (mOld), the
    // new one under its edges. With share below 1 only that much of it is mixed into what the buffer `acc` held: the
    // smoothing, a moving average in time.
    cover: `${HEAD}${MORPH}
uniform sampler2D acc; uniform float share, quick;
void main() {
  vec3 c = morphed(v), was = texture(acc, v).rgb;
  // quick (#343): what really moves is followed at once, only small unrest is smoothed
  o = vec4(share < 1. ? mix(was, c, clamp(share + quick * smoothstep(.03, .12, abs(c.r - was.r)), 0., 1.)) : c, 1.);
}`,
    // #215: the smoothed picture laid out anew when a new picture takes over (see smoother.rebase in fx.js)
    rebase: `${HEAD}${MOVED}
uniform sampler2D tOld, tNew; uniform vec4 cNew, mOld;
void main() {
  vec2 u = moved(v, mOld);
  o = vec4(mix(texture(tNew, v * cNew.xy + cNew.zw).rgb, texture(tOld, u).rgb, inside(u)), 1.);
}`,
    // #344: the form of what the picture shows, for the patterns along its contours. `broad` blurs the nearness small, once
    // across and once down: r a little, g widely (the weights run out to nothing: cut off, they would show as a grid)
    // #345: a new picture of the dream soaks into the material: softly, never a cut
    soak: `${HEAD}
uniform sampler2D acc, tNew; uniform float share;
void main() { o = vec4(mix(texture(acc, v).rgb, texture(tNew, v).rgb, share), 1.); }`,
    broad: `${HEAD}
uniform sampler2D src; uniform vec2 dir; uniform float first;
void main() {
  vec2 sum = vec2(0.), w = vec2(0.);
  for (int i = -18; i <= 18; i++) {
    float d = float(i); vec2 g = exp(-d * d / vec2(8., 160.)) * (1. - d * d / 361.), z = texture(src, v + dir * d).rg;
    sum += (first > .5 ? z.rr : z) * g; w += g;
  }
  o = vec4(sum / w, 0., 1.);
}`,
    // r: the form as a smooth hill – the thing itself and, wider and wider, what is around it: lines of equal height hug
    // the body and run around it. g: how much pattern a place bears: less on what lies behind, little where the picture is
    // rich in small detail (eyes, a mouth, hair) and hardly any on a face (faces: middle and half size, found with the
    // depth), so it stays readable. ba: which way and how steeply the form rises (per height of the picture)
    relief: `${HEAD}
uniform sampler2D tD, tB, tN, acc; uniform vec4 cNew; uniform vec2 box; uniform float share; uniform vec4 faces[4];
${BODILY}
float grey(vec2 d) { return dot(texture(tN, (v + d) * cNew.xy + cNew.zw).rgb, vec3(.3, .59, .11)); }
void main() {
  vec2 px = 1. / box; float fine = 0., sum = 0., rich = 0.; vec2 wide = vec2(0.);
  for (int y = -2; y <= 2; y++) for (int x = -2; x <= 2; x++) {       // the eight bits of the map read as a smooth surface
    vec2 d = vec2(x, y); float g = exp(-dot(d, d) * .22); sum += g;
    fine += texture(tD, v + d * px * 1.8).r * g; wide += texture(tB, v + d * px * 2.5).rg * g;
  }
  fine /= sum; wide /= sum;
  for (int i = 0; i < 12; i++) {
    float t = float(i) * 2.39996; vec2 d = vec2(cos(t), sin(t)) * sqrt((float(i) + .5) / 12.) * 6. * px;
    rich += abs(grey(d + vec2(px.x, 0.)) - grey(d - vec2(px.x, 0.))) + abs(grey(d + vec2(0., px.y)) - grey(d - vec2(0., px.y)));
  }
  // the patterns belong to the motif: strong on it and close around its outline, next to nothing on the room behind it
  float off = fine - wide.y, own = bodily(v), hugs = max(smoothstep(0., .12, off) * mix(.3, 1., own), .85 * smoothstep(.015, .13, -off));   // (a floor is near, too, but nobody)
  float bears = (1. - .85 * smoothstep(.1, .3, rich / 12.)) * mix(mix(.03, .3, own), 1., hugs);
  for (int i = 0; i < 4; i++) if (faces[i].z > 0.) bears *= mix(.2, 1., smoothstep(.8, 1.35, length((v - faces[i].xy) / faces[i].zw)));
  float form = .35 * fine + .3 * wide.x + .35 * wide.y;
  vec2 up = vec2(dFdx(form) / dFdx(v.x) * box.y / box.x, dFdy(form) / dFdy(v.y));
  o = vec4(form, share < 1. ? mix(texture(acc, v).g, bears, share) : bears, clamp(up / 16. + .5, 0., 1.));
}`,
    // for every place the outline of the motif close by, where things grow out of it or swim along it: there the depth
    // jumps, on the way uphill. rg: how far away it is, ba: which way is uphill (the middle: there is none)
    edge: `${HEAD}
uniform sampler2D tD, tR; uniform vec2 box;
${BODILY}
void main() {
  vec2 asp = vec2(box.x / box.y, 1.), up = texture(tR, v).ba - .5; o = vec4(.5);
  if (length(up) < .004) return;
  up = normalize(up); float was = texture(tD, v - up * .09 / asp).r, jump = .07, at = 9.;
  for (int k = 1; k <= 9; k++) {
    float s = float(k) * .02 - .09, z = texture(tD, v + up * s / asp).r;
    if (z - was > jump) { jump = z - was; at = s - .01; }
    was = z;
  }
  if (at > 1. || bodily(v + up * (at + .02) / asp) < .3) return;   // (a floor is no motif)
  o = vec4(up * (at - .006) * 4. + .5, up * .5 + .5);
}`,
    // the picture as a few coarse cells (mosaic, print raster): each cell takes the picture at its middle, as fx.js does
    down: `${HEAD}
uniform sampler2D src;
void main() { o = vec4(texture(src, v).rgb, 1.); }`,
    mirror: EFFECT(`
vec3 m(vec2 P) { return P.x > R.x * .5 ? mix(S(P), S(vec2(R.x - P.x, P.y)), a) : S(P); }
vec3 fx(vec2 P) { return opt > .5 && P.y > R.y * .5 ? mix(m(P), m(vec2(P.x, R.y - P.y)), a) : m(P); }`),
    kaleido: EFFECT(`${WEDGE}
vec3 fx(vec2 P) { vec4 k = wedge(P, 6., spin, 1.); return mix(S(P), k.rgb, a * k.a); }`),
    mandala: EFFECT(`${WEDGE}
vec3 fx(vec2 P) {
  vec4 k = wedge(P, opt, spin * .7, 1.), k2 = wedge(P, opt * 2., -spin * 1.3, .45 + .05 * pulse);
  return mix(mix(S(P), k.rgb, a * k.a), k2.rgb, a * .8 * k2.a);
}`),
    tunnel: EFFECT(`
vec3 fx(vec2 P) {
  float ph = fract(t * (.18 + .5 * pulse)); vec3 k = S(P);
  for (int i = 0; i < 6; i++) {
    float sc = pow(.66, float(i) + ph) * 1.5; vec2 u = (P - c * (1. - sc)) / (R * sc);
    k = mix(k, texture(src, u).rgb, a * inside(u));
  }
  return k;
}`),
    waves: EFFECT(`
float shift(float i) {
  float u = i / 48. - c.y / R.y, near = exp(-u * u / .03);
  return sin(i * .33 - loc * abs(u) * 18. + t * 2.6) * R.x * .035 * (.4 + bass + pulse) * (1. - loc + loc * (.25 + 1.6 * near));
}
vec3 strip(vec3 k, vec2 P, float i) { float x = P.x - shift(i); return x >= 0. && x <= R.x ? mix(k, S(vec2(x, P.y)), a) : k; }
vec3 fx(vec2 P) {
  float sh = R.y / 48., i = min(47., floor(P.y / sh)); vec3 k = S(P);
  if (i > 0. && P.y - i * sh < 1.) k = strip(k, P, i - 1.);   // each strip is a pixel taller than its share
  return strip(k, P, i);
}`),
    glitch: EFFECT(`
vec3 fx(vec2 P) {
  vec3 k = S(P);
  for (int i = 0; i < 9; i++) {
    if (float(i) >= ns) break;
    float y = sl[i].x * R.y, x = P.x - sl[i].z * R.x * (.3 + pulse);
    if (P.y >= y && P.y < y + sl[i].y * R.y && x >= 0. && x <= R.x) k = mix(k, S(vec2(x, P.y)), a);
  }
  return k;
}`),
    pixel: EFFECT(`
vec3 fx(vec2 P) { return mix(S(P), texture(small, v).rgb, a); }`),
    raster: EFFECT(`
const vec3 LUM = vec3(.3, .59, .11);
vec3 fx(vec2 P) {
  vec3 k = S(P) * (1. - a); vec2 cs = R / grid, cell = min(floor(P / cs), grid - 1.);
  if (opt > .5) {                                     // dots: the neighbours' dots reach into this cell
    for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) {
      vec2 q = cell + vec2(i, j);
      if (q.x < 0. || q.y < 0. || q.x >= grid.x || q.y >= grid.y) continue;
      vec3 col = texelFetch(small, ivec2(q), 0).rgb;
      float cov = clamp(max(.5, cs.x * .62 * sqrt(dot(col, LUM))) - distance(P, (q + .5) * cs) + .5, 0., 1.);
      k = mix(k, col, a * cov);
    }
  } else {                                            // lines, as thick as the cell is bright
    vec3 col = texelFetch(small, ivec2(cell), 0).rgb;
    float th = cs.y * (.2 + .8 * dot(col, LUM)), y0 = cell.y * cs.y + (cs.y - th) * .5;
    k = mix(k, col, a * clamp(min(P.y - y0, y0 + th - P.y) + .5, 0., 1.));
  }
  return k;
}`),
    rgb: EFFECT(`
vec3 at(vec2 P) { return S(P) * inside(P / R); }
vec3 fx(vec2 P) {
  vec2 off = R.x * .012 * (.4 + 1.6 * pulse) * vec2(cos(ang), sin(ang));
  return mix(S(P), vec3(at(P + off).r, S(P).g, at(P - off).b), a);
}`),
    feedback: EFFECT(`
vec3 fx(vec2 P) {
  float th = .035 * dir * (.5 + pulse), cs = cos(th), sn = sin(th); vec2 q = P - c;
  vec2 u = (c + vec2(q.x * cs + q.y * sn, q.y * cs - q.x * sn) / (1.05 + .04 * pulse)) / R;
  vec3 s = S(P);
  return mix(mix(s, texture(prev, u).rgb, .78 * a * inside(u)), s, 1. - .55 * a);
}`),
    trails: EFFECT(`
vec3 fx(vec2 P) { vec3 s = S(P); return max(mix(s, texture(prev, v).rgb, .88 * a), s); }`),
    // #284: the light painting (fx.js lightPaint): what was painted, faded, and this frame's strips of the poi over it –
    // each a capsule, a core in its colour inside a glow of a third of it, the brighter wins
    paint: `${HEAD}
uniform sampler2D acc; uniform vec2 R; uniform float fade, ns; uniform vec4 seg[${PAINT_N}], col[${PAINT_N}];
float cap(vec2 P, vec4 s, float r) {
  vec2 a = s.xy * R, ba = s.zw * R - a, pa = P - a;
  float h = clamp(dot(pa, ba) / max(dot(ba, ba), 1e-6), 0., 1.);
  return clamp(r - length(pa - ba * h) + .5, 0., 1.);
}
void main() {
  vec2 P = v * R; vec3 k = texture(acc, v).rgb * fade;
  for (int i = 0; i < ${PAINT_N}; i++) {
    if (float(i) >= ns) break;
    float r = max(.5, col[i].w * R.y);
    k = max(k, col[i].rgb * max(${Fx.GLOW_K.toFixed(2)} * cap(P, seg[i], r * ${Fx.GLOW.toFixed(1)}), cap(P, seg[i], r)));
  }
  o = vec4(k, 1.);
}`,
    // what the audience sees: the two pictures, each moved by its motion, morphed or cross-faded; the smoothed picture;
    // the touch layers; the effects with colour rotation and negative; brightness, saturation, master.
    // #282: the movement bends all of it at once (tWarp: the motion field of motionfield.js, warpK how much of it) –
    // what lay at u is shown where the body pushed it; the touch layers are drawn where the hands are, unbent.
    final: `${HEAD}${MORPH}
uniform sampler2D tS, tF, tL0, tL1, tL2, tWarp, tP, tD, tR, tE, tM;
uniform vec4 faces[4]; uniform float grown;
uniform vec4 rect, tint, lampA, lampB, haze, wave, pat, pat2, mat;
uniform vec3 colA, colB;
uniform mat3 tone; uniform vec4 how;                   // #352: the patterns' three colours (its rows), and how they run (see depthlight.js)
uniform vec4 move, ways, hues, src;                    // #350: how the light moves – the way; rings, sheets, water, grid or waves (see depthlight.js SHAPE)
uniform vec4 gobo, gobo2;                              // #354: the shadow pattern – which, how strong, angle, size; where it has wandered
uniform float lightK, lineK;
uniform vec3 lay;
uniform vec2 pxS;
uniform float smoothOn, k, inv, br, master, warpK, paintK;
uniform mat3 hue, sat;
vec3 layer(vec3 col, sampler2D tex, vec2 u, float mode) {   // 1 = over, 2 = screen (the textures hold colour times alpha)
  if (mode < .5) return col;
  vec4 l = texture(tex, u) * inside(u);
  return mode > 1.5 ? col + l.rgb * (1. - col) : col * (1. - l.a) + l.rgb;
}
// #284: the blend mode "color" as the browser draws it (CSS mix-blend-mode): the tint's hue and saturation, the
// picture's own brightness
float lum(vec3 c) { return dot(c, vec3(.3, .59, .11)); }
vec3 setLum(vec3 c, float l) {
  c += l - lum(c); l = lum(c);
  float n = min(min(c.r, c.g), c.b), x = max(max(c.r, c.g), c.b);
  if (n < 0.) c = l + (c - l) * l / (l - n);
  if (x > 1.) c = l + (c - l) * (1. - l) / (x - l);
  return c;
}
// #344: the depth light. tD holds how near every place is (r) and which way it faces (gb, depth.py); a lamp has a place
// in that room (x, y as shares of the picture, z: 0 behind everything, 1 in front) and its strength. It brightens what
// faces it, throws a soft shadow of what stands between, and glows in the air – where nothing nearer hides it. Only
// brightness and colour change, never the place of a pixel: a face stays the face it is.
void lamp(vec2 u, vec2 ud, float z, vec3 n, vec4 L, vec3 c, inout vec3 g, inout vec3 air) {
  vec2 asp = vec2(box.x / box.y, 1.), way = L.xy - u; vec3 l = vec3(way * asp, (L.z - z) * .55);
  float d2 = dot(l, l), lit = max(0., dot(n, l * inversesqrt(d2 + 1e-4)) * .7 + .3), shade = 0.;
  for (int i = 1; i <= 14; i++) {
    float t = float(i) * .045;
    shade = max(shade, smoothstep(.05, .35, texture(tD, ud + way * t).r - mix(z, L.z, t)) * (1. - t));
  }
  g += c * L.w * lit * (1. - .75 * shade) / (1. + 5. * d2);
  air += c * L.w * 1.4 * haze.a * exp(-dot(way * asp, way * asp) * 14.) * smoothstep(-.15, .15, L.z - z) * (1. - .7 * smoothstep(.9, 1.4, L.z));
}
// the patterns along the contours: they follow the lines of equal height of the form (tR), wander over it and are drawn in
// the lamps' light on the picture's own brightness – so they come and go with the light and lie on the body like light,
// not like paint. Every style world has a motif of its own (depthlight.js MOTIFS).
// pat: how many lines, how broad (0…1), how far they have wandered, how much they waver; pat2: how fine the motif is (cells
// per height of the picture, petals around), which motif, the middle of what is near
// mat (#343): what the motif is made of where it lies on something near (0 light, 1 gold, 2 henna, 3 ink, 4 glass,
// #345: 5 a picture of the dream painted on it, 6 the same as light), how much of that, and (w) how dark the room behind gets
#define TAU 6.2832
float rnd(vec2 q) { return fract(sin(dot(q, vec2(127.1, 311.7))) * 43758.5453); }
float waver(vec2 p) {
  vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
  return mix(mix(rnd(i), rnd(i + vec2(1., 0.)), f.x), mix(rnd(i + vec2(0., 1.)), rnd(i + vec2(1.)), f.x), f.y);
}
// small things that sit on the lines like beads on a thread, each turned the way the form rises there
vec2 strung(vec2 P, vec2 ud, vec2 asp, float n, float px, int motif) {
  float N = pat2.x, line = 0., glow = 0.; vec2 cell = floor(P * N);
  for (int y = -1; y <= 1; y++) for (int i = -1; i <= 1; i++) {
    vec2 id = cell + vec2(i, y); float r1 = rnd(id), r2 = rnd(id + 17.3);
    vec2 C = (id + .5 + (vec2(r1, r2) - .5) * .5) / N; vec4 F = texture(tR, ud + (C - P) / asp);
    vec2 up = (F.ba - .5) * 16. * n; float steep = length(up) + 1e-4, off = fract(F.r * n - pat.z) - .5, far = abs(off) / steep * N;
    float there = smoothstep(.5, .36, abs(off)) * smoothstep(.75, .4, far);   // between two lines, and where the form is flat: none
    if (there <= 0.) continue;
    vec2 d = (P - C + up * off / (steep * steep)) * N, q = vec2(dot(d, vec2(up.y, -up.x)), dot(d, up)) / steep; float r = length(q), aa = px * N;
    if (motif == 1) {                                  // lights of the deep sea: a small core, a wide glow, some flare up
      float s = .06 + .1 * r1 * r1, on = .35 + .65 * pow(.5 + .5 * sin(TAU * (pat.z + r2)), 3.);
      line = max(line, there * on * smoothstep(s + aa, s - aa, r)); glow += there * on * exp(-r * r / (s * s * 10.)) * 1.6;
    } else if (motif == 9) {                           // a mushroom: it stands on the line and grows away from the body
      if (r2 < .3) continue;
      float s = .34 + .3 * r1, bow = (r1 - .5) * .5; vec2 m = vec2(q.x, -q.y) / s + vec2(0., .5); float b = aa / s * 1.4;
      float at = m.x - bow * m.y * m.y, stem = smoothstep(b, -b, abs(at) - mix(.1, .06, m.y)) * step(0., m.y) * step(m.y, .95);
      vec2 h = vec2(m.x - bow, m.y - .82); float wide = .46 + .16 * r2, tall = .34 + .3 * fract(r1 * 7.), rim = .07 * cos(h.x / wide * 1.57);
      float cap = smoothstep(b, -b, (length(vec2(h.x / wide, max(0., h.y + rim) / tall)) - 1.) * tall) * smoothstep(-b, b, h.y + rim);
      float spots = smoothstep(.1 + b, .1 - b, length(h - vec2(-.16, .2))) + smoothstep(.08 + b, .08 - b, length(h - vec2(.17, .13))) + smoothstep(.055 + b, .055 - b, length(h - vec2(.03, .33)));
      line = max(line, there * max(stem * .62, cap * mix(.8, .25, min(1., spots)) + cap * .5 * smoothstep(.12, .0, h.y + rim)));
      glow += there * exp(-dot(h, h) * 3.) * .55;
    } else {                                           // leaves to both sides of the line, with a rib
      float t = r2 > .5 ? .8 : 2.34; vec2 l = vec2(cos(t) * q.x + sin(t) * q.y, cos(t) * q.y - sin(t) * q.x) / (.45 + .25 * r1);
      float w = .34 * sqrt(max(0., l.x)) * (1. - l.x) * 1.5, in1 = l.x > 0. && l.x < 1. ? smoothstep(w + aa, w - aa, abs(l.y)) : 0.;
      line = max(line, there * in1 * (.55 + .45 * smoothstep(.02, .02 + 2. * aa, abs(l.y))));
    }
  }
  return vec2(line, min(2., glow)) * 1.35;
}
// spores: fine dust that comes off the forms in clouds, drifts away from them and fades (pat.z: its way, it repeats)
float dust(vec2 P, vec4 F, float n, float px) {
  vec2 away = -normalize((F.ba - .5) + 1e-5); float sum = 0.;
  for (int l = 0; l < 2; l++) {
    float N = l < 1 ? 34. : 58.; vec2 cell = floor(P * N);
    for (int y = -1; y <= 1; y++) for (int i = -1; i <= 1; i++) {
      vec2 id = cell + vec2(i, y) + float(l) * 71.; float r1 = rnd(id), r2 = rnd(id + 31.7), f = fract(pat.z + r1);
      vec2 C = cell + vec2(i, y) + .5 + (vec2(r2, rnd(id + 5.1)) - .5) * .7 + away * (f - .5) * .9; float s = (.09 + .16 * r2 * r2);
      sum += smoothstep(s + px * N, s - px * N, length(P * N - C)) * sin(3.14159 * f) * (.4 + .6 * r1);
    }
  }
  return sum * smoothstep(.35, .7, waver(P * 6. + 3.) * .6 + waver(P * 15.) * .4);
}
${BODILY}
// the outline of the motif near C, worked out once for every depth (the program edge): the place and which way it goes uphill
bool outline(vec2 C, vec2 asp, out vec2 root, out vec2 up) {
  vec2 at = C / asp; vec4 E = texelFetch(tE, ivec2(clamp(at, 0., .9999) * vec2(textureSize(tE, 0))), 0);
  up = E.ba * 2. - 1.; root = C + (E.rg - .5) * .25;
  if (length(up) < .5 || any(notEqual(at, clamp(at, 0., 1.)))) return false;
  up = normalize(up); return true;
}
// jellyfish: they swim along the outline, all the same way round, the bell ahead, the threads streaming behind
vec2 jellies(vec2 P, vec2 asp, float px) {
  float line = 0., glow = 0.;
  for (int l = 0; l < 2; l++) {
    float N = pat2.x * (l < 1 ? .62 : 1.1); vec2 cell = floor(P * N);
    for (int y = -1; y <= 1; y++) for (int i = -1; i <= 1; i++) {
      vec2 id = cell + vec2(i, y); float r1 = rnd(id + float(l) * 37.), r2 = rnd(id + 17.3);
      vec2 C = (id + .5 + (vec2(r1, r2) - .5) * .3) / N, at, up;
      if (length(C - P) * N > 1.6 || !outline(C, asp, at, up)) continue;
      float f = fract(pat.z + r1), beat = sin(TAU * (pat.z * 3. + r2)), way = (f - .5) * 1.3 + .03 * beat;
      at -= up * (.1 + .16 * r2) / N; vec2 go = vec2(up.y, -up.x);
      for (int k = 0; k < 3; k++) {                    // along the line of equal height it is on, so it follows every bend
        vec2 w = texture(tR, at / asp).ba - .5; if (length(w) > .004) go = normalize(vec2(w.y, -w.x));
        at += go * way * .333 / N;
      }
      go = normalize(go + vec2(go.y, -go.x) * .25 * sin(TAU * (pat.z + r1)));
      float s = .42 + .2 * r2, b = px * N / s * 1.4, there = smoothstep(0., .18, f) * smoothstep(1., .82, f);
      vec2 d = (P - at) * N / s, m = vec2(d.x * go.y - d.y * go.x, dot(d, go));
      if (dot(m, m) > 1.4) continue;
      vec2 h = vec2(m.x / (.34 - .05 * beat), (m.y - .1) / (.4 + .06 * beat)); float rr = length(h), hemline = smoothstep(-b, b, m.y - .1 + .035 * cos(m.x * 34.));
      float bell = smoothstep(1. + b * 2.5, 1. - b * 2.5, rr) * hemline, rim = bell * smoothstep(.7, 1., rr), back = .1 - m.y, threads = 0.;
      for (int k = -2; k <= 2; k++) threads = max(threads, smoothstep(.02 + b, .02 - b, abs(m.x - float(k) * .11 * (1. - .45 * back) - .11 * back * sin(back * 8. - TAU * (pat.z * 2. + r2) + float(k) * .5))));
      threads *= step(0., back) * smoothstep(1.1, .2, back);
      line = max(line, there * max(bell * .42 + rim * .6, threads * .75)); glow = max(glow, there * exp(-dot(m, m) * 5.) * .9);
    }
  }
  return vec2(line, glow) * 1.35;
}
// fractal branches that grow out of the motif: each has its root on the outline (found where the depth jumps, on the way
// uphill through its cell), forks again and again, every fork a smaller copy of the whole, and grows and withdraws
vec2 boughs(vec2 P, vec2 asp, float px) {
  float line = 0., glow = 0.;
  for (int l = 0; l < 2; l++) {
    float N = pat2.x * (l < 1 ? 1. : 1.7); vec2 cell = floor(P * N);
    for (int y = -1; y <= 1; y++) for (int i = -1; i <= 1; i++) {
      vec2 id = cell + vec2(i, y); float r1 = rnd(id + float(l) * 37.), r2 = rnd(id + 17.3);
      vec2 C = (id + .5 + (vec2(r1, r2) - .5) * .4) / N, root, up;
      if (length(C - P) * N > 1.5 || !outline(C, asp, root, up)) continue;
      vec2 out1 = -normalize(texture(tR, root / asp).ba - .5 + up * .02), d = (P - root) * N;
      float size = .62 + .4 * r2, life = .5 - .5 * cos(TAU * (pat.z + r1)), g = smoothstep(.0, .75, life) * 7.;
      if (fract(r1 * 7.) < .55 * mat.w / .6) out1 = -out1;   // on a motif that is transformed some grow inwards, over the body
      if (dot(d, d) > size * size * 1.35) continue;
      vec2 q = vec2(d.x * out1.y - d.y * out1.x, dot(d, out1)) / size; float scale = 1., aa = px * N / size;
      float turn = .42 + .2 * r1 + .06 * sin(TAU * (pat.z + r2)), lean = (r2 - .5) * .5, len = .3;
      for (int k = 0; k < 7; k++) {
        float grown1 = clamp(g - float(k), 0., 1.); if (grown1 <= 0.) break;
        float h = clamp(q.y, 0., len * grown1), w = .02 * (1. - .4 * h / len), far = length(q - vec2(0., h)) * scale, thick = max(w * scale, aa * .6);
        line = max(line, smoothstep(thick + aa, thick - aa, far) * (1. - .07 * float(k)));
        glow = max(glow, exp(-far * far * 900.) * .8);
        q.y -= len; float a = turn + lean * (q.x > 0. ? 1. : -1.); q.x = abs(q.x);       // both sides at once: the fork
        q = mat2(cos(a), sin(a), -sin(a), cos(a)) * q / .74; scale *= .74;
      }
    }
  }
  return vec2(line, glow) * 1.3;
}
// smoke: wisps wound about themselves
float wisp(vec2 p) {
  p += 1.9 * vec2(waver(p * .9 + 3.), waver(p * .9 + 11.)); p.x += .8 * waver(p * 2.3);
  float a = .6 * waver(p) + .28 * waver(p * 2.2 + 5.) + .12 * waver(p * 5.1);
  return .55 * smoothstep(.4, .75, a) + pow(1. - abs(2. * fract(a * 2.6) - 1.), 5.) * smoothstep(.25, .5, a);
}
// the form seen as a net of flat triangles: its lines run straight and turn in clear corners
float facets(vec2 P, vec2 ud, vec2 asp) {
  float N = pat2.x; vec2 s = vec2(P.x + P.y * .57735, P.y * 1.1547) * N, i = floor(s), f = s - i;
  #define CORNER(q) texture(tR, ud + (vec2((q).x - (q).y * .5, (q).y * .86603) / N - P) / asp).r
  float b = CORNER(i + vec2(1., 0.)), c = CORNER(i + vec2(0., 1.));
  return f.x + f.y < 1. ? mix(0., b, f.x) + c * f.y + CORNER(i) * (1. - f.x - f.y) : b * (1. - f.y) + c * (1. - f.x) + CORNER(i + 1.) * (f.x + f.y - 1.);
}
// #345: how far the material has grown here (x) and the bright edge it grows with (y): it begins at the contours, where the
// form falls away, and closes over the middle last, wavering like something alive
vec2 growth(vec2 P, float z, float form) {
  if (grown > .999) return vec2(1., 0.);
  float late = .5 * smoothstep(.45, 1., form / max(z, .05)) + .36 * waver(P * 5.) + .14 * waver(P * 17.), m = smoothstep(late, late + .1, .26 + .84 * grown) * smoothstep(0., .06, grown);
  return vec2(m, 4. * m * (1. - m));
}
// #345: the dream lies on the body: hung up where the motif stands, drawn around its forms, mirrored at its edges
vec3 dreamt(vec2 u, vec2 nn) { vec2 q = .5 + (u - pat2.zw) * 1.25 + nn * .07; return texture(tM, 1. - abs(1. - mod(q, 2.))).rgb; }
float unfaced(vec2 ud) {
  float f = 1.;
  for (int i = 0; i < 4; i++) if (faces[i].z > 0.) f = min(f, smoothstep(1.5, 2.4, mix(1., 1.5, smoothstep(.1, .4, faces[i].z)) * length((ud - faces[i].xy - vec2(0., faces[i].w * .15)) / faces[i].zw)));
  return f;
}
vec3 contours(vec3 col, vec2 u, vec2 ud, vec3 g, float a) {
  int motif = int(pat2.y + .5);
  vec2 asp = vec2(box.x / box.y, 1.), P = u * asp, c = (u - pat2.zw) * asp; vec4 F = texture(tR, ud);
  float n = pat.x * 2.2, px = length(vec2(dFdx(P.x), dFdy(P.y))) * .75, l = lum(col);
  float x = (motif == 8 ? facets(P, ud, asp) : F.r) * n + pat.w * (waver(P * 5.) + .5 * waver(P * 11.)) - pat.z;
  float step1 = length(vec2(dFdx(x), dFdy(x))) + 1e-5, d = abs(fract(x) - .5), e = .5 * pat.y, dark = 0.;
  float line = 1. - smoothstep(e - step1, e + step1, d), glow = exp(-d * d / (e * e * 3. + .004));
  if (motif == 1 || motif == 6 || motif == 9 || motif == 10) {
    vec2 s = motif == 6 ? (F.g > .05 ? boughs(P, asp, px) : vec2(0.)) : strung(P, ud, asp, n, px, motif); float thread = motif == 10 ? line : motif == 6 ? .35 * line : 0.;
    if (motif == 1 && F.g > .05) { vec2 j = jellies(P, asp, px); s = vec2(max(s.x * .8, j.x), max(s.y * .8, j.y)); }
    if (motif == 9) s.x = max(s.x, 1.1 * dust(P, F, n, px));
    line = max(s.x, thread * .7); glow = max(s.y, glow * (motif == 1 ? .3 : .1));
  } else if (motif == 2) {                             // a brush: it swells, runs dry and lifts off; a shadow with a bright edge
    float w = e * (.5 + 1.7 * waver(P * 4. + 9.)), dry = smoothstep(.2, .5, waver(vec2(fract(x) * 26., (P.x + P.y) * 5.)) + .45 * waver(P * 3.));
    dark = (1. - smoothstep(w - step1 - .02, w + step1 + .02, d)) * dry; line = exp(-pow((d - w) / (.03 + step1), 2.)) * .6 * dry; glow = 0.;
  } else if (motif == 3) {                             // a graver: the darker the place the broader the line, crossed in the shadow
    float w = mix(.3, .08, smoothstep(.05, .6, l)), y = dot(P, vec2(.64, .77)) * pat2.x + F.r * 4., s2 = length(vec2(dFdx(y), dFdy(y)));
    line = max(1. - smoothstep(w - step1, w + step1, d), (1. - smoothstep(.12 - s2, .12 + s2, abs(fract(y) - .5))) * smoothstep(.3, .12, l) * .8); glow = 0.;
  } else if (motif == 4) {                             // curtains: a bright hem, rays that fade away from the body
    float f = 1. - fract(x), ray = waver(vec2(P.x * pat2.x + 5. * waver(P * 4.), P.y * 2.));
    line = smoothstep(0., .05 + step1, f) * exp(-f * 8.) * (.5 + .8 * ray); glow = smoothstep(0., .08 + step1, f) * exp(-f * 2.2) * 3.6 * smoothstep(.25, .8, ray) * smoothstep(1., .8, f);
  } else if (motif == 5) {                             // smoke: it rises off the forms in wisps that part and dissolve (two, each faded out where its way starts over)
    vec2 p = vec2(P.x * 5.5 + F.r * 2., P.y * 3.2); float f = fract(pat.z), f2 = fract(pat.z + .5);
    line = 0.; glow = 3.4 * mix(wisp(p + vec2(0., f * 2.4)), wisp(p + vec2(7.3, f2 * 2.4)), abs(2. * f - 1.)) + .25 * glow;
  } else if (motif == 7) {                             // rings of lotus leaves around the motif, each ring set between the leaves of the last
    float turn = atan(c.y, c.x) / TAU * pat2.x + .5 * floor(x), t = abs(fract(turn) - .5) * 2., f = fract(x), far = px * pat2.x / (3.14 * length(c) + .02);
    float h = sqrt(max(0., 1. - t)), soft = step1 + far * .6, w = e * .5;
    line = max(1. - smoothstep(w, w + soft * 1.5, abs(f - h * .94)), .55 * (1. - smoothstep(w * .7, w * .7 + soft * 1.5, abs(f - h * .55))));
    line *= 1.3 * smoothstep(.5, .2, far); glow = .3 * smoothstep(h, h * .3, f) * smoothstep(0., .2, f);
  }
  float q = (texture(tD, ud).r - wave.x) / wave.y, much = clamp(mat.w / .6, 0., 1.), light = min(1.3 + .3 * much, .3 * (1. - .85 * move.y) + .35 * much + 1.4 * max(g.r, max(g.g, g.b)) + .9 * wave.z * exp(-q * q));   // (much: how far the motif is transformed)
  float steep = length(F.ba - .5) * 16. * n / 540.;    // lines of the form itself per pixel of a small screen
  float clear = 1.;
  if (motif != 1 && motif != 5 && motif != 6 && motif != 9) clear = smoothstep(.3, .1, step1) * smoothstep(.002, .009, steep);   // too close lines would flicker, on a flat place be blots
  vec3 hueOf = g / max(1e-3, max(g.r, max(g.g, g.b)));
  vec3 D = texture(tD, ud).rgb; float on = mat.y > 0. ? mat.y * bodily(ud) : 0.; vec2 gw = growth(P, D.r, F.r);
  // the further the motif is transformed, the more its whole body bears, not its edges alone, and on dark cloth as well
  float bears = mix(F.g, max(F.g, .95), much * on * unfaced(ud));
  float k = a * bears * light * clear * (mat.x < .5 ? mix(1., 3. * smoothstep(.1, .5, bears), mat.y) : 1.) * mix(1., gw.x, on) * (mat.x > 4.5 ? 1. - .6 * on : 1.) * mix(1., mix(.3, 1., unfaced(ud)), much * on) * (motif == 5 ? 1. - .55 * much : 1.);   // (#343: a person bears more light, their face less)
  if (mat.x < 4.5 && much * on > 0.) {                 // and it takes on the colour of what it turns into
    vec3 wash = mat.x < .5 || mat.x > 3.5 ? hueOf : mat.x < 1.5 ? vec3(1., .76, .36) : mat.x < 2.5 ? vec3(1., .62, .42) : vec3(.92, .95, 1.);
    float lw = .04 + 1.15 * l; col = mix(col, wash * lw / max(.35, lum(wash)) * .8, .6 * much * much * on * gw.x * unfaced(ud));
  }
  vec3 bare = col;
  // #352: the pattern's colour – the world's three run into each other from near to far and wander with the pattern;
  // where the dream's picture has a colour of its own the pattern takes some of it, and some of the lamps'
  mat3 T = transpose(tone); float along = fract(F.r * how.x + how.y * pat.z * .5 + .12 * waver(P * 3.)) * 3., top = max(bare.r, max(bare.g, bare.b));
  vec3 lineHue = along < 1. ? mix(T[0], T[1], smoothstep(0., 1., along)) : along < 2. ? mix(T[1], T[2], smoothstep(0., 1., along - 1.)) : mix(T[2], T[0], smoothstep(0., 1., along - 2.));
  vec3 mine = pow(bare / max(1e-3, top), vec3(1.6));
  lineHue = mix(mix(lineHue, hueOf, how.w), mine / max(.3, max(mine.r, max(mine.g, mine.b))), how.z * smoothstep(.1, .45, (top - min(bare.r, min(bare.g, bare.b))) / max(1e-3, top)) * smoothstep(.05, .25, top));
  col *= 1. - min(1., k) * max(.25 * (1. - max(line, glow)), .8 * dark);
  col *= mix(vec3(1.), lineHue, clamp(min(k, 1.) * (line * .85 + glow * .35), 0., .85) * (1. - how.w));   // on a bright place the colour is what the pattern leaves of the light
  col += lineHue * (line * .7 + glow * .3) * min(k, 1.6) * (.26 + (motif == 6 || motif == 8 ? .75 : .4) * much + 1.5 * l) * (1. - col);
  // #343: a material lies on the body, shaded and lit like it – a face keeps clear twice over
  if (mat.x > 4.5 && on > 0.) {
    vec2 nn = D.gb * 2. - 1.; vec3 c = dreamt(u, nn);
    float own = on * unfaced(ud) * mix(.2, 1., smoothstep(.03, .3, bears)) * min(1., 1.5 * a), l0 = lum(bare), lit = .55 + .5 * light;
    vec3 glowing = c * smoothstep(.03, .4, lum(c)) * 1.35;
    vec3 m = mat.x < 5.5 ? c * (.16 + .3 * much + 1.25 * l0) * lit + c * .12 : bare * .45 + glowing * (.25 + .35 * much + 1.4 * l0) * lit * (1. - bare * .45);   // as light: the body in the dark, the bright parts of the dream thrown on it
    col = mix(col, m, own * gw.x * (mat.x < 5.5 ? .92 : 1.));
    col += (c * .6 + .4) * gw.y * own * .45 * (1. - col);
  } else if (mat.x > .5 && on > 0.) {
    on *= gw.x;
    float s = clamp(max(motif == 2 ? dark : line, glow * .55), 0., 1.), km = min(1., 1.7 * a * bears * bears * clear) * s, lit = .5 + .6 * light, deep = 1. - smoothstep(.04, .3, l);
    vec2 way = vec2(dFdx(x), dFdy(x)) / step1;           // raised: the edge towards the light from above is bright, the other dark
    float rim = 4. * s * (1. - s) * (fract(x) < .5 ? 1. : -1.) * (way.x * .5 - way.y * .85), up = max(rim, 0.), low = max(-rim, 0.);
    vec3 m = bare;
    if (mat.x < 1.5) m = mix(m, vec3(1., .74, .3) * (.2 + .9 * l) * lit, km) + vec3(1., .86, .55) * up * .4 * km - m * low * .5 * km;
    else if (mat.x < 2.5) m = m * mix(vec3(1.), vec3(.46, .2, .1), km * .92) + vec3(.5, .2, .09) * deep * km * (.5 + .5 * much);
    else if (mat.x < 3.5) m = m * mix(vec3(1.), vec3(.1, .11, .16), km * .9) + (hueOf * .5 + .5) * deep * km * (.3 + .45 * much);   // on black cloth the ink is pale
    else m = m * (1. + .3 * km) + (hueOf * .5 + .5) * (up * .5 + low * .2 + .1) * km * (1. - m);
    col = mix(col, m, min(1., on));
  }
  return col;
}
// #350: one of the world's three colours (rows of tone), i running round from the first to the third and back
vec3 toneAt(float i) {
  mat3 T = transpose(tone); i = mod(i, 3.);
  return i < 1. ? mix(T[0], T[1], smoothstep(0., 1., i)) : i < 2. ? mix(T[1], T[2], smoothstep(0., 1., i - 1.)) : mix(T[2], T[0], smoothstep(0., 1., i - 2.));
}
// #350, the shapes of light: how far a place is from the lines of a figure (x; 0 on a line) and which of the world's
// colours its line has (y). fl: the flow in turns – every figure comes back to itself after a whole turn
vec2 figure(float s, vec2 p, float fl) {
  if (s < .5) {                                        // honeycomb
    p.x += 3. * fl; vec2 r = vec2(1., 1.7320508), h = r * .5, a = mod(p, r) - h, b = mod(p - h, r) - h, g = dot(a, a) < dot(b, b) ? a : b;
    return vec2(.5 - max(abs(g.x), abs(g.x) * .5 + abs(g.y) * .8660254), floor(rnd(floor((p - g) * 2. + .5)) * 3.));
  }
  if (s < 1.5) {                                       // triangles: three families of lines, 60° apart
    p.x += 4. * fl; float best = 1., which = 0.;
    for (int i = 0; i < 3; i++) { float an = float(i) * 1.0471976, d = abs(fract(dot(p, vec2(cos(an), sin(an))) * .75) - .5); if (d < best) { best = d; which = float(i); } }
    return vec2(best, which);
  }
  vec2 f = fract(p * .42) - .5;                        // nested diamonds, or rings, each in its cell: they run outwards
  float r = (s < 2.5 ? abs(f.x) + abs(f.y) : length(f) * 1.5) * 3.5 - 3. * fl;
  return vec2(abs(fract(r) - .5) * .45, floor(r));     // (their lines as broad as the others')
}

// #350: light that moves over the room (move.x: rings 1, sheets through the depth 3, water 4, shapes 5, crossing waves 6).
// It comes from src: what faces it is lit, what stands between throws a soft shadow behind the motif as the light
// runs through. g gets the light, air its glow in the haze.
void moving(vec2 u, vec2 ud, float z, vec3 n, inout vec3 g, inout vec3 air) {
  vec2 asp = vec2(box.x / box.y, 1.), way = src.xy - u; vec3 l = vec3(way * asp, (src.z - z) * .55);
  float lit = max(0., dot(n, normalize(l)) * .6 + .4), shade = 0.;
  for (int i = 1; i <= 14; i++) {
    float t = float(i) * .045;
    shade = max(shade, smoothstep(.05, .35, texture(tD, ud + way * t).r - mix(z, src.z, t)) * (1. - t));
  }
  vec3 c = vec3(0.); float band = 0.;
  if (move.x < 1.5) {
    float nearD = texture(tD, clamp(move.zw, 0., 1.)).r, rr = length((u - move.zw) * asp) * .85 + .7 * max(0., nearD - z);   // the way out from the motif, through the room
    for (int i = 0; i < 4; i++) {
      float R = ways[i]; if (R < 0.) continue;
      float w = .05 + .04 * R, b = exp(-pow((rr - R) / w, 2.)) * smoothstep(0., .1, R) * (1. - smoothstep(1., 1.6, R));
      c += toneAt(hues[i]) * b; band += b;
    }
  } else if (move.x < 3.5) {
    for (int i = 0; i < 4; i++) {                        // sheets of light through the depth: each lights what stands just there
      float Z = ways[i]; if (Z < 0.) continue;       // (slanted through the room, in turn from either side: a flat wall is crossed too)
      float q = .62 * z + .38 * (mod(hues[i], 2.) < 1. ? u.x : 1. - u.x);
      float b = exp(-pow((q - Z) / .05, 2.)) * smoothstep(0., .08, Z) * smoothstep(1.11, 1.02, Z);
      c += toneAt(hues[i]) * b; band += b;
    }
  } else if (move.x < 4.5) {
    // water: a net of light as on the ground of a pool. Two currents bend it (ways.xy, turns); what is nearer shifts
    // it, so it lies on the motif and breaks at its edge; a beat lets it flare (ways.z)
    vec2 q = u * asp * 5.5 + vec2(1.7, .9) * z * 1.8; float ta = 6.2832 * ways.x, tb = 6.2832 * ways.y;
    for (int i = 0; i < 3; i++) { float f = float(i); q += .6 * vec2(sin(q.y * 1.3 + ta + f * 1.7), cos(q.x * 1.2 - tb + f * 2.3)); }
    float n1 = 1. - abs(sin(q.x * 1.25 + tb)), n2 = 1. - abs(sin(q.y * 1.25 - ta));
    float b = (pow(n1, 5.) + pow(n2, 5.)) * (.7 + .7 * ways.z); band = min(1., b);
    c = toneAt(hues.x + n1 + n2 + z) * b;
  } else if (move.x < 5.5) {
    // shapes: a pattern of geometric figures lies over the room, turned (ways.y) and flowing (ways.x); what is nearer
    // pushes it aside, so it bends over the motif. ways.w: which figure – honeycomb 0, triangles 1, nested diamonds 2,
    // rings in cells 3; between two numbers the one fades into the other. A beat widens the lines
    vec2 o = (u - .5) * asp; float ca = cos(ways.y), sa = sin(ways.y), par = (z - .5) * 4.2, w = .06 + .07 * ways.z;
    vec2 p = vec2(ca * o.x + sa * o.y, ca * o.y - sa * o.x) * 6.5 + par * vec2(1., .6);
    float sh = clamp(ways.w, 0., 3.), s0 = floor(sh), k = smoothstep(0., 1., sh - s0);
    vec2 A = figure(s0, p, ways.x), B = figure(min(3., s0 + 1.), p, ways.x);
    float bA = smoothstep(w, 0., A.x) * (1. - k), bB = smoothstep(w, 0., B.x) * k;
    c = toneAt(hues.x + A.y) * bA + toneAt(hues.x + B.y) * bB; band = min(1., bA + bB);
  } else {
    // waves: rings run out from three places at once – the motif and the two lights – through the depth, and cross:
    // where they meet they shine, between they cancel out. ways.x: their flow (turns), ways.y: the beat's push
    float sum = 0.;
    for (int i = 0; i < 3; i++) {
      vec3 s = i == 0 ? vec3(move.zw, texture(tD, clamp(move.zw, 0., 1.)).r) : i == 1 ? lampA.xyz : lampB.xyz;
      float dd = length((u - s.xy) * asp) + .6 * abs(z - s.z);
      sum += cos(6.2832 * (dd * 7. - ways.x)) / (1. + 2.2 * dd);
    }
    float b = smoothstep(.25, 1.5, sum) * (1. + .8 * ways.y); band = min(1., b);
    c = toneAt(hues.x + sum * .8 + 1.) * b * 1.3;
  }
  g += c * move.y * 1.5 * lit * (1. - .85 * shade);
  g -= vec3(.22 * move.y * shade * min(1., band));     // behind the motif its shadow flashes up as the light runs through – soft, never a hard edge
  air += c * move.y * (.35 + 1.2 * haze.a) * (1. - z) * (1. - z);
}
// #354: the shadow pattern – the light falls through a stencil (depthlight.js GOBOS). A projector above and in front of
// the motif throws it into the room: a place nearer to it catches the pattern smaller and shifted, so the pattern
// follows the body and breaks at its edge; far from the stencil its edges get softer. 1 where light passes, 0 in its
// shadow. Every pattern repeats after 32 cells (the wandering starts over unseen).
float gnoise(vec2 p) {
  vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
  return mix(mix(rnd(mod(i, 32.)), rnd(mod(i + vec2(1., 0.), 32.)), f.x), mix(rnd(mod(i + vec2(0., 1.), 32.)), rnd(mod(i + 1., 32.)), f.x), f.y);
}
float stencil(vec2 u, float z, vec3 n) {
  vec2 asp = vec2(box.x / box.y, 1.), o = (u - vec2(src.x, src.y - .1)) * asp;
  float dd = 1.9 - z, ca = cos(gobo.z), sa = sin(gobo.z);
  vec2 r = vec2(ca * o.x + sa * o.y, ca * o.y - sa * o.x) / dd * 3. * gobo.w, q = r + gobo2.xy;
  float pen = .05 + .09 * (1. - z) + length(fwidth(q)) * .8, kind = gobo.x, m = 1.;
  if (kind < .5) m = smoothstep(.2 - pen, .2 + pen, abs(fract(q.x) - .5));                              // stripes: slats before the light
  else if (kind < 1.5) {                                                                                 // lattice: a window, its panes and bars
    vec2 e = .5 - abs(fract(q * 1.1) - .5); m = smoothstep(.07, .07 + 2. * pen, min(e.x, e.y));
  } else if (kind < 2.5) {                                                                               // canopy: light through leaves
    float nn = .6 * gnoise(q * 2.5) + .4 * gnoise(q * 6. + 7.3);
    m = smoothstep(.5 - pen * .6, .5 + pen * .6, nn);
  } else if (kind < 3.5) {                                                                               // rays: a crown of rays from above
    vec2 c = r * .45 + vec2(0., 1.1); float an = atan(c.x, c.y) / TAU * 40. + gobo2.x;
    m = smoothstep(.22 - pen, .22 + pen, abs(fract(an) - .5));
  } else if (kind < 4.5) {                                                                               // dots: round holes in the stencil
    vec2 f = fract(q * 1.2 + vec2(.5 * floor(q.y * 1.2), 0.)) - .5; m = smoothstep(.33 + pen, .33 - pen, length(f));
  } else {                                                                                               // ripples: light through moving water
    float w1 = abs(sin(3.14159 * (q.x + .22 * sin(TAU * q.y)))), w2 = abs(sin(3.14159 * (q.y + .22 * sin(TAU * q.x + 1.7))));
    m = .25 + .75 * smoothstep(.3, .85 + pen, max(1. - w1, 1. - w2));   // (water lets light through everywhere, the net is where it gathers)
  }
  // a place that turns away from the projector catches less of it (only a little: the pattern is never lost on a slope)
  vec3 l = normalize(vec3(o, dd * .7));
  return mix(1., clamp(m, 0., 1.), .55 + .45 * max(0., dot(n, l)));
}
vec3 lighted(vec3 col, vec2 u, vec2 ud, float a) {
  vec3 D = texture(tD, ud).rgb, air = vec3(0.), g = vec3(0.);
  vec2 nn = D.gb * 2. - 1.; vec3 n = normalize(vec3(nn, sqrt(max(.05, 1. - dot(nn, nn)))));
  lamp(u, ud, D.r, n, lampA, colA, g, air); lamp(u, ud, D.r, n, lampB, colB, g, air);
  if (move.y > 0.) moving(u, ud, D.r, n, g, air);
  vec3 fall = max(g, vec3(0.));
  col *= 1. - mat.w * (1. - (mat.x < .5 ? .6 : 1.) * smoothstep(.05, .45, D.r));  // #343: the room behind a person gets dark – and the person a little, where light is all that lies on them
  float q = (D.r - wave.x) / wave.y;                   // the wave of light on its way through the room, from far to near
  float full = smoothstep(.55, 1., a);                 // the upper part of the slider: the room gets darker, the lamps and their glow stronger
  g = mix(vec3(1.), max(vec3(.05), .5 - .25 * full + (2.4 + 2.2 * full) * g) + haze.rgb * wave.z * exp(-q * q) * (1. + full), a);
  // darker: less of it; brighter: the dark is lifted, nothing burns out
  col = mix(1. - pow(max(1. - col, 1e-4), g), col * g, step(g, vec3(1.)));
  col += (air * (1. + 1.5 * full) + haze.rgb * haze.a * (.12 + .14 * full) * (1. - D.r) * (1. - D.r)) * a * (1. - col);
  if (gobo.y > 0. && a > 0.) {                         // #354: through the stencil – shadow where it holds the light back, a little more light where it passes; a face stays itself
    float m = stencil(u, D.r, n), A = gobo.y * min(1., a * 5.) * mix(.25, 1., unfaced(ud));
    col *= 1. - .6 * A * (1. - m);
    col += A * m * .3 * (colA * lampA.w + colB * lampB.w) * .6 * lum(col) * (1. - col);
  }
  if (lineK > 0.) col = contours(col, u, ud, fall, lineK * inside(ud));
  return col + (fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453) - .5) / 255.;   // no steps in the soft light
}
void main() {
  vec2 u = (v - rect.xy) / rect.zw;                    // the picture's place on the canvas; a moving picture may reach past it
  vec2 uw = warpK > 0. && inside(u) > .5 ? clamp(u - texture(tWarp, u).xy * warpK, 0., 1.) : u;
  vec2 uf = moved(uw, mNew); float inF = inside(uf);
  vec3 col = morphed(uw);
  if (smoothOn > .5) col = mix(col, pic(tS, uf, pxS), inF);
  col = layer(layer(layer(col, tL0, u, lay.x), tL1, u, lay.y), tL2, u, lay.z);
  if (k > 0.) { vec3 f = clamp(hue * texture(tF, uf).rgb, 0., 1.); col = mix(col, f * (1. - 2. * inv) + inv, k * inF); }
  if (lightK + lineK > 0.) col = lighted(col, uw, clamp(uf, 0., 1.), lightK * inF);
  if (tint.a > 0.) col = mix(col, setLum(tint.rgb, lum(col)), tint.a * inside(u));  // the poi's colour, "color"
  if (paintK > 0.) col += texture(tP, u).rgb * inside(u) * paintK * (1. - col);   // the light painting over it, "screen"
  o = vec4(clamp(sat * clamp(col * br, 0., 1.), 0., 1.) * master, 1.);
}`,
  };
  // the colour matrices of the CSS filters hue-rotate and saturate (row by row), so both drawings give the same colours
  const hueMatrix = deg => {
    const c = Math.cos(deg * Math.PI / 180), s = Math.sin(deg * Math.PI / 180);
    return [0.213 + c * 0.787 - s * 0.213, 0.715 - c * 0.715 - s * 0.715, 0.072 - c * 0.072 + s * 0.928,
      0.213 - c * 0.213 + s * 0.143, 0.715 + c * 0.285 + s * 0.140, 0.072 - c * 0.072 - s * 0.283,
      0.213 - c * 0.213 - s * 0.787, 0.715 - c * 0.715 + s * 0.715, 0.072 + c * 0.928 + s * 0.072];
  };
  const satMatrix = s => [0.213 + 0.787 * s, 0.715 - 0.715 * s, 0.072 - 0.072 * s,
    0.213 - 0.213 * s, 0.715 + 0.285 * s, 0.072 - 0.072 * s, 0.213 - 0.213 * s, 0.715 - 0.715 * s, 0.072 + 0.928 * s];
  const REST = [0.5, 0.5, 0, 1], FULL = [1, 1, 0, 0];
  const NO_TINT = [0, 0, 0, 0], NO_TONE = [1, 1, 1, 1, 1, 1, 1, 1, 1], NO_RINGS = [-1, -1, -1, -1];
  const FLOW_UNIT = 508;                                // the field's bytes: steps of 1/508 of the picture (flow.py)
  // a picture of iw × ih covering a buffer of w × h: scale and offset of its texture coordinates
  const cover = (iw, ih, w, h) => {
    const s = Math.max(w / iw, h / ih), sx = w / (iw * s), sy = h / (ih * s);
    return [sx, sy, (1 - sx) / 2, (1 - sy) / 2];
  };

  // ---------- the chain on one WebGL 2 canvas; null when the browser has none ----------
  function glChain(cv, software, rnd) {
    const gl = cv.getContext('webgl2', { alpha: false, antialias: false, depth: false, stencil: false,
      powerPreference: 'high-performance', failIfMajorPerformanceCaveat: !software });
    if (!gl || gl.isContextLost()) return null;
    const vs = gl.createShader(gl.VERTEX_SHADER);
    gl.shaderSource(vs, VERT); gl.compileShader(vs);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    const progs = {};
    function prog(name) {
      if (progs[name]) return progs[name];
      const fs = gl.createShader(gl.FRAGMENT_SHADER), p = gl.createProgram();
      gl.shaderSource(fs, FRAG[name]); gl.compileShader(fs);
      gl.attachShader(p, vs); gl.attachShader(p, fs); gl.bindAttribLocation(p, 0, 'pos'); gl.linkProgram(p);
      if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(`shader ${name}: ${gl.getShaderInfoLog(fs) || gl.getProgramInfoLog(p)}`);
      return (progs[name] = { p, loc: {} });
    }
    // the shaders are built one by one ahead of their use, so the first frame of an effect is not held up by it
    // (one that cannot be built is left alone here: drawing with it fails, and the view turns to Canvas 2D)
    const waiting = Object.keys(FRAG);
    (function warm() {
      if (gl.isContextLost() || !waiting.length) return;
      try { prog(waiting.shift()); } catch (e) { return; }
      setTimeout(warm, 30);
    })();
    const loc = (pr, n) => n in pr.loc ? pr.loc[n] : (pr.loc[n] = gl.getUniformLocation(pr.p, n));
    // one pass: the shader `name` with its numbers and textures, drawn into the buffer t (null: the canvas itself)
    function draw(name, vals, texs, t) {
      const pr = prog(name); gl.useProgram(pr.p);
      for (const n in vals) {
        const l = loc(pr, n), x = vals[n];
        if (l === null) continue;
        if (typeof x === 'number') gl.uniform1f(l, x);
        else if (x instanceof Float32Array) gl.uniform4fv(l, x);   // an array of vec4 (the light painting's strips)
        else if (x.length === 2) gl.uniform2fv(l, x); else if (x.length === 4) gl.uniform4fv(l, x);
        else if (x.length === 9) gl.uniformMatrix3fv(l, true, x); else gl.uniform3fv(l, x);
      }
      Object.keys(texs).forEach((n, unit) => { gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, texs[n]); gl.uniform1i(loc(pr, n), unit); });
      gl.bindFramebuffer(gl.FRAMEBUFFER, t ? t.fbo : null); gl.viewport(0, 0, t ? t.w : cv.width, t ? t.h : cv.height);
      gl.uniform1f(loc(pr, 'flip'), t ? 0 : 1); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    }
    function texture(filter) {
      const tex = gl.createTexture();
      gl.bindTexture(gl.TEXTURE_2D, tex);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, filter); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, filter === gl.NEAREST ? gl.NEAREST : gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
      return tex;
    }
    // a buffer to draw into (kind: how its colours are kept); fit() tells whether it had to be made anew (then it is empty)
    const BYTES = [gl.RGBA, gl.UNSIGNED_BYTE];
    function target(filter = gl.LINEAR, kind = BYTES) {
      const t = { tex: texture(filter), fbo: gl.createFramebuffer(), w: 1, h: 1, kind };
      gl.bindFramebuffer(gl.FRAMEBUFFER, t.fbo); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t.tex, 0);
      return t;
    }
    function fit(t, w, h) {
      if (t.w === w && t.h === h) return false;
      gl.bindTexture(gl.TEXTURE_2D, t.tex); gl.texImage2D(gl.TEXTURE_2D, 0, t.kind[0], w, h, 0, gl.RGBA, t.kind[1], null);
      t.w = w; t.h = h; return true;
    }
    // #205 (Pf-4 of #187): the smoothing mixes a little of the new picture into what is shown, sixty times a second.
    // Kept in 8 bits, a step smaller than half a brightness level is rounded away and a shadow of the old picture
    // stays for good; kept as floating-point numbers it arrives. The finest kind the graphics card can draw into wins.
    const precise = (() => {
      const kinds = [];
      if (gl.getExtension('EXT_color_buffer_float')) {
        if (gl.getExtension('OES_texture_float_linear')) kinds.push([gl.RGBA32F, gl.FLOAT]);
        kinds.push([gl.RGBA16F, gl.HALF_FLOAT]);
      }
      for (const kind of kinds) {
        const t = target(gl.LINEAR, kind); fit(t, 2, 2);
        gl.bindFramebuffer(gl.FRAMEBUFFER, t.fbo);
        const ok = gl.checkFramebufferStatus(gl.FRAMEBUFFER) === gl.FRAMEBUFFER_COMPLETE;
        gl.deleteFramebuffer(t.fbo); gl.deleteTexture(t.tex);
        if (ok) return kind;
      }
      return null;
    })();
    // the pictures and layers as textures: loaded anew only when the element shows something else
    const pic = () => ({ tex: texture(gl.LINEAR_MIPMAP_LINEAR), src: '', w: 0, h: 0, n: 0 });
    function load(p, el) {
      if (el.src === p.src || !el.complete || !el.naturalWidth) return;
      gl.bindTexture(gl.TEXTURE_2D, p.tex); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, el); gl.generateMipmap(gl.TEXTURE_2D);
      p.src = el.src; p.w = el.naturalWidth; p.h = el.naturalHeight; p.n++; shown = '';
    }
    const pics = new Map(), layerTex = [texture(gl.LINEAR), texture(gl.LINEAR), texture(gl.LINEAR)];
    // the smoothed picture and a second buffer of its kind: every step is drawn from the one into the other
    const smooth = target(gl.LINEAR, precise || BYTES), relaid = target(gl.LINEAR, precise || BYTES);
    const bufs = [target(), target(), target()], small = target(gl.NEAREST), st = {};
    const SETTLED = 1 / 512;                             // what is left of the older pictures in the smoothed one: nothing to see
    let smoothReady = false, smoothOf = null, smoothWait = 0, rest = 1, prevAt = -1, shown = '', last = null, drawn = 0;
    const turn = () => { [smooth.tex, relaid.tex, smooth.fbo, relaid.fbo] = [relaid.tex, smooth.tex, relaid.fbo, smooth.fbo]; };
    // #205: the flow field as a texture – two signed bytes per vector, read between its points
    const flowTex = texture(gl.LINEAR);
    let flowOf = null;
    function loadFlow(fl) {
      if (fl === flowOf) return;
      gl.bindTexture(gl.TEXTURE_2D, flowTex); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RG8_SNORM, fl.cols, fl.rows, 0, gl.RG, gl.BYTE, fl.data);
      gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4);
      flowOf = fl; shown = '';
    }
    // #282: the motion field as a texture – two half floats per cell (dx, dy as shares of the picture), read between
    // its cells; loaded anew only when the field has changed (its count n)
    const warpTex = texture(gl.LINEAR);
    let warpOf = -1;
    function loadWarp(wp) {
      if (wp.n === warpOf) return;
      gl.bindTexture(gl.TEXTURE_2D, warpTex); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RG16F, wp.cols, wp.rows, 0, gl.RG, gl.FLOAT, wp.data);
      warpOf = wp.n;
    }
    // #344: the depth of the two pictures (the maps of depth.py, one texture per picture element) and the room the light
    // reads: the maps on the same way into each other as their pictures, and steadied in time like the smoothing. All of
    // it exists only while the light is on.
    const maps = new Map(), room = target(gl.LINEAR, precise || BYTES), room2 = target(gl.LINEAR, precise || BYTES);
    const form = target(gl.LINEAR, precise || BYTES), form2 = target(gl.LINEAR, precise || BYTES), hill = target(gl.LINEAR, precise || BYTES), hill2 = target(gl.LINEAR, precise || BYTES), edge = target(gl.NEAREST, precise || BYTES);   // the relief, only while the patterns show
    // #345: the picture of the dream that lies on the motif, and a second buffer to let the next one soak in
    const dreamTex = texture(gl.LINEAR); let cloth = null, cloth2 = null, clothOf = null, clothRest = 0, clothK = 0;
    const swapped = (p, q) => { [p.tex, q.tex, p.fbo, q.fbo] = [q.tex, p.tex, q.fbo, p.fbo]; }, roomTurn = () => swapped(room, room2);
    let formReady = false, roomReady = false, roomOf = '', roomRest = 1, roomK = 0, roomAge = 0;
    function mapOf(el, bmp) {
      if (!bmp || !bmp.width) return null;
      let m = maps.get(el);
      if (!m) maps.set(el, m = { tex: texture(gl.LINEAR), of: null, w: 0, h: 0, n: 0 });
      if (m.of !== bmp) {
        gl.bindTexture(gl.TEXTURE_2D, m.tex); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, bmp);
        m.of = bmp; m.w = bmp.width; m.h = bmp.height; m.n++;
      }
      return m;
    }
    // #345: how much of the dream's material may show (0: the dream has painted nothing yet)
    function clothStep(f) {
      const want = f.light && f.light.mat && f.light.mat[0] > 4, bmp = want ? f.stuff : null;
      if (!want || !bmp || !bmp.width) {
        if (!want && cloth) { for (const t of [cloth, cloth2]) { gl.deleteFramebuffer(t.fbo); gl.deleteTexture(t.tex); } cloth = cloth2 = null; }
        clothOf = null; clothK = 0;
        return 0;
      }
      if (bmp !== clothOf) {
        gl.bindTexture(gl.TEXTURE_2D, dreamTex); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, bmp);
        clothOf = bmp; clothRest = 1;
      }
      if (!cloth) { cloth = target(gl.LINEAR, precise || BYTES); cloth2 = target(gl.LINEAR, precise || BYTES); }
      const fresh = [fit(cloth, bmp.width, bmp.height), fit(cloth2, bmp.width, bmp.height)].some(Boolean);
      if (fresh || clothRest > SETTLED) {
        const share = fresh ? 1 : 1 - Math.exp(-f.dt / 0.5);
        draw('soak', { share }, { acc: cloth.tex, tNew: dreamTex }, cloth2); swapped(cloth, cloth2);
        clothRest *= 1 - share; shown = '';
      }
      clothK += (1 - clothK) * (1 - Math.exp(-f.dt / 0.6)); if (clothK > 0.996) clothK = 1;
      return clothK;
    }
    // how much of the light may show (0: no depth yet, or none came for a while); brings the room up to date
    function roomStep(f, front, back, p) {
      const lines = !!f.light && f.light.p > 0;
      if (!lines && form.w > 1) for (const t of [form, form2, hill, hill2, edge]) fit(t, 1, 1);
      if (!lines) formReady = false;
      if (!f.light || !(f.light.k > 0 || lines)) {
        if (room.w > 1) { fit(room, 1, 1); fit(room2, 1, 1); for (const m of maps.values()) gl.deleteTexture(m.tex); maps.clear(); }
        roomReady = false; roomK = 0; roomAge = 0;
        return 0;
      }
      const isA = f.front === f.a, F = mapOf(f.front, isA ? f.depthA : f.depthB), O = mapOf(isA ? f.b : f.a, isA ? f.depthB : f.depthA);
      const [sw, sh] = Fx.fit(f.fxSize[0], f.fxSize[1], 384);
      if ([fit(room, sw, sh), fit(room2, sw, sh)].some(Boolean)) roomReady = false;
      if (lines && [fit(form, sw, sh), fit(form2, sw, sh)].some(Boolean)) formReady = false;
      let fresh = !formReady;
      // a map covers its picture (a clip's own may have another shape), the picture its box
      const laid = (m, q) => { const a = cover(q.w, q.h, sw, sh), b = cover(m.w, m.h, q.w, q.h); return [a[0] * b[0], a[1] * b[1], a[2] * b[0] + b[2], a[3] * b[1] + b[3]]; };
      if (roomReady && f.rebase) {                       // a new picture took over: the room stays where it is shown
        draw('rebase', { cNew: F ? laid(F, front) : FULL, mOld: f.rebase, box: [sw, sh] }, { tOld: room.tex, tNew: F ? F.tex : room.tex }, room2);
        roomTurn(); fresh = true;
      }
      roomAge = F ? 0 : roomAge + f.dt;
      if (F) {
        const of = `${F.tex === (maps.get(f.a) || {}).tex}${F.n}`, fading = p.vals.hasOld > 0 && !!O;
        if (of !== roomOf || fading || !roomReady) roomRest = 1;
        roomOf = of;
        if (roomRest > SETTLED) {
          const share = roomReady ? 1 - Math.exp(-f.dt / 0.16) : 1;
          const alike = m => Math.abs(m.w / m.h - front.w / front.h) < 0.05 * front.w / front.h;   // the field is the picture's, not the clip's
          draw('cover', { ...p.vals, cNew: laid(F, front), cOld: O ? laid(O, back.w ? back : front) : FULL, box: [sw, sh], hasOld: fading ? 1 : 0,
            mixv: fading ? p.vals.mixv : 1, flowK: fading && alike(F) && alike(O) ? p.vals.flowK : 0, sharp: 0, share, quick: f.light.mat ? f.light.mat[2] : 0 },
          { tOld: O ? O.tex : F.tex, tNew: F.tex, tFlow: flowTex, acc: room.tex }, room2);
          roomTurn(); roomReady = true; roomRest *= 1 - share; shown = ''; fresh = true;
        }
      }
      if (lines && fresh && roomReady) {
        const bw = Math.max(8, Math.round(sw / 4)), bh = Math.max(8, Math.round(sh / 4));
        fit(hill, bw, bh); fit(hill2, bw, bh);
        draw('broad', { dir: [1 / bw, 0], first: 1 }, { src: room.tex }, hill); draw('broad', { dir: [0, 1 / bh], first: 0 }, { src: hill.tex }, hill2);
        draw('relief', { box: [sw, sh], cNew: cover(front.w, front.h, sw, sh), share: formReady ? 1 - Math.exp(-f.dt / (f.light.mat && f.light.mat[2] ? 0.1 : 0.4)) : 1, 'faces[0]': new Float32Array(f.light.faces || 16) }, { tD: room.tex, tB: hill2.tex, tN: front.tex, acc: form.tex }, form2);
        swapped(form, form2); formReady = true; shown = '';
        fit(edge, bw * 2, bh * 2); draw('edge', { box: [sw, sh] }, { tD: room.tex, tR: form.tex }, edge);
      }
      // it comes softly with the first depth, and leaves softly when none has come for a while
      roomK = Math.max(0, Math.min(1, roomK + (roomReady && roomAge < 3 ? f.dt : -f.dt) / 1.2));
      // effects that fold the picture fold it away from its depth: the light steps back
      const am = (f.fx && f.fx.amts) || {}, folded = Math.max(am.mirror || 0, am.kaleido || 0, am.mandala || 0, am.tunnel || 0) * (f.fx ? f.k : 0);
      return roomK * roomK * (3 - 2 * roomK) * (1 - 0.8 * Math.min(1, folded));
    }
    // small copies of what is shown, read back without making the graphics card wait (snapshot below) – one per reader
    // (the movement detection, #212 the room light): each keeps its own size and its own copy on the way
    const shots = {};
    const shotOf = slot => shots[slot] || (shots[slot] = { t: target(), buf: null, sync: null, w: 0, h: 0, cv: null, px: null, n: 0 });
    // the smoothed picture as the effects read it: as it is, covering the buffer
    const plain = (tex, bw, bh) => ({ vals: { cNew: FULL, cOld: FULL, mOld: REST, mNew: REST, box: [bw, bh], mixv: 1, hasOld: 0, flowK: 0, share: 1 },
      texs: { tOld: tex, tNew: tex, tFlow: flowTex, acc: tex } });

    // the effects in their order, from the smoothed picture or the two cross-fading ones; returns the buffer with the
    // result. The smoothed picture is read where it is; the two pictures are first laid into a buffer, covering it.
    function effects(f, pair) {
      const [w, h] = f.fxSize, p = f.fx, R = [w, h];
      if (bufs.map(b => fit(b, w, h)).some(Boolean)) prevAt = -1;
      const free = [0, 1, 2].filter(i => i !== prevAt), prev = prevAt < 0 ? null : bufs[prevAt];
      let out = free[0], spare = free[1], from = smooth, done = -1;
      const pass = (name, vals, texs) => { draw(name, vals, texs, bufs[out]); from = bufs[out]; done = out; [out, spare] = [spare, out]; };
      if (!f.smoothing) { const two = pair(w, h); pass('cover', two.vals, two.texs); }
      const common = { R, c: [w * (p.cx == null ? 0.5 : p.cx), h * (p.cy == null ? 0.5 : p.cy)], pulse: +p.pulse || 0, bass: +p.bass || 0,
        spin: +p.spin || 0, t: +p.t || 0, dir: p.dir || 1, loc: p.loc || 0, ang: p.ang || 0 };
      const seed = Math.abs(Math.round(+p.seed || 0));
      for (const name of Fx.ORDER) {
        const a = Math.min(1, (p.amts && p.amts[name]) || 0);
        if (a < 0.02 || ((name === 'feedback' || name === 'trails') && !prev)) continue;
        const vals = { ...common, a };
        if (name === 'mirror') vals.opt = seed % 2;
        if (name === 'mandala') vals.opt = 8 + 2 * (seed % 3);
        if (name === 'glitch') { const sl = Fx.slices(st, p, rnd); vals.ns = sl.length; vals.sl = sl.flat(); }
        if (name === 'pixel' || name === 'raster') {
          vals.grid = name === 'pixel' ? Fx.pixelGrid(w, h, a, p) : Fx.rasterGrid(w, h); vals.opt = seed % 3 !== 0 ? 1 : 0;
          fit(small, vals.grid[0], vals.grid[1]);
          draw('down', {}, { src: from.tex }, small);
        }
        pass(name, vals, { src: from.tex, prev: (prev || from).tex, small: small.tex });
      }
      // nothing drawn (only feedback or trails asked for, and no frame before this one): they need a first frame to read
      if (done < 0) { const same = plain(smooth.tex, w, h); pass('cover', same.vals, same.texs); }
      prevAt = done;
      return from;
    }
    // #284: the light painting, piled up in a buffer of its own (and a second of its kind: every step is drawn from the
    // one into the other). Kept as floating-point numbers it fades smoothly; in 8 bits a fade waits until it is a
    // twelfth, as fx.js does. Once nothing new came for a long while there is nothing left to show and nothing is drawn.
    const paintBufs = [target(gl.LINEAR, precise || BYTES), target(gl.LINEAR, precise || BYTES)];
    let paintAt = 0, paintReady = false, paintWait = 0, paintIdle = 0;
    function painted(p, w, h, dt) {
      if (paintBufs.map(b => fit(b, w, h)).some(Boolean)) paintReady = false;
      const strips = p.strips || [];
      paintIdle = strips.length ? 0 : paintIdle + dt;
      if (!paintReady) {
        gl.bindFramebuffer(gl.FRAMEBUFFER, paintBufs[paintAt].fbo); gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT);
        paintReady = true; paintWait = 0;
      }
      if (paintIdle > 6 * p.life) return null;          // all faded: nothing to draw, nothing to show
      paintWait += dt;
      let fade = Math.exp(-paintWait / Math.max(0.05, p.life));
      if (!precise && fade > 0.92) fade = 1; else paintWait = 0;
      if (fade < 1 || strips.length) {
        for (let i = 0; i < Math.max(1, strips.length); i += PAINT_N) {
          const part = strips.slice(i, i + PAINT_N), seg = new Float32Array(PAINT_N * 4), col = new Float32Array(PAINT_N * 4);
          part.forEach((q, n) => { seg.set(q.slice(0, 4), n * 4); col.set(q.slice(4, 8), n * 4); });
          draw('paint', { R: [w, h], fade: i ? 1 : fade, ns: part.length, seg, col }, { acc: paintBufs[paintAt].tex }, paintBufs[1 - paintAt]);
          paintAt = 1 - paintAt;
        }
      }
      return paintBufs[paintAt].tex;
    }
    const present = () => { if (last) draw('final', last.vals, last.texs, null); };
    return {
      // f: {a, b, front (elements), mix (how far the front picture is there, 0…1), mA, mB (their motion), flow (#205: the
      //     field from the picture before to the front one, {cols, rows, data: Int8Array, k}, or null), rebase (#215: a new
      //     picture took over – how the one before lies against it, or null), tau, dt, fx, k, br, sat, master,
      //     layers: [{el, screen} or null], view (the canvas in CSS pixels), dpr (device pixels per CSS pixel),
      //     rect (the picture's place on the canvas, as shares), fxSize, smoothSize (the buffers at their largest),
      //     warp (#282: the motion field, {cols, rows, data: Float32Array of dx, dy, k, energy, n}, or null), sharp (0…1),
      //     light (#344: {k, a, b (lamps: x, y, z, strength), ca, cb (their colours), haze (colour, how much), wave (where,
      //     how wide, how strong, 0),
      //     p, pat, pat2, tone, how (the patterns along the contours: how much, their numbers and colours – see the shader),
      //     move, ways, hues, src (#350: how the light moves, depthlight.js), gobo, gobo2 (#354: the shadow pattern)} or null), depthA, depthB (the depth maps of the two pictures, or null)}
      draw(f) {
        for (const el of [f.a, f.b]) { if (!pics.has(el)) pics.set(el, pic()); load(pics.get(el), el); }
        const A = pics.get(f.a), B = pics.get(f.b), front = pics.get(f.front), back = front === A ? B : A;
        const p = f.fx, k = p ? f.k : 0, on = f.layers.map(l => l && l.el.width ? l : null);
        const paint = f.poi && f.poi.paint && f.poi.paint.k > 0 ? f.poi.paint : null, tint = f.poi && f.poi.tint && f.poi.tint[3] > 0 ? f.poi.tint : null;   // #284
        // #210: the canvas is as fine as the finest thing on it – a picture covering its place at its own resolution, the
        // effects' buffer, a touch layer – and never finer than the screen: every pixel more is work the AI waits for
        const [vw, vh] = f.view, bw = vw * f.rect[2], bh = vh * f.rect[3], own = q => q.w ? Math.min(q.w / bw, q.h / bh) : 0;
        const fine = Math.min(f.dpr, Math.max(own(A), own(B), k > 0 || paint ? f.fxSize[0] / bw : 0, ...on.map(l => l ? l.el.width / bw : 0)) || f.dpr);
        const [w, h] = Fx.fit(vw * fine, vh * fine, 2560);
        if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; shown = ''; }
        if (!front.w) { smoothReady = false; prevAt = -1; paintReady = false; gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT); last = null; return; }
        // #205: for a frame or two the element of a new picture is still loading and its texture holds the picture from
        // two pictures ago – blending towards that would move the stage back: the picture before stays until it is there
        const late = front.src !== f.front.src && back.w > 0;
        const mixv = late ? 0 : Math.max(0, Math.min(1, f.mix)), fading = back.w > 0 && mixv < 1;
        const flowK = fading && f.flow && f.flow.k > 0 ? f.flow.k * 127 / FLOW_UNIT : 0;
        if (flowK) loadFlow(f.flow);
        const mF = f.front === f.a ? f.mA : f.mB, mO = f.front === f.a ? f.mB : f.mA;
        // the two pictures on their way into each other, covering a box of bw × bh: as they lie on the stage, or
        // (lying: false) in a buffer that is drawn as the front one lies – the one before lies against it there
        const pair = (pw, ph, lying) => ({ vals: { cNew: cover(front.w, front.h, pw, ph), cOld: back.w ? cover(back.w, back.h, pw, ph) : FULL,
          mNew: lying ? mF : REST, mOld: lying ? mO : [mF[0], mF[1], mO[2] - mF[2], mO[3] / mF[3]], box: [pw, ph], mixv, hasOld: fading ? 1 : 0, flowK, share: 1 },
          texs: { tOld: back.tex, tNew: front.tex, tFlow: flowTex, acc: front.tex } });
        const smoothing = f.tau > 0.02;
        if (smoothing) {                                 // a little of what the two pictures show now into the smoothed picture
          const ks = Math.min(1, own(front) * bw / f.smoothSize[0]);   // no finer than the picture itself
          const sw = Math.max(2, Math.round(f.smoothSize[0] * ks)), sh = Math.max(2, Math.round(f.smoothSize[1] * ks));
          if ([fit(smooth, sw, sh), fit(relaid, sw, sh)].some(Boolean)) smoothReady = false;
          if (smoothReady && f.rebase) {                 // what is shown stays where it is; the new picture joins it there
            draw('rebase', { cNew: cover(front.w, front.h, sw, sh), mOld: f.rebase, box: [sw, sh] }, { tOld: smooth.tex, tNew: front.tex }, relaid);
            turn();
          }
          // a new picture to catch up with, or the two still on their way: nothing rests
          if (!smoothReady || smoothOf !== front.tex || smooth.n !== front.n || fading) rest = 1;
          smoothOf = front.tex; smooth.n = front.n;
          if (rest > SETTLED) {                          // once it has caught up, it rests until the next picture
            smoothWait += f.dt;
            const share = smoothReady ? 1 - Math.exp(-smoothWait / Math.max(0.016, f.tau)) : 1;
            // without a precise buffer a tiny share would be rounded away: it waits until it has grown to a tenth
            if (precise || share >= 0.1) {
              const from = pair(sw, sh, false); from.vals.share = share; from.texs.acc = smooth.tex;
              draw('cover', { ...from.vals, quick: 0 }, from.texs, relaid); turn();
              smoothReady = true; smoothWait = 0; rest *= 1 - share; shown = '';
            }
          }
        } else { smoothReady = false; smoothWait = 0; }
        const li = f.light, roomNow = roomStep(f, front, back, pair(8, 8, false));   // #344
        const lightK = roomNow && Math.min(1, li.k) * roomNow, lineK = roomNow && li.p > 0 ? Math.min(1, li.p) * roomNow : 0;
        const clothNow = clothStep(f);                   // #345
        let result = null;
        if (k > 0) result = effects({ ...f, smoothing }, (pw, ph) => pair(pw, ph, false)); else prevAt = -1;
        const paintTex = paint ? painted(paint, f.fxSize[0], f.fxSize[1], f.dt) : null;
        if (!paint) paintReady = false;
        const lay = [0, 0, 0];
        on.forEach((l, i) => {
          if (!l) return;
          gl.bindTexture(gl.TEXTURE_2D, layerTex[i]); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
          gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, l.el); lay[i] = l.screen ? 2 : 1;
        });
        const hue = p && p.hue ? Math.round(p.hue) : 0, inv = p && p.inv > 0.02 ? Math.min(0.85, p.inv) : 0;
        const lying = pair(w * f.rect[2], h * f.rect[3], true);
        // #282: the movement's field (nothing to bend while it rests) and the sharpening, one pixel of each picture apart
        const wp = f.warp && f.warp.k > 0 && f.warp.energy > 0 && f.warp.data && f.warp.data.length === f.warp.cols * f.warp.rows * 2 ? f.warp : null;
        if (wp) loadWarp(wp);
        const sharp = Math.max(0, Math.min(1, +f.sharp || 0)), px = q => (q.w ? [1 / q.w, 1 / q.h] : [0, 0]);
        const vals = { ...lying.vals, rect: f.rect, smoothOn: smoothing ? 1 : 0, k, inv, br: f.br, master: f.master, lay,
          hue: hueMatrix(hue), sat: satMatrix(f.sat), warpK: wp ? wp.k : 0, warpN: wp ? wp.n : 0, sharp,
          pxNew: px(front), pxOld: px(back), pxS: [1 / smooth.w, 1 / smooth.h], paintK: paintTex ? paint.k : 0, tint: tint || NO_TINT,
          lightK, lineK, ...(lineK > 0 ? { pat: li.pat, pat2: li.pat2, tone: li.tone || NO_TONE, how: li.how || [0, 0, 0, 1] } : {}), mat: li && li.mat ? [li.mat[0], li.mat[1] * (li.mat[0] > 4 ? clothNow : 1), 0, li.mat[3] * roomNow] : NO_TINT,
          grown: li && li.grown ? li.grown[0] : 1, ...(li && (li.mat || li.gobo) ? { 'faces[0]': new Float32Array(li.faces || 16) } : {}), ...(lightK + lineK > 0 ? { lampA: li.a, lampB: li.b, colA: li.ca, colB: li.cb, haze: li.haze, wave: li.wave, tone: li.tone || NO_TONE,
            move: li.move || NO_TINT, ways: li.ways || NO_RINGS, hues: li.hues || NO_TINT, src: li.src || NO_TINT, gobo: li.gobo || NO_TINT, gobo2: li.gobo2 || NO_TINT } : {}) };
        // a still picture (no motion or fade, the smoothing caught up, no effect, layer or light painting at work) is not drawn again
        const still = (!smoothing || rest <= SETTLED) && !result && !lay.some(Boolean) && !paintTex ? JSON.stringify(vals) : '';
        if (still && still === shown) return;
        shown = still; drawn++;
        last = { vals, texs: { ...lying.texs, tS: smooth.tex, tF: (result || smooth).tex, tL0: layerTex[0], tL1: layerTex[1], tL2: layerTex[2], tWarp: warpTex, tP: paintTex || smooth.tex, tD: room.tex, tR: form.tex, tE: edge.tex, tM: cloth ? cloth.tex : room.tex } };
        present();
      },
      // #205 (Pf-6 of #187): what the audience sees, small (w × h), as a canvas – without holding up the graphics card.
      // Each call asks for a copy of the picture as it is now and returns the copy the call before asked for (cv: null
      // until one has arrived; n: how many have): the pixels travel to the page's memory beside the drawing instead
      // of stopping it. slot: whose copy (each reader has its own); bare: without the master fader (#212: the room
      // light dims itself); raw: only the pixels (shot.px), no canvas made of them (#212: the room light reads numbers)
      snapshot(w, h, slot = 'view', bare = false, raw = false) {
        const shot = shotOf(slot);
        if (shot.sync) {
          const state = gl.clientWaitSync(shot.sync, 0, 0);
          if (state === gl.TIMEOUT_EXPIRED) return shot;
          gl.deleteSync(shot.sync); shot.sync = null;
          if (state !== gl.WAIT_FAILED) {
            if (!shot.px || shot.px.width !== shot.w || shot.px.height !== shot.h) shot.px = new ImageData(shot.w, shot.h);
            gl.bindBuffer(gl.PIXEL_PACK_BUFFER, shot.buf); gl.getBufferSubData(gl.PIXEL_PACK_BUFFER, 0, shot.px.data); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null);
            if (!raw) {
              if (!shot.cv) shot.cv = document.createElement('canvas');
              if (shot.cv.width !== shot.w || shot.cv.height !== shot.h) { shot.cv.width = shot.w; shot.cv.height = shot.h; }
              shot.cv.getContext('2d').putImageData(shot.px, 0, 0);
            }
            shot.n++;
          }
        }
        if (last) {
          fit(shot.t, w, h); shot.w = w; shot.h = h;
          draw('final', { ...last.vals, rect: [0, 0, 1, 1], ...(bare ? { master: 1 } : {}) }, last.texs, shot.t);   // the picture alone, top row first
          if (!shot.buf) shot.buf = gl.createBuffer();
          gl.bindBuffer(gl.PIXEL_PACK_BUFFER, shot.buf);
          gl.bufferData(gl.PIXEL_PACK_BUFFER, w * h * 4, gl.STREAM_READ);   // a fresh store every time: Chrome keeps its quick copy of the last one otherwise and warns
          gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, 0);   // into the buffer on the card: returns at once
          gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null);
          shot.sync = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0); gl.flush();
        }
        return shot;
      },
      precise: !!precise,                              // the smoothed picture is kept as floating-point numbers
      get drawn() { return drawn; },                   // how many frames were really drawn
      lost: () => gl.isContextLost(),
      again: () => { shown = ''; },                    // #276: the next frame is drawn even if nothing moves
    };
  }

  // ---------- one view: the elements of a page, drawn by the chain or – without WebGL 2 – by fx.js as before ----------
  // o: {box, a, b, smooth, fx, gl (elements), layers: [{el, screen, on()}], poi (#284: {paint: a canvas laid over the
  //     picture with "screen", tint: an element laid over everything with the blend mode "color"} – what the Canvas 2D
  //     drawing shows the poi's light painting and colour with), contain (the picture letterboxed in the window),
  //     fxMax, smoothMax (buffer widths), canvas (true: never WebGL – the address ?render=canvas asks for that too),
  //     software (true: a software WebGL counts too), random, onRenderer(name, why)}
  function create(o) {
    const { box, a, b, smooth, fx, gl: glcv, layers = [], poi = null, fxMax = 960, smoothMax = 1920, random = Math.random } = o;
    const engine = Fx.create(fx, fxMax, random), smoother = Fx.smoother(smooth, smoothMax);
    const painter = poi ? Fx.lightPaint(poi.paint, fxMax) : null;
    const stacked = [a, b, smooth, fx, ...layers.map(l => l.el), ...(poi ? [poi.paint, poi.tint] : [])];
    // #284: the strips of the light painting that came since a frame was last drawn (a preview draws less often), and
    // the colour the Canvas 2D drawing's tint element has
    const strips = [];
    let tintShown = '';
    const asked = new URLSearchParams(location.search).get('render');
    const canvasOnly = o.canvas || asked === 'canvas';
    let chain = null, master = null, front = a, fxK = 0, rect = [0, 0, 1, 1], drawnAt = -1e9, owed = 0;
    const small = {};                                  // #212: the canvases the Canvas 2D drawing is read from (the room light's, #367 the autopilot's)
    let rebase = null;                                 // #215: a new picture took over: how the one before lies against it (Fx.morph.rel)
    // #205: the picture now coming – since when, over how long, and the flow field it comes along
    const coming = { at: 0, ms: 0, flow: null };
    let stuff = null;                                  // #345: the picture of the dream that is the material
    const depths = new Map();                          // #344: picture element → the depth map of the picture in it
    const mixAt = now => coming.ms > 0 ? Math.max(0, Math.min(1, (now - coming.at) / coming.ms)) : 1;
    // the picture's place in the window when it is shown letterboxed ("contain"); written only when it changes
    let placedFor = '', laidFor = '', sizes = null;
    function place() {
      const iw = front.naturalWidth || 16, ih = front.naturalHeight || 9, key = `${iw} ${ih} ${innerWidth} ${innerHeight}`;
      if (key === placedFor) return;
      placedFor = key;
      const s = Math.min(innerWidth / iw, innerHeight / ih);
      for (const el of [smooth, fx, ...(poi ? [poi.paint, poi.tint] : [])]) Object.assign(el.style, { width: iw * s + 'px', height: ih * s + 'px', left: (innerWidth - iw * s) / 2 + 'px', top: (innerHeight - ih * s) / 2 + 'px' });
    }
    function turnTo(c, why) {
      chain = c; master = null; laidFor = '';
      glcv.style.display = c ? 'block' : 'none';
      for (const el of stacked) el.style.visibility = c ? 'hidden' : '';
      if (c) {                                           // what the Canvas 2D drawing left on the elements
        for (const el of [a, b, smooth, fx]) el.style.transform = '';
        smooth.style.display = 'none'; smoother.reset(); engine.reset(); fx.style.opacity = 0; fx.style.filter = '';
        box.style.filter = ''; box.style.opacity = '';
        if (poi) { painter.reset(); poi.paint.style.display = poi.tint.style.display = 'none'; tintShown = ''; }
      }
      if (o.onRenderer) o.onRenderer(c ? 'webgl2' : 'canvas', why);
    }
    const start = why => { let c = null; try { c = canvasOnly ? null : glChain(glcv, o.software, random); } catch (e) { console.warn('Dream: WebGL 2 not usable –', e); } turnTo(c, why); };
    glcv.addEventListener('webglcontextlost', e => { e.preventDefault(); if (chain) turnTo(null, 'lost'); });
    glcv.addEventListener('webglcontextrestored', () => start('restored'));
    start('start');

    function drawCanvas(f, back) {
      const { now, tau, fx: p } = f;
      Fx.morph.apply(front, now); Fx.morph.apply(back, now); Fx.morph.apply(front, now, smooth); Fx.morph.apply(front, now, fx);
      const smoothing = tau > 0.02 && !!front.naturalWidth;
      if (o.contain) place();                            // the smoothed picture and the effects lie only over the picture itself
      if (smoothing) { smooth.style.display = 'block'; smoother.rebase(rebase, front); smoother.push(front); smoother.step(f.dt, tau); }
      else if (smooth.style.display !== 'none') { smooth.style.display = 'none'; smoother.reset(); }
      if (p) {
        if (smoothing && smoother.ready) engine.render(smooth, p); else engine.render(front, p, back, mixAt(now), Fx.morph.rel(back, front, now));
        fx.style.filter = Fx.cssFilter(p);
      } else if (fx.width) { engine.reset(); fx.style.filter = ''; }
      fx.style.opacity = fxK.toFixed(3);
      if (poi) poiCanvas(f.poi, f.dt);
      box.style.filter = f.br !== 1 || f.sat !== 1 ? `brightness(${f.br.toFixed(3)}) saturate(${f.sat.toFixed(3)})` : '';
      box.style.opacity = f.master;
    }
    // #284: the poi in the Canvas 2D drawing – the light painting on its canvas, the colour on its element
    function poiCanvas(q, dt) {
      const paint = q && q.paint && q.paint.k > 0 ? q.paint : null, tint = q && q.tint && q.tint[3] > 0.005 ? q.tint : null;
      if (paint) {
        poi.paint.style.display = 'block'; poi.paint.style.opacity = Math.min(1, paint.k).toFixed(3);   // (shown first: it is measured)
        painter.step(paint.strips, paint.life, dt);
      } else if (poi.paint.style.display !== 'none') { painter.reset(); poi.paint.style.display = 'none'; }
      poi.tint.style.display = tint ? 'block' : 'none';
      if (tint) {
        const c = `rgb(${tint.slice(0, 3).map(v => Math.round(Math.min(1, Math.max(0, v)) * 255)).join(',')})`;
        if (c !== tintShown) { tintShown = c; poi.tint.style.backgroundColor = c; }   // written only when it changed
        poi.tint.style.opacity = Math.min(1, tint[3]).toFixed(3);
      }
    }
    // #205 (Pf-6 of #187): where the picture lies on the WebGL canvas. The sizes come from Fx.box (the browser tells
    // when one changes); the offsets are asked for only when a size changed – nothing makes the browser lay the page
    // out anew in the middle of a frame.
    function layout() {
      const [gw, gh] = Fx.box(glcv), [pw, ph] = Fx.box(fx), key = `${gw} ${gh} ${pw} ${ph} ${placedFor}`;
      if (key === laidFor) return sizes;
      laidFor = key;
      const cw = Math.max(1, gw), ch = Math.max(1, gh);
      rect = [fx.offsetLeft / cw, fx.offsetTop / ch, Math.max(1, pw) / cw, Math.max(1, ph) / ch];
      return (sizes = { view: [cw, ch], fxSize: Fx.fit(pw, ph, fxMax), smoothSize: Fx.fit(pw, ph, smoothMax) });
    }
    function drawGl(f) {
      if (o.contain) place();
      const motion = el => { const m = Fx.morph.at(el, f.now); return m ? [m.px, m.py, m.r * Math.PI / 180, m.s] : REST; };
      // the master fader glides for an eighth of a second, like the CSS transition of the Canvas 2D drawing
      master = master === null ? f.master : master + Math.max(-f.dt / 0.12, Math.min(f.dt / 0.12, f.master - master));
      // the canvas fills the whole box; the picture has its place on it where the (hidden) effects canvas lies
      const laid = layout();
      chain.draw({ a, b, front, mix: mixAt(f.now), flow: coming.flow, mA: motion(a), mB: motion(b),
        rebase: rebase && [rebase.px, rebase.py, rebase.r * Math.PI / 180, rebase.s],
        tau: f.tau, dt: f.dt, fx: f.fx, k: fxK, br: f.br, sat: f.sat, master, layers: layers.map(l => l.on() ? l : null), warp: f.warp || null, sharp: f.sharp || 0, poi: f.poi, light: f.light || null,
        depthA: depths.get(a) || null, depthB: depths.get(b) || null, stuff,
        dpr: devicePixelRatio || 1, rect, ...laid });
    }
    return {
      // a new picture is in the element el (a or b): it comes in over `fade` ms, from the picture in the other element.
      // flow: the field between the two ({cols, rows, data: Int8Array of dx, dy per vector, k: how much of it, 0…1})
      // – then the two morph into each other (#205); without one they cross-fade. The view counts the fade itself.
      show(el, { fade = 0, flow = null, now = performance.now() } = {}) {
        depths.delete(el);                               // #344: the map of the picture that was there before
        coming.at = now; coming.ms = Math.max(0, fade);
        coming.flow = flow && flow.k > 0 && flow.data && flow.data.length === flow.cols * flow.rows * 2 ? flow : null;
        // the Canvas 2D drawing: the upper picture (b) fades in over the lower one or away from it, the lower one is
        // simply there (and gone once it is covered) – a true cross-fade, never darker in the middle
        const up = el === b;
        b.style.transition = `opacity ${coming.ms}ms linear`; b.style.opacity = up ? 1 : 0;
        a.style.transition = up ? `opacity 0s linear ${coming.ms}ms` : 'none'; a.style.opacity = up ? 0 : 1;
      },
      // #344: the depth map of the picture now in el (an ImageBitmap of depth.py's JPEG) – may come later than the picture
      depth(el, map) { if (map) depths.set(el, map); else depths.delete(el); },
      // #345: the picture of the dream (an ImageBitmap) that lies on the motif as its material; null: none
      stuff(bmp) { if (stuff && stuff !== bmp && stuff.close) stuff.close(); stuff = bmp; },
      // one screen frame. f: {front (the picture element now shown), now (ms), dt (s), tau (smoothing, s), fx (the
      // effects' numbers as fx.js takes them, or null), k (how much of the effects shows, 0…1), sc (zoom of the whole
      // box), br, sat (brightness and saturation, 1 = unchanged), master (0…1), fps (#210: the WebGL chain draws at
      // most this often – a preview beside the real output; 0 or missing: every frame), warp (#282: the movement's
      // field, see the chain's draw – only the WebGL chain bends the picture), sharp (#282: sharpening, 0…1 – WebGL only),
      // light (#344: the depth light's numbers of depthlight.js, or null – WebGL only),
      // poi (#284: {tint: [r, g, b (0 … 1), how much] | null – the dream takes on that colour; paint: {strips (poi.js, the
      // ones new since the last frame), k (how bright), life (seconds a strip lasts)} | null – the light painting} | null)}
      draw(f) {
        if (f.front !== front) rebase = Fx.morph.rel(front, f.front, f.now);   // kept until a frame is really drawn
        front = f.front; fxK = f.fx ? Math.max(0, Math.min(1, f.k)) : 0;
        const sc = f.sc !== 1 ? `scale(${f.sc.toFixed(4)})` : '';
        if (box.style.transform !== sc) box.style.transform = sc;
        // the strips wait for the frame that is drawn; without the light painting there is nothing to keep
        const paint = f.poi && f.poi.paint;
        if (paint && paint.strips) strips.push(...paint.strips.slice(0, 64 - strips.length));
        else if (!paint) strips.length = 0;
        const got = () => (paint ? { ...f, poi: { ...f.poi, paint: { ...paint, strips: strips.splice(0) } } } : f);
        if (!chain) { drawCanvas(got(), front === a ? b : a); rebase = null; return; }
        if (f.fps > 0 && f.now - drawnAt < 1000 / f.fps - 4) { owed += f.dt; return; }   // its time counts for the next one
        const dt = f.dt + owed; owed = 0; drawnAt = f.now;
        const now = got();
        try { drawGl(dt === f.dt ? now : { ...now, dt }); } catch (e) { console.warn('Dream: WebGL 2 drawing failed –', e); turnTo(null, 'error'); }
        rebase = null;
      },
      // what the audience sees, drawn into another canvas (the movement detection looks at it). The WebGL chain hands
      // out the copy it was asked for the call before (a frame old, never waited for) and returns how many copies
      // have arrived so far.
      snapshot(ctx, w, h) {
        if (chain) { const shot = chain.snapshot(w, h); if (shot.cv) ctx.drawImage(shot.cv, 0, 0, w, h); return shot.n; }
        const src = smoother.ready ? smooth : front;
        if (src.naturalWidth || src.width) ctx.drawImage(src, 0, 0, w, h);
        if (fx.width && fxK > 0.02) { ctx.globalAlpha = fxK; ctx.drawImage(fx, 0, 0, w, h); ctx.globalAlpha = 1; }
        // #284: the poi's colour and light painting – what is projected of them is subtracted too (#93) and lights the room
        if (poi && poi.tint.style.display === 'block') {
          ctx.globalAlpha = +poi.tint.style.opacity; ctx.globalCompositeOperation = 'color'; ctx.fillStyle = poi.tint.style.backgroundColor; ctx.fillRect(0, 0, w, h);
        }
        if (poi && poi.paint.style.display === 'block' && poi.paint.width) {
          ctx.globalAlpha = +poi.paint.style.opacity; ctx.globalCompositeOperation = 'screen'; ctx.drawImage(poi.paint, 0, 0, w, h);
        }
        ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
      },
      // #212: the pixels of what the audience sees, w × h, without the master fader – for the room light. The WebGL
      // chain hands out its own copy (slot "light", a frame old, never waited for: null until the first has come);
      // the Canvas 2D drawing dims with the box's opacity, so drawing its elements small is already without it.
      // slot: whose copy – each reader its own (#367: the autopilot looks too, at another size and pace)
      pixels(w, h, slot = 'light') {
        if (chain) { const shot = chain.snapshot(w, h, slot, true, true); return shot.n && shot.px && shot.px.width === w ? shot.px.data : null; }
        let sm = small[slot];
        if (!sm) { const cv = document.createElement('canvas'); cv.width = w; cv.height = h; sm = small[slot] = cv.getContext('2d', { willReadFrequently: true }); }
        if (sm.canvas.width !== w || sm.canvas.height !== h) { sm.canvas.width = w; sm.canvas.height = h; }
        sm.clearRect(0, 0, w, h);
        this.snapshot(sm, w, h);
        return sm.getImageData(0, 0, w, h).data;
      },
      get renderer() { return chain ? 'webgl2' : 'canvas'; },
      get rect() { return rect; },                     // #276: the picture's place on the WebGL canvas, as shares
      again() { if (chain) chain.again(); },           // #276: draw the next frame even if it is a still one
      get drawn() { return chain ? chain.drawn : 0; },
      get precise() { return !!chain && chain.precise; },   // the smoothing is kept as floating-point numbers   // frames the WebGL chain really drew (it skips still ones)
    };
  }
  return { create };
})();
