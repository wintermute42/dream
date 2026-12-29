// Every inline script of every page must parse: a syntax error (a name declared twice in one scope, #380) stops the
// whole page, and no other test loads the stage's own script.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import vm from 'node:vm';

const dir = new URL('../../static/', import.meta.url);
const pages = readdirSync(dir).filter(f => f.endsWith('.html'));
// the script elements of a page, found by plain search (any case; the end tag is whatever follows "</script" up to ">")
function scripts(html) {
  const low = html.toLowerCase(), out = [];
  for (let i = low.indexOf('<script'); i >= 0; i = low.indexOf('<script', i + 1)) {
    const open = low.indexOf('>', i), close = low.indexOf('</script', open);
    if (open < 0 || close < 0) break;
    out.push({ attrs: html.slice(i + 7, open), code: html.slice(open + 1, close), at: i });
    i = close;
  }
  return out;
}

for (const page of pages) {
  test(`the inline scripts of ${page} parse`, () => {
    const html = readFileSync(new URL(page, dir), 'utf8');
    for (const { attrs, code, at } of scripts(html)) {
      if (/\bsrc=/i.test(attrs) || !code.trim() || /type="(?!text\/javascript)[^"]*"/i.test(attrs)) continue;   // a file, JSON, a module
      const line = html.slice(0, at).split('\n').length;
      assert.doesNotThrow(() => new vm.Script(code, { filename: `${page}:${line}` }), `${page}, script from line ${line}`);
    }
  });
}
