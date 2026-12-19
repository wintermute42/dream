// #329: the clip deck's player (static/clipplay.js) – the lists (all, favourites, collections, a style world's), the
// search, what comes after a clip in each order, the autopilot's choice, and the player on a fake video element: every
// change crossfaded over clip_fade, the held position slider stands the video still, speed, ±2 s, back into the dream,
// a kept clip, Dream Control's commands. The deck itself (static/clipdeck.js) in a real browser: clipdeck.html.
// Run: node --test tests/js/clipplay.test.mjs   (CHROME_BIN names the browser; KEEP=1 leaves the page open)
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { test } from 'node:test';
import { findChrome, runPage } from './browser.mjs';

const require = createRequire(import.meta.url);
const P = require('../../static/clipplay.js');

const clip = (id, extra = {}) => ({ id, title: id.replace('.mp4', ''), url: '/library/file/' + id, thumb: '', secs: 8, world: '', ...extra });
const LIB = {
  clips: [clip('t-1', { temp: true, title: 'Clip from the dream 10:02', world: 'ink' }), clip('a.mp4', { world: 'ink', text: 'a raven of ink' }),
    clip('b.mp4', { world: 'smoke' }), clip('c.mp4', { world: 'ink' }), clip('d.mp4')],
  favs: ['c.mp4', 'gone.mp4'], colls: [{ id: 'k1', name: 'Forest spirits', clips: ['d.mp4', 'a.mp4'] }]
};
const ids = l => l.map(c => c.id);

test('the lists: all (the temporary first), favourites, a collection in its order, a style world', () => {
  assert.deepEqual(ids(P.members(LIB, 'all')), ['t-1', 'a.mp4', 'b.mp4', 'c.mp4', 'd.mp4']);
  assert.deepEqual(ids(P.members(LIB, 'fav')), ['c.mp4']);
  assert.deepEqual(ids(P.members(LIB, 'k1')), ['d.mp4', 'a.mp4']);
  assert.deepEqual(ids(P.members(LIB, 'world:ink')), ['a.mp4', 'c.mp4']);      // never a temporary clip
  assert.deepEqual(P.members(LIB, 'k-gone'), []);
  assert.deepEqual(P.members(null, 'all'), []);
});

test('the search: every word, in the title or the scene', () => {
  assert.deepEqual(ids(P.search(P.members(LIB, 'all'), 'RAVEN')), ['a.mp4']);
  assert.deepEqual(ids(P.search(P.members(LIB, 'all'), 'clip dream')), ['t-1']);
  assert.deepEqual(ids(P.search(P.members(LIB, 'all'), 'clip raven')), []);
  assert.equal(P.search(P.members(LIB, 'all'), '  ').length, 5);
});

test('before and after: in turn, wrapping round; by chance never the same; one clip in a loop', () => {
  const l = P.members(LIB, 'k1');
  assert.equal(P.neighbour(l, 'd.mp4', 1, 'all').id, 'a.mp4');
  assert.equal(P.neighbour(l, 'a.mp4', 1, 'all').id, 'd.mp4');
  assert.equal(P.neighbour(l, 'd.mp4', -1, 'all').id, 'a.mp4');
  assert.equal(P.neighbour(l, 'x.mp4', 1, 'all').id, 'd.mp4');
  for (const r of [0, 0.5, 0.999]) assert.notEqual(P.neighbour(P.members(LIB, 'all'), 'b.mp4', 1, 'shuffle', () => r).id, 'b.mp4');
  assert.equal(P.after(l, 'd.mp4', 'one'), null);
  assert.equal(P.after(l, 'd.mp4', 'all').id, 'a.mp4');
  assert.equal(P.after([l[0]], 'd.mp4', 'all'), null);             // alone in its list: again
  assert.equal(P.after(l, 'b.mp4', 'all'), null);                 // not in the list (any more): again
  assert.equal(P.neighbour([], 'a', 1, 'all'), null);
});

test('the autopilot takes a clip of the shown world, a favourite three times as often', () => {
  assert.equal(P.pickWorld(LIB, 'aurora'), null);
  let fav = 0;
  for (let i = 0; i < 400; i++) if (P.pickWorld(LIB, 'ink', () => i / 400).id === 'c.mp4') fav++;
  assert.equal(fav, 300);
});

