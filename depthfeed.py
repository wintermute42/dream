"""Depth for the stage (#344): the part of the app between depth.py (the model, the maps, their files) and the stage's
"Depth light" (static/depthlight.js, drawn by gl-stage.js).

- Live: the stage hands in the picture it has just shown (POST /depth) and gets its map back. The model lives in a process
  of its own, started with the first picture that asks and ended a minute after the last one – with the light off Dream
  holds nothing of it. One picture at a time: while one is on its way the next is simply told "busy" (429); the stage
  never waits for a map, and no picture is kept.
- The input (#348, "Depth shapes the figure"): the same for the picture that goes to the AI (POST /depth?of=input), beside
  the shown one – each may have one picture on its way. The map then travels with that picture to the renderer.
- #380, people stay real: the same process outlines the persons of the input (POST /depth/people, Apple's Vision,
  people.py) – one picture at a time beside the maps, the answer a grey mask (204: nobody); the depth model is not
  loaded for it.
- Ahead: whenever a clip of the library or a picture of the media folder has no maps yet, a process of low priority makes them
  (`depth.py ahead`; the subconscious does the same for what it makes while Dream is off). The setting `depth_ahead`.

Every route is the stage's on this Mac (rights.LOCAL_ONLY). Nothing here is ever awaited by the dream, and without a
model (no Mac, no network for the first fetch) the light is simply off and says why."""
import asyncio
import concurrent.futures
import contextlib
import multiprocessing
import os
import re
import time
from urllib.parse import unquote

from fastapi import Request
from fastapi.responses import JSONResponse, Response

import config
import depth
import flow
import hub
import paths
import people
from web import app

IDLE_S = 60.0                    # the live process ends this long after the last picture
REST_S = 30.0                    # after a failure the live process rests that long (no endless tries at a dead model)
AHEAD_REST_S = 600.0             # the same for the maps ahead
TICK_S = 5.0
MAX_PICTURE = 8 * 1024 * 1024
live: dict = {"pool": None, "ready": False, "seeing": False, "busy": False, "guiding": False, "outlining": False, "used": 0.0,
              "rest": 0.0, "error": "", "wanted": False}   # ready: the depth model is loaded; seeing: Vision's persons (#380); wanted: a map was asked for
ahead: dict = {"proc": None, "rest": 0.0, "waiting": 0}
status: dict = {}
head: dict = {"key": None, "it": None}                      # the description of the file asked for last


# ---------- what the panel hears ----------
def state_now() -> dict:
    on = "none" if not depth.available() else "failed" if live["error"] else "ready" if live["ready"] else (
        "loading" if live["pool"] is not None and live["wanted"] else "off")
    return {"model": on, "waiting": ahead["waiting"], "ahead": ahead["proc"] is not None,
            "people": "none" if not people.available() else "failed" if live["error"] else "ready" if live["seeing"] else "off"}


def msg() -> dict:
    status.update(state_now())
    return {"depth": dict(status)}


def tell() -> None:
    hub.tell_control("depth", status, state_now())


# ---------- live ----------
def _let_go() -> None:
    pool, live["pool"], live["ready"], live["seeing"], live["wanted"] = live["pool"], None, False, False, False
    if pool is not None:
        pool.shutdown(wait=False, cancel_futures=True)


async def _ask(fn, *args, ready: str = "ready", warm=None):
    """Asks the live process (started if needed). Raises when the model cannot be had – also when the process was let go
    because the other picture on its way failed (then its future is cancelled, not this request). ready, warm: which
    model the question needs and how it is loaded the first time (the depth model, or #380 Vision's persons)."""
    loop = asyncio.get_running_loop()
    if live["pool"] is None:
        live["pool"] = concurrent.futures.ProcessPoolExecutor(
            1, mp_context=multiprocessing.get_context("spawn"), initializer=flow.leave_with_parent)
        tell()
    pool = live["pool"]
    try:
        if not live[ready]:
            await loop.run_in_executor(pool, warm or depth.live_ready)   # the first time: fetched and compiled
            live.update({ready: True, "error": ""})
            tell()
        return await loop.run_in_executor(pool, fn, *args)
    except asyncio.CancelledError:
        if asyncio.current_task().cancelling():
            raise
        raise OSError("the depth process was let go") from None


def _map(data: bytes, centre, faces) -> Response:
    return Response(data, media_type="image/jpeg", headers={"X-Near": f"{centre[0]},{centre[1]}", "Cache-Control": "no-store",
                                                            "X-Faces": ";".join(",".join(map(str, f)) for f in faces)})


async def _picture(request: Request) -> bytes | None:
    data = bytearray()
    async for part in request.stream():
        data += part
        if len(data) > MAX_PICTURE:
            return None
    return bytes(data)


def _failed(e: Exception) -> JSONResponse:
    print("depth: no live depth:", repr(e)[:200], flush=True)
    _let_go()
    live.update(error=type(e).__name__, rest=time.monotonic() + REST_S)
    tell()
    return JSONResponse({"error": "no depth"}, status_code=503)


