"""#316: the clip library – clips kept for good in the folder `Library` under Dream's save folder (DREAM_SAVE_DIR,
default ~/Pictures/Dream/Library), unlike the gallery (the last few, until Dream restarts). Per clip three files with one
name: the video (`<id>.mp4`, a seamless loop), a picture for the tiles (`<id>.jpg`) and what it was made from
(`<id>.json`: motif, style, method, model, licence, seed, date, size); "Sharpen" adds `<id>-1080p.mp4`.

The clips are made by the clip queue (clipqueue.py); here they are listed, played into the dream (input "Video"),
deleted, replaced and shown in the Finder. Every route is Dream Control's or this Mac's (rights.CONTROL_ONLY,
LOCAL_ONLY): a guest makes single clips as before (the gallery), never anything here. Nothing here loads PyTorch."""
import contextlib
import io
import json
import os
import re
import subprocess
import sys
import time
import uuid

from fastapi.responses import FileResponse, JSONResponse, Response
from PIL import Image

import hub
import paths
from web import app

METHODS = ("camera", "journey", "motion", "scene")  # camera ride (today's clip), dream journey (#317), real motion (#318: Wan 2.2),
                                                   # #326: a dream scene of the dream workshop (workshop.py, made outside Dream)
ID = re.compile(r"[0-9]{8}-[0-9]{6}-[a-z0-9-]{0,48}[0-9a-f]{4}")
FILE = re.compile(r"(" + ID.pattern + r")(\.mp4|\.jpg|-1080p\.mp4)")
SECS = 5                                           # every clip of the library lasts 5 s (owner 2026-12-03)
SHARP_HEIGHT = 1080
LICENCES = {"sd-turbo": "Stability AI Community License (SD-Turbo)",
            "sdxl-turbo": "Stability AI Community License (SDXL-Turbo)",
            "sdxl": "CreativeML Open RAIL++-M (SDXL 1.0 + refiner)"}            # #326: a scene's start picture
VIDEO_LICENCES = {"motion": "Apache 2.0 (Wan 2.2 TI2V-5B)",       # #318: the video model that moved the start picture
                  "scene": "Apache 2.0 (Wan 2.2 TI2V-5B)"}
rev = {"n": 0}                                     # changes with every change of the library (the pages fetch anew)


def folder() -> str:
    return os.path.join(paths.save_dir(), "Library")


def _inside(name: str) -> str:
    """A file of the library by its name – never anything outside the folder (the names come from requests)."""
    base = os.path.realpath(folder())
    path = os.path.realpath(os.path.join(base, name))
    if not path.startswith(base + os.sep):
        raise ValueError("not a file of the library")
    return path


def _path(cid: str, ext: str) -> str:
    return _inside(cid + ext)


