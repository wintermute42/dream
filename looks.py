"""#291: the looks of the new panel (the prototype console, `/console`). A look is a stand of the dream on a pad: a tap
plays it with a transition the user chooses, a long press keeps the stand of now on a free pad.

- Four looks are fixed and cannot be changed or deleted (owner's decision 2026-11-30): Mirror, Aura, Me in the dream
  and Costume – the home positions of the three sliders "Transform the room", "Transform me" and "Aura". They set only
  those sliders and switch the camera on as the input; motif, inspirations and effects stay as they are. Today only
  "Transform the room" has a setting (`strength`); "Transform me" and "Aura" have none yet (person segmentation and AR
  come later) – a look keeps their values, so the panel shows them, and nothing else reads them.
- The six pads of the inspirations (TILES at first): each can be given another word or emptied – kept in the same file.
- Own looks: OWN_SLOTS pads that keep what makes the picture now (LOOK_KEYS of the shared state, plus "me" and "aura")
  and can be deleted again. They live in the config folder (`looks.json`), never in the repository. With the input
  "picture" or "clip" a look also keeps the picture or clip fed in (a copy `look-…` beside the media, so it outlives the
  gallery); played, it feeds it in again. A look whose input file is gone does not switch the input at all – it never
  shows another picture as its own. Two own looks never carry the same name (" 2", " 3" …).

Playing a look goes through `hub.glide_to`: the numbers that shape the picture glide in the chosen time, everything
else is set at once, and a hand on a slider takes that slider out of the glide (hub.apply). Only roles with the right
"control" (this Mac, Dream Control) hear of looks or change them (ctl.py)."""
import json
import os
import re

import contextlib
import shutil
import uuid

import hub
import media
import paths
import settings

LOOKS_FILE = os.path.join(paths.config_dir(), "looks.json")
OWN_SLOTS = 8
TRANSITIONS = (0, 2, 4, 8, 16)          # seconds a look takes to come in; 0: a cut
DEFAULT_SECS = 4
# what an own look keeps: the input, the motif and its inspirations, the dream's sliders and their fine settings, the effects, the style and
# the seed – never the output (master brightness), the devices or the players (music, body, autopilot)
LOOK_KEYS = ("mode", "prompt", "inspire", "strength", "drift", "zoom", "hue", "mix", "rot", "smooth", "morph", "flow", "drift_prompt",
             "fx", "fx_amt", "fx_beat", "style", "style_amt", "style_ref", "style_ref_amt", "music_pattern", "seed")
MODES = ("dream", "cam", "img", "vid")  # the inputs a look may choose (#291: the input "light trails" is gone from the panel)
assert all(k in settings.SETTINGS for k in LOOK_KEYS)

# the fixed looks: how much of the room and of the person the AI transforms, and how much aura (all 0 … 1); "room" is
# the share of the slider "Transform the room" (strength)
ROOM_MOST = 0.95      # that slider's share 1 here: something of the room stays (#348: the hand can go on to 1)
FIXED = (
    {"id": "mirror", "icon": "🪞", "name": "Mirror", "room": 0.0, "me": 0.0, "aura": 0.0},
    {"id": "aura", "icon": "✨", "name": "Aura", "room": 0.12, "me": 0.0, "aura": 0.75},
    {"id": "dreamme", "icon": "🧚", "name": "Me in the dream", "room": 0.9, "me": 0.08, "aura": 0.35},
    {"id": "costume", "icon": "🎭", "name": "Costume", "room": 0.1, "me": 0.92, "aura": 0.25},
)
NAME = re.compile(r"[^\x00-\x1f\x7f<>]{1,24}")
# the pads of the inspirations (owner's decision 2026-11-30): six places, each can be given another word or emptied;
# these words are only how they start. The words are English (the AI reads English best); the pages translate the
# known ones.
TILES = ("leaves", "flowers", "rainbow", "butterflies", "stars", "crystals")

own: list = [None] * OWN_SLOTS
prefs: dict = {"secs": DEFAULT_SECS}
tiles: list = list(TILES)
now: dict = {"id": "", "me": 0.0, "aura": 0.0}     # the look played last and what it set of "me" and "aura"


def share(v) -> float:
    """A share 0 … 1, or 0 for anything that is not a finite number."""
    try:
        f = float(v)
    except (TypeError, ValueError, OverflowError):
        return 0.0
    return min(max(f, 0.0), 1.0) if f == f and f not in (float("inf"), float("-inf")) else 0.0


