"""#368: Claude as the director – the plan of the next chapters of the show, asked for by the stage.

The stage's autopilot plays the show in chapters: a theme (a motif, a world, a movement, at most one abstracting layer
…) with a few variations, each changing exactly one thing, then a contrast. When a chapter ends the stage asks for the
next ones (`{"director": {"ask": ctx}}` over `/ctl`); whatever comes back, or nothing, the show never waits – without an
answer the stage's own rules plan the chapter.

- `catalog()`: everything a chapter may name, read from the settings table and the lists (worlds, picture styles, the
  effects, the looks and ways of the depth light) – nothing else ever reaches the stage.
- `asking(ctx, cat)`: the instruction and the text for the model – the artistic job, the catalog and the moment
  (liveliness, language, music, what was played, what is seen, the VJ's wish).
- `normalise(plan, cat)`: the one gate. Whatever the model wrote is repaired or dropped: a value outside the catalog
  never passes, at most MAX_CHAPTERS chapters.
- `plan(ctx)`: Claude first (`claude.ask`, the tier "words", structured output), then the local model through Ollama
  (`words.ask`: the JSON read tolerantly from its text), else nothing. #207: "Words only on this Mac" (`words_local`)
  sends nothing to Claude. A small JPEG of Dream's own output (`ctx.picture`) goes only to Claude and only while the
  input is "Dream only"; it is never logged or kept.
- `request(sock, raw)`: what `/ctl` calls – at most one request at a time and at least GAP seconds between two; the
  answer goes to the one who asked, never awaited in `/ctl`'s loop. Only this Mac and Dream Control (the check is in
  ctl.py, never only in the page)."""
import asyncio
import base64
import binascii
import json
import math
import re
import time

import claude
import hub
import i18n
import outbox
import playlists
import settings
import words

V = 1
MAX_CHAPTERS = 4
MAX_VARIATIONS = 5
GAP = 20.0                      # s: at least this between the starts of two requests
SECS = (60, 360)                # how long a chapter may be
MOTIF_WORDS = (6, 30)
TITLE_MAX, WHY_MAX, SAY_MAX = 60, 140, 80
PICTURE_MAX = 200_000           # bytes of the small JPEG the stage may send along
PICTURE_MODES = ("dream",)     # only the dream itself: never a camera, never the owner's pictures or clips

MOVES = ("still", "drift", "pull", "push", "turn", "tunnel", "travel")
COLOURS = ("calm", "shift", "vivid")
ARCS = ("rise", "wave", "fall")
VARY = ("world", "move", "layer", "body", "light", "colour", "motif", "style")
# what may be '' (none / as the world has it)
OPTIONAL = ("world", "style", "layer", "body", "light")

MOVE_SAYS = {"still": "the camera stands", "drift": "a slow drift", "pull": "a pull inwards (zoom in)",
             "push": "a push outwards (zoom out)", "turn": "the picture turns", "tunnel": "a flight through a tunnel",
             "travel": "a journey from motif to motif"}
COLOUR_SAYS = {"calm": "the colours stay", "shift": "the colours wander slowly", "vivid": "the colours wander fast"}
ARC_SAYS = {"rise": "builds up to its end", "wave": "rises and falls", "fall": "calms down to its end"}
LAYER_SAYS = {"kaleido": "kaleidoscope", "mandala": "mandala", "mirror": "mirror", "tunnel": "tunnel of the picture",
              "waves": "waves bend the picture", "feedback": "feedback echoes", "trails": "trails of motion",
              "pixel": "big pixels", "raster": "print raster", "rgb": "colour channels apart", "glitch": "glitch",
              "hue": "hue rotation"}

_CTRL = re.compile(r"[\x00-\x1f\x7f<>{}\[\]`\\]")


def _names(key: str) -> dict:
    return {v: n for v, n in settings.SETTINGS[key].names if v}


