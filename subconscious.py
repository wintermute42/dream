"""#326 The subconscious: while the owner does not need this Mac, it dreams scenes of 7–10 s for the clip library
(library.py) – not loops but scenes with a small dramaturgy: they form out of the element of a style world (smoke,
aurora, ink …), play a dream action and dissolve into the element again. A background service with a queue of its own,
outside Dream: `dream-subconscious` (this file behind a small shell script) fills, plans and steers it.

A scene, step by step (each kept the moment it is done – see `run_scene`):
  portrait  an archetype without a reference picture gets one first (SDXL), kept with the archetype for every scene
  memory    #327, only with an influence's photo: the video model lets the photo become a dream (25 frames); a late,
            changed frame is what the start picture grows from – the photo itself is never part of the clip
  start     the start picture: SDXL 1.0 + refiner, film look, 35 steps (render.make_still; #327: the archetype's
            reference pictures through the IP-Adapter, mixed with new weights every scene and weaker than a copy;
            from the memory's frame when there is one)
  action    5 s of the dream action in one go (Wan 2.2 TI2V-5B, 121 frames – the most a 32 GB Mac makes at once)
  climax    optional, 2.5 s more from the action's last frame (61 frames)
  dissolve  ~1 s: the last frame dissolves into the element (25 frames)
  emerge    ~1 s: the start picture dissolves into the element – played backwards, the scene forms out of it
  join      forward only: emerge reversed + action + climax + dissolve → a clip of the library (mp4, jpg, json)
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

import i18n
import paths

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 24
ACTS = (("action", 121), ("climax", 61), ("dissolve", 25), ("emerge", 25))     # in the order they are made
STEPS = 30                                     # steps of the video model per act (as #318)
STEP_S = {25: 20.0, 61: 55.0, 121: 130.0}      # seconds per step on a 32 GB Mac (#318, measured 2026-12-04)
STILL_S = 75.0                                 # SDXL + refiner, 35 steps
JOIN_S = 20.0
DEFAULTS = {"night": "", "idle_min": 5, "need_gb": 18.0, "low_gb": 2.0, "freeze_max_min": 10}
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

# what each style world (settings.WORLDS) is made of: a scene forms out of it and dissolves into it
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
    "organic": "unfurling fern fronds and moss",
}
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
    "organic": "moss green, fern green and warm earth",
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
    return {k: s[k] for k in DEFAULTS}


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


def add_archetype(name: str, about: str, pictures=()) -> str:
    key = slug(name)
    if not key or not about.strip():
        raise ValueError("archetype")
    all_ = archetypes()
    all_[key] = {"name": name.strip()[:80], "about": about.strip()[:600]}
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
    for p in archetype_pictures(key):
        with contextlib.suppress(OSError):
            os.remove(p)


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
def element_of(world: str, element: str = "") -> str:
    return (element or "").strip() or ELEMENTS.get(world, ELEMENTS["smoke"])


def acts_by_rule(story: str, element: str, who: str = "", climax: str = "", influence: str = "") -> dict:
    """The acts' prompts without a language model: the story, the figure, the element."""
    figure = f"{who}, " if who else ""
    dream = f", echoing {influence}" if influence else ""
    return {"title": story[:60],
            "start": f"{figure}{story}{dream}, a surreal dream scene, {element} in the air",
            "action": f"{figure}{story}, surreal and dreamlike, {element} moving around"
                      + (", slow calm gestures, the face calm and clear" if who else ""),
            "climax": climax,
            "dissolve": f"the figure and the whole room dissolve completely into {element}, every shape is gone, "
                        f"at the end nothing but {element} fills the whole frame"}


