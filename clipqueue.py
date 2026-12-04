"""#316: the clip queue – jobs for the clip library (library.py), computed on this Mac while the live dream does not
need it. The live dream always comes first, with no setting for it:

- a job only starts while no stage dreams: the dream is paused (⏸) or no stage is open, and no picture reached the
  local renderer for FREE_AFTER seconds (render_api tells every picture it gets, `live_frame`);
- the moment the live dream paints on this Mac again, the job stops (after the step under way) and goes back to the
  queue from its start – at most the clip under way is lost; the models the dream does not use are released;
- before each start the free memory is checked; is there too little, the job waits and says why.

A job is one clip: a motif, a method, one style. "Motif × styles × count" makes a batch. The queue survives a restart
(`clipqueue.json` in the state folder); "Hold" stops it until it is let go again. Nothing here loads PyTorch itself:
the pictures come from render.py (the same functions the gallery's pictures and clips use).

Routes (Dream Control and this Mac only – rights.CONTROL_ONLY): POST /library/jobs (a batch), POST /library/jobs/{id}/delete,
POST /library/hold, GET /library/jobs/{id}/preview.jpg, POST /library/{clip}/replace, POST /library/{clip}/sharpen.
Every change goes to the pages as {"clipq": status()}."""
import asyncio
import contextlib
import io
import json
import os
import random
import shutil
import subprocess
import tempfile
import threading
import time
import uuid

from fastapi import Request
from fastapi.responses import JSONResponse, Response
from PIL import Image

import hub
import library
import models
import playlists
import render
import render_api
import settings
from web import app

FILE = os.path.join(hub.STATE_DIR, "clipqueue.json")
FREE_AFTER = 4.0                  # seconds without a live picture before the renderer counts as free
MAX_JOBS, MAX_BATCH, MAX_COUNT = 100, 30, 10
FPS = 12
CAMERA = {"frames": 30, "zoom": 0.009, "rot": 0.2, "strength": 0.25}   # the picture + 30, forth and back: 60 frames, 5 s
WORK_GB = {"sd-turbo": 1.5, "sdxl-turbo": 3.0, "sharpen": 2.0}   # memory a job needs beside a loaded model
MOTION_GB = 21.0                  # #318: measured on a 32 GB Mac: 21 GB for the process at its peak (25 GB on the GPU)
STYLE_MODELS = playlists.PICTURE_STYLES           # #123: style models (SDXL-Turbo)
TEXT_STYLES = tuple(playlists.STYLES)             # words added to the motif (every model)
READY = ("camera", "journey", "motion")           # the methods that can be queued
STATIONS = (2, 4)                                 # #317: a dream journey wanders through 2 to 4 motifs
STATES = ("waiting", "running", "failed")

q = {"jobs": [], "hold": False, "why": ""}
now = {"stop": None, "job": None, "preview": None, "used": False, "told": 0.0}
seen = {"frame": -1e9}                            # when the local renderer got its last live picture (monotonic)


class Stopped(Exception):
    """The live dream needs the renderer (or the job was removed, the queue held)."""