def catalog() -> dict:
    """Every value a chapter may name, with what it means – from the settings table and the lists."""
    s = settings.SETTINGS
    return {
        "world": {w: n for w, n in _names("world").items() if w in s["world"].choices},
        "style": {k: k for k in playlists.PICTURE_STYLES},
        "move": dict(MOVE_SAYS),
        "layer": {k: LAYER_SAYS.get(k, k) for k in playlists.FX},
        "body": {k: n for k, n in _names("body_look").items() if k in s["body_look"].choices},
        "light": {k: n for k, n in _names("depth_move").items() if k in s["depth_move"].choices},
        "colour": dict(COLOUR_SAYS),
        "arc": dict(ARC_SAYS),
    }


# ---------- the gate ----------
def _text(v, n: int) -> str:
    if not isinstance(v, str):
        return ""
    t = " ".join(_CTRL.sub(" ", v).split())
    if len(t) <= n:
        return t
    cut = t[:n].rsplit(" ", 1)[0] if " " in t[:n] else t[:n]
    return cut.rstrip(" ,;:-–") or t[:n]


def _motif(v) -> str:
    """An English picture prompt of MOTIF_WORDS words – longer is cut, shorter is no motif ('')."""
    t = _text(v, 400)
    ws = t.split()
    if len(ws) < MOTIF_WORDS[0]:
        return ""
    return " ".join(ws[:MOTIF_WORDS[1]]).rstrip(" ,;:-–")


def _pick(v, values, optional: bool):
    if isinstance(v, str):
        v = v.strip().lower()
        if optional and v in playlists.OFF:
            return ""
        if v in values:
            return v
    return None


def _value(kind: str, v, cat: dict):
    """A valid value of this kind, or None."""
    if kind == "motif":
        return _motif(v) or None
    if kind == "style" and isinstance(v, str):
        v = playlists.OLD_STYLES.get(v.strip().lower(), v)
    return _pick(v, cat[kind], kind in OPTIONAL)


def _inspire(v) -> list:
    items = v if isinstance(v, list) else [v] if isinstance(v, str) else []
    out = []
    for w in items:
        w = settings.coerce("inspire", _text(w, 32)) if isinstance(w, str) else ""
        if w and "|" not in w and w.lower() not in (x.lower() for x in out):
            out.append(w)
    return out[:2]


def _secs(v) -> int:
    try:
        n = float(v)
    except (TypeError, ValueError, OverflowError):
        return 180
    if not math.isfinite(n):
        return 180
    return int(min(SECS[1], max(SECS[0], round(n))))


def _chapter(c, cat: dict) -> dict | None:
    if not isinstance(c, dict):
        return None
    title, motif = _text(c.get("title"), TITLE_MAX), _motif(c.get("motif"))
    if not title or not motif:
        return None
    out = {"v": V, "title": title, "why": _text(c.get("why"), WHY_MAX), "motif": motif,
           "inspire": _inspire(c.get("inspire"))}
    for kind, default in (("world", ""), ("style", ""), ("move", "drift"), ("layer", ""), ("body", ""),
                          ("light", ""), ("colour", "shift")):
        got = _value(kind, c.get(kind), cat)
        out[kind] = default if got is None else got
    arc = _pick(c.get("arc"), cat["arc"], False)
    out["arc"] = arc or "wave"
    out["secs"] = _secs(c.get("secs"))
    now = {k: out[k] for k in VARY}
    vs = []
    for x in c.get("variations") if isinstance(c.get("variations"), list) else ():
        if not isinstance(x, dict) or x.get("vary") not in VARY:
            continue
        to = _value(x["vary"], x.get("to"), cat)
        if to is None or to == now[x["vary"]]:   # no valid value, or no change: no variation
            continue
        now[x["vary"]] = to
        vs.append({"vary": x["vary"], "to": to, "say": _text(x.get("say"), SAY_MAX)})
        if len(vs) == MAX_VARIATIONS:
            break
    if not vs:
        return None
    out["variations"] = vs
    return out


