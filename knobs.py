"""The knob box (#336): an M5Stack Unit 8Encoder (8 endless knobs with a push button each, a toggle switch, 9 RGB LEDs)
on the Grove port of the USB receiver (receiver.py, firmware/atoms3-receiver, the lines in
firmware/lib/DreamRadio/src/DreamKnobs.h). It is a controller like a MIDI one, read the same way:

- Its controls have keys in the MIDI mapping (`midi.json`, `inputs.midi_map`): "box:k1" … "box:k8" (the knobs) and
  "box:sw" (the switch). They are learned like a MIDI control ("Learn" in the panel's card Control, then turn the knob or
  flip the switch) and forgotten with its ✕. A knob takes a target (`midi.TARGETS`), the switch a target (on = its
  highest value, off = its lowest) or a button's action (`midi.ACTIONS`, fired at every flip).
- Without a mapping of its own a knob moves one of the eight main sliders (DEFAULTS, the main sliders of the new panel);
  the switch does nothing. Forgetting a knob with a default stores {"off": true}: then it is unassigned for good.
- A knob turns its target by detents (the firmware makes every detent one step): 1/50 of the range each when turned
  slowly, up to five times that when turned fast (`Accel`). Pressing a knob brings its target home (the setting's
  default). Values go through the MIDI glide (`midi.Throttle`), so a knob never jumps the picture.
- Two layers: with the switch on a knob can do something else. Its key is then "box:k1+" … "box:k8+"; a knob without a
  mapping of its own there does what it does with the switch off. Learned like the others – flip the switch on first,
  then "Learn" and turn the knob. The ninth LED glows white while a second layer is in use and the switch has no
  colour of its own.
- #350: a knob may also step through a choice (`midi.STEPS`: "light_next", how the depth light moves): a turn to the
  right the next one, to the left the one before – one step at a time, however fast it is turned (STEP_S) –, a press
  the first one. Its LED shows which one is on as brightness.
- Each knob's LED shows its target's value as brightness, in a colour of its own per target (COLOURS); unassigned:
  dark. The ninth LED, beside the switch, shows the switch's colour while it is on. Nothing blinks.

Pure apart from the Throttle it is handed: tests/test_knobs.py."""
import time

import midi
import settings

KNOBS = 8
LEDS = 9
PREFIX = "box:"
SWITCH = PREFIX + "sw"
ALT = "+"                        # the end of a knob's key on the second layer (the switch on)
# the eight main sliders of the new panel (docs/new-panel-map.md), in the order of the knobs
DEFAULTS = {f"{PREFIX}k{n + 1}": t for n, t in
            enumerate(("strength", "mix", "rot", "zoom", "hue", "drift", "fx_amt", "master"))}
STEP = 1 / 50                    # of the range, per detent turned slowly
FAST = 5.0                       # turned fast: at most this many times as far
SLOW_RATE = 8.0                  # detents a second up to which a knob moves by STEP exactly
STEP_S = 0.3                     # s: a knob that steps through a choice (#350) takes at most one step this often
AIM_FOR = 0.6                    # s: a turn goes on from where the last one sent its target, not from the gliding value
BRIGHT = 48                      # of 255: an LED at its brightest – readable on a dark stage, never glaring
DIM = 0.08                       # an assigned knob at its lowest value still glows this much (it is assigned)
# a colour per target (R, G, B at full brightness); a target not named here gets one of PALETTE
COLOURS = {
    "strength": (255, 40, 200), "mix": (150, 60, 255), "rot": (0, 220, 255), "zoom": (40, 90, 255),
    "hue": (255, 120, 0), "drift": (40, 255, 90), "fx_amt": (255, 220, 0), "master": (255, 255, 255),
"depth_light": (255, 200, 120), "depth_move": (255, 120, 60), "body_amt": (255, 150, 0), "clip_speed": (0, 255, 160),
}
PALETTE = ((255, 80, 80), (80, 255, 200), (200, 255, 60), (255, 150, 200), (120, 160, 255), (255, 190, 120))


