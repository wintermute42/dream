"""Dream's settings – one table (#189): every setting of the shared state with its default, its type, the range of a
number or the choices of a text, whether a guest (Dream Remote) may change it, and whether a MIDI controller or a
motion sensor can move it, and how strongly it shapes the picture (#216). A new setting is one entry here; the defaults,
the ranges, the guests' keys, the MIDI targets, what "Reset" brings home and what the pages draw on a slider are read
from this table (`DEFAULT_STATE`, `RANGES`, `GUEST_KEYS`, `TARGETS`, `RESET`, `page_schema`), never written down again.

The type of a setting is the type of its default: a switch (bool), a number (int or float, always with a range) or a
text. Nothing here loads PyTorch or reads the environment."""
import ipaddress
import math
import re
from dataclasses import dataclass

import models
import playlists


@dataclass(frozen=True)
class Setting:
    default: object
    lo: float | None = None           # a number's range (#175): a value outside is clamped
    hi: float | None = None
    choices: tuple | None = None      # a text with fixed values: anything else is refused
    guest: object = False             # #148: may a guest change it – True, False, or the set of values a guest may set
    target: bool = False              # a MIDI controller or a motion sensor can move it (midi.TARGETS)
    clean: object = None              # a text's own rule: str -> str (old names, known effects, an id)
    weight: float = 0.0               # #216: how strongly a number shapes the picture (0 = not at all … 1); "Reset"
                                      # brings every number with a weight home, the pages colour its slider by it
    needs: str | None = None          # #216: the setting it only acts with (a switch that is on, a choice not "off")
    steps: tuple | None = None        # #247: a number with fixed values: anything else becomes the nearest of them
    # #256: what a page needs to draw its control (static/ui/setting.js) – the texts are English, the pages translate
    # them (static/i18n/de.json; scripts/i18n_check.py reads them here)
    label: str = ""                   # what the control is called (never a control without one)
    help: str = ""                    # a sentence about it (the control's title)
    step: float | None = None         # a slider's step; None: whole numbers for an int, a hundredth of the range else
    names: tuple = ()                 # (value, label) for every value a page offers – a list (or a row of buttons)
    fmt: str = ""                     # how a number's value is shown: "pct" 45 %, "deg" 1.5°, "times" 1.20×, "level"
                                      # calm/medium/wild, "n<d>" with d decimals, "s" seconds, "usd" dollars; "" as is
    off: str = ""                     # what a number shows at 0 instead of the number ("off")
    listed: str = ""                  # its values come from a list Dream sends besides (playlists, cams, sets)
    own: bool = False                 # kept by a part of its own (a calibration, a list of lamps): no control of its own

    @property
    def bipolar(self) -> bool:
        """#216: a number with zero inside its range: its slider fills from the zero mark."""
        return self.number and self.lo < 0 < self.hi

    @property
    def number(self) -> bool:
        return isinstance(self.default, (int, float)) and not isinstance(self.default, bool)

    @property
    def kind(self) -> str:
        d = self.default
        return "bool" if isinstance(d, bool) else "int" if isinstance(d, int) else "float" if isinstance(d, float) else "text"

    @property
    def slider_step(self) -> float:
        """#256: the step of its slider."""
        if self.step:
            return self.step
        return 1 if self.kind == "int" else round((self.hi - self.lo) / 100, 6)


def num(default, lo, hi, *, guest=False, target=False, weight=0.0, needs=None, step=None, label="", help="", names=(),
        fmt="", off="") -> Setting:
    return Setting(default, lo=lo, hi=hi, guest=guest, target=target, weight=weight, needs=needs, step=step, label=label,
                   help=help, names=tuple(names), fmt=fmt, off=off)


def stepped(default, steps, *, label="", help="", names=()) -> Setting:
    """#247: a number that only has these values (the pages offer them as a list)."""
    return Setting(default, lo=min(steps), hi=max(steps), steps=tuple(sorted(steps)), label=label, help=help,
                   names=tuple(names) or tuple((v, f"{v} px") for v in sorted(steps)))


def flag(default: bool, *, guest=False, label="", help="", own=False) -> Setting:
    return Setting(default, guest=guest, label=label, help=help, own=own)


def text(default: str = "", *, choices=None, guest=False, clean=None, label="", help="", names=(), listed="",
         own=False) -> Setting:
    return Setting(default, choices=tuple(choices) if choices else None, guest=guest, clean=clean, label=label, help=help,
                   names=tuple(names), listed=listed, own=own)


# #247: the picture sizes (the height in pixels; 16:9 widens it). The pages offer exactly these (the stage's and Dream
# Control's list, DreamCommon.SIZES) and the stage builds its pictures from the list's value – a size that is not in it
# left the stage without a picture to send. So any other number becomes the nearest of these, here, for every way in.
SIZES = (384, 512, 768, 1024)


def _style(v: str) -> str:
    """#123: a known style model or none (#133: old German keys too)."""
    v = playlists.OLD_STYLES.get(v, v)
    return v if v in playlists.PICTURE_STYLES else ""


