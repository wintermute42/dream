"""#320: start clips and the autopilot's clips of the style world.

The scene book is the owner's own file and stays private: `scenebook.json` in Dream's config folder (DREAM_CONFIG_DIR,
default ~/.config/dream), written by hand or by "Import" in the library (never shipped, never in this repository). It
names scenes – a style world (`settings.WORLDS`, or a world still to come), a method, a motif, for a dream journey its
stations – and "Make the missing ones" puts every scene without a clip into the clip queue (clipqueue.py: computed only
while the live dream rests). A clip made from a scene carries the scene and its world (`scene`, `world` in its
description); it is a clip like any other: deleted, rolled anew (it keeps its scene) or replaced by an own clip of the
library ("Use for this scene": the own clip takes the scene and its world, the one before keeps only its world).

The autopilot (static/index.html, `apMedia`) now and then asks `POST /library/autoplay`: Dream picks a clip of the
library labelled with the world the band of worlds shows (the one a crossfade is nearer to) and plays it into the dream
as the input "Video", never one of the last few again. No label, no clip: nothing is played. How often follows the
autopilot's liveliness (when apMedia comes); without the autopilot nothing happens.

Every route is Dream Control's or this Mac's (rights.CONTROL_ONLY: `/library/...`). Nothing here loads PyTorch."""
import json
import os
import random
import re

from fastapi import Request
from fastapi.responses import JSONResponse

import clipqueue
import hub
import library
import paths
import settings
from web import app

SLUG = re.compile(r"[a-z0-9][a-z0-9-]{0,39}")
MAX_SCENES, MAX_TEXT = 200, 500
SUFFIX = "dreamlike, surreal"                     # every scene's motif ends with it (the owner's rule for the start clips)
RECENT = 3                                        # the autopilot never plays one of its last few clips again
recent: list = []


def file() -> str:
    return os.path.join(paths.config_dir(), "scenebook.json")


def _text(v) -> str:
    return " ".join(str(v).split())[:MAX_TEXT] if isinstance(v, str) else ""


def parse(data) -> dict | str:
    """A scene book as Dream keeps it, or the code of what is wrong with it (shown in the panel)."""
    if not isinstance(data, dict) or not isinstance(data.get("scenes"), list):
        return "book"
    if not 1 <= len(data["scenes"]) <= MAX_SCENES:
        return "scenes"
    suffix = _text(data["suffix"]) if isinstance(data.get("suffix"), str) else SUFFIX
    styles = ("", *clipqueue.STYLE_MODELS, *clipqueue.TEXT_STYLES)
    scenes, ids = [], set()
    for s in data["scenes"]:
        if not isinstance(s, dict):
            return "scene"
        sid, world, prompt = str(s.get("id") or ""), str(s.get("world") or ""), _text(s.get("prompt"))
        if not SLUG.fullmatch(sid) or sid in ids:
            return "id"
        if not SLUG.fullmatch(world):              # a world still to come is kept: its clips play once it is there
            return "world"
        if s.get("method") not in library.METHODS:
            return "smethod"
        if not prompt:
            return "sprompt"
        stations = s.get("stations") or []
        if not isinstance(stations, list) or not all(isinstance(x, str) for x in stations) or len(stations) > clipqueue.STATIONS[1] - 1:
            return "sstations"
        style = s.get("style") or ""
        if style not in styles:
            return "sstyle"
        ids.add(sid)
        scenes.append({"id": sid, "world": world, "method": s["method"], "prompt": prompt, "style": style,
                       "stations": [t for t in (_text(x) for x in stations) if t]})
    return {"version": 1, "suffix": suffix, "scenes": scenes}


def load() -> dict | None:
    try:
        with open(file(), encoding="utf-8") as f:
            book = parse(json.load(f))
    except (OSError, ValueError):
        return None
    return book if isinstance(book, dict) else None


def save(book: dict):
    """Into the config folder, readable only by the owner (the scene book is private)."""
    os.makedirs(paths.config_dir(), exist_ok=True)
    tmp = file() + ".tmp"
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(book, f, ensure_ascii=False, indent=1)
    os.replace(tmp, file())


def worded(prompt: str, suffix: str) -> str:
    return prompt if not suffix or prompt.lower().rstrip(" .").endswith(suffix.lower()) else f"{prompt}, {suffix}"


def method_for(scene) -> str:
    """The scene's method; real motion (#318) as a dream journey while Dream cannot make it yet (the concept's rule)."""
    m = scene["method"]
    return m if m in clipqueue.READY else "journey"


