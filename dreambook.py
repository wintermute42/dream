"""The dream book: a private page of every dream the subconscious made, one page per dream.

#340: it reads the library (save folder `Library/`), the subconscious's queue and status (state folder) and the
dream diary (config folder) on every request, so a new dream is there as soon as it is in the library. It keeps only
small posters, frames and colours of clips (`dreambook/` in the state folder). Whatever it changes – the queue, the
archetypes, an impression, the owner's word on a dream – it changes through the subconscious's own command or
functions, never by writing their files itself. It listens on the loopback only, serves no file it did not list
itself, and takes a change only from its own page on this Mac. The owner's dreams are read at run time and never
kept here: no dream, impression, archetype or diary text belongs in this file, its tests or its docs.

The subconscious's service starts it (`subconscious.py serve`, the setting `book`); by hand:

  uv run python dreambook.py [--port 8795]
"""
from __future__ import annotations

import argparse
import ast
import contextlib
import datetime as dt
import hashlib
import html
import json
import os
import re
import subprocess
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import i18n
import paths

HERE = os.path.dirname(os.path.abspath(__file__))
STAMP = re.compile(r"(\d{8})-(\d{6})")
WAYS = {"motion": (lambda: i18n.t("Motion"), "w-motion"), "camera": (lambda: i18n.t("Camera move"), "w-camera"),
        "journey": (lambda: i18n.t("Journey"), "w-journey")}


def way_name(way: str) -> str:
    w = WAYS.get(way)
    return w[0]() if w else way


def way_cls(way: str) -> str:
    return WAYS.get(way, ("", "w-motion"))[1]
WHERE = {"runpod": "☁", "mac": "⌂"}


# ---------- data ----------

def _load(path: str, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def library_dir() -> str:
    return os.path.join(paths.save_dir(), "Library")


def sub_state() -> str:
    return os.path.join(paths.state_dir(), "subconscious")


def sub_config() -> str:
    return os.path.join(paths.config_dir(), "subconscious")


def poster_dir() -> str:
    return os.path.join(paths.state_dir(), "dreambook", "posters")


_palettes: dict | None = None


def palettes() -> dict:
    """interpreter.PALETTES read from the source, without importing the image stack."""
    global _palettes
    if _palettes is None:
        _palettes = {}
        try:
            tree = ast.parse(open(os.path.join(HERE, "interpreter.py"), encoding="utf-8").read())
            for node in tree.body:
                if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "PALETTES" for t in node.targets):
                    _palettes = ast.literal_eval(node.value)
        except (OSError, SyntaxError, ValueError):
            pass
    return _palettes


def when_of(stem: str, *dates) -> dt.datetime | None:
    for d in dates:
        if d:
            try:
                return dt.datetime.fromisoformat(str(d))
            except ValueError:
                pass
    m = STAMP.search(stem)
    return dt.datetime.strptime("".join(m.groups()), "%Y%m%d%H%M%S") if m else None


def title_of(stem: str) -> str:
    rest = STAMP.sub("", stem).strip("-")
    rest = re.sub(r"-[0-9a-f]{4}$", "", rest)
    return rest.replace("-", " ").strip().capitalize() or i18n.t("Untitled")


def figures_of(*sources) -> list[str]:
    out: list[str] = []
    for src in sources:
        for f in src or []:
            name = f.get("archetype") if isinstance(f, dict) else f
            if name and name not in out:
                out.append(name)
    return out


def gather() -> dict:
    """Everything the pages show, read anew."""
    lib = library_dir()
    try:
        files = os.listdir(lib)
    except OSError:
        files = []
    stems = {}
    for f in files:
        stem, ext = os.path.splitext(f)
        if ext.lower() in (".mp4", ".jpg", ".json") and not f.startswith("."):
            stems.setdefault(stem, set()).add(ext.lower())
    queue = _load(os.path.join(sub_state(), "queue.json"), [])
    by_clip = {q["clip"]: q for q in queue if isinstance(q, dict) and q.get("clip")}
    diary = os.path.join(sub_config(), "diary")
    entries = {e.get("clip"): e for e in _load(os.path.join(diary, "entries.json"), []) if e.get("clip")}
    readings = {r.get("id"): r for r in _load(os.path.join(diary, "readings.json"), [])}
    by_scene = {r.get("scene"): r for r in readings.values() if r.get("scene")}
    impressions = {i.get("id"): i for i in _load(os.path.join(diary, "impressions.json"), [])}
    archetypes = _load(os.path.join(sub_config(), "archetypes.json"), {})
    names = {k: (v.get("name") or k) for k, v in archetypes.items()} if isinstance(archetypes, dict) else {}

    dreams = []
    for stem, exts in stems.items():
        if ".mp4" not in exts:
            continue
        meta = _load(os.path.join(lib, stem + ".json"), {}) if ".json" in exts else {}
        q = by_clip.get(stem, {})
        e = entries.get(stem, {})
        r = readings.get(e.get("reading") or q.get("reading") or "") or by_scene.get(q.get("id") or e.get("id")) or {}
        imp_ids = list(r.get("impressions") or []) + [i for i in q.get("impressions") or [] if i not in (r.get("impressions") or [])]
        d = {
            "id": stem,
            "planned": bool(meta or q),
            "title": q.get("title") or meta.get("prompt") or e.get("title") or title_of(stem),
            "when": when_of(stem, meta.get("date"), q.get("made")),
            "secs": meta.get("secs"),
            "poster": ".jpg" in exts,
            "look": q.get("look") or meta.get("look") or "",
            "palette": q.get("palette") or "",
            "lora": q.get("lora") or "",
            "lora_strength": q.get("lora_strength"),
            "model": q.get("model") or meta.get("model") or "",
            "where": q.get("where") or "",
            "world": q.get("world") or meta.get("world") or "",
            "element": q.get("element") or meta.get("element") or "",
            "seed": q.get("seed") or meta.get("seed"),
            "meaning": q.get("meaning") or meta.get("meaning") or e.get("meaning") or "",
            "story": e.get("story") if e.get("story") and e.get("story") != e.get("title") else (q.get("story") or ""),
            "feeling": q.get("feeling") or e.get("feeling") or "",
            "symbols": q.get("symbols") or e.get("symbols") or [],
            "figkeys": figures_of(q.get("figures"), meta.get("figures"), e.get("figures"), [q.get("archetype")]),
            "figures": [names.get(f, f) for f in figures_of(q.get("figures"), meta.get("figures"), e.get("figures"),
                                                            [q.get("archetype")])],
            "start": q.get("start") or (meta.get("acts") or {}).get("start", "") if isinstance(meta.get("acts"), dict) else q.get("start", ""),
            "acts": acts_of(q, meta),
            "influence": q.get("influence") or "",
            "from": [f.get("text", "") for f in e.get("from") or [] if isinstance(f, dict)],
            "reading": r,
            "impressions": [impressions[i] for i in imp_ids if i in impressions],
            "notes": [n for n in e.get("notes") or [] if isinstance(n, dict)],
            "entry": e.get("id") or "",
            "continues": e.get("continues") or "",
            "why": e.get("why") or "",
            "fps": meta.get("fps"),
            "size": f'{meta["w"]}×{meta["h"]}' if meta.get("w") else "",
            "licence": meta.get("licence") or "",
            "plan": {k: v for k, v in q.items() if not k.startswith("x_")} or meta,
            "meta": meta,
        }
        dreams.append(d)
    dreams.sort(key=lambda d: d["when"] or dt.datetime.min, reverse=True)
    waiting = [q for q in queue if isinstance(q, dict) and q.get("state") not in ("done",)]
    status = _load(os.path.join(sub_state(), "status.json"), {})
    return {"dreams": dreams, "waiting": waiting, "status": status}


def acts_of(q: dict, meta: dict) -> list[dict]:
    if isinstance(q.get("acts"), list) and q["acts"]:
        return [{"prompt": a.get("prompt", ""), "len": a.get("frames") or 1, "way": a.get("way") or "motion",
                 "look": a.get("look", ""), "into": a.get("into", ""), "move": a.get("move", "")} for a in q["acts"]]
    acts = meta.get("acts") if isinstance(meta.get("acts"), dict) else {}
    ways = meta.get("ways") or []
    out = []
    for i, k in enumerate(k for k in acts if k != "start"):
        out.append({"prompt": acts[k], "len": 1, "way": ways[i] if i < len(ways) else "motion", "look": "", "into": "",
                    "move": ""})
    if not out:
        out = [{"prompt": p, "len": 1, "way": "motion", "look": "", "into": "", "move": ""}
               for p in (q.get("action"), q.get("climax")) if p]
    return out


def version() -> str:
    """Changes when a dream comes, goes or the subconscious moves on."""
    h = hashlib.sha1()
    for p in (library_dir(), os.path.join(sub_state(), "queue.json"), os.path.join(sub_config(), "diary", "entries.json")):
        try:
            h.update(str(os.stat(p).st_mtime_ns).encode())
        except OSError:
            h.update(b"-")
    return h.hexdigest()[:12]


_poster_lock = threading.Lock()


def poster_for(stem: str) -> str | None:
    """The library's picture of a clip, else a small one taken from the clip once (lowest priority)."""
    jpg = os.path.join(library_dir(), stem + ".jpg")
    if os.path.exists(jpg):
        return jpg
    mp4 = os.path.join(library_dir(), stem + ".mp4")
    if not os.path.exists(mp4):
        return None
    out = os.path.join(poster_dir(), stem + ".jpg")
    with _poster_lock:
        if not os.path.exists(out) or os.path.getmtime(out) < os.path.getmtime(mp4):
            os.makedirs(poster_dir(), exist_ok=True)
            subprocess.run(["nice", "-n", "19", "ffmpeg", "-loglevel", "error", "-y", "-ss", "1", "-i", mp4,
                            "-frames:v", "1", "-vf", "scale=640:-2", out], timeout=60, check=False)
    return out if os.path.exists(out) else None


FRACTIONS = (0.15, 0.5, 0.85)


_durations: dict = {}


def _duration(mp4: str) -> float:
    key = (mp4, os.path.getmtime(mp4))
    if key not in _durations:
        _durations[key] = _probe(mp4)
    return _durations[key]


def _probe(mp4: str) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp4],
                       capture_output=True, text=True, timeout=30, check=False)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return 0.0


def frame_for(stem: str, n: int) -> str | None:
    """A small frame from early, middle or late in a clip."""
    return frame_at(stem, int(FRACTIONS[n] * 1000)) if 0 <= n < len(FRACTIONS) else None


def frame_at(stem: str, permille: int) -> str | None:
    """A small frame at a point of a clip (in thousandths of its length), taken once (lowest priority)."""
    mp4 = os.path.join(library_dir(), stem + ".mp4")
    if not os.path.exists(mp4) or not 0 <= permille <= 1000:
        return None
    n = permille / 1000
    out = os.path.join(poster_dir(), f"{stem}.p{permille:04d}.jpg")
    with _poster_lock:
        if not os.path.exists(out) or os.path.getmtime(out) < os.path.getmtime(mp4):
            os.makedirs(poster_dir(), exist_ok=True)
            at = max(0.0, _duration(mp4) * n - (0.08 if n >= 1 else 0))
            subprocess.run(["nice", "-n", "19", "ffmpeg", "-loglevel", "error", "-y", "-ss", f"{at:.2f}", "-i", mp4,
                            "-frames:v", "1", "-vf", "scale=360:-2", "-q:v", "4", out], timeout=60, check=False)
    return out if os.path.exists(out) else None


_colours: dict = {}