def _style_ref(v: str) -> str:
    """#123: a reference picture's id or none."""
    return v if re.fullmatch(r"[0-9a-f]{12}", v) else ""


def _fx(v: str) -> str:
    """Only known effects, each once."""
    return "+".join(dict.fromkeys(e for e in v.split("+") if e in playlists.FX))


# #221: the style worlds Dreamy Eyes and the dream windows can be drawn in. Each is one file `static/world-<name>.js`
# that registers itself with the style layer (static/dreamstyle.js); the first is today's look. A test compares.
WORLDS = ("classic", "deepsea", "ink", "etching", "aurora", "smoke", "fractal", "yantra", "geometry", "mushroom", "organic")

# #343, #345: the looks for the motif, each a material with a motif and its light (static/depthlight.js: BODIES)
LIGHT_WAYS = ("circle", "rings", "breathe", "scan", "water", "grid", "waves")   # #350: how the depth light moves (static/depthlight.js WAYS)
GOBOS = ("world", "stripes", "lattice", "canopy", "rays", "dots", "ripples")   # #354: the shadow patterns (static/depthlight.js GOBOS; "world": the style world's)
BODY_LOOKS = ("rings", "deepsea", "aurora", "gold", "henna", "ink", "dream", "dreamlight")


# #249: movement is one engine with one mode at a time – a mode is a preset of the mapping table (dance.py: which
# sources it listens to, which targets it moves, at which thresholds). The kinds of sources a mode can listen to:
# the Mac's camera, Dreamy Eyes (their front camera – the energy is worked out on the phone), a phone that lends its
# motion (Dream Control), and a wristband or glove over OSC. Dream windows are no source.
MOVE_MODES = ("off", "mood", "flowtrack", "dance")
MOVE_SOURCES = ("camera", "eyes", "phone", "band")


# #251, #265: the name of a movement set – a short plain name: letters, digits, spaces and . + - – ("Flowing – mine")
SET_NAME = re.compile(r"[^\W_][\w .+\-–]{0,31}")


def _set_name(v: str) -> str:
    return v if SET_NAME.fullmatch(v) else ""


def _profile(v: str) -> str:
    """#253: the id of a performer's profile (flowprofiles.py), or none."""
    return v if re.fullmatch(r"p[0-9a-f]{8}", v) else ""


def _sources(v: str) -> str:
    """Only known kinds of movement sources, each once."""
    return "+".join(dict.fromkeys(k for k in v.split("+") if k in MOVE_SOURCES))


# #212: the address of the room light's WLED device – an IPv4 address or a host name (wled-room.local), nothing else:
# no port, no scheme, never half an address (a half-typed "192.168.1" would be read as another device)
HOST_NAME = re.compile(r"(?=.{1,253}$)[a-z0-9](?:[a-z0-9-]{0,62})(?:\.[a-z0-9](?:[a-z0-9-]{0,62}))*")


def _host(v: str) -> str:
    v = v.strip().rstrip(".").lower()
    if re.fullmatch(r"[\d.]+", v):
        try:
            return str(ipaddress.IPv4Address(v))
        except ValueError:
            return ""
    return v if HOST_NAME.fullmatch(v) else ""


# #272: the Hue lamps and rooms that dream along – "l:<id>" a lamp, "g:<id>" a room or zone of the bridge (its ids are
# UUIDs), joined by "+"; anything else is dropped
HUE_ITEM = re.compile(r"[lg]:[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")


# #291: the inspirations – at most two short words (or a few words) the dream shows strongly, oldest first; a third
# pushes the oldest out. Kept as "leaves|rainbow"; a comma would cut the prompt they are woven into.
INSPIRE_MAX = 2
_INSPIRE_DROP = re.compile(r"[\x00-\x1f\x7f<>|,;()\[\]{}]")


def _inspire(v: str) -> str:
    words = []
    for w in v.split("|"):
        w = " ".join(_INSPIRE_DROP.sub(" ", w).split())[:32].strip()
        if w and w.lower() not in (x.lower() for x in words):
            words.append(w)
    return "|".join(words[-INSPIRE_MAX:])


def _hue_items(v: str) -> str:
    return "+".join(list(dict.fromkeys(k for k in v.lower().split("+") if HUE_ITEM.fullmatch(k)))[:50])


# #271: the star projectors that dream along – Tuya device ids (tuya.DEVICE_ID), joined by "+"; anything else is dropped
STAR_ID = re.compile(r"[0-9A-Za-z]{10,32}")


def _star_ids(v: str) -> str:
    return "+".join(list(dict.fromkeys(k for k in v.split("+") if STAR_ID.fullmatch(k)))[:20])


# #235: the colours an LED marker on a hand can have – never red, orange or yellow: those are fire
MARKERS = ("cyan", "magenta", "green", "blue")


