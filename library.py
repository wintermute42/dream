"""#316, #329: the clip library – the one list of the input "Video". It holds every video in the folder `Library` under
Dream's save folder (DREAM_SAVE_DIR, default ~/Pictures/Dream/Library) and, on top, the clips made from the dream
during this run (✨, temporary until Dream restarts unless kept with 💾).

Any video dropped into the folder is a clip (.mp4, .m4v, .mov, .webm): its title is the file name, its tile picture
and its length Dream makes itself (ffmpeg/ffprobe, kept in the state folder). A clip may bring two files of the same
name beside it: `<name>.jpg` (its picture) and `<name>.json` (what it was made from – title, prompt, world, the acts
of a scene of the subconscious, date). The subconscious (subconscious.py, #326) writes all three; earlier clips of #316–#318
(`<date>-<title>-<id>.mp4`) are read the same way. A clip's id is its file name.

The owner's favourites and collections live in the config folder (`library.json`): by file name, so a clip renamed in
the Finder leaves its collections. Every route is Dream Control's or this Mac's (rights.CONTROL_ONLY, LOCAL_ONLY): a
guest never reaches anything here. Nothing here loads PyTorch.

`uv run python library.py gather [--move] FOLDER …` moves the videos of earlier test folders into the library once,
without duplicates (the same content is never there twice)."""
import contextlib
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import uuid

from fastapi import Body
from fastapi.responses import FileResponse, JSONResponse, Response
from PIL import Image

import hub
import i18n
import paths
from web import app

VIDEO_EXTS = (".mp4", ".m4v", ".mov", ".webm")
SHARP = "-1080p"                                   # #316: a sharpened copy beside its clip (earlier versions) – not a clip
SECS = 5                                           # what a clip of #316 lasted when nothing else is known
TEMPS_MAX = 20                                     # clips made from the dream during one run
AUTO_TEMPS_MAX = 5                                 # #352: of them made by themselves (the automatic's stack): only the last few
COLL_MAX = 60
NAME_MAX = 40
LICENCES = {"sd-turbo": "Stability AI Community License (SD-Turbo)",
            "sdxl-turbo": "Stability AI Community License (SDXL-Turbo)",
            "sdxl": "CreativeML Open RAIL++-M (SDXL 1.0 + refiner)",            # #326: a scene's start picture
            "zimage": "Apache 2.0 (Z-Image-Turbo)",                             # #339: a dream's new pictures
            "zimage+sdxl": "Apache 2.0 (Z-Image-Turbo) + CreativeML Open RAIL++-M (SDXL 1.0)"}
VIDEO_LICENCES = {"motion": "Apache 2.0 (Wan 2.2 TI2V-5B)",       # #318: the video model that moved the start picture
                  "scene": "Apache 2.0 (Wan 2.2 TI2V-5B)"}
rev = {"n": 0}                                     # changes with every change of the library (the pages fetch anew)
temps: list = []                                   # #329: ✨ clips of this run, the newest first (media.py hands them in)
_lock = threading.Lock()


def folder() -> str:
    return os.path.join(paths.save_dir(), "Library")


def _thumbs() -> str:
    return os.path.join(paths.state_dir(), "library-thumbs")


def _store_file() -> str:
    return os.path.join(paths.config_dir(), "library.json")


def _inside(name: str) -> str:
    """A file of the library by its name – never anything outside the folder (the names come from requests)."""
    base = os.path.realpath(folder())
    if not isinstance(name, str) or not name or name != os.path.basename(name) or name in (".", ".."):
        raise ValueError("not a file of the library")
    path = os.path.realpath(os.path.join(base, name))
    if not path.startswith(base + os.sep) or os.path.dirname(path) != base:
        raise ValueError("not a file of the library")
    # the path handed on is the folder's own entry of that name, never the request's string
    try:
        entry = next((n for n in os.listdir(base) if n == name), None)
    except OSError:
        entry = None
    if entry is None:
        return path                                    # a file still to be written (the workshop, keep)
    return os.path.join(base, entry)


def _path(cid: str, ext: str) -> str:
    return _inside(cid + ext)