def colours_of(stem: str) -> list[tuple[int, int, int]]:
    """Four colours of a clip's picture, dark to light – the page's colours when the dream has no palette."""
    if stem in _colours:
        return _colours[stem]
    cache = os.path.join(poster_dir(), stem + ".colours.json")
    got = _load(cache, None)
    if not got:
        src = poster_for(stem)
        got = []
        if src:
            r = subprocess.run(["nice", "-n", "19", "ffmpeg", "-loglevel", "error", "-i", src, "-vf", "scale=2:2:flags=area",
                                "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, timeout=30, check=False)
            b = r.stdout
            got = [list(b[i:i + 3]) for i in range(0, len(b) - 2, 3)][:4]
            if got:
                os.makedirs(poster_dir(), exist_ok=True)
                with open(cache, "w") as f:
                    json.dump(got, f)
    got = sorted((tuple(c) for c in got), key=lambda c: 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2])
    _colours[stem] = got
    return got


WARM = {"done": 0, "total": 0, "running": False, "at": 0.0}
_warm_lock = threading.Lock()


def warm_up():
    """Brings the book up to date once: posters, colours and the frames the pages show of every clip – only what is
    new costs anything (the rest is cached). The splash screen shows its progress."""
    if not _warm_lock.acquire(blocking=False):
        return
    try:
        dreams = gather()["dreams"]
        WARM.update(done=0, total=len(dreams), running=True)
        for d in dreams:
            colours_of(d["id"])
            for n in range(len(FRACTIONS)):
                frame_for(d["id"], n)
            if d["planned"]:
                frame_at(d["id"], 0)
                for t0, t1 in act_times(d):
                    frame_at(d["id"], int((t0 + t1) / 2 * 1000))
            WARM["done"] += 1
    finally:
        WARM.update(running=False, at=dt.datetime.now().timestamp())
        _warm_lock.release()


# ---------- pages ----------

def e(s) -> str:
    return html.escape(str(s or ""), quote=True)


MONTHS = [lambda: i18n.t("January"), lambda: i18n.t("February"), lambda: i18n.t("March"), lambda: i18n.t("April"),
          lambda: i18n.t("May"), lambda: i18n.t("June"), lambda: i18n.t("July"), lambda: i18n.t("August"),
          lambda: i18n.t("September"), lambda: i18n.t("October"), lambda: i18n.t("November"), lambda: i18n.t("December")]
DAYS = [lambda: i18n.t("Monday"), lambda: i18n.t("Tuesday"), lambda: i18n.t("Wednesday"), lambda: i18n.t("Thursday"),
        lambda: i18n.t("Friday"), lambda: i18n.t("Saturday"), lambda: i18n.t("Sunday")]
LOOKS = {"woodcut": lambda: i18n.t("woodcut"), "linocut": lambda: i18n.t("linocut"), "etching": lambda: i18n.t("etching"),
         "ink": lambda: i18n.t("ink"), "charcoal": lambda: i18n.t("charcoal"), "gouache": lambda: i18n.t("gouache"),
         "painted": lambda: i18n.t("painted"), "fresco": lambda: i18n.t("fresco"), "goldline": lambda: i18n.t("gold line"),
         "screenprint": lambda: i18n.t("screen print"), "artnouveau": lambda: i18n.t("art nouveau"),
         "pointillism": lambda: i18n.t("pointillism"), "surreal": lambda: i18n.t("surreal")}


def look_name(look: str) -> str:
    """A look's name as the owner reads it (an unknown look keeps its key)."""
    return LOOKS[look]() if look in LOOKS else look


WAYS_TIP = {"motion": lambda: i18n.t("Motion – the video model brings the picture to life"),
            "camera": lambda: i18n.t("Camera move – a calm move over the picture"),
            "journey": lambda: i18n.t("Journey – a morph towards a new picture")}


def night_of(d: dt.datetime | None) -> dt.date | None:
    """A dream belongs to the night it was dreamt in: before 6 in the morning is still the evening before."""
    return (d - dt.timedelta(hours=6)).date() if d else None


def night_label(n: dt.date | None) -> tuple[str, str]:
    if n is None:
        return i18n.t("no night"), ""
    today = night_of(dt.datetime.now())
    near = {today: i18n.t("tonight"), today - dt.timedelta(days=1): i18n.t("last night")}.get(n, "")
    return (i18n.t("{month} {day}", day=n.day, month=MONTHS[n.month - 1]()),
            near or i18n.t("the night before {day}", day=DAYS[(n.weekday() + 1) % 7]()))


def moon(n: dt.date | None) -> str:
    """The moon's phase of that night as a drawn disc (a small sign, close enough)."""
    if n is None:
        return ""
    age = ((n - dt.date(2000, 1, 6)).days % 29.53) / 29.53
    x = 1 - 2 * abs(0.5 - age) * 2  # -1 new … 1 full
    lit = "right" if age < 0.5 else "left"
    shade = f"{abs(x) * 50:.0f}%"
    return (f'<span class="moon" data-tip="{i18n.t("the moon of this night")}" style="--k:{x:.2f}"><i class="{lit}" '
            f'style="--w:{shade}"></i></span>')


def palette_css(d: dict) -> str:
    stops = (palettes().get(d["palette"]) or {}).get("stops") if d["palette"] else None
    cols = [tuple(s) for s in stops] if stops else colours_of(d["id"])
    while len(cols) < 4:
        cols = (cols or [(20, 18, 30)]) + [(230, 220, 240)]
    cols = [cols[0], cols[len(cols) // 3], cols[2 * len(cols) // 3], cols[-1]]
    return ";".join(f"--c{i}:rgb({r},{g},{b})" for i, (r, g, b) in enumerate(cols))


def swatch(name: str) -> str:
    stops = (palettes().get(name) or {}).get("stops")
    if not stops:
        return ""
    grad = ", ".join(f"rgb{tuple(s)}" for s in stops)
    return (f'<span class="sw" style="background:linear-gradient(90deg,{grad})" '
            f'data-tip="{e(i18n.t("Palette “{name}”: {words}", name=name, words=palettes()[name].get("words", "")))}"></span>')


def summary_of(d: dict) -> str:
    if d["meaning"]:
        return d["meaning"]
    if d["story"]:
        return re.split(r"(?<=[.!?])\s", d["story"], maxsplit=1)[0]
    return (d["reading"] or {}).get("meaning", "")


def _asset_v() -> str:
    d = os.path.join(HERE, "static", "dreambook")
    return str(max(int(os.path.getmtime(os.path.join(d, f))) for f in ("book.css", "book.js")))


# how one page dreams itself into the next: the kind of passage and where it starts travel in sessionStorage,
# the old page marks the orb (or the leaf's frame) it leaves through, the new page the one it arrives at
PASSAGE = """(()=>{const R=document.documentElement,S=sessionStorage;
const mark=(vt,ox,oy)=>{R.dataset.vt=vt;if(ox!=null){R.style.setProperty('--ox',ox);R.style.setProperty('--oy',oy)}};
const orbOf=u=>{try{const p=new URL(u,location.href).pathname;return document.querySelector('.dream[href="'+p+'"] .orb')}catch(e){return null}};
addEventListener('pageswap',ev=>{if(!ev.viewTransition)return;const vt=S.getItem('vt')||'';mark(vt,S.getItem('ox'),S.getItem('oy'));
 const to=ev.activation&&ev.activation.entry&&ev.activation.entry.url;
 if(vt==='open'&&to){const o=orbOf(to);if(o)o.style.viewTransitionName='dream'}
 if(vt!=='home'&&vt!=='open'){const f=document.querySelector('.hero .frame');if(f)f.style.viewTransitionName='none'}});
addEventListener('pagereveal',ev=>{const vt=S.getItem('vt')||'';S.removeItem('vt');if(!ev.viewTransition)return;
 mark(vt,S.getItem('ox'),S.getItem('oy'));const done=[];
 if(vt==='home'){const o=orbOf(S.getItem('from')||'');if(o){o.style.viewTransitionName='dream';done.push(o)}}
 if(vt!=='home'&&vt!=='open'){const f=document.querySelector('.hero .frame');if(f){f.style.viewTransitionName='none';done.push(f)}}
 ev.viewTransition.finished.finally(()=>{delete R.dataset.vt;done.forEach(x=>x.style.viewTransitionName='')})});})();"""


def page(title: str, body: str, *, cls: str = "", style: str = "", reload_on: str = "", data: dict | None = None) -> str:
    attrs = "".join(f' data-{k}="{e(v)}"' for k, v in (data or {}).items())
    poll = (f"<script>const V={json.dumps(reload_on)};setInterval(()=>fetch('/v').then(r=>r.text())"
            f".then(v=>{{if(v!==V&&!document.querySelector('dialog[open]'))location.reload()}}).catch(()=>{{}}),20000)</script>"
            if reload_on else "")
    return f"""<!DOCTYPE html><html lang="{lang()}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)}</title>
<link rel="stylesheet" href="/s/book.css?{_asset_v()}"><script>{PASSAGE}</script></head><body class="{cls}" style="{style}"{attrs}>
<svg class="defs" aria-hidden="true"><filter id="grain"><feTurbulence type="fractalNoise" baseFrequency=".8" numOctaves="3" stitchTiles="stitch"/><feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .55 0"/></filter>
<filter id="rough"><feTurbulence type="fractalNoise" baseFrequency=".035" numOctaves="2" seed="3"/><feDisplacementMap in="SourceGraphic" scale="9"/></filter></svg>
<div class="grain"></div>{body}
<div id="tip" role="tooltip"></div><script>const TX={json.dumps(js_texts(), ensure_ascii=False)};</script>
<script src="/s/book.js?{_asset_v()}"></script>{poll}</body></html>"""


_js_texts: dict = {}


def lang() -> str:
    return i18n.current.get() or i18n.fallback["lang"]


def js_texts() -> dict:
    """The texts book.js shows (its `T('…')`), in the owner's language – the script itself is English."""
    lg = lang()
    if lg not in _js_texts:
        try:
            src = open(os.path.join(HERE, "static", "dreambook", "book.js"), encoding="utf-8").read()
        except OSError:
            src = ""
        keys = {m.group(2) for m in re.finditer(r"""\bT\((['"])((?:\\.|(?!\1).)*)\1""", src)}
        _js_texts[lg] = {k: i18n.t(k, lg) for k in sorted(keys)}
    return _js_texts[lg]


def glyphs(d: dict) -> str:
    out = []
    if d["look"]:
        out.append(f'<span class="g" data-tip="{e(i18n.t("Look: {look}", look=look_name(d["look"])))}">◇</span>')
    if d["palette"]:
        out.append(swatch(d["palette"]))
    for f in d["figures"]:
        out.append(f'<span class="g" data-tip="{e(i18n.t("Archetype: {name}", name=f))}">◐</span>')
    if d["lora"]:
        out.append(f'<span class="g" data-tip="{e(i18n.t("Style LoRA “{name}”", name=d["lora"]))}">✦</span>')
    if d["model"] == "zimage":
        out.append(f'<span class="g" data-tip="{i18n.t("New pictures painted by Z-Image")}">ℤ</span>')
    if d["where"] == "runpod":
        out.append(f'<span class="g" data-tip="{i18n.t("Dreamt in the cloud (RunPod)")}">☁</span>')
    if d["impressions"] or d["from"]:
        out.append(f'<span class="g" data-tip="{i18n.t("from {n} impression(s)", n=len(d["impressions"]) + len(d["from"]))}">❝</span>')
    if d["notes"]:
        out.append(f'<span class="g note" data-tip="{e(i18n.t("Your note: {note}", note=" · ".join(n.get("meaning", "") for n in d["notes"])))}">✎</span>')
    return "".join(out)


def live_bubble(data: dict) -> str:
    st = data["status"]
    sc = st.get("scene") or {}
    waiting = [w for w in data["waiting"] if w.get("state") == "waiting"]
    out = []
    if sc and st.get("worker") == "running":
        pct = int(round(100 * float(sc.get("progress") or 0)))
        left = sc.get("left_s")
        tip = (i18n.t("forming now · {part} · part {nr}/{parts}", part=sc.get("part", ""), nr=sc.get("nr", "?"),
                      parts=sc.get("parts", "?"))
               + (i18n.t(" · about {n} min left", n=int(left) // 60 + 1) if left else ""))
        out.append(f'<div class="forming" data-tip="{e(tip)}"><span class="ring" style="--p:{pct}"></span>'
                   f'<em>{e(sc.get("title", ""))}</em></div>')
    if waiting:
        seeds = "".join(f'<span class="seed{" cloud" if w.get("where") == "runpod" else ""}" '
                        f'style="--d:{i * 0.37:.2f}s" data-tip="{e(i18n.t("waiting: {title}", title=w.get("title", "")))}'
                        f'{" · RunPod" if w.get("where") == "runpod" else ""}"></span>'
                        for i, w in enumerate(waiting))
        out.append(f'<div class="seeds">{seeds}</div>')
    return f'<a class="live" href="/q">{"".join(out)}</a>' if out else ""


def player() -> str:
    return f"""<dialog id="player" class="player"><video controls playsinline muted></video>
<div class="pbar"><button class="pb" data-p="-1" data-tip="{i18n.t("previous (←)")}">‹</button><a class="ptitle" data-tip="{i18n.t("to the dream's page")}"></a>
<span class="pn"></span><button class="pb" data-p="1" data-tip="{i18n.t("next (→)")}">›</button>
<form method="dialog"><button class="pb" data-tip="{i18n.t("close (Esc)")}">×</button></form></div></dialog>"""


def book_title() -> str:
    return f'<span class="t1">{i18n.t("the")}</span> <span class="t2">{i18n.t("Dream Book")}</span>'


def splash() -> str:
    return f"""<div id="splash" aria-hidden="true"><div class="lid top"></div><div class="lid bottom"></div>
<div class="sp-in"><svg class="sp-eye" viewBox="0 0 200 120"><path class="sp-lash" d="M10 60 Q100 -10 190 60 Q100 130 10 60Z"/>
<circle class="sp-iris" cx="100" cy="60" r="30"/><circle class="sp-pupil" cx="100" cy="60" r="11"/></svg>
<div class="sp-title">{book_title()}</div><div class="sp-msg">{i18n.t("awakening …")}</div></div></div>"""

SURREAL = """<svg class="defs" aria-hidden="true"><filter id="liquid"><feTurbulence type="fractalNoise" baseFrequency=".012 .02" numOctaves="2" seed="7">
<animate attributeName="baseFrequency" dur="9s" values=".012 .02;.02 .011;.012 .02" repeatCount="indefinite"/></feTurbulence>
<feDisplacementMap in="SourceGraphic" scale="16"/></filter></svg>
<svg class="watcher" viewBox="0 0 400 240" aria-hidden="true"><path class="w-lid" d="M10 120 Q200 -40 390 120 Q200 280 10 120Z"/>
<g class="w-look"><circle cx="200" cy="120" r="62" class="w-iris"/><circle cx="200" cy="120" r="24" class="w-pupil"/></g></svg>
<div class="drifters" aria-hidden="true"><i>☽</i><i>❦</i><i>✶</i><i>⚲</i><i>☾</i></div>
<div class="lantern" aria-hidden="true"></div>"""


def tags_of(d: dict) -> list[str]:
    """What a dream can be found by: its look, figures, model, LoRA, world and ways – the overview filters by these."""
    out = [f"look:{d['look']}"] + [f"fig:{f}" for f in d["figures"]] + (["notes"] if d["notes"] else [])
    if d["planned"]:
        out.append(f"model:{d['model'] or 'sdxl'}")
    if d["lora"]:
        out.append(f"lora:{d['lora']}")
    if d["world"]:
        out.append(f"world:{d['world']}")
    out += [f"way:{w}" for w in dict.fromkeys(a["way"] for a in d["acts"])]
    return [t.replace(" ", "_") for t in out]


def first_impression(d: dict) -> str:
    for t in [i.get("text", "") for i in d["impressions"]] + d["from"] + [d["influence"]]:
        if t:
            return t
    return ""


INTO = {"cut": ("┃", lambda: i18n.t("cut – the next picture comes hard")),
        "flow": ("∿", lambda: i18n.t("flowing – the act goes on from the last picture")),
        "fade": ("◐", lambda: i18n.t("crossfade")), "crossfade": ("◐", lambda: i18n.t("crossfade"))}
MOVE = {"in": lambda: i18n.t("moves in"), "out": lambda: i18n.t("moves back"), "left": lambda: i18n.t("pans left"),
        "right": lambda: i18n.t("pans right"), "up": lambda: i18n.t("rises"), "down": lambda: i18n.t("sinks"),
        "orbit": lambda: i18n.t("circles")}
SIGN = {"open": lambda: i18n.t("shown openly"), "hint": lambda: i18n.t("hinted"), "none": lambda: i18n.t("not shown")}
ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII"]


def roman(i: int) -> str:
    return ROMAN[i] if i < len(ROMAN) else str(i + 1)
BASE_FPS = 24      # the video model's frames per second before the in-between frames


def place_orbs(ds: list, cols: int = 4) -> tuple[list, int]:
    """Where each dream of a night floats: rows that snake left-right-left, a little shaken (the same every time)."""
    out = []
    row_h = 250
    for i, d in enumerate(ds):
        r, c = divmod(i, cols)
        c = c if r % 2 == 0 else cols - 1 - c
        h = int(hashlib.md5(d["id"].encode()).hexdigest(), 16)
        jx = ((h % 1000) / 1000 - 0.5) * 0.5
        jy = ((h // 1000 % 1000) / 1000 - 0.5) * 70
        x = 20 + (c + 0.5 + jx) / cols * 78
        y = 150 + r * row_h + jy
        size = int(110 + min(1.0, (d["secs"] or 6) / 20) * 90)
        out.append((x, y, size))
    rows = (len(ds) + cols - 1) // cols
    return out, 150 + rows * row_h - 40


def thread_path(pts: list) -> str:
    """A soft curve through the orbs (x in 0–1000, y in px)."""
    if not pts:
        return ""
    p = [(x * 10, y) for x, y, _ in pts]
    d = f"M{p[0][0]:.0f},{p[0][1]:.0f}"
    for (x0, y0), (x1, y1) in zip(p, p[1:]):
        my = (y0 + y1) / 2
        d += f" C{x0:.0f},{my:.0f} {x1:.0f},{my:.0f} {x1:.0f},{y1:.0f}" if abs(y1 - y0) > 40 else \
             f" C{(x0 + x1) / 2:.0f},{y0 - 60:.0f} {(x0 + x1) / 2:.0f},{y1 + 60:.0f} {x1:.0f},{y1:.0f}"
    return d


def index_page() -> str:
    data = gather()
    dreams = data["dreams"]
    looks = sorted({d["look"] for d in dreams if d["look"]})
    figs = sorted({f for d in dreams for f in d["figures"]})
    chips = "".join(f'<button class="fchip" data-f="look:{e(l)}" data-tip="{e(i18n.t("only {what}", what=look_name(l)))}">'
                    f'{e(look_name(l))}</button>' for l in looks)
    chips += "".join(f'<button class="fchip" data-f="fig:{e(f)}" data-tip="{e(i18n.t("only dreams with {name}", name=f))}">◐ {e(f)}</button>'
                     for f in figs)
    chips += (f'<button class="fchip" data-f="notes" data-tip="{i18n.t("only dreams with your note")}">✎</button>'
              f'<button class="fchip" data-f="early" data-tip="{i18n.t("show the early attempts without a plan")}">⋯</button>')
    nights: list = []
    for d in dreams:
        n = night_of(d["when"])
        if not nights or nights[-1][0] != n:
            nights.append((n, []))
        nights[-1][1].append(d)
    secs = []
    for n, ds in nights:
        big, small = night_label(n)
        planned = [d for d in ds if d["planned"]]
        early = [d for d in ds if not d["planned"]]
        bands = []
        for group, cls in ((planned, ""), (early, " early")):
            if not group:
                continue
            pts, height = place_orbs(group)
            orbs = []
            for d, (x, y, size) in zip(group, pts):
                q = urllib.parse.quote(d["id"])
                tags = " ".join(tags_of(d))
                summ = summary_of(d)
                imp = first_impression(d)
                side = "wl" if x > 60 else "wr"
                orbs.append(
                    f'<a class="dream {side}" href="/d/{q}" data-tags="{e(tags)}" data-v="/m/{q}.mp4" data-title="{e(d["title"])}" data-when="{d["when"].isoformat() if d["when"] else ""}" '
                    f'style="left:{x:.1f}%;top:{y:.0f}px;--s:{size}px;{palette_css(d) if d["planned"] else ""};'
                    f'--t:{int(hashlib.md5(d["id"].encode()).hexdigest()[:2], 16) % 9}s">'
                    f'<div class="orb"><img loading="lazy" src="/p/{q}" alt="">'
                    f'<video muted loop playsinline preload="none" data-src="/m/{q}.mp4"></video>'
                    f'<span class="play" role="button" data-tip="{i18n.t("play")}">▶</span></div>'
                    f'<span class="name">{e(d["title"])}</span>'
                    f'<div class="whisper"><span class="hour">{d["when"].strftime("%H:%M") if d["when"] else ""}'
                    f'{" · " + e(look_name(d["look"])) if d["look"] else ""}</span><h3>{e(d["title"])}</h3>'
                    + (f'<p>{e(summ)}</p>' if summ else "")
                    + (f'<q class="imp">{e(imp)}</q>' if imp else "")
                    + f'<div class="glyphs">{glyphs(d)}</div></div></a>')
            bands.append(f'<div class="sky{cls}" style="height:{height}px">'
                         f'<svg class="thread" viewBox="0 0 1000 {height}" preserveAspectRatio="none" aria-hidden="true">'
                         f'<path d="{thread_path(pts)}"/></svg>{"".join(orbs)}</div>')
        secs.append(f'<section class="night{"" if planned else " only-early"}"><h2>{moon(n)}<span>{e(big)}</span><small>{e(small)}</small>'
                    f'<button class="nplay" data-tip="{i18n.t("play this night's dreams one after another")}">▶</button></h2>'
                    f'{"".join(bands)}</section>')
    planned = sum(1 for d in dreams if d["planned"])
    body = (f'<header><h1>{book_title()}</h1>'
            f'<span class="count" data-tip="{i18n.t("{n} dreams · {m} early attempts", n=planned, m=len(dreams) - planned)}">{planned}</span>'
            f'<button class="nplay all" data-tip="{i18n.t("play all dreams one after another")}">▶</button>'
            f'<a class="tolink" href="/q" data-tip="{i18n.t("Queue – what is still to be dreamt, on the Mac or RunPod")}">⧗</a>'
            f'<a class="tolink" href="/a" data-tip="{i18n.t("Archetypes – the figures of your dreams")}">✧</a>'
            f'<button class="tolink lang" data-lang="{"en" if lang() == "de" else "de"}" data-tip="{i18n.t("language")}">{"EN" if lang() == "de" else "DE"}</button>'
            f'{live_bubble(data)}</header><nav class="filters">{chips}</nav>{player()}'
            f'<main class="firmament">{"".join(secs) or "<p class=empty>" + i18n.t("No dream yet.") + "</p>"}</main>{splash()}{SURREAL}')
    return page(i18n.t("Dream Book"), body, cls="book", reload_on=version())


def act_times(d: dict) -> list[tuple[float, float]]:
    """Each act's share of the clip, start and end as fractions (the acts' frames, laid over the clip's real length)."""
    total = sum(a["len"] for a in d["acts"]) or 1
    out, t = [], 0.0
    for a in d["acts"]:
        out.append((t / total, (t + a["len"]) / total))
        t += a["len"]
    return out


def genesis(d: dict) -> str:
    """How the dream came to be, step by step: seed, start picture, every act, the finish."""
    q = urllib.parse.quote(d["id"])
    plan, meta = d["plan"], d.get("meta") or {}
    steps = []
    # the seed: impressions and reading
    imps = list(dict.fromkeys([i.get("text", "") for i in d["impressions"]] + d["from"]
                              + ([d["influence"]] if d["influence"] and not d["impressions"] else [])))
    r = d["reading"] or {}
    if imps or r.get("story"):
        steps.append(
            f'<li class="step germ"><div class="mark" data-tip="{i18n.t("the germ – what the dream grew from")}">❝</div><div class="what">'
            f'<h3>{i18n.t("Germ")}</h3>'
            + "".join(f'<q class="imp">{e(t)}</q>' for t in imps if t)
            + (f'<p class="reading" data-tip="{i18n.t("how the interpreter read the impressions together")}">☾ {e(r.get("meaning") or r.get("story"))}</p>'
               if r.get("meaning") or r.get("story") else "")
            + (f'<p class="dim" data-tip="{i18n.t("motifs the dream should carry visibly")}">↳ {e(", ".join(c.get("motif", "") for c in r.get("carried") or [] if c.get("motif")))}</p>'
               if r.get("carried") else "")
            + "</div></li>")
    # the start picture
    model = {"zimage": "Z-Image Turbo", "sdxl": "SDXL + Refiner"}.get(d["model"], d["model"] or "SDXL + Refiner")
    chips = [f'<span class="chip" data-tip="{i18n.t("paints the first picture")}">▣ {e(model)}</span>']
    if plan.get("variants"):
        chips.append(f'<span class="chip" data-tip="{i18n.t("this many drafts were painted, Claude chose one")}">◫ {i18n.t("1 of {n}", n=plan["variants"])}</span>')
    if d["lora"]:
        chips.append(f'<span class="chip" data-tip="{i18n.t("style LoRA and its strength")}">✦ {e(d["lora"])}{" · " + str(d["lora_strength"]) if d["lora_strength"] else ""}</span>')
    if plan.get("style"):
        chips.append(f'<span class="chip" data-tip="{i18n.t("a style picture set the look")}">◩ {e(plan["style"])}</span>')
    for f in d["figures"]:
        chips.append(f'<span class="chip" data-tip="{i18n.t("archetype – painted from its reference pictures and faces")}">◐ {e(f)}</span>')
    if plan.get("sign") in SIGN and d["figures"]:
        chips.append(f'<span class="chip" data-tip="{i18n.t("the archetype's signs")}">⌘ {SIGN[plan["sign"]]()}</span>')
    if plan.get("memory") and not plan.get("own_start"):
        chips.append(f'<span class="chip" data-tip="{i18n.t("a photo as a memory – painted anew, never shown")}">⌾ {i18n.t("from a memory")}</span>')
    if plan.get("own_start"):
        chips.append(f'<span class="chip" data-tip="{i18n.t("an AI picture of an impression is the start picture itself")}">◰ {i18n.t("your picture")}</span>')
    if plan.get("continues"):
        chips.append(f'<span class="chip" data-tip="{i18n.t("begins with the last picture of an earlier dream")}">↪ {i18n.t("goes on")}</span>')
    if d["seed"]:
        chips.append(f'<span class="chip" data-tip="{i18n.t("seed – this dream's chance")}">#{e(d["seed"])}</span>')
    if d["start"]:
        steps.append(
            f'<li class="step start" data-seek="0"><img class="shot" src="/fa/{q}/0" alt="" data-tip="{i18n.t("the first picture – click: the video jumps there")}">'
            f'<div class="what"><h3><span class="num">0</span> {i18n.t("Start picture")}</h3><p class="prompt">{e(d["start"])}</p>'
            f'<div class="chips">{"".join(chips)}</div></div></li>')
    # the acts
    times = act_times(d)
    for i, (a, (t0, t1)) in enumerate(zip(d["acts"], times)):
        name = way_name(a["way"])
        how = {"motion": lambda: i18n.t("Wan 2.2 brings the picture to life"),
               "camera": lambda: i18n.t("a calm move over the picture, without a model"),
               "journey": lambda: i18n.t("Dream's morph: SDXL-Turbo paints key pictures towards the goal, blended between")
               }.get(a["way"], lambda: "")()
        secs = (a["len"] / BASE_FPS) if plan.get("acts") and isinstance(plan.get("acts"), list) else None
        bits = [f'<span class="chip way {way_cls(a["way"])}" data-tip="{e(how)}">{e(name)}</span>']
        if secs:
            bits.append(f'<span class="chip" data-tip="{i18n.t("planned length ({n} frames at {fps}/s)", n=a["len"], fps=BASE_FPS)}">⏱ {secs:.1f} s</span>')
        if a.get("move") in MOVE:
            bits.append(f'<span class="chip" data-tip="{i18n.t("the camera")}">↗ {MOVE[a["move"]]()}</span>')
        if a["look"] and a["look"] != d["look"]:
            bits.append(f'<span class="chip" data-tip="{i18n.t("a look of its own for this act")}">◇ {e(look_name(a["look"]))}</span>')
        nr = roman(i)
        steps.append(
            f'<li class="step act{" flip" if i % 2 == 0 else ""}" data-seek="{t0:.4f}" data-end="{t1:.4f}">'
            f'<img class="shot" src="/fa/{q}/{int((t0 + t1) / 2 * 1000)}" alt="" loading="lazy" data-tip="{i18n.t("middle of the act – click: the video jumps there")}">'
            f'<div class="what"><h3><span class="num">{nr}</span> {e(name)}</h3><p class="prompt">{e(a["prompt"])}</p>'
            f'<div class="chips">{"".join(bits)}</div>'
            + "".join(f'<p class="anote" data-tip="{i18n.t("your note on this act")}">✎ {e(n.get("meaning", ""))}</p>'
                      for n in d["notes"] if n.get("motif") == i18n.t("Act {n}", n=nr))
            + (f'<button class="ib say" data-say="{i + 1}" data-tip="{i18n.t("your word on this act")}">✎</button>' if d.get("entry") else "")
            + '</div></li>')
        if i + 1 < len(d["acts"]) and a.get("into") in INTO:
            sym, tip = INTO[a["into"]]
            steps.append(f'<li class="joint" data-tip="{e(tip())}">{sym}</li>')
    # the finish
    grade = plan.get("grade") or {}
    fin = []
    if d["palette"]:
        fin.append(f'<span class="chip">{swatch(d["palette"])} {e(i18n.t("colours “{name}”", name=d["palette"]))}</span>')
    elif d["world"]:
        fin.append(f'<span class="chip" data-tip="{i18n.t("the world's colours")}">◎ {e(i18n.t("colours of the world {name}", name=d["world"]))}</span>')
    if grade.get("grain"):
        fin.append(f'<span class="chip" data-tip="{i18n.t("film grain")}">░ {i18n.t("grain {n}", n=grade["grain"])}</span>')
    if grade.get("vignette"):
        fin.append(f'<span class="chip" data-tip="{i18n.t("dark edges")}">◌ {i18n.t("vignette {n}", n=grade["vignette"])}</span>')
    if meta.get("tween"):
        fin.append(f'<span class="chip" data-tip="{i18n.t("in-between frames for calmer motion (RIFE)")}">≋ {i18n.t("×{n} in-between frames", n=meta["tween"])}</span>')
    if d["fps"]:
        fin.append(f'<span class="chip" data-tip="{i18n.t("frames per second of the finished clip")}">{d["fps"]} fps</span>')
    if d["secs"]:
        fin.append(f'<span class="chip" data-tip="{i18n.t("length of the clip")}">⏱ {d["secs"]:.1f} s</span>')
    fin.append(f'<span class="chip" data-tip="{i18n.t("where it was computed")}">{"☁ RunPod" if d["where"] == "runpod" else "⌂ Mac"}</span>')
    if d["licence"]:
        fin.append(f'<span class="chip" data-tip="{e(d["licence"])}">§ {i18n.t("licences")}</span>')
    steps.append(f'<li class="step finish"><div class="mark" data-tip="{i18n.t("the finish – colour, grain, in-between frames")}">✧</div>'
                 f'<div class="what"><h3>{i18n.t("Finish")}</h3><div class="chips">{"".join(fin)}</div></div></li>')
    return f'<ol class="genesis">{"".join(steps)}</ol>'


MODELS = {"sdxl": ("SDXL + Refiner", lambda: i18n.t("painterly, soft, at home in every look; the only model for figures and style pictures")),
          "zimage": ("Z-Image Turbo", lambda: i18n.t("clear, detailed and literal: strong composition, real materials and light"))}


def model_name(m: str) -> str:
    return MODELS.get(m, (m,))[0]


def recipe(d: dict, ds: list) -> str:
    """What gave this dream its look: model, look, LoRA, style picture, colours, world, ways, chance – each with the
    other dreams that share it (a click shows them all in the sky)."""
    if not d["planned"]:
        return ""
    plan = d["plan"]

    def kin(tag: str) -> list:
        return [x for x in ds if x["id"] != d["id"] and tag in tags_of(x)]

    def item(icon, label, value, tip, tag="", extra=""):
        others = kin(tag) if tag else []
        strip = "".join(f'<a href="/d/{urllib.parse.quote(x["id"])}" data-tip="{e(x["title"])}"><img src="/f/{urllib.parse.quote(x["id"])}/1" alt="" loading="lazy"></a>'
                        for x in others[:8])
        more = (f'<a class="all" href="/#f={urllib.parse.quote(tag)}" data-tip="{i18n.t("show them all in the sky")}">+{len(others)}</a>' if others else "")
        return (f'<div class="ing"><span class="ic">{icon}</span><span class="lb">{e(label)}</span>'
                f'<b data-tip="{e(tip)}">{value}</b>{extra}'
                + (f'<div class="kin">{strip}{more}</div>' if others else f'<div class="kin lone">{i18n.t("unique")}</div>')
                + "</div>")

    m = d["model"] or "sdxl"
    tip = MODELS[m][1]() if m in MODELS else i18n.t("the model that painted the new pictures")
    out = [item("▣", i18n.t("Painter"), e(model_name(m)), tip, f"model:{m}")]
    if d["look"]:
        out.append(item("◇", i18n.t("Look"), e(look_name(d["look"])), i18n.t("the look – chosen by the interpreter, never quite photographic"), f"look:{d['look']}"))
    if d["lora"]:
        st = d["lora_strength"]
        bar = (f'<i class="meter" style="--v:{min(float(st), 1.2) / 1.2:.2f}" data-tip="{i18n.t("strength {n} (0.3–1.2): weaker when faces should stay recognisable", n=st)}"></i>'
               if isinstance(st, (int, float)) else "")
        out.append(item("✦", i18n.t("Style LoRA"), e(d["lora"]), i18n.t("a small style model that gives SDXL a visual language"), f"lora:{d['lora']}", bar))
    if plan.get("style"):
        out.append(item("◩", i18n.t("Style picture"), e(plan["style"]), i18n.t("a style picture set the look through the IP-Adapter")))
    if d["palette"]:
        out.append(item("◎", i18n.t("Colours"), f'{swatch(d["palette"])} {e(d["palette"])}', i18n.t("the palette – the finish LUT colours every clip after it")))
    if d["world"]:
        out.append(item("◌", i18n.t("World"), e(d["world"]), i18n.t("the world: its element hangs in the air of the picture; without a palette it gives the colours"), f"world:{d['world']}"))
    ways = [a["way"] for a in d["acts"]]
    if ways:
        mix = "".join(f'<i class="wq {way_cls(w)}" style="flex:{a["len"]}" data-tip="{e(way_name(w))}"></i>'
                      for w, a in zip(ways, d["acts"]))
        main = max(set(ways), key=ways.count)
        out.append(item("∿", i18n.t("Motion"), f'<span class="mix">{mix}</span>',
                        i18n.t("how the acts were moved: Wan 2.2 (motion), camera move without a model, journey with SDXL-Turbo"),
                        f"way:{main}"))
    if d["figures"]:
        out.append(item("◐", i18n.t("Figures"), e(", ".join(d["figures"])),
                        i18n.t("archetypes: faces with IP-Adapter Plus Face, each on its own; the style LoRA only partly reaches them")))
    if plan.get("variants"):
        out.append(item("◫", i18n.t("Drafts"), i18n.t("1 of {n}", n=plan["variants"]), i18n.t("this many start pictures were painted – Claude chose one")))
    if d["seed"]:
        out.append(item("⚂", i18n.t("Seed"), e(d["seed"]), i18n.t("chance: the same seed and parameters give the same start picture")))
    return (f'<section class="recipe"><h2 data-tip="{i18n.t("what gave this dream its look – hover an ingredient: other dreams with the same")}">{i18n.t("Recipe")}</h2>'
            f'<div class="ings">{"".join(out)}</div></section>')


FEEL_TAGS = [("picture", lambda: i18n.t("Picture"), [lambda: i18n.t("look hits"), lambda: i18n.t("look misses"), lambda: i18n.t("strong colours"),
                                                     lambda: i18n.t("too dark"), lambda: i18n.t("too kitschy"), lambda: i18n.t("symbol missing")]),
             ("motion", lambda: i18n.t("Motion"), [lambda: i18n.t("too little motion"), lambda: i18n.t("too restless"), lambda: i18n.t("lovely camera move"),
                                                   lambda: i18n.t("hard transition"), lambda: i18n.t("too short")]),
             ("figures", lambda: i18n.t("Figures"), [lambda: i18n.t("face recognised"), lambda: i18n.t("face strange"), lambda: i18n.t("faces merged")])]


def resonance(d: dict) -> str:
    """The owner's word on a dream – it goes into the dream memory, which the interpreter reads before the next dream."""
    if not d["entry"]:
        return (f'<button class="echo off" data-tip="{i18n.t("an early dream – it is not in the dream memory, a word would not arrive")}">✎</button>')
    acts = "".join(f'<button type="button" data-act="{i + 1}" data-way="{e(way_name(a["way"]))}">{roman(i)}</button>'
                   for i, a in enumerate(d["acts"]))
    groups = "".join(
        f'<div class="tg"><small>{g()}</small>' + "".join(f'<button type="button" class="tag"{"" if t() == i18n.t("symbol missing") else " data-craft"}>{t()}</button>' for t in ts) + "</div>"
        for k, g, ts in FEEL_TAGS if k != "figures" or d["figures"])
    syms = "".join(f'<button type="button" class="mot">{e(x)}</button>' for x in d["symbols"][:6])
    ctx = {"model": model_name(d["model"] or "sdxl"), "look": look_name(d["look"]) if d["look"] else "",
           "lora": f'{d["lora"]} {d["lora_strength"] or ""}'.strip() if d["lora"] else "",
           "act": i18n.t("Act {n}", n="{n}")}
    mots = (f'<div class="mots"><small data-tip="{i18n.t("the motif it is about")}">{i18n.t("Motif")}</small>' + syms + '</div>') if syms else ""
    return f"""<button class="echo" data-open="resonance" data-tip="{i18n.t("Resonance – your word flows into the next dreams")}">✎</button>
<dialog id="resonance" class="reso" data-stem="{e(d['id'])}" data-ctx="{e(json.dumps(ctx, ensure_ascii=False))}"><form method="dialog"><button class="x" aria-label="{i18n.t("close")}">×</button></form>
<h2>{i18n.t("Resonance")}</h2>
<div class="seg-pick" data-tip="{i18n.t("what it refers to")}"><button type="button" data-act="0" class="on">{i18n.t("whole dream")}</button>{acts}</div>
<div class="weigh"><button type="button" data-w="stay" class="on" data-tip="{i18n.t("it touched you – returns transformed")}">♥ {i18n.t("stays")}</button>
<button type="button" data-w="fade" data-tip="{i18n.t("it did not matter – may fade")}">☁ {i18n.t("fades")}</button></div>
<div class="tags">{groups}</div>
{mots}
<textarea maxlength="300" placeholder="{i18n.t("what it means to you, what you noticed …")}"></textarea>
<div class="go"><span class="why" data-tip="{i18n.t("Your words go into the dream memory. Before every new dream the interpreter reads it: what stays returns transformed, what fades steps back. Words on the craft carry model, look and LoRA along so it can place them.")}">ⓘ {i18n.t("where this goes")}</span>
<button type="button" class="send">{i18n.t("into the dream memory")}</button></div>
</dialog>"""


def note_change(p: str, body: bytes) -> tuple[int, dict]:
    """A word on a dream, written by the subconscious's own `diary note` – the dream memory stays its file."""
    stem = urllib.parse.unquote(p[len("/api/n/"):])
    d = next((x for x in gather()["dreams"] if x["id"] == stem), None)
    if not d or not d["entry"]:
        return 404, {"error": i18n.t("not in the dream memory")}
    o = json.loads(body or b"{}")
    text = " ".join(str(o.get("text") or "").split())[:400]
    motif = " ".join(str(o.get("motif") or "").split())[:60]
    if not text:
        return 400, {"error": i18n.t("empty")}
    ok, out = run_service("diary", "note", "--motif", motif, *(["--fades"] if o.get("fades") else []), "--", d["entry"], text)
    return (200, {"ok": True}) if ok else (500, {"error": out[-200:] or i18n.t("did not work")})


def detail_page(stem: str) -> str | None:
    data = gather()
    ds = data["dreams"]
    idx = next((i for i, d in enumerate(ds) if d["id"] == stem), None)
    if idx is None:
        return None
    d = ds[idx]
    q = urllib.parse.quote(d["id"])
    near = [x for x in ds if x["planned"] or not d["planned"]]
    j = next(i for i, x in enumerate(near) if x["id"] == d["id"]) if d in near else 0
    newer = near[j - 1] if j > 0 else None
    older = near[j + 1] if j + 1 < len(near) else None

    times = act_times(d)
    bar = "".join(
        f'<button class="seg {way_cls(a["way"])}" style="flex:{t1 - t0:.4f}" data-seek="{t0:.4f}" data-end="{t1:.4f}" '
        f'data-tip="{e(i18n.t("{way} – click: jump there", way=way_name(a["way"])))}">'
        f'<b>{roman(i)}</b></button>'
        for i, (a, (t0, t1)) in enumerate(zip(d["acts"], times)))

    side = []
    if d["story"]:
        side.append(f'<p class="story">{e(d["story"])}</p>')
    if d["symbols"]:
        side.append('<ul class="syms">' + "".join(f'<li data-tip="{i18n.t("symbol – should stay recognisable in the picture")}">{e(s)}</li>'
                                                  for s in d["symbols"]) + "</ul>")
    if d["feeling"]:
        side.append(f'<p class="feel" data-tip="{i18n.t("the dream's feeling")}">♡ {e(d["feeling"])}</p>')
    if d["notes"]:
        side.append('<div class="notes">' + "".join(
            f'<p data-tip="{i18n.t("your note")} · {e((n.get("at") or "")[:16].replace("T", " "))}">✎ {e(n.get("meaning", ""))}</p>'
            for n in d["notes"]) + "</div>")

    def edge(x, cls, key, tip):
        if not x:
            return ""
        xq = urllib.parse.quote(x["id"])
        return (f'<a class="edge {cls}" href="/d/{xq}" data-k="{key}" data-tip="{e(tip)}: {e(x["title"])}">'
                f'<img src="/p/{xq}" alt=""><span>{"‹" if cls == "prev" else "›"}</span></a>')

    thread = "".join(
        f'<a class="bead{" here" if x["id"] == d["id"] else ""}{"" if x["planned"] else " early"}" href="/d/{urllib.parse.quote(x["id"])}" '
        f'style="{palette_css(x) if x["planned"] else ""}" data-tip="{e(x["title"])}{" · " + x["when"].strftime("%d.%m.") if x["when"] else ""}">'
        f'<img src="/f/{urllib.parse.quote(x["id"])}/1" alt="" loading="lazy"></a>'
        for x in reversed(near))
    plan = json.dumps(d["plan"], ensure_ascii=False, indent=1, default=str)
    look = d["look"] or ("dream" if d["planned"] else "early")
    world = " ".join([d["world"], d["element"]]).strip()
    body = f"""<video class="ambient" src="/m/{q}.mp4" muted loop autoplay playsinline aria-hidden="true"></video>
<canvas id="motes" aria-hidden="true"></canvas><div class="lantern" aria-hidden="true"></div>
<a class="home" href="/" data-k="Escape" data-tip="{i18n.t("back to the dream book (Esc)")}">☾</a>
{edge(newer, "prev", "ArrowLeft", i18n.t("newer dream (←)"))}{edge(older, "next", "ArrowRight", i18n.t("older dream (→)"))}
<div class="sheet">
<section class="hero">
<div class="frame"><video id="main" src="/m/{q}.mp4" poster="/p/{q}" autoplay muted loop playsinline controls></video></div>
<div class="bar">{bar}</div>
</section>
<header class="title">
<div class="when">{e(d["when"].strftime("%d.%m.%Y · %H:%M") if d["when"] else "")}{"" if d["planned"] else " · " + i18n.t("early attempt")}</div>
<h1>{e(d["title"])}</h1>
{f'<p class="meaning" data-tip="{i18n.t("the meaning – the dream's one thought")}">' + e(d["meaning"]) + "</p>" if d["meaning"] else ""}
<div class="orn" aria-hidden="true"></div>
</header>
<section class="tale">{"".join(side)}</section>
{recipe(d, ds)}
<section class="making"><h2 data-tip="{i18n.t("step by step: what this dream was made from and with")}">{i18n.t("How it came to be")}</h2>{genesis(d)}
<button class="ib" data-open="plan" data-tip="{i18n.t("the interpreter's full plan")}">{{ }} {i18n.t("Plan")}</button></section>
</div>
<nav class="dreamthread" aria-label="{i18n.t("all dreams")}">{thread}</nav>
<dialog id="plan"><form method="dialog"><button class="x" aria-label="{i18n.t("close")}">×</button></form><pre>{e(plan)}</pre></dialog>
<div class="compass"><span class="pos" data-tip="{i18n.t("place in the thread")}">{len(near) - j} / {len(near)}</span>
<button class="ib rnd" data-k="r" data-tip="{i18n.t("a random dream (R)")}">⚄</button>
<button class="ib trip" data-k="j" data-tip="{i18n.t("dream journey: after two loops on to the next dream (J)")}">⟳</button></div>
{resonance(d)}"""
    return page(d["title"], body, cls=f"leaf look-{e(look)}",
                style=palette_css(d) + f";--n:{len(d['acts']) or 1}", data={"world": world})


# ---------- archetypes: the figures of the dreams (read and changed through the subconscious's own functions) ----------

PIC = re.compile(r"(\d{2}\.jpg|faces/\d{2}\.(?:jpg|png)|signs/[a-z0-9-]{1,40}\.png)")


def sub():
    """The subconscious's module, only for archetypes (imported late: it needs Pillow, never a model)."""
    import sys
    if HERE not in sys.path:
        sys.path.insert(0, HERE)
    import subconscious
    return subconscious


def arche_dir(key: str) -> str:
    if not re.fullmatch(r"[a-z0-9-]{1,40}", key or ""):
        raise ValueError("key")
    return os.path.join(sub_config(), "archetypes", key)


def arche_files(key: str) -> dict:
    out = {"refs": [], "faces": [], "signs": []}
    base = arche_dir(key)
    for sub_, kind in (("", "refs"), ("faces", "faces"), ("signs", "signs")):
        try:
            names = sorted(os.listdir(os.path.join(base, sub_)))
        except OSError:
            continue
        for n in names:
            rel = f"{sub_}/{n}" if sub_ else n
            if PIC.fullmatch(rel):
                out[kind].append(rel)
    return out


def arche_page() -> str:
    data = gather()
    arch = _load(os.path.join(sub_config(), "archetypes.json"), {})
    cards = []
    for key, a in arch.items():
        f = arche_files(key)
        mine = [d for d in data["dreams"] if key in d["figkeys"]]
        waiting = sum(1 for w in data["waiting"] if key in figures_of(w.get("figures"), [w.get("archetype")]))
        k = urllib.parse.quote(key)
        face = f"/ai/{k}/{f['refs'][0]}" if f["refs"] else ""
        orbs = "".join(f'<img src="/f/{urllib.parse.quote(d["id"])}/1" alt="" data-tip="{e(d["title"])}">' for d in mine[:6])
        cards.append(
            f'<a class="soul" href="/a/{k}"><div class="portrait">{f"<img src={json.dumps(face)} alt>" if face else "<span>◐</span>"}</div>'
            f'<h3>{e(a.get("name") or key)}</h3><p>{e((a.get("about") or "")[:150])}…</p>'
            f'<div class="counts"><span data-tip="{i18n.t("reference pictures")}">▣ {len(f["refs"])}</span>'
            f'<span data-tip="{i18n.t("face crops")}">☺ {len(f["faces"])}</span>'
            f'<span data-tip="{i18n.t("dreams with this figure")}">☾ {len(mine)}</span>'
            + (f'<span data-tip="{i18n.t("in waiting dreams")}">⧗ {waiting}</span>' if waiting else "")
            + f'</div><div class="their">{orbs}</div></a>')
    cards.append(f'<button class="soul new" data-open="newsoul" data-tip="{i18n.t("create a new archetype")}"><div class="portrait"><span>+</span></div>'
                 f'<h3>{i18n.t("new")}</h3></button>')
    body = f"""<header><a class="back" href="/" data-tip="{i18n.t("back to the dream book")}">☾</a><h1><span class="t1">{i18n.t("the")}</span> <span class="t2">{i18n.t("Archetypes")}</span></h1></header>
<main class="souls">{"".join(cards)}</main>
<dialog id="newsoul"><form method="dialog"><button class="x" aria-label="{i18n.t("close")}">×</button></form>
<h2>{i18n.t("New archetype")}</h2><form class="edit" data-new>
<label data-tip="{i18n.t("name – the key is made from it too")}">{i18n.t("Name")}<input name="name" maxlength="80" required></label>
<label data-tip="{i18n.t("looks and nature, in English – that is how the interpreter reads it (at most 600 characters)")}">{i18n.t("Description")}<textarea name="about" maxlength="600" rows="6" required></textarea></label>
<label data-tip="{i18n.t("signs that appear in the dream openly, hinted at or not at all (at most 300 characters)")}">{i18n.t("Signs")}<textarea name="signs" maxlength="300" rows="2"></textarea></label>
<button class="ib go">{i18n.t("create")}</button><span class="msg"></span></form></dialog>"""
    return page(i18n.t("Archetypes"), body, cls="book souls-page")


def arche_detail(key: str) -> str | None:
    arch = _load(os.path.join(sub_config(), "archetypes.json"), {})
    if key not in arch:
        return None
    a = arch[key]
    f = arche_files(key)
    data = gather()
    mine = [d for d in data["dreams"] if key in d["figkeys"]]
    waiting = sum(1 for w in data["waiting"] if key in figures_of(w.get("figures"), [w.get("archetype")]))
    k = urllib.parse.quote(key)

    def gallery(kind, files, tip, add_tip, deletable=True):
        pics = "".join(
            f'<figure><img src="/ai/{k}/{rel}" alt="" loading="lazy" data-zoom>'
            + (f'<button class="del" data-del="{e(rel)}" data-tip="{i18n.t("remove")}">×</button>' if deletable else "")
            + "</figure>" for rel in files)
        add = (f'<label class="add" data-tip="{e(add_tip)}">+<input type="file" accept="image/*" multiple data-up="{kind}" hidden></label>'
               if kind else "")
        return f'<section class="gal"><h2 data-tip="{e(tip)}">{e({"refs": i18n.t("Reference pictures"), "faces": i18n.t("Faces"), "": i18n.t("Signs")}[kind])} <small>{len(files)}</small></h2><div class="pics">{pics}{add}</div></section>'

    dreams = "".join(f'<a href="/d/{urllib.parse.quote(d["id"])}" data-tip="{e(d["title"])}"><img src="/f/{urllib.parse.quote(d["id"])}/1" alt=""></a>'
                     for d in mine)
    name = e(a.get("name") or key)
    body = f"""<header><a class="back" href="/a" data-tip="{i18n.t("all archetypes")}">✧</a><h1><span class="t2">{name}</span></h1></header>
<main class="soulpage" data-key="{e(key)}">
<form class="edit" data-key="{e(key)}">
<label data-tip="{e(i18n.t("the name as pages show it (the key “{key}” stays)", key=key))}">{i18n.t("Name")}<input name="name" maxlength="80" value="{e(a.get("name", ""))}"></label>
<label data-tip="{i18n.t("looks and nature, in English – that is how the interpreter reads it")}">{i18n.t("Description")} <small class="cnt"></small><textarea name="about" maxlength="600" rows="9">{e(a.get("about", ""))}</textarea></label>
<label data-tip="{i18n.t("signs that appear in the dream openly, hinted at or not at all")}">{i18n.t("Signs")} <small class="cnt"></small><textarea name="signs" maxlength="300" rows="3">{e(a.get("signs", ""))}</textarea></label>
<div class="row"><button class="ib go" data-tip="{i18n.t("save – the next planned dream reads it")}">{i18n.t("save")}</button><span class="msg"></span>
<button type="button" class="ib danger" data-open="kill" data-tip="{i18n.t("delete the archetype with all its pictures")}">{i18n.t("delete")}</button></div>
</form>
{gallery("refs", f["refs"], i18n.t("pictures the figure is painted from – mixed anew for every dream (at most 12)"), i18n.t("add pictures (stored without location data)"))}
{gallery("faces", f["faces"], i18n.t("close crops of the head – the face adapter learns from them (at most 12)"), i18n.t("add face crops – a picture that already shows only the face"))}
{gallery("", f["signs"], i18n.t("pictures of the signs"), "", deletable=False) if f["signs"] else ""}
<section class="gal"><h2 data-tip="{i18n.t("dreams with this figure")}">{i18n.t("Dreams")} <small>{len(mine)}</small></h2><div class="pics dreams">{dreams or "<em>" + i18n.t("none yet") + "</em>"}</div></section>
</main>
<dialog id="kill"><form method="dialog"><button class="x" aria-label="{i18n.t("close")}">×</button></form>
<h2>{i18n.t("Delete {name}?", name=name)}</h2><p>{i18n.t("The description, {refs} reference pictures and {faces} faces are lost.", refs=len(f["refs"]), faces=len(f["faces"]))}
{"<br><b>" + i18n.t("{n} waiting dreams plan with this figure.", n=waiting) + "</b>" if waiting else ""}</p>
<div class="row"><form method="dialog"><button class="ib">{i18n.t("keep")}</button></form><button class="ib danger" data-kill="{e(key)}">{i18n.t("delete for good")}</button></div></dialog>
<dialog id="zoom" class="zoom"><form method="dialog"><button class="x" aria-label="{i18n.t("close")}">×</button></form><img alt=""></dialog>"""
    return page(a.get("name") or key, body, cls="book soul-page")


def arche_change(path: str, body: bytes, ctype: str) -> tuple[int, dict]:
    """Every change of an archetype, through the subconscious's functions. Returns (status, answer)."""
    s = sub()
    m = re.fullmatch(r"/api/a(?:/([a-z0-9-]{1,40}))?/(new|save|pic|face|del|kill)", path)
    if not m:
        return 404, {"error": "unknown"}
    key, what = m.group(1), m.group(2)
    if what == "new":
        j = json.loads(body or b"{}")
        if s.slug(j.get("name", "")) in s.archetypes():
            return 409, {"error": i18n.t("That name already exists.")}
        return 200, {"key": s.add_archetype(j.get("name", ""), j.get("about", ""), signs=j.get("signs", ""))}
    all_ = s.archetypes()
    if key not in all_:
        return 404, {"error": i18n.t("no archetype")}
    if what == "save":
        j = json.loads(body or b"{}")
        name, about, signs = (j.get(x, "").strip() for x in ("name", "about", "signs"))
        if not name or not about:
            return 400, {"error": i18n.t("Name and description are missing.")}
        all_[key] = {**all_[key], "name": name[:80], "about": about[:600]}
        if signs:
            all_[key]["signs"] = signs[:300]
        else:
            all_[key].pop("signs", None)
        s._write(os.path.join(s.config_dir(), "archetypes.json"), all_)
        return 200, {"ok": True}
    if what in ("pic", "face"):
        if not ctype.startswith("image/"):
            return 400, {"error": i18n.t("not a picture")}
        from PIL import Image
        import io
        img = Image.open(io.BytesIO(body))
        n = s.add_archetype_picture(key, img) if what == "pic" else s.add_face(key, img)
        return 200, {"count": n}
    if what == "del":
        rel = json.loads(body or b"{}").get("file", "")
        if not PIC.fullmatch(rel) or rel.startswith("signs/"):
            return 400, {"error": i18n.t("not allowed")}
        os.remove(os.path.join(arche_dir(key), rel))
        return 200, {"ok": True}
    if what == "kill":
        return 200, {"ok": s.remove_archetype(key)}
    return 404, {"error": "unknown"}


# ---------- the waiting dreams: changed only through the running service's own command ----------

def service_cmd() -> tuple[list, dict]:
    """The subconscious's own command beside this file (the service starts the book, so it is the very code that makes
    the dreams) and the service's environment; DREAM_SERVICE_CMD may name another (tests)."""
    cmd = os.environ.get("DREAM_SERVICE_CMD") or os.path.join(HERE, "dream-subconscious")
    return [cmd], dict(os.environ)


def run_service(*args, timeout: int = 90) -> tuple[bool, str]:
    cmd, env = service_cmd()
    try:
        r = subprocess.run([*cmd, *args], env=env, capture_output=True, text=True, timeout=timeout, check=False)
    except (OSError, subprocess.TimeoutExpired) as ex:
        return False, str(ex)
    return r.returncode == 0, (r.stdout + r.stderr).strip()[-400:]


_planning: dict = {"proc": None, "started": 0.0}


def planning() -> bool:
    """A dream is being planned – by this page, or by the service's own `dream` (also after a restart of the book)."""
    p = _planning["proc"]
    if p is not None and p.poll() is None:
        return True
    try:
        out = subprocess.run(["pgrep", "-f", "subconscious.py dream"], capture_output=True, text=True, timeout=5).stdout.split()
    except (OSError, subprocess.TimeoutExpired):
        return False
    if out and not _planning["started"]:
        _planning["started"] = dt.datetime.now().timestamp()
    return bool(out)


def plan_now() -> bool:
    """One dream planned from the pending impressions and the memory (the service's `dream`: Claude, no GPU)."""
    if planning():
        return False
    cmd, env = service_cmd()
    os.makedirs(os.path.join(paths.state_dir(), "dreambook"), exist_ok=True)
    log = open(os.path.join(paths.state_dir(), "dreambook", "plan.log"), "a")
    _planning["proc"] = subprocess.Popen(["nice", "-n", "10", *cmd, "dream"], env=env, stdout=log, stderr=log,
                                         start_new_session=True)
    _planning["started"] = dt.datetime.now().timestamp()
    return True


SID = re.compile(r"[0-9a-f]{6,16}")


def scene_picture(sid: str) -> str | None:
    """The start picture of a waiting dream, else its latest variant – once the service painted one."""
    if not SID.fullmatch(sid or ""):
        return None
    folder = os.path.join(sub_state(), "scenes", sid)
    try:
        names = os.listdir(folder)
    except OSError:
        return None
    if "start.png" in names:
        return os.path.join(folder, "start.png")
    var = sorted((n for n in names if re.fullmatch(r"(variant-\d+-\d+|shot-act\d+)\.png", n)),
                 key=lambda n: os.path.getmtime(os.path.join(folder, n)))
    return os.path.join(folder, var[-1]) if var else None


def estimates() -> dict:
    try:
        return {r["id"]: r["estimate_min"] for r in sub().plan()["scenes"]}
    except Exception:  # noqa: BLE001 - an estimate is a nicety
        return {}


def queue_page() -> str:
    data = gather()
    queue = _load(os.path.join(sub_state(), "queue.json"), [])
    diary = os.path.join(sub_config(), "diary")
    imps = {i.get("id"): i for i in _load(os.path.join(diary, "impressions.json"), [])}
    readings = {r.get("id"): r for r in _load(os.path.join(diary, "readings.json"), [])}
    by_scene = {r.get("scene"): r for r in readings.values() if r.get("scene")}
    arch = _load(os.path.join(sub_config(), "archetypes.json"), {})
    est = estimates()
    st = data["status"]
    sc = st.get("scene") or {}
    cloud = _load(os.path.join(sub_state(), "cloud", "status.json"), {})
    waiting = [q for q in queue if isinstance(q, dict) and q.get("state") in ("waiting", "failed")]
    pos = {q["id"]: i + 1 for i, q in enumerate(q for q in queue if isinstance(q, dict) and q.get("state") == "waiting")}

    def card(q: dict) -> str:
        sid = q["id"]
        r = readings.get(q.get("reading") or "") or by_scene.get(sid) or {}
        texts = [imps[i]["text"] for i in (q.get("impressions") or r.get("impressions") or []) if i in imps and imps[i].get("text")]
        if not texts and q.get("influence"):
            texts = [q["influence"] if isinstance(q["influence"], str) else q["influence"].get("text", "")]
        figs = [arch.get(f, {}).get("name", f) for f in figures_of(q.get("figures"), [q.get("archetype")])]
        acts = acts_of(q, {})
        total = sum(a["len"] for a in acts) or 1
        bar = "".join(f'<i class="{way_cls(a["way"])}" style="flex:{a["len"] / total:.3f}" '
                      f'data-tip="{e(WAYS_TIP[a["way"]]() if a["way"] in WAYS_TIP else a["way"])}&#10;&#10;{e(a["prompt"])}"></i>' for a in acts)
        now = sc.get("id") == sid and st.get("worker") == "running"
        pic = scene_picture(sid)
        where = q.get("where") or "mac"
        still_here = where == "runpod" and not q.get("still")
        badges_ = []
        if q.get("look"):
            badges_.append(f'<span class="g" data-tip="{e(i18n.t("Look: {look}", look=look_name(q["look"])))}">◇ {e(look_name(q["look"]))}</span>')
        if q.get("palette"):
            badges_.append(swatch(q["palette"]))
        for f in figs:
            badges_.append(f'<span class="g" data-tip="{i18n.t("Archetype")}">◐ {e(f)}</span>')
        if q.get("model") == "zimage":
            badges_.append(f'<span class="g" data-tip="{i18n.t("new pictures by Z-Image")}">ℤ</span>')
        if q.get("lora"):
            badges_.append(f'<span class="g" data-tip="{i18n.t("Style LoRA")}">✦ {e(q["lora"])}</span>')
        if sid in est:
            badges_.append(f'<span class="g" data-tip="{i18n.t("estimated computing time on the Mac")}">⧗ {est[sid]} min</span>')
        if still_here:
            badges_.append(f'<span class="g" data-tip="{i18n.t("the Mac paints the start picture first, then RunPod the video")}">⌂→☁</span>')
        detail = {"title": q.get("title", ""), "meaning": q.get("meaning", ""), "story": q.get("story") or r.get("story", ""),
                  "reading": r.get("meaning", ""), "impressions": texts, "symbols": q.get("symbols") or [],
                  "feeling": q.get("feeling", ""), "start": q.get("start", ""), "acts": [a["prompt"] for a in acts],
                  "error": q.get("error", "")}
        return (
            f'<article class="wait{" now" if now else ""}{" failed" if q.get("state") == "failed" else ""}" data-id="{sid}" '
            f'data-detail="{e(json.dumps(detail, ensure_ascii=False))}">'
            f'<div class="seedpic">{f"<img src=/qs/{sid} alt>" if pic else "<span>◌</span>"}'
            + (f'<span class="ring" style="--p:{int(100 * float(sc.get("progress") or 0))}" data-tip="{i18n.t("being made right now")}">'
               f'</span>' if now else "")
            + f'</div><div class="wbody"><h3>{e(q.get("title", ""))}</h3>'
            + (f'<p>{e(q.get("meaning", ""))}</p>' if q.get("meaning") else "")
            + "".join(f'<q class="imp" data-tip="{i18n.t("impression")}">{e(t)}</q>' for t in texts[:2])
            + f'<div class="wacts">{bar}</div><div class="glyphs">{"".join(badges_)}</div></div>'
            f'<div class="tools">'
            + (f'<button data-act="retry" data-tip="{i18n.t("try again")}{": " + e(q.get("error", "")) if q.get("error") else ""}">↻</button>'
               if q.get("state") == "failed" else
               f'<button data-act="up" data-tip="{i18n.t("earlier")}"{" disabled" if pos.get(sid) == 1 else ""}>↑</button>'
               f'<button data-act="down" data-tip="{i18n.t("later")}">↓</button>')
            + (f'<button data-act="place-runpod" data-tip="{i18n.t("compute on RunPod (video in the cloud)")}">☁</button>'
               if where == "mac" else f'<button data-act="place-mac" data-tip="{i18n.t("compute here on the Mac")}">⌂</button>')
            + f'<button data-act="remove" class="danger" data-tip="{i18n.t("take out of the queue")}">×</button></div></article>')

    mac = [card(q) for q in waiting if (q.get("where") or "mac") == "mac"]
    pod = [card(q) for q in waiting if q.get("where") == "runpod"]
    pend = [i for i in imps.values() if not i.get("reading")]
    month = _load(os.path.join(sub_state(), "cloud", "ledger.json"), {}).get(dt.date.today().strftime("%Y-%m"), 0)
    cstate = cloud.get("state", "idle")
    cloud_tip = {"done": lambda: i18n.t("last run finished"), "idle": lambda: i18n.t("no run"),
                 "running": lambda: i18n.t("running now")}.get(cstate, lambda: cstate)()
    cloud_line = (f'<span class="lane-st" data-tip="{e(i18n.t("RunPod: {state} · last run {made}/{scenes} dreams, {spent} $ of {cap} $ · this month {month} $", state=cloud_tip, made=cloud.get("made", 0), scenes=cloud.get("scenes", 0), spent=cloud.get("spent", 0), cap=cloud.get("cap", "?"), month=month))}">'
                  f'{"◉" if cstate == "running" else "○"} {e(cloud_tip)}</span>')
    mac_tip = (i18n.t("computing") if st.get("why") in ("working", "now") else st.get("why") or "") if st else ""
    mac_line = (f'<span class="lane-st" data-tip="{e(i18n.t("service on the Mac: {why}", why=st.get("why", "?")))}">'
                f'{"◉" if st.get("worker") == "running" else "○"} {e(mac_tip)}</span>')
    kinds = {"feeling": ("♡", lambda: i18n.t("Feeling")), "scene": ("▭", lambda: i18n.t("Scene")), "dynamic": ("∿", lambda: i18n.t("Dynamic"))}
    imp_list = "".join(
        f'<div class="pimp{" ai" if i.get("ai") else ""}" data-iid="{e(i.get("id", ""))}">'
        + (f'<img src="/ip/{e(i["picture"])}" alt="" data-tip="{i18n.t("your AI picture – it becomes the start picture") if i.get("ai") else i18n.t("your picture – the dream paints it anew, it is never shown")}">'
           if re.fullmatch(r"[0-9a-f]{12}", str(i.get("picture") or "")) else "")
        + (f'<span class="k" data-tip="{kinds[i["kind"]][1]()}">{kinds[i["kind"]][0]}</span>' if i.get("kind") in kinds else "")
        + f'<q class="imp">{e(i.get("text", ""))}</q>'
        + f'<button class="x-imp" data-tip="{i18n.t("delete impression")}">×</button></div>'
        for i in pend)
    since = int((dt.datetime.now().timestamp() - _planning["started"]) / 60) if planning() else 0
    plan_btn = (f'<button class="ib go" data-plan {"disabled" if planning() else ""} '
                f'data-tip="{i18n.t("The interpreter reads the new impressions and plans a dream from them (Claude, no GPU). It joins the queue on the Mac.")}">'
                f'{i18n.t("planning for {n} min …", n=since) if planning() else "☾ " + i18n.t("plan a dream")}</button>')
    body = f"""<header><a class="back" href="/" data-tip="{i18n.t("back to the dream book")}">☾</a><h1><span class="t1">{i18n.t("the")}</span> <span class="t2">{i18n.t("Queue")}</span></h1>
<span class="count" data-tip="{i18n.t("waiting dreams")}">{len(waiting)}</span></header>
<main class="queuepage">
<section class="pending"><h2 data-tip="{i18n.t("impressions no dream has read yet")}">{i18n.t("New impressions")} <small>{len(pend)}</small></h2>
<div class="imps">{imp_list or "<em>" + i18n.t("none – the next dream comes from the memory") + "</em>"}</div>
<div class="prow"><button class="ib add-imp" data-open="newimp" data-tip="{i18n.t("an impression of the day: a feeling, a scene, a motion – with a picture if you like")}">＋ {i18n.t("Impression")}</button>{plan_btn}</div><span class="msg"></span></section>
<div class="lanes">
<section class="lane" data-lane="mac"><h2><span data-tip="{i18n.t("here on the Mac – when it is free, on power and nobody needs it")}">⌂ Mac</span> {mac_line}</h2>{"".join(mac) or "<em>" + i18n.t("empty") + "</em>"}</section>
<section class="lane" data-lane="runpod"><h2><span data-tip="{i18n.t("RunPod – the video in the cloud; a run starts only with your word and a cost cap")}">☁ RunPod</span> {cloud_line}</h2>{"".join(pod) or "<em>" + i18n.t("empty") + "</em>"}</section>
</div></main>
<dialog id="wdetail" class="wdetail"><form method="dialog"><button class="x" aria-label="{i18n.t("close")}">×</button></form><div class="wd"></div></dialog>
<dialog id="newimp" class="newimp"><form method="dialog"><button class="x" aria-label="{i18n.t("close")}">×</button></form>
<h2>{i18n.t("New impression")}</h2>
<div class="kinds" data-tip="{i18n.t("what kind of impression – helps the interpreter read it")}"><button type="button" data-kind="" class="on">{i18n.t("free")}</button>
<button type="button" data-kind="feeling">♡ {i18n.t("Feeling")}</button><button type="button" data-kind="scene">▭ {i18n.t("Scene")}</button><button type="button" data-kind="dynamic">∿ {i18n.t("Dynamic")}</button></div>
<textarea maxlength="1200" placeholder="{i18n.t("what you came across today …")}"></textarea>
<label class="drop-pic" data-tip="{i18n.t("Drag a picture in, paste it or click. It is stored privately without metadata. The dream paints it anew along its outlines – it is never shown.")}">
<input type="file" accept="image/*" hidden><img alt="" hidden><span>◌ {i18n.t("a picture with it (optional)")}</span></label>
<label class="ai-pic" hidden data-tip="{i18n.t("An AI picture without a real person: the dream may begin with it as its start picture instead of painting it anew.")}"><input type="checkbox"> ✦ {i18n.t("AI-generated picture, no real person")}</label>
<div class="go"><span class="why" data-tip="{i18n.t("The impression waits until the interpreter reads it together with the others. With “☾ plan a dream” that happens at once; the Mac then paints the start picture as soon as it is free.")}">ⓘ {i18n.t("what happens then")}</span>
<button type="button" class="send">{i18n.t("keep")}</button></div></dialog>
<dialog id="wremove"><form method="dialog"><button class="x" aria-label="{i18n.t("close")}">×</button></form><h2>{i18n.t("Take it out of the queue?")}</h2>
<p class="wr"></p><div class="row"><form method="dialog"><button class="ib">{i18n.t("keep")}</button></form><button class="ib danger" data-remove>{i18n.t("take out")}</button></div></dialog>"""
    return page(i18n.t("Queue"), body, cls="book queue-page", reload_on=version() + ("p" if planning() else ""))


def impression_change(path: str, body: bytes) -> tuple[int, dict]:
    """A new impression (text, kind, maybe a picture) or one taken back – through the subconscious's own command,
    which copies the picture without EXIF into the config folder; the temporary copy here is gone at once."""
    m = re.fullmatch(r"/api/i/([0-9a-f]{8})/remove", path)
    if m:
        ok, out = run_service("impression", "remove", m.group(1))
        return (200, {"ok": True}) if ok else (400, {"error": out or i18n.t("did not work")})
    if path != "/api/i/add":
        return 404, {"error": "unknown"}
    o = json.loads(body or b"{}")
    text = str(o.get("text") or "").strip()[:1200]
    kind = o.get("kind") if o.get("kind") in ("feeling", "scene", "dynamic") else ""
    pic = str(o.get("picture") or "")
    tmp = ""
    try:
        if pic:
            mm = re.fullmatch(r"data:image/[a-z+.-]+;base64,([A-Za-z0-9+/=]+)", pic)
            if not mm:
                return 400, {"error": i18n.t("not a picture")}
            import base64
            import tempfile
            os.makedirs(os.path.join(paths.state_dir(), "dreambook"), exist_ok=True)
            fd, tmp = tempfile.mkstemp(suffix=".img", dir=os.path.join(paths.state_dir(), "dreambook"))
            with os.fdopen(fd, "wb") as f:
                f.write(base64.b64decode(mm.group(1)))
        if not text and not tmp:
            return 400, {"error": i18n.t("empty")}
        args = (["impression", "add"] + (["--kind", kind] if kind else []) + (["--picture", tmp] if tmp else [])
                + (["--ai"] if tmp and o.get("ai") else []) + ["--", text])
        ok, out = run_service(*args)
    finally:
        if tmp:
            with contextlib.suppress(OSError):
                os.remove(tmp)
    return (200, {"ok": True}) if ok else (400, {"error": out[-200:] or i18n.t("did not work")})


def queue_change(path: str) -> tuple[int, dict]:
    if path == "/api/q/plan":
        return (200, {"ok": True}) if plan_now() else (409, {"error": i18n.t("already planning")})
    m = re.fullmatch(r"/api/q/([0-9a-f]{6,16})/(up|down|place-mac|place-runpod|remove|retry)", path)
    if not m:
        return 404, {"error": "unknown"}
    sid, what = m.groups()
    queue = _load(os.path.join(sub_state(), "queue.json"), [])
    waiting = [q["id"] for q in queue if isinstance(q, dict) and q.get("state") == "waiting"]
    if what in ("up", "down"):
        if sid not in waiting:
            return 400, {"error": i18n.t("not waiting")}
        at = waiting.index(sid) + 1 + (-1 if what == "up" else 1)
        ok, out = run_service("move", sid, str(max(1, min(at, len(waiting)))))
    elif what.startswith("place-"):
        ok, out = run_service("place", sid, what[6:])
    else:
        ok, out = run_service(what, sid)
    return (200, {"ok": True}) if ok else (400, {"error": out or i18n.t("did not work")})


# ---------- server ----------

class Handler(BaseHTTPRequestHandler):
    server_version = "dreambook"

    def log_message(self, *a):
        pass

    def _send(self, code: int, body: bytes, ctype: str, extra: dict | None = None):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def _file(self, path: str, ctype: str):
        size = os.path.getsize(path)
        start, end = 0, size - 1
        rng = re.match(r"bytes=(\d*)-(\d*)", self.headers.get("Range", ""))
        code = 200
        if rng and (rng.group(1) or rng.group(2)):
            if rng.group(1):
                start = int(rng.group(1))
                end = int(rng.group(2)) if rng.group(2) else size - 1
            else:
                start = max(0, size - int(rng.group(2)))
            end = min(end, size - 1)
            if start > end:
                self.send_response(416)
                self.send_header("Content-Range", f"bytes */{size}")
                self.end_headers()
                return
            code = 206
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(end - start + 1))
        self.send_header("Cache-Control", "private, max-age=300")
        if code == 206:
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.end_headers()
        if self.command == "HEAD":
            return
        with open(path, "rb") as f:
            f.seek(start)
            left = end - start + 1
            try:
                while left > 0:
                    chunk = f.read(min(1 << 16, left))
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    left -= len(chunk)
            except (BrokenPipeError, ConnectionResetError):
                pass

    def do_HEAD(self):
        self.do_GET()

    def _lang(self):
        """The page's language: the cookie Dream's own pages set ("dream-lang"), else the service's."""
        m = re.search(r"(?:^|;\s*)dream-lang=(\w+)", self.headers.get("Cookie", ""))
        i18n.current.set(i18n.from_cookie(m.group(1) if m else None))

    def do_GET(self):
        self._lang()
        p = urllib.parse.unquote(urllib.parse.urlparse(self.path).path)
        html_t = "text/html; charset=utf-8"
        if p in ("/", "/index.html"):
            return self._send(200, index_page().encode(), html_t)
        if p == "/warm":
            if "again" in urllib.parse.urlparse(self.path).query and not WARM["running"]:
                threading.Thread(target=warm_up, daemon=True).start()
                WARM["running"] = True
            return self._send(200, json.dumps(WARM).encode(), "application/json")
        if p == "/v":
            return self._send(200, version().encode(), "text/plain")
        if p.startswith("/s/") and p[3:] in ("book.css", "book.js"):
            f = os.path.join(HERE, "static", "dreambook", p[3:])
            return self._file(f, "text/css" if f.endswith(".css") else "text/javascript")
        if p in ("/q", "/q/"):
            return self._send(200, queue_page().encode(), html_t)
        m = re.fullmatch(r"/ip/([0-9a-f]{12})", p)
        if m:  # a pending impression's picture, only here on this Mac
            f = os.path.join(sub_config(), "influences", m.group(1) + ".jpg")
            if os.path.isfile(f):
                return self._file(f, "image/jpeg")
        m = re.fullmatch(r"/qs/([0-9a-f]{6,16})", p)
        if m:
            f = scene_picture(m.group(1))
            if f:
                return self._file(f, "image/png")
        if p in ("/a", "/a/"):
            return self._send(200, arche_page().encode(), html_t)
        m = re.fullmatch(r"/a/([a-z0-9-]{1,40})", p)
        if m:
            out = arche_detail(m.group(1))
            return self._send(200, out.encode(), html_t) if out else self._send(404, b"not found", "text/plain")
        m = re.fullmatch(r"/ai/([a-z0-9-]{1,40})/(.+)", p)
        if m and PIC.fullmatch(m.group(2)):
            f = os.path.join(arche_dir(m.group(1)), m.group(2))
            if os.path.isfile(f):
                return self._file(f, "image/png" if f.endswith(".png") else "image/jpeg")
        m = re.fullmatch(r"/d/([^/]+)", p)
        if m:
            out = detail_page(m.group(1))
            return self._send(200, out.encode(), html_t) if out else self._send(404, b"not found", "text/plain")
        m = re.fullmatch(r"/m/([^/]+)\.mp4", p)
        if m and self._known(m.group(1)):
            return self._file(os.path.join(library_dir(), m.group(1) + ".mp4"), "video/mp4")
        m = re.fullmatch(r"/fa/([^/]+)/(\d{1,4})", p)
        if m and self._known(m.group(1)):
            f = frame_at(m.group(1), int(m.group(2)))
            if f:
                return self._file(f, "image/jpeg")
        m = re.fullmatch(r"/f/([^/]+)/(\d)", p)
        if m and self._known(m.group(1)):
            f = frame_for(m.group(1), int(m.group(2)))
            if f:
                return self._file(f, "image/jpeg")
        m = re.fullmatch(r"/p/([^/]+)", p)
        if m and self._known(m.group(1)):
            f = poster_for(m.group(1))
            if f:
                return self._file(f, "image/jpeg")
        self._send(404, b"not found", "text/plain")

    def do_POST(self):
        """Changes come only from this page on this Mac: same origin, a header no form can send, a size limit."""
        self._lang()
        p = urllib.parse.urlparse(self.path).path
        host = self.headers.get("Host", "")
        origin = self.headers.get("Origin", "")
        if (not p.startswith("/api/") or self.headers.get("X-Dreambook") != "1"
                or origin not in (f"http://{host}",) or host.split(":")[0] not in ("127.0.0.1", "localhost")):
            return self._send(403, json.dumps({"error": i18n.t("not allowed")}).encode(), "application/json")
        n = int(self.headers.get("Content-Length") or 0)
        if n > 30 * 1024 * 1024:
            return self._send(413, json.dumps({"error": i18n.t("too large")}).encode(), "application/json")
        body = self.rfile.read(n)
        try:
            code, out = (queue_change(p) if p.startswith("/api/q/") else note_change(p, body) if p.startswith("/api/n/")
                         else impression_change(p, body) if p.startswith("/api/i/")
                         else arche_change(p, body, self.headers.get("Content-Type", "")))
        except (ValueError, OSError) as ex:
            code, out = 400, {"error": i18n.t("full") if str(ex) == "full" else i18n.t("did not work")}
        except Exception:  # noqa: BLE001 - a broken picture must not stop the page
            code, out = 400, {"error": i18n.t("did not work")}
        self._send(code, json.dumps(out).encode(), "application/json")

    @staticmethod
    def _known(stem: str) -> bool:
        """Only clips of the library, never a path."""
        return ("/" not in stem and not stem.startswith(".")
                and os.path.isfile(os.path.join(library_dir(), stem + ".mp4")))


def main():
    ap = argparse.ArgumentParser(description="the dream book: every dream on a private page")
    ap.add_argument("--port", type=int, default=int(os.environ.get("DREAM_BOOK_PORT") or 8795))
    a = ap.parse_args()
    threading.Thread(target=warm_up, daemon=True).start()
    srv = ThreadingHTTPServer(("127.0.0.1", a.port), Handler)
    print(f"dream book on http://127.0.0.1:{a.port}", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
