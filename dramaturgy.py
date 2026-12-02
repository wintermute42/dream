"""#295: the night's dramaturgy – before a night, the owner writes down how it runs (times, parts, moods: "21:00
arrival, calm … 23:30 fire show, peak"); Claude (the plan tier, Opus) makes a plan of it: acts with a motif, words for
calm and wild, a style world, a colour, an energy and how to get there. Dream plays the plan act by act – by the clock
or by hand ("next act") – and, while an act plays, a small model (the live tier, Haiku) shades it with the music and
the movement, at most every LIVE_SECS seconds. A hand always wins: what a hand set lately is left alone.

Without Claude: the plan is made by rules from the lines themselves (each line an act, its words the motif, the energy
from words like "calm" or "peak"), and a plan plays without the shading. The plan is kept in the state folder
(claude/plan.json); its texts (the owner's notes: maybe names of artists) only reach this Mac and Dream Control."""
import asyncio
import contextlib
import json
import os
import re
import time

import claude
import hub
import outbox
import paths
import playlists
import rights
import sense
import settings

LIVE_SECS = 15.0              # the shading of an act: at most this often (a musical phrase at 128 BPM)
HAND_SECS = 90.0              # what a hand set lately is left alone for this long
MAX_ACTS = 16
MAX_TEXT = 4000               # the owner's notes for a night

# ---------- the plan ----------
ACT_KEYS = ("at", "name", "mood", "prompt", "calm", "wild", "world", "fx", "colour", "energy", "peak", "mins")
PLAN_SCHEMA = {
    "type": "object",
    "properties": {
        "title": {"type": "string"},
        "acts": {"type": "array", "items": {
            "type": "object",
            "properties": {
                "at": {"type": "string"}, "mins": {"type": "integer"}, "name": {"type": "string"},
                "mood": {"type": "string"}, "prompt": {"type": "string"}, "calm": {"type": "string"},
                "wild": {"type": "string"}, "world": {"type": "string", "enum": list(settings.WORLDS)},
                "fx": {"type": "string", "enum": ["", *playlists.FX]}, "colour": {"type": "string"},
                "energy": {"type": "number"}, "peak": {"type": "boolean"}},
            "required": list(ACT_KEYS), "additionalProperties": False}}},
    "required": ["title", "acts"], "additionalProperties": False,
}
PLAN_SYSTEM = (
    "You plan the visuals of one night for Dream, a live AI dream machine for VJ work: an endless image-to-image loop "
    "with SD-Turbo (512 px, one step), so an image prompt must be short and concrete – subject, material, light, colour, "
    "motion; no names of real people, artists or brands, no text in the picture.\n\n"
    "You get the owner's notes on how the night runs (times, parts, moods, perhaps the music). Make a dramaturgy of "
    "3 to 12 acts with a visual arc: motifs that grow out of each other, a colour arc over the night, one or two clear "
    "peaks, quiet places to breathe, and a calm end. For every act:\n"
    "- at: its start as HH:MM (24 h) if the notes give times, else \"\"; mins: about how long it lasts.\n"
    "- name: 1 to 4 words in the language of the notes; mood: one short phrase in that language.\n"
    "- prompt: 8 to 30 English words, the act's motif. calm / wild: 3 to 6 English words each, elements of this very "
    "picture that make it still or stormy.\n"
    "- world: the style world for the painted eyes and windows: classic (neon), deepsea (bioluminescence), ink, etching "
    "(copper engraving), aurora.\n"
    "- fx: a picture effect or \"\": " + ", ".join(playlists.FX) + ". Use effects sparingly; never strobe-like at a "
    "calm moment.\n"
    "- colour: the act's main colour as #rrggbb (the arc of the night); energy 0..1 (calm 0.1–0.3, a peak 0.8–1); "
    "peak: true for the high points.\n"
    "Fire on stage: warm colours fit, avoid flashing. Answer one JSON object.")

LIVE_SCHEMA = {
    "type": "object",
    "properties": {"prompt": {"type": "string"}, "energy": {"type": "number"}, "why": {"type": "string"}},
    "required": ["prompt", "energy", "why"], "additionalProperties": False,
}
LIVE_SYSTEM = (
    "You shade one act of a planned night of live visuals (Dream: an SD-Turbo image-to-image loop) while it plays. You "
    "get the plan, the act that plays, what is shown now and the room: the music (tempo, energy 0..1 against the last "
    "minutes, its trend, a break or a drop) and how much the people move. Keep the act's motif and colour; vary it with "
    "the music: a drop or rising energy brings more motion and brighter light, a break or falling energy stillness. "
    "Answer: prompt (8 to 30 English words, a variation of the act's motif, close to what is shown now – no jumps), "
    "energy (0..1, near the act's own unless the room clearly asks otherwise) and why (at most 8 words, in English).")


