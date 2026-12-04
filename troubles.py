"""#307: what went wrong lately – the stage gone, no pictures for 30 s, Claude unreachable, the cloud lost – so that the
Claude field can say why it stutters ("it stutters" in words, wish.py, diagnose.py). Kept in memory only, the last half
hour: no file, no picture, nothing of a person. Looked at every few seconds while Dream runs."""
import asyncio
import collections
import time

import claude
import hub

KEEP_SECS = 1800.0            # the last half hour
NO_PICTURES_SECS = 30.0       # this long without pictures while Dream runs: "no pictures"
EVERY = 5.0

events: collections.deque = collections.deque(maxlen=200)   # {"t", "event", "end"?, "secs"?}
now: dict = {"zero_fps_since": None, "wrong": {}}


def wrong(t: float) -> set:
    """What is wrong now."""
    s = hub.state
    stages = sum(1 for k in list(hub.clients.values()) if k == "stage")
    fps = float(hub.live.get("fps") or 0)
    if fps > 0 or not stages:
        now["zero_fps_since"] = None
    elif now["zero_fps_since"] is None:
        now["zero_fps_since"] = t
    out = set()
    if not stages:
        out.add("stage_gone")
    if now["zero_fps_since"] is not None and t - now["zero_fps_since"] >= NO_PICTURES_SECS:
        out.add("no_pictures")
    if s.get("claude") and claude.status["st"] in ("offline", "noauth", "budget", "error"):
        out.add("claude")
    if s.get("backend") == "cloud" and not s.get("cloud_bridge", True) and fps <= 0:
        out.add("cloud")
    return out


def tick(t: float | None = None) -> None:
    """One look: a trouble begun or ended – only while Dream plays."""
    if not hub.state.get("running", True):
        return
    t = time.time() if t is None else t
    w = wrong(t)
    for ev in sorted(w - now["wrong"].keys()):
        events.append({"t": t, "event": ev})
        now["wrong"][ev] = t
    for ev in sorted(now["wrong"].keys() - w):
        events.append({"t": t, "event": ev, "end": True, "secs": round(t - now["wrong"].pop(ev))})


def recent(t: float | None = None) -> list:
    """The troubles of the last half hour: [{"event", "ago_min", "ended_after_s"?}], the newest last."""
    t = time.time() if t is None else t
    return [{"event": e["event"], "ago_min": round((t - e["t"]) / 60), **({"ended_after_s": e["secs"]} if e.get("end") else {})}
            for e in list(events) if t - e["t"] <= KEEP_SECS][-20:]


async def loop() -> None:
    while True:
        await asyncio.sleep(EVERY)
        try:
            tick()
        except Exception as e:  # noqa: BLE001 - never let the loop die
            print("troubles:", repr(e)[:200], flush=True)