SYSTEM = """You write the acts of a short surreal dream scene (7-10 seconds) for a video model.
The scene forms out of an element, plays one dream action and dissolves into the element again. Write English prompts:
- start: the opening still (subject, place, light, camera, mood) - painted by SDXL with a film look. The place and the
  scene's main motif (with how they look, e.g. glowing) are in this picture already - the video model hardly adds them
  later.
- action: what moves during 5 seconds, from that picture on (one clear, slow, strange movement; camera movement allowed).
  A figure with a face moves calmly - slow gestures, at most a slow turn of the head, never a fast spin or turn of the
  body (the video model warps a face in fast motion into a mask); the surreal happens around the figure.
- climax: an optional surreal turn for 2.5 more seconds ("" when the scene needs none); a face stays calm here too.
- dissolve: how the last picture dissolves completely into the element - the figure and every object vanish, at the end
  nothing but the element fills the whole frame (used backwards for the beginning too, so the scene forms out of it).
- title: 2-6 words.
Style: dreamlike, surreal, psychedelic and absurd; realistic or pseudo-realistic is welcome; never kitsch, never a
comic or cartoon look (at most artistic anime); always artistically interesting. Adult audience. If an archetype is
given, keep the figure exactly as described so it is recognisable; read an influence as a dream would - symbolic,
displaced, never literal. Keep the style world's colours in every act (they are given) - a climax never changes the
palette. An influence may be a feeling (it sets the mood and the light), a scene (it gives place and
symbols) or a dynamic (it sets how things move). If a photo comes with it, it is a memory: never describe the photo as
it is and never name a real person, a place or a text in it - take its mood, its symbols, its colours and its motion
and let the dream make something else of them. Each prompt at most 60 words."""

SCHEMA = {"type": "object", "additionalProperties": False, "required": ["title", "start", "action", "climax", "dissolve"],
          "properties": {k: {"type": "string"} for k in ("title", "start", "action", "climax", "dissolve")}}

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


def acts_by_claude(story: str, world: str, element: str, arch: dict | None, influence, climax: str) -> dict | None:
    """Claude writes the acts (claude.py: the owner's sign-in, budget and ledger); None without Claude. `influence`: a
    text, or an influence of `influences()` – its photo goes along as a memory to read."""
    import claude
    infl = influence if isinstance(influence, dict) else {"text": influence or "", "kind": "", "picture": ""}
    ask = [f"Style world: {world} - its element: {element}; its colours: {COLOURS.get(world, 'free')}."]
    if story:
        ask.append(f"The dream: {story}")
    if arch:
        ask.append(f"Archetype: {arch['name']} - {arch['about']}")
    if infl["text"]:
        ask.append(f"Influence ({infl['kind'] or 'free'}): {infl['text']}")
    if climax:
        ask.append(f"Climax wanted: {climax}")
    content: list = ["\n".join(ask)]
    pic = memory_picture(infl["picture"]) if infl.get("picture") else None
    if pic is not None:
        content = ["A memory to dream from (the photo below):", pic, content[0]]
    out = claude.ask("subconscious", "write", SYSTEM, content if pic is not None else content[0], schema=SCHEMA,
                     max_tokens=1500, timeout=90.0)
    if not out:
        return None
    return {k: str(out["data"].get(k, "")).strip()[:600] for k in SCHEMA["required"]}


def new_scene(story: str = "", world: str = "", element: str = "", archetype: str = "", influence="",
              climax: str = "", write: bool = False, title: str = "", where: str = "mac", **given) -> tuple:
    """A scene for the queue (and how its acts were written: "given", "claude" or "rule"). `influence`: a text or an
    influence of `influences()` (#327: with a photo the scene first dreams from that memory)."""
    import settings as dream_settings
    if where not in WHERE:
        raise ValueError("where")
    worlds = dream_settings.WORLDS
    world = world or random.choice(worlds)
    if world not in worlds and world not in ELEMENTS:
        raise ValueError("world")
    arch = None
    if archetype:
        arch = archetypes().get(archetype)
        if arch is None:
            raise ValueError("archetype")
    infl = influence if isinstance(influence, dict) else {"text": influence or "", "kind": "", "picture": ""}
    text = infl["text"]
    el = element_of(world, element)
    who = f"{arch['name']} ({arch['about']})" if arch else ""
    how, acts = "rule", None
    if write:
        acts = acts_by_claude(story, world, el, arch, infl, climax)
        how = "claude" if acts else "rule"
    if acts is None:
        if not story and not given.get("action") and not text and not infl.get("picture"):
            raise ValueError("story")
        acts = acts_by_rule(story or given.get("action") or "a remembered moment, half forgotten", el, who, climax,
                            text)
    for k in ("start", "action", "climax", "dissolve", "emerge"):
        if given.get(k) is not None:
            acts[k] = given[k].strip()[:600]
            how = "given" if how == "rule" else how
    rule = acts_by_rule(story or acts.get("action") or "a dream", el, who, climax, text)
    for k in ("start", "action", "dissolve"):           # never a scene without one of its acts (it would fail at the end)
        acts[k] = (acts.get(k) or "").strip() or rule[k]
    scene = {"id": uuid.uuid4().hex[:8], "title": (title or acts.get("title") or story or text)[:80], "world": world,
             "element": el, "archetype": archetype or "", "influence": text[:600], "kind": infl.get("kind", ""),
             "memory": infl.get("picture", ""), "start": acts["start"],
             "action": acts["action"], "climax": acts.get("climax", ""), "dissolve": acts["dissolve"],
             "emerge": acts.get("emerge") or acts["dissolve"], "seed": random.randrange(1, 2**31), "state": "waiting",
             "where": where,
             "added": time.strftime("%Y-%m-%dT%H:%M:%S")}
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