def plan_path() -> str:
    return os.path.join(paths.state_dir(), "claude", "plan.json")


def _hhmm(v) -> str:
    m = re.fullmatch(r"\s*(\d{1,2})[:.h](\d{2})\s*", str(v or ""))
    if not m or int(m.group(1)) > 23 or int(m.group(2)) > 59:
        return ""
    return f"{int(m.group(1)):02d}:{m.group(2)}"


def _colour(v) -> str:
    v = str(v or "").strip().lower()
    return v if re.fullmatch(r"#[0-9a-f]{6}", v) else "#8866ff"


def _num(v, lo, hi, default):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return default
    return min(hi, max(lo, f)) if f == f and abs(f) != float("inf") else default


def clean_act(a) -> dict | None:
    """An act as Dream keeps it: every field there, in its type and range; None for no act at all."""
    if not isinstance(a, dict):
        return None
    prompt = re.sub(r"\s+", " ", str(a.get("prompt") or "")).strip()[:300]
    name = re.sub(r"\s+", " ", str(a.get("name") or "")).strip()[:40]
    if not prompt and not name:
        return None
    return {"at": _hhmm(a.get("at")), "mins": int(_num(a.get("mins"), 0, 600, 0)), "name": name or prompt[:24],
            "mood": str(a.get("mood") or "").strip()[:80], "prompt": prompt or name,
            "calm": str(a.get("calm") or "").strip()[:80], "wild": str(a.get("wild") or "").strip()[:80],
            "world": a.get("world") if a.get("world") in settings.WORLDS else "",
            "fx": settings._fx(str(a.get("fx") or "")), "colour": _colour(a.get("colour")),
            "energy": round(_num(a.get("energy"), 0.0, 1.0, 0.5), 2), "peak": bool(a.get("peak"))}


def clean_plan(p) -> dict | None:
    if not isinstance(p, dict) or not isinstance(p.get("acts"), list):
        return None
    acts = [a for a in (clean_act(x) for x in p["acts"][:MAX_ACTS]) if a]
    if not acts:
        return None
    return {"title": str(p.get("title") or "").strip()[:60], "acts": acts,
            "notes": str(p.get("notes") or "")[:MAX_TEXT], "by": p.get("by") if p.get("by") in ("claude", "rules", "hand") else "hand",
            "made": _num(p.get("made"), 0, 1e11, 0)}


# ---------- without Claude: the plan by rules ----------
# words in the owner's notes that tell the energy of a part (English and, as the notes often are, German)
CALM_WORDS = ("calm", "quiet", "ambient", "chill", "arriv", "slow", "soft", "end", "lounge", "doors",
              "ruhig", "ankommen", "langsam", "sanft", "ausklang", "ende", "einlass")   # (German)
PEAK_WORDS = ("peak", "drop", "fire", "climax", "high", "wild", "rave", "party", "techno", "show",
              "höhepunkt", "feuer", "abriss")                                              # (German)


def plan_by_rules(notes: str) -> dict | None:
    """Each line of the notes an act ("21:00 arrival, calm"): its time, its words as motif and name, the energy from
    words like "calm" or "peak"; the worlds and colours go round."""
    acts = []
    palette = ("#4a6cff", "#28c7b7", "#9b5cff", "#ff8a3d", "#ff3d7f", "#ffd24a", "#3d9bff")
    for line in str(notes or "").splitlines():
        line = line.strip(" -*•\t")
        if not line:
            continue
        m = re.match(r"(\d{1,2}[:.h]\d{2})\s*[-–:]?\s*(.*)", line)
        at, words = (_hhmm(m.group(1)), m.group(2)) if m else ("", line)
        words = words.strip(" ,;–-") or line
        low = words.lower()
        peak = any(w in low for w in PEAK_WORDS)
        energy = 0.9 if peak else 0.2 if any(w in low for w in CALM_WORDS) else 0.5
        i = len(acts)
        acts.append({"at": at, "name": words[:40], "mood": "", "prompt": words, "calm": "", "wild": "",
                     "world": settings.WORLDS[i % len(settings.WORLDS)], "fx": "", "colour": palette[i % len(palette)],
                     "energy": energy, "peak": peak})
        if len(acts) >= MAX_ACTS:
            break
    return clean_plan({"title": "", "acts": acts, "notes": notes, "by": "rules", "made": time.time()})