def normalise(plan, cat: dict | None = None) -> list:
    """The chapters that pass, repaired: a list (or {"chapters": [...]}) in, at most MAX_CHAPTERS valid chapters out."""
    cat = cat or catalog()
    if isinstance(plan, dict):                  # one bare chapter (a local model's cut-off answer) is a plan of one
        plan = [plan] if "motif" in plan else plan.get("chapters", plan.get("plan"))
    if not isinstance(plan, list):
        return []
    out = []
    for c in plan[:MAX_CHAPTERS * 3]:
        ch = _chapter(c, cat)
        if ch is not None:
            out.append(ch)
        if len(out) == MAX_CHAPTERS:
            break
    return out


# ---------- the moment ----------
def context(raw) -> dict:
    """The stage's ctx, made safe: every field of its kind and size (the picture as bytes, or None)."""
    r = raw if isinstance(raw, dict) else {}
    try:
        level = float(r.get("level", 0.5))
        level = 0.5 if level != level else min(1.0, max(0.0, level))
    except (TypeError, ValueError, OverflowError):
        level = 0.5
    lang = r.get("lang") if r.get("lang") in ("de", "en") else "en"
    try:
        count = int(r.get("count", 2))
    except (TypeError, ValueError, OverflowError):
        count = 2
    played = []
    for p in r.get("played") if isinstance(r.get("played"), list) else ():
        if isinstance(p, dict):
            played.append({k: _text(p.get(k), 60) for k in ("title", "world", "layer", "move", "body")})
    ask_id = r.get("id")
    return {"level": round(level, 2), "lang": lang, "music": _text(r.get("music"), 200),
            "played": played[-12:], "sight": _text(r.get("sight"), 200), "wish": _text(r.get("wish"), 300),
            "count": min(3, max(1, count)), "picture": _picture(r.get("picture")),
            "id": ask_id if isinstance(ask_id, (int, str)) and not isinstance(ask_id, bool) and len(str(ask_id)) <= 40 else None}


def _picture(v) -> bytes | None:
    """A small JPEG (base64, perhaps as a data URL) – or None."""
    if not isinstance(v, str) or not v or len(v) > PICTURE_MAX * 4 // 3 + 64:
        return None
    v = v.split(",", 1)[1] if v.startswith("data:") else v
    try:
        b = base64.b64decode(v, validate=True)
    except (binascii.Error, ValueError):
        return None
    return b if b[:3] == b"\xff\xd8\xff" and len(b) <= PICTURE_MAX else None


