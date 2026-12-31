"""The stage plan of a music video: a storyboard and a song known ahead become breaks, chapters and cues for
`scripts/slow_stage.cjs`, which films Dream's real stage with the autopilot in slow motion.

Pure: no file, no picture, no model – `stagefilm.py` reads and writes. What belongs to one song (its look, rewritten
motifs, what its photos need) is the video's own `stage.json`, the brief; what holds for every video is a rule here,
each with the reason it was measured for. `build` makes the plan, `check` is the one gate, `sections` cuts the song
into pieces that are filmed one by one.
"""
import re

V = 1
BARS = {"photo": 4, "motif": 6, "least": 3}   # a photo's part, a motif's part alone, the least a motif gets between photos
GROW_S = 8.0        # a motif that stands this long or longer is seen anew at its middle: another view, another move
VIEWS = ("Close-up: ", "Seen from above: ", "Low angle, looking up: ", "Wide panorama: ")
WORDS = 30          # a director's motif has this many words at most
LEAD_S = 3.0        # a picture shows about this long after it was chosen
WISH_S = 4.5        # a wished motif's painted still carries the dream about this long after the wish
AFTER_S = 6.0       # … after a photo the words come earlier: the dream takes the photo over before its part ends
MIX_TOP = "<=0.45"  # the dream's own share of what the AI gets, capped: fed mostly its own output the picture ran into strokes
MIX_BREAK = "<=0.28"  # … and lower in a break, where the autopilot raises it and pulls inwards (a burst of shards)
BREAK_FIRST = 1     # a break at the song's very beginning starts at this bar: the stage needs a beat first
QUIET_END_S = 10.0  # no forms along the contours in the video's last seconds: they lay a glossy ripple over the last motif
FORMS_APART_S = 20.0
MOVES = ("drift", "travel", "turn", "push", "pull")
BODIES = ("henna", "gold", "aurora")     # the forms along the contours, a chapter each in turn (a brief may name others)
# away from the smooth picture: a motif is made by hand in a medium, its name in front and its marks at the end. On dark
# grounds the colours carry (measured: thread and sand media gave webs and beige grounds, lines and arcs stayed abstract)
MEDIA = (("Blacklight velvet painting", "rough fluorescent brush strokes"),
         ("Reverse glass painting", "luminous enamel colours on black"),
         ("Hand-tinted woodcut", "bold carved lines, bright dyes on black"),
         ("Gouache on black paper", "loose chalky strokes, glowing colours"),
         ("Embroidered tapestry", "glowing thread on black velvet, mirrors and beads"),
         ("Fluorescent linocut print", "rough carved lines, neon inks on black"))
# what names a person in a motif (a video may show only the people of its photos): shapes of light, black silhouettes
# and things are fine, and "without faces", "nobody there" say the opposite
PEOPLE = re.compile(r"\b(wom[ae]n|m[ae]n|people|persons?|friends?|dancers?|crowd|tribe|faces?|drummers?|couple|performer|"
                    r"priestess|singer|spinner|artists?|skin|laughing|smiling|girls?|boys?|child(ren)?|guests?)\b", re.I)
NOT_PEOPLE = re.compile(r"without faces|nobody \w+|no one \w+", re.I)
# a photo as the input: how much the AI takes of it and how far its outlines lead, step by step (seconds after its
# part begins, the strength held, the outlines' share)
PHOTO_IN = {"strength": "=0.3", "edges": 0.4}                 # while the picture before still runs into it
PEOPLE_IN = "=0.15"         # … with people in it: at 0.3 the AI painted strangers' faces for half a second while it came
PHOTO_STEPS = ((0.4, "=0.42", 0.7), (2.0, "=0.5", 0.6))       # recognisable first
PLAIN_STEPS = ((2.05, "=0.6", 0.45), (3.5, "=0.72", 0.25))    # no people in it: the AI takes more (at 0.64 it stayed the photo)
PEOPLE_STEPS = ((0.45, "=0.5", None), (2.05, "=0.68", 0.3), (4.0, "=0.76", 0.2))   # its persons laid back over the painted
PEOPLE_GENTLE = (2.05, "=0.34", 0.7)   # people the keeper does not all find (blurred, cut by the frame) stay themselves
MORE_STEPS = ((2.5, None, 0.45), (3.5, "=0.62", 0.3))         # a photo the dream adds to: its outlines lead less
ZOOM = {"upright": "=0.004", "faces": "=0.006", "plain": "=0.008"}   # the camera only moves in, slowly
HAND_OVER = {"people": 0.8, "material": 1.5, "plain": 2.5}    # seconds before a photo's part ends the dream takes it over
STROKE_S = 3.2      # a photo with people is painted over in one stroke (strength 1) until the input's blend is through
KEEP_OUT = ((0.45, 0.66), (0.75, 0.33), (1.05, 0))   # … and its kept persons fade meanwhile (let go at once, a picture
                                                     # painted from the photo was still on its way: strangers' faces)