MARKER_NAMES = (("cyan", "Cyan"), ("magenta", "Magenta"), ("green", "Green"), ("blue", "Blue"))
# #256: the worlds' names, as the band of worlds shows them (static/worldband.js)
WORLD_NAMES = (("classic", "Classic"), ("deepsea", "Bioluminescence"), ("ink", "Ink & watercolour"), ("etching", "Engraving"),
               ("aurora", "Aurora"), ("smoke", "Smoke & growth"), ("fractal", "Fractal"), ("yantra", "Yantra"),
               ("geometry", "Impossible geometry"), ("mushroom", "Magic mushrooms"), ("organic", "Organic"))


def world_next(name: str) -> str:
    """#224: the world after this one in the list, round and round (the MIDI button, the drift)."""
    return WORLDS[(WORLDS.index(name) + 1) % len(WORLDS)] if name in WORLDS else WORLDS[0]


# #148, owner's decision (2026-11-18) on what a guest may change: painting, touching, directness, impulses, movement
# reaction, the pose and the music automatic/drop are the performer's – not a guest's; nor are "New" (the dream starts
# anew) and the QR on the stage … and (same day) neither removing the owner's picture or video, the rest of the
# movement card, nor the playlist. Everything without guest=True needs Dream Control or this Mac; enforced in the
# server (the /ctl filter), the remote page only hides what a guest cannot use.
# The ranges are the sliders' ranges (#175): NaN or Inf is refused, so nobody can poison the saved state.
SETTINGS: dict[str, Setting] = {
    "prompt": text("psychedelic kaleidoscope of glowing fractal flowers, vivid neon colors, intricate, dreamy", guest=True,
                   label="Prompt", help="What the dream shows – English works best"),
    # the Mac's camera (cam, flow) only on Control's or the stage's word
    "inspire": text("", guest=True, clean=_inspire, own=True, label="Inspiration", help="A word the dream shows clearly: strongly for a few seconds, then woven in. At most two at once – a third replaces the oldest."),  # #291: the inspirations woven into the prompt (guests may: owner, 2026-12-01)
    "mode": text("dream", choices=("dream", "cam", "img", "vid", "flow"), guest=frozenset({"dream", "img", "vid"}),
                 label="Input", names=(("dream", "Dream only"), ("cam", "Camera"), ("img", "Picture"), ("vid", "Video"),
                                       ("flow", "Light trails (movement)"))),
    "backend": text("local", choices=("local", "cloud"), label="Computing",
                    names=(("local", "Local (Mac)"), ("cloud", "Cloud GPU"))),
    "cloud_bridge": flag(True, label="Bridge on the Mac automatically (while the cloud prepares or does not answer)"),   # #238
    "model": text("sd-turbo", choices=models.MODELS, label="Model",
                  names=(("sd-turbo", "SD-Turbo (fast)"), ("sdxl-turbo", "SDXL-Turbo (nicer)"))),
    "running": flag(True, label="Running", help="Pause stops the dream; the picture stays"),
    "strength": num(0.45, 0.0, 1.0, guest=True, target=True, weight=1.0, step=0.01, label="Transformation", fmt="n2",
                    off="off (picture direct)", help="How far each new picture moves away from the one before"),
    "mix": num(0.35, 0.0, 0.9, guest=True, target=True, weight=0.6, step=0.01, label="Dream share", fmt="pct"),
    "zoom": num(0.008, -0.04, 0.06, guest=True, target=True, weight=1.0, step=0.002, label="Zoom pull", fmt="n3"),
    "rot": num(0.2, -3.0, 3.0, guest=True, target=True, weight=1.0, step=0.1, label="Rotation", fmt="deg"),
    "hue": num(2.0, 0.0, 20.0, guest=True, target=True, weight=0.8, step=0.5, label="Colour drift", fmt="deg"),
    "sens": num(1.0, 0.0, 2.0, guest=True, target=True, weight=0.5, needs="music", step=0.05, label="Music reaction",
                fmt="times"),
    "quality": num(2, 1, 4, label="Quality", names=((1, "Fluid"), (2, "Fine"), (3, "Detailed"))),
    "size": stepped(512, SIZES, label="Resolution"),
    "seed": num(1, 0, 2**31 - 1, guest=True, label="Seed", help="The motif's number: another one, another motif"),
    "music": text("off", choices=("off", "mic", "file"), label="Music",
                  names=(("off", "Off"), ("mic", "Microphone"), ("file", "File"))),
    "rewrite": flag(True, label="Rewrite the prompt with the language model"),
    # installation: prompt playlist (#133: old names too)
    "playlist": text("", clean=playlists.new_name, label="Playlist", listed="playlists",
                     names=(("", "– off (free prompt) –"),)),
    "interval": num(45, 5, 3600, label="Next scene every", fmt="s"),
    "shuffle": flag(False, label="Random"),
    # #249: the movement mode (one at a time), the kinds of sources switched off ("eyes+band"), and whether the mood
    # also takes the Mac's camera (flowtrack and dance always need it; the mood runs without)
    "move_mode": text("off", choices=MOVE_MODES, label="Movement mode",
                      names=(("off", "Off"), ("mood", "Mood"), ("flowtrack", "Flowtrack"), ("dance", "Dream Dance"))),
    "move_off": text("", clean=_sources, own=True, label="Movement sources switched off"),
    "move_cam": flag(False, label="Mood: the Mac's camera too"),
    "motion_sens": num(1.0, 0.0, 3.0, target=True, weight=0.4, needs="move_mode", step=0.05, label="Movement – strength",
                       fmt="times", help="How strongly movement moves the dream: the energy in the room (Mood), all effects "
                                         "of the dance together (Dream Dance: the fine tuning of the three strengths of its "
                                         "sentences) – 0 = not at all"),   # how strongly movement steers
    "syphon": flag(False, label="Syphon output for Resolume"),   # publish the stage picture as Syphon source "Dream"
    # #212: the room light – a WLED device lights its chain in the colour of the dream (wled.py): on/off, the device,
    # how bright (a MIDI fader can move it; the master and its blackout act on top) and whether it pulses on the beat
    "wled": flag(False, label="Room light (WLED)"),
    "wled_host": text("", clean=_host, label="WLED device (address)"),
    "wled_amt": num(1.0, 0.0, 1.0, target=True, step=0.05, label="Room light: brightness", fmt="pct"),
    "wled_beat": flag(True, label="Room light pulses on the beat"),
    # #272: Hue lamps take the dream's colour as a mood (hue.py): on/off, the bridge's address, how bright (a MIDI fader
    # can move it; the master and its blackout act on top) and which lamps and rooms
    "hue_lamps": flag(False, label="Hue lamps"),
    "hue_bridge": text("", clean=_host, label="Hue Bridge (address)"),
    "hue_lamps_amt": num(1.0, 0.0, 1.0, target=True, step=0.05, label="Hue lamps: brightness", fmt="pct"),
    "hue_lamps_sel": text("", clean=_hue_items, own=True, label="Hue lamps and rooms"),
    # #271: star projectors (Smart Life / Tuya) take the dream's colour as their nebula's (stars.py): on/off, how bright
    # (a MIDI fader can move it; the master and its blackout act on top), which ones, and whether their laser (the
    # stars) shines – a playlist scene can switch it (laser=on|off)
    "stars": flag(False, label="Star projectors dream along"),
    "stars_amt": num(1.0, 0.0, 1.0, target=True, step=0.05, label="Projector strength", fmt="pct"),
    "stars_sel": text("", clean=_star_ids, own=True, label="Star projectors that dream along"),
    "star_laser": flag(True, label="Laser (stars) on"),
    "pose": flag(False, label="Pose shapes the figure"),        # the dancer's skeleton (flowtrack) shapes the figure
    "pose_scale": num(0.8, 0.2, 1.5, target=True, weight=0.5, needs="pose", step=0.05, label="Pose strength", fmt="n2"),
    # what the Mac's camera detects: on (light: fire, LED) | hand (pose) | marker (#235: two LED markers, one per hand)
    "flow_kind": text("hand", choices=("on", "hand", "marker"), label="Flowtrack detects",
                      names=(("on", "Light (fire, LED)"), ("hand", "Hands (pose)"), ("marker", "LED markers"))),
    # #251: Dream Dance – the clutch (the dance acts only while it is engaged; released: only what the hands and the
    # controllers set; released after every start – hub.py – and engaged only on purpose) and the movement set in use
    # (#265: its sentences are the dance's table, dance.py)
    "clutch": flag(False, label="Clutch", help="The clutch: engaged, your dance acts on top of what the sliders and the "
                                               "controllers set; released, only they do."),
    "dance_set": text("standard", clean=_set_name, label="Movement set", listed="dance_sets",
                      help="A movement set: the sentences that say what your movements do – they are changed on the page "
                           "of Dream Dance on the Mac."),
    # #266: whose measures the dance reads its base movements with – a profile's name (danceprofiles.py), "": the
    # standard measures
    "dance_profile": text("", clean=_set_name, label="Dancer's measures", listed="dance_profiles"),
    # #252: flowtrack's automatic chooses kind and exposure, holds the one person
    "flow_auto": flag(True, label="Flowtrack automatic"),
    # #253: the performer Flowtrack is fitted to (a profile's id), or none
    "flow_profile": text("", clean=_profile, label="Performer", listed="flow_profiles"),
    # … and what it detects for Dream Dance: a mode is a preset, so the dance keeps its own choice – light chosen for
    # flowtrack never becomes the dance's detection (a bright window would stand in for the hands)
    "dance_kind": text("hand", choices=("hand", "marker"), label="Dream Dance detects",
                       names=(("hand", "Hands (AI)"), ("marker", "LED markers"))),
    "flow_markers": flag(False, label="LED markers beside the hands"),   # … LED markers beside the hand AI (they lead in the dark)
    # the marker colour of the left and the right hand
    "marker_l": text("cyan", choices=MARKERS, label="Marker of the left hand", names=MARKER_NAMES),
    "marker_r": text("magenta", choices=MARKERS, label="Marker of the right hand", names=MARKER_NAMES),
    # #243: the seconds a "good"/"bad" of the dance lab keeps
    "dance_fb_secs": num(4.0, 1.0, 15.0, step=0.5, label="Feedback keeps the last", fmt="s"),
    # keeps the dream alive without new input (0 = off)
    "drift": num(0.5, 0.0, 1.0, guest=True, target=True, weight=0.6, step=0.05, label="Drift – the dream stays alive",
                 fmt="pct", off="off"),
    "drift_prompt": flag(True, guest=True, label="Vary the prompt gently"),
    "music_patterns": flag(True, label="with Automatic: change pattern (every 16–32 bars)"),   # music: changing patterns,
    "music_drop": flag(True, label="Drop → next scene"),                                          # drop → next scene
    "beat_snap": text("bar", choices=("off", "beat", "bar", "phrase"), label="Snap changes to the beat (scene, drop, new effects)",
                      names=(("off", "Off – at once"), ("beat", "Beat"), ("bar", "Bar (on the one)"),
                             ("phrase", "Phrase (4–16 bars)"))),   # #195: changes snap to the beat
    # smoothing: moving average of the shown pictures (0 = off)
    "smooth": num(0.3, 0.0, 1.0, guest=True, target=True, weight=0.5, step=0.05, label="Smoothing – against flicker",
                  fmt="pct", off="off", help="Blends each new AI picture softly into what is shown: small jumps (flicker) "
                                             "vanish, big changes come a little softer"),
    "morph": num(1.0, 0.0, 1.0, weight=0.5, step=0.05, label="Morph between pictures", fmt="pct", off="off"),   # #194
    "flow": num(1.0, 0.0, 1.0, weight=0.4, step=0.05, label="Shapes flow between pictures", fmt="pct", off="off"),   # #205
    "sharpen": num(0.0, 0.0, 1.0, weight=0.3, step=0.05, label="Sharpness when enlarging", fmt="pct", off="off",
                   help="The stage sharpens the AI picture as it enlarges it to the screen: a picture rendered small (384 px, “Fast”) comes out crisp – without halos. Only with the graphics card (WebGL 2)"),   # #282 (0 = off, the default)
    # #344: the depth light – lights around and behind what the picture shows, by its depth (0 = off: no model is loaded);
    # depth_ahead: the depth of clips and pictures is worked out as soon as they exist
    "depth_light": num(0.0, 0.0, 1.0, target=True, weight=0.6, step=0.05, label="Depth light", fmt="pct", off="off",
                       help="Soft lights wander around and behind what the dream shows, as if they were in the room: Dream estimates the depth of every picture. Nothing in the picture moves or bends"),
    "depth_lines": num(0.0, 0.0, 1.0, target=True, weight=0.6, step=0.05, label="Patterns of light along the contours", fmt="pct", off="off",
                       help="Lines of light lie on the forms of the picture, follow a body and run around it. They wander and come and go with the lights; the style world gives them their motif. On faces they step back"),
    "depth_tempo": num(1.0, 0.5, 4.0, target=True, step=0.05, label="Tempo of the light", fmt="times",
                       help="How fast the lights and the patterns move: from half as fast to four times as fast. With music the rings and the breath keep to the beat – every second beat when slow, twice a beat when fast, the rings four times a beat at the top"),
    # #350: how the depth light moves – one of LIGHT_WAYS (static/depthlight.js WAYS); MIDI buttons and the knob box
    # choose it with the actions light_<way>, light_next and light_prev (midi.ACTIONS)
    "depth_move": text("circle", choices=LIGHT_WAYS, label="Movement of the light",
                       names=(("circle", "◯ Circling"), ("rings", "◎ Concentric, on the beat"), ("breathe", "◉ Breathing"), ("scan", "≋ Through the depth"),
                              ("water", "≈ Water light"), ("grid", "⬡ Shapes of light over the motif"), ("waves", "◌ Crossing waves")),
                       help="How the light moves through the room: the two lights circle the motif; rings run from the motif outwards, one at every beat; the light swells and ebbs with the beat; sheets of light go through the depth of the room; a net of light as under water plays over everything; lines of light lie over the room and bend over the motif; rings from three places cross each other. They take the style world's colours, a drop turns them on; the patterns light up where the light passes"),
    # #354: the depth light falls through a stencil – how strongly (0 = off), and which pattern ("world": the style world's)
    "depth_gobo": num(0.0, 0.0, 1.0, target=True, weight=0.5, step=0.05, label="Shadow patterns", fmt="pct", off="off",
                      help="The depth light falls through a stencil, as before a spotlight: stripes, a window, leaves, rays, dots or water throw their shadows over the motif. The pattern lies in the room and follows a body; on the beat it wanders or turns a little, a drop changes its size. A face stays clear"),
    "depth_gobo_look": text("world", choices=GOBOS, label="Pattern of the shadows",
                            names=(("world", "As the style world"), ("stripes", "▤ Stripes"), ("lattice", "▦ Window"), ("canopy", "❦ Leaves"),
                                   ("rays", "✺ Rays"), ("dots", "⁘ Dots"), ("ripples", "≈ Water"))),
    # #343: the motif transformed – how much (a person before the camera, a picture, a clip, the dream), in which look
    # ("": as the style world has it).
    "body_amt": num(0.0, 0.0, 1.0, target=True, weight=0.6, step=0.05, label="More or less transformation of the motif", fmt="pct", off="off",
                    help="Rings, light and material lie on the forms of what the dream shows and follow them – a person before the camera, a picture, a clip, the dream itself. A face stays as it is"),
    "body_look": text("", choices=("", *BODY_LOOKS), label="Look",
                      names=(("", "As the style world"), ("rings", "Rings of light"), ("deepsea", "Deep sea"), ("aurora", "Aurora"), ("gold", "Gold lotus"),
                             ("henna", "Henna leaves"), ("ink", "Ink brush"), ("dream", "Dream, painted"), ("dreamlight", "Dream as light"))),
    # #345: how far the material has grown over the motif from its contours, and whether it grows and recedes by itself
    "body_grow": num(1.0, 0.0, 1.0, target=True, weight=0.4, step=0.05, label="How far the material has grown", fmt="pct",
                     help="The material and the patterns on the motif begin at its contours and grow over it: far left nothing yet, far right all of it"),
    "body_grow_auto": flag(False, label="Grows and recedes by itself"),
    "depth_ahead": flag(True, label="Work out the depth of clips and pictures right away"),
    # auto, or a fixed pattern (Pulse, Jolt, Jump, Flow; #133: old German names too)
    "music_pattern": text("auto", choices=("auto", *playlists.PATTERNS), guest=True,
                          clean=lambda v: playlists.OLD_PATTERNS.get(v, v), label="Pattern – how the picture reacts to the beats",
                          names=(("auto", "Automatic"), ("Pulse", "Pulse – flash and push on the beat"),
                                 ("Jolt", "Jolt – spin jolt on the beat"), ("Jump", "Jump – new motif every 2nd beat"),
                                 ("Flow", "Flow – soft, lots of colour"))),
    "aspect": text("square", choices=("square", "wide"), label="Format",
                   names=(("square", "Square"), ("wide", "16:9 (projector)"))),   # picture format: square | wide (16:9)
    # direct touch – how direct; what the hands do (paint, stir, impulses, light) are targets of the mapping (#249)
    "touch_amt": num(0.6, 0.0, 1.0, weight=0.5, needs="move_mode", step=0.05, label="Directness", fmt="pct"),
    # #282: movement bends the shown picture at once, between the AI pictures (how much; the mode's table says when:
    # its target "stage.move"); off by default: groundwork for #245
    "move_now": num(0.0, 0.0, 1.0, weight=0.5, needs="move_mode", step=0.05, label="Movement at once in the picture (0 = off)",
                    fmt="pct", off="off", help="Between two AI pictures the shown picture bends where you move, at once – the AI follows with the next picture. Flowtrack and Dream Dance, with the camera; only with the graphics card (WebGL 2)"),
    "touch_mirror": flag(False, label="Mirror the camera"),
    # master brightness (MIDI fader, blackout): 0 = black
    "master": num(1.0, 0.0, 1.0, target=True, step=0.01, label="Master brightness", fmt="pct"),
    "auto": flag(False, label="Autopilot", help="Runs Dream by itself, led by the music."),   # autopilot steers Dream by itself
    "auto_level": num(0.5, 0.0, 1.0, step=0.05, label="Liveliness", fmt="level"),
    "auto_media": flag(True, label="Work in clips & pictures that are there"),   # … camera/flowtrack only if allowed
    "auto_cam": flag(False, label="Include the camera"),
    "auto_flow": flag(False, label="Include light trails (when movement is on)"),
    "auto_depth": flag(True, label="Include the depth effects",       # #349
                       help="Depth light and patterns glide with the mood, and now and then the motif is transformed for a while."),
    # #368: the chapters are planned by a language model (Claude, else the local one), the rules as fallback
    "auto_plan": flag(True, label="A language model plans the chapters",
                      help="Claude plans the next chapters as a director would (a few cents an evening), else the local "
                           "model; without an answer the autopilot plans by its own rules."),
    "ap_words": flag(True, label="Autopilot: new words for the prompt"),
    "cam_device": text("", label="Camera at the Mac", listed="cams", names=(("", "Default camera"),)),
    "flow_device": text("", label="Movement camera", listed="cams", names=(("", "like the picture"),)),
    # camera → picture calibration (#92): JSON {h, delay}
    "calib": text("", own=True, label="Calibration"),
    "flow_unproject": flag(False, label="Use the calibration"),
    "fast": flag(False, label="Fast mode"),
    "fast_prev": text("", own=True, label="Before the fast mode"),
    "edges": flag(False, label="Outlines keep the shapes"),
    "edges_scale": num(0.8, 0.2, 1.5, weight=0.5, needs="edges", step=0.05, label="Outlines: strength", fmt="n2"),
    # #348: the input's depth leads the AI (a depth ControlNet), and how strongly
    "depth_shape": flag(False, label="Depth shapes the figure"),
    "depth_shape_scale": num(0.5, 0.2, 1.5, weight=0.5, needs="depth_shape", step=0.05, label="Depth shapes the figure: strength", fmt="n2"),
    "flow_color": text("", own=True, label="Colour of the light trails"),
    "flow_short": flag(True, label="Short light trails"),
    # #123: a style model (SDXL-Turbo) and its strength (0–2)
    "style": text("", guest=True, clean=_style, own=True, label="Style"),
    "style_amt": num(1.0, 0.0, 2.0, guest=True, step=0.05, label="Style: strength", fmt="n2"),
    # #123: a style reference picture (id) and its strength
    "style_ref": text("", clean=_style_ref, own=True, label="Style reference picture"),
    "style_ref_amt": num(0.8, 0.0, 1.0, step=0.05, label="Reference picture: strength", fmt="pct"),
    # effects by hand: "tunnel+waves", their strength, pulse on the beat
    "fx": text("", guest=True, clean=_fx, own=True, label="Effects"),
    "fx_amt": num(0.7, 0.0, 1.0, guest=True, target=True, weight=0.8, needs="fx", step=0.05, label="Effects: strength",
                  fmt="pct"),
    "fx_beat": flag(True, guest=True, label="Effects pulse on the beat"),
    # #221: the style world of Dreamy Eyes and the dream windows
    "world": text("classic", choices=WORLDS, label="Style world", names=WORLD_NAMES),
    # #224: the crossfade – the world it fades to, how far on the way (0 = all "world", 1 = all "world_to"; a MIDI knob
    # can turn it), and the drift: Dream wanders from world to world by itself, one every so many seconds (0 = off)
    "world_to": text("classic", choices=WORLDS, label="Fades to the world", names=WORLD_NAMES),
    "world_mix": num(0.0, 0.0, 1.0, target=True, step=0.01, label="Style worlds: crossfade", fmt="pct"),
    "world_auto": num(120, 0, 900, step=15, label="Wander to the next world every", fmt="s", off="off"),
    # #294: Claude – whether Dream may ask it at all, and how many US dollars it may spend this month and today (the
    # ledger counts every call, claude.py); never a guest's
    # #329: the clip deck (input "Video"): how long a change into a clip, from clip to clip and back into the dream is
    # crossfaded live (s; 0 = a cut), how fast every video plays, and what comes after a clip – the same again, the
    # next of its collection, or one by chance
    "clip_fade": num(3.0, 0.0, 6.0, step=0.5, label="Crossfade", fmt="s"),
    "clip_speed": num(1.0, 0.0, 2.0, target=True, step=0.01, label="Clip speed"),
    "clip_order": text("one", choices=("one", "all", "shuffle"), label="After a clip",
                       names=(("one", "The same again"), ("all", "The next of the list"), ("shuffle", "One by chance"))),
    # #352: the automatic – new pictures (input "Picture") and clips (input "Video") made by themselves from the prompt,
    # as fast as the live dream allows (render.gentle, static/automake.js); with the zoom pull the camera travels from
    # picture to picture through the gallery, new ones first
    "auto_make": flag(False, label="✨ Automatic: new pictures and clips by themselves",
                      help="Dream makes new pictures (input “Picture”) or clips (input “Video”) from the prompt by itself – as fast as it can without slowing the dream noticeably. With the zoom pull the camera travels from picture to picture through the gallery, new ones first: the zoom pull sets how fast. Only the last few clips made this way stay"),
    "claude": flag(True, label="Dream may ask Claude"),
    "claude_month": num(20.0, 0.0, 100.0, step=1, label="Claude: at most per month", fmt="usd"),
    "claude_day": num(5.0, 0.0, 50.0, step=0.5, label="Claude: at most per day", fmt="usd"),
    # #207: the language model (words.py) – on: spoken and typed words, keywords and prompts never go to Claude, only to
    # the local model through Ollama; never a guest's
    "words_local": flag(False, label="Words only on this Mac"),
}