def clean_values(values) -> dict:
    """The part of a look's values Dream takes: known keys of LOOK_KEYS, each in the type and range of its setting."""
    out = {}
    for k, v in (values.items() if isinstance(values, dict) else ()):
        if k not in LOOK_KEYS:
            continue
        try:
            out[k] = settings.coerce(k, v)
        except (ValueError, TypeError, OverflowError):
            continue
    if out.get("mode") not in (None, *MODES):
        out.pop("mode")
    return out


def clean_name(v) -> str:
    v = " ".join(str(v or "").split())[:24]
    return v if NAME.fullmatch(v) else ""


def clean_word(v) -> str | None:
    """An inspiration's word as the setting `inspire` keeps it, or None for an empty place."""
    v = settings.coerce("inspire", v) if isinstance(v, str) else ""
    return v.split("|")[-1] if v else None


MEDIA_URL = re.compile(r"/media/([\w-]{1,80}\.(?:jpg|png|webp|gif|mp4|mov|webm))")


def media_path(m) -> str | None:
    """The file of {"kind": "img"|"vid", "url": "/media/…"} when it is one and exists, else None."""
    if not isinstance(m, dict) or m.get("kind") not in ("img", "vid") or not isinstance(m.get("url"), str):
        return None
    hit = MEDIA_URL.fullmatch(m["url"])
    path = hit and os.path.join(media.MEDIA_DIR, hit.group(1))
    return path if path and os.path.isfile(path) else None


def clean_look(look) -> dict | None:
    """An own look as Dream keeps it, or None for anything that is not one."""
    if not isinstance(look, dict):
        return None
    values = clean_values(look.get("values"))
    if not values:
        return None
    out = {"name": clean_name(look.get("name")) or "Look", "values": values, "me": share(look.get("me")), "aura": share(look.get("aura"))}
    m = look.get("media")
    if media_path(m) and os.path.basename(m["url"]).startswith("look-"):
        out["media"] = {"kind": m["kind"], "url": m["url"]}
    return out


def unique_name(name: str, slot: int) -> str:
    """The name, with " 2", " 3" … when another own pad already carries it."""
    taken = {o["name"].lower() for i, o in enumerate(own) if o and i != slot}
    n, out = 1, name
    while out.lower() in taken:
        n += 1
        out = f"{name[:24 - len(str(n)) - 1].rstrip()} {n}"
    return out


def drop_media(look) -> None:
    """The copy of the input a look kept (gone with the look or replaced)."""
    path = media_path(look.get("media")) if look else None
    if path and os.path.basename(path).startswith("look-"):
        with contextlib.suppress(OSError):
            os.remove(path)


def copy_media(m) -> dict | None:
    """A copy of the picture or clip fed in now, which the look keeps (the gallery and uploads are cleared)."""
    path = media_path(m)
    if not path:
        return None
    name = f"look-{uuid.uuid4().hex[:12]}{os.path.splitext(path)[1]}"
    try:
        shutil.copyfile(path, os.path.join(media.MEDIA_DIR, name))
    except OSError:
        return None
    return {"kind": m["kind"], "url": f"/media/{name}"}