SYSTEM = """You are the director of Dream, a live AI dream machine on a projector (an endless image-to-image loop, an
autopilot plays it). You plan the next chapters of the show; the autopilot plays them and tells the audience in one
line what it does. Write each chapter as an artist would:

- A theme with variations: the chapter's motif stays recognisable throughout; each variation changes exactly one
  thing on purpose (its "vary"), the one that makes the motif sing anew. After the variations, the next chapter is a
  contrast (another world, another movement, another kind of motif).
- At most one abstracting layer at a time (kaleido, mandala, mirror, tunnel …) – it is the chapter's "layer"; a
  variation may swap it, never add a second. A transformed motif ("body") takes the motif apart too: never a body
  together with a layer other than waves, trails or hue. Leave about every second chapter clear – no layer, no body –, so the scene can be seen; kaleidoscope and
  mandala turn every scene into the same ornament: rarely, and late in a chapter as a variation.
- inspire: none, one or two inspirations of one to three words each (a painter, an epoch, a material, a technique).
- Liveliness 0..1 decides the energy: calm – light, depth, slow drift, still colours, long chapters, no layer or a
  soft one; wild – pull and tunnel, kaleidoscope and mandala, vivid colours, shorter chapters. Never a strobe.
- motif: an English picture prompt of 6 to 30 words, only what can be seen. No real persons, no brands, no text in
  the picture. It names a scene one could retell – who or what, doing what, where – and then the picture language it is
  made in – not only painting: photography (high speed, macro, underwater, long exposure, documentary), film stills,
  sculpture, glass, metal, textile, light, claymation, prints, collage, and styles from anime and manga, pop art,
  art nouveau and art deco to cubism, impressionism and surrealism … whatever makes the picture strongest. The
  livelier, the more the scene moves by itself: dancing people, faces that turn, animals in flight, plants unfurling,
  corals, weather and forces of nature, iridescent geometric forms, unusual shapes and textures – things a moving
  dream can carry on – these are examples, not a list: invent freely, far beyond them. Beauty is as welcome as
  strangeness. Dream like the subconscious does: concrete and strange, things that do not belong together, wrong
  sizes, bodies and rooms that change. Range like a grown-up artist: tender, funny, absurd, sensual, melancholy,
  everyday-strange, joyful, uncanny – never decorative. Now and then (about one chapter in six, not in a row) the
  dream may turn dark or drastic: fear, disgust, shame, the body going wrong, shown plainly, not softened into
  ornament; most chapters are not dark. The scene is painted as a proper still first and the dream moves on top of it, so photographs and
  film stills hold as well as prints and paintings. Every chapter in another
  picture language and another feeling than the last ones.
- Not the look every image model falls into: no vague glow, nebulas or "abstract shapes" without a subject.
  Iridescent forms, crystals and geometry are welcome when they are a clear subject of their own.
- title, why and say in the language given (de: German, en: English): title up to 60 characters, why one sentence up
  to 140 characters on the artistic idea, say up to 80 characters – what the variation does, for the audience.
- Do not repeat what was played (title, world, layer, move, body). Take the music and the VJ's wish into account.
- No device twice: what a played title turns on (a flood, a melting, a growing, an animal, a church, a kitchen …) is
  used up. Each chapter takes another place, another element and another thing that goes wrong than all played ones.
- Only the values of the catalog below; "" where a field may be empty means none (or: as the style world has it).
- secs 60 to 360 per chapter; 1 to 5 variations, spread over the chapter.

The catalog (value: meaning):
"""


def asking(ctx: dict, cat: dict | None = None) -> tuple:
    """(instruction, text) for the model."""
    cat = cat or catalog()
    lines = [f"{kind}: " + "; ".join(f"{k}: {v}" for k, v in vals.items())
             + (' (or "" for none)' if kind in OPTIONAL else "") for kind, vals in cat.items()]
    system = SYSTEM + "\n".join(lines) + ("\nvary: " + ", ".join(VARY)
                                          + "; to is a value of that kind (for motif: a new English prompt).")
    level = ctx.get("level", 0.5)
    mood = "calm" if level < 0.34 else "lively" if level < 0.67 else "wild"
    out = [f"Plan the next {ctx.get('count', 2)} chapter(s).",
           f"Language: {ctx.get('lang', 'en')}.",
           f"Liveliness: {level} ({mood})."]
    if ctx.get("music"):
        out.append("The music: " + ctx["music"])
    if ctx.get("played"):
        out.append("Played already (do not repeat): " + json.dumps(ctx["played"], ensure_ascii=False))
    if ctx.get("sight"):
        out.append("What the picture shows now: " + ctx["sight"])
    if ctx.get("wish"):
        out.append("The VJ's wish: " + ctx["wish"])
    return system, "\n".join(out)


def schema(cat: dict | None = None) -> dict:
    """The answer's JSON schema (structured output: no ranges or lengths – the gate keeps those)."""
    cat = cat or catalog()

    def enum(kind):
        return {"type": "string", "enum": (["", *cat[kind]] if kind in OPTIONAL else list(cat[kind]))}
    chapter = {"type": "object", "additionalProperties": False,
               "required": ["title", "why", "motif", "inspire", "world", "style", "move", "layer", "body", "light",
                            "colour", "arc", "secs", "variations"],
               "properties": {"title": {"type": "string"}, "why": {"type": "string"}, "motif": {"type": "string"},
                              "inspire": {"type": "array", "items": {"type": "string"}},
                              **{k: enum(k) for k in ("world", "style", "move", "layer", "body", "light", "colour", "arc")},
                              "secs": {"type": "integer"},
                              "variations": {"type": "array", "items": {
                                  "type": "object", "additionalProperties": False, "required": ["vary", "to", "say"],
                                  "properties": {"vary": {"type": "string", "enum": list(VARY)},
                                                 "to": {"type": "string"}, "say": {"type": "string"}}}}}}
    return {"type": "object", "additionalProperties": False, "required": ["chapters"],
            "properties": {"chapters": {"type": "array", "items": chapter}}}