test('during a crossfade of worlds the autopilot takes the clips of the world the picture is nearer to', () => {
  assert.equal(P.worldOf({ world: 'ink' }), 'ink');
  assert.equal(P.worldOf({ world: 'ink', world_to: 'smoke', world_mix: 0.3 }), 'ink');
  assert.equal(P.worldOf({ world: 'ink', world_to: 'smoke', world_mix: 0.5 }), 'smoke');
  assert.equal(P.worldOf({ world: 'ink', world_to: '', world_mix: 0.9 }), 'ink');
  assert.equal(P.worldOf({}), 'classic');
});

test('seconds as shown', () => {
  assert.equal(P.fmt(7.56), '7.5 s');
  assert.equal(P.fmt(7.5, true), '7,5 s');
  assert.equal(P.fmt(75), '1:15');
  assert.equal(P.fmt(undefined), '–');
});

function fakeVideo() {
  return { src: '', currentTime: 0, duration: NaN, paused: true, loop: true, playbackRate: 1, plays: 0,
    play() { this.paused = false; this.plays++; return Promise.resolve(); }, pause() { this.paused = true; } };
}
function player(lib = LIB) {
  const v = fakeVideo(), log = [];
  const p = P.create({ video: v, lib: () => lib, switchTo: secs => log.push(['fade', secs]), show: src => log.push(['show', src]),
    dream: secs => { log.push(['dream', secs]); v.src = ''; }, state: st => log.push(['state', st]) });
  return { p, v, log };
}

test('one clip in a loop by default', () => {
  const { p, v } = player();
  p.play(LIB.clips[4], 'k1');
  assert.equal(p.state().order, 'one'); assert.equal(v.loop, true);
});

test('the speed slider: mostly slow motion, finer towards a still picture, 1× at four fifths (snapping), up to 2×', () => {
  assert.equal(P.speedAt(0), 0);
  assert.equal(P.speedAt(0.8), 1); assert.equal(P.speedAt(0.79), 1); assert.equal(P.speedAt(0.815), 1);
  assert.equal(P.speedAt(1), 2); assert.equal(P.speedAt(0.9), 1.5);
  assert.equal(P.speedAt(0.4), 0.25);
  // slow motion gets the most of the way: 0.05–0.2× lie between 18 % and 36 %
  assert.ok(P.posOf(0.2) - P.posOf(0.05) > 0.17);
  for (const v of [0, 0.03, 0.1, 0.5, 1, 1.5, 2]) assert.ok(Math.abs(P.speedAt(P.posOf(v)) - v) < 0.005, String(v));
  assert.equal(P.speedText(0.25), '0.25×'); assert.equal(P.speedText(0.04, true), '0,04×'); assert.equal(P.speedText(1), '1×');
});

test('slower than the browser can: the video stands and is moved on picture by picture; 0 is a still picture', () => {
  let t = 0, tick = null;
  const v = fakeVideo();
  const p = P.create({ video: v, lib: () => LIB, now: () => t, every: fn => { tick = fn; return () => { tick = null; }; } });
  p.settings({ clip_speed: 0.025 });
  p.play(LIB.clips[1], 'all'); v.duration = 4;
  assert.equal(v.paused, true); assert.ok(tick); assert.equal(p.state().paused, false);
  t = 1000; tick(); assert.equal(v.currentTime, 0);                  // 0.025 s of video: not yet a new picture
  t = 2000; tick(); assert.equal(v.currentTime, 1 / 24);              // 0.05 s: the next picture
  p.toggle(); assert.equal(tick, null); assert.equal(p.state().paused, true);
  p.toggle(); assert.ok(tick);
  p.settings({ clip_speed: 0.5 }); assert.equal(tick, null); assert.equal(v.paused, false); assert.equal(v.playbackRate, 0.5);
  p.settings({ clip_speed: 0 }); assert.equal(v.paused, true); assert.equal(tick, null); assert.equal(p.state().paused, false);
  p.settings({ clip_speed: 0.03 }); v.currentTime = 3.99;
  p.seek(3.99); t += 1000; tick(); assert.equal(v.currentTime, 0);   // one clip in a loop: from the start again
  p.stop(); assert.equal(tick, null);
});