def load() -> None:
    """The own looks and the chosen transition from looks.json; a broken or missing file: no own looks."""
    own[:] = [None] * OWN_SLOTS
    prefs["secs"] = DEFAULT_SECS
    tiles[:] = TILES
    try:
        with open(LOOKS_FILE, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return
    if not isinstance(data, dict):
        return
    for i, look in enumerate(data.get("own", [])[:OWN_SLOTS] if isinstance(data.get("own"), list) else []):
        own[i] = clean_look(look)
    if data.get("secs") in TRANSITIONS:
        prefs["secs"] = data["secs"]
    if isinstance(data.get("tiles"), list) and len(data["tiles"]) == len(TILES):
        tiles[:] = [clean_word(w) for w in data["tiles"]]


def save() -> None:
    os.makedirs(os.path.dirname(LOOKS_FILE), exist_ok=True)
    tmp = LOOKS_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump({"version": 1, "secs": prefs["secs"], "own": own, "tiles": tiles}, f, ensure_ascii=False, indent=1, allow_nan=False)
    os.replace(tmp, LOOKS_FILE)


def fixed_goal(look: dict) -> dict:
    """What a fixed look sets: the slider of the room and the camera as the input – nothing else."""
    return {"strength": round(look["room"] * ROOM_MOST, 3), "mode": "cam"}


def find(look_id) -> tuple[dict, dict] | None:
    """(the look, the settings it sets) for "mirror" … or "own:3"; None for an unknown id or an empty pad."""
    if not isinstance(look_id, str):
        return None
    for look in FIXED:
        if look["id"] == look_id:
            return look, fixed_goal(look)
    m = re.fullmatch(r"own:(\d)", look_id)
    if m and int(m.group(1)) < OWN_SLOTS and own[int(m.group(1))]:
        look = own[int(m.group(1))]
        return look, dict(look["values"])
    return None


def msg() -> dict:
    """What a panel hears: the fixed looks (with what they set), the own pads, the transition, the look played last."""
    return {"looks": {"fixed": [{**f, "values": fixed_goal(f)} for f in FIXED], "own": own, "secs": prefs["secs"],
                      "transitions": list(TRANSITIONS), "now": dict(now), "slots": OWN_SLOTS,
                      "tiles": list(tiles)}}


async def play(look_id, secs=None) -> bool:
    """The look comes in: its numbers glide in `secs` (the chosen transition by default), the rest is set at once."""
    found = find(look_id)
    if not found:
        return False
    look, goal = found
    secs = secs if secs in TRANSITIONS else prefs["secs"]
    now.update(id=look_id, me=look["me"], aura=look["aura"])
    if goal.get("mode") in ("img", "vid"):
        m = look.get("media")
        if media_path(m):
            await media.show(m["kind"], m["url"])
        else:
            goal.pop("mode")        # the look's picture is gone: never show the one loaded now as if it were the look's
    await hub.glide_to({k: v for k, v in goal.items() if k in settings.SETTINGS}, secs=secs, by="look")
    return True


def keep(slot, name, src=...) -> bool:
    """The stand of now on an own pad (it replaces what was there). `src`: the picture or clip the stage feeds in, as
    the panel read it from the stage ({"kind", "url"}, or None: none the server has – a file picked on the stage);
    left out, the one the server fed in last."""
    if not isinstance(slot, int) or isinstance(slot, bool) or not 0 <= slot < OWN_SLOTS:
        return False
    values = clean_values({k: hub.state[k] for k in LOOK_KEYS})
    look = {"name": unique_name(clean_name(name) or f"Look {slot + 1}", slot), "values": values, "me": now["me"], "aura": now["aura"]}
    if values.get("mode") in ("img", "vid"):
        kept = copy_media(media.current["media"] if src is ... else src)
        if kept and kept["kind"] == values["mode"]:
            look["media"] = kept
        elif kept:
            drop_media({"media": kept})
    drop_media(own[slot])
    own[slot] = look
    now["id"] = f"own:{slot}"
    save()
    return True


def delete(slot) -> bool:
    if not isinstance(slot, int) or isinstance(slot, bool) or not 0 <= slot < OWN_SLOTS or own[slot] is None:
        return False
    drop_media(own[slot])
    own[slot] = None
    if now["id"] == f"own:{slot}":
        now["id"] = ""
    save()
    return True


def set_secs(secs) -> bool:
    if secs not in TRANSITIONS or isinstance(secs, bool):
        return False
    prefs["secs"] = secs
    save()
    return True


def set_tile(i, word) -> bool:
    """Another word on the inspiration pad i, or "" to empty it."""
    if not isinstance(i, int) or isinstance(i, bool) or not 0 <= i < len(TILES) or not isinstance(word, str):
        return False
    w = clean_word(word)
    if word.strip() and not w:
        return False
    tiles[i] = w
    save()
    return True


async def op(m) -> bool:
    """One message of a panel: {"play": id, "secs": n} | {"keep": slot, "name": text[, "media": {kind, url} | null]}
    | {"delete": slot} | {"secs": n}
    | {"tile": i, "word": text} (an inspiration pad; "" empties it).
    True when something changed that every panel must hear."""
    if not isinstance(m, dict):
        return False
    if "play" in m:
        return await play(m["play"], m.get("secs"))
    if "keep" in m:
        return keep(m["keep"], m.get("name"), *(() if "media" not in m else (m["media"],)))
    if "delete" in m:
        return delete(m["delete"])
    if "secs" in m:
        return set_secs(m["secs"])
    if "tile" in m:
        return set_tile(m["tile"], m.get("word"))
    return False


load()
