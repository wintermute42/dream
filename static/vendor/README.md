# Vendored browser modules (#256)

The control pages (Dream Control today, the panel from #257 on) are drawn with Preact, htm and Preact Signals. They are
kept here as plain ES modules: no npm, no build step, no CDN – Dream runs offline.

| File | Package | Version | Licence | From |
|---|---|---|---|---|
| `preact.js` | preact | 11.2.0 | MIT (`LICENSE-preact`) | `dist/preact.mjs` |
| `preact-hooks.js` | preact | 11.2.0 | MIT (`LICENSE-preact`) | `hooks/dist/hooks.mjs` |
| `htm.js` | htm | 3.1.1 | Apache-2.0 (`LICENSE-htm`) | `dist/htm.mjs` |
| `signals-core.js` | @preact/signals-core | 1.14.5 | MIT (`LICENSE-preact-signals-core`) | `dist/signals-core.mjs` |
| `signals.js` | @preact/signals | 2.11.4 | MIT (`LICENSE-preact-signals`) | `dist/signals.mjs` |

The only change to the published files: the imports between them name the file (`from"./preact.js"` instead of
`from"preact"`), so a browser and Node load them without an import map, and the `sourceMappingURL` comment is dropped
(the maps are not kept). `tests/js/ui.test.mjs` checks that every file here is listed in this table and imports only
its neighbours.

To update: `npm pack <package>@<version>` in an empty folder outside the repository, unpack, copy the files named above,
make the same change, update the table and the README's section "Licences".
