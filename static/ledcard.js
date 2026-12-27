/* Dream – what the panels say about the room light over WLED (#212): one line for the state Dream reports ({"wled": …},
   wled.py). say(status, on – its switch –, host) is pure. A global `DreamLed`. */
(function (root) {
  'use strict';
  const T = (text, vars) => (root.I18N ? root.I18N.t(text, vars) : text);
  function say(s, on, h) {
    return !on ? '' : s.st === 'nohost' ? T('Enter the address of the WLED device, or let Dream find it.')
      : s.st === 'looking' ? T('Looking for {h} …', { h })
      : s.st === 'unknown' ? T('{h} is not found in the network – check the address (README: room light).', { h })
      : s.st === 'public' ? T('{h} is not in the home network – Dream sends light only there.', { h })
      : s.st === 'wait' ? T('Waiting for the picture of the stage …')
      : s.st === 'live' ? (s.leds ? T('Live: {name} · {n} LEDs', { name: s.name || h, n: s.leds })
        : s.noinfo ? T('Sending to {h} – the device does not answer (address right? WLED on?)', { h }) : T('Sending to {h} …', { h }))
      : '';
  }
  root.DreamLed = { say };
})(window);
