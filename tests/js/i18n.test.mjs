// #359: a switch of language translates the page where it stands – never a reload (the music, the camera and the
// dream go on): the page's texts and attributes, a text the page kept from before the switch, the switch's buttons.
// Run: node --test tests/js/i18n.test.mjs   (CHROME_BIN names the browser; KEEP=1 leaves the page open to look at)
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { findChrome, runPage } from './browser.mjs';

const read = file => readFileSync(new URL('../../static/' + file, import.meta.url), 'utf8');

test('no page reloads for a language: they all use I18N.buttons', () => {
  assert.doesNotMatch(read('i18n.js'), /location\.reload/);
  for (const page of ['index.html', 'remote.html', 'console.js']) assert.match(read(page), /I18N\.buttons\(/, page);
});

const chrome = findChrome();
test('DE → EN → DE in place', { skip: !chrome && 'no Chrome or Chromium (CHROME_BIN)' }, async () => {
  const r = await runPage(chrome, 'i18n.html', { gl: false });
  assert.deepEqual({ ...r.de, heard: '' }, { lang: 'de', html: 'de', fs: 'Vollbild', title: 'Vollbild', brand: 'Menu', pressed: ['true', 'false'], later: '', stillHere: 42, heard: '' });
  assert.deepEqual(r.en, { lang: 'en', html: 'en', fs: 'Fullscreen', title: 'Fullscreen', brand: 'Menu', pressed: ['false', 'true'], later: 'Saving the clip …', stillHere: 42, heard: 'en' });
  assert.deepEqual(r.back, { lang: 'de', html: 'de', fs: 'Vollbild', title: 'Vollbild', brand: 'Menu', pressed: ['true', 'false'], later: 'Clip wird gespeichert …', stillHere: 42, heard: 'de' });
  assert.ok(r.cookie, 'the server hears the language too');
});
