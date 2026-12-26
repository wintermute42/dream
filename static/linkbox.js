/* Dream – the QR codes this Mac shows for other devices (#145, #148, #156, #201, #206): the output over the Wi-Fi, Dream
   Control, Dreamy Eyes and the dream windows. One place for the old and the new panel; each opens in the lightbox of
   qrbox.js, which loads a code when it opens and throws it away when it closes – so is the key in it.

     DreamLinks.output(button, say) · .control(button) · .eyes(button) · .windows(button)      button: what opened it */
(function (root) {
  'use strict';
  const T = (t, v) => root.T(t, v), QrBox = root.QrBox;
  // output on a second device in the WLAN: address with the key as link and QR code (only with dream.sh --lan)
  const output = (trigger, say = () => {}) => QrBox.open({ id: 'output', trigger, title: T('📶 Output over Wi-Fi'),
    alt: T('QR code with the address of the output in the Wi-Fi'), fill(box, info) {
      box.code('output');
      const c = document.createElement('code'); c.textContent = info.output;
      box.say(T('Open it on the device at the projector in the same Wi-Fi (scan the QR code or type the link), then tap it or press F for fullscreen:'), document.createElement('br'), c);
      const copy = box.button(T('⧉ Copy link'), async () => {
        let said;
        try { await navigator.clipboard.writeText(info.output); said = T('Link to the output copied.'); }
        catch (e) { said = T('Copying did not work – select the link and copy it.'); }
        say(said); copy.textContent = said;
        setTimeout(() => { copy.textContent = T('⧉ Copy link'); }, 2500);
      });
    } });
  // #148: Dream Control – the owner's full remote; the stage's QR code is for the guests (Dream Remote)
  const control = trigger => QrBox.open({ id: 'control', trigger, title: T('🎛 Dream Control'), fill(box, info) {
    // #145: over https Dream Control can be installed as an app; each device trusts Dream's certificate once.
    // #164: one code after the other – first the certificate, then Dream Control (remembered once done)
    const step = n => {
      box.reset();
      if (n === 1) {
        box.code('ca', T("QR code with Dream's certificate"));
        box.html(T('<b>1 · Once per device:</b> scan to download the certificate, then install it in the settings (search “CA certificate”; steps in the README).'));
        return box.button(T('Certificate is installed → next'), () => { try { localStorage.setItem('dream-ca-done', '1'); } catch (e) { /* no storage */ } step(2).focus(); });
      }
      box.code('control', T('QR code with the address of Dream Control'));
      box.html(T('<b>2 · Dream Control:</b> scan with your own device; in Chrome menu → “Install app”. Not for the audience.'));
      return box.button(T('← Certificate'), () => step(1).focus());
    };
    if (info.https) {
      let done = false; try { done = localStorage.getItem('dream-ca-done') === '1'; } catch (e) { /* no storage */ }
      step(done ? 2 : 1);
    } else {
      box.code('control', T('QR code with the address of Dream Control'));
      box.say(T('Scan it with your own phone or tablet: all settings, cloud and model included. Do not show this code to the audience – the QR code on the stage is for guests.')
        + (info.https_error ? ' ' + T('https is off: {e}', { e: info.https_error }) : ''));
    }
  } });
  // #156: the Dreamy Eyes phone's code on the Mac as well (it may only lend its front camera)
  const eyes = trigger => QrBox.open({ id: 'eyes', trigger, title: T('👀 Dreamy Eyes'), alt: T('QR code with the address of Dreamy Eyes'), fill(box, info) {
    box.code('eyes');
    box.say(info.https ? T('Scan it with the eyes phone (once: install Dream’s certificate there, see README), tap “Open the eyes”, fix the screen (Android: pin the app).')
      : T('Without https the eyes phone cannot lend its camera – start Dream with --lan (https comes with it).'));
  } });
  // #201: dream windows – one code for any number of old phones and tablets; one organism drifts through all of them
  const windows = trigger => QrBox.open({ id: 'window', trigger, title: T('🪟 Dream windows'), alt: T('QR code with the address of the dream windows'), fill(box) {
    box.code('window');
    box.say(T('Scan it with any number of old phones or tablets (no certificate needed) and tap the screen for fullscreen. One dream organism drifts through all of them; they only look and cannot change anything.'));
  } });
  root.DreamLinks = { output, control, eyes, windows };
})(window);
