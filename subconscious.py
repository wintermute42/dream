"""#326 The subconscious: while the owner does not need this Mac, it dreams scenes of 5–7.5 s for the clip library
(library.py) – not loops but scenes: a start picture in a style world (its element – smoke, aurora, ink … – in the air)
and a dream action that begins and ends calmly. #329: a scene no longer forms out of the element nor dissolves into it –
Dream crossfades live into a clip and out of it again. A background service with a queue of its own,
outside Dream: `dream-subconscious` (this file behind a small shell script) fills, plans and steers it.

A scene, step by step (each kept the moment it is done – see `run_scene`):
  portrait  an archetype without a reference picture gets one first (SDXL), kept with the archetype for every scene
  memory    #327, only with an influence's photo: the video model lets the photo become a dream (25 frames); a late,
            changed frame is what the start picture grows from – the photo itself is never part of the clip
  start     the start picture: SDXL 1.0 + refiner, film look, 35 steps (render.make_still; #327: the archetype's
            reference pictures through the IP-Adapter, mixed with new weights every scene and weaker than a copy;
            from the memory's frame when there is one; #339: or Z-Image-Turbo for a dream without figures – `paint_new`)
  action    5 s of the dream action in one go (Wan 2.2 TI2V-5B, 121 frames – the most a 32 GB Mac makes at once)
  climax    optional, 2.5 s more from the action's last frame (61 frames)
  join      forward only: action + climax → a clip of the library (mp4, jpg, json); it begins and ends calmly
#338: a dream may paint its SDXL pictures with one style LoRA (styleloras.py; `dream-subconscious loras` lists them).
The video model keeps its state after every one of its steps (render.make_motion's checkpoint): a stop costs at most
the step under way, a finished act is never lost, and the next run – after a restart of the Mac too – goes on there.

When it works (the service, `serve`, every 2 s – `decide`): only on mains power, only while Dream does not run, only
while the owner is idle (IDLE minutes without keyboard or mouse) or inside the night window; `start` works now even
while the owner is at the Mac. The owner becomes active → the job is frozen at once (SIGSTOP: the memory stays, it goes
on in a moment). Frozen longer than FREEZE_MAX, too little free memory, Dream starts (dream.sh says so first: `yield`),
the battery → it stops (the process ends, every finished step is kept). Every probe of the Mac (power, idle time,
Dream, memory) is one method of `Probes`, so the tests hand in their own.

Files: the queue, the status and the scenes under way in the state folder (`subconscious/`); the settings, the archetypes
(name, description, reference pictures) and the influences (text, kind, a photo) in the config folder (`subconscious/`) – the owner's own, never
in this repository. Nothing here loads PyTorch: the worker (`work`) imports render.py, the service does not."""
from __future__ import annotations

import argparse
import contextlib
import datetime
import fcntl
import io
import json
import os
import random
import re
import shutil
import signal
import socket
import subprocess
import sys
import time
import uuid

import diary
import finish
import i18n
import interpreter
import models
import paths
import styleloras
import ways

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 24
ACTS = (("action", 121), ("climax", 61))       # in the order they are made (#329: no dissolving, no forming)
STEPS = 30                                     # steps of the video model per act (as #318)
STEP_S = {25: 20.0, 61: 55.0, 121: 130.0}      # seconds per step on a 32 GB Mac (#318, measured 2026-12-04)


def step_s(frames: int) -> float:
    """Seconds per video step for an act of `frames` frames: measured lengths as measured, others between them."""
    pts = sorted(STEP_S.items())
    if frames <= pts[0][0]:
        return pts[0][1] * frames / pts[0][0]
    for (f0, s0), (f1, s1) in zip(pts, pts[1:]):
        if frames <= f1:
            return s0 + (s1 - s0) * (frames - f0) / (f1 - f0)
    return pts[-1][1] * frames / pts[-1][0]
STILL_S = 75.0                                 # SDXL + refiner, 35 steps
ZIMAGE_S = 60.0                                # #339: Z-Image-Turbo, 9 steps, both parts loaded (estimated)
RESTYLE_S = 70.0                               # #331: SDXL + the canny ControlNet, 35 steps (estimated)
FACE_S = 45.0                                  # #331: one face painted once more, 40 steps at 1024 px (estimated)
PICK_S = 30.0                                  # #331: Claude looks at the variants
FINISH_S = 90.0                                # #331: colouring and RIFE's in-between frames (estimated)
JOIN_S = 20.0
DEFAULTS = {"night": "", "idle_min": 5, "need_gb": 18.0, "low_gb": 2.0, "freeze_max_min": 10,
            "variants": 4, "tween": 2,       # #331: start pictures to choose from; in-between frames per frame (1–4)
            "auto_dream": True, "gather_h": 6.0,   # #334: it plans dreams itself, once impressions waited this long
            "memory_way": "close",     # a photo: painted over closely ("close") or first dreamed by the video model
            "zimage": True,            # #339: Z-Image-Turbo may paint a dream's new pictures (plan --zimage on|off)
            "book_port": 8795}         # #340: the dream book's port on 127.0.0.1 (0: no dream book)
MEMORY_WAYS = ("close", "dream")
PLAN_REST_S = 3600                             # #334: after a failed planning, the next try only an hour later
YIELD_S = 60                                   # after dream.sh said "yield": that long nothing starts (Dream loads)
TICK_S = 2.0
KEEP_DONE = 50                                 # finished scenes listed (the clips stay in the library anyway)
CRASHES = 3                                    # a scene whose worker died that often in a row is set aside
SERVICE = "local.dream.subconscious"            # the launchd agents (as install-autostart.sh: local.dream.*)
MENU = "local.dream.subconscious-menu"
# the names it had as the "dream workshop" (owner renamed it 2026-12-05): install and uninstall take those agents away,
# the first start moves the folders
OLD_AGENTS = ("local.dream.dreams", "local.dream.dreams-menu")
OLD_DIR = "dreams"
STATES = ("waiting", "done", "failed")
MODES = ("auto", "now", "pause", "stop")

# what each style world (settings.WORLDS) is made of: it hangs in the air of a scene's start picture
ELEMENTS = {
    "classic": "glowing neon light",
    "deepsea": "dark water full of bioluminescent plankton",
    "ink": "black ink spreading in water",
    "etching": "fine engraved copperplate lines",
    "aurora": "the shimmering curtains of the northern lights",
    "smoke": "slowly drifting smoke",
    "fractal": "endlessly unfolding fractal patterns",
    "yantra": "glowing sacred geometry",
    "geometry": "floating geometric shapes",
    "mushroom": "mycelium threads and drifting spores",
    "organic": "unfolding leaves, seed pods and moss",
}
# worlds whose element is a pattern – it stays a faint background, the dream's symbols stay clear
ABSTRACT_WORLDS = ("fractal", "geometry", "yantra")
# #327 (first real scene): a world's colours, said in every act – without them a climax drifted into gold fireworks
COLOURS = {
    "classic": "neon magenta, cyan and violet on black",
    "deepsea": "deep blue and teal with glowing cyan specks",
    "ink": "black ink on milky white, a little indigo",
    "etching": "sepia, copper brown and warm paper white",
    "aurora": "green, teal and violet light on a dark night sky",
    "smoke": "soft greys and muted blue",
    "fractal": "iridescent violet, turquoise and gold",
    "yantra": "saffron, crimson and gold on deep indigo",
    "geometry": "clean white, cobalt and coral",
    "mushroom": "earthy browns, pale cream and soft bioluminescent green",
    "organic": "moss green, leaf green and warm earth",
}


# ---------- folders and small files ----------
def state_dir() -> str:
    return os.path.join(paths.state_dir(), "subconscious")


def config_dir() -> str:
    return os.path.join(paths.config_dir(), "subconscious")


def migrate() -> list:
    """Moves the folders of the "dream workshop" (`dreams/` in the state and the config folder) to their new names, once.
    Nothing moves while the old service still runs or its worker still makes a scene there, or when the new folder exists
    already.
    Returns the folders moved."""
    moved = []
    old_state = os.path.join(paths.state_dir(), OLD_DIR)
    st = _read(os.path.join(old_state, "status.json"), {}) if os.path.isdir(old_state) else {}
    st = st if isinstance(st, dict) else {}
    if time.time() - float(st.get("updated") or 0) < 30:     # the old service still runs: `dream-dreams uninstall` first
        return moved
    pid = int(st.get("pid") or 0)
    if pid and _old_worker(pid):
        return moved
    for old, new in ((old_state, state_dir()), (os.path.join(paths.config_dir(), OLD_DIR), config_dir())):
        if os.path.isdir(old) and not os.path.exists(new):
            os.rename(old, new)
            moved.append(new)
    return moved


def _old_worker(pid: int) -> bool:
    try:
        import psutil
        cmd = psutil.Process(pid).cmdline()
    except Exception:
        return False
    return any(c.endswith("workshop.py") for c in cmd) and "work" in cmd


def _file(name: str) -> str:
    return os.path.join(state_dir(), name)


def scene_dir(sid: str) -> str:
    if not re.fullmatch(r"[0-9a-f]{8}", sid or ""):
        raise ValueError("not a scene id")
    return os.path.join(state_dir(), "scenes", sid)


def _read(path: str, default):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, type(default)) else default
    except (OSError, ValueError):
        return default


def _write(path: str, data) -> None:
    """Written beside and renamed: a reader (the menu bar, a kill in the middle) never sees half a file."""
    os.makedirs(os.path.dirname(path), mode=0o700, exist_ok=True)
    tmp = f"{path}.{os.getpid()}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)


@contextlib.contextmanager
def _locked():
    """The queue is changed by the command, the service and the menu bar: one at a time."""
    os.makedirs(state_dir(), mode=0o700, exist_ok=True)
    with open(_file("queue.lock"), "w") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(f, fcntl.LOCK_UN)


def settings() -> dict:
    s = {**DEFAULTS, **_read(os.path.join(config_dir(), "settings.json"), {})}
    out = {k: s[k] for k in DEFAULTS}
    out["variants"] = min(8, max(1, int(out["variants"])))
    out["tween"] = min(4, max(1, int(out["tween"])))
    out["auto_dream"] = bool(out["auto_dream"])
    out["zimage"] = bool(out["zimage"])
    out["gather_h"] = min(48.0, max(0.0, float(out["gather_h"])))
    port = int(out["book_port"] or 0)
    out["book_port"] = port if 1024 <= port <= 65535 else 0
    return out


def book_port() -> int:
    """#340: the dream book's port – DREAM_BOOK_PORT (a second copy beside the owner's), else the setting; 0: off."""
    env = os.environ.get("DREAM_BOOK_PORT", "")
    port = int(env) if env.isdigit() else settings()["book_port"]
    return port if 1024 <= port <= 65535 else 0


def set_settings(**changes) -> dict:
    s = settings()
    s.update({k: v for k, v in changes.items() if k in DEFAULTS and v is not None})
    _write(os.path.join(config_dir(), "settings.json"), s)
    return s


def mode() -> str:
    m = _read(_file("control.json"), {}).get("mode")
    return m if m in MODES else "auto"


def set_mode(m: str) -> None:
    if m not in MODES:
        raise ValueError(m)
    _write(_file("control.json"), {"mode": m, "t": round(time.time(), 1)})


# ---------- the night window ----------
def parse_window(spec: str) -> tuple | None:
    """"01:00-07:00" → (60, 420) minutes of the day; "" or "off" → None. A window may cross midnight ("23:00-06:00")."""
    spec = (spec or "").strip().lower()
    if spec in ("", "off", "none"):
        return None
    m = re.fullmatch(r"(\d{1,2})(?::(\d{2}))?\s*-\s*(\d{1,2})(?::(\d{2}))?", spec)
    if not m:
        raise ValueError(spec)
    a, b = int(m[1]) * 60 + int(m[2] or 0), int(m[3]) * 60 + int(m[4] or 0)
    if not (0 <= a < 1440 and 0 <= b <= 1440) or a == b:
        raise ValueError(spec)
    return a, b


def in_window(spec: str, when: datetime.datetime) -> bool:
    w = parse_window(spec)
    if not w:
        return False
    t, (a, b) = when.hour * 60 + when.minute, w
    return a <= t < b if a < b else (t >= a or t < b)


# ---------- archetypes and influences (the owner's, in the config folder) ----------
def slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")[:40]


def archetypes() -> dict:
    return _read(os.path.join(config_dir(), "archetypes.json"), {})


def _key_ok(key: str) -> str:
    if not re.fullmatch(r"[a-z0-9-]{1,40}", key or ""):
        raise ValueError("not an archetype")
    return key


def archetype_folder(key: str) -> str:
    return os.path.join(config_dir(), "archetypes", _key_ok(key))


def archetype_pictures(key: str) -> list:
    """#327: an archetype's reference pictures (several; a single `<key>.jpg` of #326 moves into its folder)."""
    old = os.path.join(config_dir(), "archetypes", _key_ok(key) + ".jpg")
    if os.path.isfile(old):
        os.makedirs(archetype_folder(key), mode=0o700, exist_ok=True)
        os.replace(old, os.path.join(archetype_folder(key), "01.jpg"))
    try:
        names = sorted(n for n in os.listdir(archetype_folder(key)) if re.fullmatch(r"\d{2}\.jpg", n))
    except OSError:
        return []
    return [os.path.join(archetype_folder(key), n) for n in names]


def add_archetype(name: str, about: str, pictures=(), signs: str = "") -> str:
    """#331 signs: the archetype's signs (e.g. a lantern that burns blue) – shown openly, hinted or not at
    all, always in the scene's world's colours."""
    key = slug(name)
    if not key or not about.strip():
        raise ValueError("archetype")
    all_ = archetypes()
    signs = (signs or all_.get(key, {}).get("signs", "")).strip()[:300]
    all_[key] = {"name": name.strip()[:80], "about": about.strip()[:600], **({"signs": signs} if signs else {})}
    try:
        for pic in pictures:
            add_archetype_picture(key, pic)
    except (OSError, ValueError):
        if key not in archetypes():                  # a new archetype is kept whole or not at all
            clear_archetype_pictures(key)
        raise
    _write(os.path.join(config_dir(), "archetypes.json"), all_)
    return key


MAX_REFS = 12


def _private_jpeg(source, path: str, size: int) -> None:
    """A picture of the owner's → a JPEG of at most `size` px, written anew: no EXIF (place, time, camera) goes along."""
    from PIL import Image, ImageOps
    img = Image.open(source) if isinstance(source, str) else source
    img = ImageOps.exif_transpose(img).convert("RGB")
    img.thumbnail((size, size))
    os.makedirs(os.path.dirname(path), mode=0o700, exist_ok=True)
    tmp = path + ".tmp.jpg"
    Image.frombytes("RGB", img.size, img.tobytes()).save(tmp, quality=92)
    os.chmod(tmp, 0o600)
    os.replace(tmp, path)


def add_archetype_picture(key: str, source) -> int:
    """A file path or a PIL picture → one more reference picture of the archetype (JPEG, at most 1024 px)."""
    have = archetype_pictures(key)
    if len(have) >= MAX_REFS:
        raise ValueError("full")
    nr = max([int(os.path.basename(p)[:2]) for p in have] or [0]) + 1
    _private_jpeg(source, os.path.join(archetype_folder(key), f"{nr:02d}.jpg"), 1024)
    return len(have) + 1


def clear_archetype_pictures(key: str) -> None:
    for p in archetype_pictures(key) + face_pictures(key):
        with contextlib.suppress(OSError):
            os.remove(p)
    with contextlib.suppress(OSError):
        os.rmdir(os.path.join(archetype_folder(key), "faces"))


# #331: an archetype's face crops – tight, square, the whole head – are what the face adapter learns the person from
MAX_FACES = 12


def face_pictures(key: str) -> list:
    folder = os.path.join(archetype_folder(key), "faces")
    try:
        names = sorted(n for n in os.listdir(folder) if re.fullmatch(r"\d{2}\.(jpg|png)", n))  # earlier crops: PNG
    except OSError:
        return []
    return [os.path.join(folder, n) for n in names]


def add_face(key: str, source, box: list | None = None) -> int:
    """A face crop of the archetype: a picture that is the face already, or a picture and the face's box (fractions);
    kept as a 512 px JPEG without EXIF. Returns how many it has."""
    from PIL import Image, ImageOps
    have = face_pictures(key)
    if len(have) >= MAX_FACES:
        raise ValueError("full")
    img = Image.open(source) if isinstance(source, str) else source
    img = ImageOps.exif_transpose(img).convert("RGB")      # the box is given on the picture as it is seen
    if box:
        b = interpreter.box_ok(box)
        if not b:
            raise ValueError("box")
        img = interpreter.crop_face(img, b)
    nr = max([int(os.path.basename(p)[:2]) for p in have] or [0]) + 1
    _private_jpeg(img, os.path.join(archetype_folder(key), "faces", f"{nr:02d}.jpg"), 512)
    return len(have) + 1


def find_faces(key: str, finder=None) -> int:
    """The face crops of every reference picture, found by Claude (`interpreter.find_face`); the crops it had before
    go. Returns how many it found."""
    from PIL import Image
    finder = finder or interpreter.find_face
    found = []
    for p in archetype_pictures(key):
        img = Image.open(p).convert("RGB")
        box = finder(img)
        if box:
            found.append(interpreter.crop_face(img, box))
    if found:
        for p in face_pictures(key):
            with contextlib.suppress(OSError):
                os.remove(p)
        for f in found[:MAX_FACES]:
            add_face(key, f)
    return len(found)


def lora_path(key: str) -> str:
    """#331 stage 2: an archetype's own small model, if it has one (trained elsewhere, kept here privately)."""
    p = os.path.join(archetype_folder(key), "lora.safetensors")
    return p if os.path.isfile(p) else ""