# ---------- what is kept ----------
def load():
    try:
        with open(FILE, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return
    jobs = [j for j in data.get("jobs", []) if isinstance(j, dict) and j.get("method") in (*library.METHODS, "sharpen")]
    for j in jobs:                                 # a job under way when Dream stopped starts again
        if j.get("state") not in STATES or j["state"] == "running":
            j.update(state="waiting", progress=0)
    q.update(jobs=jobs[:MAX_JOBS], hold=bool(data.get("hold")))


def save():
    tmp = FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump({"jobs": q["jobs"], "hold": q["hold"]}, f, ensure_ascii=False, indent=1)
    os.replace(tmp, FILE)


def status() -> dict:
    keep = ("id", "method", "prompt", "style", "state", "progress", "error", "clip", "replaces", "stations", "note")
    return {"hold": q["hold"], "why": q["why"], "running": now["job"], "ready": list(READY), "place": "mac",
            "styles": {"models": list(STYLE_MODELS), "words": list(TEXT_STYLES)},
            "jobs": [{k: j[k] for k in keep if k in j} for j in q["jobs"]]}


async def tell():
    now["told"] = time.monotonic()
    await hub.broadcast({"clipq": status()})


# ---------- is the renderer free? ----------
def live_frame():
    """render_api: a live picture arrived – the dream paints on this Mac, a job gives way at once."""
    seen["frame"] = time.monotonic()
    if now["stop"] is not None:
        now["stop"].set()


render_api.on_frame.append(live_frame)


def dreaming() -> bool:
    if time.monotonic() - seen["frame"] < FREE_AFTER:
        return True
    return bool(hub.state.get("running", True)) and any(k == "stage" for k in hub.clients.values())


def free_gb() -> float | None:
    try:
        import psutil
        return psutil.virtual_memory().available / 1e9
    except Exception:
        return None


def need_gb(job) -> float:
    if job["method"] == "sharpen":
        return WORK_GB["sharpen"]
    if job["method"] == "motion":                   # every picture model goes before the video model comes
        loaded = sum(models.NEED_GB.get(k, 9.0) for k in render._pipes)
        return max(WORK_GB["sharpen"], MOTION_GB - loaded)
    key = job.get("model", "sd-turbo")
    finer = 1.5 if job["method"] == "journey" else 0.0          # #317: larger pictures than live
    return WORK_GB.get(key, 3.0) + finer + (0.0 if key in render._pipes else models.NEED_GB.get(key, 9.0))


def blocked(job=None) -> str:
    """Why nothing starts now ("" = free): hold, dream, memory."""
    if q["hold"]:
        return "hold"
    if dreaming():
        return "dream"
    if job is not None:
        free = free_gb()
        if free is not None and free < need_gb(job):
            return "memory"
    return ""


# ---------- one job ----------
def _jpeg(img, q_=90) -> bytes:
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=q_)
    return buf.getvalue()


def _preview(img):
    small = img.convert("RGB").copy()
    small.thumbnail((160, 160))
    now["preview"] = _jpeg(small, 80)


def size_of(state) -> tuple:
    """The dream's picture size (settings.SIZES, square or 16:9) – as the stage computes it (DreamCommon.picSize)."""
    h = min(settings.SIZES, key=lambda s: abs(s - int(state.get("size") or 512)))
    return (round(h * 16 / 9 / 64) * 64 if state.get("aspect") == "wide" else h), h


def look_of(job):
    return {"style": job["style"], "sa": float(hub.state.get("style_amt", 1.0)) or 1.0} if job["style"] in STYLE_MODELS else None


def prompt_of(job) -> str:
    return f"{job['prompt']}, {job['style']}" if job["style"] in TEXT_STYLES else job["prompt"]


def _ready_to_paint(job, stop):
    """The job's picture model loaded and its style model downloaded (a clip never without the style it asked for)."""
    render.pipeline(job["model"])
    if look_of(job) and not render.style_ready(job["style"], stop):
        if stop.is_set():
            raise Stopped
        raise RuntimeError(f"the style model {job['style']} could not be loaded")
    if stop.is_set():
        raise Stopped


def make_camera(job, stop, report):
    """Today's clip (#56): a picture from the motif, then a camera ride into it while the dream paints on."""
    key, look, prompt = job["model"], look_of(job), prompt_of(job)
    _ready_to_paint(job, stop)
    pic = render.make_picture(key, prompt, job["w"], job["h"], job["seed"], refine=False, look=look)
    frames, n = [_jpeg(pic)], CAMERA["frames"]
    report(0.05, pic)

    def emit(i, img):
        if stop.is_set():
            raise Stopped
        frames.append(_jpeg(img))
        report(0.05 + 0.9 * (i + 1) / n, img)

    render.make_clip(key, pic, prompt, n, CAMERA["zoom"], CAMERA["rot"], CAMERA["strength"], job["seed"], emit, look=look)
    if stop.is_set():
        raise Stopped
    return {"frames": frames, "loop": "pingpong", "fps": FPS}


