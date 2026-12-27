// #372: the panel in three levels – the one table that says where every function of Dream's panel stands.
//
//   level 1: always in view on the surface      level 2: in the detail tray of its area (one click, covers nothing)
//   level 3: on the settings page (a dialog), in one of its sections
//
// A row is [where, level, what, how?]:
//   where  an area of AREAS (levels 1 and 2) or a section of SECTIONS (level 3)
//   what   a setting's key (drawn from the settings' schema) · "cmd:<name>" a command · "part:<name>" a part drawn
//          by the page itself (PARTS in panel.js)
//   how    { as, only, big, tray, todo }: as/only as the building blocks take them; big: a main slider; tray: shown
//          in the input's tray while that input is chosen (one input or a list); wide: over the settings page's whole width;
//          todo: not built yet
//
// Moving a function to another level is changing its number here; the owner's pins (a level-2 row shown on the
// surface) are kept per device and laid over the table by `placed`. Pure: tests/js/panellevels.test.mjs, and
// tests/test_panel_levels.py holds the table against settings.SETTINGS.

export const AREAS = [
  // id, title, column, colour
  ['picture', 'Picture and output', 'picture', ''],
  ['music', 'Music', 'picture', 'music'],
  ['body', 'Body', 'picture', 'body'],
  ['auto', 'Autopilot', 'picture', 'auto'],
  ['input', 'Input and motif', 'input', 'input'],
  ['dream', 'Dream', 'dream', 'dream'],
  ['fx', 'Effects', 'fx', 'fx'],
  ['light', 'Depth light', 'fx', 'fx'],
  ['material', 'Transform the motif', 'fx', 'fx'],
  ['scenes', 'Scenes and playlists', 'fx', 'fx'],
].map(([id, title, col, colour]) => ({ id, title, col, colour }));

export const SECTIONS = [
  ['compute', 'Computing'], ['output', 'Output'], ['devices', 'Devices'], ['roomlight', 'Room light'], ['claude', 'Claude'],
  ['guests', 'Guests and windows'],
].map(([id, title]) => ({ id, title }));

const INPUTS = ['dream', 'cam', 'img', 'vid'];