# ---------- what the rest of Dream reads: views of the table ----------
DEFAULT_STATE = {k: s.default for k, s in SETTINGS.items()}
RANGES = {k: (s.lo, s.hi) for k, s in SETTINGS.items() if s.number}
CHOICES = {k: s.choices for k, s in SETTINGS.items() if s.choices}
GUEST_KEYS = {k for k, s in SETTINGS.items() if s.guest}
GUEST_MODES = SETTINGS["mode"].guest
TARGETS = {k: (s.lo, s.hi) for k, s in SETTINGS.items() if s.target}   # what a controller can move: key → (min, max)
# #216: where "Reset" brings the dream: every number that shapes the picture glides to its default (the ones with a
# weight); the effects, the autopilot, the music pattern (back to "auto") and the style (model, reference picture and
# both strengths: no style) are set in one step – a glide of a style strength would make the AI rebuild its model about
# once a second. #240: the master brightness comes back to full in one step too – a dimmed or blacked-out stage is lit
# again at once. Everything else stays – prompt, model, quality, size, format, cameras, playlist, output, cloud, and every
# other switch.
RESET_AT_ONCE = ("fx", "auto", "music_pattern", "style", "style_amt", "style_ref", "style_ref_amt", "master")
RESET = {k: s.default for k, s in SETTINGS.items() if s.weight or k in RESET_AT_ONCE}
assert not any(SETTINGS[k].weight for k in RESET_AT_ONCE)
assert all(s.number and 0 < s.weight <= 1 for s in SETTINGS.values() if s.weight)
assert all(s.needs in SETTINGS for s in SETTINGS.values() if s.needs)