# ---------- #331 style pictures (the owner's, in the config folder): the look, never the content ----------
def styles_dir() -> str:
    return os.path.join(config_dir(), "styles")


def styles() -> list:
    try:
        return sorted(n[:-4] for n in os.listdir(styles_dir()) if re.fullmatch(r"[a-z0-9-]{1,40}\.jpg", n))
    except OSError:
        return []


def style_path(name: str) -> str:
    if not re.fullmatch(r"[a-z0-9-]{1,40}", name or ""):
        raise ValueError("not a style")
    return os.path.join(styles_dir(), name + ".jpg")


def add_style(name: str, source) -> str:
    key = slug(name)
    _private_jpeg(source, style_path(key), 1024)
    return key


def remove_style(name: str) -> bool:
    try:
        os.remove(style_path(slug(name)))
        return True
    except (OSError, ValueError):
        return False


def remove_archetype(key: str) -> bool:
    all_ = archetypes()
    if key not in all_:
        return False
    all_.pop(key)
    _write(os.path.join(config_dir(), "archetypes.json"), all_)
    clear_archetype_pictures(key)
    with contextlib.suppress(OSError):
        os.rmdir(archetype_folder(key))
    return True


def ref_weights(n: int, seed: int) -> list:
    """#327: how much of each reference picture goes into this scene – new for every scene, so the figure is
    recognisable but never the same picture twice."""
    rnd = random.Random(seed)
    return [round(0.3 + rnd.random(), 3) for _ in range(n)]


# influences: an experience, a feeling, a surreal scene or a dynamic – text, optionally with a photo (#327), which acts
# like a memory: it is never shown, the dream grows out of it
KINDS = ("feeling", "scene", "dynamic", "")


def influences() -> list:
    out = []
    for x in _read(os.path.join(config_dir(), "influences.json"), []):
        if isinstance(x, str):                         # #326 kept text only
            x = {"text": x}
        if isinstance(x, dict) and isinstance(x.get("text", ""), str):
            pic = x.get("picture") if re.fullmatch(r"[0-9a-f]{12}", str(x.get("picture") or "")) else ""
            out.append({"text": x.get("text", ""), "kind": x.get("kind") if x.get("kind") in KINDS else "",
                        "picture": pic})
    return out


def memory_path(pid: str) -> str:
    if not re.fullmatch(r"[0-9a-f]{12}", pid or ""):
        raise ValueError("not a memory")
    return os.path.join(config_dir(), "influences", pid + ".jpg")


def add_influence(text: str, picture: str | None = None, kind: str = "") -> int:
    """Kept in the config folder; a photo is copied there (EXIF gone, at most 1536 px) – the source can be deleted."""
    if kind not in KINDS:
        raise ValueError("kind")
    text = (text or "").strip()[:600]
    if not text and not picture:
        raise ValueError("influence")
    pid = ""
    if picture:
        pid = uuid.uuid4().hex[:12]
        _private_jpeg(picture, memory_path(pid), 1536)
    all_ = influences() + [{"text": text, "kind": kind, "picture": pid}]
    _write(os.path.join(config_dir(), "influences.json"), all_)
    return len(all_)


def remove_influence(n: int) -> bool:
    all_ = influences()
    if not 1 <= n <= len(all_):
        return False
    gone = all_.pop(n - 1)
    _write(os.path.join(config_dir(), "influences.json"), all_)
    if gone["picture"]:
        with contextlib.suppress(OSError):
            os.remove(memory_path(gone["picture"]))
    return True


# ---------- writing a scene ----------
RECENT = 4              # the worlds of the last dreams are left out when the service picks one, their symbols named


def recent_dreams(n: int = RECENT) -> list:
    """The last `n` dreams, newest first – the queue's (planned) and the diary's (made): world and symbols."""
    made = [(e.get("at") or "", e) for e in diary.entries()]
    planned = [(s.get("added") or "", s) for s in queue()]
    seen, out = set(), []
    for _, d in sorted(made + planned, key=lambda x: x[0], reverse=True):
        if d.get("id") in seen:
            continue
        seen.add(d.get("id"))
        out.append({"world": d.get("world") or "", "symbols": [str(x) for x in d.get("symbols") or []][:6],
                    "look": d.get("look") or "", "palette": d.get("palette") or "", "lora": d.get("lora") or "",
                    "model": d.get("model") or ""})
    return out[:n]


def fresh_world(worlds, recent: list, rnd=random) -> str:
    """A world none of the recent dreams had – the worlds take turns (all of them when every one was used)."""
    used = {d["world"] for d in recent}
    return rnd.choice([w for w in worlds if w not in used] or list(worlds))


def recent_note(recent: list) -> str:
    """What the interpreter is told of the last dreams: their symbols come back only when today's dream needs them,
    their looks and palettes not at all (#337), nor their style LoRAs (#338)."""
    syms = list(dict.fromkeys(x for d in recent for x in d.get("symbols") or [] if x))
    looks = list(dict.fromkeys(d.get("look") for d in recent if d.get("look")))
    pals = list(dict.fromkeys(d.get("palette") for d in recent if d.get("palette")))
    loras = list(dict.fromkeys(d.get("lora") for d in recent if d.get("lora")))
    out = []
    if syms:
        out.append("The last dreams already showed: " + ", ".join(syms[:16]) + ". Do not bring these back - no plant, "
                   "animal or thing out of habit - unless the impressions of this dream or a playing archetype's signs "
                   "ask for it; find fresh images.")
    if looks or pals:
        out.append("The last dreams were made in the looks " + (", ".join(looks) or "-") + " and the palettes "
                   + (", ".join(pals) or "-") + ": choose others.")
    if loras:
        out.append("The last dreams used the style LoRAs " + ", ".join(loras) + ": choose another one or none.")
    used = [d["model"] for d in recent[:2] if d.get("model")]
    if used:                                           # #339: the models take turns
        out.append("The last dreams' pictures were painted with: " + ", ".join(used) + ".")
    return " ".join(out)


def element_of(world: str, element: str = "") -> str:
    return (element or "").strip() or ELEMENTS.get(world, ELEMENTS["smoke"])


def acts_by_rule(story: str, element: str, who: str = "", climax: str = "", influence: str = "") -> dict:
    """The acts' prompts of a scene of #326's shape (start, action, climax) without a language model."""
    figure = f"{who}, " if who else ""
    dream = f", echoing {influence}" if influence else ""
    return {"title": story[:60],
            "start": f"{figure}{story}{dream}, a surreal dream scene, {element} in the air",
            "action": f"{figure}{story}, surreal and dreamlike, {element} moving around"
                      + (", slow calm gestures, the face calm and clear" if who else ""),
            "climax": climax}


PHOTO_PX = 768          # a memory is sent to Claude at most this large (and never kept there)


def memory_picture(pid: str):
    """The photo of a memory for Claude (a JPEG of at most PHOTO_PX), or None when it is gone."""
    from PIL import Image

    import claude
    try:
        img = Image.open(memory_path(pid)).convert("RGB")
    except (OSError, ValueError):
        return None
    img.thumbnail((PHOTO_PX, PHOTO_PX))
    return claude.Picture(_jpeg(img, 85))


def new_scene(story: str = "", world: str = "", element: str = "", archetype: str = "", influence="",
              climax: str = "", write: bool = False, title: str = "", where: str = "mac", look: str = "",
              secs: float | None = None, figures=(), style: str = "", variants: int | None = None, extra=None,
              way: str = "", lora: str = "", model: str = "", **given) -> tuple:
    """A scene for the queue (and how it was planned: "given", "claude" or "rule"). #331: the dream interpreter plans
    it (interpreter.py: its meaning, look, length, acts, figures and signs) – Claude with `write`, else the rule.
    `influence`: a text or an influence of `influences()` (#327: with a photo the scene first dreams from that memory).
    `archetype`, `figures`: archetypes the owner names – they play. `look`, `secs`, `style`: the owner's wishes.
    #335 `way`: the owner's way for every act (motion, camera, journey) – where it can be made (`ways.fix`).
    #338 `lora`: the owner's style LoRA (a key of `styleloras.available()`, or "none" for none).
    #339 `model`: the owner's model for the dream's new pictures (sdxl, zimage) – where it can paint (`model_of`)."""
    import settings as dream_settings
    if where not in WHERE:
        raise ValueError("where")
    worlds = dream_settings.WORLDS
    recent = recent_dreams()
    world = world or fresh_world(worlds, recent)
    if world not in worlds and world not in ELEMENTS:
        raise ValueError("world")
    known = archetypes()
    named = list(dict.fromkeys(k for k in [archetype, *figures] if k))
    if any(k not in known for k in named):
        raise ValueError("archetype")
    if look and look not in interpreter.LOOKS:
        raise ValueError("look")
    if way and way not in ways.WAYS:
        raise ValueError("way")
    if model and model not in models.STILL_MODELS:
        raise ValueError("model")
    if style and style not in styles():
        raise ValueError("style")
    if lora and lora != "none" and lora not in styleloras.available():
        raise ValueError("lora")
    infl = influence if isinstance(influence, dict) else {"text": influence or "", "kind": "", "picture": ""}
    text = infl["text"]
    own = bool(infl.get("ai") and infl.get("picture"))  # #340: an AI picture without a real person is the start picture
    if not write and not story and not given.get("action") and not text and not infl.get("picture"):
        raise ValueError("story")
    el = element_of(world, element)
    seed = random.randrange(1, 2**31)
    how, raw = "rule", None
    if write:
        if own:
            extra = [*(extra or []), OWN_START]
        elif infl.get("picture") and settings().get("memory_way", "close") == "close":
            extra = [*(extra or []), PHOTO_START]
        note = recent_note(recent)
        if note:
            extra = [*(extra or []), note]
        ask = interpreter.ask_text(story, world, el, COLOURS.get(world, ""), known, named, infl, styles(), look, secs,
                                   extra, zimage=settings()["zimage"])
        pic = memory_picture(infl["picture"]) if infl.get("picture") else None
        raw = interpreter.interpret(ask, pic)
        how = "claude" if raw else "rule"
    if raw is None:
        if not story and not given.get("action") and not text and not infl.get("picture"):
            raise ValueError("story")
        raw = interpreter.plan_by_rule(story or given.get("action") or "a remembered moment, half forgotten", el,
                                       named, known, look, secs, text, seed,
                                       avoid={x for d in recent for x in (d.get("look"), d.get("palette"), d.get("lora"))
                                              if x},
                                       models_=[d.get("model") or "sdxl" for d in recent] if settings()["zimage"]
                                       else None)
    plan = interpreter.normalise(raw, world, known, look, secs)
    have = {f["archetype"] for f in plan["figures"]}
    for k in named:                                    # who the owner named plays, whatever the plan said
        if k not in have and len(plan["figures"]) < 2:
            plan["figures"].append({"archetype": k, "part": "full"})
    plan = interpreter.normalise(plan, world, known, look, secs)
    if lora:                                           # #338: the owner's style LoRA, or none
        plan.update(interpreter.lora_of({"lora": "" if lora == "none" else lora}))
    if given.get("start") is not None and given["start"].strip():
        plan["start"], how = given["start"].strip()[:600], ("given" if how == "rule" else how)
    if given.get("action") is not None and given["action"].strip():
        plan["acts"][0]["prompt"], how = given["action"].strip()[:600], ("given" if how == "rule" else how)
        if how == "given":                             # an action given by hand is 5 s, as it always was
            plan["acts"][0]["frames"] = interpreter.ACT_FRAMES[5.0]
    if climax and len(plan["acts"]) < interpreter.MAX_ACTS:
        plan["acts"].append({"prompt": climax.strip()[:600], "frames": interpreter.ACT_FRAMES[2.5],
                             "look": plan["acts"][-1]["look"], "way": "motion", "move": ""})
        how = "given" if how == "rule" else how
    if style:
        plan["style"] = style
    elif plan["style"] not in styles():
        plan["style"] = ""
    plan["model"] = interpreter.model_of((model or plan.get("model")) if settings()["zimage"] else "sdxl",
                                         plan["figures"], plan["style"])    # #339: figures and a style picture: SDXL
    acts = plan["acts"]
    if not way and given.get("action") is not None and given["action"].strip():
        acts[0].update(way="motion", move="")          # #335: an action given by the owner is acted, not looked at
    for k, a in enumerate(acts):                       # #335: the gate again – a climax may have come after a journey
        a["way"], a["move"] = ways.fix(way or a.get("way"), a.get("move") or ("in" if way == "camera" else ""), k,
                                       bool(plan["figures"]), k == len(acts) - 1)
    if not way:                                        # mostly moving pictures, video acts long enough to move
        interpreter.lively(acts)
    held = sum(a["frames"] for a in acts) * interpreter.CAMERA_SHARE
    if (not way and plan["figures"] and len(acts) > 1 and not any(a["way"] == "camera" for a in acts)
            and acts[0]["way"] == "motion" and acts[0]["frames"] <= held):
        acts[0].update(way="camera", move="in")        # a face is held calmly once before the video model moves it –
                                                       # only a short act: the camera is never a dream's main part
    for a in acts:                                     # the video model makes at most MOTION_FRAMES at once
        if a["way"] == "motion":
            a["frames"] = min(int(a["frames"]), interpreter.MOTION_FRAMES)
    if infl.get("picture") and not own and settings().get("memory_way", "close") == "close":
        for a in [plan, *acts]:                        # a photo painted over closely is always visibly painted
            if interpreter.look_of(a["look"]).get("real"):
                a["look"] = PHOTO_LOOK
    first = plan["figures"][0]["archetype"] if plan["figures"] else ""
    scene = {"id": uuid.uuid4().hex[:8], "v": 2, "title": (title or plan["title"] or story or text)[:80],
             "world": world, "element": el, "archetype": first, "influence": text[:600], "kind": infl.get("kind", ""),
             "memory": infl.get("picture", ""), "own_start": own, "meaning": plan["meaning"], "look": plan["look"],
             "start": plan["start"], "acts": acts, "figures": plan["figures"], "sign": plan["sign"],
             "style": plan["style"], "variants": int(variants or settings()["variants"]),
             "palette": plan.get("palette", ""), "lora": plan.get("lora", ""),
             "lora_strength": plan.get("lora_strength", 0.0), "model": plan["model"],
             "grade": interpreter.vary_grade(interpreter.look_of(plan["look"])["grade"], random.Random(seed)),
             "action": acts[0]["prompt"], "climax": acts[1]["prompt"] if len(acts) > 1 else "",
             "secs": interpreter.secs_of(acts), "seed": seed, "state": "waiting", "where": where,
             "symbols": plan.get("symbols") or [], "feeling": plan.get("feeling") or "", "story": story[:400],
             "added": time.strftime("%Y-%m-%dT%H:%M:%S")}
    return scene, how


# ---------- #332: the impressions of the day, their reading and the dream memory ----------
def add_impression(text: str, picture: str | None = None, kind: str = "", ai: bool = False) -> dict:
    """An impression of the owner's day, kept at once as given; a photo is copied like a memory's (no EXIF).
    #340 `ai`: an AI-made picture without a real person – the dream may begin with it as it is (`own_start`)."""
    if kind not in KINDS:
        raise ValueError("kind")
    if not (text or "").strip() and not picture:
        raise ValueError("impression")
    pid = ""
    if picture:
        pid = uuid.uuid4().hex[:12]
        _private_jpeg(picture, memory_path(pid), 1536)
    return diary.add_impression(text, kind, pid, ai=bool(ai and pid))


def remove_impression(iid: str) -> bool:
    gone = diary.remove_impression(iid)
    if gone and gone["picture"]:
        with contextlib.suppress(OSError, ValueError):
            os.remove(memory_path(gone["picture"]))
    return gone is not None


def read_impressions(write: bool = True) -> dict | None:
    """The pending impressions read together (Claude with `write`, else the rule) – None when nothing is pending."""
    return diary.read(archetypes(), memory_picture if write else None, None if write else (lambda *a: None))


FIGURE_CHANCE = 0.25    # how often a dream of the day may bring a known face though no impression names one