def here(s: dict) -> bool:
    """Whether this Mac's service makes the scene (a scene for RunPod waits for `dream-subconscious cloud run`)."""
    return s.get("where", "mac") == "mac"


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
    out = []
    if scene.get("archetype") and not archetype_pictures(scene["archetype"]):
        out.append(("portrait", 35, STILL_S / 35))
    if scene.get("memory"):
        out.append(("memory", STEPS, STEP_S[MEMORY_FRAMES]))
    out.append(("start", 35, STILL_S / 35))
    for act, frames in ACTS:
        if scene.get(act):
            out.append((act, STEPS, STEP_S[frames]))
    out.append(("element", 35, STILL_S / 35))     # #327: the pure element the scene fades out into and forms from
    out.append(("join", 1, JOIN_S))
    return out


def estimate_s(scene: dict, speed: float = 1.0) -> float:
    return sum(n * s for _, n, s in parts_of(scene)) * speed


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
    done = set(prog.get("done", []))
    for part, n, s in parts_of(scene):
        if part in done:
            continue
        if part == prog.get("part") and not seen:
            seen = True
            rate = prog.get("rate") or s * factor
            left += max(0, n - int(prog.get("step", 0))) * rate
        else:
            left += n * s * factor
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


# ---------- the service ----------
class Service:
    """`serve`: one look every TICK_S – starts, freezes, thaws and stops the worker (a process of its own)."""

    def __init__(self, probes: Probes | None = None, spawn=None, kill=None):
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

    def _spawn(self, sid: str):
        proc = subprocess.Popen([sys.executable, os.path.join(HERE, "subconscious.py"), "work", sid], cwd=HERE,
                                stdin=subprocess.DEVNULL, start_new_session=True)
        if sys.platform == "darwin":                  # the Mac stays awake while a scene is made (not the display)
            with contextlib.suppress(OSError):
                self.caffeinate = subprocess.Popen(["caffeinate", "-i", "-w", str(proc.pid)],
                                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return proc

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
        if c["mode"] == "now" and not c["work"]:
            set_mode("auto")                           # "Start" lasts until the queue is empty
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
            change(sid, lambda s: s.update(state="done", clip=prog["clip"], made=time.strftime("%Y-%m-%dT%H:%M:%S")))
            with contextlib.suppress(OSError):
                shutil.rmtree(scene_dir(sid))
            self.scene = None
            print(f"subconscious: scene {sid} done → {prog['clip']}", flush=True)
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
        _write(_file("status.json"), st)

    def serve(self):
        print("subconscious: on", flush=True)
        old = _read(_file("status.json"), {}).get("pid")
        if old and kill_worker(int(old)):             # a worker left by a service that ended: it starts again cleanly
            print(f"subconscious: ended the worker {old} left behind", flush=True)
        signal.signal(signal.SIGTERM, lambda *a: (self.stop(), sys.exit(0)))
        while True:
            try:
                self.tick()
            except Exception as e:                    # never ends the service
                print(f"subconscious: {e!r}", flush=True)
            time.sleep(TICK_S)


def status() -> dict:
    """The service's last status, or {"service": None} when it does not run."""
    st = _read(_file("status.json"), {})
    if not st or time.time() - float(st.get("updated", 0)) > 15:
        return {"service": None, "mode": mode(), "waiting": len(waiting_here(queue()))}
    return st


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

    def still(self, prompt, seed, refs, weights, init, step):
        import render
        return render.make_still(prompt, seed, refs=refs, weights=weights, init=init, step=step)

    def motion(self, start, prompt, seed, frames, step, checkpoint, guidance=None):
        import render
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
    for ext in ("", ".prompt", ".part", ".prompt.part"):
        with contextlib.suppress(OSError):
            os.remove(os.path.join(folder, f"{act}.ckpt{ext}"))


def portrait_prompt(arch: dict) -> str:
    return f"portrait of {arch['name']}, {arch['about']}, full figure, plain dark background, character reference"


MEMORY_FRAMES = 25      # #327: the memory's own short video (never part of the clip)
FADE = 12               # the last ~0.5 s of dissolving (and forming) cross into the pure element: the figure is gone
GONE_GUIDANCE = 7.0     # dissolving and forming follow their prompt more strictly than the action (5.0)


def act_prompt(scene: dict, act: str) -> str:
    """What the video model reads for an act: its prompt, the world's colours, and for dissolving and forming the end
    that nothing but the element is left."""
    out = scene[act]
    if act in ("action", "climax") and scene.get("archetype") and out:     # a fast turn warps a face (Mac run 2026-12-04)
        out += ", the figure moves slowly and calmly, its face stays undistorted"
    if act in ("dissolve", "emerge"):
        out += f", in the end only {scene['element']} fills the frame, no figure left"
    colours = COLOURS.get(scene.get("world", ""))
    return f"{out}, colours: {colours}" if colours else out


def element_prompt(scene: dict) -> str:
    colours = COLOURS.get(scene.get("world", ""))
    return f"{scene['element']} filling the whole frame, abstract, no figure, no objects" + (
        f", {colours}" if colours else "")


def into_element(frames: list, element) -> list:
    """The last FADE frames cross softly into the element picture (the last one is the element)."""
    if not frames:
        return frames
    from PIL import Image
    el = element.convert("RGB").resize(frames[0].size)
    n = min(FADE, len(frames))
    out = list(frames[:-n])
    for i, f in enumerate(frames[-n:], 1):
        out.append(Image.blend(f.convert("RGB"), el, i / n))
    return out
MEMORY_AT = 0.85        # the frame the start picture grows from: late, already a dream
STILL_SIZE = (1344, 768)  # render.STILL["size"] (not imported here: render.py loads PyTorch)


def memory_prompt(scene: dict) -> str:
    return (f"the remembered moment slowly turns into a dream, it melts and shifts towards: {scene['start']}, "
            f"{scene['element']} rising")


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


def run_scene(scene: dict, painter=None, report=None) -> str:
    """Makes the scene (or goes on with it) and adds it to the library; returns the clip's id. report(part, step,
    steps, done) after every step. Each part checks what is kept already and starts where it ended."""
    from PIL import Image
    painter = painter or Painter()
    folder = scene_dir(scene["id"])
    os.makedirs(folder, mode=0o700, exist_ok=True)
    done: list = [p for p in ("element", "memory", "start", *(a for a, _ in ACTS)) if os.path.exists(
        os.path.join(folder, p + ".png" if p in ("element", "memory", "start") else p))]

    def tell(part, i, n):
        if report:
            report(part, i, n, list(done))

    def stepper(part):
        return lambda i, n: tell(part, i + 1, n)

    refs, weights = [], []
    if scene.get("archetype"):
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
    if scene.get("memory"):
        init = remembered(scene, folder, painter, tell, stepper("memory"))
        if "memory" not in done:
            done.append("memory")
    start_png = os.path.join(folder, "start.png")
    if not os.path.isfile(start_png):
        tell("start", 0, 35)
        _save_png(painter.still(scene["start"], scene["seed"], refs, weights, init, stepper("start")), start_png)
    start = Image.open(start_png).convert("RGB")
    if "start" not in done:
        done.append("start")
    made: dict = {}
    for k, (act, frames) in enumerate(ACTS):
        if not scene.get(act):
            continue
        kept = os.path.join(folder, act)
        if os.path.isdir(kept):
            made[act] = _frames_of(kept)
            continue
        src = start if act in ("action", "emerge") else (made.get("climax") or made["action"])[-1]
        tell(act, 0, STEPS)
        out = painter.motion(src, act_prompt(scene, act), scene["seed"] + k, frames, stepper(act),
                             os.path.join(folder, act + ".ckpt"),
                             guidance=GONE_GUIDANCE if act in ("dissolve", "emerge") else None)
        _keep_act(folder, act, out)
        made[act] = _frames_of(kept)
        done.append(act)
    element_png = os.path.join(folder, "element.png")
    if not os.path.isfile(element_png):
        tell("element", 0, 35)
        _save_png(painter.still(element_prompt(scene), scene["seed"] + 55, [], [], None, stepper("element")), element_png)
        done.append("element")
    element = Image.open(element_png).convert("RGB")
    tell("join", 0, 1)
    seq = (into_element(made["emerge"], element)[::-1] + made["action"][1:] + made.get("climax", [])[1:]
           + into_element(made["dissolve"], element)[1:])
    if not any(s["id"] == scene["id"] for s in queue()):
        raise SceneError("removed from the queue")
    import library
    cid = library.new_id(scene["title"], "")
    w, h = seq[0].size
    info = {"prompt": scene["title"], "style": "", "method": "scene", "model": "sdxl", "seed": scene["seed"], "w": w,
            "h": h, "world": scene["world"], "element": scene["element"], "loop": "plain",
            "secs": round(len(seq) / FPS, 1), "acts": {a: scene[a] for a in ("start", "action", "climax", "dissolve")}}
    if scene.get("archetype"):
        info["archetype"] = scene["archetype"]
    library.add(cid, [_jpeg(f) for f in seq], info, FPS, thumb=_jpeg(start))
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
        if prog["rate"] and i == n and part not in ("join",):
            expected = dict((p, s) for p, _, s in parts_of(scene)).get(part)
            learn_speed(prog["rate"], expected or 0)
    try:
        cid = run_scene(scene, report=report)
    except Exception as e:
        prog["error"] = f"{type(e).__name__}: {e}"[:300]
        _write(path, prog)
        print(f"subconscious: scene {sid}: {prog['error']}", flush=True)
        return 2 if isinstance(e, SceneError) else 3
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
              "dissolve": lambda: i18n.t("Dissolving"), "emerge": lambda: i18n.t("Forming"),
              "join": lambda: i18n.t("Joining")}