def journey_size(state) -> tuple:
    """#317: finer than live – 1.5 × the dream's height, at least 768 and at most 1024 lines (SD-Turbo and SDXL-Turbo
    paint 512 natively; larger repeats shapes from scratch, but a journey always grows out of the picture before)."""
    _, h = size_of(state)
    h = min(1024, max(768, round(h * 1.5 / 64) * 64))
    return (round(h * 16 / 9 / 64) * 64 if state.get("aspect") == "wide" else h), h


def make_journey(job, stop, report):
    """#317: the picture wanders from motif to motif and back (render.make_journey), in-between frames by interpolation."""
    key, look = job["model"], look_of(job)
    stations = [prompt_of({**job, "prompt": p}) for p in job["stations"]]
    _ready_to_paint(job, stop)
    frames, keys = [], render.JOURNEY["keys"]

    def emit(i, img):
        if stop.is_set():
            raise Stopped
        frames.append(_jpeg(img))
        report(0.95 * (i + 1) / keys, img)

    render.make_journey(key, stations, job["w"], job["h"], job["seed"], emit, look=look)
    if stop.is_set():
        raise Stopped
    return {"frames": frames, "loop": "plain", "fps": render.JOURNEY["fps"], "smooth": render.JOURNEY["smooth"]}


def make_motion(job, stop, report):
    """#318: Dream paints the start picture from motif and style (as for "✨ Picture"), then the video model moves it.
    The first job downloads the model (34 GB) – the job says how far; stopped, the download goes on by itself."""
    key, look, prompt = job["model"], look_of(job), prompt_of(job)
    _ready_to_paint(job, stop)
    pic = render.make_picture(key, prompt, job["w"], job["h"], job["seed"], refine=True, look=look)
    report(0.02, pic)
    if stop.is_set():
        raise Stopped
    render.release_all()                             # every picture model goes, the dream's too (it rests meanwhile)
    if not render.motion_ready():
        total = render.MOTION["download_gb"]

        def arrived(gb):
            job["note"] = f"{min(gb, total):.0f}/{total:.0f} GB"
            report(0.02 + 0.08 * min(1.0, gb / total), pic)
        if not render.motion_download(stop, arrived):
            raise Stopped
    job["note"] = ""
    report(0.1, pic)

    def step(i, n):
        if stop.is_set():
            raise Stopped
        report(0.1 + 0.85 * (i + 1) / n, pic)

    frames = render.make_motion(pic, prompt, job["seed"], step)
    if stop.is_set():
        raise Stopped
    report(0.97, frames[len(frames) // 2])
    return {"frames": [_jpeg(f) for f in frames], "loop": "pingpong", "fps": render.MOTION["fps"]}


def sharpen(job, stop, report):
    """#316 "Sharpen": every frame of a clip at 1080 lines (Real-ESRGAN, render.upscale), as `<id>-1080p.mp4`."""
    src = os.path.join(library.folder(), job["clip"] + ".mp4")
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", src, os.path.join(tmp, "f%04d.png")], check=True, timeout=300)
        names = sorted(n for n in os.listdir(tmp) if n.endswith(".png"))
        for i, name in enumerate(names):
            if stop.is_set():
                raise Stopped
            path = os.path.join(tmp, name)
            big = render.upscale(Image.open(path).convert("RGB"), library.SHARP_HEIGHT)
            big.save(path)
            report((i + 1) / max(1, len(names)), big)
        out = os.path.join(tmp, "sharp.mp4")
        fps = int((library.meta(job["clip"]) or {}).get("fps") or FPS)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(fps), "-i", os.path.join(tmp, "f%04d.png"),
                        "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16",
                        "-movflags", "+faststart", out], check=True, timeout=600)
        if stop.is_set():
            raise Stopped
        library.add_sharp(job["clip"], out)


MAKERS = {"camera": make_camera, "journey": make_journey, "motion": make_motion}