def dream_of_the_day(write: bool = True, world: str = "", look: str = "", secs: float | None = None,
                     where: str = "mac", variants: int | None = None, style: str = "", figures=(),
                     way: str = "", lora: str = "", model: str = "") -> tuple:
    """`add --write` without a story: the impressions since the last dream are read together first (the reading stays
    beside them), the dream is planned from that reading and the dream memory; without new impressions from the latest
    unused reading, else from the memory alone. Raises ValueError("nothing") when there is nothing to dream from."""
    r = read_impressions(write) or diary.unused()
    lines = diary.digest()
    if r is None and not lines:
        raise ValueError("nothing")
    known = archetypes()
    extra = []
    infl: dict = {"text": "", "kind": "", "picture": ""}
    if r is None:
        story = ""
        extra.append("No new impressions: dream from the memory - let something that mattered return, transformed.")
    else:
        story = r["story"]
        if r["meaning"]:
            extra.append(f"The reading of the day: {r['meaning']}")
        given = {x["id"]: x for x in diary.impressions()}
        said = [given[i]["text"] for i in r.get("impressions") or [] if i in given and given[i].get("text")]
        if said:                                       # the impressions weigh most: Claude reads them as given
            extra.append("The day's impressions as given - the dream is made mainly of them:\n" +
                         "\n".join(f"- {t[:300]}" for t in said))
        motifs = [c["motif"] for c in r.get("carried") or [] if c.get("motif")] or r["motifs"]
        if motifs:                                     # the impressions stay recognisable in the dream
            extra.append("Motifs from the day's impressions - they are the dream's main symbols: the start picture "
                         "shows them large and clearly, and every act shows at least one of them: " + ", ".join(motifs))
        if r["memory"]:
            imp = next((x for x in diary.impressions() if x["id"] == r["memory"]), None)
            if imp and imp["picture"]:
                infl = {"text": imp["text"], "kind": imp["kind"], "picture": imp["picture"], "ai": imp.get("ai", False)}
        if not r["archetypes"]:
            faces = [k for k in known if face_pictures(k)]
            if faces and random.random() < FIGURE_CHANCE:  # now and then a known face, recognisable
                extra.append("This dream may bring ONE known archetype if one fits the day (with a recognisable face: "
                             + ", ".join(faces) + "); it then plays large and clear.")
            else:
                extra.append("This dream has no archetype: only places, things, moods, transformations.")
    extra += ["Dream memory (earlier dreams, most present first; it adds only a little - what mattered may return "
              "transformed, never copied):", *(lines or ["(empty)"])]
    who = [k for k in (list(figures) or (r["archetypes"] if r else [])) if k in known][:2]
    scene, how = new_scene(story, world, archetype=who[0] if who else "", figures=who[1:], influence=infl,
                           write=write, where=where, look=look, secs=secs, style=style, variants=variants,
                           extra=extra, way=way, lora=lora, model=model)
    if r is not None:
        scene.update(reading=r["id"], impressions=list(r["impressions"]), story=r["story"],
                     symbols=list(dict.fromkeys([*(r.get("carried") and [c["motif"] for c in r["carried"]] or []),
                                                 *(scene.get("symbols") or [])]))[:6])
        cont = r.get("continues") or ""
        if cont and os.path.isfile(diary.last_frame(cont)):
            scene.update(continues=cont, memory="")            # it goes on from there, not from a photo
        diary.used(r["id"], scene["id"])
    return scene, how


# ---------- the queue ----------
def queue() -> list:
    return [s for s in _read(_file("queue.json"), []) if isinstance(s, dict) and s.get("state") in STATES]


def _save_queue(q: list) -> None:
    done = [s for s in q if s["state"] == "done"]
    if len(done) > KEEP_DONE:
        drop = {s["id"] for s in done[:len(done) - KEEP_DONE]}
        q = [s for s in q if s["id"] not in drop]
    _write(_file("queue.json"), q)


def enqueue(scene: dict, first: bool = False) -> None:
    with _locked():
        q = queue()
        if first:
            at = next((i for i, s in enumerate(q) if s["state"] == "waiting"), len(q))
            q.insert(at, scene)
        else:
            q.append(scene)
        _save_queue(q)


def change(sid: str, fn) -> dict | None:
    """fn(scene) changes one scene in place (under the lock); returns it, or None when it is not there."""
    with _locked():
        q = queue()
        s = next((x for x in q if x["id"] == sid), None)
        if s is not None:
            fn(s)
            _save_queue(q)
        return s


def remove(sid: str) -> bool:
    with _locked():
        q = queue()
        left = [s for s in q if s["id"] != sid]
        if len(left) == len(q):
            return False
        _save_queue(left)
    return True                                        # its folder: the service tidies it once its worker has ended


def tidy(keep: str | None = None) -> None:
    """The folders of scenes no longer in the queue (removed, done) go – never the one under way."""
    root = os.path.join(state_dir(), "scenes")
    ids = {s["id"] for s in queue() if s["state"] in ("waiting", "failed")}   # a failed one keeps its acts for a retry
    with contextlib.suppress(OSError):
        for name in os.listdir(root):
            if name not in ids and name != keep:
                shutil.rmtree(os.path.join(root, name), ignore_errors=True)


def move(sid: str, pos: int) -> bool:
    """To place pos (1 = next) among the waiting scenes."""
    with _locked():
        q = queue()
        s = next((x for x in q if x["id"] == sid), None)
        if s is None or s["state"] != "waiting":
            return False
        q.remove(s)
        waiting = [i for i, x in enumerate(q) if x["state"] == "waiting"]
        at = waiting[pos - 1] if 1 <= pos <= len(waiting) else (waiting[-1] + 1 if waiting else len(q))
        q.insert(at, s)
        _save_queue(q)
    return True


def retry(sid: str) -> bool:
    """A failed scene waits again, with a clean count of the worker's ends (a done one stays done)."""
    def again(s):
        if s["state"] == "failed":
            s["state"] = "waiting"
            s.pop("error", None)
            s.pop("crashes", None)
    s = change(sid, again)
    return s is not None and s["state"] == "waiting"


WHERE = ("mac", "runpod")      # #319: where a scene is made – this Mac (the service) or the clip pod (subconscious_cloud.py)


# #333 (owner 2026-12-05): a scene for RunPod gets its start picture on this Mac first – the memory, the variants,
# Claude's pick and the faces need Claude and are cheap here; only the video (the acts, the finish) is paid for on the pod
STILL_PARTS = ("portrait", "memory", "start", "pick", "faces")


def still_part(scene: dict, part: str) -> bool:
    """A part this Mac makes before a scene goes to RunPod (#333); #339: a Z-Image dream's new act pictures too."""
    return part in STILL_PARTS or (part.startswith("shot-") and zimage_planned(scene))


def needs_pod(s: dict) -> bool:
    """#335: only the video model is worth a pod – a dream of camera moves and journeys is made on this Mac whole."""
    return any(a["way"] == "motion" for a in acts_of(s))


def still_first(s: dict) -> bool:
    """A scene for RunPod whose start picture this Mac has not painted yet."""
    return s.get("where") == "runpod" and not s.get("still") and needs_pod(s)


def here(s: dict) -> bool:
    """Whether this Mac's service works on the scene: all of it, or the start picture of a scene for RunPod (#333);
    after that it waits for `dream-subconscious cloud run`. #335: a scene for RunPod without motion stays here."""
    return s.get("where", "mac") == "mac" or still_first(s) or not needs_pod(s)


def waiting_here(q: list) -> list:
    return [s for s in q if s["state"] == "waiting" and here(s)]


def next_scene() -> dict | None:
    return next(iter(waiting_here(queue())), None)


def place(sid: str, where: str) -> bool:
    """A waiting or failed scene moves to the Mac or to RunPod."""
    if where not in WHERE:
        raise ValueError("where")
    s = change(sid, lambda x: x.update(where=where) if x["state"] in ("waiting", "failed") else None)
    return s is not None and s["state"] in ("waiting", "failed") and s.get("where") == where


# ---------- how long ----------
def parts_of(scene: dict) -> list:
    """(part, steps, seconds per step) in the order the worker makes them."""
    out, v2 = [], scene.get("v") == 2
    if not v2 and scene.get("archetype") and not archetype_pictures(scene["archetype"]):
        out.append(("portrait", 35, STILL_S / 35))
    close = close_to_photo(scene)
    if scene.get("memory") and not close and not own_start(scene):
        out.append(("memory", STEPS, step_s(MEMORY_FRAMES)))
    if v2 and own_start(scene):
        out.append(("start", 1, 1.0))                  # #340: the owner's AI picture, only fitted to the shape
    elif v2 and scene.get("continues"):
        out.append(("start", 35, RESTYLE_S / 35))          # #332: on from an earlier dream's last picture
    elif v2:
        n, rf = max(1, int(scene.get("variants") or 1)), real_first(scene) and not close
        per = 70 if rf else 35
        each = RESTYLE_S if close else STILL_S + (RESTYLE_S if rf else 0)
        if zimage_planned(scene) and not scene.get("memory") and not scene.get("style"):
            per, each = still_steps(scene), ZIMAGE_S   # #339: from a memory or with a style picture SDXL paints
        out.append(("start", n * per, each / per))   # every variant
        if n > 1 or any(scene.get("symbols") or []):   # with symbols even one variant is looked at
            out.append(("pick", 1, PICK_S))
        k = sum(1 for f in scene.get("figures") or [] if f.get("archetype") in archetypes()
                and face_pictures(f["archetype"]))
        if k:
            out.append(("faces", 40 * k, FACE_S / 40))
    else:
        out.append(("start", 35, STILL_S / 35))
    changes = turns(scene)
    new = shots(scene)
    for a in acts_of(scene):
        if a["name"] in changes:
            out.append(("turn-" + a["name"], 35, RESTYLE_S / 35))
        if a["name"] in new:
            m = still_steps(scene)
            out.append(("shot-" + a["name"], m, (ZIMAGE_S if zimage_planned(scene) else STILL_S) / m))
        out.append(act_part(a))
    if v2:
        out.append(("finish", 1, FINISH_S))
    out.append(("join", 1, JOIN_S))
    if still_first(scene):                          # #333: here only the start picture, the rest on the pod
        out = [p for p in out if still_part(scene, p[0])]
    return out


def act_part(a: dict) -> tuple:
    """#335: (part, steps, seconds per step) of one act, by the way it is made."""
    if a.get("way") == "camera":
        return a["name"], 1, ways.CAMERA_S
    if a.get("way") == "journey":
        n = ways.journey_keys(a["frames"])                                   # its keys + its goal (SDXL)
        return a["name"], n + 1, (n * ways.JOURNEY_KEY_S + STILL_S) / (n + 1)
    return a["name"], STEPS, step_s(a["frames"])


MOVE_NAMES = {"in": lambda: i18n.t("inwards"), "out": lambda: i18n.t("outwards"), "left": lambda: i18n.t("to the left"),
              "right": lambda: i18n.t("to the right"), "up": lambda: i18n.t("upwards"), "down": lambda: i18n.t("downwards"),
              "drift": lambda: i18n.t("drifting")}


def ways_line(scene: dict) -> str:
    """#335: how each act is made, for the owner: "5 s motion · 2.5 s journey" (a camera act with its move)."""
    names = {"motion": i18n.t("video motion"), "camera": i18n.t("camera move"), "journey": i18n.t("dream journey")}
    out = []
    for a in acts_of(scene):
        what = names.get(a["way"], a["way"])
        if a["way"] == "camera" and a["move"]:
            what += f" {MOVE_NAMES[a['move']]()}" if a["move"] in MOVE_NAMES else ""
        into = {"cut": i18n.t("hard cut"), "fade": i18n.t("crossfade")}.get(a["into"])
        out.append((f"{into} → " if into else "") + f"{round(a['frames'] / FPS, 1):g} s {what}")
    return " · ".join(out)


def _fixed(scene: dict) -> set:
    """#335: the acts whose time is an estimate of their own (camera, journey): the speed learned from the video model
    and the pictures is not theirs."""
    return {a["name"] for a in acts_of(scene) if a["way"] != "motion"}


def estimate_s(scene: dict, speed: float = 1.0) -> float:
    fixed = _fixed(scene)
    return sum(n * s * (1.0 if part in fixed else speed) for part, n, s in parts_of(scene))


def speed() -> float:
    """How this Mac compares to the measured one (1.0 = as measured), learned from the steps made."""
    v = _read(_file("speed.json"), {}).get("factor", 1.0)
    return min(5.0, max(0.2, float(v))) if isinstance(v, (int, float)) else 1.0


def learn_speed(observed: float, expected: float) -> None:
    if observed > 0 and expected > 0:
        f = speed() * 0.7 + (observed / expected) * 0.3
        _write(_file("speed.json"), {"factor": round(f, 3)})


def remaining_s(scene: dict, prog: dict, factor: float) -> float:
    """What is left of a scene: the part under way from its own pace, the rest from the estimate."""
    left, seen = 0.0, False
    done, fixed = set(prog.get("done", [])), _fixed(scene)
    for part, n, s in parts_of(scene):
        if part in done:
            continue
        f = 1.0 if part in fixed else factor
        if part == prog.get("part") and not seen:
            seen = True
            rate = prog.get("rate") or s * f
            left += max(0, n - int(prog.get("step", 0))) * rate
        else:
            left += n * s * f
    return left


def progress_of(scene: dict, prog: dict, factor: float) -> float:
    total = estimate_s(scene, factor)
    return 0.0 if total <= 0 else max(0.0, min(1.0, 1 - remaining_s(scene, prog, factor) / total))


# ---------- the Mac (every probe replaceable) ----------
class Probes:
    """What the service asks the Mac. None = cannot tell (the service then stays on the safe side)."""

    def on_mains(self) -> bool | None:
        out = _run(["pmset", "-g", "ps"])
        if "AC Power" in out:
            return True
        if "Battery Power" in out:
            return False
        return None

    def idle_s(self) -> float | None:
        m = re.search(r'"HIDIdleTime"\s*=\s*(\d+)', _run(["ioreg", "-c", "IOHIDSystem", "-d", "4", "-k", "HIDIdleTime"]))
        return int(m[1]) / 1e9 if m else None

    def dream_runs(self) -> bool:
        port = int(os.environ.get("DREAM_PORT") or 7860)
        with socket.socket() as s:
            s.settimeout(0.3)
            if s.connect_ex(("127.0.0.1", port)) == 0:
                return True
        with contextlib.suppress(Exception):           # Dream loading, before it listens
            import psutil
            for p in psutil.process_iter(["cmdline"]):
                cmd = " ".join(p.info.get("cmdline") or [])
                if "uvicorn" in cmd and "server:app" in cmd:
                    return True
        return False

    def free_gb(self) -> float | None:
        try:
            import psutil
            return psutil.virtual_memory().available / 1e9
        except Exception:
            return None

    def now(self) -> datetime.datetime:
        return datetime.datetime.now()


def _run(cmd: list) -> str:
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=5).stdout
    except (OSError, subprocess.SubprocessError):
        return ""


def yielded(now: float | None = None) -> bool:
    try:
        return (now or time.time()) - os.path.getmtime(_file("yield")) < YIELD_S
    except OSError:
        return False


# ---------- what to do now ----------
def decide(c: dict) -> tuple:
    """(action, why) from what the service sees – pure. c: mode, work (a scene is waiting or under way), worker
    ("none" | "running" | "frozen"), frozen_s, mains (True/False/None), dream, idle_s (None = unknown), night,
    free_gb (None = unknown), and the settings. action: "none" | "start" | "freeze" | "thaw" | "stop"."""
    w = c["worker"]

    def halt(why):
        return ("stop" if w != "none" else "none"), why

    if c["dream"]:
        return halt("dream")
    if c["mains"] is not True:
        return halt("battery" if c["mains"] is False else "power")
    if c["mode"] == "stop":
        return halt("stopped")
    if not c["work"]:
        return halt("empty")
    free, low = c.get("free_gb"), c["low_gb"]
    long_frozen = c.get("frozen_s", 0) > c["freeze_max_min"] * 60
    tight = free is not None and free < low

    def hold(why):
        if w == "running":
            return "freeze", why
        if w == "frozen" and (long_frozen or tight):
            return "stop", "memory" if tight else "long"
        return "none", why

    if c["mode"] == "pause":
        return hold("paused")
    idle = c.get("idle_s")
    allowed = c["mode"] == "now" or c["night"] or (idle is not None and idle >= c["idle_min"] * 60)
    if not allowed:
        return hold("busy")
    if w == "running" and tight:
        return "stop", "memory"
    if w == "frozen":
        return "thaw", "working"
    if w == "running":
        return "none", "working"
    if free is not None and free < c["need_gb"]:
        return "none", "memory"
    return "start", "working"


def plan_due(c: dict, oldest_s: float | None, resting: bool = False) -> bool:
    """#334: whether the service plans a dream itself now – pure. Only while it would also be allowed to compute (so
    Claude is never paid for a dream that is not made), only with nothing waiting or under way here, and only once the
    oldest waiting impression has gathered company for `gather_h` hours."""
    if not c.get("auto_dream") or resting or oldest_s is None or oldest_s < c["gather_h"] * 3600:
        return False
    if c["work"] or c["worker"] != "none" or c["dream"] or c["mains"] is not True or c["mode"] not in ("auto", "now"):
        return False
    idle = c.get("idle_s")
    return c["mode"] == "now" or c["night"] or (idle is not None and idle >= c["idle_min"] * 60)


def oldest_waiting_s(now: float | None = None) -> float | None:
    """How long the oldest impression not yet read has waited (seconds), or None."""
    waiting = diary.pending()
    if not waiting:
        return None
    try:
        t = min(datetime.datetime.fromisoformat(x["at"]) for x in waiting)
    except ValueError:
        return None
    return max(0.0, (now or time.time()) - t.timestamp())


# ---------- what was done while nobody looked (#326) ----------
def ledger() -> dict:
    """What the service has done so far, kept across its restarts: seconds computed, steps, clips and the last ones."""
    return _read(_file("ledger.json"), {})


def record(led: dict, now: float, run_s: float = 0.0, steps: int = 0, clip: str | None = None) -> dict:
    """The ledger with what just happened added – pure."""
    led = {"since": now, "run_s": 0.0, "steps": 0, "clips": 0, **led}
    led["run_s"] = round(float(led["run_s"]) + max(0.0, run_s), 1)
    if steps > 0:
        led["steps"] = int(led["steps"]) + steps
        led["step_at"] = now
    if clip is not None:
        led["clips"] = int(led["clips"]) + 1
        led["clip"] = {"title": clip, "at": now}
    return led


def steps_between(before: tuple | None, after: tuple | None) -> int:
    """Steps done between two looks at (scene, part, step): the step count within a part, a new part from its start."""
    if not after or not after[2]:
        return 0
    if before and before[:2] == after[:2]:
        return max(0, after[2] - before[2])
    return after[2]


def saw(now: float | None = None) -> None:
    """The owner looked (the menu bar's menu closed): the next summary counts from here."""
    led = ledger()
    _write(_file("seen.json"), {"t": round(now or time.time(), 1), "run_s": led.get("run_s", 0.0),
                                "steps": led.get("steps", 0), "clips": led.get("clips", 0)})