BRIEF_KEYS = {"look", "media", "only_photo_people", "motifs", "photos", "chapters", "layers", "shadows", "breaks",
              "title", "level", "section_s"}
PHOTO_KEYS = {"sides", "bold_sides", "more", "around", "far", "gentle", "material", "steps"}


def short(text: str, n: int) -> str:
    return " ".join(re.sub(r"[|;()]", " ", text).split()[:max(1, n)]).rstrip(",")


def _num(v, default: float, lo: float | None = None, hi: float | None = None) -> float:
    try:
        v = float(v)
    except (TypeError, ValueError):
        return default
    if v != v:
        return default
    return max(lo, v) if lo is not None and v < lo else min(hi, v) if hi is not None and v > hi else v


def brief_of(raw, story: dict) -> tuple:
    """The brief with every key in place → (brief, notes on what was not understood). Whatever stands in the file:
    what is not understood is left out and told, never raised."""
    raw = raw if isinstance(raw, dict) else {}
    of = lambda key, kind: raw[key] if isinstance(raw.get(key), kind) else kind()
    notes = [f"stage.json: '{k}' is not known" for k in raw if k not in BRIEF_KEYS]
    b = {"look": str(raw.get("look") or ""), "only_photo_people": raw.get("only_photo_people", True) is not False,
         "level": _num(raw.get("level"), 0.85, 0.0, 1.0), "section_s": _num(raw.get("section_s"), 36.0, 8.0),
         "title": raw.get("title") if isinstance(raw.get("title"), dict) else None}
    pair = lambda m: (str(m[0]), str(m[1])) if isinstance(m, (list, tuple)) and len(m) == 2 else None
    pairs = lambda v: [p for p in map(pair, v if isinstance(v, (list, tuple)) else []) if p]
    media = raw.get("media", list(MEDIA))
    b["media"] = {str(t): pairs(v) for t, v in media.items()} if isinstance(media, dict) else {"*": pairs(media)}
    b["motifs"] = {}
    for bar, v in of("motifs", dict).items():
        v = {"words": v} if isinstance(v, str) else v if isinstance(v, dict) else {}
        try:
            b["motifs"][float(bar)] = {"words": str(v.get("words") or ""), "medium": pair(v.get("medium"))}
        except ValueError:
            notes.append(f"stage.json: motifs: '{bar}' is no bar")
    b["photos"] = {}
    for key, v in of("photos", dict).items():
        v = dict(v) if isinstance(v, dict) else {}
        notes += [f"stage.json: photos '{key}': '{k}' is not known" for k in v if k not in PHOTO_KEYS]
        steps = [(_num(x[0], 0.0, 0.0), str(x[1])) for x in v.get("steps") or [] if isinstance(x, (list, tuple)) and len(x) == 2] \
            if isinstance(v.get("steps"), (list, tuple)) else []
        b["photos"][str(key)] = {**{k: x for k, x in v.items() if k in PHOTO_KEYS}, "steps": steps}
    titles = [c["title"] for c in story.get("chapters", [])]
    given = of("chapters", dict)
    b["chapters"] = {}
    for i, t in enumerate(titles):
        c = given[t] if isinstance(given.get(t), dict) else {}
        moves = [str(m) for m in c["moves"]] if isinstance(c.get("moves"), (list, tuple)) and c["moves"] else \
            list(MOVES[i % len(MOVES):] + MOVES[:i % len(MOVES)])
        b["chapters"][t] = {"moves": moves, "colour": str(c.get("colour") or "shift"), "style": str(c.get("style") or ""),
                            "body": str(c["body"] or "") if "body" in c else BODIES[i % len(BODIES)]}
    notes += [f"stage.json: chapters: '{t}' is no chapter of the storyboard" for t in given if t not in titles]
    rows = lambda key: [x for x in of(key, list) if isinstance(x, dict)]
    b["layers"] = {(str(x.get("chapter")), int(_num(x.get("motif"), 0))): str(x.get("layer") or "") for x in rows("layers")}
    b["shadows"] = [(_num(x.get("at"), 0.0), str(x.get("look") or ""), _num(x.get("secs"), 4.0, 1.5)) for x in rows("shadows") if x.get("look")]
    b["breaks"] = [(_num(x.get("from"), 0.0), _num(x.get("to"), 0.0)) for x in rows("breaks")]
    b["breaks"] = [x for x in b["breaks"] if x[1] > x[0]] or None
    return b, notes