def new_id(prompt: str, style: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", f"{prompt} {style}".lower()).strip("-")[:40].strip("-")
    return f"{time.strftime('%Y%m%d-%H%M%S')}-{slug + '-' if slug else ''}{uuid.uuid4().hex[:4]}"


def is_clip(name: str, names=None) -> bool:
    """A video of the library: not hidden, not half written, not a sharpened copy of another clip."""
    stem, ext = os.path.splitext(name)
    if name.startswith(".") or ext.lower() not in VIDEO_EXTS or stem.endswith(".part"):
        return False
    if stem.endswith(SHARP) and names is not None and any(stem[:-len(SHARP)] + e in names for e in VIDEO_EXTS):
        return False
    return True


def title_of(name: str) -> str:
    """A title from a file name: without its ending, "_" as spaces."""
    return re.sub(r"\s+", " ", os.path.splitext(name)[0].replace("_", " ")).strip() or name


# ---------- what Dream works out of a video itself: its length and its picture (cached by name, size and time) ----------
def _probe_secs(path: str) -> float | None:
    if not shutil.which("ffprobe"):
        return None
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                             capture_output=True, text=True, timeout=20).stdout.strip()
        return round(float(out), 2) if out else None
    except (subprocess.SubprocessError, OSError, ValueError):
        return None


def _durations() -> dict:
    try:
        with open(os.path.join(_thumbs(), "secs.json"), encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def _save_durations(d: dict):
    os.makedirs(_thumbs(), exist_ok=True)
    tmp = os.path.join(_thumbs(), "secs.json.part")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f)
    os.replace(tmp, os.path.join(_thumbs(), "secs.json"))


def thumb_of(name: str) -> str | None:
    """The tile picture of a clip without its own: one frame near its start, small, made once (ffmpeg)."""
    path = _inside(name)
    out = os.path.join(_thumbs(), paths.file_key(path) + ".jpg")
    if os.path.isfile(out):
        return out
    if not shutil.which("ffmpeg"):
        return None
    os.makedirs(_thumbs(), exist_ok=True)
    tmp = out + ".part.jpg"
    for at in ("1", "0"):                          # a clip shorter than a second: its first frame
        with contextlib.suppress(subprocess.SubprocessError, OSError):
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", at, "-i", path, "-frames:v", "1",
                            "-vf", "scale=240:-2", "-q:v", "4", tmp], check=True, timeout=30,
                           stdin=subprocess.DEVNULL)
            if os.path.isfile(tmp) and os.path.getsize(tmp) > 0:
                os.replace(tmp, out)
                return out
    with contextlib.suppress(OSError):
        os.remove(tmp)
    return None


# ---------- the clips ----------
def _sidecar(name: str) -> dict:
    stem = os.path.splitext(name)[0]
    try:
        with open(_inside(stem + ".json"), encoding="utf-8") as f:
            m = json.load(f)
        return m if isinstance(m, dict) else {}
    except (OSError, ValueError):
        return {}


def meta(cid: str) -> dict | None:
    """A clip of the subconscious by its id (without ending): what it was made from – None when its files are incomplete."""
    try:
        if not os.path.isfile(_path(cid, ".mp4")):
            return None
        with open(_path(cid, ".json"), encoding="utf-8") as f:
            m = json.load(f)
    except (OSError, ValueError):
        return None
    if not isinstance(m, dict):
        return None
    m["id"] = cid
    return m


def _search_text(m: dict) -> str:
    acts = m.get("acts") if isinstance(m.get("acts"), dict) else {}
    parts = [m.get("title"), m.get("prompt"), m.get("archetype"), *acts.values()]
    return " ".join(str(p) for p in parts if p)[:1200]