# ---------- the clock ----------
def minutes(hhmm: str) -> int:
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def act_at(acts: list, now_min: int) -> int:
    """The act that plays at this time of day (minutes since midnight): the last one that has begun. The night counts
    from the first act's time, so acts after midnight belong to it. -1 before the first act and once the night is
    over (the last act's length, at least three hours, after it began). An act without a time never begins by the
    clock – it follows the one before it by hand."""
    timed = [(i, minutes(a["at"])) for i, a in enumerate(acts) if a.get("at")]
    if not timed:
        return -1
    first = timed[0][1]
    since = (now_min - first) % 1440               # minutes since the night began (wrapping past midnight)
    cur, last_at = -1, 0
    for i, t in timed:
        at = (t - first) % 1440
        if at < last_at:                           # out of order: the rest of the list is not read by the clock
            break
        last_at = at
        if at <= since:
            cur = i
    if cur < 0:
        return -1
    end = last_at + max(180, acts[timed[-1][0]].get("mins") or 0)
    return -1 if since > end else cur


# ---------- what an act sets ----------
def act_settings(act: dict) -> dict:
    """The settings an act brings: its motif, its world, its effect and, from its energy, how far each picture departs,
    how fast the camera flies and turns, how much the colours drift."""
    e = float(act.get("energy", 0.5))
    out = {"prompt": act["prompt"], "strength": round(0.3 + 0.35 * e, 3), "zoom": round(0.002 + 0.02 * e, 4),
           "rot": round(0.05 + 0.8 * e, 3), "hue": round(1.0 + 6.0 * e, 2), "drift": round(0.3 + 0.4 * e, 3),
           "fx": act.get("fx", "")}
    if act.get("fx"):
        out["fx_amt"] = round(0.3 + 0.5 * e, 3)
    if act.get("world") in settings.WORLDS:
        out.update(world=act["world"], world_mix=0.0)
    return out


def shaded(act: dict, energy: float) -> dict:
    """The numbers of an act at another energy (the live shading), never further than 0.3 from the act's own."""
    e0 = float(act.get("energy", 0.5))
    e = min(1.0, max(0.0, min(e0 + 0.3, max(e0 - 0.3, energy))))
    s = act_settings({**act, "energy": e})
    return {k: s[k] for k in ("strength", "zoom", "rot", "hue", "drift")}


# ---------- what plays ----------
night: dict = {"plan": None, "idx": -1, "st": "none", "error": "", "shade": None, "shade_at": 0.0, "clock_idx": None}


def load() -> None:
    try:
        with open(plan_path(), encoding="utf-8") as f:
            night["plan"] = clean_plan(json.load(f))
    except (OSError, ValueError):
        night["plan"] = None
    night["st"] = "ready" if night["plan"] else "none"