export const ITEMS = [
  // ---- picture and output
  ['picture', 1, 'running', { as: 'toggle' }], ['picture', 1, 'cmd:restart'], ['picture', 1, 'cmd:blackout'],
  ['picture', 1, 'cmd:rec'], ['picture', 1, 'cmd:save'], ['picture', 1, 'cmd:output'], ['picture', 1, 'master'],
  ['output', 3, 'aspect'], ['output', 3, 'size'], ['output', 3, 'syphon'],
  ['output', 3, 'part:outwlan'], ['output', 3, 'part:recreveal'],
  // ---- music
  ['music', 1, 'music'], ['music', 1, 'sens'], ['music', 1, 'cmd:tap'], ['music', 1, 'cmd:tapoff'],
  ['music', 2, 'part:musicsays'], ['music', 2, 'music_pattern'], ['music', 2, 'music_patterns'], ['music', 2, 'music_drop'], ['music', 2, 'beat_snap'],
  ['music', 2, 'part:audiofile'],
  // ---- body
  ['body', 1, 'move_mode'], ['body', 1, 'motion_sens'], ['body', 1, 'clutch', { as: 'toggle' }],
  ['body', 2, 'part:moving'], ['body', 2, 'part:movesays'], ['body', 2, 'part:movepages'], ['body', 2, 'dance_set'], ['body', 2, 'dance_profile'],
  ['body', 2, 'flow_auto'], ['body', 2, 'flow_profile'], ['body', 2, 'move_cam'],
  ['body', 2, 'part:sources'], ['body', 2, 'dance_kind'], ['body', 2, 'flow_kind'],
  ['body', 2, 'flow_device'], ['body', 2, 'flow_color', { as: 'select' }], ['body', 2, 'flow_short'], ['body', 2, 'marker_l'],
  ['body', 2, 'marker_r'], ['body', 2, 'flow_markers'], ['body', 2, 'fast'], ['body', 2, 'move_now'],
  ['body', 2, 'part:calibrate'], ['body', 2, 'flow_unproject'], ['body', 2, 'pose'], ['body', 2, 'pose_scale'],
  ['body', 2, 'touch_amt'], ['body', 2, 'dance_fb_secs'], ['body', 2, 'part:dancetable'],
  // ---- autopilot and Claude
  ['auto', 1, 'auto', { as: 'toggle' }], ['auto', 1, 'auto_level'], ['auto', 1, 'part:autostate'],
  ['auto', 1, 'part:apdo'], ['auto', 1, 'part:wish'],
  ['auto', 2, 'auto_media'], ['auto', 2, 'auto_cam'], ['auto', 2, 'auto_depth'], ['auto', 2, 'auto_plan'], ['auto', 2, 'ap_words'],
  ['claude', 3, 'claude'], ['claude', 3, 'words_local'], ['claude', 3, 'claude_month'], ['claude', 3, 'claude_day'],
  ['claude', 3, 'part:claudecheck'], ['claude', 3, 'part:claudemoney'],
  // ---- input and motif
  ['input', 1, 'mode', { as: 'seg', only: INPUTS }],
  // a picture: the automatic and its stack, the gallery, then own file, make, remove in one row
  ['input', 1, 'cam_device', { tray: 'cam' }], ['input', 1, 'part:feedend', { tray: 'cam' }],
  ['input', 1, 'auto_make', { tray: ['img', 'vid'], as: 'toggle' }], ['input', 1, 'part:autohint', { tray: 'img' }], ['input', 1, 'part:stack', { tray: 'img' }],
  ['input', 1, 'part:gallery', { tray: 'img' }], ['input', 1, 'part:makeother', { tray: 'img' }], ['input', 1, 'part:ownfile', { tray: 'img' }],
  ['input', 1, 'cmd:makeimg', { tray: 'img' }], ['input', 1, 'cmd:imgclear', { tray: 'img' }],
  ['input', 1, 'part:clip', { tray: 'vid' }],
  ['input', 1, 'cmd:vidclear', { tray: 'vid' }],
  ['input', 1, 'edges'], ['input', 1, 'edges_scale'], ['input', 1, 'depth_shape'], ['input', 1, 'depth_shape_scale'], ['input', 1, 'part:guideline'],
  ['input', 1, 'prompt', { as: 'area', live: true }], ['input', 1, 'part:voice'], ['input', 1, 'part:inspire'],
  ['input', 2, 'seed', { as: 'number' }], ['input', 2, 'cmd:reseed'], ['input', 2, 'touch_mirror'], ['input', 2, 'rewrite'],
  ['input', 2, 'clip_fade'], ['input', 2, 'clip_speed'], ['input', 2, 'clip_order'],
  ['input', 2, 'part:galleryclear'], ['input', 2, 'part:promptmix'],
  // ---- dream
  ['dream', 1, 'strength', { big: true }], ['dream', 1, 'mix', { big: true }], ['dream', 1, 'drift', { big: true }],
  ['dream', 1, 'zoom', { big: true }], ['dream', 1, 'rot', { big: true }], ['dream', 1, 'hue', { big: true }],
  ['dream', 1, 'smooth'], ['dream', 1, 'morph'], ['dream', 1, 'part:style'], ['dream', 1, 'style_amt'], ['dream', 1, 'part:lookhint'],
  ['dream', 1, 'part:now'],
  // the dream's own detail: what is set once per evening rather than played
  ['dream', 2, 'sharpen'], ['dream', 2, 'flow'], ['dream', 2, 'drift_prompt'], ['dream', 2, 'part:styleref'],
  ['dream', 2, 'style_ref_amt'],
  // ---- effects, depth light, the motif transformed, scenes
  ['fx', 1, 'part:fxgroups'], ['fx', 1, 'fx_amt'], ['fx', 1, 'fx_beat'], ['fx', 1, 'cmd:fxnew'], ['fx', 1, 'cmd:fxoff'],
  ['fx', 1, 'cmd:jolt'], ['fx', 1, 'cmd:flash'], ['fx', 2, 'part:fxsingle'],
  ['light', 1, 'depth_light'], ['light', 1, 'depth_lines'], ['light', 2, 'part:depthline'], ['light', 2, 'depth_tempo'], ['light', 2, 'depth_move'],
  ['light', 2, 'part:depthpicture'],
  ['material', 1, 'part:bodygo'], ['material', 2, 'body_amt'], ['material', 2, 'part:bodyline'], ['material', 2, 'part:bodylooks'], ['material', 2, 'body_grow'], ['material', 2, 'body_grow_auto'],
  ['scenes', 1, 'part:looks'], ['scenes', 1, 'playlist'], ['scenes', 1, 'cmd:next'],
  // the style world is one of the few things a hand changes beside the autopilot: on the surface, with the scenes
  ['scenes', 1, 'world'],
  ['scenes', 2, 'interval', { as: 'number' }], ['scenes', 2, 'shuffle'], ['scenes', 2, 'part:playlistedit'], ['scenes', 2, 'part:worldband'],
  // ---- settings page
  ['compute', 3, 'backend'], ['compute', 3, 'cloud_bridge'], ['compute', 3, 'model'], ['compute', 3, 'quality'],
  ['compute', 3, 'depth_ahead'], ['compute', 3, 'part:cloud', { wide: true }], ['compute', 3, 'part:measure', { wide: true }],
  ['devices', 3, 'part:midi'], ['devices', 3, 'part:sensors'],
  ['devices', 3, 'part:wearables'], ['devices', 3, 'part:knobs'],
  ['roomlight', 3, 'wled'], ['roomlight', 3, 'wled_host'], ['roomlight', 3, 'wled_amt'], ['roomlight', 3, 'wled_beat'],
  ['roomlight', 3, 'part:wled', { wide: true }],
  ['roomlight', 3, 'hue_lamps'], ['roomlight', 3, 'hue_bridge'], ['roomlight', 3, 'hue_lamps_amt'],
  ['roomlight', 3, 'part:hue', { wide: true }], ['roomlight', 3, 'stars'], ['roomlight', 3, 'stars_amt'],
  ['roomlight', 3, 'star_laser'], ['roomlight', 3, 'part:stars', { wide: true }],
  ['guests', 3, 'part:links', { wide: true }],
  ['guests', 3, 'part:trance'],
].map(([where, level, what, how]) => ({ where, level, what, ...(how || {}) }));

