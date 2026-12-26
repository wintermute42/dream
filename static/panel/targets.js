// #372: what a MIDI controller, the knob box and a motion sensor can move – the names of settings.TARGETS and midi.ACTIONS
// as a person reads them, in the order of the lists. tests/test_panel_gaps.py holds them against the server's tables and the
// old panel's lists.
const T = (t, v) => (globalThis.I18N ? globalThis.I18N.t(t, v) : t);
export const MIDI = [
  ['strength', T('Transformation')], ['mix', T('Dream share')], ['zoom', T('Zoom pull')], ['rot', T('Rotation')],
  ['hue', T('Colour drift')], ['drift', T('Drift')], ['sens', T('Music reaction')],
  ['motion_sens', T('Movement: strength')], ['pose_scale', T('Pose strength')], ['master', T('Master brightness')],
  ['wled_amt', T('Room light: strength')], ['hue_lamps_amt', T('Hue lamps: strength')],
  ['stars_amt', T('Star projectors: strength')], ['fx_amt', T('Effect strength')],
  ['world_mix', T('Style worlds: crossfade')], ['depth_light', T('Depth light')],
  ['depth_lines', T('Patterns of light along the contours')], ['depth_tempo', T('Tempo of the light')],
  ['body_amt', T('More or less transformation of the motif')], ['body_grow', T('How far the material has grown')],
  ['clip_speed', T('Clip speed')], ['pause', T('Button: pause/start')], ['next', T('Button: next scene')],
  ['restart', T('Button: new')], ['reseed', T('Button: new seed')], ['blackout', T('Button: blackout on/off')],
  ['tap', T('Button: tap tempo')], ['pattern', T('Button: next pattern')], ['world', T('Button: next style world')],
  ['fx_new', T('Button: roll effects anew')], ['fx_off', T('Button: effects off')],
  ['fx_kaleido', T('Button: kaleidoscope')], ['fx_mandala', T('Button: mandala')], ['fx_mirror', T('Button: mirror')],
  ['fx_tunnel', T('Button: tunnel')], ['fx_waves', T('Button: waves')], ['fx_feedback', T('Button: feedback')],
  ['fx_trails', T('Button: afterglow')], ['fx_pixel', T('Button: pixel')], ['fx_raster', T('Button: grid')],
  ['fx_rgb', T('Button: RGB shift')], ['fx_glitch', T('Button: glitch')], ['fx_hue', T('Button: colour rotation')],
  ['dance_good', T('Button: dance lab – good')], ['dance_bad', T('Button: dance lab – bad')],
  ['clutch', T('Button: clutch in/out')], ['dance_set', T('Button: next movement set')],
  ['light_next', T('Button: next movement of the light')], ['light_prev', T('Button: movement of the light before')],
  ['light_circle', T('Button: light – circling')], ['light_rings', T('Button: light – concentric')],
  ['light_breathe', T('Button: light – breathing')], ['light_scan', T('Button: light – through the depth')],
  ['light_water', T('Button: light – water light')], ['light_grid', T('Button: light – shapes')],
  ['light_waves', T('Button: light – crossing waves')], ['rec', T('Button: record the output on/off')],
  ['mode_next', T('Button: next input')], ['mode_dream', T('Button: input – dream only')],
  ['mode_cam', T('Button: input – camera')], ['mode_img', T('Button: input – picture')],
  ['mode_vid', T('Button: input – video')], ['mode_flow', T('Button: input – light trails')],
];
export const SENSOR = [
  ['strength', T('Transformation')], ['mix', T('Dream share')], ['zoom', T('Zoom pull')], ['rot', T('Rotation')],
  ['hue', T('Colour drift')], ['drift', T('Drift')], ['sens', T('Music reaction')],
  ['motion_sens', T('Movement: strength')], ['pose_scale', T('Pose strength')], ['master', T('Master brightness')],
  ['depth_light', T('Depth light')], ['depth_lines', T('Patterns of light along the contours')],
  ['depth_tempo', T('Tempo of the light')], ['body_amt', T('More or less transformation of the motif')],
  ['body_grow', T('How far the material has grown')],
];
export const IMPULSE = [
  ['', T('nothing')], ['flash', T('Flash')], ['jolt', T('Spin jolt')], ['reseed', T('new motif (seed)')],
  ['next', T('next scene')], ['blackout', T('Blackout on/off')],
];