def read_json(text) -> object:
    """The first JSON object or list in a model's text (fences, words before and after are left out) – or None."""
    if not isinstance(text, str):
        return None
    dec = json.JSONDecoder()
    for i, ch in enumerate(text):
        if ch in "{[":
            try:
                return dec.raw_decode(text, i)[0]
            except ValueError:
                continue
    return None


LOCAL_TAIL = ('\n\nAnswer with JSON only, no other words: {"chapters": [{"title": …, "why": …, "motif": …, '
              '"inspire": [], "world": …, "style": "", "move": …, "layer": …, "body": "", "light": "", "colour": …, '
              '"arc": …, "secs": …, "variations": [{"vary": …, "to": …, "say": …}]}]}')


def plan_sync(ctx: dict) -> dict:
    """Blocking: {plan, by, state} – Claude, else the local model, else nothing."""
    cat = catalog()
    system, text = asking(ctx, cat)
    local_only = bool(hub.state.get("words_local", False))
    state = "local" if local_only else ""
    if not local_only:
        content = text
        if ctx.get("picture") and hub.state.get("mode") in PICTURE_MODES:
            content = [claude.Picture(ctx["picture"]), "This is what the audience sees now (Dream's output).\n" + text]
        out = claude.ask("director", "words", system, content, schema=schema(cat), max_tokens=2500, timeout=25.0)
        state = claude.status["st"] if out is None else "ready"
        chapters = normalise((out or {}).get("data"), cat)
        if chapters:
            return {"plan": chapters, "by": "claude", "state": "ready"}
        if out is not None:
            state = "error"     # Claude answered, but nothing passed the gate
    answer = words.ask("director", system, text + LOCAL_TAIL, temperature=0.7, max_tokens=2500, timeout=60.0,
                       without=state if not local_only else "")
    chapters = normalise(read_json(answer), cat)
    return {"plan": chapters, "by": "local" if chapters else "", "state": state}


async def plan(ctx: dict) -> dict:
    return await asyncio.get_running_loop().run_in_executor(None, plan_sync, ctx)


# ---------- the requests of /ctl ----------
gate: dict = {"t": -1e9, "task": None}


def busy(now: float | None = None) -> str:
    """'' when a request may start now, else why not ('busy': one is under way, 'wait': too soon after the last)."""
    if gate["task"] is not None and not gate["task"].done():
        return "busy"
    if (time.monotonic() if now is None else now) - gate["t"] < GAP:
        return "wait"
    return ""


def _post(sock, body: dict, ask_id) -> None:
    outbox.post(sock, json.dumps({"director": {**body, **({"id": ask_id} if ask_id is not None else {})}},
                                 ensure_ascii=False))


async def _run(sock, ctx: dict) -> None:
    try:
        out = await plan(ctx)
    except Exception as e:  # noqa: BLE001 - the stage plans by its rules; never the message (it may quote a request)
        print("Director:", type(e).__name__, flush=True)
        out = {"plan": [], "by": "", "state": "error"}
    _post(sock, out, ctx.get("id"))


def request(sock, raw) -> None:
    """`{"director": {"ask": ctx}}` of /ctl: starts the request in the background, or answers at once why not."""
    ctx = context(raw)
    why = busy()
    if why == "wait" and ctx["wish"]:              # #370: a wish is the VJ's own word – it does not wait for the gap
        why = ""
    if why:
        _post(sock, {"plan": [], "by": "", "state": why,
                     "retry": round(max(0.0, GAP - (time.monotonic() - gate["t"])), 1)}, ctx.get("id"))
        return
    gate["t"] = time.monotonic()
    gate["task"] = hub.live["director"] = asyncio.create_task(_run(sock, ctx))