test('a clip plays in its list; every change crossfades; at its end the next follows', () => {
  const { p, v, log } = player();
  p.settings({ clip_fade: 2.5, clip_order: 'all' });
  p.play(LIB.clips[4], 'k1');
  assert.equal(v.src, '/library/file/d.mp4');
  assert.equal(v.paused, false);
  assert.equal(v.loop, false);                                    // its end brings the next
  assert.deepEqual(log.slice(1, 3), [['fade', 2.5], ['show', 'library']]);
  v.duration = 8; v.currentTime = 8; p.ended();
  assert.equal(v.src, '/library/file/a.mp4');
  assert.deepEqual(log.filter(x => x[0] === 'fade').length, 2);
  p.next(); assert.equal(v.src, '/library/file/d.mp4');
  p.prev(); assert.equal(v.src, '/library/file/a.mp4');
  const st = p.state();
  assert.equal(st.id, 'a.mp4'); assert.equal(st.from, 'k1'); assert.equal(st.paused, false);
});

test('one clip in a loop: the video loops itself, ⏮/⏭ still change it', () => {
  const { p, v } = player();
  p.settings({ clip_order: 'one' });
  p.play(LIB.clips[1], 'all');
  assert.equal(v.loop, true);
  p.next(); assert.equal(v.src, '/library/file/b.mp4');
  p.settings({ clip_order: 'all' }); assert.equal(v.loop, false);
});

test('the held position slider stands the video still; it runs on when let go – unless it was paused', () => {
  const { p, v } = player();
  p.play(LIB.clips[1], 'all'); v.duration = 8;
  p.hold(true); assert.equal(v.paused, true); assert.equal(p.state().held, true); assert.equal(p.state().paused, false);
  p.seek(3.2); assert.equal(v.currentTime, 3.2);
  p.seek(99); assert.equal(v.currentTime, 8);
  p.hold(false); assert.equal(v.paused, false);
  p.toggle(); assert.equal(v.paused, true);
  p.hold(true); p.hold(false); assert.equal(v.paused, true);     // was paused: stays paused
  p.toggle(); p.step(-2); assert.equal(v.currentTime, 6); p.step(-10); assert.equal(v.currentTime, 0);
});

test('speed for every video; a video from the phone loops without a list', () => {
  const { p, v } = player();
  p.settings({ clip_speed: 0.25 });
  p.playUrl('/media/abc.mp4', 'Video from the phone');
  assert.equal(v.playbackRate, 0.25); assert.equal(v.loop, true);
  p.settings({ clip_speed: 9 }); assert.equal(v.playbackRate, 2);
  p.settings({ clip_speed: 1 });
  p.next(); assert.equal(v.src, '/media/abc.mp4');              // no list
  p.ended(); assert.equal(v.src, '/media/abc.mp4'); assert.equal(v.currentTime, 0);
});

test('back into the dream with the crossfade; a kept clip keeps playing under its new name', () => {
  const lib = { ...LIB, clips: [...LIB.clips] };
  const { p, v, log } = player(lib);
  p.settings({ clip_fade: 4 });
  p.play(lib.clips[0], 'all');
  assert.equal(p.state().temp, true);
  lib.clips[0] = clip('Clip from the dream 2026-12-05.mp4');
  p.libraryChanged({ from: 't-1', to: 'Clip from the dream 2026-12-05.mp4' });
  assert.equal(p.state().id, 'Clip from the dream 2026-12-05.mp4'); assert.equal(p.state().temp, false);
  p.stop();
  assert.deepEqual(log.at(-2), ['dream', 4]);
  assert.equal(p.current, null); assert.equal(p.state().paused, true);
});

test('only Dream\'s own files play: a path, never another site or scheme', () => {
  assert.equal(P.sameOrigin('/library/file/a.mp4'), '/library/file/a.mp4');
  for (const u of ['//evil.example/x.mp4', 'https://evil.example/x.mp4', 'javascript:alert(1)', '/\\evil', '', null, 7])
    assert.equal(P.sameOrigin(u), null, String(u));
  const { p, v } = player();
  p.playUrl('https://elsewhere.example/v.mp4', 'x');
  assert.equal(v.src, ''); assert.equal(p.current, null);
});

test('Dream Control\'s commands', () => {
  const { p, v } = player();
  p.command({ op: 'play', id: 'c.mp4', from: 'fav' });
  assert.equal(v.src, '/library/file/c.mp4'); assert.equal(p.state().from, 'fav');
  p.command({ op: 'play', id: 'nothing.mp4' }); assert.equal(v.src, '/library/file/c.mp4');
  p.command({ op: 'toggle' }); assert.equal(v.paused, true);
  v.duration = 8; p.command({ op: 'seek', t: 5 }); assert.equal(v.currentTime, 5);
  p.command({ op: 'hold', on: true }); assert.equal(p.state().held, true);
  p.command({ op: 'hold', on: false }); p.command({ op: 'step', d: 2 }); assert.equal(v.currentTime, 7);
  p.command({ op: 'stop' }); assert.equal(p.current, null);
  p.command(null); p.command({ op: 'unknown' });
});