def clips() -> list:
    """Every clip in the library folder, the newest first."""
    try:
        names = set(os.listdir(folder()))
    except OSError:
        return []
    secs = _durations()
    found, changed = [], False
    for n in names:
        if not is_clip(n, names):
            continue
        try:
            path = _inside(n)
            st = os.stat(path)
        except (OSError, ValueError):
            continue
        m = _sidecar(n)
        key = paths.file_key(path)
        s = m.get("secs") if isinstance(m.get("secs"), (int, float)) else secs.get(key)
        if s is None:
            s = _probe_secs(path)
            if s is not None:
                secs[key] = s
                changed = True
        stem = os.path.splitext(n)[0]
        own_pic = stem + ".jpg" in names
        q = _q(n)
        found.append({
            "id": n, "title": str(m.get("title") or m.get("prompt") or title_of(n))[:200],
            "secs": round(float(s), 1) if s else None, "world": str(m.get("world") or ""),
            "date": str(m.get("date") or time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(st.st_mtime))),
            "url": f"/library/file/{q}", "thumb": f"/library/file/{_q(stem + '.jpg')}" if own_pic else f"/library/thumb/{q}",
            "text": _search_text(m), "temp": False})
    if changed:
        with contextlib.suppress(OSError):
            _save_durations(secs)
    return sorted(found, key=lambda c: (c["date"], c["id"]), reverse=True)


def _q(name: str) -> str:
    from urllib.parse import quote
    return quote(name, safe="")


def listing() -> dict:
    """What the pages get: the temporary clips first, then the library; favourites and collections."""
    lib = clips()
    have = {c["id"] for c in lib}
    st = store()
    return {"clips": [public_temp(t) for t in temps] + lib, "favs": [f for f in st["favs"] if f in have],
            "colls": [{"id": k["id"], "name": k["name"], "clips": [c for c in k["clips"] if c in have]} for k in st["colls"]],
            "rev": rev["n"], "folder": paths.shown(folder())}


# ---------- favourites and collections (the owner's, in the config folder) ----------
def store() -> dict:
    try:
        with open(_store_file(), encoding="utf-8") as f:
            st = json.load(f)
    except (OSError, ValueError):
        st = {}
    favs = [f for f in st.get("favs", []) if isinstance(f, str)] if isinstance(st, dict) else []
    colls = []
    for k in (st.get("colls", []) if isinstance(st, dict) else []):
        if isinstance(k, dict) and isinstance(k.get("id"), str) and isinstance(k.get("name"), str):
            colls.append({"id": k["id"], "name": k["name"], "clips": [c for c in k.get("clips", []) if isinstance(c, str)]})
    return {"favs": favs, "colls": colls}


def _save_store(st: dict):
    os.makedirs(paths.config_dir(), exist_ok=True)
    tmp = _store_file() + ".part"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(st, f, ensure_ascii=False, indent=1)
    os.replace(tmp, _store_file())


def clean_name(v) -> str:
    return re.sub(r"[\x00-\x1f\x7f]+", "", str(v or "")).strip()[:NAME_MAX]


def set_fav(cid: str, on: bool) -> bool:
    with _lock:
        st = store()
        favs = [f for f in st["favs"] if f != cid] + ([cid] if on else [])
        st["favs"] = favs
        _save_store(st)
    return True


def coll_add(name: str) -> str | None:
    name = clean_name(name)
    if not name:
        return None
    with _lock:
        st = store()
        if len(st["colls"]) >= COLL_MAX:
            return None
        kid = "k" + uuid.uuid4().hex[:8]
        st["colls"].append({"id": kid, "name": name, "clips": []})
        _save_store(st)
    return kid


def coll_remove(kid: str) -> bool:
    with _lock:
        st = store()
        left = [k for k in st["colls"] if k["id"] != kid]
        if len(left) == len(st["colls"]):
            return False
        st["colls"] = left
        _save_store(st)
    return True


def coll_put(kid: str, cids, on: bool) -> bool:
    """One clip or several (a selection, #329) into a collection or out of it; clips already in it keep their place."""
    cids = [cids] if isinstance(cids, str) else list(dict.fromkeys(cids))
    with _lock:
        st = store()
        k = next((x for x in st["colls"] if x["id"] == kid), None)
        if k is None:
            return False
        if on:
            k["clips"] = k["clips"] + [c for c in cids if c not in k["clips"]]
        else:
            k["clips"] = [c for c in k["clips"] if c not in cids]
        _save_store(st)
    return True


def _forget(cid: str):
    """A clip that left the library leaves the favourites and every collection."""
    with _lock:
        st = store()
        st["favs"] = [f for f in st["favs"] if f != cid]
        for k in st["colls"]:
            k["clips"] = [c for c in k["clips"] if c != cid]
        _save_store(st)