def _clock(t: float, now: float) -> str:
    lt, ln = time.localtime(t), time.localtime(now)
    return time.strftime("%H:%M" if lt[:3] == ln[:3] else "%d.%m. %H:%M", lt)


def summary(led: dict, seen: dict, now: float) -> str | None:
    """The menu's first line: what was computed since the owner last looked (or since the ledger began)."""
    if not led:
        return None
    base = seen if seen.get("t") else {"t": led.get("since", now), "run_s": 0.0, "steps": 0, "clips": 0}
    run = float(led.get("run_s", 0)) - float(base.get("run_s", 0))
    steps = int(led.get("steps", 0)) - int(base.get("steps", 0))
    clips = int(led.get("clips", 0)) - int(base.get("clips", 0))
    t = _clock(float(base["t"]), now)
    if run < 60 and steps <= 0 and clips <= 0:
        return i18n.t("Since {t}: nothing computed", t=t)
    line = i18n.t("Since {t}: {run} computed, +{n} steps", t=t, run=_dur(run), n=max(0, steps))
    if clips > 0:
        line += " · " + (i18n.t("1 clip done") if clips == 1 else i18n.t("{n} clips done", n=clips))
    if led.get("step_at"):
        line += " · " + i18n.t("last {t}", t=_clock(float(led["step_at"]), now))
    return line


def clip_news(before: int, led: dict) -> str | None:
    """The notification when clips were finished since the bar last looked (before: the clips it knew of)."""
    n = int(led.get("clips", 0)) - before
    if n <= 0:
        return None
    title = (led.get("clip") or {}).get("title", "")
    return i18n.t("New clip in the library: “{title}”", title=title) if n == 1 else \
        i18n.t("{n} new clips in the library, the last: “{title}”", n=n, title=title)