def page_schema() -> dict:
    """What a page needs to draw the control of every setting (#256; static/ui/setting.js), sent over /ctl as "schema".
    For every setting: its kind ("bool", "int", "float", "text"), its default "d", its label and help (English – the
    pages translate them), and as the setting has them: a number's range "lo"/"hi" and its slider's "step" (#216: "zero"
    for a zero inside the range, the weight "w", the setting it "needs" to act; #247: "steps" for fixed values), the
    values a page offers as "names" ([value, label] – a list or a row of buttons), "choices" (all values allowed),
    "fmt"/"off" for how a number's value is shown, "listed" for values that come from a list Dream sends besides, "own"
    for a setting a part of its own keeps (no control of its own), and "guest": true, or the values a guest may set.
    Never a value of the state, never a secret: only what the table says about the setting."""
    out = {}
    for k, s in SETTINGS.items():
        e = {"kind": s.kind, "d": s.default, "label": s.label}
        if s.number:
            e.update(lo=s.lo, hi=s.hi, step=s.slider_step)
        for name, v in (("zero", s.bipolar), ("w", s.weight), ("needs", s.needs), ("help", s.help), ("fmt", s.fmt),
                        ("off", s.off), ("listed", s.listed), ("own", s.own)):
            if v:
                e[name] = v
        if s.steps:
            e["steps"] = list(s.steps)
        if s.choices:
            e["choices"] = list(s.choices)
        if s.names:
            e["names"] = [list(n) for n in s.names]
        if s.guest:
            e["guest"] = True if s.guest is True else sorted(s.guest)
        out[k] = e
    return out