# ---------- clips made from the dream: temporary until kept ----------
def public_temp(t: dict) -> dict:
    return {"id": t["id"], "title": t["title"], "secs": t.get("secs"), "world": t.get("world", ""), "date": t["date"],
            "url": t["url"], "thumb": t["thumb"], "text": t.get("prompt", ""), "temp": True}


def _temp_drop(t: dict) -> None:
    temps.remove(t)
    for f in t["files"]:
        with contextlib.suppress(OSError):
            os.remove(f)


def temp_add(url: str, thumb: str, prompt: str, files: list, secs=None, world: str = "", auto: bool = False) -> dict:
    """media.py: a clip just made from the dream (its files in the media folder, gone at the next start).
    #352: `auto` – made by itself; of those only the newest AUTO_TEMPS_MAX stay (💾 keeps one: it leaves the temps)."""
    t = {"id": "t-" + uuid.uuid4().hex[:10], "url": url, "thumb": thumb, "prompt": prompt[:500], "files": files,
         "title": i18n.t("Clip from the dream {t}", t=time.strftime("%H:%M")), "secs": secs, "world": world,
         "date": time.strftime("%Y-%m-%dT%H:%M:%S"), "auto": bool(auto)}
    temps.insert(0, t)
    while len(autos := [x for x in temps if x.get("auto")]) > AUTO_TEMPS_MAX:
        _temp_drop(autos[-1])
    while len(temps) > TEMPS_MAX:
        _temp_drop(temps[-1])
    return public_temp(t)


def _free_name(stem: str, ext: str) -> str:
    stem = re.sub(r'[/\\:\x00-\x1f]+', "-", stem).strip(" .") or "clip"
    name, n = stem + ext, 2
    while any(os.path.exists(os.path.join(folder(), s)) for s in (name, os.path.splitext(name)[0] + ".json")):
        name, n = f"{stem} {n}{ext}", n + 1
    return name


def keep(tid: str) -> str | None:
    """💾: a clip made from the dream goes into the library for good (its picture and its prompt with it)."""
    t = next((x for x in temps if x["id"] == tid), None)
    if t is None:
        return None
    os.makedirs(folder(), exist_ok=True)
    video, thumb = t["files"][0], (t["files"][1] if len(t["files"]) > 1 else None)
    name = _free_name(f"{i18n.t('Clip from the dream')} {time.strftime('%Y-%m-%d %H.%M.%S')}", os.path.splitext(video)[1])
    stem = os.path.splitext(name)[0]
    shutil.copyfile(video, os.path.join(folder(), name + ".part"))
    if thumb and os.path.isfile(thumb):
        shutil.copyfile(thumb, os.path.join(folder(), stem + ".jpg"))
    with open(os.path.join(folder(), stem + ".json"), "w", encoding="utf-8") as f:
        json.dump({"title": t["title"], "prompt": t["prompt"], "method": "dream", "world": t.get("world", ""),
                   "date": t["date"]}, f, ensure_ascii=False, indent=1)
    os.replace(os.path.join(folder(), name + ".part"), os.path.join(folder(), name))
    temps.remove(t)                    # its files stay until the next start: the stage may be playing them right now
    return name


# ---------- the subconscious's clips (#326) ----------
def add(cid: str, frames: list, info: dict, fps: int, thumb: bytes | None = None) -> dict:
    """A finished clip: its frames (JPEG) → the video, its tile picture, its description. Blocking (ffmpeg): called
    from the subconscious's worker. A dream scene plays once ("plain", info["secs"] its length) and brings its own tile
    picture (thumb, JPEG: its start picture)."""
    import media
    os.makedirs(folder(), exist_ok=True)
    tmp = _path(cid, ".part.mp4")
    try:
        media.encode_clip(frames, fps, tmp, loop=info.get("loop", "pingpong"), smooth=int(info.get("smooth") or 1),
                          **({"vf": info["vf"]} if info.get("vf") else {}))
        tile = Image.open(io.BytesIO(thumb or frames[0])).convert("RGB")
        tile.thumbnail((320, 320))
        tile.save(_path(cid, ".jpg"), quality=85)
        m = {k: v for k, v in info.items() if k not in ("loop", "smooth", "secs", "vf", "fps_out")}
        m["fps"] = int(info.get("fps_out") or fps * int(info.get("smooth") or 1))   # #331: interpolated by ffmpeg
        video = VIDEO_LICENCES.get(str(info.get("method")), "")
        made_by = info.get("ways")                      # #335: a scene names how its acts were made
        if isinstance(made_by, list):
            video = " + ".join(x for x in (video if "motion" in made_by else "",
                                           LICENCES["sdxl-turbo"] if "journey" in made_by else "") if x)
        licence = [x for x in (LICENCES.get(str(info.get("model")), ""), video) if x]
        m.update(date=time.strftime("%Y-%m-%dT%H:%M:%S"), secs=info.get("secs") or SECS, licence=" + ".join(licence))
        with open(_path(cid, ".json"), "w", encoding="utf-8") as f:
            json.dump(m, f, ensure_ascii=False, indent=1)
        os.replace(tmp, _path(cid, ".mp4"))
    finally:
        with contextlib.suppress(OSError):
            os.remove(tmp)
    return meta(cid) or {}