def work(job, stop, report):
    """In a thread of its own: the job from start to end. Returns the library's id of what it made."""
    if job["method"] == "sharpen":
        sharpen(job, stop, report)
        return job["clip"]
    made = MAKERS[job["method"]](job, stop, report)
    cid = library.new_id(job["prompt"], job["style"])
    info = {k: job.get(k) for k in ("prompt", "style", "method", "model", "seed", "w", "h", "stations")}
    library.add(cid, made["frames"], {**{k: v for k, v in info.items() if v is not None}, "loop": made["loop"],
                                      "smooth": made.get("smooth", 1)}, made["fps"])
    return cid


async def run(job):
    loop = asyncio.get_running_loop()
    stop = threading.Event()
    now.update(stop=stop, job=job["id"], preview=None, used=True)
    job.update(state="running", progress=0.0)
    job.pop("error", None)
    job.pop("note", None)
    await tell()

    def report(p, img):
        job["progress"] = round(min(1.0, p), 3)
        _preview(img)

    fut = loop.run_in_executor(None, work, job, stop, report)
    try:
        while not fut.done():
            await asyncio.wait([fut], timeout=0.5)
            if blocked() or job not in q["jobs"]:
                stop.set()
            if time.monotonic() - now["told"] > 1.0:
                await tell()
        try:
            cid = fut.result()
        except Stopped:
            job.update(state="waiting", progress=0.0, note="")   # from its start again, once the renderer is free
            await loop.run_in_executor(None, render.release_unused)
            now["used"] = False
            return
        except Exception as e:                              # shown in its row; the queue goes on with the next one
            print(f"clip queue: {job['method']} failed: {e!r}", flush=True)
            job.update(state="failed", progress=0.0, error=f"{type(e).__name__}: {e}"[:200])
            return
        with contextlib.suppress(ValueError):
            q["jobs"].remove(job)
        if job.get("replaces") and job["replaces"] != cid:
            library.remove(job["replaces"])
            await hub.broadcast({"cmd": "gallery_removed", "arg": {"urls": [f"/library/file/{job['replaces']}.mp4"]}})
        await library.changed()
    finally:
        now.update(stop=None, job=None)
        save()
        await tell()


async def step():
    """One look at the queue: start the next job if the renderer is free, else say why it waits."""
    job = next((j for j in q["jobs"] if j.get("state") == "waiting"), None)
    why = blocked(job) if job else ""
    if why != q["why"]:
        q["why"] = why
        await tell()
    if job is None or why:
        if now["used"] and (job is None or why):          # the queue rests: the memory is the dream's again
            now["used"] = False
            await asyncio.get_running_loop().run_in_executor(None, render.release_unused)
        return
    await run(job)


async def keep():
    """As long as Dream runs (server.py): a look every second."""
    load()
    while True:
        await asyncio.sleep(1.0)
        try:
            await step()
        except Exception as e:                              # never ends the queue
            print(f"clip queue: {e!r}", flush=True)


# ---------- routes ----------
def _error(code: str, status: int = 400):
    return JSONResponse({"error": code}, status_code=status)


def new_job(method, prompt, style, model, **more) -> dict:
    w, h = journey_size(hub.state) if method == "journey" else size_of(hub.state)
    return {"id": uuid.uuid4().hex[:10], "method": method, "prompt": prompt, "style": style, "model": model,
            "seed": random.randrange(1, 2**31), "w": w, "h": h, "state": "waiting", "progress": 0.0, **more}


def model_for(style: str) -> str:
    return "sdxl-turbo" if style in STYLE_MODELS else str(hub.state.get("model") or "sd-turbo")


def batch(body: dict) -> list | str:
    """The jobs of one request (motif × styles × count) or the code of what is wrong with it."""
    method = body.get("method")
    if method not in READY:
        return "method"
    prompt = str(body.get("prompt") or "").strip()[:500] or str(hub.state.get("prompt") or "").strip()[:500]
    if not prompt:
        return "prompt"
    chosen = body.get("styles") or [""]
    if not isinstance(chosen, list) or any(s not in ("", *STYLE_MODELS, *TEXT_STYLES) for s in chosen):
        return "style"
    try:
        count = int(body.get("count", 1))
    except (TypeError, ValueError):
        return "count"
    if not 1 <= count <= MAX_COUNT:
        return "count"
    styles_ = list(dict.fromkeys(chosen))
    if len(styles_) * count > MAX_BATCH:
        return "batch"
    if len(q["jobs"]) + len(styles_) * count > MAX_JOBS:
        return "full"
    extra = more_of(method, body, prompt)
    if isinstance(extra, str):
        return extra
    return [new_job(method, prompt, s, model_for(s), **extra) for s in styles_ for _ in range(count)]


