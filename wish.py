"""#296: a wish in words instead of sliders – the VJ says or types what they want ("slower and bluer, more ink"), and
Claude (the words tier, Haiku) sets the settings that do it: the settings it may touch are one tool whose fields are
those settings, each with its range or its choices and what it does; Dream checks every value against the settings
table (`settings.coerce`) before it is taken. One sentence comes back of what was changed, and "Undo" brings the values
from before. Only this Mac and Dream Control may wish (the `/ctl` filter, ctl.py); a guest never.

Without Claude (off, not signed in, offline, budget spent): today's way – the words become the prompt, rewritten into
English by the small local model (voice.to_english_prompt, Ollama)."""
import asyncio
import json
import time

import claude
import hub
import outbox
import playlists
import rights
import settings
import voice

MAX_TEXT = 500

# what a wish may change, and what it means – the picture's numbers and its look; never the cameras, the cloud, the
# model, the size, the devices, the movement detection or Claude's own budget
WHAT = {
    "prompt": "What the AI paints: one short, vivid English image prompt (visual details only). Change it only when the "
              "wish names a new subject, scene or look; keep the rest of the current prompt when only a detail changes.",
    "strength": "Transformation: how much each new picture departs from the last (low: calm and steady, high: wild).",
    "mix": "How much of the source (camera, picture, clip) shows through the dream.",
    "zoom": "Flight per picture: positive flies in, negative out, 0 stands still.",
    "rot": "Turning per picture in degrees: positive clockwise, negative the other way, 0 still.",
    "hue": "How fast the colours wander (0: they stay).",
    "drift": "Keeps the dream moving by itself without new input (0: off).",
    "drift_prompt": "The prompt drifts by itself through related motifs.",
    "smooth": "Softens the change between the shown pictures (higher: softer and slower).",
    "morph": "The motion between two AI pictures (0: a cut).",
    "flow": "Shapes travel from one AI picture to the next (0: off).",
    "sens": "How strongly the music drives the picture.",
    "music_pattern": "What the music does to the picture: auto, or one fixed pattern.",
    "motion_sens": "How strongly movement steers the picture.",
    "fx": "The live effects, joined by '+' (e.g. 'tunnel+waves'); empty: none. Known: " + ", ".join(playlists.FX) + ".",
    "fx_amt": "The strength of the effects.",
    "fx_beat": "The effects pulse on the beat.",
    "style": "A painting style for the AI picture (only with the SDXL-Turbo model); empty: none.",
    "style_amt": "The strength of that style.",
    "world": "The style world of the painted eyes and the dream windows (classic, deepsea: bioluminescence, ink: ink and "
             "watercolour, etching: engraving, aurora).",
    "world_to": "The world the crossfade goes to.",
    "world_mix": "How far the crossfade is from 'world' (0) to 'world_to' (1).",
    "master": "Master brightness of the output (0: black).",
}
assert all(k in settings.SETTINGS for k in WHAT)

SYSTEM = """You are the hands of a VJ on Dream, a live AI dream machine (an endless image-to-image loop on a projector).
The VJ says in a few words what they want; you change the settings that do it with the tool set_settings – only the
settings the wish needs, by a fitting amount within their ranges (a little: about a fifth of the range; much: half),
starting from their current values. Then say in one short sentence, in the language of the wish, what you changed.
If the wish is unclear or nothing fits, change nothing and say so in that sentence."""


def _field(k: str) -> dict:
    s = settings.SETTINGS[k]
    if k == "style":
        f = {"type": "string", "enum": ["", *playlists.PICTURE_STYLES]}
    elif s.kind == "bool":
        f = {"type": "boolean"}
    elif s.number:
        f = {"type": "integer" if s.kind == "int" else "number", "minimum": s.lo, "maximum": s.hi}
    elif s.choices:
        f = {"type": "string", "enum": list(s.choices)}
    else:
        f = {"type": "string", "maxLength": 300}
    return {**f, "description": WHAT[k]}


TOOL = {
    "name": "set_settings",
    "description": "Changes Dream's settings. Give only the settings to change, and the sentence for the VJ.",
    "input_schema": {
        "type": "object",
        "properties": {"changes": {"type": "object", "properties": {k: _field(k) for k in WHAT},
                                   "additionalProperties": False},
                       "said": {"type": "string", "description": "One short sentence, in the language of the wish: "
                                                                 "what was changed (or why nothing)."}},
        "required": ["changes", "said"],
    },
}

# the last wish: what it heard, what it changed ([key, before, after]), the sentence, and what "Undo" brings back
last: dict = {"st": "none", "heard": "", "said": "", "changes": [], "error": "", "before": {}, "t": 0.0}


def msg() -> dict:
    return {"wish": {k: last[k] for k in ("st", "heard", "said", "changes", "error")} | {"undo": bool(last["before"])}}


def tell() -> None:
    """To this Mac and Dream Control only (a guest never wishes)."""
    text = json.dumps(msg(), ensure_ascii=False)
    for c in list(hub.clients):
        if rights.can(hub.roles.get(c), "control") and not rights.can(hub.roles.get(c), "eyes_only"):
            outbox.post(c, text)


def changes_of(tool_input) -> dict:
    """The changes of Claude's tool call that are allowed, inside their ranges, and really change something."""
    raw = tool_input.get("changes") if isinstance(tool_input, dict) else None
    out = {}
    for k, v in (raw.items() if isinstance(raw, dict) else ()):
        if k not in WHAT:
            continue
        try:
            v = settings.coerce(k, v)
        except (ValueError, TypeError, OverflowError):
            continue
        if v != hub.state.get(k):
            out[k] = v
    return out


async def _take(changes: dict, heard: str, said: str, st: str, error: str = "") -> None:
    before = {k: hub.state.get(k) for k in changes}
    last.update(st=st, heard=heard, said=said[:300], error=error, before=before, t=time.time(),
                changes=[[k, before[k], v] for k, v in changes.items()])
    if changes:
        await hub.apply(changes, by="wish")
    tell()


async def wish(text: str) -> None:
    """One wish of the VJ: Claude sets the settings – or, without it, the words become the prompt."""
    heard = " ".join(str(text or "").split())[:MAX_TEXT]
    if not heard:
        return
    last.update(st="working", heard=heard, said="", changes=[], error="", before={})
    tell()
    current = {k: hub.state.get(k) for k in WHAT}
    ask = "The wish: " + heard + "\nThe current settings: " + json.dumps(current, ensure_ascii=False)
    out = await claude.ask_async("wish", "words", SYSTEM, ask, tools=[TOOL],
                                 tool_choice={"type": "tool", "name": "set_settings"}, max_tokens=800, timeout=20.0)
    if out is not None:
        call = next((b for b in out["blocks"] if b["type"] == "tool_use" and b["name"] == "set_settings"), None)
        if call is not None:
            said = call["input"].get("said") if isinstance(call["input"].get("said"), str) else ""
            changes = changes_of(call["input"])
            await _take(changes, heard, said or "", "done" if changes else "nothing")
            return
    # without Claude: today's way – the words become the prompt (rewritten into English by the local model)
    error = claude.status["st"] if out is None else "error"
    prompt = await asyncio.get_running_loop().run_in_executor(None, voice.to_english_prompt, heard)
    changes = changes_of({"changes": {"prompt": prompt}})
    await _take(changes, heard, "", "fallback", error)


async def undo() -> None:
    """Brings the values from before the last wish back (once)."""
    if not last["before"]:
        return
    before, last["before"] = last["before"], {}
    await hub.apply(before, by="wish")
    last.update(st="undone", changes=[[k, after, was] for k, was, after in last["changes"]])
    tell()