def remove(cid: str) -> str | None:
    """A clip out of the library (its picture, its description and a sharpened copy with it); its URL, or None."""
    t = next((x for x in temps if x["id"] == cid), None)
    if t is not None:
        temps.remove(t)
        for f in t["files"]:
            with contextlib.suppress(OSError):
                os.remove(f)
        return t["url"]
    try:
        names = set(os.listdir(folder()))
        if cid not in names or not is_clip(cid, names):
            return None
        stem, ext = os.path.splitext(cid)
        for n in (cid, stem + ".jpg", stem + ".json", stem + SHARP + ext):
            if n in names:
                with contextlib.suppress(OSError):
                    os.remove(_inside(n))
    except (OSError, ValueError):
        return None
    _forget(cid)
    return f"/library/file/{_q(cid)}"


listeners: list = []                               # #352: told when the library changed (media.py: the automatic's stack)


async def changed(**extra):
    rev["n"] += 1
    await hub.broadcast({"library": {"rev": rev["n"], **extra}})
    for tell in listeners:
        await tell()


def _gone():
    return JSONResponse({"error": "gone"}, status_code=404)


def _clip_name(name) -> str | None:
    """A clip of the library by the name a request gives – None for anything else."""
    if not isinstance(name, str) or not name or "/" in name or "\\" in name:
        return None
    try:
        names = set(os.listdir(folder()))
    except OSError:
        return None
    return name if name in names and is_clip(name, names) else None


# ---------- the routes ----------
@app.get("/library")
def library_list():
    return listing()


@app.get("/library/file/{name}")
def library_file(name: str):
    try:
        names = set(os.listdir(folder()))
    except OSError:
        return Response(status_code=404)
    stem, ext = os.path.splitext(name)
    ok = name in names and (is_clip(name) or (ext == ".jpg" and any(stem + e in names for e in VIDEO_EXTS)))
    if not ok or "/" in name:
        return Response(status_code=404)
    types = {".jpg": "image/jpeg", ".mp4": "video/mp4", ".m4v": "video/mp4", ".mov": "video/quicktime", ".webm": "video/webm"}
    return FileResponse(_inside(name), media_type=types.get(ext.lower(), "application/octet-stream"))


@app.get("/library/thumb/{name}")
def library_thumb(name: str):
    if not _clip_name(name):
        return Response(status_code=404)
    path = thumb_of(name)
    return FileResponse(path, media_type="image/jpeg") if path else Response(status_code=404)


@app.post("/library/fav")
async def library_fav(body: dict = Body(...)):
    cid = _clip_name(body.get("id"))
    if not cid:
        return _gone()
    set_fav(cid, bool(body.get("on")))
    await changed()
    return {"ok": True}