def knob_key(n: int, alt: bool = False) -> str:
    """n: 1 … 8; alt: its key on the second layer (the switch on)."""
    return f"{PREFIX}k{n}{ALT if alt else ''}"


def _own(mapping: dict, key: str) -> dict | None:
    """A mapping of its own that says something."""
    m = mapping.get(key)
    return m if isinstance(m, dict) and (m.get("target") in midi.TARGETS or m.get("action") in midi.ACTIONS) else None


def is_box(key) -> bool:
    return isinstance(key, str) and key.startswith(PREFIX)


def entry(mapping: dict, key: str) -> dict | None:
    """What a control of the box does: its own mapping, else its default; None: nothing."""
    if key.endswith(ALT):                             # the second layer: its own, else what the knob does anyway
        return _own(mapping, key) or entry(mapping, key[:-len(ALT)])
    m = mapping.get(key)
    if isinstance(m, dict):
        if m.get("off"):
            return None
        return m if m.get("target") in midi.TARGETS or m.get("action") in midi.ACTIONS else None
    t = DEFAULTS.get(key)
    return {"target": t} if t in midi.TARGETS else None


def effective(mapping: dict) -> dict:
    """Every control of the box with what it does now and the colour its LED glows in – the panel's view of the box."""
    out = {}
    for k in [*(knob_key(n + 1) for n in range(KNOBS)), SWITCH]:
        e = entry(mapping, k)
        name = e and (e.get("target") or e.get("action"))
        out[k] = {**e, "colour": "#%02x%02x%02x" % colour(name)} if name else None
    for n in range(KNOBS):                            # the second layer: only what a knob has of its own there
        k = knob_key(n + 1, True)
        e = _own(mapping, k)
        out[k] = {**e, "colour": "#%02x%02x%02x" % colour(e["target"])} if e and "target" in e else None
    return out


def forget(mapping: dict, key: str) -> None:
    """The panel's ✕: a knob with a default stays unassigned ({"off": true}); anything else is removed."""
    if key in DEFAULTS and not key.endswith(ALT):
        mapping[key] = {"off": True}
    else:
        mapping.pop(key, None)


def colour(target: str) -> tuple:
    if target in COLOURS:
        return COLOURS[target]
    return PALETTE[sum(map(ord, target)) % len(PALETTE)]


def level(target: str, value) -> float:
    """0 … 1: where the value is in the target's range."""
    lo, hi = midi.TARGETS[target]
    try:
        v = float(value)
    except (TypeError, ValueError):
        v = lo
    return max(0.0, min(1.0, (v - lo) / (hi - lo))) if hi > lo else 0.0


def leds(mapping: dict, state: dict, switch_on: bool) -> bytes:
    """The nine LEDs, R G B each (27 bytes, the line V): a knob's brightness is its target's value; dark when
    unassigned (or the switch's LED while it is off)."""
    out = bytearray()
    for n in range(KNOBS):
        e = entry(mapping, knob_key(n + 1, switch_on))
        t = e and e.get("target")
        steps = e and midi.STEPS.get(e.get("action"))
        if steps:                                     # #350: a choice – the further on, the brighter
            choices = settings.SETTINGS[steps[0]].choices
            now = state.get(steps[0])
            f = DIM + (1 - DIM) * ((choices.index(now) + 1) / len(choices) if now in choices else 0)
            out += bytes(round(c * f * BRIGHT / 255) for c in colour(steps[0]))
            continue
        if not t:
            out += b"\0\0\0"
            continue
        f = DIM + (1 - DIM) * level(t, state.get(t, midi.TARGETS[t][0]))
        out += bytes(round(c * f * BRIGHT / 255) for c in colour(t))
    e = entry(mapping, SWITCH)
    name = e and (e.get("target") or e.get("action"))
    if not name and any(_own(mapping, knob_key(n + 1, True)) for n in range(KNOBS)):
        out += bytes([round(BRIGHT * 0.6)] * 3) if switch_on else b"\0\0\0"   # white: the second layer is on
    else:
        out += bytes(round(c * BRIGHT / 255) for c in colour(name)) if name and switch_on else b"\0\0\0"
    return bytes(out)