# ---------- #371: the director explains how it does it ----------
# The window "Direction" asks; the answer is a few steps, each naming the controls it is about – the stage lets them
# flash, so the explanation is seen on the panel and hardly read. Claude with the stronger tier (a VJ who teaches),
# else the rule below. Never a picture, never more than the settings' values and the chapter's own words.
EXPLAIN_GAP = 8.0
EXPLAIN_STEPS = 4
EXPLAIN_KEYS = ("prompt", "inspire", "world", "strength", "mix", "zoom", "rot", "hue", "drift", "mode", "fx_amt",
                "depth_light", "depth_lines", "depth_tempo", "depth_gobo", "depth_move", "body_amt", "body_look", "style")
# what each control does, said once – the rule's sentences and what the model is told
KEY_SAYS = {
    "prompt": "The motif: what the picture shows. Everything else is how it is shown.",
    "inspire": "Inspirations: one or two words woven into the motif, strong at first, then settled.",
    "world": "The style world: one picture language for the motif.",
    "strength": "Transformation: how far each picture moves away from the last. Low keeps the motif, high dissolves it.",
    "mix": "Dream share: how much the dream paints over the input.",
    "zoom": "Zoom pull: the camera travels into the picture or out of it.",
    "rot": "Rotation: the picture turns while it travels.",
    "hue": "Colour drift: how fast the colours wander.",
    "drift": "Drift: how freely the dream wanders away from its start.",
    "mode": "The input: what the dream paints from.",
    "fx_amt": "Effect strength: how much the effect takes the picture apart.",
    "depth_light": "Depth light: light around and behind the motif, from the picture's own depth.",
    "depth_lines": "Contours: patterns of light along the motif's edges.",
    "depth_tempo": "Tempo of the light.",
    "depth_gobo": "Shadow patterns: the light falls through a stencil over the motif.",
    "depth_move": "The way the light moves.",
    "body_amt": "Transform the motif: how much of another material it becomes.",
    "body_look": "The material the motif becomes.",
    "style": "The picture style.",
}
RULE_ORDER = ("prompt", "world", "strength", "zoom", "rot", "hue", "depth_light", "body_amt", "fx_amt", "inspire")
explain_gate: dict = {"t": -1e9, "task": None}

EXPLAIN_SYSTEM = """You are the second VJ at Dream, a live AI dream machine (an endless image-to-image loop on a
projector). You direct the show as an autopilot and the VJ beside you asks how you do what is on now. Teach like a
master at the desk: show, hardly talk. Answer in at most 4 steps. Each step names one to three controls (their keys)
and says in ONE short sentence (at most 10 words) what that control does to the picture right now and why you set it
so - concrete, no filler, no praise. Name a control as a VJ would say it ("transformation", "zoom pull", "depth
light"), never by its key, and give at most one number per step. Order the steps as you would build the look by
hand. `say` is one sentence that sums the look up (at most 16 words). Use only keys from the list. Write in the
language asked for. The controls and what they do:
""" + "\n".join(f"- {k}: {v}" for k, v in KEY_SAYS.items())


def explain_schema() -> dict:
    return {"type": "object", "additionalProperties": False, "required": ["say", "steps"], "properties": {
        "say": {"type": "string"},
        "steps": {"type": "array", "items": {"type": "object", "additionalProperties": False, "required": ["keys", "say"],
                  "properties": {"keys": {"type": "array", "items": {"type": "string", "enum": list(EXPLAIN_KEYS)}},
                                 "say": {"type": "string"}}}}}}


def explain_gate_of(out) -> dict:
    """What an explanation may be, whoever wrote it: a sentence and at most EXPLAIN_STEPS steps with known keys."""
    o = out if isinstance(out, dict) else {}
    steps = []
    for st in o.get("steps") if isinstance(o.get("steps"), list) else ():
        if not isinstance(st, dict):
            continue
        keys = [k for k in (st.get("keys") if isinstance(st.get("keys"), list) else ()) if k in EXPLAIN_KEYS][:3]
        say = _text(st.get("say"), 160)
        if keys and say:
            steps.append({"keys": list(dict.fromkeys(keys)), "say": say})
    return {"say": _text(o.get("say"), 200), "steps": steps[:EXPLAIN_STEPS]}


