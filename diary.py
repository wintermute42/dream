"""#332: the subconscious's dream diary – the owner's impressions of the day, their joint reading before the next dream,
and the dream memory: every finished dream leaves a short entry (story, figures, symbols, feeling, look, where it came
from), the owner's notes say what mattered and why, and what mattered returns in later dreams while the rest fades.

Everything here is the owner's and private: it lives in the config folder (`subconscious/diary/`, folders 0700, files
0600), never in this repository, a log or a clip's description. A photo of an impression is kept by the subconscious
beside the influences' memories (`subconscious.memory_path`); the diary holds its id at most, never the picture.
Impressions are kept as they were given; a reading stands beside them and never replaces them. No model here: the
reading asks Claude (`claude.ask`), without Claude a plain rule reads."""
import datetime
import json
import os
import re
import uuid

import paths

KEEP_IMPRESSIONS = 300
KEEP_ENTRIES = 500
HALF_LIFE_DAYS = 10.0      # an earlier dream nobody spoke of is half as present after this long
FADED = 0.2                # below this an entry is no longer told to the interpreter (it stays in the diary)
MATTERS, FADES = 2.0, -0.75   # what a note of the owner adds: it mattered / it may fade
DIGEST = 10                # earlier dreams the interpreter is told at most
KINDS = ("feeling", "scene", "dynamic", "")
ID = re.compile(r"[0-9a-f]{8}")


# ---------- files ----------
def folder() -> str:
    return os.path.join(paths.config_dir(), "subconscious", "diary")


def _path(name: str) -> str:
    return os.path.join(folder(), name)


