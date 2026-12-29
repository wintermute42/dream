// Every inline script of every page must parse: a syntax error (a name declared twice in one scope, #380) stops the
// whole page, and no other test loads the stage's own script.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import vm from 'node:vm';

const dir = new URL('../../static/', import.meta.url);
const pages = readdirSync(dir).filter(f => f.endsWith('.html'));

for (const page of pages) {
  test(`the inline scripts of ${page} parse`, () => {
    const html = readFileSync(new URL(page, dir), 'utf8');
    for (const m of html.matchAll(/<script(\s[^>]*)?>([\s\S]*?)<\/script\s*>/gi)) {
      const attrs = m[1] || '', code = m[2];
      if (/\bsrc=/i.test(attrs) || !code.trim() || /type="(?!text\/javascript)[^"]*"/i.test(attrs)) continue;   // a file, JSON, a module
      const line = html.slice(0, m.index).split('\n').length;
      assert.doesNotThrow(() => new vm.Script(code, { filename: `${page}:${line}` }), `${page}, script from line ${line}`);
    }
  });
}
