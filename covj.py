"""#297: the co-VJ – Claude looks at what Dream shows and steers along, so the show stays alive and of one piece without
a hand: every `covj_every` seconds (15 to 60) the live tier (Haiku) gets Dream's own AI picture, made small, with the
settings that shape it and the room's numbers (the music, the movement: sense.py), and answers a direction – a prompt
close to the one in use, an energy (calm … wild) and maybe a style world. Dream glides there.

Pictures: only Dream's AI output, and only while the AI dreams from itself (mode "dream"): with a camera, a picture or
a clip as input, an AI picture can carry a person, and the co-VJ then steers by the numbers alone. Never a camera's
picture (`claude.Picture` is the only kind `claude.ask` takes).

It steps back: a hand on a setting (panel, Dream Control, MIDI, a wish, a worn device) makes it wait HAND_SECS, and so
do an engaged clutch (the dance acts), the autopilot and the night's plan with its live shading – each says so. Without
Claude (offline, budget, not signed in) it pauses visibly and tries again later."""
import asyncio
import json
import re
import time

import claude
import dramaturgy
import hub
import i18n
import outbox
import output
import rights
import sense
import settings

HAND_SECS = 60.0              # a hand on a setting lately: the co-VJ waits this long
FRESH = 15.0                  # a picture older than this is not shown to Claude
RETRY = 120.0                 # without Claude: the next try after this long
STEERS = ("prompt", "strength", "zoom", "rot", "hue", "drift", "world", "world_mix")

SCHEMA = {
    "type": "object",
    "properties": {"prompt": {"type": "string"}, "energy": {"type": "number"},
                   "world": {"type": "string", "enum": ["", *settings.WORLDS]}, "why": {"type": "string"}},
    "required": ["prompt", "energy", "world", "why"], "additionalProperties": False,
}
SYSTEM = (
    "You are the co-VJ of Dream, a live AI dream machine (an SD-Turbo image-to-image loop on a projector). Every few "
    "seconds you see the AI picture shown now (when there is one), the settings that shape it and the room: the music "
    "(tempo, energy 0..1 against the last minutes, its trend, a break or a drop) and how much people move. Keep the show "
    "alive and of one piece: small steps, no jumps; follow the music – a drop or rising energy brings more motion and "
    "light, a break or falling energy stillness; when the picture has gone muddy, grey or repetitive, steer it back to "
    "a clear motif. Answer: prompt (8 to 30 English words, a variation close to the current prompt, or \"\" to keep "
    "it), energy (0..1: calm … wild; near the current one unless the room clearly asks otherwise), world (a style world "
    "of the painted eyes and windows: " + ", ".join(settings.WORLDS) + ", or \"\" to keep it; change it rarely) and why "
    "(at most 8 words, in the language named as why_language).")

# what the co-VJ does: off | on (it steers) | asking | waits (why: hand, clutch, auto, night, still) | paused (no Claude)
now: dict = {"st": "off", "why": "", "error": "", "said": "", "energy": None, "picture": False, "t": 0.0,
             "next": 0.0}


def msg() -> dict:
    return {"covj": {k: now[k] for k in ("st", "why", "error", "said", "energy", "picture", "t")}}


def tell() -> None:
    """To this Mac and Dream Control only."""
    text = json.dumps(msg(), ensure_ascii=False)
    for c in list(hub.clients):
        if rights.can(hub.roles.get(c), "control") and not rights.can(hub.roles.get(c), "eyes_only"):
            outbox.post(c, text)


def _set(st: str, why: str = "", **kw) -> None:
    changed = now["st"] != st or now["why"] != why or kw
    now.update(st=st, why=why, **kw)
    if changed:
        tell()


def waits() -> str:
    """Why the co-VJ steps back now ("" – it may steer)."""
    s = hub.state
    if not s.get("running", True):
        return "still"
    if s.get("clutch"):
        return "clutch"
    if s.get("auto"):
        return "auto"
    if s.get("night") and s.get("night_live") and dramaturgy.night["idx"] >= 0:
        return "night"
    if any(hub.by_hand(k, HAND_SECS) for k in STEERS):
        return "hand"
    return ""


def picture() -> "claude.Picture | None":
    """Dream's own AI picture, made small – only while the AI dreams from itself (no input that may carry a person)."""
    if hub.state.get("mode") != "dream":
        return None
    frame, t = output.shown.get("frame"), output.shown.get("t", 0.0)
    if not frame or time.time() - t > FRESH:
        return None
    try:
        return claude.Picture(output.small_frame(frame))
    except Exception:  # noqa: BLE001 - not a picture: the numbers alone
        return None


def energy_of(state: dict) -> float:
    """The energy the settings show now (the inverse of dramaturgy.act_settings' transformation)."""
    return round(min(1.0, max(0.0, (float(state.get("strength", 0.45)) - 0.3) / 0.35)), 2)


async def look() -> None:
    """One look and one direction."""
    pic = await asyncio.get_running_loop().run_in_executor(None, picture)
    s = hub.state
    text = json.dumps({"settings": {k: s.get(k) for k in STEERS}, "energy": energy_of(s), "room": sense.now(),
                       "picture": pic is not None,
                       "why_language": "German" if i18n.fallback["lang"] == "de" else "English"}, ensure_ascii=False)
    _set("asking", "", picture=pic is not None)
    out = await claude.ask_async("covj", "live", SYSTEM, [pic, text] if pic else text, schema=SCHEMA, max_tokens=1500,
                                 timeout=20.0)
    if not out:
        now["next"] = time.monotonic() + RETRY
        _set("paused", "", error=claude.status["st"])
        return
    if waits() or not hub.state.get("covj"):       # a hand came meanwhile: the direction is not taken
        return
    d = out["data"]
    try:
        e = min(1.0, max(0.0, float(d.get("energy"))))
    except (TypeError, ValueError):
        e = energy_of(hub.state)
    prompt = re.sub(r"\s+", " ", str(d.get("prompt") or "")).strip()[:300] or hub.state["prompt"]
    world = d.get("world") if d.get("world") in settings.WORLDS else ""
    goal = dramaturgy.act_settings({"prompt": prompt, "energy": e, "world": world, "fx": ""})
    goal = {k: v for k, v in goal.items() if k in STEERS and hub.state.get(k) != v}
    if goal:
        await hub.glide_to(goal)
    _set("on", "", error="", said=str(d.get("why") or "")[:80], energy=round(e, 2), t=round(time.time(), 1))


async def tick() -> None:
    if not hub.state.get("covj"):
        if now["st"] != "off":
            _set("off")
        return
    why = waits()
    if why:
        _set("waits", why)
        return
    if now["st"] == "waits":
        _set("on")
    if time.monotonic() < now["next"] or (hub.live.get("covj_look") and not hub.live["covj_look"].done()):
        return
    now["next"] = time.monotonic() + float(hub.state.get("covj_every", 20))
    hub.live["covj_look"] = asyncio.create_task(look())   # not "covj": that is the loop itself (server._background)


async def loop() -> None:
    while True:
        await asyncio.sleep(2)
        try:
            await tick()
        except Exception as e:  # noqa: BLE001 - never let the co-VJ's loop die
            print("co-VJ loop:", repr(e)[:200], flush=True)


def _switched() -> None:
    now["next"] = 0.0                              # on: the first look comes at once
    _set("on" if hub.state.get("covj") else "off")


hub.on_change("covj", _switched)