def more_of(method, body, prompt) -> dict | str:
    """What a method needs beyond motif and style – #317: the journey's stations (the first is the motif)."""
    if method != "journey":
        return {}
    rest = body.get("stations") or []
    if not isinstance(rest, list) or not all(isinstance(x, str) for x in rest):
        return "stations"
    stations = [prompt] + [x.strip()[:500] for x in rest if x.strip()]
    if not STATIONS[0] <= len(stations) <= STATIONS[1]:
        return "stations"
    return {"stations": stations}


@app.post("/library/jobs")
async def jobs_add(request: Request):
    try:
        body = await request.json()
    except ValueError:
        return _error("invalid")
    if not shutil.which("ffmpeg"):
        return _error("ffmpeg", 501)
    jobs = batch(body if isinstance(body, dict) else {})
    if isinstance(jobs, str):
        return _error(jobs)
    q["jobs"].extend(jobs)
    save()
    await tell()
    return {"added": len(jobs)}


@app.post("/library/jobs/{jid}/delete")
async def jobs_delete(jid: str):
    job = next((j for j in q["jobs"] if j["id"] == jid), None)
    if not job:
        return _error("gone", 404)
    q["jobs"].remove(job)                    # a job under way stops (run() sees it is gone)
    if now["job"] == jid and now["stop"] is not None:
        now["stop"].set()
    save()
    await tell()
    return {"ok": True}


@app.post("/library/hold")
async def jobs_hold(request: Request):
    try:
        body = await request.json()
    except ValueError:
        body = {}
    q["hold"] = bool(body.get("hold")) if isinstance(body, dict) and "hold" in body else not q["hold"]
    if q["hold"] and now["stop"] is not None:
        now["stop"].set()
    save()
    await tell()
    return {"hold": q["hold"]}


@app.get("/library/jobs/{jid}/preview.jpg")
def jobs_preview(jid: str):
    if now["job"] != jid or not now["preview"]:
        return Response(status_code=404)
    return Response(now["preview"], media_type="image/jpeg", headers={"Cache-Control": "no-store"})


@app.post("/library/{cid}/replace")
async def library_replace(cid: str):
    """The same motif, style and method rolled anew; the new clip takes the old one's place when it is done."""
    m = library.meta(cid)
    if not m:
        return _error("gone", 404)
    if m.get("method") == "scene":                    # #326: a dream scene is rolled anew in the dream workshop
        return _error("scene")
    method = m.get("method") if m.get("method") in READY else "camera"
    style = m.get("style") if m.get("style") in ("", *STYLE_MODELS, *TEXT_STYLES) else ""
    if len(q["jobs"]) >= MAX_JOBS:
        return _error("full")
    extra = {"stations": m["stations"]} if method == "journey" and isinstance(m.get("stations"), list) else {}
    q["jobs"].append(new_job(method, str(m.get("prompt") or "")[:500] or "dream", style, model_for(style),
                             replaces=cid, **extra))
    save()
    await tell()
    return {"ok": True}


@app.post("/library/{cid}/sharpen")
async def library_sharpen(cid: str):
    m = library.meta(cid)
    if not m:
        return _error("gone", 404)
    if not shutil.which("ffmpeg"):
        return _error("ffmpeg", 501)
    if any(j.get("clip") == cid for j in q["jobs"]):
        return {"ok": True}
    if len(q["jobs"]) >= MAX_JOBS:
        return _error("full")
    q["jobs"].append({"id": uuid.uuid4().hex[:10], "method": "sharpen", "clip": cid, "prompt": m.get("prompt", ""),
                      "style": m.get("style", ""), "state": "waiting", "progress": 0.0})
    save()
    await tell()
    return {"ok": True}
