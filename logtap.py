"""A quiet tap for a local logbook: only while the environment variable DREAM_LOGBOOK is set, a listener on this Mac
(/view?as=log) gets at most one shown picture every TAP_EVERY seconds and short hints of what the dream does (style
world, prompt, style, a new scene, a drop). Without the variable nothing changes: /view?as=log is closed at once and
nothing is told. It adds no control and no work for the picture: the pictures are the ones the stage sends anyway,
only queued (outbox.py)."""
import json
import os
import time

import outbox

TAP_EVERY = 1.0                       # seconds between two pictures for a tap
KEYS = ("world", "prompt", "style")   # settings whose change is told
taps: set = set()
last = {"at": 0.0}


def enabled() -> bool:
    return bool(os.environ.get("DREAM_LOGBOOK", "").strip())


def _tell(msg: dict) -> None:
    text = json.dumps({"log": msg}, ensure_ascii=False)
    for t in list(taps):
        if not outbox.post(t, text):
            taps.discard(t)


def hint(kind: str, **data) -> None:
    """A moment of the dream: kind "scene", "drop", "set" (with what changed)."""
    if taps:
        _tell({"kind": kind, "t": time.time(), **data})


def greeting(state: dict) -> dict:
    return {"kind": "hello", "t": time.time(), **{k: state.get(k) for k in KEYS}}


def changed(state: dict, keys) -> None:
    """hub.apply's watcher: one of KEYS changed."""
    if taps:
        hint("set", **{k: state.get(k) for k in KEYS if k in keys})


def frame(data: bytes) -> None:
    """A picture the stage showed – passed on at most every TAP_EVERY seconds."""
    now = time.monotonic()
    if not taps or now - last["at"] < TAP_EVERY:
        return
    last["at"] = now
    for t in list(taps):
        if not outbox.post_frame(t, data):
            taps.discard(t)