def page_homes() -> dict:
    """#291: the default of every setting that is no number (the numbers' are in page_schema) – the new panel shows a
    fine setting away from it on its folded line."""
    return {k: s.default for k, s in SETTINGS.items() if not s.number}


def guest_changes(changes: dict) -> dict:
    """#148: the part of a guest's changes a guest may make."""
    return {k: v for k, v in changes.items()
            if k in GUEST_KEYS and (SETTINGS[k].guest is True or (isinstance(v, str) and v in SETTINGS[k].guest))}


def coerce_number(k, v):
    """#175: a number of the default's type, finite and inside its range – or ValueError."""
    s = SETTINGS[k]
    if isinstance(v, bool) or not isinstance(v, (int, float, str)):
        raise ValueError(k)
    f = float(str(v)[:40]) if isinstance(v, str) else float(v)
    if not math.isfinite(f):
        raise ValueError(k)
    f = min(max(f, s.lo), s.hi)
    if s.steps:                                    # #247: the nearest of its values (halfway: the smaller one)
        return min(s.steps, key=lambda step: (abs(step - f), step))
    return int(round(f)) if isinstance(s.default, int) else f


def coerce(k, v):
    """Accepts a value only in the type (and, for choices, the values) of the default."""
    s = SETTINGS[k]
    if isinstance(s.default, bool):
        return bool(v)
    if s.number:
        return coerce_number(k, v)
    v = str(v)[:2000]
    if s.clean:
        v = s.clean(v)
    if s.choices and v not in s.choices:
        raise ValueError(k)
    return v