def save(plan: dict) -> None:
    path = plan_path()
    os.makedirs(os.path.dirname(path), mode=0o700, exist_ok=True)
    tmp = path + ".tmp"
    with open(os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w", encoding="utf-8") as f:
        json.dump(plan, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)


def msg() -> dict:
    p = night["plan"]
    return {"night": {"plan": p, "idx": night["idx"], "st": night["st"], "error": night["error"],
                      "shade": night["shade"]}}


def tell() -> None:
    """To this Mac and Dream Control only: the plan carries the owner's notes."""
    text = json.dumps(msg(), ensure_ascii=False)
    for c in list(hub.clients):
        if rights.can(hub.roles.get(c), "control") and not rights.can(hub.roles.get(c), "eyes_only"):
            outbox.post(c, text)


async def make(notes: str) -> None:
    """A plan of the owner's notes – by Claude, or (without it) by rules. Replaces the plan in use."""
    notes = str(notes or "")[:MAX_TEXT].strip()
    if not notes:
        return
    night.update(st="making", error="")
    tell()
    out = await claude.ask_async("plan", "plan", PLAN_SYSTEM, "The owner's notes for tonight:\n\n" + notes,
                                 schema=PLAN_SCHEMA, max_tokens=8000, timeout=180.0)
    plan = clean_plan({**out["data"], "notes": notes, "by": "claude", "made": time.time()}) if out else None
    if plan is None:
        night["error"] = claude.status["st"] if not out else "empty"
        plan = plan_by_rules(notes)
    if plan is None:
        night.update(st="ready" if night["plan"] else "none", error="empty")
        tell()
        return
    with contextlib.suppress(OSError):
        save(plan)
    night.update(plan=plan, idx=-1, st="ready", shade=None)
    tell()


async def edit(p) -> None:
    """The plan as the owner changed it by hand."""
    plan = clean_plan(p)
    if plan is None:
        return
    old = night["plan"] or {}
    plan.update(notes=old.get("notes", plan["notes"]), by="hand" if old.get("by") != "hand" and old else plan["by"],
                made=old.get("made", time.time()))
    with contextlib.suppress(OSError):
        save(plan)
    night.update(plan=plan, st="ready", idx=min(night["idx"], len(plan["acts"]) - 1))
    tell()


async def go(to, by: str | None = None) -> None:
    """Into an act: "next", "prev", an index, or "stop" (the plan stops playing, what is set stays)."""
    plan = night["plan"]
    if not plan:
        return
    n = len(plan["acts"])
    if to == "stop":
        night.update(idx=-1, shade=None)
        await hub.apply({"night": False}, by=by)
        tell()
        return
    idx = night["idx"] + 1 if to == "next" else night["idx"] - 1 if to == "prev" else to
    if not isinstance(idx, int) or isinstance(idx, bool) or not 0 <= idx < n:
        return
    if not hub.state.get("night"):
        await hub.apply({"night": True}, by=by)
    await enter(idx, hand=True)


async def enter(idx: int, hand: bool = False) -> None:
    """An act begins: its settings glide in. By the clock, a setting a hand set lately is left alone; by a hand
    ("next act") everything comes."""
    act = night["plan"]["acts"][idx]
    goal = act_settings(act)
    if not hand:
        goal = {k: v for k, v in goal.items() if not hub.by_hand(k, HAND_SECS)}
    night.update(idx=idx, shade=None, shade_at=time.monotonic())
    await hub.glide_to(goal)
    tell()


async def shade() -> None:
    """The live shading of the act in play: the small model, the plan as the cached system text."""
    plan, idx = night["plan"], night["idx"]
    act = plan["acts"][idx]
    room = sense.now()
    if not room["music"] and not room["movement"]:
        return                                     # nothing new in the room to shade with
    system = LIVE_SYSTEM + "\n\nThe plan of tonight:\n" + json.dumps(
        {"title": plan["title"], "acts": [{k: a[k] for k in ("name", "mood", "prompt", "world", "colour", "energy", "peak")}
                                          for a in plan["acts"]]}, ensure_ascii=False)
    user = json.dumps({"act": idx, "act_name": act["name"], "now_showing": hub.state["prompt"], "room": room},
                      ensure_ascii=False)
    out = await claude.ask_async("act", "live", system, user, schema=LIVE_SCHEMA, max_tokens=1500, timeout=20.0)
    if not out or night["idx"] != idx or not hub.state.get("night"):
        return
    d = out["data"]
    change = {**shaded(act, _num(d.get("energy"), 0, 1, act["energy"]))}
    prompt = re.sub(r"\s+", " ", str(d.get("prompt") or "")).strip()[:300]
    if prompt:
        change["prompt"] = prompt
    change = {k: v for k, v in change.items() if not hub.by_hand(k, HAND_SECS)}
    night["shade"] = {"why": str(d.get("why") or "")[:80], "energy": round(_num(d.get("energy"), 0, 1, act["energy"]), 2),
                      "t": round(time.time(), 1)}
    if change:
        await hub.apply(change, by=None)
    tell()


async def tick(now: float | None = None) -> None:
    """One look at the clock: the act that should play, and its shading."""
    plan = night["plan"]
    if not plan or not hub.state.get("night"):
        return
    if hub.state.get("night_follow", "clock") == "clock":
        lt = time.localtime(now if now is not None else time.time())
        want = act_at(plan["acts"], lt.tm_hour * 60 + lt.tm_min)
        if want != night["clock_idx"]:             # the clock reached another act (a hand may have moved on meanwhile)
            night["clock_idx"] = want
            if want >= 0 and want != night["idx"]:
                await enter(want)
                return
    if (night["idx"] >= 0 and hub.state.get("night_live") and time.monotonic() - night["shade_at"] >= LIVE_SECS
            and (not hub.live.get("night_shade") or hub.live["night_shade"].done())):
        night["shade_at"] = time.monotonic()
        hub.live["night_shade"] = asyncio.create_task(shade())


async def loop() -> None:
    while True:
        await asyncio.sleep(5)
        try:
            await tick()
        except Exception as e:  # noqa: BLE001 - never let the night's loop die
            print("night loop:", repr(e)[:200], flush=True)


def _switched() -> None:
    """The plan was switched on or off: on, the clock is read anew (its act comes at once); off, no act plays."""
    night.update(clock_idx=None, **({} if hub.state.get("night") else {"idx": -1, "shade": None}))
    tell()


load()
hub.on_change("night", _switched)
hub.on_change("night_follow", _switched)
