"""#335 The ways an act of the subconscious is made (subconscious.py), chosen per act by the dream interpreter:

- "motion": the video model moves the picture (Wan 2.2, render.make_motion – #318, as before);
- "camera": a calm camera move over the picture – in, out, a pan or a slow drift – without any model: seconds instead
  of an hour, no flicker, for wide quiet pictures;
- "journey": Dream's own morph (#317, "Traumreise"), rendered without hurry: SDXL-Turbo paints key pictures, each
  growing out of the one before while the prompt and the start noise wander from the picture before to the act's
  motif; the frames between two key pictures are blended. For transitions and for dissolving.

Pure: PIL and numpy only (render.journey_key paints a key picture). Every act starts exactly on the picture it gets
(the start picture or the last frame of the act before), so acts join without a jump – except a first act that moves
"out": it begins inside the start picture (never in a dream that goes on from an earlier one's last picture)."""
from __future__ import annotations

import math
import random

from PIL import Image

WAYS = ("motion", "camera", "journey")
MOVES = ("in", "out", "left", "right", "up", "down", "drift")
FIRST_ONLY = ("out",)            # a move that starts inside the picture: only the first act, on the large start picture
AREA, MULTIPLE = 960 * 544, 32   # render.MOTION["area"], ["multiple"]: every act has the video model's size
ZOOM_HIGH = 1.35                 # how far a camera move goes into the start picture (1344 × 768: still sharp at 960 px)
ZOOM_LOW = 1.18                  # … into an act's last frame (960 × 544: enlarged a little)
DRIFT_DEG = 2.0                  # the drift's slow turn
CAMERA_S = 4.0                   # seconds for a camera act (estimated: only resampling)
# a journey act: a key picture every EVERY frames, STEPS × STRENGTH denoising steps each (live: about 1), the camera
# moves in a little and turns while the dream wanders (the old #317 journey's numbers)
JOURNEY = {"every": 3, "steps": 9, "strength": 0.35, "zoom": 0.006, "rot": 0.08, "model": "sdxl-turbo",
           # a journey ends in a clear picture: its goal is painted once from the picture it starts on, and every key
           # is painted from the start and the goal blended (as far as the journey has come) - never from the key
           # before: a picture painted on itself key after key collapses into the same pattern of cells
           "goal": 0.7}
JOURNEY_KEY_S = 2.5              # seconds per key picture on a 32 GB Mac (estimated, 960 × 544, 3 steps of SDXL-Turbo)


def act_size(w: int, h: int) -> tuple:
    """The size of every act's frames (render.motion_size): the picture's shape at about AREA pixels."""
    s = math.sqrt(AREA / (w * h))
    return max(MULTIPLE, round(w * s / MULTIPLE) * MULTIPLE), max(MULTIPLE, round(h * s / MULTIPLE) * MULTIPLE)


def ease(u: float) -> float:
    """Calm at both ends (smootherstep): a move starts and ends almost still."""
    u = min(1.0, max(0.0, u))
    return u * u * u * (u * (6 * u - 15) + 10)


def fix(way, move, k: int, figures: bool, last: bool) -> tuple:
    """(way, move) the worker can make for act k: unknown → motion; a journey changes faces, so with figures in the
    dream only the last act after the first may be one (dissolving at the end – the owner's rule: archetypes stay
    recognisable); "out" only on the first act."""
    way = way if way in WAYS else "motion"
    if way == "journey" and figures and (k == 0 or not last):
        way = "motion"
    if way != "camera":
        return way, ""
    move = move if move in MOVES else "in"
    if move in FIRST_ONLY and k:
        move = "in"
    return way, move


def by_rule(n: int, figures: bool, rnd: random.Random) -> list:
    """The ways of n acts without Claude: with figures they move (the last of several may dissolve in a journey);
    without, a mix – no rule dream is made the same way every time."""
    out = []
    for k in range(n):
        last = k == n - 1
        if figures:
            way = "journey" if last and k and rnd.random() < 0.5 else "motion"
        else:
            way = rnd.choice(WAYS) if k == 0 else rnd.choice(("motion", "journey"))
        move = rnd.choice(MOVES) if way == "camera" else ""
        out.append(fix(way, move, k, figures, last))
    return out


