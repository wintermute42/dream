"""#299: the show log and the review after the gig. While Dream plays (the switch `showlog`, on by default), it keeps a
lean log of the night – once a minute what played (prompt, world, effects, transformation, the input), the room's
numbers (the music's tempo, energy and section, the movement's energy) and the pictures per second; at once what went
wrong (the stage gone, no pictures, Claude unreachable, the cloud lost) and when it was well again – and every few
minutes a still of the AI's output, only while the AI dreams from itself (with a camera, a picture or a clip as input
an AI picture can carry a person; never a camera's picture). A night runs from noon to noon.

"✨ Review" (the panel) lets Claude (the write tier, Opus) read the log and a few stills and write one page: what ran
when, which moments carried, what got stuck, what to do next time – in the stage's language. Everything stays in the
state folder (showlog/<night>/), at most KEEP_NIGHTS nights; the panel deletes a night. Only this Mac and Dream
Control see it: the routes are Control-only (rights.CONTROL_ONLY), the status goes to control roles only.

Routes: GET /showlog/{night} (the review as a page), GET /showlog/{night}/still/{name} (a still)."""
import asyncio
import contextlib
import html
import io
import json
import os
import re
import shutil
import time

from fastapi.responses import FileResponse, HTMLResponse, JSONResponse

import claude
import dramaturgy
import hub
import i18n
import outbox
import output
import paths
import rights
import sense
from web import app

NOTE_SECS = 60.0              # a line of the log this often
STILL_SECS = 300.0            # a still this often
STILL_SIDE = 512              # the longer side of a still, in pixels
FRESH = 15.0                  # a picture older than this is no still of now
NO_PICTURES_SECS = 30.0       # this long without pictures while Dream runs: "no pictures"
KEEP_NIGHTS = 14
REVIEW_STILLS = 8             # stills Claude sees for the review
NIGHT = re.compile(r"\d{8}")
STILL = re.compile(r"\d{6}\.jpg")

# what runs now: the last line and still, what is wrong (event → since), the review being written
now: dict = {"note_at": 0.0, "still_at": 0.0, "wrong": {}, "zero_fps_since": None, "st": "idle", "night": "",
             "error": ""}


def root() -> str:
    return os.path.join(paths.state_dir(), "showlog")


def night_of(t: float) -> str:
    """The night a moment belongs to: from noon to noon (01:30 belongs to the evening before)."""
    return time.strftime("%Y%m%d", time.localtime(t - 12 * 3600))


def folder(night: str) -> str:
    if not NIGHT.fullmatch(night or ""):
        raise ValueError(night)
    return os.path.join(root(), night)


