// #256: how a setting's value is shown beside its control – by the schema's "fmt" and "off" (settings.py); the words
// through the page's T(). Pure: tests/js/ui.test.mjs.
const T0 = t => t;

export function shown(entry, v, T = T0) {
  if (!entry || v === undefined || v === null || v === '') return '';
  const n = +v;
  if (entry.off && n === 0) return T(entry.off);
  const f = entry.fmt || '';
  if (f === 'pct') return Math.round(n * 100) + ' %';
  if (f === 'deg') return n.toFixed(1) + '°';
  if (f === 'times') return n.toFixed(2) + '×';
  if (f === 'level') return n < 0.34 ? T('calm') : n < 0.67 ? T('medium') : T('wild');
  if (f === 's') return Math.round(n) + ' s';
  if (f === 'usd') return n.toFixed(2) + ' $';
  const d = /^n(\d)$/.exec(f);
  if (d) return n.toFixed(+d[1]);
  return entry.kind === 'float' ? String(Math.round(n * 1000) / 1000) : String(v);
}

// the label of one of a setting's values (its "names"), or the value itself
export function nameOf(entry, v, T = T0) {
  const n = entry && entry.names && entry.names.find(([value]) => String(value) === String(v));
  return n ? T(n[1]) : String(v);
}