def job_of(scene, suffix) -> dict:
    method = method_for(scene)
    prompt = worded(scene["prompt"], suffix)
    extra = {"scene": scene["id"], "world": scene["world"]}
    if method == "journey":                       # a journey needs 2–4 motifs: the scene's, or its one motif twice
        rest = [worded(t, suffix) for t in scene["stations"]] or [prompt]
        extra["stations"] = [prompt, *rest][:clipqueue.STATIONS[1]]
    return clipqueue.new_job(method, prompt, scene["style"], clipqueue.model_for(scene["style"]), **extra)


def by_scene() -> dict:
    """The clip of every scene that has one (the newest, should two claim it)."""
    out = {}
    for m in library.clips():                     # newest first
        if m.get("scene") and m["scene"] not in out:
            out[m["scene"]] = m
    return out


def queued() -> set:
    return {j.get("scene") for j in clipqueue.q["jobs"] if j.get("scene") and not j.get("replaces")}


def world_now(state=None) -> str:
    """The world the band of worlds shows: while a crossfade runs, the one it is nearer to."""
    s = hub.state if state is None else state
    mix = float(s.get("world_mix") or 0)
    return str(s.get("world_to") if mix >= 0.5 and s.get("world_to") else s.get("world") or "")


def pick(clips, world, last, rnd=random.random):
    """A clip of the world, never one of the last few (unless there are no others)."""
    mine = [c for c in clips if c.get("world") == world]
    fresh = [c for c in mine if c["id"] not in last] or [c for c in mine if c["id"] != (last[-1] if last else None)] or mine
    return fresh[int(rnd() * len(fresh)) % len(fresh)] if fresh else None


def _error(code: str, status: int = 400):
    return JSONResponse({"error": code}, status_code=status)


# ---------- routes ----------
@app.get("/library/scenes")
def scenes_list():
    """The scene book with each scene's clip (or none) – for the panel and Dream Control only (CONTROL_ONLY)."""
    exists = os.path.isfile(file())
    book = load()
    if not book:
        return {"book": False, "broken": exists, "scenes": [], "worlds": list(settings.WORLDS)}
    have, wait = by_scene(), queued()
    out = []
    for s in book["scenes"]:
        c = have.get(s["id"])
        out.append({**s, "clip": library.public(c) if c else None, "queued": s["id"] in wait,
                    "made_as": method_for(s)})
    return {"book": True, "scenes": out, "worlds": list(settings.WORLDS)}


@app.post("/library/scenes/import")
async def scenes_import(request: Request):
    """A scene book (the JSON itself) into the config folder; it replaces the one before. Clips stay as they are."""
    try:
        body = await request.json()
    except ValueError:
        return _error("book")
    book = parse(body)
    if isinstance(book, str):
        return _error(book)
    save(book)
    await library.changed()
    return {"scenes": len(book["scenes"])}


@app.post("/library/scenes/make")
async def scenes_make():
    """Every scene without a clip (and not queued already) into the clip queue."""
    book = load()
    if not book:
        return _error("nobook", 404)
    have, wait = by_scene(), queued()
    todo = [s for s in book["scenes"] if s["id"] not in have and s["id"] not in wait]
    if len(clipqueue.q["jobs"]) + len(todo) > clipqueue.MAX_JOBS:
        return _error("full")
    jobs = [job_of(s, book["suffix"]) for s in todo]
    if jobs:
        clipqueue.q["jobs"].extend(jobs)
        clipqueue.save()
        await clipqueue.tell()
    return {"added": len(jobs)}


@app.post("/library/{cid}/scene")
async def library_scene(cid: str, request: Request):
    """An own clip takes a scene's place: it gets the scene and its world; the scene's clip before keeps its world."""
    try:
        body = await request.json()
    except ValueError:
        body = {}
    sid = str(body.get("scene") or "") if isinstance(body, dict) else ""
    book = load()
    scene = next((s for s in (book or {}).get("scenes", []) if s["id"] == sid), None)
    if not scene:
        return _error("scene")
    if not library.meta(cid):
        return _error("gone", 404)
    for m in library.clips():
        if m.get("scene") == sid and m["id"] != cid:
            library.relabel(m["id"], scene=None)
    library.relabel(cid, scene=sid, world=scene["world"])
    await library.changed()
    return {"ok": True}


@app.post("/library/autoplay")
async def library_autoplay():
    """The autopilot: a clip of the world shown now into the dream (input "Video"), or nothing when there is none."""
    world = world_now()
    c = pick(library.clips(), world, recent)
    if not c:
        return {"clip": None, "world": world}
    recent.append(c["id"])
    del recent[:-RECENT]
    await hub.broadcast({"cmd": "media", "arg": {"kind": "vid", "url": f"/library/file/{c['id']}.mp4"}})
    return {"clip": c["id"], "world": world}