WHY = {"working": lambda: i18n.t("Dreaming"), "busy": lambda: i18n.t("Frozen – you are at the Mac"),
       "paused": lambda: i18n.t("Paused (frozen)"), "stopped": lambda: i18n.t("Stopped"),
       "dream": lambda: i18n.t("Waits – Dream runs"), "battery": lambda: i18n.t("Waits – on battery"),
       "power": lambda: i18n.t("Waits – power source unknown"), "empty": lambda: i18n.t("The queue is empty"),
       "memory": lambda: i18n.t("Waits – too little free memory"), "long": lambda: i18n.t("Stopped – frozen too long"),
       "rest": lambda: i18n.t("Waits a minute after a failed attempt")}


def menu(st: dict) -> dict:
    """What the menu bar shows: the title beside the star, lines to read, and the actions (key, label, enabled)."""
    m, scene, worker = st.get("mode", "auto"), st.get("scene"), st.get("worker", "none")
    if not st.get("service"):
        title, lines = "✺ –", [i18n.t("The subconscious is off (dream-subconscious install)")]
    else:
        why = st.get("why", "")
        lines = [WHY[why]() if why in WHY else i18n.t("Waits")]
        title = "✺"
        if scene:
            pct = round(100 * float(scene.get("progress", 0)))
            title = f"✺ {pct}%" + (" ❄" if worker == "frozen" else "")
            lines += [f"“{scene.get('title', '')}”",
                      i18n.t("{part} ({nr}/{parts}) · step {step}/{steps}", part=PART_NAMES.get(scene.get("part"), PART_NAMES["start"])(),
                             nr=scene.get("nr", 1), parts=scene.get("parts", 1), step=scene.get("step", 0), steps=scene.get("steps", 0)),
                      i18n.t("{pct} % · about {left} left", pct=pct, left=_dur(float(scene.get("left_s", 0))))]
        lines.append(i18n.t("Queue: {n} scenes", n=st.get("waiting", 0)))
    acts = [("now", i18n.t("▶ Start now"), m != "now"),
            ("pause", i18n.t("⏸ Pause (freeze)"), m != "pause"),
            ("stop", i18n.t("■ Stop (every step is kept)"), m != "stop"),
            ("auto", i18n.t("↺ Automatic"), m != "auto"),
            ("library", i18n.t("Open the library"), True)]
    return {"title": title, "lines": lines, "actions": acts}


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
    where = "☁ " if not here(s) else "💻 "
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
        avg = (t / len(rows)) if rows else estimate_s({"action": "x", "dissolve": "x", "emerge": "x"}, f)
        fits = int(length // avg)
    cloud = [{"id": x["id"], "title": x["title"]} for x in q if x["state"] == "waiting" and not here(x)]
    return {"scenes": rows, "night": s["night"], "idle_min": s["idle_min"], "per_night": fits, "speed": f,
            "settings": s, "runpod": cloud}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="dream-subconscious", description="The subconscious (#326): Dream's scenes in the background.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add", help="a scene for the queue")
    a.add_argument("story", nargs="?", default="", help="what happens in the dream (English)")
    a.add_argument("--world", default="", help="style world (its element: see `worlds`); default: chance")
    a.add_argument("--element", default="", help="what the scene forms out of and dissolves into (instead of the world's)")
    a.add_argument("--archetype", default="", help="an archetype's key (see `archetype list`)")
    a.add_argument("--influence", default="", help="an experience or a scene to be dreamed (text or its number)")
    a.add_argument("--climax", default="", help="an extra 2.5 s turn after the action")
    a.add_argument("--write", action="store_true", help="Claude writes the acts' prompts")
    a.add_argument("--title", default="")
    for k in ("start", "action", "dissolve", "emerge"):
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
    for name in ("remove", "retry"):
        sub.add_parser(name).add_argument("id")
    p = sub.add_parser("place", help="a scene to this Mac or to RunPod")
    p.add_argument("id")
    p.add_argument("where", choices=WHERE)
    sub.add_parser("batch", help="(on the clip pod) make the pod's queue")
    sub.add_parser("cloud", help="scenes on RunPod: plan | run | status | stop (see subconscious_cloud.py)",
                   add_help=False).add_argument("rest", nargs=argparse.REMAINDER)
    p = sub.add_parser("move")
    p.add_argument("id")
    p.add_argument("pos", type=int)
    for name in ("start", "pause", "resume", "stop", "worlds", "serve", "menubar", "yield", "install", "uninstall"):
        sub.add_parser(name)
    sub.add_parser("work").add_argument("id")
    p = sub.add_parser("archetype")
    p.add_argument("action", choices=("add", "list", "remove", "picture", "clear"))
    p.add_argument("name", nargs="?", default="")
    p.add_argument("--about", default="")
    p.add_argument("--picture", action="append", default=[], help="a reference picture (again for more)")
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

    if cmd == "add":
        infl = o.influence
        if infl.isdigit():
            if not 1 <= int(infl) <= len(influences()):
                _say("No such influence.")
                return 2
            infl = influences()[int(infl) - 1]
        try:
            scene, how = new_scene(o.story, o.world, o.element, o.archetype, infl, o.climax, o.write, o.title,
                                   where=o.where, start=o.start, action=o.action, dissolve=o.dissolve, emerge=o.emerge)
        except ValueError as e:
            if str(e) == "world":
                _say("Unknown style world (see: dream-subconscious worlds).")
            elif str(e) == "archetype":
                _say("Unknown archetype (see: dream-subconscious archetype list).")
            else:
                _say("What happens? Give the dream as text, or --write.")
            return 2
        if o.write and how != "claude":
            _say("Claude could not write the acts – written by rule instead.")
        enqueue(scene, o.first)
        _say("Scene {id} is in the queue: {title}", id=scene["id"], title=scene["title"])
        return 0
    if cmd == "list":
        q = queue()
        if o.json:
            print(json.dumps(q, ensure_ascii=False, indent=1))
        else:
            print("\n".join(_row(s) for s in q) or i18n.t("The queue is empty."))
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
        if any(v is not None for v in (o.night, o.idle, o.need_gb, o.freeze_max)):
            set_settings(night="" if (o.night or "").lower() == "off" else o.night, idle_min=o.idle,
                         need_gb=o.need_gb, freeze_max_min=o.freeze_max)
        p = plan()
        if o.json:
            print(json.dumps(p, ensure_ascii=False, indent=1))
            return 0
        for r in p["scenes"]:
            print(f"{r['id']}  " + i18n.t("about {n} min (in all {t} min)", n=r["estimate_min"], t=r["total_min"])
                  + f"  {r['title']}")
        _say("Works when idle for {idle} min; night window: {night}.", idle=p["idle_min"], night=p["night"] or "–")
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
    if cmd == "archetype":
        if o.action == "list":
            for k, v in archetypes().items():
                n = len(archetype_pictures(k))
                pic = f"🖼×{n}" if n else "…"
                print(f"{k:<20} {pic:<4} {v['name']}: {v['about']}")
            return 0
        key = slug(o.name)
        if o.action == "add":
            try:
                add_archetype(o.name, o.about, o.picture)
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
    if cmd == "serve":
        Service().serve()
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