class Accel:
    """How far a turn moves its target: STEP per detent when turned slowly, more the faster it turns."""

    def __init__(self):
        self.at: dict = {}

    def fraction(self, knob: int, detents: int, now: float) -> float:
        dt = now - self.at.get(knob, -1e9)
        self.at[knob] = now
        rate = abs(detents) / max(dt, 0.01)
        factor = max(1.0, min(FAST, rate / SLOW_RATE))
        return detents * STEP * factor


class Box:
    """What Dream knows of the box right now (receiver.py tells it): there or not, its switch, the LEDs said last."""

    def __init__(self):
        self.there, self.version, self.switch, self.receiver = False, 0, False, ""
        self.accel = Accel()
        self.leds_said, self.leds_at = None, -1e9
        self.aim: dict = {}                  # target → (value, when): where the knob sent it, while the glide follows
        self.stepped: dict = {}              # #350: knob → when it last stepped through a choice

    def view(self) -> dict:
        """For the panel: never a port's path."""
        return {"there": self.there, "switch": self.switch, "receiver": self.receiver}


box = Box()


def _learn(mapping: dict, thr, learn: dict, key: str, kind: str) -> bool:
    """MIDI learn: the next touched control gets the target – a knob takes only a target (an action waits for the
    switch or a MIDI button), the switch either."""
    t = learn.get("target")
    if not t:
        return False
    if kind == "turn" and t not in midi.TARGETS and t not in midi.STEPS:
        return True                                   # learning goes on: a knob cannot be a button (but a choice it steps through)
    entry_ = {"action": t} if t in midi.ACTIONS else {"target": t}
    mapping[key] = entry_
    midi.save_map(mapping)
    thr.learned = {"key": key, **entry_}
    learn.clear()
    return True


def handle(mapping: dict, thr, learn: dict, state: dict, kind: str, n: int, value: int, now: float | None = None) -> None:
    """One event of the box: kind "turn" (knob n 1 … 8, value detents), "press" (knob n, value 1 down / 0 up) or
    "switch" (value 1 on / 0 off)."""
    now = time.monotonic() if now is None else now
    key = SWITCH if kind == "switch" else knob_key(n, box.switch)   # with the switch on: the second layer
    thr.last = (key, time.time())
    if kind == "switch":
        box.switch = bool(value)
    if kind == "press" and not value:
        return                                        # only the press acts
    if kind != "press" and _learn(mapping, thr, learn, key, kind):
        return
    e = entry(mapping, key)
    if not e:
        return
    target = e.get("target")
    steps = midi.STEPS.get(e.get("action")) if kind != "switch" else None
    if steps:                                         # #350: a choice – one step a turn, the first one on a press
        if kind == "press":
            thr.act(steps[2])
        elif value and now - box.stepped.get(n, -1e9) >= STEP_S:
            box.stepped[n] = now
            thr.act(e["action"] if value > 0 else steps[1])
        return
    if kind == "turn" and target in midi.TARGETS:
        lo, hi = midi.TARGETS[target]
        aim, at = box.aim.get(target, (None, -1e9))
        current = thr.pending.get(target, aim if now - at < AIM_FOR else state.get(target, lo))
        goal = round(max(lo, min(hi, float(current) + box.accel.fraction(n, value, now) * (hi - lo))), 4)
        box.aim[target] = (goal, now)
        thr.put(target, goal)
    elif kind == "press" and target in midi.TARGETS:  # home: the setting's default
        home = float(settings.SETTINGS[target].default)
        box.aim[target] = (home, now)
        thr.put(target, home)
    elif kind == "switch":
        if "action" in e:
            thr.act(e["action"])                      # every flip: the button once
        elif target in midi.TARGETS:
            lo, hi = midi.TARGETS[target]
            thr.put(target, hi if value else lo)
