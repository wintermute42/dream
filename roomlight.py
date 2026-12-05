"""The dream's colour for the room (#212): one source, read by every room-light output (wled.py today; later lamps
that change only about once a second read the same). The stage samples what the audience sees tiny about a dozen
times a second (static/roomlight.js) and tells it over /ctl ({"led": {"rgb": [r, g, b]}}), a beat or a flash the moment
it comes ({"led": {"beat": 0…1}}, {"led": {"flash": 0…1}}; ctl.py, also on a trance of Dreamy Eyes).

Here that becomes, at any moment an output asks:
- colour(now): the picture's colour, smoothed and a little more colourful – calm, for slow lamps;
- lit(now, beat_on): the same with the beat's pulse and a flash on top – for LEDs that follow at 40 frames a second;
- master(now): the master fader as the light shows it (it glides like the stage's; a blackout is exactly 0);
- fresh(now): whether the stage tells its colour right now (closed or hidden: the outputs let their devices go).

The state moves with the time between two questions, so outputs that ask at different rates see the same light. An
output multiplies its colour with master() (and a strength of its own) last.

#270: the dance's part for the LED chain comes the same way – with the colour how far the dance dims the chain
({"led": {"rgb": …, "dim": 0…1}}), and the moment an accent comes a flash ({"led": {"dflash": 0…1}}) or a pulse that
runs along the chain ({"led": {"chase": 0…1, "dir": -1 | 1}}). Here they are kept for the LED output (wled.py draws
them): dim(now), dflash_of(now), pulses(now) – none of it reaches colour(), so slow lamps never flicker with the
dance. A flash or a pulse sooner than DANCE_GAP after the last is not taken: never a stroboscope, whatever arrives.

#274: while the autopilot is on, the light follows its liveliness (the setting auto_level, read as the stage reads it:
calm 1 at the calm end, power 1 at the wild end – mood_of). Calm: a drop brings no flash, the beat's pulse is shallow and
the colour changes slowly; wild: a deep pulse, a brighter flash and quick colour changes. The colour's pace is the only
part a slow lamp (colour(), Hue) sees. A trance of Dreamy Eyes is no drop: its flash stays. Without the autopilot both
are 0 and everything is as before; the room light's own settings are never touched.

#271: turned(now) – the seconds since the mood last turned: a drop (the stage's flash), a trance of Dreamy Eyes or a new
scene of the playlist (scenes.py, turn()). Slow lamps that make a change of colour of it read that."""
import math
import time

import hub
import logtap

COLOUR_TAU = 0.45                # seconds: how softly the colour follows the picture
MASTER_GLIDE = 0.12              # seconds from full to black – as the stage's master fader
BEAT_TAU, FLASH_TAU = 0.16, 0.35   # how fast a beat and a flash fade
BEAT_DEPTH = 0.45                # between the beats the light sinks this far; on the beat it is full
BEATING_FOR = 2.0                # seconds after the last beat the music still counts as beating
SATURATE = 1.5                   # an average colour is greyer than the picture: its colourfulness is raised this much
SILENT_AFTER = 3.0               # seconds without a colour from the stage: it counts as gone
# #270: the dance on the LED chain
DIM_TAU, DIM_FOR = 0.12, 0.5     # how softly the dimming follows; seconds without a word of it: it is gone
DFLASH_TAU = 0.4                 # how softly the dance's flash fades
DANCE_GAP = 0.25                 # at most one flash and one pulse in this many seconds
CHASE_FOR = 1.2                  # seconds a pulse lives (it has run along the chain long before)
MAX_PULSES = 4
# #274: the autopilot's mood – calm and wild ends as the stage's apCalmF/apPowerF (static/index.html)
CALM_BELOW, WILD_ABOVE = 0.45, 0.6     # auto_level under this is calm, above that wild (between: neither)
CALM_DEPTH, WILD_DEPTH = 0.15, 0.75    # the beat's pulse: how far the light sinks between the beats at either end
CALM_PACE, WILD_PACE = 4.0, 0.5        # the colour's smoothing time is COLOUR_TAU times this at either end
WILD_FLASH = 1.0                       # a flash goes this far towards white at the wild end (0.8 otherwise)


def mood_of(state) -> tuple:
    """#274: (calm, power) of the autopilot, each 0…1 – (0, 0) while it is off (the setting auto)."""
    if not isinstance(state, dict) or state.get("auto") is not True:
        return 0.0, 0.0
    lv = state.get("auto_level", 0.5)
    lv = float(lv) if _num(lv) else 0.5
    return (min(1.0, max(0.0, (CALM_BELOW - lv) / CALM_BELOW)),
            min(1.0, max(0.0, (lv - WILD_ABOVE) / (1 - WILD_ABOVE))))