const chrome = findChrome();
test('the deck in a real browser: mini player, the window, search, collections, the held slider', { skip: !chrome && 'no Chrome' }, async () => {
  const r = await runPage(chrome, 'clipdeck.html', { gl: false });
  assert.equal(r.error, '');
  assert.equal(r.miniTitle, 'No clip');
  assert.equal(r.miniSub, '▶ plays from the library');
  assert.deepEqual(r.pickGroups, [['All clips', 4], ['⭐ Favourites', 1], ['Forest spirits', 1]]);
  assert.deepEqual(r.miniSent, [['play', { id: 't-1', from: 'all' }], ['play', { from: 'k1', id: 'raven.mp4' }]]);
  assert.deepEqual(r.makingNow, ['Computing the clip … 50 %', true]);
  assert.deepEqual(r.madeNow, ['The clip runs.', false]);
  assert.equal(r.pickNow, 'k1|raven.mp4');
  assert.equal(r.keepOff, true); assert.deepEqual(r.keepPost, [['/library/keep', { id: 't-1' }]]);
  assert.equal(r.open, true);
  assert.deepEqual(r.rows, ['Clip from the dream 10:02', 'Ink raven', 'Smoke dancer', 'Lantern keeper']);
  assert.deepEqual(r.temp, { keep: true, glass: true, star: false });
  assert.deepEqual(r.searched, ['Ink raven']);
  assert.deepEqual(r.fav, ['Lantern keeper']);
  assert.deepEqual(r.coll, ['Ink raven']);
  assert.deepEqual(r.sent.slice(0, 1), [['play', { id: 'raven.mp4', from: 'k1' }]]);
  assert.deepEqual(r.held, [['hold', { on: true }], ['seek', { t: 4 }], ['hold', { on: false }]]);
  assert.equal(r.playing, 'raven.mp4');
  assert.equal(r.miniNow, 'Ink raven');
  assert.deepEqual(r.selected, ['raven.mp4', 'smoke.mp4', 'lantern.mp4']);
  assert.equal(r.selBar, '3 selected'); assert.equal(r.sentWhileSelecting, 0);   // selecting plays nothing
  assert.deepEqual(r.bulk, [['/library/colls', { op: 'put', coll: 'k1', ids: ['raven.mp4', 'smoke.mp4', 'lantern.mp4'], on: true }]]);
  assert.equal(r.barAfter, true);
  assert.deepEqual(r.boxed, ['smoke.mp4']); assert.equal(r.tempBox, true);
  assert.equal(r.boxAll, 3); assert.equal(r.allHalf, true); assert.equal(r.boxNone, 0);
  assert.equal(r.menuOpen, true); assert.equal(r.menuGone, true);
  assert.equal(r.chooseRows, 3); assert.equal(r.sentWhileChoosing, 0);
  assert.deepEqual(r.chosen, [['/library/colls', { op: 'put', coll: 'k9', ids: ['raven.mp4', 'smoke.mp4'], on: true }]]);
  assert.deepEqual(r.outAndBack, [['/library/colls', { op: 'put', coll: 'k1', ids: ['raven.mp4'], on: false }],
    ['/library/colls', { op: 'put', coll: 'k1', ids: ['raven.mp4'], on: true }]]);
  assert.deepEqual(r.playList, [[], [['play', { id: 'raven.mp4', from: 'k1' }]]]);   // 🔀 stays (one clip in the list)
  assert.equal(r.collTitle, 'Forest spirits');
  assert.equal(r.all, 3);                                          // ⌘A: all shown, never the temporary one
  assert.deepEqual(r.escClears, [0, false]);                       // Esc clears the selection first
  assert.equal(r.closedByEsc, true);
  assert.equal(r.closedOutside, true);
  assert.deepEqual(r.sets, [['clip_order', 'shuffle'], ['clip_speed', 0.25], ['clip_fade', 5]]);
  assert.equal(r.speedText, '0.25×');                              // the mini player's slider follows the window's
  assert.equal(r.miniSpeedPos, '400');
  assert.equal(r.speedMark, '800');                                // 1× marked at four fifths
  assert.deepEqual(r.posts, [['/library/colls', { op: 'add', name: 'Night club' }]]);
  assert.equal(r.hoverVideo, true);
  assert.equal(r.unhoverVideo, false);
});