# ---------- the service ----------
class Service:
    """`serve`: one look every TICK_S – starts, freezes, thaws and stops the worker (a process of its own)."""

    def __init__(self, probes: Probes | None = None, spawn=None, kill=None, plan=None):
        self.probes = probes or Probes()
        self.spawn = spawn or self._spawn
        self.kill = kill or os.kill
        self.proc = None
        self.scene = None
        self.frozen_at = None
        self.stopping = False
        self.rest_until = 0.0
        self.why = ""
        self.caffeinate = None
        self.looked, self.pos = None, None          # #326: the last look's time and (scene, part, step), for the ledger
        self.planner, self.plan_rest = None, 0.0     # #334: the process that plans a dream, and when to try again
        self.plan = plan or self._plan
        self.book = Book()                           # #340: the dream book, kept running beside the service

    def _spawn(self, sid: str):
        proc = subprocess.Popen([sys.executable, os.path.join(HERE, "subconscious.py"), "work", sid], cwd=HERE,
                                stdin=subprocess.DEVNULL, start_new_session=True)
        if sys.platform == "darwin":                  # the Mac stays awake while a scene is made (not the display)
            with contextlib.suppress(OSError):
                self.caffeinate = subprocess.Popen(["caffeinate", "-i", "-w", str(proc.pid)],
                                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return proc

    def _plan(self):
        """#334: a dream is planned by a process of its own (Claude may take a minute or two – the service keeps looking)."""
        return subprocess.Popen([sys.executable, os.path.join(HERE, "subconscious.py"), "dream", "--auto"], cwd=HERE,
                                stdin=subprocess.DEVNULL, start_new_session=True)

    def planning(self, c: dict) -> bool:
        """Starts or watches the planning of a dream; True while it runs."""
        if self.planner is not None:
            rc = self.planner.poll()
            if rc is None:
                return True
            self.planner = None
            if rc != 0:
                self.plan_rest = time.time() + PLAN_REST_S
                print(f"subconscious: planning a dream ended with {rc} – next try in an hour", flush=True)
            return False
        if plan_due(c, oldest_waiting_s(), time.time() < self.plan_rest):
            self.planner = self.plan()
            print("subconscious: planning a dream from the impressions", flush=True)
            return True
        return False

    def worker(self) -> str:
        if self.proc is None:
            return "none"
        return "frozen" if self.frozen_at is not None else "running"

    def look(self) -> dict:
        p, s = self.probes, settings()
        when = p.now()
        try:
            night = in_window(s["night"], when)
        except ValueError:
            night = False
        q = queue()
        under_way = self.scene is not None and any(x["id"] == self.scene for x in q)
        return {"mode": mode(), "work": under_way or bool(waiting_here(q)),
                "worker": self.worker(), "frozen_s": time.time() - self.frozen_at if self.frozen_at else 0,
                "mains": p.on_mains(), "dream": yielded() or p.dream_runs(), "idle_s": p.idle_s(), "night": night,
                "free_gb": p.free_gb(), **s}

    def tick(self) -> tuple:
        self.reap()
        if self.proc is not None and not any(x["id"] == self.scene for x in queue()):
            self.stop()                                # removed while under way
            self.scene = None
        tidy(self.scene)
        c = self.look()
        action, why = decide(c)
        if action == "none" and why == "empty" and self.planning(c):
            why = "planning"                           # #334: the dream is being planned (it is queued when done)
        if action == "start" and time.time() < self.rest_until:
            action, why = "none", "rest"
        if action == "start":
            self.start()
        elif action == "freeze":
            self.freeze()
        elif action == "thaw":
            self.thaw()
        elif action == "stop":
            self.stop()
        if c["mode"] == "now" and not c["work"] and why != "planning":
            set_mode("auto")                           # "Start" lasts until the queue is empty
        with contextlib.suppress(Exception):           # #333: the batch order starts a RunPod batch by itself
            import subconscious_cloud
            subconscious_cloud.tick()
        self.why = why
        self.tell(c)
        return action, why

    def start(self):
        s = next_scene()
        if s is None:
            return
        self.scene, self.stopping, self.frozen_at = s["id"], False, None
        os.makedirs(scene_dir(s["id"]), mode=0o700, exist_ok=True)
        self.proc = self.spawn(s["id"])
        print(f"subconscious: scene {s['id']} started", flush=True)

    def freeze(self):
        if self.proc is not None and self.frozen_at is None:
            self.kill(self.proc.pid, signal.SIGSTOP)
            self.frozen_at = time.time()

    def thaw(self):
        if self.proc is not None and self.frozen_at is not None:
            self.kill(self.proc.pid, signal.SIGCONT)
            self.frozen_at = None

    def stop(self):
        """The worker ends at once (SIGKILL frees the memory now; every finished step is on disk already)."""
        if self.proc is None:
            return
        self.stopping = True
        with contextlib.suppress(OSError):
            self.kill(self.proc.pid, signal.SIGKILL)
        with contextlib.suppress(Exception):
            self.proc.wait(timeout=10)
        self.reap()

    def reap(self):
        if self.proc is None or self.proc.poll() is None:
            return
        rc, sid = self.proc.returncode, self.scene
        stopped = self.stopping or (rc == -signal.SIGKILL and yielded())   # ours or dream.sh's – not the system's
        self.proc, self.frozen_at, self.stopping = None, None, False
        if self.caffeinate is not None:
            with contextlib.suppress(Exception):
                self.caffeinate.terminate()
            self.caffeinate = None
        prog = _read(os.path.join(scene_dir(sid), "progress.json"), {}) if sid else {}
        if rc == 0 and prog.get("clip"):
            done = change(sid, lambda s: s.update(state="done", clip=prog["clip"], made=time.strftime("%Y-%m-%dT%H:%M:%S")))
            _write(_file("ledger.json"), record(ledger(), time.time(), clip=(done or {}).get("title", "")))
            with contextlib.suppress(OSError):
                shutil.rmtree(scene_dir(sid))
            self.scene = None
            print(f"subconscious: scene {sid} done → {prog['clip']}", flush=True)
        elif rc == 0 and prog.get("still"):          # #333: the start picture for RunPod (its folder is kept)
            change(sid, lambda s: s.update(still=True))
            self.scene = None
            print(f"subconscious: start picture of {sid} ready for RunPod", flush=True)
        elif rc == 2:
            change(sid, lambda s: s.update(state="failed", error=str(prog.get("error", ""))[:300]))
            self.scene = None
            print(f"subconscious: scene {sid} failed: {prog.get('error', '')}", flush=True)
        elif not stopped:                              # died by itself (the system, the GPU, the network): again later
            def count(s):
                s["crashes"] = int(s.get("crashes", 0)) + 1
                if s["crashes"] >= CRASHES:
                    s.update(state="failed", error=f"the worker ended {s['crashes']} times (code {rc}): "
                                                   f"{prog.get('error', '')}"[:300])
            s = change(sid, count)
            if s is None or s["state"] == "failed":
                self.scene = None
            self.rest_until = time.time() + 60
            print(f"subconscious: worker of {sid} ended with {rc}", flush=True)

    def tell(self, c: dict):
        st = {"service": os.getpid(), "updated": round(time.time(), 1), "mode": c["mode"], "why": self.why,
              "worker": self.worker(), "pid": self.proc.pid if self.proc is not None else None,
              "waiting": len(waiting_here(queue())), "night": c["night"],
              "free_gb": round(c["free_gb"], 1) if c.get("free_gb") is not None else None, "scene": None}
        if self.scene:
            s = next((x for x in queue() if x["id"] == self.scene), None)
            prog = _read(os.path.join(scene_dir(self.scene), "progress.json"), {})
            if s:
                f = speed()
                names = [p for p, _, _ in parts_of(s)]
                st["scene"] = {"id": s["id"], "title": s["title"], "part": prog.get("part", names[0]),
                               "step": prog.get("step", 0), "steps": prog.get("steps", 0),
                               "nr": names.index(prog["part"]) + 1 if prog.get("part") in names else 1,
                               "parts": len(names), "progress": round(progress_of(s, prog, f), 3),
                               "left_s": round(remaining_s(s, prog, f))}
        self.count(st)
        _write(_file("status.json"), st)

    def count(self, st: dict):
        """#326: the time the worker computed (not frozen) and the steps it made since the last look into the ledger."""
        now, sc = time.time(), st.get("scene")
        pos = (sc["id"], sc["part"], int(sc.get("step") or 0)) if sc else None
        run = min(now - self.looked, 10 * TICK_S) if self.looked and st["worker"] == "running" else 0.0
        steps = steps_between(self.pos, pos) if self.pos is not None else 0
        self.looked, self.pos = now, pos
        if run or steps:
            _write(_file("ledger.json"), record(ledger(), now, run_s=run, steps=steps))

    def serve(self):
        print("subconscious: on", flush=True)
        old = _read(_file("status.json"), {}).get("pid")
        if old and kill_worker(int(old)):             # a worker left by a service that ended: it starts again cleanly
            print(f"subconscious: ended the worker {old} left behind", flush=True)
        signal.signal(signal.SIGTERM, lambda *a: (self.stop(), self.book.stop(), sys.exit(0)))
        while True:
            try:
                self.tick()
                self.book.keep(book_port())
            except Exception as e:                    # never ends the service
                print(f"subconscious: {e!r}", flush=True)
            time.sleep(TICK_S)


class Book:
    """#340: the dream book (dreambook.py) – a private page of every dream on 127.0.0.1, started and kept by the
    service: started again when it ends (after a pause if it ended at once, e.g. its port is taken), ended with it.
    It needs no GPU; it runs niced."""
    QUICK_S, PAUSE_S = 30.0, 120.0

    def __init__(self, spawn=None, clock=time.time):
        self.spawn = spawn or self._spawn
        self.clock = clock
        self.proc, self.port, self.started, self.wait_until = None, 0, 0.0, 0.0

    @staticmethod
    def _spawn(port: int):
        env = {**os.environ, "DREAM_SERVICE_CMD": os.path.join(HERE, "dream-subconscious")}
        return subprocess.Popen(["nice", "-n", "10", sys.executable, os.path.join(HERE, "dreambook.py"),
                                 "--port", str(port)], env=env, stdin=subprocess.DEVNULL, start_new_session=True)

    def running(self) -> bool:
        return self.proc is not None and self.proc.poll() is None

    def keep(self, port: int) -> None:
        if port != self.port:                          # off, or another port: the old one ends
            self.stop()
            self.port, self.wait_until = port, 0.0
        if not port or self.running():
            return
        now = self.clock()
        if self.proc is not None:                      # it ended
            self.proc = None
            if now - self.started < self.QUICK_S:
                self.wait_until = now + self.PAUSE_S
                print(f"subconscious: the dream book ended at once – again in {int(self.PAUSE_S)} s", flush=True)
        if now < self.wait_until:
            return
        self.proc, self.started = self.spawn(port), now

    def stop(self) -> None:
        if self.running():
            with contextlib.suppress(OSError):
                self.proc.terminate()
            with contextlib.suppress(Exception):
                self.proc.wait(timeout=5)
        self.proc = None


def book_url() -> str:
    port = book_port()
    return f"http://127.0.0.1:{port}/?start" if port else ""


def open_book() -> bool:
    url = book_url()
    if url:
        subprocess.Popen(["open", url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return bool(url)


def status() -> dict:
    """The service's last status, or {"service": None} when it does not run."""
    st = _read(_file("status.json"), {})
    seen = {"ledger": ledger(), "seen": _read(_file("seen.json"), {})}
    if not st or time.time() - float(st.get("updated", 0)) > 15:
        return {"service": None, "mode": mode(), "waiting": len(waiting_here(queue())), **seen}
    return {**st, "mode": mode(), **seen}          # #331: what the owner chose shows at once, not after the service's next look


def is_worker(pid: int) -> bool:
    """Whether pid is a worker of the subconscious (a pid in an old status file may belong to anything by now)."""
    try:
        import psutil
        cmd = psutil.Process(pid).cmdline()
    except Exception:
        return False
    return any(c.endswith("subconscious.py") for c in cmd) and "work" in cmd


def kill_worker(pid: int) -> bool:
    if not is_worker(pid):
        return False
    with contextlib.suppress(OSError):
        os.kill(pid, signal.SIGKILL)
    return True


def give_way(wait: float = 10.0) -> bool:
    """`yield` (dream.sh, before Dream starts): nothing starts for YIELD_S, a worker ends at once. True when none runs."""
    os.makedirs(state_dir(), mode=0o700, exist_ok=True)
    with open(_file("yield"), "w") as f:
        f.write(str(time.time()))
    old = os.path.join(paths.state_dir(), OLD_DIR)
    if os.path.isdir(old):                        # a service of the old version still runs there: it gives way itself
        with contextlib.suppress(OSError), open(os.path.join(old, "yield"), "w") as f:
            f.write(str(time.time()))
    pid = _read(_file("status.json"), {}).get("pid")
    if not pid or not kill_worker(int(pid)):
        return True
    t0 = time.time()
    while time.time() - t0 < wait:
        try:
            os.kill(int(pid), 0)
        except OSError:
            return True
        time.sleep(0.1)
    return False


# ---------- the worker: one scene, step by step ----------
class SceneError(Exception):
    """Something about the scene itself (not the Mac, not the network): it is set aside at once."""


class Painter:
    """The real models (render.py). The tests hand in their own."""

    def still(self, prompt, seed, refs, weights, init, step, look=None, figures=None, style=None, lora=None):
        import render
        render.release_motion()                        # a memory's video model, never beside SDXL (#333)
        return render.make_still(prompt, seed, refs=refs, weights=weights, init=init, step=step, look=look,
                                 figures=figures, style=style, **self.lora_file(lora))

    def zimage(self, prompt, seed, step, look=None):
        """#339: a new picture by Z-Image-Turbo (never beside the video model; it raises when it cannot paint)."""
        import render
        render.release_motion()
        return render.make_zimage(prompt, seed, step=step, look=look)

    def restyle(self, img, prompt, seed, look, figures, style, step, over=None, control=None, lora=None):
        import render
        render.release_motion()
        return render.make_restyle(img, prompt, seed, look, figures=figures, style=style, step=step, over=over,
                                   control=control, **self.lora_file(lora))

    def face(self, img, box, faces, prompt, look, seed, step, lora=None):
        import render
        render.release_motion()
        return render.make_face(img, box, faces, prompt, look, seed, step=step, **self.lora_file(lora))

    @staticmethod
    def lora_file(lora) -> dict:
        """#338: the style LoRA with its file (downloaded once into the Hugging Face cache). Without it – no network,
        an own one removed – the picture is painted without: a scene never waits for a style."""
        if not lora:
            return {}
        try:
            path = styleloras.fetch(lora["key"])
        except Exception as e:                         # noqa: BLE001 - the download, whatever went wrong
            print(f"style LoRA {lora['key']}: not available ({type(e).__name__}), painted without", flush=True)
            return {}
        return {"lora": {**lora, "path": path}} if path else {}

    def journey(self, img, prompt, prompt2, u, seed, seed2, strength=None):
        """#335: one key picture of a journey (SDXL-Turbo, the video model let go before)."""
        import render
        return render.journey_key(img, prompt, prompt2, u, seed, seed2, strength)

    def rest(self):
        """#335: after a journey – its picture model goes (a 32 GB Mac never holds it beside SDXL or Wan 2.2)."""
        import render
        render.release_all()

    def motion(self, start, prompt, seed, frames, step, checkpoint, guidance=None):
        import render
        render.release_all()                          # #335: a journey's picture model goes before the video model
        render.motion_download()                      # the first scene downloads the video model (34 GB, resumes)
        return render.make_motion(start, prompt, seed, step, frames=frames, steps=STEPS, checkpoint=checkpoint,
                                  guidance=guidance)


def _jpeg(img, q=92) -> bytes:
    buf = io.BytesIO()
    img.convert("RGB").save(buf, "JPEG", quality=q)
    return buf.getvalue()


def _save_png(img, path):
    tmp = path + ".tmp.png"
    img.save(tmp)
    os.replace(tmp, path)


def _frames_of(folder: str) -> list:
    from PIL import Image
    names = sorted(n for n in os.listdir(folder) if n.endswith(".jpg"))
    return [Image.open(os.path.join(folder, n)).convert("RGB") for n in names]


def _keep_act(folder: str, act: str, frames: list) -> None:
    """An act's frames as JPEGs, written aside and renamed: a finished act is there completely or not at all."""
    part, done = os.path.join(folder, act + ".part"), os.path.join(folder, act)
    shutil.rmtree(part, ignore_errors=True)
    os.makedirs(part)
    for i, f in enumerate(frames):
        with open(os.path.join(part, f"{i:04d}.jpg"), "wb") as out:
            out.write(_jpeg(f, 95))
    os.replace(part, done)
    shutil.rmtree(os.path.join(folder, act + ".keys"), ignore_errors=True)   # #335: a journey's key pictures
    for ext in ("", ".prompt", ".part", ".prompt.part"):
        with contextlib.suppress(OSError):
            os.remove(os.path.join(folder, f"{act}.ckpt{ext}"))


# ---------- #339: the model of a dream's new pictures ----------
def zimage_planned(scene: dict) -> bool:
    """Z-Image-Turbo paints this dream's new pictures (its plan says so, the setting allows it)."""
    return scene.get("v") == 2 and scene.get("model") == "zimage" and settings()["zimage"]


def still_steps(scene: dict) -> int:
    """Steps of one new picture of the dream (for the progress and the estimate)."""
    return models.ZIMAGE["steps"] if zimage_planned(scene) else 35


def paint_new(scene: dict, painter, prompt: str, seed: int, step, look, figures=None, style=None, init=None):
    """#339: a new picture of the dream – a start picture's variant, a cut's or a crossfade's picture, a journey's goal –
    in the dream's model. Z-Image-Turbo paints only from words (no reference pictures, no faces, no style picture, no
    picture to start from): anything else, and anything that goes wrong with it (not in this diffusers, too little free
    memory, a failed download or load), is painted by SDXL – logged, never a failed dream. A painter that failed once
    is not asked again in this run."""
    if (zimage_planned(scene) and not figures and style is None and init is None
            and getattr(painter, "zimage", None) and not getattr(painter, "zimage_failed", False)):
        try:
            img = painter.zimage(prompt, seed, step, look=look)
            with contextlib.suppress(AttributeError):
                painter.zimage_used = True
            return img
        except Exception as e:                         # noqa: BLE001 – any failure: SDXL paints instead
            print(f"subconscious: Z-Image-Turbo cannot paint ({type(e).__name__}: {e}"[:300] + ") – SDXL paints instead",
                  flush=True)
            with contextlib.suppress(AttributeError):
                painter.zimage_failed = True
    return painter.still(prompt, seed, [], [], init, step, look=look, figures=figures, style=style, **lora_kw(scene))


def portrait_prompt(arch: dict) -> str:
    return f"portrait of {arch['name']}, {arch['about']}, full figure, plain dark background, character reference"


MEMORY_FRAMES = 25      # #327: the memory's own short video (never part of the clip)
CALM_START = "it opens quietly, almost still"          # #329: Dream crossfades into a clip and out of it again live –
CALM_END = "at the end everything slows down and comes to rest"   # a clip itself begins and ends calmly


def acts_of(scene: dict) -> list:
    """The acts of a scene in order: {"name", "prompt", "frames", "look"}. #331 (a scene of version 2): the
    interpreter's acts act1 … act4; a scene of #326/#329: action and climax."""
    if scene.get("v") == 2:
        return [{"name": f"act{i + 1}", "prompt": a["prompt"], "frames": int(a["frames"]),
                 "look": a.get("look") or scene.get("look", ""), "way": a.get("way") or "motion",
                 "move": a.get("move") or "", "into": (a.get("into") if i and a.get("into") in interpreter.INTOS
                                                       else "flow")} for i, a in enumerate(scene.get("acts") or [])]
    return [{"name": act, "prompt": scene[act], "frames": frames, "look": "", "way": "motion", "move": "", "into": "flow"}
            for act, frames in ACTS if scene.get(act)]


def turns(scene: dict) -> list:
    """#331: the acts at whose beginning the look changes (the last frame before is painted anew in the new look).
    #335: a journey changes into its look by itself – it dreams its way there; an act that begins on a new picture
    (a cut or a crossfade) is painted in its look anyway."""
    acts = acts_of(scene)
    return [a["name"] for i, a in enumerate(acts) if i and scene.get("v") == 2 and a["look"] != acts[i - 1]["look"]
            and a["way"] != "journey" and a["into"] == "flow"]


def shots(scene: dict) -> list:
    """The acts that begin on a new picture of their own: a hard cut or a crossfade (not the first act)."""
    return [a["name"] for a in acts_of(scene)[1:] if a["into"] in ("cut", "fade")]


def shot_prompt(scene: dict, act: dict) -> str:
    """What the new picture of an act after a cut or a crossfade shows: the act's motif with the dream's symbols."""
    symbols = [x for x in scene.get("symbols") or [] if x and x.lower() not in act["prompt"].lower()]
    out = act["prompt"] + (f", {', '.join(symbols[:3])} clearly visible" if symbols else "")
    return f"{out}, dreamlike, surreal, calm composition"


def real_first(scene: dict) -> bool:
    """#331: a drawn look with a figure that has face crops: realistic first (the faces come out recognisable), then
    painted over in the look along its outlines."""
    if scene.get("v") != 2 or interpreter.look_of(scene.get("look", "")).get("real"):
        return False
    return any(face_pictures(f["archetype"]) for f in scene.get("figures") or [] if f.get("archetype") in archetypes())


def act_prompt(scene: dict, act) -> str:
    """What the video model reads for an act: its prompt, a calm beginning (the first act) and a calm end (the last),
    #331 the look's own words and one slow movement, the world's colours (black and white looks: none)."""
    acts = acts_of(scene)
    name = act["name"] if isinstance(act, dict) else act
    k = next(i for i, a in enumerate(acts) if a["name"] == name)
    a = acts[k]
    out = a["prompt"]
    symbols = [x for x in scene.get("symbols") or [] if x and x.lower() not in out.lower()]
    if symbols and out:                             # the dream's symbols stay in every act, readable
        out += f", {', '.join(symbols[:3])} clearly visible"
    if (scene.get("archetype") or scene.get("figures")) and out:     # a fast turn warps a face (Mac run 2026-12-04)
        out += ", the figure moves slowly and calmly, its face stays undistorted"
    long_ = a["frames"] >= interpreter.ACT_FRAMES[3.5]    # a short act has no time to rest: it moves all through
    if k == 0 and long_:
        out += ", " + CALM_START
    if k == len(acts) - 1 and long_:
        out += ", " + CALM_END
    lk = interpreter.look_of(a["look"]) if scene.get("v") == 2 else {}
    if lk:
        out += f", {lk['motion']}, " + ("one slow simple movement" if long_ else
                                        "one clear, clearly visible movement from the first frame on")
    if lk.get("grade", {}).get("mono"):
        return f"{out}, black and white"
    colours = colours_of(scene)
    return f"{out}, colours: {colours}" if colours else out


def colours_of(scene: dict) -> str:
    """#337: a dream's colours – its own palette, else its world's."""
    return interpreter.palette_words(scene.get("palette", "")) or COLOURS.get(scene.get("world", ""), "")


def journey_prompt(scene: dict, k: int) -> str:
    """#335: what a journey paints at act k's end – the act's motif in its look (SDXL-Turbo reads the look's words, as
    a start picture does), dreamlike, the world's colours; k = -1: the start picture, where the first act comes from."""
    acts = acts_of(scene)
    if k < 0:
        text, look = scene.get("start", ""), scene.get("look", "")
    else:
        text, look = acts[k]["prompt"], acts[k]["look"]
    lk = interpreter.look_of(look)
    out = f"{text}, {lk['words']}, dreamlike, surreal"
    symbols = [x for x in scene.get("symbols") or [] if x]
    if symbols:                                    # a journey ends in a clear picture, never in abstraction
        out += f", one clear picture, {', '.join(symbols)} clearly recognisable"
    if scene.get("world") in ABSTRACT_WORLDS:
        out += f", {scene.get('element') or ELEMENTS[scene['world']]} only faintly in the background"
    if lk.get("grade", {}).get("mono"):
        return f"{out}, black and white"
    colours = colours_of(scene)
    return f"{out}, colours: {colours}" if colours else out


def start_prompt(scene: dict) -> str:
    """#331: the start picture's prompt – the interpreter's, where each figure stands (the masks only hold when the
    figures stand in their halves – Mac test 2026-12-05), its signs as the plan wants them, the world's colours."""
    out, known = [scene["start"]], archetypes()
    for f in scene.get("figures") or []:
        arch = known.get(f["archetype"])
        if not arch:
            continue
        if f["part"] in ("left", "right"):
            out.append(f"{arch['name']} on the {f['part']} side of the picture")
        out.append(f"{arch['name']}'s face large, turned towards the viewer, calm and clearly lit")   # recognisable
        signs = interpreter.sign_words(arch, scene.get("sign", "hint"))
        if signs:
            out.append(signs)
    symbols = [x for x in scene.get("symbols") or [] if x]
    if symbols:                                    # never lost in the world's pattern
        out.append(f"{', '.join(symbols)} clearly visible and recognisable")
    if scene.get("world") in ABSTRACT_WORLDS:
        out.append(f"{scene.get('element') or ELEMENTS[scene['world']]} only faintly in the background")
    if interpreter.look_of(scene.get("look", "")).get("grade", {}).get("mono"):
        out.append("black and white")
    elif colours_of(scene):
        out.append(f"colours: {colours_of(scene)}")
    return ", ".join(out)


MEMORY_AT = 0.85        # the frame the start picture grows from: late, already a dream
STILL_SIZE = (1344, 768)  # render.STILL["size"] (not imported here: render.py loads PyTorch)


def memory_prompt(scene: dict) -> str:
    return (f"the remembered moment slowly turns into a dream, it melts and shifts towards: {scene['start']}, "
            f"{scene['element']} rising")


def own_start(scene: dict) -> bool:
    """#340: the memory is an AI picture the owner marked as showing no real person – it is the start picture itself
    (fitted to the shape, never painted over). A photo, or a picture not so marked, is never shown."""
    return bool(scene.get("own_start") and scene.get("memory")) and scene.get("v") == 2


def close_to_photo(scene: dict) -> bool:
    """A scene of the new format with a photo re-created closely: the start picture is painted anew along the photo's
    outlines, as true to its details as possible, never the photo itself – no memory video first. `plan --memory dream`
    brings back #327's way (the video model dreams the photo away first)."""
    return (bool(scene.get("memory")) and scene.get("v") == 2 and not own_start(scene)
            and settings().get("memory_way", "close") == "close")


def photo_of(scene: dict):
    """The memory's photo in the start picture's shape (a portrait photo is cut, never squeezed)."""
    from PIL import Image, ImageOps
    try:
        photo = Image.open(memory_path(scene["memory"])).convert("RGB")
    except (OSError, ValueError):
        raise SceneError("the memory's photo is gone") from None
    return ImageOps.fit(photo, STILL_SIZE, Image.LANCZOS)


def remembered(scene: dict, folder: str, painter, tell, step):
    """#327: the photo as a memory – the video model takes it as its first frame and lets it become a dream; a late
    frame, already changed, is what the start picture is painted from (and painted over once more there). Only that
    frame is kept in the scene's folder; the photo itself never goes into the clip."""
    from PIL import Image, ImageOps
    kept = os.path.join(folder, "memory.png")
    if not os.path.isfile(kept):
        try:
            photo = Image.open(memory_path(scene["memory"])).convert("RGB")
        except (OSError, ValueError):
            raise SceneError("the memory's photo is gone") from None
        photo = ImageOps.fit(photo, STILL_SIZE, Image.LANCZOS)    # the scene's shape: a portrait photo is not squeezed
        tell("memory", 0, STEPS)
        frames = painter.motion(photo, memory_prompt(scene), scene["seed"] + 77, MEMORY_FRAMES, step,
                                os.path.join(folder, "memory.ckpt"))
        _save_png(frames[min(len(frames) - 1, int(len(frames) * MEMORY_AT))], kept)
        for ext in ("", ".prompt", ".part", ".prompt.part"):
            with contextlib.suppress(OSError):
                os.remove(os.path.join(folder, f"memory.ckpt{ext}"))
    return Image.open(kept).convert("RGB")


PHOTO_CONTROL = 0.8     # a photo re-created: painted anew from words along its outlines (the canny ControlNet at this
#                         strength) – no pixel of the photo is painted over, so the photo itself never shows
OWN_START = ("A picture is given and becomes the start picture itself, unchanged: 'start' describes exactly what it "
             "shows - its composition, every object, the colours and the light - so the acts can go on from it, and the "
             "dream's look follows the picture's own style.")
PHOTO_START = ("A photo is given: the start picture re-creates it as faithfully as possible, painted anew in the look - "
               "describe in 'start' its composition, every object, the clothing and jewellery, the colours, the light and "
               "the expressions in detail (never name a real person, place or text), and add the dream's symbols to it.")
PHOTO_LOOK = "painted"  # a photographic look would leave the photo as it was: such a scene is painted instead
TURN = 12               # #331: frames the last picture of an act takes to cross into the same picture in the new look
FADE = 18               # frames of a crossfade between two acts (the end of one over the beginning of the next)
ROUNDS = 2              # #331: start pictures are painted at most twice (the interpreter may ask for new ones once)


def lora_kw(scene: dict, share: float = 1.0) -> dict:
    """#338: what a picture of the scene is painted with of its style LoRA (none: nothing); a face's own pass with
    `styleloras.FACE_SHARE` of its strength, so the person stays recognisable."""
    spec = styleloras.spec(scene, share)
    return {"lora": spec} if spec else {}


def figures_of(scene: dict) -> list:
    """#331: what the painter gets of each figure: its face crops (else its reference pictures), its part of the
    picture, its own small model if it has one."""
    from PIL import Image
    out, known = [], archetypes()
    for f in scene.get("figures") or []:
        key = f.get("archetype")
        if key not in known:
            raise SceneError(f"the archetype {key} is gone")
        crops = face_pictures(key)
        pics = crops or archetype_pictures(key)
        if not pics:
            continue                                   # only by its description
        out.append({"key": key, "faces": [Image.open(p).convert("RGB") for p in pics], "part": f.get("part", "full"),
                    "crops": bool(crops), "lora": lora_path(key), "who": f"{known[key]['name']} – {known[key]['about']}"})
    return out


def _start_v2(scene: dict, folder: str, painter, tell, init) -> object:
    """#331: the start picture – several variants (realistic first and painted over in the look when a figure has face
    crops), the interpreter chooses one (or asks once for new ones), then every face once more with only its own
    person's crops. Each variant, the choice and the result are kept: a stop loses at most the picture under way."""
    from PIL import Image
    figs = figures_of(scene)
    look = interpreter.still_words(scene.get("look", ""))
    real = (interpreter.REAL_WORDS, interpreter.REAL_NEGATIVE)
    close = init is not None and close_to_photo(scene)    # painted over the photo itself
    rf = real_first(scene) and not close
    style = None
    if scene.get("style"):
        with contextlib.suppress(OSError, ValueError):
            style = Image.open(style_path(scene["style"])).convert("RGB")
    prompt = start_prompt(scene)
    painted = [{"faces": f["faces"], "part": f["part"], "lora": f["lora"]} for f in figs]
    n, per = max(1, int(scene.get("variants") or 1)), (70 if rf else 35)
    if not rf and not close and init is None and not painted and style is None:
        per = still_steps(scene)                       # #339: Z-Image's few steps
    choice = _read(os.path.join(folder, "pick.json"), {})
    for rnd in range(ROUNDS):
        if choice and choice.get("round") == rnd:      # chosen before a stop: on from there
            if choice.get("again"):
                continue
            break
        variants = []
        for i in range(n):
            path = os.path.join(folder, f"variant-{rnd}-{i}.png")
            if not os.path.isfile(path):
                seed = scene["seed"] + 1000 * rnd + 101 * i

                def step(j, m, i=i):
                    tell("start", i * per + j + 1, n * per)
                if close:
                    img = painter.restyle(init, prompt, seed, look, painted, style, step, control=PHOTO_CONTROL,
                                          **lora_kw(scene))
                elif rf:                               # the realistic first picture without the style LoRA
                    raw = painter.still(prompt, seed, [], [], init, step, look=real, figures=painted, style=None)
                    img = painter.restyle(raw, prompt, seed, look, painted, style,
                                          lambda j, m, i=i: tell("start", i * per + 35 + j + 1, n * per),
                                          **lora_kw(scene))
                else:
                    img = paint_new(scene, painter, prompt, seed, step, look, figures=painted, style=style, init=init)
                _save_png(img, path)
            variants.append(Image.open(path).convert("RGB"))
        symbols = [x for x in scene.get("symbols") or [] if x]
        if n == 1 and not symbols:                     # with symbols one variant is looked at too: recognisable?
            choice = {"round": rnd, "pick": 0, "again": False, "faces": {}}
        else:
            tell("pick", 0, 1)
            got = interpreter.pick(scene.get("meaning", ""), [{"who": f["who"], "part": f["part"]} for f in figs],
                                   variants, symbols)
            choice = {"round": rnd, "pick": 0, "again": False, "faces": {}, "why": "no Claude: the first variant"} \
                if got is None else {"round": rnd, **got, "faces": {str(k): v for k, v in got["faces"].items()}}
            if choice["again"] and rnd == ROUNDS - 1:
                choice["again"] = False                # the least bad of the second round
            _write(os.path.join(folder, "pick.json"), choice)
            tell("pick", 1, 1)
        if not choice.get("again"):
            break
    img = Image.open(os.path.join(folder, f"variant-{choice['round']}-{choice['pick']}.png")).convert("RGB")
    k = 0
    todo = [(i, f) for i, f in enumerate(figs) if f["crops"] and str(i) in (choice.get("faces") or {})]
    for i, f in todo:                                   # one face at a time, only its own crops
        img = painter.face(img, choice["faces"][str(i)], f["faces"], prompt, look, scene["seed"] + 7 * (i + 1),
                           lambda j, m, k=k: tell("faces", k * 40 + j + 1, 40 * len(todo)),
                           **lora_kw(scene, styleloras.FACE_SHARE))
        k += 1
    return img


def _continued(scene: dict, painter, step) -> object:
    """#332: a dream that goes on from an earlier one starts at that dream's last picture, painted anew in this dream's
    look with its outlines kept (the canny ControlNet) – the story goes on where it stopped."""
    from PIL import Image
    last = Image.open(diary.last_frame(scene["continues"])).convert("RGB").resize(STILL_SIZE)
    figs = [{"faces": f["faces"], "part": f["part"]} for f in figures_of(scene)]
    return painter.restyle(last, start_prompt(scene), scene["seed"], interpreter.still_words(scene.get("look", "")),
                           figs, None, step, **lora_kw(scene))


def _join(scene: dict, made: dict, folder: str) -> list:
    """The acts forward only; #331 a change of look: the last frame of the act before crosses into the same picture
    painted anew (TURN frames), the next act goes on from there; an act on a new picture of its own follows in a hard
    cut or crosses in over the last FADE frames."""
    from PIL import Image
    acts, changes = acts_of(scene), turns(scene)
    seq = list(made[acts[0]["name"]])
    for a in acts[1:]:
        if a["into"] == "cut":                         # a hard cut: the new picture at once
            seq += made[a["name"]]
        elif a["into"] == "fade":                      # a crossfade: the act's end over the next one's beginning
            nxt = made[a["name"]]
            f = max(1, min(FADE, len(seq) - 1, len(nxt) - 1))
            for j in range(f):
                seq[len(seq) - f + j] = Image.blend(seq[len(seq) - f + j], nxt[j].resize(seq[-1].size), (j + 1) / (f + 1))
            seq += nxt[f:]
        elif a["name"] in changes:
            turned = Image.open(os.path.join(folder, f"turn-{a['name']}.png")).convert("RGB").resize(seq[-1].size)
            seq += [Image.blend(seq[-1], turned, j / TURN) for j in range(1, TURN)]
            seq += made[a["name"]]
        else:
            seq += made[a["name"]][1:]
    return seq


def finished(scene: dict, seq: list, folder: str, tween=None) -> tuple:
    """#331: the finish – the look's colouring with the world's palette (a LUT), grain and vignette, made while the clip
    is encoded, and the in-between frames for the slow motion (RIFE, else ffmpeg). Returns (frames as JPEG, fps, the
    clip's info for the library)."""
    jpegs = [_jpeg(f) for f in seq]
    if scene.get("v") != 2:
        return jpegs, FPS, {}
    grade = scene.get("grade") or interpreter.look_of(scene.get("look", ""))["grade"]   # #337: varied per clip
    lut = os.path.join(folder, "grade.cube")
    with open(lut, "w") as f:
        own = interpreter.PALETTES.get(scene.get("palette", ""), {}).get("stops")    # #337: the dream's palette
        f.write(finish.lut(scene.get("world", ""), grade, own))
    factor = settings()["tween"]
    more = (tween or finish.tween)(jpegs, factor) if factor > 1 else None
    info = {"vf": finish.chain(lut, grade, factor, FPS, rife=more is not None), "tween": factor}
    if more:
        return more, FPS * factor, info
    if factor > 1:
        info["fps_out"] = FPS * factor
    return jpegs, FPS, info


def journey(scene: dict, k: int, src, folder: str, painter, tell) -> list:
    """#335 a journey act (#317's "Traumreise", without hurry): key pictures, each painted from the one before seen a
    little closer and turned, while the prompt and the start noise wander from where the picture comes from to the
    act's motif; the frames between them blended. Each key picture is kept: a stop loses at most the one under way.
    Its goal – the act's motif painted once by SDXL like a start picture, clear and recognisable – is where it ends:
    every key is painted from the start and the goal blended (`ways.key_base`), never from the key before, so nothing
    piles up into a pattern, and the last key is the goal itself, as the camera sees it there."""
    from PIL import Image
    act = acts_of(scene)[k]
    n = ways.journey_keys(act["frames"])
    keep = os.path.join(folder, act["name"] + ".keys")
    os.makedirs(keep, exist_ok=True)
    came, goes = journey_prompt(scene, k - 1), journey_prompt(scene, k)
    seed, seed2 = scene["seed"] + 300 + k, scene["seed"] + 301 + k

    def kept(path, paint):
        if os.path.isfile(path):
            return Image.open(path).convert("RGB").resize(src.size)
        img = paint().convert("RGB").resize(src.size)
        with open(path + ".part", "wb") as f:
            f.write(_jpeg(img, 95))
        os.replace(path + ".part", path)
        return img
    tell(act["name"], 0, n + 1)
    goal = kept(os.path.join(keep, "goal.jpg"), lambda: paint_new(
        scene, painter, f"{goes}, one clear recognisable picture, calm composition", seed2, lambda j, m: None,
        interpreter.still_words(act["look"])))
    tell(act["name"], 1, n + 1)
    keys = [src]
    for i in range(1, n + 1):
        def paint(i=i):
            if i == n:                                 # it arrives: the goal itself, never painted over again
                return ways.seen(goal, src.size, i)
            return painter.journey(ways.key_base(src, goal, i, n), came, goes, ways.journey_u(i, n), seed, seed2)
        keys.append(kept(os.path.join(keep, f"{i:04d}.jpg"), paint))
        tell(act["name"], i + 1, n + 1)
    return ways.journey_frames(keys, act["frames"])


def painted_by(scene: dict, painter, folder: str) -> str:
    """#339: the models of a dream's pictures, for the clip's licence: "sdxl", "zimage" or "zimage+sdxl". Z-Image counts
    once it painted one of them (in this run, or in an earlier one that stopped – the mark in the scene's folder)."""
    mark = os.path.join(folder, "zimage.used")
    if getattr(painter, "zimage_used", False) and not os.path.isfile(mark):
        open(mark, "w").close()
    if not os.path.isfile(mark):
        return "sdxl"
    sdxl_too = (scene.get("memory") or scene.get("continues") or scene.get("style") or turns(scene)
                or getattr(painter, "zimage_failed", False))
    return "zimage+sdxl" if sdxl_too else "zimage"


def paint_shot(scene: dict, act: dict, k: int, path: str, painter, tell, figs: list) -> None:
    """The new picture an act after a cut or a crossfade begins on (#339: in the dream's model), kept at `path`."""
    part = "shot-" + act["name"]
    tell(part, 0, still_steps(scene))
    _save_png(paint_new(scene, painter, shot_prompt(scene, act), scene["seed"] + 700 + k,
                        lambda i, n: tell(part, i + 1, n), interpreter.still_words(act["look"]), figures=figs), path)


def run_scene(scene: dict, painter=None, report=None, until: str = "") -> str:
    """Makes the scene (or goes on with it) and adds it to the library; returns the clip's id. report(part, step,
    steps, done) after every step. Each part checks what is kept already and starts where it ended. until="start"
    (#333): only up to the start picture (kept in the scene's folder for the pod), returns ""."""
    from PIL import Image
    painter = painter or Painter()
    folder = scene_dir(scene["id"])
    os.makedirs(folder, mode=0o700, exist_ok=True)
    acts = acts_of(scene)
    done: list = [p for p in ("memory", "start", *(a["name"] for a in acts)) if os.path.exists(
        os.path.join(folder, p + ".png" if p in ("memory", "start") else p))]

    def tell(part, i, n):
        if report:
            report(part, i, n, list(done))

    def stepper(part):
        return lambda i, n: tell(part, i + 1, n)

    v2 = scene.get("v") == 2
    refs, weights = [], []
    if scene.get("archetype") and not v2:
        arch = archetypes().get(scene["archetype"])
        if arch is None:
            raise SceneError(f"the archetype {scene['archetype']} is gone")
        if not archetype_pictures(scene["archetype"]):
            tell("portrait", 0, 35)
            add_archetype_picture(scene["archetype"], painter.still(portrait_prompt(arch), scene["seed"] + 99, [], [],
                                                                    None, stepper("portrait")))
        refs = [Image.open(p).convert("RGB") for p in archetype_pictures(scene["archetype"])]
        weights = ref_weights(len(refs), scene["seed"])
        done.append("portrait")
    init = None
    start_png = os.path.join(folder, "start.png")
    close = close_to_photo(scene)
    if own_start(scene) and not os.path.isfile(start_png):    # #340: the owner's AI picture begins the dream
        tell("start", 0, 1)
        _save_png(photo_of(scene), start_png)
        tell("start", 1, 1)
    if scene.get("memory") and not own_start(scene) and not os.path.isfile(start_png):   # #333: the pod gets the
        init = photo_of(scene) if close else remembered(scene, folder, painter, tell, stepper("memory"))   # start
        #                                                                                    picture made already
        if "memory" not in done and not close:
            done.append("memory")
    if not os.path.isfile(start_png):
        if v2 and scene.get("continues") and os.path.isfile(diary.last_frame(scene["continues"])):
            img = _continued(scene, painter, stepper("start"))
        elif v2:
            img = _start_v2(scene, folder, painter, tell, init)
        else:
            tell("start", 0, 35)
            img = painter.still(scene["start"], scene["seed"], refs, weights, init, stepper("start"))
        _save_png(img, start_png)
    painted_by(scene, painter, folder)                 # #339: kept, should the run stop before the clip
    start = Image.open(start_png).convert("RGB")
    if "start" not in done:
        done.append("start")
    if until == "start":
        if zimage_planned(scene):                      # #339: a Z-Image dream's new act pictures too – the pod never
            for k, act in enumerate(acts):             # loads Z-Image
                shot = os.path.join(folder, f"shot-{act['name']}.png")
                if act["name"] in shots(scene) and not os.path.isfile(shot):
                    paint_shot(scene, act, k, shot, painter, tell, [])
        return ""
    made: dict = {}
    changes, new = turns(scene), shots(scene)
    figs = None
    for k, act in enumerate(acts):
        name = act["name"]
        kept = os.path.join(folder, name)
        if os.path.isdir(kept):
            made[name] = _frames_of(kept)
            continue
        src = start if k == 0 else made[acts[k - 1]["name"]][-1]
        if name in new:                                # a cut or a crossfade: a new picture of the act's own
            shot = os.path.join(folder, f"shot-{name}.png")
            if not os.path.isfile(shot):
                figs = figs if figs is not None else [{"faces": f["faces"], "part": f["part"]} for f in figures_of(scene)]
                paint_shot(scene, act, k, shot, painter, tell, figs)
            src = Image.open(shot).convert("RGB").resize(start.size, Image.LANCZOS)
        elif name in changes:                            # #331: the look changes – the last picture painted anew
            turned = os.path.join(folder, f"turn-{name}.png")
            if not os.path.isfile(turned):
                figs = figs if figs is not None else [{"faces": f["faces"], "part": f["part"]} for f in figures_of(scene)]
                tell("turn-" + name, 0, 35)
                _save_png(painter.restyle(src, act["prompt"], scene["seed"] + 500 + k,
                                          interpreter.still_words(act["look"]), figs, None, stepper("turn-" + name),
                                          **lora_kw(scene)),
                          turned)
            src = Image.open(turned).convert("RGB")
        size = ways.act_size(*start.size)              # #335: every act in the video model's size
        if act["way"] == "journey" and src.size != size:
            src = src.resize(size, Image.LANCZOS)
        if act["way"] == "camera":
            tell(name, 0, 1)
            move = "in" if k == 0 and act["move"] == "out" and scene.get("continues") else act["move"]
            out = ways.camera(src, move, act["frames"], size)    # a continued dream begins on its last picture
            tell(name, 1, 1)
        elif act["way"] == "journey":
            out = journey(scene, k, src, folder, painter, tell)
            painter.rest()                             # #335: SDXL-Turbo goes before SDXL or the video model come
        else:
            tell(name, 0, STEPS)
            out = painter.motion(src, act_prompt(scene, act), scene["seed"] + k, act["frames"], stepper(name),
                                 os.path.join(folder, name + ".ckpt"))
        _keep_act(folder, name, out)
        made[name] = _frames_of(kept)
        done.append(name)
    seq = _join(scene, made, folder)
    if v2:
        tell("finish", 0, 1)
    frames, fps, extra = finished(scene, seq, folder)
    if v2:
        tell("finish", 1, 1)
    tell("join", 0, 1)
    if not any(s["id"] == scene["id"] for s in queue()):
        raise SceneError("removed from the queue")
    import library
    cid = library.new_id(scene["title"], "")
    w, h = seq[0].size
    info = {"prompt": scene["title"], "style": "", "method": "scene", "model": painted_by(scene, painter, folder),
            "seed": scene["seed"], "w": w,
            "h": h, "world": scene["world"], "element": scene["element"], "loop": "plain",
            "secs": round(len(seq) / FPS, 1), "acts": {a: scene.get(a, "") for a in ("start", "action", "climax")},
            **extra}
    if v2:
        info.update(look=scene.get("look", ""), meaning=scene.get("meaning", ""),
                    acts={"start": scene["start"], **{a["name"]: a["prompt"] for a in acts}},
                    figures=[f["archetype"] for f in scene.get("figures") or []],
                    ways=[a["way"] for a in acts], lora=scene.get("lora", ""))
    if scene.get("archetype"):
        info["archetype"] = scene["archetype"]
    library.add(cid, frames, info, fps, thumb=_jpeg(start))
    diary.remember(scene, cid, _jpeg(seq[-1], 90))          # #332: the dream memory and the last picture
    tell("join", 1, 1)
    return cid


def work(sid: str) -> int:
    """`work ID` – the worker process the service starts. 0: the clip is in the library; 2: the scene cannot be made
    (set aside); 3: something else went wrong – a download, the memory, the GPU – it is tried again later (the reason
    in progress.json either way)."""
    scene = next((s for s in queue() if s["id"] == sid), None)
    if scene is None:
        return 2
    path = os.path.join(scene_dir(sid), "progress.json")
    prog = {"pid": os.getpid(), "part": "", "step": 0, "steps": 0, "done": [], "rate": None}
    pace = {"part": None, "t": None, "from": 0, "last": 0}
    quick = _fixed(scene)                           # #335: estimated ways teach no pace

    def report(part, i, n, done):
        """The pace is measured from a part's first step on: loading and downloading before it do not count."""
        now = time.time()
        if part != pace["part"] or i != pace["last"] + 1:    # a new part, or one going on from its checkpoint
            pace.update(part=part, t=None, last=i, **{"from": i})
            prog["rate"] = None
        if pace["t"] is None:
            if i >= 1:
                pace.update(t=now, last=i, **{"from": i})
        else:
            pace["last"] = i
            prog["rate"] = round((now - pace["t"]) / (i - pace["from"]), 2)
        prog.update(part=part, step=i, steps=n, done=done, t=round(now, 1))
        _write(path, prog)
        if prog["rate"] and i == n and part not in ("join",) and part not in quick:
            expected = dict((p, s) for p, _, s in parts_of(scene)).get(part)
            learn_speed(prog["rate"], expected or 0)
    only_still = still_first(scene)
    try:
        cid = run_scene(scene, report=report, until="start" if only_still else "")
    except Exception as e:
        prog["error"] = f"{type(e).__name__}: {e}"[:300]
        _write(path, prog)
        print(f"subconscious: scene {sid}: {prog['error']}", flush=True)
        return 2 if isinstance(e, SceneError) else 3
    if only_still:                                  # #333: the start picture is here; the scene waits for RunPod
        prog["still"] = True
        _write(path, prog)
        change(sid, lambda s: s.update(still=True))
        return 0
    prog["clip"] = cid
    _write(path, prog)
    # done in the queue at once: a scene made by hand (`subconscious.py work ID`, no service around) would stay "waiting"
    # and be made again (owner's acceptance 2026-12-04); the service's reap does the same again, harmlessly
    change(sid, lambda s: s.update(state="done", clip=cid, made=time.strftime("%Y-%m-%dT%H:%M:%S")))
    return 0


# ---------- #319: the batch on the clip pod ----------
def batch(run=None) -> dict:
    """`batch` – on the clip pod (subconscious_cloud.py starts it there): every waiting scene of the pod's queue, one after
    the other, each in a process of its own (the memory is free between scenes). `batch.json` tells the Mac what is done;
    the file `batch.stop` (the Mac's cost cap) lets no further scene start."""
    run = run or (lambda sid: subprocess.run([sys.executable, os.path.abspath(__file__), "work", sid]).returncode)
    out = {"done": {}, "failed": {}, "current": None, "finished": False, "started": round(time.time(), 1)}
    path = _file("batch.json")
    _write(path, out)
    for s in queue():
        if s["state"] != "waiting":
            continue
        if os.path.exists(_file("batch.stop")):
            break
        out.update(current=s["id"], since=round(time.time(), 1))
        _write(path, out)
        rc = run(s["id"])
        prog = _read(os.path.join(scene_dir(s["id"]), "progress.json"), {})
        if rc == 0 and prog.get("clip"):
            out["done"][s["id"]] = {"clip": prog["clip"], "secs": round(time.time() - out["since"], 1)}
            change(s["id"], lambda x: x.update(state="done", clip=prog["clip"]))
        else:
            out["failed"][s["id"]] = str(prog.get("error") or f"code {rc}")[:300]
            change(s["id"], lambda x: x.update(state="failed"))
        out["current"] = None
        _write(path, out)
    out["finished"] = True
    _write(path, out)
    return out


# ---------- the menu bar (its look; subconscious_menubar.py draws it) ----------
def _dur(s: float) -> str:
    m = max(1, round(s / 60))
    return i18n.t("{h} h {m} min", h=m // 60, m=m % 60) if m >= 60 else i18n.t("{m} min", m=m)


PART_NAMES = {"portrait": lambda: i18n.t("Portrait"), "element": lambda: i18n.t("Element"), "memory": lambda: i18n.t("Memory"), "start": lambda: i18n.t("Start picture"),
              "action": lambda: i18n.t("Action"), "climax": lambda: i18n.t("Climax"),
              "pick": lambda: i18n.t("Choosing the start picture"), "faces": lambda: i18n.t("Faces"),
              "finish": lambda: i18n.t("Colours and in-between frames"), "join": lambda: i18n.t("Joining")}


def part_name(part: str) -> str:
    """#331: act1 … act4 and a look's change before an act have names of their own."""
    part = part or "start"
    if part in PART_NAMES:
        return PART_NAMES[part]()
    if re.fullmatch(r"act\d", part):
        return i18n.t("Act {n}", n=part[3:])
    if re.fullmatch(r"turn-act\d", part):
        return i18n.t("New look for act {n}", n=part[8:])
    if re.fullmatch(r"shot-act\d", part):
        return i18n.t("New picture for act {n}", n=part[8:])
    return PART_NAMES["start"]()


WHY = {"working": lambda: i18n.t("Dreaming"), "busy": lambda: i18n.t("Frozen – you are at the Mac"),
       "paused": lambda: i18n.t("Paused (frozen)"), "stopped": lambda: i18n.t("Stopped"),
       "dream": lambda: i18n.t("Waits – Dream runs"), "battery": lambda: i18n.t("Waits – on battery"),
       "power": lambda: i18n.t("Waits – power source unknown"), "empty": lambda: i18n.t("The queue is empty"),
       "memory": lambda: i18n.t("Waits – too little free memory"), "long": lambda: i18n.t("Stopped – frozen too long"),
       "rest": lambda: i18n.t("Waits a minute after a failed attempt"),
       "planning": lambda: i18n.t("Planning a dream from your impressions")}


# the title's short word while the subconscious waits (the menu's first line says it in full)
SHORT = {"memory": lambda: i18n.t("memory"), "dream": lambda: "Dream", "battery": lambda: i18n.t("battery"),
         "power": lambda: i18n.t("power?"), "busy": lambda: i18n.t("user active"), "long": lambda: i18n.t("user active"),
         "rest": lambda: i18n.t("retry"), "working": lambda: i18n.t("starting"),
         "planning": lambda: i18n.t("planning")}


def menu(st: dict) -> dict:
    """What the menu bar shows: the title beside the star, its tone, lines to read, and the actions (key, label, enabled).
    #331: the first line and the title say at once what the owner chose last – ■ stopped, ⏸ paused, ▶ started – and
    whether the worker has followed yet (`status` reads the mode fresh, the service's look may be 2 s old).
    #326: the title alone tells the state – ✺ 37% computing, ✺ ❄ frozen, ✺ ⏳ and a short reason waiting, ✺ ⏸ paused,
    ✺ ■ stopped, ✺ alone with nothing to do; `tone` is how the bar colours it: "work" (the accent colour), "wait"
    (plain), "idle" (grey: nothing is computed and nothing waits to be). The first line is what was computed since the
    owner last looked (`summary`): at the Mac the owner mostly sees it frozen."""
    m, scene, worker = st.get("mode", "auto"), st.get("scene"), st.get("worker", "none")
    pct = round(100 * float(scene.get("progress", 0))) if scene else None
    at = f" {pct}%" if pct is not None else ""
    if not st.get("service"):
        title, tone, lines = "✺ –", "idle", [i18n.t("The subconscious is off (dream-subconscious install)")]
    else:
        why = st.get("why", "")
        if m == "stop":
            title, tone = "✺ ■", "idle"
            lines = [i18n.t("■ Stopping …") if worker != "none" else i18n.t("■ Stopped – nothing is computed")]
        elif m == "pause":
            title, tone = "✺ ⏸" + at, "idle"
            lines = [i18n.t("⏸ Pausing …") if worker == "running" else
                     (i18n.t("⏸ Paused – frozen, every step is kept") if worker == "frozen"
                      else i18n.t("⏸ Paused – nothing starts"))]
        else:
            if worker == "frozen":
                title, tone = "✺ ❄" + at, "wait"
            elif worker == "running" and why == "working":
                title, tone = "✺" + (at or " 0%"), "work"
            elif why in ("empty", "stopped") or (not scene and not st.get("waiting") and why != "planning"):
                title, tone = "✺", "idle"
            else:
                title, tone = ("✺ ⏳ " + SHORT[why]() if why in SHORT else "✺ ⏳") + at, "wait"
            lines = ([i18n.t("▶ Started – dreams until the queue is empty")] if m == "now" else []) + [
                WHY[why]() if why in WHY else i18n.t("Waits")]
        if scene:
            lines += [f"“{scene.get('title', '')}”",
                      i18n.t("{part} ({nr}/{parts}) · step {step}/{steps}", part=part_name(scene.get("part")),
                             nr=scene.get("nr", 1), parts=scene.get("parts", 1), step=scene.get("step", 0), steps=scene.get("steps", 0)),
                      i18n.t("{pct} % · about {left} left", pct=pct, left=_dur(float(scene.get("left_s", 0))))]
        lines.append(i18n.t("Queue: {n} scenes", n=st.get("waiting", 0)))
    first = summary(st.get("ledger") or {}, st.get("seen") or {}, time.time())
    if first:
        lines.insert(0, first)
    acts = [("now", i18n.t("▶ Start now"), m != "now"),
            ("pause", i18n.t("⏸ Pause (freeze)"), m != "pause"),
            ("stop", i18n.t("■ Stop (every step is kept)"), m != "stop"),
            ("auto", i18n.t("↺ Automatic"), m != "auto"),
            ("library", i18n.t("Open the library"), True),
            ("book", i18n.t("Open the dream book"), bool(book_port()))]
    return {"title": title, "tone": tone, "lines": lines, "actions": acts}


# ---------- launchd ----------
def plists(uv_dir: str = "") -> dict:
    """The two agents: the service (always) and the menu bar (in the login session; Quit ends it until the next login)."""
    home = os.path.expanduser("~")
    env = {"PATH": f"{home}/.local/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin"}
    for v in ("DREAM_ENV", "DREAM_CONFIG_DIR", "DREAM_STATE_DIR", "DREAM_SAVE_DIR", "DREAM_PORT", "DREAM_LANG", "LANG",
              "UV_PROJECT_ENVIRONMENT"):          # a second copy with a venv of its own keeps it
        if os.environ.get(v):
            env[v] = os.environ[v]
    log = os.path.join(home, "Library", "Logs", "dream-subconscious.log")
    cmd = os.path.join(HERE, "dream-subconscious")
    base = {"EnvironmentVariables": env, "StandardOutPath": log, "StandardErrorPath": log, "RunAtLoad": True}
    return {SERVICE: {"Label": SERVICE, "ProgramArguments": [cmd, "serve"], "KeepAlive": True,
                      "ProcessType": "Background", **base},
            MENU: {"Label": MENU, "ProgramArguments": [cmd, "menubar"], "KeepAlive": {"SuccessfulExit": False},
                   "LimitLoadToSessionType": "Aqua", "ProcessType": "Interactive", **base}}


def agents_dir() -> str:
    return os.path.join(os.path.expanduser("~"), "Library", "LaunchAgents")


def install(run=subprocess.run) -> list:
    import plistlib
    os.makedirs(agents_dir(), exist_ok=True)
    os.makedirs(os.path.join(os.path.expanduser("~"), "Library", "Logs"), exist_ok=True)
    uid, done = os.getuid(), []
    for label in OLD_AGENTS:                      # the "dream workshop"'s agents go, the new ones replace them
        run(["launchctl", "bootout", f"gui/{uid}/{label}"], capture_output=True)
        with contextlib.suppress(OSError):
            os.remove(os.path.join(agents_dir(), label + ".plist"))
    for label, data in plists().items():
        path = os.path.join(agents_dir(), label + ".plist")
        run(["launchctl", "bootout", f"gui/{uid}/{label}"], capture_output=True)
        with open(path, "wb") as f:
            plistlib.dump(data, f)
        run(["launchctl", "bootstrap", f"gui/{uid}", path], capture_output=True)
        done.append(path)
    return done


def uninstall(run=subprocess.run) -> None:
    uid = os.getuid()
    for label in (SERVICE, MENU, *OLD_AGENTS):
        run(["launchctl", "bootout", f"gui/{uid}/{label}"], capture_output=True)
        with contextlib.suppress(OSError):
            os.remove(os.path.join(agents_dir(), label + ".plist"))
    with contextlib.suppress(OSError):
        os.remove(_file("status.json"))


def open_library() -> None:
    import library
    os.makedirs(library.folder(), exist_ok=True)
    subprocess.Popen(["open", library.folder()], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


# ---------- the command ----------
def _say(text: str, **values) -> None:
    print(i18n.t(text, **values))


def _row(s: dict) -> str:
    extra = f"  → {s['clip']}" if s.get("clip") else (f"  ✖ {s.get('error', '')}" if s["state"] == "failed" else "")
    who = f" [{s['archetype']}]" if s.get("archetype") else ""
    where = "☁ " if not here(s) else ("💻☁" if still_first(s) else "💻 ")   # #333: start picture here, video on RunPod
    return f"{s['id']}  {where}{s['state']:<8} {s['world']:<9} {s['title']}{who}{extra}"


def plan(as_json: bool = False) -> dict:
    """The waiting scenes with their estimated time, and how many fit into the next night window."""
    f, s, t = speed(), settings(), 0.0
    rows = []
    q = queue()
    for x in waiting_here(q):
        d = estimate_s(x, f)
        t += d
        rows.append({"id": x["id"], "title": x["title"], "estimate_min": round(d / 60), "total_min": round(t / 60)})
    window = parse_window(s["night"]) if s["night"] else None
    fits = None
    if window:
        a, b = window
        length = (b - a if a < b else b + 1440 - a) * 60
        avg = (t / len(rows)) if rows else estimate_s({"action": "x"}, f)
        fits = int(length // avg)
    cloud = [{"id": x["id"], "title": x["title"]} for x in q if x["state"] == "waiting" and not here(x)]
    return {"scenes": rows, "night": s["night"], "idle_min": s["idle_min"], "per_night": fits, "speed": f,
            "settings": s, "runpod": cloud}


def plan_dream(auto: bool = False) -> int:
    """`dream [--auto]`: one dream planned from the impressions and the memory and queued. 0: queued (or, for the
    service, nothing to do); 1: planning failed – the service tries again an hour later."""
    if auto and (waiting_here(queue()) or not diary.pending() or not settings()["auto_dream"]):
        return 0                                       # something came first, or nothing waits any more
    try:
        scene, how = dream_of_the_day(True)
    except ValueError as e:
        if str(e) == "nothing":
            _say("Nothing to dream from yet: give impressions (impression add) or a story.")
            return 0 if auto else 2
        raise
    except Exception as e:                             # Claude, the budget, the network: not now
        print(f"subconscious: planning failed: {e!r}", flush=True)
        return 1
    scene["auto"] = auto
    enqueue(scene)
    _say("Scene {id} is in the queue: {title}", id=scene["id"], title=scene["title"])
    if how != "claude":
        _say("Claude could not interpret the dream – planned by rule instead.")
    return 0


def _diary(o) -> int:
    """`diary …` – read the dream memory, note what mattered, forget."""
    a = o.action
    if a in ("list", "news", "significant"):
        items = {"list": diary.entries, "news": diary.news, "significant": diary.significant}[a]()
        if o.json:
            print(json.dumps(items, ensure_ascii=False, indent=1))
        elif a == "significant":
            print("\n".join(f"{x['dream']}  {x['motif'] + ': ' if x['motif'] else ''}{x['meaning']}" for x in items)
                  or i18n.t("Nothing counts as meaningful yet."))
        else:
            print("\n".join(f"{e['id']}  {e['at'][:16]}  {e.get('look') or '-':<11} {e['title']}"
                            + (f"  ← {e['continues']}" if e.get("continues") else "") for e in items)
                  or i18n.t("The diary is empty."))
        return 0
    if a == "told":
        n = diary.told([o.id] if o.id else None)
        _say("{n} marked as told.", n=n)
        return 0
    if a == "clear":
        if not o.yes:
            _say("This forgets every dream – again with --yes.")
            return 2
        _say("{n} dreams forgotten.", n=diary.clear())
        return 0
    if a == "note":
        try:
            e = diary.note(o.id, o.text, o.motif, not o.fades)
        except ValueError:
            _say("A note needs a text: what it means and why.")
            return 2
        if e is None:
            _say("No such dream.")
            return 2
        _say("Noted.")
        return 0
    if a == "forget":
        ok = diary.forget(o.id)
        _say("Done.") if ok else _say("No such dream.")
        return 0 if ok else 2
    got = diary.entry(o.id) if a == "show" else diary.why(o.id)
    if got is None:
        _say("No such dream.")
        return 2
    if o.json or a == "show":
        print(json.dumps(got, ensure_ascii=False, indent=1))
        return 0
    print(got["title"])
    for x in got["impressions"]:
        print(f"- {x['text'] or ('📷' if x['photo'] else i18n.t('(forgotten)'))}")
    if got["figures"]:
        print(i18n.t("Archetypes: {k}", k=", ".join(got["figures"])))
    if got["continues"]:
        print(i18n.t("Goes on from: {id}", id=got["continues"]))
    if got["influence"] and not got["impressions"]:
        print(f"- {got['influence']}")
    if got["why"]:
        print(got["why"])
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="dream-subconscious", description="The subconscious (#326): Dream's scenes in the background.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add", help="a scene for the queue")
    a.add_argument("story", nargs="?", default="", help="what happens in the dream (English)")
    a.add_argument("--world", default="", help="style world (its element: see `worlds`); default: chance")
    a.add_argument("--element", default="", help="what hangs in the air of the start picture (instead of the world's)")
    a.add_argument("--archetype", action="append", default=[], help="an archetype's key (see `archetype list`); "
                   "again for a second figure")
    a.add_argument("--look", default="", choices=["", *interpreter.LOOKS], help="the look (default: the interpreter's)")
    a.add_argument("--secs", type=float, default=None, help="about how long (1–20 s; default: the interpreter's)")
    a.add_argument("--way", default="", choices=["", *ways.WAYS], help="#335: how every act is made – motion (video "
                   "model), camera (a move over the picture), journey (Dream's morph); default: the interpreter's")
    a.add_argument("--style", default="", help="a style picture (see `style list`)")
    a.add_argument("--lora", default="", help="#338: a style LoRA (see `loras`), or none (default: the interpreter's)")
    a.add_argument("--model", default="", choices=["", *models.STILL_MODELS], help="#339: what paints the dream's new "
                   "pictures – sdxl or zimage (Z-Image-Turbo; not with archetypes or a style picture); default: chance")
    a.add_argument("--variants", type=int, default=None, help="start pictures to choose from (default: the setting)")
    a.add_argument("--influence", default="", help="an experience or a scene to be dreamed (text or its number)")
    a.add_argument("--climax", default="", help="an extra 2.5 s turn after the action")
    a.add_argument("--write", action="store_true", help="the dream interpreter (Claude) plans the dream")
    a.add_argument("--title", default="")
    for k in ("start", "action"):
        a.add_argument(f"--{k}", default=None, help=f"the prompt of '{k}' as given")
    a.add_argument("--first", action="store_true", help="next in line")
    a.add_argument("--where", default="mac", choices=WHERE, help="made on this Mac (default) or on RunPod (#319)")
    for name in ("list", "status", "plan"):
        p = sub.add_parser(name)
        p.add_argument("--json", action="store_true")
        if name == "plan":
            p.add_argument("--night", help="night window, e.g. 01:00-07:00, or off")
            p.add_argument("--idle", type=int, help="minutes without keyboard or mouse before it works")
            p.add_argument("--need-gb", type=float, help="free memory a scene needs to start")
            p.add_argument("--freeze-max", type=int, help="minutes frozen before it stops")
            p.add_argument("--variants", type=int, help="start pictures to choose from (1–8)")
            p.add_argument("--tween", type=int, choices=finish.TWEENS, help="frames per frame for slow motion (1–4)")
            p.add_argument("--memory", choices=MEMORY_WAYS, help="a photo: painted over closely (close, default) or "
                           "first dreamed away by the video model (dream)")
            p.add_argument("--auto-dream", choices=("on", "off"), help="#334: plan dreams from the impressions itself")
            p.add_argument("--gather", type=float, help="#334: hours impressions gather before a dream is planned")
            p.add_argument("--zimage", choices=("on", "off"), help="#339: Z-Image-Turbo may paint some dreams' pictures")
            p.add_argument("--book", type=int, help="#340: the dream book's port on 127.0.0.1 (0: no dream book)")
    for name in ("remove", "retry"):
        sub.add_parser(name).add_argument("id")
    p = sub.add_parser("place", help="a scene to this Mac or to RunPod")
    p.add_argument("id")
    p.add_argument("where", choices=WHERE)
    sub.add_parser("batch", help="(on the clip pod) make the pod's queue")
    sub.add_parser("cloud", help="scenes on RunPod: plan | run | status | stop | auto | volume (see subconscious_cloud.py)",
                   add_help=False).add_argument("rest", nargs=argparse.REMAINDER)
    p = sub.add_parser("move")
    p.add_argument("id")
    p.add_argument("pos", type=int)
    for name in ("start", "pause", "resume", "stop", "worlds", "loras", "serve", "menubar", "yield", "install", "uninstall",
                 "book"):                          # #340: book opens the dream book
        sub.add_parser(name)
    sub.add_parser("work").add_argument("id")
    p = sub.add_parser("archetype")
    p.add_argument("action", choices=("add", "list", "remove", "picture", "clear", "face", "faces"))
    p.add_argument("name", nargs="?", default="")
    p.add_argument("--about", default="")
    p.add_argument("--signs", default="", help="its signs, e.g. a lantern that burns blue")
    p.add_argument("--picture", action="append", default=[], help="a reference picture (again for more)")
    p.add_argument("--box", default="", help="face: where the face is, x0,y0,x1,y1 as fractions (else: the picture is the face)")
    p = sub.add_parser("style", help="style pictures: the look, never the content")
    p.add_argument("action", choices=("add", "list", "remove"))
    p.add_argument("name", nargs="?", default="")
    p.add_argument("--picture", default="")
    p = sub.add_parser("rules", help="the owner's own rules for the dream interpreter (kept in the config folder)")
    p.add_argument("action", choices=("show", "set", "clear"))
    p.add_argument("--file", default="", help="set: read the rules from this file (else from stdin)")
    sub.add_parser("rife", help="install RIFE (in-between frames for the slow motion, ~440 MB)")
    p = sub.add_parser("impression", help="#332: an impression of the day (kept as given, read before the next dream)")
    p.add_argument("action", choices=("add", "list", "remove"))
    p.add_argument("text", nargs="?", default="")
    p.add_argument("--picture", default="", help="a photo (copied without EXIF)")
    p.add_argument("--kind", default="", choices=[k for k in KINDS if k], help="feeling, scene or dynamic")
    p.add_argument("--ai", action="store_true",
                   help="#340: the picture is AI-made and shows no real person (it may be the start picture itself)")
    p.add_argument("--all", action="store_true", help="list: also those read already")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("dream", help="#334: plan a dream from the impressions and the memory (as add --write)")
    p.add_argument("--auto", action="store_true", help="the service plans it: nothing when a scene waits already")
    p = sub.add_parser("interpret", help="#332: read the pending impressions together now")
    p.add_argument("--json", action="store_true")
    p.add_argument("--rule", action="store_true", help="without Claude")
    p = sub.add_parser("diary", help="#332: the dream memory")
    p.add_argument("action", choices=("list", "show", "why", "note", "significant", "forget", "clear", "news", "told"))
    p.add_argument("id", nargs="?", default="")
    p.add_argument("text", nargs="?", default="", help="note: what it means and why")
    p.add_argument("--motif", default="", help="note: the motif the note is about")
    p.add_argument("--fades", action="store_true", help="note: it did not matter – may fade")
    p.add_argument("--yes", action="store_true", help="clear: really forget every dream")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("influence")
    p.add_argument("action", choices=("add", "list", "remove"))
    p.add_argument("text", nargs="?", default="")
    p.add_argument("--picture", default="", help="a photo: a memory the dream grows from (copied, without EXIF)")
    p.add_argument("--kind", default="", choices=[k for k in KINDS if k], help="feeling, scene or dynamic")
    o = ap.parse_args(argv)
    cmd = o.cmd
    if cmd != "work":
        try:
            if migrate():
                _say("Moved the dream workshop's queue, archetypes and influences to the subconscious.")
        except OSError as e:
            _say("Could not move the dream workshop's folders: {e}", e=e)

    if cmd == "add" and o.write and not (o.story or o.influence or o.start or o.action):
        try:                                           # #332: the day's impressions and the dream memory
            scene, how = dream_of_the_day(True, o.world, o.look, o.secs, o.where, o.variants, o.style, o.archetype,
                                          o.way, o.lora, o.model)
        except ValueError as e:
            _say("Nothing to dream from yet: give impressions (impression add) or a story."
                 if str(e) == "nothing" else "Unknown style world, archetype, look, style picture or style LoRA.")
            return 2
        if how != "claude":
            _say("Claude could not interpret the dream – planned by rule instead.")
        enqueue(scene, o.first)
        _say("Scene {id} is in the queue: {title}", id=scene["id"], title=scene["title"])
        _say("{secs} s of video, look {look}; computing time about {t}.", secs=scene.get("secs", 0),
             look=scene.get("look") or "–", t=_dur(estimate_s(scene, speed())))
        _say("Acts: {ways}", ways=ways_line(scene))
        if scene.get("continues"):
            _say("It goes on from the dream {id}.", id=scene["continues"])
        return 0
    if cmd == "add":
        infl = o.influence
        if infl.isdigit():
            if not 1 <= int(infl) <= len(influences()):
                _say("No such influence.")
                return 2
            infl = influences()[int(infl) - 1]
        try:
            scene, how = new_scene(o.story, o.world, o.element, (o.archetype or [""])[0], infl, o.climax, o.write,
                                   o.title, where=o.where, look=o.look, secs=o.secs, figures=o.archetype[1:],
                                   style=o.style, variants=o.variants, start=o.start, action=o.action, way=o.way,
                                   lora=o.lora, model=o.model)
        except ValueError as e:
            if str(e) == "world":
                _say("Unknown style world (see: dream-subconscious worlds).")
            elif str(e) == "archetype":
                _say("Unknown archetype (see: dream-subconscious archetype list).")
            elif str(e) == "style":
                _say("Unknown style picture (see: dream-subconscious style list).")
            elif str(e) == "lora":
                _say("Unknown style LoRA (see: dream-subconscious loras).")
            else:
                _say("What happens? Give the dream as text, or --write.")
            return 2
        if o.write and how != "claude":
            _say("Claude could not interpret the dream – planned by rule instead.")
        enqueue(scene, o.first)
        _say("Scene {id} is in the queue: {title}", id=scene["id"], title=scene["title"])
        _say("{secs} s of video, look {look}; computing time about {t}.", secs=scene.get("secs", 0),
             look=scene.get("look") or "–", t=_dur(estimate_s(scene, speed())))
        _say("Acts: {ways}", ways=ways_line(scene))
        return 0
    if cmd == "list":
        q = queue()
        if o.json:
            print(json.dumps(q, ensure_ascii=False, indent=1))
        else:
            print("\n".join(_row(s) for s in q) or i18n.t("The queue is empty."))
            left = sum(estimate_s(s, speed()) for s in waiting_here(q))
            if left:
                _say("Computing time of the waiting scenes: about {t}.", t=_dur(left))
        return 0
    if cmd == "status":
        st = status()
        if o.json:
            print(json.dumps(st, ensure_ascii=False, indent=1))
        else:
            print("\n".join(menu(st)["lines"]))
        return 0
    if cmd == "plan":
        try:
            if o.night is not None:
                parse_window(o.night)
        except ValueError:
            _say("Night window like 01:00-07:00, or off.")
            return 2
        if any(v is not None for v in (o.night, o.idle, o.need_gb, o.freeze_max, o.variants, o.tween, o.memory,
                                       o.auto_dream, o.gather, o.zimage, o.book)):
            set_settings(night="" if (o.night or "").lower() == "off" else o.night, idle_min=o.idle,
                         need_gb=o.need_gb, freeze_max_min=o.freeze_max, variants=o.variants, tween=o.tween,
                         memory_way=o.memory,
                         auto_dream=None if o.auto_dream is None else o.auto_dream == "on", gather_h=o.gather,
                         zimage=None if o.zimage is None else o.zimage == "on", book_port=o.book)
        p = plan()
        if o.json:
            print(json.dumps(p, ensure_ascii=False, indent=1))
            return 0
        for r in p["scenes"]:
            print(f"{r['id']}  " + i18n.t("about {n} min (in all {t} min)", n=r["estimate_min"], t=r["total_min"])
                  + f"  {r['title']}")
        _say("Works when idle for {idle} min; night window: {night}.", idle=p["idle_min"], night=p["night"] or "–")
        st = settings()
        if st["auto_dream"]:
            _say("Plans a dream itself once impressions waited {h} h.", h=f"{st['gather_h']:g}")
        else:
            _say("Plans no dream itself (plan --auto-dream on).")
        if st["zimage"]:
            _say("Z-Image-Turbo paints some dreams' pictures, SDXL the others (plan --zimage off).")
        else:
            _say("Only SDXL paints the dreams' pictures (plan --zimage on).")
        if book_port():
            _say("The dream book: {url} (plan --book 0 turns it off).", url=book_url().removesuffix("/?start"))
        else:
            _say("No dream book (plan --book 8795 turns it on).")
        if p["per_night"] is not None:
            _say("About {n} scenes fit into one night window.", n=p["per_night"])
        if p["runpod"]:
            _say("{n} scenes wait for RunPod (dream-subconscious cloud plan).", n=len(p["runpod"]))
        return 0
    if cmd == "place":
        ok = place(o.id, o.where)
        _say("Done.") if ok else _say("No such scene (or it is done already).")
        return 0 if ok else 2
    if cmd == "batch":
        out = batch()
        return 0 if not out["failed"] else 1
    if cmd == "cloud":
        import subconscious_cloud
        return subconscious_cloud.main(o.rest)
    if cmd in ("remove", "retry", "move"):
        if cmd == "remove":
            ok = remove(o.id)
        elif cmd == "retry":
            ok = retry(o.id)
        else:
            ok = move(o.id, o.pos)
        if ok:
            _say("Done.")
        else:
            _say("No such scene.")
        return 0 if ok else 2
    if cmd in ("start", "pause", "resume", "stop"):
        set_mode({"start": "now", "resume": "auto"}.get(cmd, cmd))
        if cmd == "start":
            _say("Works now (until the queue is empty).")
        elif cmd == "pause":
            _say("Paused: frozen, the memory stays taken.")
        elif cmd == "resume":
            _say("Works automatically again.")
        else:
            _say("Stopped: every finished step is kept.")
        return 0
    if cmd == "worlds":
        for k, v in ELEMENTS.items():
            print(f"{k:<9} {v}")
        return 0
    if cmd == "loras":                                 # #338: the style LoRAs a dream may use
        for k, v in styleloras.available().items():
            print(f"{k:<14} {v['strength']:<5} {v['looks']} [{v['licence']}]")
        return 0
    if cmd == "archetype":
        if o.action == "list":
            for k, v in archetypes().items():
                n, f = len(archetype_pictures(k)), len(face_pictures(k))
                pic = (f"🖼×{n}" if n else "…") + (f" ☺×{f}" if f else "")
                signs = f" ✦ {v['signs']}" if v.get("signs") else ""
                print(f"{k:<20} {pic:<9} {v['name']}: {v['about']}{signs}")
            return 0
        key = slug(o.name)
        if o.action in ("face", "faces"):
            if key not in archetypes():
                _say("No such archetype.")
                return 2
            if o.action == "faces":
                n = find_faces(key)
                if not n:
                    _say("No face found (or Claude is not reachable) – add them with: archetype face NAME --picture …")
                    return 2
                _say("Archetype {key} has {n} face crops.", key=key, n=n)
                return 0
            try:
                box = [float(v) for v in o.box.split(",")] if o.box else None
                for pic in o.picture:
                    n = add_face(key, pic, box)
            except ValueError:
                _say("At most {n} face crops, and a box like 0.3,0.1,0.6,0.5.", n=MAX_FACES)
                return 2
            except OSError:
                _say("The picture does not open.")
                return 2
            if not o.picture:
                _say("No such archetype, or no --picture.")
                return 2
            _say("Archetype {key} has {n} face crops.", key=key, n=n)
            return 0
        if o.action == "add":
            try:
                add_archetype(o.name, o.about, o.picture, o.signs)
            except (ValueError, OSError):
                _say("An archetype needs a name and --about (and a picture that opens).")
                return 2
            if o.picture:
                _say("Archetype {key} is kept.", key=key)
            else:
                _say("Archetype {key} is kept – its first scene paints its reference picture.", key=key)
            return 0
        if o.action == "picture":
            if key not in archetypes() or not o.picture:
                _say("No such archetype, or no --picture.")
                return 2
            try:
                for pic in o.picture:
                    n = add_archetype_picture(key, pic)
            except ValueError:
                _say("At most {n} reference pictures.", n=MAX_REFS)
                return 2
            except OSError:
                _say("The picture does not open.")
                return 2
            _say("Archetype {key} has {n} reference pictures.", key=key, n=n)
            return 0
        if o.action == "clear":
            if key not in archetypes():
                _say("No such archetype.")
                return 2
            clear_archetype_pictures(key)
            _say("Done.")
            return 0
        ok = remove_archetype(key)
        _say("Done.") if ok else _say("No such archetype.")
        return 0 if ok else 2
    if cmd == "impression":
        if o.action == "list":
            items = diary.impressions() if o.all else diary.pending()
            if o.json:
                print(json.dumps(items, ensure_ascii=False, indent=1))
            else:
                print("\n".join(f"{x['id']}  {x['at'][5:16]}  {'📷' if x['picture'] else '  '} {x['kind'] or '-':<8} "
                                f"{'✓ ' if x['reading'] else ''}{x['text']}" for x in items)
                      or i18n.t("No impressions waiting."))
            return 0
        if o.action == "add":
            try:
                one = add_impression(o.text, o.picture or None, o.kind, ai=o.ai)
            except ValueError:
                _say("An impression needs a text or --picture.")
                return 2
            except OSError:
                _say("The picture does not open.")
                return 2
            _say("Impression {id} is kept.", id=one["id"])
            return 0
        ok = remove_impression(o.text)
        _say("Done.") if ok else _say("No such impression.")
        return 0 if ok else 2
    if cmd == "dream":
        return plan_dream(o.auto)
    if cmd == "interpret":
        r = read_impressions(not o.rule)
        if r is None:
            _say("No impressions waiting.")
            return 0
        if o.json:
            print(json.dumps(r, ensure_ascii=False, indent=1))
        else:
            print(f"{r['story']}\n{r['meaning']}\n{r['why']}".strip())
        return 0
    if cmd == "diary":
        return _diary(o)
    if cmd == "influence":
        if o.action == "list":
            for i, t in enumerate(influences(), 1):
                print(f"{i:>3}  {'📷' if t['picture'] else '  '} {t['kind'] or '-':<8} {t['text']}")
            return 0
        if o.action == "add":
            try:
                n = add_influence(o.text, o.picture or None, o.kind)
            except ValueError:
                _say("An influence needs a text or --picture.")
                return 2
            except OSError:
                _say("The picture does not open.")
                return 2
            _say("Influence {n} is kept.", n=n)
            return 0
        ok = o.text.isdigit() and remove_influence(int(o.text))
        _say("Done.") if ok else _say("No such influence.")
        return 0 if ok else 2
    if cmd == "style":
        if o.action == "list":
            print("\n".join(styles()) or i18n.t("No style pictures yet."))
            return 0
        if o.action == "add":
            if not slug(o.name) or not o.picture:
                _say("A style picture needs a name and --picture.")
                return 2
            try:
                key = add_style(o.name, o.picture)
            except OSError:
                _say("The picture does not open.")
                return 2
            _say("Style picture {key} is kept.", key=key)
            return 0
        ok = remove_style(o.name)
        _say("Done.") if ok else _say("No such style picture.")
        return 0 if ok else 2
    if cmd == "rules":
        if o.action == "show":
            print(interpreter.own_rules() or i18n.t("No rules of your own yet."))
            return 0
        if o.action == "clear":
            interpreter.set_rules("")
            _say("Done.")
            return 0
        try:
            text = open(o.file, encoding="utf-8").read() if o.file else sys.stdin.read()
        except OSError:
            _say("The file does not open.")
            return 2
        if not text.strip():
            _say("No rules given.")
            return 2
        interpreter.set_rules(text)
        _say("Your rules are kept ({n} characters); the interpreter reads them before every dream.",
             n=len(interpreter.own_rules()))
        return 0
    if cmd == "rife":
        found = finish.rife_binary()
        if not found:
            _say("Downloading RIFE (about 440 MB) …")
            try:
                found = finish.install_rife()
            except Exception as e:  # noqa: BLE001 - the download, the archive: tell and go on with ffmpeg
                _say("RIFE could not be installed ({e}) – ffmpeg makes the in-between frames instead.", e=type(e).__name__)
                return 1
        _say("RIFE is ready: in-between frames ×{n}.", n=settings()["tween"])
        return 0
    if cmd == "serve":
        Service().serve()
        return 0
    if cmd == "book":
        if not open_book():
            _say("The dream book is off (its port is 0).")
            return 1
        return 0
    if cmd == "work":
        return work(o.id)
    if cmd == "menubar":
        import subconscious_menubar
        subconscious_menubar.main()
        return 0
    if cmd == "yield":
        return 0 if give_way() else 1
    if cmd == "install":
        if sys.platform != "darwin":
            _say("Only on a Mac (launchd).")
            return 2
        install()
        _say("The subconscious runs in the background and starts with every login (log: ~/Library/Logs/dream-subconscious.log).")
        return 0
    if cmd == "uninstall":
        if sys.platform == "darwin":
            uninstall()
        _say("The subconscious is off; the queue and the scenes under way stay.")
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