def new_id(prompt: str, style: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", f"{prompt} {style}".lower()).strip("-")[:40].strip("-")
    return f"{time.strftime('%Y%m%d-%H%M%S')}-{slug + '-' if slug else ''}{uuid.uuid4().hex[:4]}"


def meta(cid: str) -> dict | None:
    if not ID.fullmatch(cid or ""):
        return None
    try:
        with open(_path(cid, ".json"), encoding="utf-8") as f:
            m = json.load(f)
    except (OSError, ValueError):
        return None
    if not isinstance(m, dict) or not os.path.isfile(_path(cid, ".mp4")):
        return None
    m["id"] = cid
    m["sharp"] = os.path.isfile(_path(cid, "-1080p.mp4"))
    return m


def clips() -> list:
    """Every clip of the library, the newest first (a clip whose files are incomplete is left out)."""
    try:
        names = os.listdir(folder())
    except OSError:
        return []
    out = [m for m in (meta(n[:-5]) for n in names if n.endswith(".json")) if m]
    return sorted(out, key=lambda m: (str(m.get("date", "")), m["id"]), reverse=True)


def public(m: dict) -> dict:
    keep = ("id", "prompt", "style", "method", "model", "licence", "seed", "date", "secs", "w", "h", "sharp")
    return {**{k: m.get(k) for k in keep}, "url": f"/library/file/{m['id']}.mp4", "thumb": f"/library/file/{m['id']}.jpg"}


def add(cid: str, frames: list, info: dict, fps: int, thumb: bytes | None = None) -> dict:
    """A finished clip: its frames (JPEG, forth and back as a loop) → the video, its tile picture, its description.
    Blocking (ffmpeg): called from the queue's thread. #326: a dream scene plays once ("plain", info["secs"] its
    length) and brings its own tile picture (thumb, JPEG: its start picture – the first frame is only the element)."""
    import media
    os.makedirs(folder(), exist_ok=True)
    tmp = _path(cid, ".part.mp4")
    try:
        media.encode_clip(frames, fps, tmp, loop=info.get("loop", "pingpong"), smooth=int(info.get("smooth") or 1))
        tile = Image.open(io.BytesIO(thumb or frames[0])).convert("RGB")
        tile.thumbnail((320, 320))
        tile.save(_path(cid, ".jpg"), quality=85)
        m = {k: v for k, v in info.items() if k not in ("loop", "smooth", "secs")}
        m["fps"] = fps * int(info.get("smooth") or 1)
        licence = [x for x in (LICENCES.get(str(info.get("model")), ""), VIDEO_LICENCES.get(str(info.get("method")), "")) if x]
        m.update(date=time.strftime("%Y-%m-%dT%H:%M:%S"), secs=info.get("secs") or SECS, licence=" + ".join(licence))
        with open(_path(cid, ".json"), "w", encoding="utf-8") as f:
            json.dump(m, f, ensure_ascii=False, indent=1)
        os.replace(tmp, _path(cid, ".mp4"))
    finally:
        with contextlib.suppress(OSError):
            os.remove(tmp)
    return meta(cid) or {}


def add_sharp(cid: str, tmp_mp4: str):
    os.replace(tmp_mp4, _path(cid, "-1080p.mp4"))


def remove(cid: str) -> bool:
    if not meta(cid):
        return False
    for ext in (".mp4", ".jpg", ".json", "-1080p.mp4"):
        with contextlib.suppress(OSError):
            os.remove(_path(cid, ext))
    return True


async def changed():
    rev["n"] += 1
    await hub.broadcast({"library": {"rev": rev["n"]}})


def _gone():
    return JSONResponse({"error": "gone"}, status_code=404)


@app.get("/library")
def library_list():
    return {"clips": [public(m) for m in clips()], "rev": rev["n"], "folder": paths.shown(folder())}


@app.get("/library/file/{name}")
def library_file(name: str):
    if not FILE.fullmatch(name or ""):
        return Response(status_code=404)
    path = _inside(name)
    if not os.path.isfile(path):
        return Response(status_code=404)
    return FileResponse(path, media_type="image/jpeg" if name.endswith(".jpg") else "video/mp4")


@app.post("/library/{cid}/use")
async def library_use(cid: str):
    """Plays the clip into the dream as the input "Video" (the stage loads it like a clip of the gallery)."""
    if not meta(cid):
        return _gone()
    await hub.broadcast({"cmd": "media", "arg": {"kind": "vid", "url": f"/library/file/{cid}.mp4"}})
    return {"ok": True}


@app.post("/library/{cid}/delete")
async def library_delete(cid: str):
    if not remove(cid):
        return _gone()
    # what was the input right now goes: the stage dreams on from its current picture
    await hub.broadcast({"cmd": "gallery_removed", "arg": {"urls": [f"/library/file/{cid}.mp4"]}})
    await changed()
    return {"ok": True}


@app.post("/library/{cid}/reveal")
async def library_reveal(cid: str):
    """The clip in the Finder (for Resolume) – only on this Mac (LOCAL_ONLY); the sharpened one when there is one."""
    m = meta(cid)
    if not m or sys.platform != "darwin":
        return _gone()
    path = _path(cid, "-1080p.mp4") if m["sharp"] else _path(cid, ".mp4")
    subprocess.Popen(["open", "-R", path], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return {"ok": True}