def explain_context(raw) -> dict:
    r = raw if isinstance(raw, dict) else {}
    leads = [k for k in (r.get("leads") if isinstance(r.get("leads"), list) else ()) if k in EXPLAIN_KEYS]
    ask_id = r.get("id")
    return {"q": _text(r.get("q"), 200), "lang": r.get("lang") if r.get("lang") in ("de", "en") else "en",
            "title": _text(r.get("title"), 80), "now": _text(r.get("now"), 200), "why": _text(r.get("why"), 200),
            "leads": leads,
            "id": ask_id if isinstance(ask_id, (int, str)) and not isinstance(ask_id, bool) and len(str(ask_id)) <= 40 else None}


def _values(keys) -> dict:
    out = {}
    for k in keys:
        v = hub.state.get(k)
        out[k] = round(v, 3) if isinstance(v, float) else _text(v, 200) if isinstance(v, str) else v
    return out


def explain_by_rule(ctx: dict) -> dict:
    """Without a language model: what the controls it leads do, the ones that shape the look most first."""
    lead = [k for k in RULE_ORDER if k in ctx["leads"]] or [k for k in RULE_ORDER if k in ("prompt", "strength", "zoom")]
    vals, steps = _values(lead), []
    for k in lead:
        v = vals[k]
        if k in ("depth_light", "body_amt", "fx_amt", "zoom", "rot", "hue") and not v:
            continue                                   # at zero it does nothing now: nothing to show
        if k == "inspire" and not v:
            continue
        steps.append({"keys": [k], "say": i18n.t(KEY_SAYS[k], lang=ctx["lang"])})
        if len(steps) == EXPLAIN_STEPS:
            break
    return {"say": ctx["title"], "steps": steps}


def explain_sync(ctx: dict) -> dict:
    by, out = "", None
    if not hub.state.get("words_local", False):
        text = (f"Language: {'German' if ctx['lang'] == 'de' else 'English'}\n"
                f"The chapter on now: {ctx['title'] or '-'}\nWhat it does now: {ctx['now'] or '-'}\n"
                f"Its idea: {ctx['why'] or '-'}\n"
                f"The controls you lead right now, with their values: {json.dumps(_values(ctx['leads'] or EXPLAIN_KEYS), ensure_ascii=False)}\n"
                f"The VJ asks: {ctx['q'] or 'How do you do this?'}")
        res = claude.ask("director", "plan", EXPLAIN_SYSTEM, text, schema=explain_schema(), max_tokens=700, timeout=30.0)
        out = explain_gate_of((res or {}).get("data"))
        by = "claude" if out["steps"] else ""
    if not by:
        out, by = explain_by_rule(ctx), "rules"
    return {**out, "by": by}


async def _explain_run(sock, ctx: dict) -> None:
    try:
        out = await asyncio.get_running_loop().run_in_executor(None, explain_sync, ctx)
    except Exception as e:  # noqa: BLE001 - never the message (it may quote a request)
        print("Director explains:", type(e).__name__, flush=True)
        out = {**explain_by_rule(ctx), "by": "rules"}
    _post(sock, {"explain": out}, ctx.get("id"))


def explain_request(sock, raw) -> None:
    """`{"director": {"explain": {q, lang, title, now, why, leads, id}}}` of /ctl (Control only)."""
    ctx = explain_context(raw)
    now = time.monotonic()
    if (explain_gate["task"] is not None and not explain_gate["task"].done()) or now - explain_gate["t"] < EXPLAIN_GAP:
        _post(sock, {"explain": {**explain_by_rule(ctx), "by": "rules"}}, ctx.get("id"))   # asked too fast: the rule answers
        return
    explain_gate["t"] = now
    explain_gate["task"] = asyncio.create_task(_explain_run(sock, ctx))