def moved(saved: dict) -> dict:
    """#249: the saved state of a version with the cards "Movement", "Dance" and "Direct interaction" in today's
    terms: the movement switch ("flowtrack": off | on | hand | marker) becomes the mode – light is flowtrack, hands
    and markers are the dance unless "Dance steers the effects" was off – and what it detected the camera's kind. The
    switches of the old cards become rows of the mapping tables (dance.adopt). A state that has a mode is left alone."""
    if "move_mode" in saved or saved.get("flowtrack") not in ("on", "hand", "marker"):
        return saved
    kind = saved["flowtrack"]
    mode = "flowtrack" if kind == "on" or saved.get("dance") is False else "dance"
    return {**saved, "flow_kind": kind, "move_mode": mode, **({"dance_kind": kind} if mode == "dance" else {})}


def loaded(saved) -> dict:
    """The saved state on top of the defaults (#175: a broken number heals to its default; unknown keys are dropped;
    #249: settings of earlier versions are carried over first)."""
    state = dict(DEFAULT_STATE)
    saved = moved(saved) if isinstance(saved, dict) else saved
    for k, v in saved.items() if isinstance(saved, dict) else ():
        if k in SETTINGS:
            try:
                state[k] = coerce_number(k, v) if SETTINGS[k].number else v
            except (ValueError, TypeError, OverflowError):
                pass
    return state
