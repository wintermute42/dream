// The large view of a picture or clip under the mouse (static/hoverview.js): how large it is and where it goes.
// Run: node --test tests/js/hoverview.test.mjs
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { test } from 'node:test';

const H = createRequire(import.meta.url)('../../static/hoverview.js');

test('as large as fits, in the picture\'s own shape', () => {
  assert.deepEqual(H.size(768, 432, 1600, 1000), { w: 520, h: 293 }, 'at most 520 wide');
  assert.deepEqual(H.size(768, 432, 800, 1000), { w: 400, h: 225 }, 'at most half the window');
  const tall = H.size(432, 768, 1600, 600); assert.equal(tall.h, 360, 'at most 60 % of the height'); assert.ok(Math.abs(tall.w / tall.h - 432 / 768) < 0.01);
  assert.deepEqual(H.size(0, 0, 1600, 1000), { w: 0, h: 0 });
});

test('above the small one, below when there is no room, never over the edge', () => {
  const rect = (left, top) => ({ left, top, width: 90, height: 90, bottom: top + 90 });
  assert.deepEqual(H.place(rect(600, 500), 1400, 900, 520, 293), { x: 385, y: 197 }, 'centred above');
  assert.equal(H.place(rect(600, 100), 1400, 900, 520, 293).y, 200, 'no room above: below');
  assert.equal(H.place(rect(10, 500), 1400, 900, 520, 293).x, 8, 'at the left edge');
  assert.equal(H.place(rect(1300, 500), 1400, 900, 520, 293).x, 1400 - 520 - 8, 'at the right edge');
  const tight = H.place(rect(600, 100), 1400, 400, 520, 293); assert.ok(tight.y >= 8 && tight.y + 293 <= 400 - 8 + 1, 'a low window: still inside');
});

test('only Dream\'s own files are shown', () => {
  assert.ok(H.own('/media/g-1.jpg') && H.own('/library/file/a.mp4'));
  for (const bad of ['https://example.org/a.jpg', '//example.org/a.jpg', 'javascript:alert(1)', '', null, '/\\example.org']) assert.ok(!H.own(bad), String(bad));
});

test('the one of picture and clip that is not in use takes no room (else an empty picture covers the clip)', async () => {
  const { readFileSync } = await import('node:fs');
  const css = readFileSync(new URL('../../static/index.html', import.meta.url), 'utf8');
  const shown = css.indexOf('.hoverview img, .hoverview video { display: block;'), gone = css.indexOf('.hoverview [hidden] { display: none; }');
  assert.ok(shown > 0 && gone > shown, 'the rule for [hidden] comes after the one that shows both');
});