# ---------- the camera ----------
def view(move: str, t: float, zoom: float) -> tuple:
    """Where the camera looks at time t (0…1): (scale, centre x, centre y, turn in degrees), the centre as a share of
    the picture. Every move but "out" starts on the whole picture."""
    e = ease(t)
    if move == "out":
        e = 1 - e
    z = 1 + (zoom - 1) * e
    room = (1 - 1 / zoom) / 2                         # how far the centre may go at the end without leaving the picture
    dx, dy = {"left": (-1, 0), "right": (1, 0), "up": (0, -1), "down": (0, 1), "drift": (0.5, -0.35)}.get(move, (0, 0))
    turn = DRIFT_DEG * e if move == "drift" else 0.0
    return z, 0.5 + dx * room * e, 0.5 + dy * room * e, turn


def frame_at(src: Image.Image, size: tuple, z: float, cx: float, cy: float, turn: float) -> Image.Image:
    """The picture as the camera sees it: scale z, centre (cx, cy), turned – resampled at sub-pixel precision (an
    integer crop would jitter)."""
    sw, sh = src.size
    w, h = size
    k = min(sw / w, sh / h) / z                       # source pixels per frame pixel
    a, d = k * math.cos(math.radians(turn)), k * math.sin(math.radians(turn))
    x0, y0 = cx * sw, cy * sh
    data = (a, -d, x0 - a * w / 2 + d * h / 2, d, a, y0 - d * w / 2 - a * h / 2)
    return src.transform((w, h), Image.AFFINE, data, resample=Image.BICUBIC)


def camera(src: Image.Image, move: str, frames: int, size: tuple | None = None) -> list:
    """A camera act: `frames` frames of the act's size over `src`. Deeper into a large picture (the start picture)
    than into an act's last frame."""
    size = size or act_size(*src.size)
    zoom = ZOOM_HIGH if src.size[0] > size[0] * 1.2 else ZOOM_LOW
    src = src.convert("RGB")
    out = []
    for i in range(frames):
        z, cx, cy, turn = view(move, i / max(1, frames - 1), zoom)
        out.append(frame_at(src, size, z, cx, cy, turn))
    return out


# ---------- the journey ----------
def journey_keys(frames: int) -> int:
    """How many key pictures a journey act paints after its first (the picture it gets)."""
    return max(1, math.ceil((frames - 1) / JOURNEY["every"]))


def journey_u(i: int, keys: int) -> float:
    """How far key picture i has wandered from the picture before to the act's motif (0…1, calm at both ends)."""
    return ease(i / keys)


def seen(img: Image.Image, size: tuple, i: int) -> Image.Image:
    """A picture seen from key picture i's camera: as close and as turned as the journey has come by then."""
    z = (1 / (1 - JOURNEY["zoom"])) ** i
    return frame_at(img, size, z, 0.5, 0.5, JOURNEY["rot"] * i)


def key_base(src: Image.Image, goal: Image.Image, i: int, keys: int) -> Image.Image:
    """What key picture i is painted from: the start and the goal, both seen from its camera, blended as far as the
    journey has come (journey_u) – the same two pictures for every key, so nothing accumulates."""
    return Image.blend(seen(src, src.size, i), seen(goal, src.size, i), journey_u(i, keys))


def step_view(img: Image.Image, zoom: float, rot: float) -> Image.Image:
    """The next camera position of a journey: a little closer and turned (render._step_view, same size)."""
    w, h = img.size
    return frame_at(img, (w, h), 1 / (1 - zoom), 0.5, 0.5, rot)


def journey_frames(keys: list, frames: int) -> list:
    """`frames` frames from the key pictures (the first is the picture the act got): the frames between two keys
    are blended, so the dream flows instead of stepping."""
    n = len(keys) - 1
    out = []
    for j in range(frames):
        p = j * n / max(1, frames - 1)
        a = min(n, int(p))
        u = p - a
        out.append(keys[a] if u < 1e-6 or a == n else Image.blend(keys[a], keys[a + 1], u))
    return out