// settings the panel draws through a part of its own (the part's name), not as a plain control
export const BY_PART = { fx: 'fxgroups', inspire: 'inspire', style: 'style', style_ref: 'styleref', move_off: 'sources', body_look: 'bodylooks',
  world_to: 'worldband', world_mix: 'worldband', world_auto: 'worldband', hue_lamps_sel: 'hue', stars_sel: 'stars' };
// settings Dream keeps for itself: no control in any panel
export const INTERNAL = ['fast_prev', 'calib'];
// what the new panel leaves out on purpose, with the reason
export const DROPPED = { auto_flow: 'The input “light trails” is not part of the new panel.' };

export const idOf = item => item.what.replace(':', '-');
export const settingOf = item => (item.what.includes(':') ? null : item.what);
export const areaOf = id => AREAS.find(a => a.id === id) || null;

// the table with the owner's pins laid over it: a pinned level-2 row counts as level 1 (`pinned: true`)
export function placed(pins = []) {
  return ITEMS.map(it => (it.level === 2 && pins.includes(idOf(it)) ? { ...it, level: 1, pinned: true } : it));
}
export function rows(items, where, level) { return items.filter(it => it.where === where && it.level === level); }
// a pin flipped: only a level-2 row can be pinned
export function flip(pins, id) {
  if (!ITEMS.some(it => it.level === 2 && idOf(it) === id)) return pins;
  return pins.includes(id) ? pins.filter(p => p !== id) : [...pins, id];
}
// which of these setting keys have no place in the table (for the tests; must stay empty)
export function missing(keys) {
  const have = new Set([...ITEMS.map(settingOf).filter(Boolean), ...Object.keys(BY_PART), ...INTERNAL, ...Object.keys(DROPPED)]);
  return keys.filter(k => !have.has(k));
}
// what is not built yet, by its id
export const todo = () => ITEMS.filter(it => it.todo).map(idOf);