@app.post("/depth")
async def depth_live(request: Request):
    if not depth.available() or time.monotonic() < live["rest"]:
        return JSONResponse({"error": "no depth"}, status_code=503)
    of, mine = ("input", "guiding") if request.query_params.get("of") == "input" else ("shown", "busy")
    if live[mine]:
        return JSONResponse({"error": "busy"}, status_code=429)
    live[mine] = live["wanted"] = True
    try:
        data = await _picture(request)
        if data is None:
            return JSONResponse({"error": "too large"}, status_code=413)
        live["used"] = time.monotonic()
        try:
            return _map(*await _ask(depth.live_map, data, of))
        except (OSError, ValueError) as e:
            if live["ready"]:                             # the picture was none; the model is fine
                return JSONResponse({"error": "not a picture"}, status_code=415)
            raise e
    except Exception as e:                                # no network for the first fetch, the process died, …
        return _failed(e)
    finally:
        live.update({mine: False, "used": time.monotonic()})


@app.post("/depth/people")
async def depth_people(request: Request):
    """#380: where the persons of this input picture are – a grey JPEG in its shape (white: somebody), 204 for nobody.
    Never kept; the stage lays the picture it sent over the dream inside it."""
    if not people.available() or time.monotonic() < live["rest"]:
        return JSONResponse({"error": "no outline"}, status_code=503)
    if live["outlining"]:
        return JSONResponse({"error": "busy"}, status_code=429)
    live["outlining"] = True
    try:
        data = await _picture(request)
        if data is None:
            return JSONResponse({"error": "too large"}, status_code=413)
        live["used"] = time.monotonic()
        try:
            mask = await _ask(people.live_mask, data, ready="seeing", warm=people.live_ready)
        except ValueError:
            return JSONResponse({"error": "not a picture"}, status_code=415)
        if not mask:
            return Response(status_code=204, headers={"Cache-Control": "no-store"})
        return Response(mask, media_type="image/jpeg", headers={"Cache-Control": "no-store"})
    except Exception as e:                                # the process died, Vision failed, …
        return _failed(e)
    finally:
        live.update(outlining=False, used=time.monotonic())


# ---------- ahead ----------
def source_path(url: str) -> str | None:
    """The file behind the address the stage plays a clip or picture from – only of the library and the media folder."""
    m = re.fullmatch(r"/(library/file|media)/([^/?#]+)", url)
    if not m:
        return None
    if m[1] == "media":
        base, name = depth.media_dir(), unquote(m[2])
    else:
        base, name = depth.library_dir(), unquote(m[2])
    try:
        return next((e.path for e in os.scandir(base) if e.name == name and e.is_file()), None)   # an entry of the folder, never the request's string
    except OSError:
        return None


def _head(key: str) -> dict | None:
    if head["key"] != key or head["it"] is None:
        head.update(key=key, it=depth.read_head(key))
    return head["it"]


@app.get("/depth/ahead")
def depth_ahead(src: str = ""):
    """Are the maps of this clip or picture there? Their key, how many and how many per second."""
    path = source_path(src)
    with contextlib.suppress(OSError):
        if path and (h := _head(key := paths.file_key(path))):
            return {"key": key, "fps": h["fps"], "n": h["n"]}
    return JSONResponse({"error": "none yet"}, status_code=404)


@app.get("/depth/ahead/{key}/{i}")
def depth_ahead_map(key: str, i: int):
    key = next((k for k in depth.kept() if k == key), "")       # a name of the folder, never the request's string
    h = _head(key) if key else None
    data = depth.read_map(key, i, h) if h else None
    return _map(data, h["centres"][i], h["faces"][i]) if data else JSONResponse({"error": "gone"}, status_code=404)


def ahead_step() -> None:
    """One look: is something without maps? Then the process that makes them runs – one at a time."""
    proc = ahead["proc"]
    if proc is not None:
        rc = proc.poll()
        if rc is None:
            ahead["waiting"] = len(depth.missing())
            return
        ahead["proc"] = None
        if rc != 0:
            ahead["rest"] = time.monotonic() + AHEAD_REST_S
            print(f"depth: making maps ahead ended with {rc} – next try in {AHEAD_REST_S / 60:.0f} minutes", flush=True)
    ahead["waiting"] = len(depth.missing()) if depth.available() else 0
    if ahead["waiting"] and hub.state["depth_ahead"] and time.monotonic() >= ahead["rest"]:
        ahead["proc"] = depth.start_ahead(config.HERE)


def stop() -> None:
    """Dream ends, or the switch goes off: what is half made is thrown away, the rest is kept."""
    proc, ahead["proc"] = ahead["proc"], None
    if proc is not None and proc.poll() is None:
        with contextlib.suppress(OSError):
            proc.terminate()


def shutdown() -> None:
    stop()
    _let_go()


async def keep() -> None:
    while True:
        await asyncio.sleep(TICK_S)
        try:
            if live["pool"] is not None and not (live["busy"] or live["guiding"] or live["outlining"]) and time.monotonic() - live["used"] > IDLE_S:
                _let_go()
            await asyncio.get_running_loop().run_in_executor(None, ahead_step)
            tell()
        except Exception as e:                            # never ends the watch
            print("depth:", repr(e)[:200], flush=True)


def _switched() -> None:
    if not hub.state["depth_ahead"]:
        stop()
    tell()


hub.on_change("depth_ahead", _switched)
