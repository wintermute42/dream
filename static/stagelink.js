/* Dream – the line between the stage and the new panel in the same browser (#372): what the stage shows live (the status
   line, the symbols of the status row, the music's line, the sources of movement, the depth picture …) and what only the
   stage's window can do (play a music file from this computer, calibrate, open a movement page, save the picture).

   Both are pages of this Mac in one browser, so it is a BroadcastChannel: nothing of it goes over the network or through
   Dream's server – a camera picture of the diagnostics never leaves the browser, and a file is handed over as it is.
   (Everything a second device may see or do goes over /ctl as before.)

     DreamStageLink.stage({ read: { name: () => value }, pictures: { name: () => canvas or null }, acts: { name: arg => … },
                            leads: () => bool })      the stage: `leads` – of several stage windows only one answers
     const link = DreamStageLink.panel({ said(name, value), picture(name, blob), here(bool) });
     link.want(['status', …])   what the panel shows right now – only that is worked out and sent, as long as it is asked for
     link.act('save')           something for the stage to do

   Names are looked up in Maps: a word that came over the line never reaches an object's own properties. Runs in Node
   too (tests/js/stagelink.test.mjs). A global `DreamStageLink`. */
(function (root) {
  'use strict';
  const NAME = 'dream-stage-link';
  const ASK = 1000, KEEP = 3500, EVERY = 200, PICTURES = 2;    // ms; the panel asks again, the stage forgets, sends; pictures: every second time
  const open = () => new BroadcastChannel(NAME);

  function stage({ read = {}, pictures = {}, acts = {}, leads = () => true, channel = open(), now = () => performance.now(), every = EVERY }) {
    const values = new Map(Object.entries(read)), pics = new Map(Object.entries(pictures)), does = new Map(Object.entries(acts));
    const wanted = new Map(), told = new Map(), busy = new Set();
    let turn = 0;
    channel.onmessage = ev => {
      const m = ev.data;
      if (!m || typeof m !== 'object' || !leads()) return;
      if (Array.isArray(m.want)) {
        for (const n of m.want) if (values.has(n) || pics.has(n)) { if (m.fresh || !wanted.has(n)) told.delete(n); wanted.set(n, now() + KEEP); }
        channel.postMessage({ here: true });
      }
      if (typeof m.act === 'string' && does.has(m.act)) does.get(m.act)(m.arg);
    };
    function step() {
      if (!leads()) return;
      const out = {}; let any = false; turn++;
      for (const [n, until] of wanted) {
        if (now() > until) { wanted.delete(n); told.delete(n); continue; }
        if (values.has(n)) {
          let v = null; try { v = values.get(n)(); } catch (e) { /* a part of the stage that is not there yet */ }
          const s = JSON.stringify(v === undefined ? null : v);
          if (told.get(n) !== s) { told.set(n, s); out[n] = JSON.parse(s); any = true; }
        } else if (turn % PICTURES === 0 && !busy.has(n)) {
          const cv = pics.get(n)();
          if (!cv || !cv.width || !cv.height) continue;
          busy.add(n);
          cv.toBlob(b => { busy.delete(n); if (b) channel.postMessage({ picture: n, blob: b }); }, 'image/jpeg', 0.8);
        }
      }
      if (any) channel.postMessage({ say: out });
    }
    const timer = setInterval(step, every);
    return { step, wants: n => wanted.has(n), close() { clearInterval(timer); channel.close(); } };
  }

  function panel({ said = () => {}, picture = () => {}, here = () => {}, channel = open(), now = () => performance.now(), ask = ASK }) {
    let names = [], heard = -1e9, was = null;
    const see = () => { const is = now() - heard < KEEP; if (is !== was) { was = is; here(is); } return is; };
    channel.onmessage = ev => {
      const m = ev.data;
      if (!m || typeof m !== 'object' || !(m.here || m.say || m.picture)) return;
      const back = !(now() - heard < KEEP);
      heard = now(); see();
      if (back) channel.postMessage({ want: names, fresh: true });
      if (m.say && typeof m.say === 'object') for (const [n, v] of Object.entries(m.say)) said(n, v);
      if (typeof m.picture === 'string' && m.blob) picture(m.picture, m.blob);
    };
    const tell = fresh => channel.postMessage({ want: names, fresh });
    const timer = setInterval(() => { tell(false); see(); }, ask);
    return {
      want(list) { const next = [...new Set(list)]; if (next.join() === names.join()) return; names = next; tell(false); },
      act(name, arg) { channel.postMessage({ act: name, arg }); },
      get here() { return see(); },
      start() { tell(true); },
      close() { clearInterval(timer); channel.close(); },
    };
  }

  const api = { stage, panel, NAME, KEEP };
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.DreamStageLink = api;
})(typeof window !== 'undefined' ? window : globalThis);