def photo_brief(brief: dict, name: str) -> dict:
    """What the brief says of one photo: its entries are named by a part of the file's name."""
    out = {}
    for key, v in brief["photos"].items():
        if key in name:
            out.update(v)
    return out


def breaks_of(an: dict, brief: dict) -> list:
    """The song's breaks in bars: [{from, to, big}] – a drop ends each."""
    if brief.get("breaks"):
        return [{"from": a, "to": b, "big": b - a >= 6} for a, b in brief["breaks"]]
    return [{"from": max(d["bar"] - d["after"], BREAK_FIRST), "to": d["bar"], "big": bool(d.get("big"))}
            for d in an.get("drops", []) if d.get("after", 0) > 0]


def lay_out(an: dict, story: dict, drop_bars: set) -> list:
    """The parts of the video: in every chapter motifs and photos take turns on the bar grid."""
    chs, shots, parts = story["chapters"], story["shots"], []
    for i, c in enumerate(chs):
        a = float(c["bar"]); b = float(chs[i + 1]["bar"]) if i + 1 < len(chs) else float(an["bars"])
        mine = [s for s in shots if a <= s["bar"] < b]
        ph = [s for s in mine if s["kind"] == "photo"]
        pr = [s for s in mine if s.get("prompt") and not s["prompt"].lower().startswith("the same picture")]   # (an echo is no motif)
        if not pr:
            continue                                              # (the gate tells it)
        free = (b - a) - BARS["photo"] * len(ph)
        n = int(free // BARS["motif"])
        while n < len(ph) and free / (n + 1) >= BARS["least"]:    # a motif between two photos rather than photo after photo
            n += 1
        n = max(1, min(n, len(pr)))
        chosen = [pr[round(j * (len(pr) - 1) / max(1, n - 1))] for j in range(n)] if n > 1 else pr[:1]
        queue = sorted(ph + chosen, key=lambda s: s["bar"])
        if a in drop_bars or i == 0:                              # a drop brings a motif, never a photo; so does the beginning
            queue.remove(chosen[0]); queue.insert(0, chosen[0])
        order = []
        while queue:
            s = queue.pop(0)
            later = next((q for q in queue if q["kind"] != "photo"), None)
            if s["kind"] == "photo" and order and order[-1]["kind"] == "photo" and later:
                queue.remove(later); queue.insert(0, s); s = later
            order.append(s)
        left, motifs, at, k = free, sum(s["kind"] != "photo" for s in order), a, 0
        for s in order:
            if s["kind"] == "photo":
                bars = BARS["photo"]
            else:
                bars = round(left / motifs); left -= bars; motifs -= 1
            parts.append({"chapter": c["title"], "k": k if s["kind"] != "photo" else None, "bar": at, "bars": bars, "shot": s,
                          "why": c.get("why", "")})
            k += s["kind"] != "photo"; at += bars
    return parts


def build(an: dict, story: dict, raw_brief=None, facts: dict | None = None, told: dict | None = None) -> dict:
    """The plan. `facts`: per photo {faces: bool, upright: bool}; `told`: per photo what it shows, in neutral words.
    → {plan: {breaks, chapters, cues}, parts, sides, notes, brief}

    The rules count on the bar grid, from 0: a song whose first beat comes later is planned there and then moved as a
    whole. (Counted from the song's own beginning, a rule that holds exactly at its limit – forms that end the moment
    a photo may let them go – fell to one side or the other with the rounding of that beginning.)"""
    first = float(an.get("origin") or 0.0)
    grid = {**an, "origin": 0.0, **({"duration": float(an["duration"]) - first} if an.get("duration") else {})}
    made = _build(grid, story, raw_brief, facts, told, first)
    if first:
        move = lambda x: round(x + first, 3)
        for b in made["breaks"]:                                  # (the plan's breaks are these very dicts)
            b["from"], b["to"] = move(b["from"]), move(b["to"])
        for c in made["plan"]["chapters"]:                        # (what stands at the very beginning stays there)
            c["at"], c["shows"] = move(c["at"]) if c["at"] else 0, move(c["shows"])
        for c in made["plan"]["cues"]:
            c["at"] = move(c["at"]) if c["at"] else 0
        for p in made["parts"]:
            p["at"] = move(p["at"])
        made["end"] = move(made["end"])
    return made


def _build(an: dict, story: dict, raw_brief, facts, told, begins: float = 0.0) -> dict:
    """The plan on the bar grid; `begins`: where the song's first beat is (a second the brief names lies that much
    earlier on the grid)."""
    facts, told = facts or {}, told or {}
    story = {**story, "shots": [dict(s) for s in story["shots"]]}
    brief, notes = brief_of(raw_brief, story)
    BEAT = float(an["beat"]); BAR = 4 * BEAT
    T = lambda bar: round(an.get("origin", 0.0) + bar * BAR, 3)
    END = float(an.get("duration") or T(an["bars"]))
    for bar, m in brief["motifs"].items():                        # motifs written anew, by their bar
        hit = [s for s in story["shots"] if s["bar"] == bar and s.get("prompt") and s["kind"] != "photo"]
        if len(hit) != 1:
            notes.append(f"stage.json: motifs: no motif at bar {bar:g}")
        elif m["words"]:
            hit[0]["prompt"] = m["words"]
    for c in story["chapters"]:
        nxt = min((float(d["bar"]) for d in story["chapters"] if d["bar"] > c["bar"]), default=float(an["bars"]))
        if not any(c["bar"] <= s["bar"] < nxt and s.get("prompt") for s in story["shots"]):
            notes.append(f"chapter '{c['title']}' has no motif")
    bb = breaks_of(an, brief)
    breaks = [{"from": T(b["from"]), "to": T(b["to"])} for b in bb]
    drop_bars = {b["to"] for b in bb}; big_bars = {b["to"] for b in bb if b["big"]}
    drops = {T(b) for b in drop_bars}
    mix_top = lambda t0: MIX_BREAK if any(b["from"] <= t0 < b["to"] for b in breaks) else MIX_TOP
    LOOK = brief["look"]

    def motif_of(p, pre="", t="", bar=None, k=0):                 # the view, the medium, the scene, its marks
        own = brief["motifs"].get(bar, {}).get("medium") if bar is not None else None
        turn = (brief["media"].get(t) or brief["media"].get("*") or []) if t else []
        front, tail = own or (turn[k % len(turn)] if turn else ("", LOOK))
        pre += front + ", " if front else ""
        words = short(p, WORDS - len(pre.split()) - len(tail.split()))
        return pre + words + (", " + tail if tail else "")

    parts = lay_out(an, story, drop_bars)
    if not parts:
        return {"plan": {"breaks": [], "chapters": [], "cues": []}, "parts": [], "sides": [], "notes": notes, "problems": [],
                "brief": brief, "breaks": breaks, "end": END}
    for p in parts:
        p["at"], p["s"] = T(p["bar"]), round(p["bars"] * BAR, 3)
    cues, out, sides, stuffed, grown, motifs_so_far = [], [], [], [], 0, 0
    for j, p in enumerate(parts):
        s, t, S, D, ch = p["shot"], p["chapter"], p["at"], p["s"], brief["chapters"][p["chapter"]]
        if s["kind"] != "photo":
            first = p["bar"] in drop_bars or p["bar"] == 0 or j == len(parts) - 1   # a drop's picture is the plain motif; so are the beginning and the end
            more = {"light": "" if first or motifs_so_far % 3 else "scan", "style": "", "body": ""}   # (light through the depth for every third motif)
            motifs_so_far += not first
            after = j > 0 and parts[j - 1]["shot"]["kind"] == "photo"
            # wished ahead, so its painted still carries the dream when its part begins (a big drop brings its chapter itself)
            out.append({"at": S if p["bar"] in big_bars else max(0, round(S - (AFTER_S if after else WISH_S), 3)), "shows": S,
                        "title": t if p["k"] == 0 else f"{t} {p['k'] + 1}", "why": (s.get("note") or p["why"])[:140],
                        "motif": motif_of(s["prompt"], "", t, s["bar"], p["k"]), "inspire": [],
                        "move": ch["moves"][p["k"] % len(ch["moves"])], "colour": ch["colour"], "arc": "wave", "secs": 60,
                        "layer": "", **more})
            spare = brief["layers"].get((t, p["k"]), "")
            # … seen anew at its middle (not just before a drop: its picture is being prepared; not after one: it stands)
            if D >= GROW_S and p["bar"] > 0 and p["bar"] + p["bars"] not in drop_bars and p["bar"] not in drop_bars:
                half = round(BAR * round(p["bars"] / 2), 3)
                out.append({**out[-1], "at": round(S + half - WISH_S, 3), "shows": round(S + half, 3), "title": out[-1]["title"] + " · again",
                            "motif": motif_of(s["prompt"], VIEWS[grown % len(VIEWS)], t, s["bar"], p["k"]),
                            "move": ch["moves"][(p["k"] + 1) % len(ch["moves"])], "layer": spare, **({"body": ""} if spare else {})})
                grown += 1
            elif spare:
                out[-1].update(layer=spare, body="")
            continue
        name = s["photo"]; nxt = parts[j + 1] if j + 1 < len(parts) else None
        mine, fact = photo_brief(brief, name), facts.get(name) or {}
        what = told.get(name) or ""
        faces, upright = bool(fact.get("faces")), bool(fact.get("upright"))
        if upright:                                               # its sides are painted: its surroundings, never a figure
            beside = mine.get("sides") or "the same place continued beside it, plants, lights and sky, nobody there"
            sides.append({"file": name, "words": motif_of(beside), **({"strength": 0.93} if mine.get("bold_sides") else {})})
        A, E = max(0, round(S - LEAD_S, 3)), round(S + D, 3)
        p["faces"] = faces
        held = ZOOM["upright" if upright else "faces" if faces else "plain"]
        people = faces or bool(mine.get("far"))                   # persons in it: kept from the photo itself
        gentle, more, around = bool(mine.get("gentle")), mine.get("more"), mine.get("around")
        stuff = mine.get("material")
        keep = people and not stuff                               # … laid back over the painted from the moment it is set
        kept = lambda at, a: {"at": round(at, 3), "write": {"faces.json": {"amt": a, "people": a} if a else {"amt": 0}}}
        pin = lambda at, how, edges: {"at": round(S + at, 3), **({"pin": {"strength": how}} if how else {}),
                                      **({"set": {"edges_scale": edges}} if edges is not None else {})}
        cues += [{"at": A, "picture": "photos/" + name, "set": {"edges": "1", "edges_scale": PHOTO_IN["edges"]},
                  "pin": {"strength": PEOPLE_IN if keep else PHOTO_IN["strength"], "zoom": held, "rot": "=0", "drift": 0, "body_amt": 0, "mix": 0.2}},
                 # persons are kept from the moment the photo is set: they come see-through with the photo, and nobody is
                 # painted anew meanwhile. Without persons the keeper comes once the photo alone is the input
                 *([kept(A + 0.05, 1.0)] if keep else
                   [{"at": max(0, round(S - 0.8, 3)), "write": {"faces.json": {"amt": 0}}},
                    {"at": round(S - 0.3, 3), "write": {"faces.json": {"amt": 0.5}}},
                    {"at": round(S + 0.2, 3), "write": {"faces.json": {"amt": 1.0}}}])]
        cues += [pin(*x) for x in PHOTO_STEPS] + ([] if people or more or gentle else [pin(*x) for x in PLAIN_STEPS])
        if people:
            cues += [pin(*x) for x in ((PEOPLE_STEPS[0], PEOPLE_GENTLE) if gentle else PEOPLE_STEPS)]
        if more:
            cues += [pin(*x) for x in MORE_STEPS]
        cues += [{"at": round(S + at, 3), "picture": "photos/" + f} for at, f in mine.get("steps") or []]
        if stuff:
            # the dream as material: the photo stands as it is, what the AI paints of these words grows over its figure from
            # the contours and goes back before the dream takes over
            cues = [c for c in cues if not (c["at"] > S and "strength" in (c.get("pin") or {}))]
            cues = [c for c in cues if not (S - 1 <= c["at"] <= S + 0.3 and "write" in c and c["write"]["faces.json"]["amt"])]
            off = min(E - 4.5, (nxt["at"] - LEAD_S - 2) if nxt and nxt["shot"]["kind"] == "photo" else E)
            cues += [{"at": round(S - 0.5, 3), "set": {"body_look": "dream"}, "pin": {"body_amt": 0.85, "body_grow": 0.3}},
                     {"at": round(S + 0.25, 3), "pin": {"body_grow": 0.65}}, {"at": round(S + 1, 3), "pin": {"body_grow": 1}},
                     {"at": round(off, 3), "pin": {"body_amt": 0}}, {"at": E, "pin": {"body_grow": None}}]
            stuffed.append((A, E + 1))
            faces = False
        if not (nxt and nxt["shot"]["kind"] == "photo"):
            # the next motif's words come while the photo still holds the picture (the dream alone, fed its own output,
            # flattens a scene within seconds); then the dream takes over and the stage lays that motif's still under it.
            # A photo with people stays the input almost to its end and is painted over in one strong stroke: taken
            # over softly, its people dissolved into strangers' faces
            H = round(E - HAND_OVER["people" if people else "material" if stuff else "plain"], 3)
            if people:
                cues += [{"at": round(H + 0.05, 3), "pin": {"strength": "=1"}}, {"at": round(H + STROKE_S, 3), "pin": {"strength": "<=0.35"}}]
            cues += [{"at": H, "input": "dream", "set": {"edges": "0"},
                      "pin": {"zoom": None, "rot": None, "drift": None, "body_amt": None, "mix": mix_top(H), "strength": "<=0.35"}},
                     *([] if stuff else [kept(H + at, a) for at, a in KEEP_OUT] if people else [kept(H + 6, 0)]),
                     {"at": round(H + 3.5, 3), "pin": {"strength": None}}]
            if mix_top(H) == MIX_BREAK:
                # in a break, until the motif's still carries the dream, the camera all but stands (dashes shot out of the
                # picture's middle and grew into a burst of shards)
                cues += [{"at": H, "pin": {"zoom": "=0.002", "rot": "=0", "drift": 0}},
                         {"at": round(H + 5, 3), "pin": {"zoom": None, "rot": None, "drift": None}}]
        nth = len([c for c in out if c.get("photo")])
        words = stuff or more or around or what
        out.append({"at": A, "shows": S, "title": f"{t} · picture {nth + 1}", "why": (s.get("note") or "")[:140],
                    "motif": motif_of(words) if words else LOOK, "inspire": [], "move": "still", "colour": ch["colour"],
                    "arc": "wave", "secs": 60, "layer": "", "light": "", "style": ch["style"] if nth % 2 else "", "body": "",
                    "photo": name, "faces": faces, "upright": upright})
    out.sort(key=lambda c: c["at"])

    # ----- the calls and the drums: a glow, a small turn of the camera, light through the depth, forms for three seconds -----
    glow = lambda at, a=0.15: {"at": round(at, 2), "cmd": {"flash": a}}

    def light(t0, t1, top=0.4):
        up = [{"at": round(t0 + 0.5 * j, 2), "pin": {"depth_light": round(top * (j + 1) / 3, 2)}} for j in range(3)]
        down = [{"at": round(t1 - 0.5 * (2 - j), 2), "pin": {"depth_light": round(top * (2 - j) / 3, 2)}} for j in range(2)]
        return up + down + [{"at": round(t1 + 0.5, 2), "pin": {"depth_light": "<=0.3"}}]

    def forms(t0, look, on_photo=False):
        # (the stage brings them out of the contours in three seconds by itself and takes them back as slowly)
        return [{"at": round(t0 - 1.5, 2), "set": {"body_look": look}, "pin": {"body_grow": 0.85, "body_amt": 0.5}},
                {"at": round(t0 + 0.5, 2), "pin": {"body_amt": 0.6}}, {"at": round(t0 + 2.5, 2), "pin": {"body_amt": 0}},
                {"at": round(t0 + 5, 2), "pin": {"body_grow": 1}},
                {"at": round(t0 + 5.3, 2), "pin": {"body_grow": None} if on_photo else {"body_amt": None, "body_grow": None}}]
    photo_at = [(p["at"] - LEAD_S, p["at"] + p["s"] + 1, p.get("faces")) for p in parts if p["shot"]["kind"] == "photo"]
    over = lambda t0: [f for a, e, f in photo_at if a <= t0 + 5.3 and t0 - 1.5 <= e]
    chapter_at = lambda t0: ([p["chapter"] for p in parts if p["at"] <= t0] or [parts[0]["chapter"]])[-1]
    body_at = lambda t0: brief["chapters"][chapter_at(t0)]["body"]

    def free(t0):
        """Whether the forms may come at t0: never on a photo with faces, on a photo only while it stands alone."""
        if not body_at(t0) or any(over(t0)) or t0 + 5.3 > END - QUIET_END_S:
            return False
        if any(a <= t0 + 5.3 and t0 - 1.5 <= e for a, e in stuffed):
            return False
        if any(0 <= t0 - b["to"] < 6 for b in breaks):            # (a drop's motif comes plain)
            return False
        return all(a + LEAD_S + 1 <= t0 - 1.5 and t0 + 2.5 <= e - 2.5 for a, e, f in photo_at if a <= t0 + 5.3 and t0 - 1.5 <= e)
    problems = []
    cues.append({"at": 0, "set": {"depth_move": "scan"}, "pin": {"mix": mix_top(0)}})
    for b in breaks:
        if not any(a <= b["from"] <= e for a, e, f in photo_at):
            cues.append({"at": b["from"], "pin": {"mix": MIX_BREAK}})
        cues.append({"at": b["to"], "pin": {"mix": MIX_TOP}})
    formed = []

    def accent(t0, kind):
        nonlocal cues
        if kind == "forms" and not (free(t0) and all(abs(t0 - f) >= FORMS_APART_S for f in formed)):
            kind = "glow"
        if kind == "forms":
            formed.append(t0)
            cues += forms(t0, body_at(t0), bool(over(t0) or [1 for a, e, f in photo_at if a <= t0 <= e]))
        elif kind == "light":
            cues += light(t0, t0 + 3, 0.45)
        elif kind == "turn" and not any(a <= t0 <= e for a, e, f in photo_at):
            cues.append({"at": round(t0, 2), "cmd": {"jolt": 0.4}})
        else:
            cues.append(glow(t0, 0.4))                            # (a photo does not turn: there the call glows)
    calls_free = 0
    beat_s = lambda beat: an.get("origin", 0.0) + beat * BEAT
    for k, m in enumerate(an.get("marks", [])):
        t0 = beat_s(m["beat"])
        if "to" in m:
            cues += [glow(t0)] + light(t0, beat_s(m["to"]))
            continue
        if free(t0):
            calls_free += 1
        accent(t0, "forms" if free(t0) and calls_free % 2 else ("light", "turn", "glow")[k % 3])
    # besides the calls: once in a chapter that has had none, at the middle of its longest motif that no photo touches
    opening = lambda b: b["from"] <= T(BREAK_FIRST)
    for t in dict.fromkeys(p["chapter"] for p in parts):
        if not brief["chapters"][t]["body"] or any(chapter_at(f) == t for f in formed):
            continue
        held = lambda t0: any(b["from"] <= t0 < b["to"] for b in breaks if not opening(b))   # (the breaks stay sparse)
        spots = [p["at"] + BAR * n for p in sorted((p for p in parts if p["chapter"] == t), key=lambda p: -p["s"])
                 for n in range(1, int(p["s"] // BAR))]
        spots = [t0 for t0 in spots if free(t0) and not held(t0) and all(abs(t0 - f) >= FORMS_APART_S for f in formed)]
        if spots:
            accent(spots[0], "forms")
    cues += [glow(b["to"], 0.5) for b in breaks]                  # (a drop cuts its picture in; no light came with it)
    hits = [(beat_s(b), lv) for b, lv in an.get("hits", [])]
    for b in bb:                                                  # the drums where the beat is held: every second bar glows
        for bar in range(int(b["from"]), int(b["to"]), 2):
            mine = [h for h in hits if T(bar) <= h[0] < T(bar + 1) and h[1] >= 0.9]
            if mine:
                cues.append(glow(max(mine, key=lambda h: h[1])[0], 0.05))
    for said, look, secs in brief["shadows"]:                     # the depth light through a stencil, a few seconds
        t0 = round(said - begins, 3)
        if any(t0 - 1 <= c["at"] <= t0 + secs + 1 and "depth_light" in (c.get("pin") or {}) for c in cues):
            problems.append(f"shadows at {said:g} s: the light is led already there")
        if any(a <= t0 + secs and t0 <= e for a, e, f in photo_at):
            problems.append(f"shadows at {said:g} s: a photo stands there")
        t1 = t0 + secs
        cues += [{"at": t0, "set": {"depth_gobo_look": look}, "pin": {"depth_gobo": 0.3, "depth_light": 0.3}},
                 {"at": t0 + 0.5, "pin": {"depth_gobo": 0.6, "depth_light": 0.4}}, {"at": t1 - 1, "pin": {"depth_gobo": 0.3}},
                 {"at": t1 - 0.5, "pin": {"depth_light": 0.3}}, {"at": t1, "pin": {"depth_gobo": 0, "depth_light": "<=0.3"}},
                 {"at": t1 + 0.3, "pin": {"depth_gobo": None}}]
    plan = {"breaks": [b for b, x in zip(breaks, bb) if x["big"]], "chapters": out, "cues": sorted(cues, key=lambda c: c["at"])}
    return {"plan": plan, "parts": parts, "sides": sides, "notes": notes, "problems": problems, "brief": brief,
            "breaks": breaks, "end": END}


def check(made: dict) -> list:
    """The gate: what is wrong with a plan, each with its place. An empty list: the plan may be filmed."""
    plan, parts, brief = made["plan"], made["parts"], made["brief"]
    bad = list(made.get("problems", [])) + [n for n in made["notes"] if n.startswith("stage.json") or "has no motif" in n]
    if not parts:
        return bad + ["the storyboard has no part to show"]
    ch = plan["chapters"]
    bad += [f"two chapters are wished at {a['at']:g} s" for a, b in zip(ch, ch[1:]) if a["at"] >= b["at"]]
    for c in ch:
        if not c["motif"].strip():
            bad.append(f"the part at {c['shows']:g} s has no motif")
        elif not c.get("photo") and brief["only_photo_people"]:
            named = [m if isinstance(m, str) else m[0] for m in PEOPLE.findall(NOT_PEOPLE.sub("", c["motif"]))]
            if named:
                bad.append(f"a person in the motif at {c['shows']:g} s ({', '.join(named)}): {c['motif']}")
    pictures = [c["at"] for c in plan["cues"] if "picture" in c]
    for c in plan["cues"]:
        if c.get("input") == "dream" and any(c["at"] - 1 < p < c["at"] + STROKE_S for p in pictures):
            bad.append(f"the dream takes a photo over at {c['at']:g} s while another picture comes")
    for key in brief["photos"]:
        if not any(key in p["shot"].get("photo", "") for p in parts if p["shot"]["kind"] == "photo"):
            bad.append(f"stage.json: photos: '{key}' names no photo that is shown")
    return bad


def guarded(parts: list) -> list:
    """Where a photo is in the picture, coming or going: [(from, to)] – no seam of two takes may lie there (each take
    frames the photo a little differently: blended, its persons were doubled)."""
    return [(p["at"] - LEAD_S - 1, p["at"] + p["s"] + 4) for p in parts if p["shot"]["kind"] == "photo"]


def seams(made: dict) -> list:
    """Where one take may end and the next begin: a motif begins there (or is seen anew) and no photo is in the picture."""
    photo = guarded(made["parts"])
    return sorted({c["shows"] for c in made["plan"]["chapters"]
                   if not c.get("photo") and c["shows"] > 0 and not any(a < c["shows"] < b for a, b in photo)})


def sections(made: dict, target: float | None = None) -> list:
    """The song in pieces filmed one by one: [(from, to)] in seconds, each about `target` long. A piece ends where a
    motif begins, outside a break where it can – never in a photo."""
    end, target = made["end"], target or made["brief"]["section_s"]
    spots, breaks = seams(made), made["breaks"]
    calm = [t for t in spots if not any(b["from"] - 2 <= t <= b["to"] for b in breaks)]
    out, last = [], 0.0
    while end - last > target * 1.5:
        near = lambda pool: min((t for t in pool if target * 0.55 <= t - last <= target * 1.6 and end - t >= target * 0.4),
                                key=lambda t: abs(t - last - target), default=None)
        t = near(calm) or near(spots)
        if t is None:                                             # no such place: the next one, however far
            t = next((t for t in spots if t - last >= target * 0.55 and end - t >= 4), None)
        if t is None:
            break
        out.append((last, t)); last = t
    out.append((last, end))
    return out


def check_sections(made: dict, pieces: list) -> list:
    """What is wrong with pieces chosen by hand."""
    photo = guarded(made["parts"])
    return [f"the piece ending at {b:g} s ends while a photo is in the picture" for a, b in pieces[:-1]
            if any(x < b < y for x, y in photo)]


def name_of(k: int, a: float, b: float) -> str:
    return f"s{k:02d}_{round(a):03d}_{round(b):03d}"


def probes(made: dict, secs: float = 30.0) -> list:
    """Two places that tell whether the look carries, before the whole song is filmed: a photo with persons (else any
    photo) and the biggest drop → [(from, to, why)]."""
    parts, end, out = made["parts"], made["end"], []
    photos = [p for p in parts if p["shot"]["kind"] == "photo"]
    pick = next((p for p in photos if p.get("faces")), photos[0] if photos else None)
    span = lambda mid: (max(0.0, round(min(mid - secs / 2, end - secs), 1)), round(min(end, max(mid + secs / 2, secs)), 1))
    if pick:
        out.append((*span(pick["at"] + pick["s"] / 2 + 2), "photo"))
    big = [b for b in made["plan"]["breaks"]] or made["breaks"]
    if big:
        drop = max(big, key=lambda b: b["to"] - b["from"])["to"]
        out.append((*span(drop + 4), "drop"))
    if not out:
        out.append((*span(end / 2), "middle"))
    return out


def table(made: dict) -> str:
    """The plan as lines to read."""
    ts = lambda s: f"{int(s // 60)}:{s % 60:04.1f}"
    lines = []
    for c in made["plan"]["chapters"]:
        if c.get("photo"):
            what = f"PHOTO {c['photo']}{' (faces)' if c['faces'] else ''}{' (upright)' if c.get('upright') else ''}"
        else:
            what = c["move"] + " " + (" ".join(f"{k}={c[k]}" for k in ("layer", "light", "style", "body") if c[k]) or "-")
        lines.append(f"{ts(c['shows'])} | {c['title']} | {what} | {c['motif'][:60]}")
    return "\n".join(lines)