@app.post("/library/colls")
async def library_colls(body: dict = Body(...)):
    """op "add" (name) → the new collection's id; "remove" (coll); "put" (coll, id or ids, on): a clip – or a selection
    of clips, `ids` – in or out of it."""
    op = body.get("op")
    if op == "add":
        kid = coll_add(body.get("name"))
        if not kid:
            return JSONResponse({"error": "name"}, status_code=400)
        await changed()
        return {"id": kid}
    if op == "remove" and coll_remove(str(body.get("coll", ""))):
        await changed()
        return {"ok": True}
    if op == "put":
        many = body.get("ids")
        if isinstance(many, list) and 0 < len(many) <= 5000:
            cids = [c for c in (_clip_name(x) for x in many) if c]        # what is not a clip (any more) is left out
        else:
            cid = _clip_name(body.get("id"))
            cids = [cid] if cid else []
        if cids and coll_put(str(body.get("coll", "")), cids, bool(body.get("on"))):
            await changed()
            return {"ok": True, "n": len(cids)}
    return _gone()


@app.post("/library/keep")
async def library_keep(body: dict = Body(...)):
    name = keep(str(body.get("id", "")))
    if not name:
        return _gone()
    await changed(kept={"from": body.get("id"), "to": name})
    return {"id": name}


@app.post("/library/delete")
async def library_delete(body: dict = Body(...)):
    url = remove(str(body.get("id", "")))
    if not url:
        return _gone()
    # what was the input right now goes: the stage dreams on from its current picture
    await hub.broadcast({"cmd": "gallery_removed", "arg": {"urls": [url]}})
    await changed()
    return {"ok": True}


def _reveal(path: str, select: bool):
    subprocess.Popen(["open", "-R", path] if select else ["open", path], stdin=subprocess.DEVNULL,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


@app.post("/library/reveal")
async def library_reveal(body: dict = Body(...)):
    """A clip in the Finder (for Resolume) – only on this Mac (LOCAL_ONLY)."""
    cid = _clip_name(body.get("id"))
    if not cid or sys.platform != "darwin":
        return _gone()
    _reveal(_inside(cid), True)
    return {"ok": True}


@app.post("/library/folder")
async def library_folder():
    """📂 The library's folder in the Finder: whatever video is dropped there is in the list – only on this Mac."""
    if sys.platform != "darwin":
        return _gone()
    os.makedirs(folder(), exist_ok=True)
    _reveal(folder(), False)
    return {"ok": True}


# ---------- once: the videos of earlier test folders into the library ----------
def _digest(path: str) -> str:
    h = hashlib.sha1()
    with open(path, "rb") as f:
        while chunk := f.read(1 << 20):
            h.update(chunk)
    return h.hexdigest()


def gather(sources: list, move: bool = False, say=print) -> list:
    """Every video under the folders `sources` that the library does not hold yet (by content) – moved in with its
    picture and description of the same name when `move`, else only listed. Returns [(from, to name)]."""
    os.makedirs(folder(), exist_ok=True)
    seen = set()
    for n in os.listdir(folder()):
        if is_clip(n):
            with contextlib.suppress(OSError):
                seen.add(_digest(os.path.join(folder(), n)))
    plan = []
    lib = os.path.realpath(folder())
    for src in sources:
        for top, dirs, files in os.walk(os.path.expanduser(src)):
            dirs[:] = sorted(d for d in dirs if not d.startswith(".") and os.path.realpath(os.path.join(top, d)) != lib)
            names = set(files)
            for n in sorted(files):
                if not is_clip(n, names):
                    continue
                path = os.path.join(top, n)
                try:
                    d = _digest(path)
                except OSError:
                    continue
                if d in seen:
                    say(f"  = {path} (already in the library)")
                    continue
                seen.add(d)
                stem, ext = os.path.splitext(n)
                to = _free_name(stem, ext)
                plan.append((path, to))
                say(f"  → {path}  ⇒  {to}")
                if move:
                    shutil.move(path, os.path.join(folder(), to))
                    for side in (".jpg", ".json"):
                        if stem + side in names:
                            shutil.move(os.path.join(top, stem + side), os.path.join(folder(), os.path.splitext(to)[0] + side))
    return plan


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args or args[0] != "gather" or len([a for a in args[1:] if a != "--move"]) == 0:
        print("usage: uv run python library.py gather [--move] FOLDER …\n"
              "  lists (with --move: moves) every video under the folders that the library does not hold yet")
        sys.exit(2)
    do = "--move" in args
    print(f"Library: {paths.shown(folder())}")
    got = gather([a for a in args[1:] if a != "--move"], move=do)
    print(f"{len(got)} video(s) {'moved' if do else 'to move – run again with --move'}.")