def _num(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


class Light:
    """The stage's colour, smoothed, with its beat and flash, and the master – moved on by the time asked for."""

    def __init__(self):
        self.target = None              # the latest colour of the stage (r, g, b 0–255), None: none yet
        self.at = -1e9                  # when it came (monotonic)
        self.t = None                   # the time the state below was moved on to
        self.smooth = None              # the smoothed colour
        self.beat, self.beat_at = 0.0, -1e9     # the latest beat: how strong, when (it fades with the time since)
        self.beating = 0.0              # 0…1: the music has a beat right now (glides, so the pulse comes and goes softly)
        self.beat_on = True
        self.flash, self.flash_at = 0.0, -1e9
        self.glide = None               # the master as the light shows it
        self.master_to = 1.0
        self.dim_to, self.dim_at, self.dimmed = 0.0, -1e9, 0.0   # #270: the dance's dimming (asked, when, shown)
        self.dflash, self.dflash_at = 0.0, -1e9
        self.chases: list = []          # [(amount, direction, when)], the newest last
        self.calm, self.power = 0.0, 0.0   # #274: the autopilot's mood (mood_of), set with every word of the stage
        self.turn_at = -1e9             # #271: when the mood turned last (a drop, a trance, a new scene)

    def mood(self, calm: float, power: float) -> None:
        """#274: the autopilot's mood (each 0…1; both 0 without the autopilot)."""
        self.calm = min(1.0, max(0.0, float(calm))) if _num(calm) else 0.0
        self.power = min(1.0, max(0.0, float(power))) if _num(power) else 0.0

    def take(self, msg, now: float, drop: bool = True) -> None:
        """A word of the stage: {"rgb": [r, g, b]}, {"beat": 0…1}, {"flash": 0…1}. Anything odd is not taken.
        drop: a flash is the stage's flash on a drop – a calm autopilot lets it pass only weakly, at the calm end not at
        all (#274); a trance of Dreamy Eyes is told with drop=False."""
        if not isinstance(msg, dict):
            return
        self._move(now)
        rgb = msg.get("rgb")
        if isinstance(rgb, list) and len(rgb) == 3 and all(_num(c) for c in rgb):
            self.target = tuple(min(255.0, max(0.0, float(c))) for c in rgb)
            self.at = now
        if _num(msg.get("beat")) and msg["beat"] > 0:
            self.beat, self.beat_at = max(self.pulse_of(now), min(1.0, float(msg["beat"]))), now
        if _num(msg.get("flash")) and msg["flash"] > 0:
            amount = min(1.0, float(msg["flash"])) * ((1 - self.calm) if drop else 1.0)
            if amount > 0:                  # #271: a flash taken turns the mood (a calm autopilot's held-back drop does not)
                self.flash, self.flash_at = max(self.flash_of(now), amount), now
                self.turn_at = now
        if _num(msg.get("dim")):
            self.dim_to, self.dim_at = min(1.0, max(0.0, float(msg["dim"]))), now
        if _num(msg.get("dflash")) and msg["dflash"] > 0 and now - self.dflash_at >= DANCE_GAP:
            self.dflash, self.dflash_at = min(1.0, float(msg["dflash"])), now
        if (_num(msg.get("chase")) and msg["chase"] > 0 and msg.get("dir") in (-1, 1) and not isinstance(msg["dir"], bool)
                and (not self.chases or now - self.chases[-1][2] >= DANCE_GAP)):
            self.chases = [c for c in self.chases if now - c[2] < CHASE_FOR][-(MAX_PULSES - 1):]
            self.chases.append((min(1.0, float(msg["chase"])), int(msg["dir"]), now))

    def pulse_of(self, now: float) -> float:
        """What is left of the latest beat (0…1)."""
        return self.beat * math.exp(-max(0.0, now - self.beat_at) / BEAT_TAU)

    def flash_of(self, now: float) -> float:
        return self.flash * math.exp(-max(0.0, now - self.flash_at) / FLASH_TAU)

    def fresh(self, now: float) -> bool:
        return self.target is not None and now - self.at < SILENT_AFTER

    def _move(self, now: float) -> None:
        """Moves the state on to now – the same however often it is asked (a smoothing step of 1 s is 40 of 1/40 s)."""
        dt = 0.0 if self.t is None else max(now - self.t, 0.0)
        self.t = now if self.t is None else max(self.t, now)
        if self.target is not None:
            self.smooth = self.target if self.smooth is None else tuple(
                c + (t - c) * (1 - math.exp(-dt / self.colour_tau())) for c, t in zip(self.smooth, self.target))
        want = 1.0 if self.beat_on and now - self.beat_at < BEATING_FOR else 0.0
        self.beating += max(-dt / 0.5, min(dt / 0.5, want - self.beating))
        if self.glide is not None:
            self.glide += max(-dt / MASTER_GLIDE, min(dt / MASTER_GLIDE, self.master_to - self.glide))
        want = self.dim_to if now - self.dim_at < DIM_FOR else 0.0
        self.dimmed += (want - self.dimmed) * (1 - math.exp(-dt / DIM_TAU))

    def colour_tau(self) -> float:
        """How softly the colour follows the picture right now (s): slower with a calm autopilot, quicker with a wild one
        (#274) – the one part of the mood a slow lamp sees."""
        return COLOUR_TAU * (1 + (CALM_PACE - 1) * self.calm) * (1 - (1 - WILD_PACE) * self.power)

    def depth(self) -> float:
        """How far the light sinks between the beats (0…1): BEAT_DEPTH, shallower when calm, deeper when wild (#274)."""
        d = BEAT_DEPTH + (CALM_DEPTH - BEAT_DEPTH) * self.calm
        return d + (WILD_DEPTH - d) * self.power

    def colour(self, now: float) -> tuple:
        """The picture's colour, smoothed and a little more colourful (r, g, b floats 0–255) – black before the first."""
        self._move(now)
        if self.smooth is None:
            return (0.0, 0.0, 0.0)
        m = sum(self.smooth) / 3
        return tuple(min(255.0, max(0.0, m + (c - m) * SATURATE)) for c in self.smooth)

    def lit(self, now: float, beat_on: bool = True) -> tuple:
        """colour() with the beat's pulse (if beat_on: full on the beat, lower between the beats) and a flash towards
        white – for an output that follows quickly."""
        self.beat_on = beat_on
        base = self.colour(now)
        pulse = 1 - self.depth() * self.beating * (1 - self.pulse_of(now))
        f = min(1.0, self.flash_of(now)) * (0.8 + (WILD_FLASH - 0.8) * self.power)
        return tuple((c + (255.0 - c) * f) * pulse for c in base)

    def dim(self, now: float) -> float:
        """#270: how far the dance dims the LED chain right now (0 none … 1 dark), gliding; gone soon after its word."""
        self._move(now)
        return self.dimmed if self.dimmed > 1e-3 else 0.0

    def dflash_of(self, now: float) -> float:
        """#270: what is left of the dance's latest flash (0…1)."""
        return self.dflash * math.exp(-max(0.0, now - self.dflash_at) / DFLASH_TAU)

    def pulses(self, now: float) -> list:
        """#270: the pulses running along the chain: [(amount, direction, seconds since it set off)]."""
        return [(a, d, now - at) for a, d, at in self.chases if 0 <= now - at < CHASE_FOR]

    def dancing(self, now: float) -> bool:
        """#270: whether the dance shows on the chain right now (otherwise the chain is one colour)."""
        return self.dim(now) > 0 or self.dflash_of(now) > 0.004 or bool(self.pulses(now))

    def turned(self, now: float) -> float:
        """#271: seconds since the mood turned last (a drop, a trance, a new scene)."""
        return now - self.turn_at

    def master(self, now: float, to: float) -> float:
        """The master fader (to: the setting, 0–1) as the light shows it: gliding like the stage's, a blackout is 0."""
        self.master_to = max(0.0, min(1.0, float(to)))
        if self.glide is None:
            self.glide = self.master_to
        self._move(now)
        return self.glide


light = Light()


def take(msg) -> None:
    """The stage's word over /ctl (ctl.py) – with the autopilot's mood of this moment (#274)."""
    light.mood(*mood_of(hub.state))
    before = light.turn_at
    light.take(msg, time.monotonic())
    if light.turn_at != before:                 # a drop the light took: a moment for a logbook (logtap.py)
        logtap.hint("drop")


def flash(v: float = 1.0) -> None:
    """A trance of Dreamy Eyes (ctl.py): the light flashes – no drop, so the autopilot's calm does not hold it back."""
    light.take({"flash": v}, time.monotonic(), drop=False)


def turn() -> None:
    """#271: a new scene of the playlist (scenes.py): the mood turns."""
    light.turn_at = time.monotonic()