def _read(name: str) -> list:
    try:
        with open(_path(name), encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return []
    return [x for x in data if isinstance(x, dict) and ID.fullmatch(str(x.get("id", "")))] if isinstance(data, list) \
        else []


def _write(name: str, data: list) -> None:
    os.makedirs(folder(), mode=0o700, exist_ok=True)
    tmp = _path(f"{name}.{os.getpid()}.tmp")
    with open(os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(tmp, _path(name))


def now() -> str:
    return datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")


def _days(since: str, at: datetime.datetime | None = None) -> float:
    try:
        then = datetime.datetime.fromisoformat(since)
    except (TypeError, ValueError):
        return 365.0
    return max(0.0, ((at or datetime.datetime.now()) - then).total_seconds() / 86400)


# ---------- impressions ----------
def impressions() -> list:
    out = []
    for x in _read("impressions.json"):
        pic = str(x.get("picture") or "")
        out.append({"id": x["id"], "at": str(x.get("at") or ""), "text": str(x.get("text") or "")[:1200],
                    "kind": x.get("kind") if x.get("kind") in KINDS else "",
                    "picture": pic if re.fullmatch(r"[0-9a-f]{12}", pic) else "",
                    "ai": bool(x.get("ai")) and bool(re.fullmatch(r"[0-9a-f]{12}", pic)),
                    "reading": str(x.get("reading") or "")})
    return out


def add_impression(text: str, kind: str = "", picture: str = "", ai: bool = False) -> dict:
    """Kept at once, as given. `picture`: the id of a photo the subconscious copied (without EXIF) already.
    #340 `ai`: the owner says the picture is AI-made and shows no real person – it may then be a dream's start picture."""
    if kind not in KINDS:
        raise ValueError("kind")
    text = (text or "").strip()[:1200]
    if not text and not picture:
        raise ValueError("impression")
    one = {"id": uuid.uuid4().hex[:8], "at": now(), "text": text, "kind": kind, "picture": picture,
           "ai": bool(ai and picture), "reading": ""}
    _write("impressions.json", (impressions() + [one])[-KEEP_IMPRESSIONS:])
    return one


def remove_impression(iid: str) -> dict | None:
    all_ = impressions()
    gone = next((x for x in all_ if x["id"] == iid), None)
    if gone:
        _write("impressions.json", [x for x in all_ if x["id"] != iid])
    return gone


def pending() -> list:
    """The impressions given since the last reading – read together before the next dream."""
    return [x for x in impressions() if not x["reading"]]


# ---------- the reading ----------
READ_SYSTEM = """You are the dream interpreter of an artist's subconscious. Over the day the owner gave impressions:
ideas, scenes, feelings, sometimes a photo. Read them TOGETHER, the way the dream-work turns a day into a dream - never
literally:
- condensation: two impressions become one image or one figure;
- displacement: what matters hides in a side detail;
- symbolisation: a thought becomes a picture;
- dramatisation: a feeling becomes an action.
No impression appears exactly as it was given - and yet every impression stays recognisable in the dream: each
gives at least one concrete, visible motif (the thing itself; for a photo its main subject) that whoever gave it finds
again in the pictures. List them in "carried": one entry per impression, its id and its motif (a few words). Out of
them make the story of ONE dream (English, one or two sentences, one
clear picture-idea, surreal, psychedelic, absurd, never kitsch). Let the symbolism be clear and the imagery absurd;
sometimes direct - the thing itself, plainly, in an impossible situation - instead of veiled.

The impressions are the heart of the dream: most of what is seen comes from them; the dream memory adds only a
little.

Archetypes: a known archetype plays when an impression names it or describes it (by name, by its look or its signs),
or when the owner's note in the dream memory says it mattered - never because it appeared in earlier dreams. Now and
then (about one dream in four) one that fits the day plays though nothing names it. Most dreams have no archetype: other people (strangers, a crowd, a child), animals, events, places,
things, moods, transformations - they need no archetype. List the keys of the archetypes that play (at most two).

The dream memory lists earlier dreams, most present first, with the owner's notes on what mattered and why. What
mattered may return - transformed, never copied. Sometimes (not often) the new dream continues an earlier one: name its
id in "continues" when new impressions connect to it or it mattered; otherwise "". If one impression has a photo and
the dream should grow out of it as a memory, name that impression's id in "memory"; otherwise "".
"why": in one or two short sentences, which impressions, archetypes and earlier dreams this dream grew from and how.
A photo is a memory: never name a real person, place or text in it."""

READ_SCHEMA = {"type": "object", "additionalProperties": False,
               "required": ["story", "meaning", "motifs", "carried", "archetypes", "continues", "memory", "why"],
               "properties": {"story": {"type": "string"}, "meaning": {"type": "string"},
                              "motifs": {"type": "array", "items": {"type": "string"}},
                              "carried": {"type": "array", "items": {
                                  "type": "object", "additionalProperties": False, "required": ["impression", "motif"],
                                  "properties": {"impression": {"type": "string"}, "motif": {"type": "string"}}}},
                              "archetypes": {"type": "array", "items": {"type": "string"}},
                              "continues": {"type": "string"}, "memory": {"type": "string"},
                              "why": {"type": "string"}}}


def named(text: str, known: dict) -> list:
    """The archetypes an impression names (by key or by name, any case) – the rule's recognition."""
    low = (text or "").lower()
    out = []
    for k, v in known.items():
        names = {k.replace("-", " "), k, str(v.get("name") or "").lower()}
        if any(n and re.search(r"(?<!\w)" + re.escape(n) + r"(?!\w)", low) for n in names):
            out.append(k)
    return out[:2]


def read_ask(items: list, known: dict, digest: list) -> str:
    out = ["Impressions (oldest first):"]
    for x in items:
        out.append(f"- {x['id']} ({x['kind'] or 'free'}{', with a photo' if x['picture'] else ''}): {x['text'] or '-'}")
    if known:
        out.append("Known archetypes (key: name - description - signs):\n" + "\n".join(
            f"- {k}: {v['name']} - {v.get('about', '')} - signs: {v.get('signs') or 'none'}" for k, v in known.items()))
    out.append("Dream memory:\n" + ("\n".join(digest) if digest else "(empty)"))
    return "\n".join(out)


def by_rule(items: list, known: dict) -> dict:
    """Without Claude: the last two impressions condensed into one picture, archetypes only when named."""
    texts = [x["text"] for x in items if x["text"]][-2:]
    story = " becomes ".join(t.rstrip(".") for t in texts) if len(texts) == 2 else (texts[0] if texts else
                                                                                   "a remembered moment, half forgotten")
    who = []
    for x in items:
        who += [k for k in named(x["text"], known) if k not in who]
    photo = next((x["id"] for x in reversed(items) if x["picture"]), "")
    return {"story": story[:400], "meaning": "", "motifs": [], "carried": [], "archetypes": who[:2], "continues": "",
            "memory": photo,
            "why": "by rule: the latest impressions condensed"}


def clean(raw: dict, items: list, known: dict) -> dict:
    """Only what can be made: known archetypes, an earlier dream that is still in the diary, a photo of these impressions.
    What each impression carries into the dream comes first among the motifs – they become the dream's symbols."""
    ids = {x["id"] for x in items if x["picture"]}
    have = {e["id"] for e in entries()}
    mine = {x["id"] for x in items}
    carried = [{"impression": c["impression"], "motif": str(c.get("motif") or "").strip()[:60]}
               for c in raw.get("carried") or [] if isinstance(c, dict) and c.get("impression") in mine
               and str(c.get("motif") or "").strip()]
    motifs = [c["motif"] for c in carried] + [str(m).strip()[:60] for m in raw.get("motifs") or [] if str(m).strip()]
    return {"story": str(raw.get("story") or "").strip()[:400] or "a remembered moment, half forgotten",
            "meaning": str(raw.get("meaning") or "").strip()[:400],
            "motifs": list(dict.fromkeys(motifs))[:8], "carried": carried,
            "archetypes": list(dict.fromkeys(k for k in raw.get("archetypes") or [] if k in known))[:2],
            "continues": raw.get("continues") if raw.get("continues") in have else "",
            "memory": raw.get("memory") if raw.get("memory") in ids else "",
            "why": str(raw.get("why") or "").strip()[:400]}


def read(known: dict, pictures=None, ask=None) -> dict | None:
    """Reads the pending impressions together (Claude, else the rule) and keeps the reading beside them; None when
    nothing is pending. `pictures(pid)` gives a small photo for Claude (or None)."""
    items = pending()
    if not items:
        return None
    raw, how = None, "rule"
    ask = ask or _ask_claude
    text = read_ask(items, known, digest())
    pics = []
    for x in items:
        pic = pictures(x["picture"]) if pictures and x["picture"] else None
        if pic is not None:
            pics += [f"The photo of impression {x['id']}:", pic]
    raw = ask(text, pics)
    if raw:
        how = "claude"
    plan = clean(raw or by_rule(items, known), items, known)
    one = {"id": uuid.uuid4().hex[:8], "at": now(), "how": how, "impressions": [x["id"] for x in items], **plan,
           "scene": ""}
    _write("readings.json", (readings() + [one])[-KEEP_IMPRESSIONS:])
    mark = {x["id"] for x in items}
    _write("impressions.json", [{**x, "reading": one["id"]} if x["id"] in mark else x for x in impressions()])
    return one


def _ask_claude(text: str, pics: list) -> dict | None:
    import claude
    import interpreter
    out = claude.ask("subconscious", "write", interpreter.with_rules(READ_SYSTEM), [*pics, text] if pics else text, schema=READ_SCHEMA,
                     max_tokens=1500, timeout=120.0)
    return out["data"] if out else None


def readings() -> list:
    return _read("readings.json")


def unused() -> dict | None:
    """The latest reading no dream was planned from yet."""
    return next((r for r in reversed(readings()) if not r.get("scene")), None)


def used(rid: str, sid: str) -> None:
    _write("readings.json", [{**r, "scene": sid} if r["id"] == rid else r for r in readings()])


# ---------- the dream memory ----------
def entries() -> list:
    return _read("entries.json")


def last_frame(sid: str) -> str:
    """The last picture of a dream, kept for a dream that goes on from it."""
    if not ID.fullmatch(sid or ""):
        raise ValueError("not a dream")
    return os.path.join(folder(), "last", sid + ".jpg")


def remember(scene: dict, clip: str, last_jpeg: bytes | None = None) -> dict:
    """A finished dream's entry – never a photo, never a path. The last picture is kept beside (0600)."""
    rid = scene.get("reading") or ""
    r = next((x for x in readings() if x["id"] == rid), {}) if rid else {}
    texts = {x["id"]: x for x in impressions()}
    came = [{"id": i, "text": texts[i]["text"][:200] if i in texts else "", "photo": bool(texts.get(i, {}).get("picture"))}
            for i in r.get("impressions", [])]
    one = {"id": scene["id"], "at": now(), "clip": clip, "title": scene.get("title", ""),
           "story": scene.get("story") or r.get("story") or scene.get("title", ""),
           "meaning": scene.get("meaning", ""), "figures": [f["archetype"] for f in scene.get("figures") or []]
           or ([scene["archetype"]] if scene.get("archetype") else []),
           "symbols": list(scene.get("symbols") or []) or list(r.get("motifs") or []),
           "feeling": scene.get("feeling", ""), "look": scene.get("look", ""), "world": scene.get("world", ""),
           "palette": scene.get("palette", ""), "lora": scene.get("lora", ""), "model": scene.get("model", ""),
           "continues": scene.get("continues") or "", "reading": rid, "why": r.get("why", ""), "from": came,
           "influence": (scene.get("influence") or "")[:200], "notes": [], "told": False}
    if last_jpeg:
        path = last_frame(scene["id"])
        os.makedirs(os.path.dirname(path), mode=0o700, exist_ok=True)
        with open(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "wb") as f:
            f.write(last_jpeg)
    _write("entries.json", ([e for e in entries() if e["id"] != one["id"]] + [one])[-KEEP_ENTRIES:])
    return one


def entry(did: str) -> dict | None:
    return next((e for e in entries() if e["id"] == did), None)


def note(did: str, meaning: str, motif: str = "", matters: bool = True) -> dict | None:
    """What the owner said about a dream, in Claude's words after their dialogue: what a motif means and why – no score."""
    meaning = (meaning or "").strip()[:400]
    if not meaning:
        raise ValueError("note")
    all_ = entries()
    e = next((x for x in all_ if x["id"] == did), None)
    if e is None:
        return None
    e["notes"] = (e.get("notes") or []) + [{"at": now(), "motif": (motif or "").strip()[:60], "meaning": meaning,
                                            "matters": bool(matters)}]
    _write("entries.json", all_)
    return e


def weight(e: dict, at: datetime.datetime | None = None) -> float:
    """How present an earlier dream is: fades by half every HALF_LIFE_DAYS since the dream or the owner's last word on
    it; what mattered to the owner stays longer, what they let go fades faster."""
    notes = e.get("notes") or []
    base = 1.0 + sum(MATTERS if n.get("matters") else FADES for n in notes)
    since = max([e.get("at", "")] + [n.get("at", "") for n in notes])
    return max(0.0, base) * 0.5 ** (_days(since, at) / HALF_LIFE_DAYS)


def significant(at: datetime.datetime | None = None) -> list:
    """What counts as meaningful right now: the owner's notes that mattered, on dreams not yet faded, most present first."""
    out = []
    for e in sorted(entries(), key=lambda x: -weight(x, at)):
        if weight(e, at) < FADED:
            continue
        out += [{"dream": e["id"], "title": e["title"], **n} for n in e.get("notes") or [] if n.get("matters")]
    return out


def digest(at: datetime.datetime | None = None) -> list:
    """The earlier dreams the interpreter is told, most present first; faded ones are left out (not deleted)."""
    live = sorted((e for e in entries() if weight(e, at) >= FADED), key=lambda x: -weight(x, at))[:DIGEST]
    out = []
    for e in live:
        notes = "; ".join(f"{n['motif'] + ': ' if n['motif'] else ''}{n['meaning']}"
                          f"{'' if n['matters'] else ' (may fade)'}" for n in e.get("notes") or [])
        out.append(f"- {e['id']} \"{e['title']}\": {e['story']}" + (f" - meaning: {e['meaning']}" if e['meaning'] else "")
                   + (f" - symbols: {', '.join(e['symbols'])}" if e.get("symbols") else "")
                   + (f" - feeling: {e['feeling']}" if e.get("feeling") else "")
                   + (f" - figures: {', '.join(e['figures'])}" if e.get("figures") else "")
                   + f" - look: {e.get('look') or '-'}"
                   + (f" - continues {e['continues']}" if e.get("continues") else "")
                   + (f" - the owner: {notes}" if notes else ""))
    return out


def why(did: str) -> dict | None:
    """Where a dream came from: impressions, archetypes, earlier dreams, the reading's own words."""
    e = entry(did)
    if e is None:
        return None
    return {"id": e["id"], "title": e["title"], "impressions": e.get("from") or [], "figures": e.get("figures") or [],
            "continues": e.get("continues") or "", "influence": e.get("influence") or "", "why": e.get("why") or ""}


def news() -> list:
    """Dreams finished since they were last told to the owner (the pinned thread shows each one)."""
    return [e for e in entries() if not e.get("told")]


def told(ids=None) -> int:
    all_ = entries()
    n = 0
    for e in all_:
        if not e.get("told") and (ids is None or e["id"] in ids):
            e["told"], n = True, n + 1
    _write("entries.json", all_)
    return n


def forget(did: str) -> bool:
    all_ = entries()
    if not any(e["id"] == did for e in all_):
        return False
    _write("entries.json", [e for e in all_ if e["id"] != did])
    try:
        os.remove(last_frame(did))
    except OSError:
        pass
    return True


def clear() -> int:
    """Forgets every dream (the impressions and their readings stay: they are the owner's day, removed one by one)."""
    n = 0
    for e in entries():
        n += forget(e["id"])
    return n