def _write(night: str, rec: dict) -> None:
    d = folder(night)
    os.makedirs(os.path.join(d, "stills"), mode=0o700, exist_ok=True)
    with open(os.path.join(d, "log.jsonl"), "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def note(t: float) -> dict:
    """One line of the log: what played and the room's numbers – numbers and the prompt, nothing of a person."""
    s, room = hub.state, sense.now()
    m, mv = room["music"] or {}, room["movement"] or {}
    return {"t": round(t), "prompt": str(s.get("prompt", ""))[:200], "world": s.get("world"), "fx": s.get("fx"),
            "strength": s.get("strength"), "mode": s.get("mode"), "backend": s.get("backend"),
            "fps": round(float(hub.live.get("fps") or 0), 1), "bpm": m.get("bpm"), "music": m.get("energy"),
            "section": m.get("section"), "move": mv.get("energy"), "night_act": None}


def troubles(t: float) -> dict:
    """What is wrong now (event → True)."""
    s = hub.state
    stages = sum(1 for k in list(hub.clients.values()) if k == "stage")
    fps = float(hub.live.get("fps") or 0)
    if fps > 0 or not stages:
        now["zero_fps_since"] = None
    elif now["zero_fps_since"] is None:
        now["zero_fps_since"] = t
    out = {"stage_gone": not stages,
           "no_pictures": now["zero_fps_since"] is not None and t - now["zero_fps_since"] >= NO_PICTURES_SECS,
           "claude": s.get("claude") and claude.status["st"] in ("offline", "noauth", "budget", "error")}
    if s.get("backend") == "cloud":
        out["cloud"] = not s.get("cloud_bridge", True) and fps <= 0
    return {k: v for k, v in out.items() if v}


def still(frame: bytes) -> bytes:
    from PIL import Image
    img = Image.open(io.BytesIO(frame)).convert("RGB")
    img.thumbnail((STILL_SIDE, STILL_SIDE))
    b = io.BytesIO()
    img.save(b, "JPEG", quality=82)
    return b.getvalue()


def tick(t: float | None = None) -> None:
    """One look: a line, a trouble begun or ended, a still – only while Dream plays."""
    s = hub.state
    if not s.get("showlog", True) or not s.get("running", True):
        return
    t = time.time() if t is None else t
    night = night_of(t)
    wrong = troubles(t)
    if not wrong.get("stage_gone") or now["note_at"]:   # a night begins with a stage
        for ev in wrong.keys() - now["wrong"].keys():
            _write(night, {"t": round(t), "event": ev})
            now["wrong"][ev] = t
        for ev in now["wrong"].keys() - wrong.keys():
            _write(night, {"t": round(t), "event": ev, "end": True, "secs": round(t - now["wrong"].pop(ev))})
    if wrong.get("stage_gone"):
        return
    if t - now["note_at"] >= NOTE_SECS:
        now["note_at"] = t
        rec = note(t)
        n = dramaturgy.night
        with contextlib.suppress(IndexError, KeyError, TypeError):
            if s.get("night") and n["plan"] and n["idx"] >= 0:
                rec["night_act"] = n["plan"]["acts"][n["idx"]]["name"][:60]
        _write(night, rec)
    frame, ft = output.shown.get("frame"), output.shown.get("t", 0.0)
    if (s.get("mode") == "dream" and frame and t - ft <= FRESH and t - now["still_at"] >= STILL_SECS):
        now["still_at"] = t
        try:
            data = still(frame)
        except Exception:  # noqa: BLE001 - not a picture: no still
            return
        path = os.path.join(folder(night), "stills", time.strftime("%H%M%S", time.localtime(t)) + ".jpg")
        with open(path, "wb") as f:
            f.write(data)
        os.chmod(path, 0o600)


def nights() -> list:
    """The nights kept, newest first: {night, notes, stills, review}."""
    out = []
    with contextlib.suppress(OSError):
        for n in sorted(os.listdir(root()), reverse=True):
            if not NIGHT.fullmatch(n):
                continue
            d = folder(n)
            notes = 0
            with contextlib.suppress(OSError), open(os.path.join(d, "log.jsonl"), encoding="utf-8") as f:
                notes = sum(1 for line in f if '"prompt"' in line)
            stills = len([x for x in os.listdir(os.path.join(d, "stills")) if STILL.fullmatch(x)]) \
                if os.path.isdir(os.path.join(d, "stills")) else 0
            out.append({"night": n, "notes": notes, "stills": stills,
                        "review": os.path.exists(os.path.join(d, "review.md"))})
    return out


def tidy() -> None:
    """At most KEEP_NIGHTS nights: the oldest go."""
    for n in nights()[KEEP_NIGHTS:]:
        shutil.rmtree(folder(n["night"]), ignore_errors=True)


def msg() -> dict:
    return {"showlog": {"nights": nights(), "st": now["st"], "night": now["night"], "error": now["error"],
                        "tonight": night_of(time.time())}}


def tell() -> None:
    """To this Mac and Dream Control only."""
    text = json.dumps(msg(), ensure_ascii=False)
    for c in list(hub.clients):
        if rights.can(hub.roles.get(c), "control") and not rights.can(hub.roles.get(c), "eyes_only"):
            outbox.post(c, text)


def delete(night: str) -> None:
    try:
        shutil.rmtree(folder(night), ignore_errors=True)
    except ValueError:
        return
    tell()


# ---------- the review ----------
def _lang() -> str:
    return "German" if i18n.fallback["lang"] == "de" else "English"


SYSTEM = """You write the review of one night of live visuals for the VJ who played it. Dream is a live AI dream machine
(an SD-Turbo image-to-image loop on a projector); its log has one line a minute (what played: prompt, style world,
effects, transformation, input; the room: tempo, music energy 0..1, a break or a drop, how much people moved; pictures
per second) and the troubles (stage gone, no pictures, Claude or the cloud unreachable) with how long they lasted. You
also see a few stills of what the AI showed. Write one page in Markdown: a title with the date; "What ran when" (a
short timeline of the phases, in local times); "What carried" (moments where picture and room went together, named by
time and motif); "What got stuck" (troubles, gaps, long stretches without change, low pictures per second); "Next
time" (three to five concrete suggestions). Be concrete and brief, no praise, no filler. Name no people."""


def _log_text(night: str) -> tuple[str, list]:
    """The log as compact lines for Claude, and the stills' names."""
    lines = []
    with open(os.path.join(folder(night), "log.jsonl"), encoding="utf-8") as f:
        for raw in f:
            with contextlib.suppress(ValueError):
                r = json.loads(raw)
                hm = time.strftime("%H:%M", time.localtime(r.get("t", 0)))
                if "event" in r:
                    lines.append(f"{hm} TROUBLE {r['event']}" + (f" ended after {r.get('secs')} s" if r.get("end") else " began"))
                else:
                    lines.append(f"{hm} | {r.get('prompt')} | world {r.get('world')} | fx {r.get('fx') or '-'} | "
                                 f"strength {r.get('strength')} | input {r.get('mode')} | {r.get('fps')} pic/s | "
                                 f"bpm {r.get('bpm')} music {r.get('music')} {r.get('section') or ''} | move {r.get('move')}"
                                 + (f" | act {r['night_act']}" if r.get("night_act") else ""))
    d = os.path.join(folder(night), "stills")
    names = sorted(x for x in os.listdir(d) if STILL.fullmatch(x)) if os.path.isdir(d) else []
    return "\n".join(lines[-1500:]), names


def pick_stills(names: list, k: int = REVIEW_STILLS) -> list:
    """k stills spread evenly over the night."""
    if len(names) <= k:
        return list(names)
    return [names[round(i * (len(names) - 1) / (k - 1))] for i in range(k)]


async def review(night: str) -> None:
    """Claude writes the night's review (review.md, shown as a page)."""
    try:
        d = folder(night)
    except ValueError:
        return
    if not os.path.exists(os.path.join(d, "log.jsonl")) or now["st"] == "writing":
        return
    now.update(st="writing", night=night, error="")
    tell()
    try:
        text, names = _log_text(night)
        chosen = pick_stills(names)
        content = [f"The night of {night[:4]}-{night[4:6]}-{night[6:]}. Write in {_lang()}.\n\nThe log:\n{text}"]
        for n in chosen:
            with open(os.path.join(d, "stills", n), "rb") as f:
                content += [f"Still at {n[:2]}:{n[2:4]}", claude.Picture(f.read())]
        out = await claude.ask_async("review", "write", SYSTEM, content, max_tokens=4000, timeout=180.0)
        if not out or not out["text"].strip():
            now.update(st="idle", error=claude.status["st"] if out is None else "error")
            return
        with open(os.path.join(d, "review.md"), "w", encoding="utf-8") as f:
            f.write(out["text"].strip() + "\n")
        os.chmod(os.path.join(d, "review.md"), 0o600)
        with open(os.path.join(d, "review.json"), "w", encoding="utf-8") as f:
            json.dump({"stills": chosen, "usd": out["usd"], "model": out["model"], "t": round(time.time())}, f)
        now.update(st="idle", error="")
    finally:
        if now["st"] == "writing":
            now.update(st="idle", error="error")
        tell()


def page(md: str, night: str, stills: list) -> str:
    """The review as a page: a small, safe Markdown (headings, lists, bold, paragraphs) – every text escaped."""
    out, para, items = [], [], []

    def inline(s: str) -> str:
        return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", html.escape(s))

    def flush():
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>")
            para.clear()
        if items:
            out.append("<ul>" + "".join(f"<li>{inline(i)}</li>" for i in items) + "</ul>")
            items.clear()
    for line in md.splitlines():
        s = line.strip()
        h = re.match(r"(#{1,4})\s+(.*)", s)
        if h:
            flush()
            n = len(h.group(1))
            out.append(f"<h{n}>{inline(h.group(2))}</h{n}>")
        elif re.match(r"[-*]\s+", s):
            if para:
                flush()
            items.append(re.sub(r"^[-*]\s+", "", s))
        elif not s:
            flush()
        else:
            if items:
                flush()
            para.append(s)
    flush()
    pics = "".join(f'<figure><img src="/showlog/{night}/still/{n}" alt=""><figcaption>{n[:2]}:{n[2:4]}</figcaption></figure>'
                   for n in stills)
    title = html.escape(i18n.t("Review of the night {d}", d=f"{night[6:]}.{night[4:6]}.{night[:4]}"))
    return (f'<!doctype html><html lang="{i18n.fallback["lang"]}"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width, initial-scale=1"><title>{title}</title><style>'
            "body{background:#141220;color:#f2eefb;font:16px/1.5 system-ui,sans-serif;max-width:46em;margin:2em auto;padding:0 16px}"
            "h1,h2,h3{line-height:1.2}.stills{display:flex;flex-wrap:wrap;gap:8px}figure{margin:0}"
            "img{width:180px;border-radius:6px}figcaption{font-size:12px;color:#a9a3bd}"
            f"</style></head><body>{''.join(out)}<div class=\"stills\">{pics}</div></body></html>")


@app.get("/showlog/{night}")
def review_page(night: str):
    try:
        d = folder(night)
    except ValueError:
        return JSONResponse({"error": "night"}, status_code=404)
    try:
        with open(os.path.join(d, "review.md"), encoding="utf-8") as f:
            md = f.read()
    except OSError:
        return JSONResponse({"error": "no review"}, status_code=404)
    stills = []
    with contextlib.suppress(OSError, ValueError), open(os.path.join(d, "review.json"), encoding="utf-8") as f:
        stills = [n for n in json.load(f).get("stills", []) if STILL.fullmatch(str(n))]
    return HTMLResponse(page(md, night, stills), headers={"Cache-Control": "no-store"})


@app.get("/showlog/{night}/still/{name}")
def still_file(night: str, name: str):
    try:
        d = folder(night)
    except ValueError:
        return JSONResponse({"error": "night"}, status_code=404)
    path = os.path.join(d, "stills", name)
    if not STILL.fullmatch(name) or not os.path.isfile(path):
        return JSONResponse({"error": "still"}, status_code=404)
    return FileResponse(path, media_type="image/jpeg", headers={"Cache-Control": "no-store"})


async def loop() -> None:
    tidy()
    told = 0.0
    while True:
        await asyncio.sleep(5)
        try:
            await asyncio.get_running_loop().run_in_executor(None, tick)
            if time.monotonic() - told > 60:           # the panel's line ("tonight: 42 notes") now and then
                told = time.monotonic()
                tell()
        except Exception as e:  # noqa: BLE001 - never let the log's loop die
            print("show log:", repr(e)[:200], flush=True)
