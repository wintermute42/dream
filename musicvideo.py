"""A music video from a song and pictures of one's own, made of Dream's building blocks – offline, never live.

The live autopilot hears the music as it comes; a video knows the whole song before the first picture. So the song is
analysed with a look ahead (tempo, bars, breaks, drops, drum hits), a director writes a storyboard bar by bar, the
pictures and clips are made without hurry (this Mac and, with the owner's word and a cap, a rented GPU), and the cut
puts them on the song's own track, frame-accurate.

  python musicvideo.py analyse  --dir FOLDER [--bpm N] [--marks "2:04, 2:56-3:04"]
  python musicvideo.py pictures --dir FOLDER              the owner's pictures: sizes, faces (this Mac), a focus
  python musicvideo.py plan     --dir FOLDER [--rule]     the storyboard: Claude as the director, else the rule
  python musicvideo.py check    --dir FOLDER              the storyboard through the gate again (after an edit by hand)
  python musicvideo.py draft    --dir FOLDER              quick pictures for the preview (this Mac, SD-Turbo)
  python musicvideo.py dream    --dir FOLDER [--draft]    the dreamed passages (this Mac, SDXL-Turbo)
  python musicvideo.py wings    --dir FOLDER              an upright picture's sides, dreamed on (this Mac)
  python musicvideo.py cut      --dir FOLDER [--preview] [--from S] [--to S]
  python musicvideo.py pod      WORK                      on the rented GPU: the batch (musicvideo_cloud.py starts it)

The other way to the pictures – Dream's real stage with the autopilot, filmed in slow motion (`stageplan.py` plans,
`stagefilm.py` films and joins, `scripts/slow_stage.cjs` holds the stage's clock):
  python musicvideo.py stage-plan  --dir FOLDER [--pieces S]   the stage's plan from song, storyboard and `stage.json`
  python musicvideo.py stage-sides --dir FOLDER [--again]      an upright photo's sides, painted (this Mac)
  python musicvideo.py stage-probe --dir FOLDER                two telling places filmed first: does the look carry?
  python musicvideo.py stage-film  --dir FOLDER [--only s03,s05] [--again]   the song's pieces, one after the other
  python musicvideo.py stage-join  --dir FOLDER [--takes FILE] the video, a copy for the phone, a sheet

The folder holds everything of one video and nothing of it is ever in this repository: the song (`music/`), the owner's
pictures (`pictures/`), the work (`work/`: analysis.json, pictures.json, story.json, the pictures made) and the result
(`out/`). `video.json` in the folder may name other folders and holds the brief – what the video is about, in the
owner's words.

The parts, each pure where it can be:
- `analyse`: numpy only. Bars and beats from the kick, sections (intro, groove, gap, break, outro), drops (a groove
  after a break; big from DROP_BIG bars – the autopilot's rule, #374), drum hits on the sixteenth grid, the owner's own
  marks (moments they name: a call, a voice).
- The storyboard (`V`): shots on the bar grid, each one of KINDS – "photo" (one of the owner's pictures, shown as it
  is), "still" (a new picture), "dream" (Dream's morph, painted from where the shot before ended; "to": "next" arrives
  on the next shot's picture), "clip" (the video model moves a new picture) – with a camera move, the way in (cut,
  fade, through black, the one flash) and accents (a pulse, a glimpse of another picture). `normalise` is the one gate:
  whatever the director wrote is repaired or dropped, a value outside the lists never passes.
- `plan`: Claude first (`claude.ask`, the tier "plan"), else `plan_by_rule` – a video is made without Claude too.
- `Reel`: every shot's frame from what is there – a missing clip is its start picture with a camera move, a missing
  picture a card with its prompt –, so a preview can be cut at any time.
- A face in one of the owner's pictures is never painted while the picture is shown; in the dream that follows it is
  kept from the picture itself for the first part (`PROTECT`), then the dream may have it.

Only `draft`, `dream`, `wings`, `stage-sides` and `pod` load PyTorch (through render.py, at their first picture)."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import random
import re
import subprocess
import sys
import time

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

import facekeep
import i18n
import stagefilm
import stageplan
import ways

V = 1
FPS = 24
SIZE = (1920, 1080)
PREVIEW_SIZE = (960, 540)
KINDS = ("photo", "still", "dream", "clip")
MOVES = ("hold", "push", "pull", "left", "right", "up", "down")
INS = ("cut", "fade", "black", "flash")
ACCENTS = ("pulse", "glimpse")
STILL_MODELS = ("klein", "sdxl")
FITS = ("wings", "tilt")                 # an upright picture in a wide frame: its sides dreamed on, or the camera tilts
LIMITS = {"stills": 70, "clips": 12, "flashes": 1, "accents": 48, "variants": 3}
MIN_BEATS = {"photo": 8, "still": 2, "dream": 8, "clip": 4}    # a picture of the owner's is seen for 4 seconds at least
PROMPT_WORDS = (5, 70)
TITLE_MAX, TEXT_MAX, NOTE_MAX = 80, 400, 160

# ---------- the song ----------
SR, NFFT, HOP = 22050, 1024, 256
BPM_RANGE = (80.0, 180.0)
GROOVE_BARS = 2         # a groove has its kick for at least this many bars
GAP_BARS = 4            # a groove without its kick for fewer bars is a gap (a fill, a turn), from here on a break
DROP_BIG = 6            # #374: a drop after a break of this many bars is a big one
PHRASE = 8              # a groove is told to the director in phrases of this many bars
HIT_MIN = 0.35


def decode(path: str, sr: int = SR) -> np.ndarray:
    """The song as mono float32 (ffmpeg)."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                       capture_output=True, check=True, timeout=600)
    return np.frombuffer(r.stdout, dtype=np.float32)


def _spectra(x: np.ndarray) -> np.ndarray:
    n = max(0, (len(x) - NFFT) // HOP)
    win = np.hanning(NFFT).astype(np.float32)
    out = np.empty((n, NFFT // 2 + 1), np.float32)
    for a in range(0, n, 4000):
        idx = np.arange(NFFT)[None, :] + HOP * np.arange(a, min(n, a + 4000))[:, None]
        out[a:a + 4000] = np.abs(np.fft.rfft(x[idx] * win, axis=1)) ** 2
    return out


def _unit(v: np.ndarray, lo: float = 5, hi: float = 95) -> np.ndarray:
    """A feature as 0…1 between its low and high percentile over the song."""
    a, b = np.percentile(v, lo), np.percentile(v, hi)
    return np.clip((v - a) / (b - a + 1e-9), 0.0, 1.0)


def parse_marks(text: str) -> list:
    """The owner's moments, "2:04, 2:56-3:04, 187.5" → [(seconds, seconds or None)]."""
    def secs(s):
        m = re.fullmatch(r"\s*(?:(\d+):)?(\d+(?:\.\d+)?)\s*", s)
        return None if not m else int(m.group(1) or 0) * 60 + float(m.group(2))
    out = []
    for part in re.split(r"[,;\n]", text or ""):
        a, _, b = part.partition("-")
        t0, t1 = secs(a), secs(b) if b.strip() else None
        if t0 is not None:
            out.append((t0, t1 if t1 is not None and t1 > t0 else None))
    return sorted(out)


def analyse(x: np.ndarray, sr: int = SR, bpm: float | None = None, marks: list | None = None) -> dict:
    """The song's map (see the module's text). Pure: a signal in, numbers out."""
    P = _spectra(x)
    n = len(P)
    if n < 200:
        raise ValueError("too short")
    fq, fps = np.fft.rfftfreq(NFFT, 1 / sr), sr / HOP
    tfr = (np.arange(n) * HOP + NFFT / 2) / sr

    def band(lo, hi):
        return 10 * np.log10(P[:, (fq >= lo) & (fq < hi)].mean(1) + 1e-12)

    def flux(lo, hi):
        L = np.log10(P[:, (fq >= lo) & (fq < hi)] + 1e-10)
        return np.maximum(np.diff(L, axis=0, prepend=L[:1]), 0).mean(1)
    low, mid, voice, high, full = band(30, 110), band(150, 800), band(800, 3000), band(4000, 10000), band(30, 10000)
    kf, df = flux(30, 110), flux(150, 800)
    if not bpm:                                             # the tempo: the strongest rhythm of the kick
        k = kf - kf.mean()
        size = 1 << 20
        spec = np.abs(np.fft.rfft(k, size)) ** 2
        fr = np.fft.rfftfreq(size, 1 / fps) * 60
        m = (fr >= BPM_RANGE[0]) & (fr <= BPM_RANGE[1])
        bpm = float(fr[m][np.argmax(spec[m])])
    beat = 60.0 / bpm
    offs = np.linspace(0, beat, 96, endpoint=False)          # the beat's phase: where the kicks are
    grid = np.arange(0, tfr[-1] - beat, beat)
    score = [kf[np.clip(((grid + o) * fps).astype(int), 0, n - 1)].sum() for o in offs]
    off = float(offs[int(np.argmax(score))])
    nbeats = int((tfr[-1] - off) / beat)
    feats = np.stack([low, mid, voice, high], 1)
    per_beat = np.array([feats[(tfr >= off + b * beat) & (tfr < off + (b + 1) * beat)].mean(0) for b in range(nbeats)])
    kb = np.array([kf[max(0, int((off + b * beat - 0.05) * fps)):int((off + b * beat + 0.12) * fps) + 1].max()
                   for b in range(nbeats)])
    kicked = kb > 0.45 * np.median(kb[kb >= np.percentile(kb, 40)])
    votes = np.zeros(4)                                      # the bar's phase: a kick that comes back comes on a bar's "one"
    for b in range(4, nbeats):
        if kicked[b] and not kicked[b - 4:b].any():
            votes[b % 4] += 1
    if votes.max() > 0 and (np.sort(votes)[-1] > np.sort(votes)[-2]):
        phase = int(np.argmax(votes))
    else:                                                    # a kick all through: music changes on a bar's first beat
        nov = np.zeros(nbeats)
        for b in range(4, nbeats - 4):
            nov[b] = np.abs(per_beat[b:b + 4].mean(0) - per_beat[b - 4:b].mean(0)).sum()
        phase = int(np.argmax([np.sort(nov[p::4])[-12:].sum() for p in range(4)]))
    origin = off + phase * beat
    if origin >= 2 * beat:                                    # at most a short pickup before the first bar
        origin -= 4 * beat
    bar = 4 * beat
    nbars = int((tfr[-1] - origin) / bar)
    rows = []
    for b in range(nbars):
        s = (tfr >= origin + b * bar) & (tfr < origin + (b + 1) * bar)
        if not s.any():
            s = np.zeros(n, bool)
            s[min(n - 1, int(max(0.0, origin + b * bar) * fps))] = True
        rows.append((np.percentile(kf[s], 97), low[s].mean(), np.percentile(df[s], 97), voice[s].mean(),
                     high[s].mean(), full[s].mean()))
    kick, lowb, drum, voiceb, highb, fullb = np.array(rows).T
    kref = np.median(kick[kick > np.percentile(kick, 40)])
    lref = np.percentile(lowb, 75)
    on = (kick > 0.45 * kref) & (lowb > lref - 9)
    energy, drums, voices, highs = _unit(fullb, 3, 90), _unit(drum), _unit(voiceb), _unit(highb)
    bars = [{"kick": bool(on[b]), "energy": round(float(energy[b]), 2), "drums": round(float(drums[b]), 2),
             "voice": round(float(voices[b]), 2), "highs": round(float(highs[b]), 2)} for b in range(nbars)]
    def runs_of(flags):
        out = []
        for b, v in enumerate(flags):
            if out and out[-1][0] == bool(v):
                out[-1][2] += 1
            else:
                out.append([bool(v), b, 1])
        return out
    for kicking, b0, count in runs_of(on):                    # one bar of kick alone is a fill, not a groove
        if kicking and count < GROOVE_BARS:
            on[b0:b0 + count] = False
    runs = runs_of(on)                                        # runs of bars with and without the kick
    for b in range(nbars):
        bars[b]["kick"] = bool(on[b])
    sections, drops = [], []
    for i, (kicking, b0, count) in enumerate(runs):
        if kicking:
            before = runs[i - 1] if i else None
            if before is None or before[2] >= GAP_BARS:
                drops.append({"bar": b0, "after": before[2] if before else 0,
                              "big": before is None or i == 1 or before[2] >= DROP_BIG})
            parts = [PHRASE] * (count // PHRASE)
            rest = count - PHRASE * len(parts)
            if rest and parts and rest < PHRASE // 2:
                parts[-1] += rest
            elif rest:
                parts.append(rest)
            at = b0
            for c in parts:
                sections.append({"bar": at, "bars": c, "kind": "groove"})
                at += c
        else:
            kind = "intro" if i == 0 else "outro" if i == len(runs) - 1 else "gap" if count < GAP_BARS else "break"
            sections.append({"bar": b0, "bars": count, "kind": kind})
    for s in sections:
        a, b = s["bar"], s["bar"] + s["bars"]
        s.update(energy=round(float(energy[a:b].mean()), 2), drums=round(float(drums[a:b].mean()), 2),
                 voice=round(float(voices[a:b].mean()), 2), highs=round(float(highs[a:b].mean()), 2))
    env = df / (np.percentile(df, 99.5) + 1e-9)               # drum hits on the sixteenth grid
    floor = np.convolve(env, np.ones(int(fps)) / int(fps), "same")
    slots: dict = {}
    for j in range(1, n - 1):
        if env[j] > env[j - 1] and env[j] >= env[j + 1] and env[j] > floor[j] * 1.8 and env[j] >= HIT_MIN:
            q = round((tfr[j] - origin) / beat * 4) / 4
            if q >= 0:
                slots[q] = max(slots.get(q, 0.0), min(1.0, float(env[j])))
    out = {"v": V, "bpm": round(bpm, 2), "beat": round(beat, 5), "origin": round(origin, 3), "bars": nbars,
           "duration": round(len(x) / sr, 2), "bar": bars, "sections": sections, "drops": drops,
           "hits": [[q, round(s, 2)] for q, s in sorted(slots.items())], "marks": []}
    for t0, t1 in marks or []:
        b0 = round((t0 - origin) / beat * 2) / 2
        if 0 <= b0 < nbars * 4:
            out["marks"].append({"beat": b0, **({"to": round((t1 - origin) / beat * 2) / 2} if t1 else {})})
    return out


def clock(seconds: float) -> str:
    return f"{int(seconds // 60)}:{seconds % 60:04.1f}"


def bar_time(an: dict, bar: float) -> float:
    return an["origin"] + bar * 4 * an["beat"]


def tell_song(an: dict) -> str:
    """The song in lines a director can read: every section with its bars, its time and what is heard there."""
    def word(v, names):
        return names[0] if v < 0.34 else names[1] if v < 0.67 else names[2]
    big = {d["bar"]: d for d in an["drops"]}
    lines = [f"Tempo {an['bpm']:g} BPM, a bar is {4 * an['beat']:.2f} s, {an['bars']} bars, {clock(an['duration'])} long."]
    for s in an["sections"]:
        d = big.get(s["bar"])
        drop = "" if not d else f" – DROP{' (big)' if d['big'] else ''} after {d['after']} bars without the kick" if d["after"] else " – the bass comes in"
        course = ""
        if s["bars"] >= 12:                                   # a long part: how it goes, four bars at a time
            four = [np.mean([b["energy"] for b in an["bar"][a:a + 4]]) for a in range(s["bar"], s["bar"] + s["bars"], 4)]
            course = "; its course in fours: " + ", ".join(word(v, ("low", "medium", "high")) for v in four)
        lines.append(f"bars {s['bar']}–{s['bar'] + s['bars'] - 1} ({clock(bar_time(an, s['bar']))}) {s['kind']}{drop}: "
                     f"energy {word(s['energy'], ('low', 'medium', 'high'))}, drums {word(s['drums'], ('few', 'some', 'many'))}, "
                     f"highs {word(s['highs'], ('dark', 'open', 'bright'))}{course}")
    if an.get("marks"):
        lines.append("Moments the owner named (bar): " + ", ".join(
            f"{m['beat'] / 4:g}" + (f"–{m['to'] / 4:g}" if m.get("to") else "") for m in an["marks"]))
    return "\n".join(lines)


# ---------- the folder of one video ----------
AUDIO = (".mp3", ".m4a", ".aac", ".wav", ".flac", ".ogg", ".aif", ".aiff")
PICTURE = (".jpg", ".jpeg", ".png", ".webp", ".heic")


def project(root: str, **over) -> dict:
    """The folders and the brief of one video: `video.json` in the folder, a command's options first."""
    cfg = _load(os.path.join(root, "video.json"), {})
    P = {k: os.path.join(root, over.get(k) or cfg.get(k) or k) for k in ("music", "pictures", "work", "out")}
    P.update(root=root, brief=str(cfg.get("brief") or ""), marks=str(cfg.get("marks") or ""), bpm=cfg.get("bpm"))
    return P


def song_of(P: dict) -> str:
    files = sorted(f for f in os.listdir(P["music"]) if f.lower().endswith(AUDIO)) if os.path.isdir(P["music"]) else []
    if not files:
        raise SystemExit(i18n.t("No song in {dir}", dir=P["music"]))
    return os.path.join(P["music"], files[0])


def _load(path: str, default=None):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def _read(path: str) -> str:
    try:
        with open(path, encoding="utf-8") as f:
            return f.read().strip()
    except OSError:
        return ""


def _save(path: str, data) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)


def work(P: dict, *parts) -> str:
    return os.path.join(P["work"], *parts)


# ---------- the storyboard ----------
def _text(v, limit: int) -> str:
    return re.sub(r"\s+", " ", v).strip()[:limit] if isinstance(v, str) else ""


def _prompt(v, least: int = PROMPT_WORDS[0]) -> str:
    words = _text(v, 4000).split(" ")
    return "" if len(words) < least or not words[0] else " ".join(words[:PROMPT_WORDS[1]])


def _num(v, lo: float, hi: float, default: float) -> float:
    try:
        v = float(v)
    except (TypeError, ValueError):
        return default
    return default if math.isnan(v) else max(lo, min(hi, v))


def upright(pic: dict) -> bool:
    return pic.get("h", 0) > pic.get("w", 1)


def paints(shot: dict) -> bool:
    """Whether a new picture is painted for this shot (a still or a clip's start that is not another shot's)."""
    return shot["kind"] in ("still", "clip") and not shot.get("same")


def normalise(story, an: dict, pictures: list) -> tuple:
    """The gate: (storyboard, notes). Whatever came in – from Claude, from the rule, from a hand – only shots the cut
    can make come out, sorted on the bar grid, each long enough, within the limits. `notes`: what was repaired or
    dropped and what is missing (a picture of the owner's that no shot shows)."""
    notes, pics = [], {p["file"]: p for p in pictures}
    total = an["bars"]
    story = story if isinstance(story, dict) else {}
    shots, ids = [], set()
    for k, s in enumerate(story.get("shots") if isinstance(story.get("shots"), list) else []):
        if not isinstance(s, dict) or s.get("kind") not in KINDS or not isinstance(s.get("bar"), (int, float)):
            notes.append(f"shot {k + 1}: no kind or bar – dropped")
            continue
        bar = round(max(0.0, float(s["bar"])) * 4) / 4
        if bar >= total:
            notes.append(f"shot {k + 1}: after the song's end – dropped")
            continue
        sid = re.sub(r"[^a-z0-9]", "", str(s.get("id") or "").lower())[:12] or f"s{k + 1}"
        while sid in ids:
            sid += "x"
        o = {"id": sid, "bar": bar, "kind": s["kind"]}
        if o["kind"] == "photo":
            if s.get("photo") not in pics:
                notes.append(f"{sid}: no such picture – dropped")
                continue
            o["photo"] = s["photo"]
            if upright(pics[o["photo"]]):
                o["fit"] = s["fit"] if s.get("fit") in FITS else "wings"
        else:
            o["prompt"] = _prompt(s.get("prompt"))
            if not o["prompt"]:
                notes.append(f"{sid}: no prompt – dropped")
                continue
        if o["kind"] == "clip":
            o["action"] = _prompt(s.get("action"), 3)
            if not o["action"]:
                o.pop("action")
                o["kind"] = "still"
                notes.append(f"{sid}: a clip without an action – a still")
        if o["kind"] in ("still", "clip"):
            o["model"] = s["model"] if s.get("model") in STILL_MODELS else STILL_MODELS[0]
            if isinstance(s.get("same"), str) and s["same"]:
                o["same"] = s["same"]
        if o["kind"] == "dream":
            o["depth"] = round(_num(s.get("depth"), 0.0, 1.0, 0.5), 2)
            if s.get("to") == "next":
                o["to"] = "next"
        o["move"] = s["move"] if s.get("move") in MOVES else ("hold" if o["kind"] == "clip" else "push")
        o["in"] = s["in"] if s.get("in") in INS else "cut"
        if o["in"] in ("fade", "black"):
            o["fade"] = round(_num(s.get("fade"), 0.5, 8.0, 2.0) * 2) / 2
        if s.get("hits") is True:
            o["hits"] = True
        if _text(s.get("note"), NOTE_MAX):
            o["note"] = _text(s.get("note"), NOTE_MAX)
        ids.add(sid)
        shots.append(o)
    shots.sort(key=lambda o: o["bar"])
    if shots and shots[0]["bar"] > 0:
        shots[0]["bar"] = 0.0
    k = 0
    while k < len(shots):                                    # every shot long enough: a too short one goes, the one before runs on
        end = shots[k + 1]["bar"] if k + 1 < len(shots) else total
        if (end - shots[k]["bar"]) * 4 < MIN_BEATS[shots[k]["kind"]] and len(shots) > 1:
            gone = shots.pop(k if k else 1)
            notes.append(f"{gone['id']}: too short – dropped")
            k = max(0, k - 1)
            continue
        k += 1
    drops = [d["bar"] for d in an.get("drops", []) if d["big"]]
    clips = painted = flashes = 0
    for k, o in enumerate(shots):
        nxt = shots[k + 1] if k + 1 < len(shots) else None
        if o["kind"] == "dream":
            if k == 0:
                o.update(kind="still", model=STILL_MODELS[0])
                o.pop("depth", None)
                o.pop("to", None)
                notes.append(f"{o['id']}: a dream needs a picture before it – a still")
            else:
                o["in"] = "cut"                                 # a dream grows out of the frame before
                o.pop("fade", None)
                if o.get("to") and (nxt is None or nxt["kind"] == "dream"):
                    o.pop("to")
        if o["kind"] == "clip":
            clips += 1
            if clips > LIMITS["clips"]:
                o["kind"] = "still"
                o.pop("action", None)
                notes.append(f"{o['id']}: more clips than {LIMITS['clips']} – a still")
        if o.get("same"):
            first = next((x for x in shots[:k] if x["id"] == o["same"] and paints(x)), None)
            if first is None:
                o.pop("same")
        if paints(o):
            painted += 1
            if painted > LIMITS["stills"]:
                o["same"] = next(x["id"] for x in shots if paints(x))
                notes.append(f"{o['id']}: more new pictures than {LIMITS['stills']} – an earlier one again")
        if o["in"] == "flash":
            if flashes >= LIMITS["flashes"] or not any(abs(o["bar"] - d) < 0.01 for d in drops):
                o["in"] = "cut"
            else:
                flashes += 1
    with_picture = {o["id"] for o in shots if o["kind"] != "dream"}
    accents, at = [], set()
    for a in story.get("accents") if isinstance(story.get("accents"), list) else []:
        if not isinstance(a, dict) or a.get("kind") not in ACCENTS or not isinstance(a.get("bar"), (int, float)):
            continue
        bar = round(float(a["bar"]) * 8) / 8
        if not 0 <= bar < total or bar in at or len(accents) >= LIMITS["accents"]:
            continue
        o = {"bar": bar, "kind": a["kind"]}
        if o["kind"] == "glimpse":
            if a.get("use") not in with_picture:
                continue
            o["use"] = a["use"]
        at.add(bar)
        accents.append(o)
    chapters = []
    for c in story.get("chapters") if isinstance(story.get("chapters"), list) else []:
        if isinstance(c, dict) and isinstance(c.get("bar"), (int, float)) and 0 <= c["bar"] < total and _text(c.get("title"), TITLE_MAX):
            chapters.append({"title": _text(c["title"], TITLE_MAX), "bar": int(c["bar"]), "why": _text(c.get("why"), TEXT_MAX)})
    shown = {o.get("photo") for o in shots}
    notes += [f"not shown: {f}" for f in sorted(pics) if f not in shown]
    out = {"v": V, "title": _text(story.get("title"), TITLE_MAX), "idea": _text(story.get("idea"), TEXT_MAX),
           "look": _text(story.get("look"), TEXT_MAX), "chapters": sorted(chapters, key=lambda c: c["bar"]),
           "shots": shots, "accents": sorted(accents, key=lambda a: a["bar"])}
    return out, notes


# ---------- the director ----------
SYSTEM = """You direct a music video. You get the song as a map of its bars, the pictures the owner took, and a brief.
You answer with a storyboard: shots on the song's bars, from the first bar to the last, that an editing program cuts
exactly onto the music. Nobody speaks in the video; it is pictures on music.

The dramaturgy comes from the music – you plan with the whole song in view:
- Give the video chapters that follow the song's parts, and one idea that carries from the first picture to the last:
  motifs that come back changed, a place that grows, a rise towards the big drop, a release after it, a way home.
- An intro and a break are sparse: few long shots, one motif, slow moves, darkness and room. Hold back.
- A build-up tightens: shots get shorter, the motif gathers.
- The strongest, richest picture of a part is saved for its drop and comes exactly on the drop's bar, as a cut. Only
  the biggest drop of the song may come with "in": "flash" – at most one.
- A groove moves: change on phrase boundaries (every 4 or 8 bars), in between on bars or half bars – never restless
  for long: after a run of short shots a long one.
- A gap (a bar or two without the kick) is a breath: hold the picture, or go through black into the next phrase.
- An outro lets go: long shots, a fade.
- Variety: no two neighbouring shots of the same kind and motif; change distance (wide, half, close, detail), time of
  day, light and colour through the video; let motifs of the brief take turns and meet.

The shots – every shot starts on "bar" (a number, quarters of a bar allowed: 12, 12.5, 12.75) and lasts until the next:
- "photo": one of the owner's pictures ("photo": its file name), shown as it is, with a slow camera move. Every one of
  the owner's pictures is shown at least once, for at least two bars, at a place in the song that fits its mood. An
  upright picture has "fit": "wings" (the whole picture in the middle, its sides dreamed on) or "tilt" (the camera
  travels along it).
- "dream": the picture of the shot before starts to dream – it is painted over, further and further, towards
  "prompt". "depth" 0…1 says how far it goes from the picture (0.3 it stays recognisable, 1 a new world). With
  "to": "next" it arrives on the picture of the next shot. After a photo there is always a dream of at least two bars:
  the owner's pictures are shown first as they are and are then dreamed on. People's faces in a photo stay as they are
  at the start of that dream – never ask for a change of a face in the prompt.
- "still": a new painted picture ("prompt"), with a slow camera move. "model": "klein" (photographic, rich, good with
  several things at once and with counts) or "sdxl" (painterly, atmospheric, good for wide moods and light).
  "same": the id of an earlier still shows that picture again instead of a new one (a motif coming back).
- "clip": a new picture that moves for real ("prompt" the picture, "action" what moves in it, one calm movement).
  Clips are precious: only for moments that need movement – dancers, fire, water, an animal, fireworks.
- "move": hold, push (slowly closer), pull (slowly back), left, right, up, down. "in": how the shot comes – cut,
  fade (a crossfade of "fade" beats), black (through black), flash.
- "hits": true lets the picture pulse a little on the drum hits within the shot – for passages the drums lead.
- "note": a few words why this shot is here.

"accents": small reactions to single moments (a call, a voice, a hit) – "pulse" (the picture breathes once) or
"glimpse" (another shot's picture shines through for half a second: "use" its id). Sparingly, never all of them, never
the same way three times in a row. The owner may have named moments: react to some of them, subtly.

Prompts are English, 12 to 45 words, concrete and visible: who or what, where, the light, the colours, the distance.
One picture per prompt, no lists of alternatives, no text or letters in the picture, never the name of a living
artist. People are adults. The style is not repeated in every prompt: "look" holds it once – 10 to 25 words that are
added to every prompt (the brief's style in your own words: what the pictures are made of, never what they show).

Beside the shots: "title", "idea" (the thread through the video, two or three sentences), "look", and "chapters"
(each with the bar it starts on and why it is there).

Effects stay minimal: the cut, the camera and the pictures carry the video."""


def schema() -> dict:
    s = {"type": "string"}
    n = {"type": "number"}
    shot = {"id": s, "bar": n, "kind": {"type": "string", "enum": list(KINDS)}, "photo": s, "prompt": s, "action": s,
            "model": {"type": "string", "enum": list(STILL_MODELS)}, "same": s, "to": {"type": "string", "enum": ["", "next"]},
            "fit": {"type": "string", "enum": ["", *FITS]}, "move": {"type": "string", "enum": list(MOVES)},
            "in": {"type": "string", "enum": list(INS)}, "fade": n, "depth": n, "hits": {"type": "boolean"}, "note": s}
    accent = {"bar": n, "kind": {"type": "string", "enum": list(ACCENTS)}, "use": s}
    chapter = {"title": s, "bar": n, "why": s}

    def obj(props):
        return {"type": "object", "additionalProperties": False, "required": list(props), "properties": props}
    return obj({"title": s, "idea": s, "look": s, "chapters": {"type": "array", "items": obj(chapter)},
                "shots": {"type": "array", "items": obj(shot)}, "accents": {"type": "array", "items": obj(accent)}})


def asking(an: dict, pictures: list, brief: str) -> str:
    """What the director reads: the brief, the song, the pictures, the limits."""
    pics = "\n".join(
        f"- {p['file']} ({'upright' if upright(p) else 'wide'}{', faces: ' + str(len(p['faces'])) if p.get('faces') else ''}): "
        f"{p.get('what') or 'no description'}" + (f" Mood: {p['mood']}." if p.get("mood") else "") for p in pictures)
    return (f"The brief, in the owner's words:\n{brief or 'no brief – take the pictures and the music as the theme'}\n\n"
            f"The song:\n{tell_song(an)}\n\nThe owner's pictures:\n{pics or '- none'}\n\n"
            f"Limits: at most {LIMITS['stills']} new pictures (stills and clips together), at most {LIMITS['clips']} clips "
            f"(each at least 2 and at most 5 bars), at most {LIMITS['accents']} accents. Shortest shots: a photo "
            f"{MIN_BEATS['photo'] // 4} bars, a dream {MIN_BEATS['dream'] // 4} bars, a clip {MIN_BEATS['clip'] // 4} bar, a still half a bar. "
            f"The storyboard covers bar 0 to bar {an['bars'] - 1}; ids are short and unique (a1, a2, b1 …).")


def plan_by_claude(an: dict, pictures: list, brief: str) -> dict | None:
    """Claude's storyboard (raw, before `normalise`), or None without Claude."""
    import claude
    out = claude.ask("musicvideo", "plan", SYSTEM, asking(an, pictures, brief), schema=schema(), max_tokens=24000,
                     timeout=900.0)
    return None if not out else {**out["data"], "_usd": out.get("usd", 0.0)}


def plan_by_rule(an: dict, pictures: list, brief: str, seed: int = 1) -> dict:
    """A storyboard without Claude: the owner's pictures spread over the calm parts and the phrase starts, each dreamed
    on; new pictures of the brief's motifs between them, the shots as short as the part is lively."""
    rnd = random.Random(seed)
    motifs = [m for m in (_text(x, 200) for x in re.split(r"[,;\n]", brief)) if m] or ["a place seen in a dream"]
    look = "richly coloured, atmospheric light, detailed, wide cinematic picture"
    wide = ("wide view", "half-close view", "close view", "detail")
    todo = [p["file"] for p in pictures]
    rnd.shuffle(todo)
    shots, n = [], 0
    big = {d["bar"] for d in an["drops"] if d["big"]}

    def new(bar, kind, **more):
        nonlocal n
        n += 1
        shots.append({"id": f"r{n}", "bar": bar, "kind": kind, **more})

    def painted(bar, kind="still", **more):
        m = motifs[n % len(motifs)]
        other = motifs[(n + 1 + n // len(motifs)) % len(motifs)]
        new(bar, kind, prompt=f"{m}, with {other}, {wide[n % 4]}, {look}", model=STILL_MODELS[n % 2],
            move=MOVES[1 + n % 6], **more)
    every = max(1, len(an["sections"]) // max(1, len(todo))) if todo else 0
    for k, s in enumerate(an["sections"]):
        a, b = s["bar"], s["bar"] + s["bars"]
        calm = s["kind"] in ("intro", "break", "outro")
        at = a
        if s["kind"] == "gap":
            continue
        if todo and s["bars"] >= 4 and (calm or k % every == 0):
            new(at, "photo", photo=todo.pop(), move="push", **{"in": "fade" if calm else "cut", "fade": 2})
            new(at + 2, "dream", prompt=f"{motifs[n % len(motifs)]}, {look}", depth=0.5 if calm else 0.8)
            at += 4
        elif a in big:
            painted(at, "clip", action="slow flowing movement, the camera glides forward", **{"in": "flash"})
            at += 2
        step = 4 if calm else 2 if s["energy"] < 0.6 else 1
        while at < b:
            painted(at, **({"in": "fade", "fade": 2} if calm else {}))
            if calm and at + step < b:
                new(at + step / 2, "dream", prompt=f"{motifs[n % len(motifs)]}, {look}", depth=0.6)
            at += step
    return {"title": "", "idea": "", "look": look, "chapters": [], "shots": shots, "accents":
            [{"bar": m["beat"] / 4, "kind": "pulse", "use": ""} for m in an.get("marks", [])[::2]]}


def plan(an: dict, pictures: list, brief: str, rule: bool = False) -> tuple:
    """(storyboard, notes, who planned, usd): Claude as the director, else the rule – both through the gate."""
    raw = None if rule else plan_by_claude(an, pictures, brief)
    usd = raw.pop("_usd", 0.0) if raw else 0.0
    story, notes = normalise(raw or plan_by_rule(an, pictures, brief), an, pictures)
    if raw and len(story["shots"]) < 4:                       # nothing usable came back: the rule plans
        story, notes = normalise(plan_by_rule(an, pictures, brief), an, pictures)
        raw = None
    return story, notes, "claude" if raw else "rule", usd


# ---------- the timeline and what has to be made ----------
def frame_of(an: dict, bar: float) -> int:
    return max(0, round(bar_time(an, bar) * FPS))


def spans(story: dict, an: dict) -> list:
    """Every shot with its first frame and its frame count (24 fps; the first shot starts with the song)."""
    total = round(an["duration"] * FPS)
    out, shots = [], story["shots"]
    for k, s in enumerate(shots):
        f0 = 0 if k == 0 else frame_of(an, s["bar"])
        f1 = total if k + 1 == len(shots) else frame_of(an, shots[k + 1]["bar"])
        out.append({**s, "f0": f0, "n": max(1, min(total, f1) - f0)})
    return out


def seed_of(*parts) -> int:
    return int(hashlib.sha256("|".join(str(p) for p in parts).encode()).hexdigest()[:8], 16) % (2 ** 31)


def jobs(story: dict, an: dict) -> dict:
    """What has to be painted and moved: {"stills": [{id, prompt, model, seed, variants}], "clips": [{id, start, action,
    seed, seconds}]} – the clips' start pictures first (they are picked before their clips are made)."""
    stills, clips, first = [], [], 0
    for s in spans(story, an):
        if s["kind"] == "clip":
            clips.append({"id": s["id"], "start": s.get("same") or s["id"], "action": s["action"],
                          "seed": seed_of(story.get("title"), s["id"], "motion"), "seconds": round(s["n"] / FPS, 2)})
        if not paints(s):
            continue
        job = {"id": s["id"], "prompt": f"{s['prompt']}, {story['look']}" if story.get("look") else s["prompt"],
               "model": s["model"], "seed": seed_of(story.get("title"), s["id"]),
               "variants": LIMITS["variants"] if s["kind"] == "clip" else 2}
        if s["kind"] == "clip":
            stills.insert(first, job)
            first += 1
        else:
            stills.append(job)
    return {"stills": stills, "clips": clips}


# ---------- pictures for the cut ----------
PUSH = 0.012                # a slow move comes this share closer per second
ZOOM_MAX = 1.3
PAN_ZOOM = (1.06, 0.01, 1.16)   # a move sideways looks a little closer: at least, more per second of the shot, at most
BASE_SCALE = 1.5            # a picture is kept this much larger than the frame: room for the camera without blur
KEY_SIZE = (1024, 576)      # a dream's key pictures (SDXL-Turbo)
KEY_BEATS = 1               # … one per beat
DREAM = {"start": 0.18, "least": 0.35, "more": 0.45, "rise_beats": 4, "to_peak": 0.6}
PROTECT = {"share": 0.5, "least_s": 4.0, "fade": 0.25, "grow": (1.5, 1.9)}   # a face of a photo in the dream after it
PULSE = {"frames": 9, "zoom": 0.018, "light": 0.06, "hit": 0.5, "hit_least": 0.6}
GLIMPSE = {"before": 3, "after": 10, "light": 0.45}
FLASH = {"frames": 8, "light": 0.8}
BLACK_OUT = 6               # frames a shot takes to go dark before a shot that comes through black
END_BEATS = 6               # the video's last picture goes into the dark over this many beats
SLOW = 2.5                  # a clip is shown at most this much slower than made; a longer shot plays it forth and back


def smooth(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def open_picture(path: str, crop=None) -> Image.Image:
    """One of the owner's pictures as it is meant to be seen: turned as its EXIF says, sRGB, optionally cropped
    (crop: [x0, y0, x1, y1] as shares)."""
    img = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    if crop and len(crop) == 4:
        w, h = img.size
        img = img.crop((round(crop[0] * w), round(crop[1] * h), round(crop[2] * w), round(crop[3] * h)))
    return img


def wide_base(img: Image.Image, size: tuple, painted: Image.Image | None = None) -> tuple:
    """An upright picture in a wide frame: (the frame, the picture's box in it as shares). The picture stands in the
    middle, whole and untouched; its sides are `painted` (the wings command's picture) or the picture itself mirrored
    outwards, blurred and dark."""
    cw, ch = size
    pw = round(img.width * ch / img.height)
    pic = img.resize((pw, ch), Image.LANCZOS)
    x0 = (cw - pw) // 2
    if painted is not None:
        canvas = painted.convert("RGB").resize(size, Image.LANCZOS)
    else:
        canvas = Image.new("RGB", size)
        flip = ImageOps.mirror(pic)
        for k in range(-2, 3):
            if k:
                canvas.paste(flip if k % 2 else pic, (x0 + k * pw, 0))
        canvas = ImageEnhance.Brightness(canvas.filter(ImageFilter.GaussianBlur(ch / 36))).enhance(0.5)
    feather = max(2, cw // 60)
    edge = Image.new("L", (pw, ch), 255)
    draw = ImageDraw.Draw(edge)
    for x in range(feather):
        v = round(255 * smooth(x / feather))
        draw.line([(x, 0), (x, ch)], fill=v)
        draw.line([(pw - 1 - x, 0), (pw - 1 - x, ch)], fill=v)
    canvas.paste(pic, (x0, 0), edge)
    return canvas, (x0 / cw, 0.0, (x0 + pw) / cw, 1.0)


def card(text: str, size: tuple) -> Image.Image:
    """A picture that is not painted yet: its prompt on a dark ground (a preview is cut at any time)."""
    w, h = size
    img = Image.linear_gradient("L").resize(size).point(lambda v: 18 + v // 6).convert("RGB")
    draw = ImageDraw.Draw(img)
    font = _font(max(12, h // 28))
    words, lines, line = text.split(" "), [], ""
    for word in words:
        if draw.textlength(f"{line} {word}".strip(), font=font) > w * 0.8 and line:
            lines.append(line)
            line = word
        else:
            line = f"{line} {word}".strip()
    lines.append(line)
    y = h / 2 - len(lines[:8]) * font.size * 0.7
    for ln in lines[:8]:
        draw.text((w * 0.1, y), ln, fill=(200, 196, 188), font=font)
        y += font.size * 1.4
    return img


def _font(size: int):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:                                         # an older Pillow: its small fixed font
        return ImageFont.load_default()


def face_mask(faces: list, size: tuple) -> Image.Image | None:
    """Where a picture's faces are, soft-edged and with room for hair and chin (L, small: it is only looked at
    through the camera)."""
    if not faces:
        return None
    w, h = max(64, size[0] // 4), max(36, size[1] // 4)
    mask = Image.new("L", (w, h), 0)
    draw = ImageDraw.Draw(mask)
    gx, gy = PROTECT["grow"]
    widest = 1.0
    for x0, y0, x1, y1 in faces:
        cx, cy, rx, ry = (x0 + x1) / 2 * w, (y0 + y1) / 2 * h, (x1 - x0) / 2 * w * gx, (y1 - y0) / 2 * h * gy
        draw.ellipse([cx - rx, cy - ry * 1.1, cx + rx, cy + ry * 0.9], fill=255)
        widest = max(widest, rx)
    return mask.filter(ImageFilter.GaussianBlur(max(1.0, widest / 4)))


def camera_at(move: str, t: float, total: float, tall: float = 0.0) -> tuple:
    """Where the camera is t seconds into a picture that is looked at for `total` seconds: (scale, centre x, centre y).
    `tall`: the share of an upright picture's height the frame sees (a tilt travels along the rest)."""
    if tall:
        u = max(0.0, min(1.0, t / max(total, 1e-6)))
        half = tall / 2
        return 1.0, 0.5, (half + (1 - 2 * half) * u) if move == "down" else (1 - half - (1 - 2 * half) * u)
    if move == "push":
        return min(ZOOM_MAX, 1 + PUSH * t), 0.5, 0.5
    if move == "pull":
        return max(1.0, min(ZOOM_MAX, 1 + PUSH * total) - PUSH * t), 0.5, 0.5
    if move not in ("left", "right", "up", "down"):
        return 1.0, 0.5, 0.5
    z = min(PAN_ZOOM[2], PAN_ZOOM[0] + PAN_ZOOM[1] * total)
    room = (1 - 1 / z) / 2
    d = max(-1.0, min(1.0, 2 * t / max(total, 1e-6) - 1))
    dx, dy = {"left": (-1, 0), "right": (1, 0), "up": (0, -1), "down": (0, 1)}[move]
    return z, 0.5 + dx * room * d, 0.5 + dy * room * d


def clip_pos(i: int, n: int, frames: int) -> float:
    """Which of a clip's frames (a fraction: between two) shot frame i of n shows – slowed down to fill the shot, and
    forth, back and forth again when that would be slower than SLOW (it always ends on the clip's last frame: what
    comes after starts from there)."""
    if frames < 2 or n < 2:
        return 0.0
    u = max(0.0, min(1.0, i / (n - 1)))
    passes = max(1, math.ceil(n / (frames * SLOW))) | 1
    p = u * passes
    k = min(passes - 1, int(p))
    v = p - k
    return (v if k % 2 == 0 else 1 - v) * (frames - 1)


class Reel:
    """Every frame of the video, made from what is there (see the module's text)."""

    def __init__(self, P: dict, story: dict, an: dict, pictures: list, size: tuple = SIZE, labels: bool = False):
        self.P, self.an, self.size, self.labels, self.look = P, an, size, labels, story.get("look", "")
        self.shots = spans(story, an)
        self.total = round(an["duration"] * FPS)
        self.pics = {p["file"]: p for p in pictures}
        self.by_id = {s["id"]: k for k, s in enumerate(self.shots)}
        self.starts = [s["f0"] for s in self.shots]
        origin = lead = 0
        for k, s in enumerate(self.shots):                    # a dream goes on from the picture before its chain of dreams
            if s["kind"] == "dream":
                s.update(origin=origin, lead=lead)
                lead += s["n"]
            else:
                origin, lead = k, 0
            s["tail"] = 0
        for k, s in enumerate(self.shots):
            if s["kind"] == "dream":
                self.shots[s["origin"]]["tail"] += s["n"]
        beat = an["beat"] * FPS
        marks = [(frame_of(an, a["bar"]), 1.0, a) for a in story.get("accents", [])]
        for q, strength in an.get("hits", []):
            f = round((an["origin"] + q * an["beat"]) * FPS)
            s = self.shots[self.index(f)] if 0 <= f < self.total else None
            if s and s.get("hits") and strength >= PULSE["hit_least"] and q * 2 == int(q * 2):
                marks.append((f, PULSE["hit"] * strength, {"kind": "pulse"}))
        self.marks = sorted(marks, key=lambda m: m[0])
        self.mark_frames = [m[0] for m in self.marks]
        self.key_step = beat * KEY_BEATS
        self._bases, self._keys, self._clips, self._small = {}, {}, {}, {}

    def index(self, f: int) -> int:
        import bisect
        return max(0, bisect.bisect_right(self.starts, f) - 1)

    # ----- a shot's own picture -----
    def base(self, k: int) -> dict:
        """The picture a shot's camera looks at: {"img", "mask", "tall"}, larger than the frame."""
        if k in self._bases:
            return self._bases[k]
        s = self.shots[k]
        big = (round(self.size[0] * BASE_SCALE), round(self.size[1] * BASE_SCALE))
        faces, tall = [], 0.0
        if s["kind"] == "photo":
            pic = self.pics[s["photo"]]
            img = open_picture(os.path.join(self.P["pictures"], s["photo"]), pic.get("crop"))
            faces = [list(f) for f in pic.get("faces", [])]
            if s.get("fit") == "wings":
                painted = work(self.P, "wings", os.path.splitext(s["photo"])[0] + ".jpg")
                img, box = wide_base(img, big, Image.open(painted) if os.path.isfile(painted) else None)
                faces = [[box[0] + f[0] * (box[2] - box[0]), f[1], box[0] + f[2] * (box[2] - box[0]), f[3]] for f in faces]
            elif s.get("fit") == "tilt":
                img = img.resize((big[0], round(img.height * big[0] / img.width)), Image.LANCZOS)
                tall = min(1.0, (img.width * self.size[1] / self.size[0]) / img.height)
        else:
            own = self.shots[self.by_id[s["same"]]] if s.get("same") in self.by_id else s
            path = self.picture_file(k)
            img = Image.open(path).convert("RGB") if path else card(own["prompt"], self.size)
        if not tall and (img.width > big[0] * 1.05 or img.height > big[1] * 1.05):
            img = ImageOps.fit(img, big, Image.LANCZOS)
        if len(self._bases) > 5:
            self._bases.pop(next(iter(self._bases)))
        self._bases[k] = {"img": img, "mask": face_mask(faces, img.size), "tall": tall}
        return self._bases[k]

    def picture_file(self, k: int) -> str | None:
        """The file of a painted shot's picture: the chosen one, else its draft, else None (a card)."""
        s = self.shots[k]
        own = self.shots[self.by_id[s["same"]]] if s.get("same") in self.by_id else s
        return next((p for p in (work(self.P, "stills", own["id"] + ".jpg"), work(self.P, "draft", own["id"] + ".jpg"))
                     if os.path.isfile(p)), None)

    def camera(self, k: int, i: int) -> tuple:
        s = self.shots[k]
        return camera_at(s["move"], i / FPS, (s["n"] + s["tail"]) / FPS, self.base(k)["tall"])

    def view(self, k: int, i: int, what: str = "img") -> Image.Image | None:
        """Shot k's picture through its camera at its frame i (which may lie after the shot: the camera goes on)."""
        src = self.base(k)[what]
        return None if src is None else ways.frame_at(src, self.size, *self.camera(k, i), 0.0)

    def clip(self, k: int) -> list:
        """A clip's frames (files), the ones with in-between frames first; [] while it is not made."""
        if k not in self._clips:
            sid = self.shots[k]["id"]
            for folder in (work(self.P, "clips", sid + "-smooth"), work(self.P, "clips", sid)):
                names = sorted(n for n in os.listdir(folder) if n.endswith(".jpg")) if os.path.isdir(folder) else []
                if len(names) > 1 and (folder.endswith("-smooth") or os.path.isfile(os.path.join(folder, "done"))):
                    self._clips[k] = [os.path.join(folder, n) for n in names]
                    break
            else:
                self._clips[k] = []
        return self._clips[k]

    def _file(self, path: str) -> Image.Image:
        """A key picture or a clip's frame at the frame's size (the last few stay in memory)."""
        if path not in self._small:
            if len(self._small) > 6:
                self._small.pop(next(iter(self._small)))
            self._small[path] = ImageOps.fit(Image.open(path).convert("RGB"), self.size, Image.BICUBIC)
        return self._small[path]

    def clip_frame(self, k: int, i: int) -> Image.Image:
        files = self.clip(k)
        if not files:
            return self.view(k, i)
        p = clip_pos(min(i, self.shots[k]["n"] - 1), self.shots[k]["n"], len(files))
        a = min(len(files) - 1, int(p))
        u = p - a
        return self._file(files[a]) if u < 0.02 or a + 1 >= len(files) else Image.blend(self._file(files[a]), self._file(files[a + 1]), u)

    # ----- a dream -----
    def source(self, k: int, j: int, what: str = "img") -> Image.Image | None:
        """What a dream is dreamed from: shot k, j frames after its end – its picture with the camera going on, a
        clip's last frame coming slowly closer."""
        s = self.shots[k]
        if s["kind"] == "clip" and self.clip(k):
            return None if what != "img" else ways.frame_at(self._file(self.clip(k)[-1]), self.size,
                                                             min(ZOOM_MAX, 1 + PUSH * j / FPS), 0.5, 0.5, 0.0)
        return self.view(k, s["n"] + j, what)

    def keys(self, k: int) -> list:
        """A dream's key pictures (files) after its first, [] while they are not all painted – or were painted for
        another storyboard (`dream_sig`)."""
        if k not in self._keys:
            s = self.shots[k]
            want = key_count(s["n"], self.key_step)
            files = [work(self.P, "dreams", s["id"], f"k{j:03d}.jpg") for j in range(1, want + 1)]
            mine = _read(work(self.P, "dreams", s["id"], "sig")) == dream_sig(self, k)
            self._keys[k] = files if mine and all(os.path.isfile(f) for f in files) else []
        return self._keys[k]

    def dream_amounts(self, k: int, i: int) -> tuple:
        """(how much of the dream shows, how much of a face is still the photo's) at a dream's frame i."""
        s = self.shots[k]
        at, whole = s["lead"] + i, self.shots[s["origin"]]["tail"]
        m = smooth(at / max(1.0, min(whole / 3, DREAM["rise_beats"] * self.key_step)))
        kept = max(PROTECT["share"] * whole, min(whole * 0.8, PROTECT["least_s"] * FPS))
        return m, 1 - smooth((at - kept) / max(1.0, PROTECT["fade"] * whole))

    def dream_frame(self, k: int, i: int) -> Image.Image:
        s = self.shots[k]
        j = s["lead"] + i
        src = self.source(s["origin"], j)
        files = self.keys(k)
        m, face = self.dream_amounts(k, i)
        if files:
            p = max(0.0, min(len(files), i * len(files) / s["n"]))
            a = min(len(files) - 1, int(p))
            u = p - a
            before = self._file(files[a - 1]) if a else self.first_key(k)
            painted = self._file(files[a]) if u > 0.98 else Image.blend(before, self._file(files[a]), u)
        else:                                                   # not painted yet: the preview shows where it dreams
            painted = ImageEnhance.Color(src.filter(ImageFilter.GaussianBlur(self.size[1] / 90))).enhance(1.7)
        out = painted if m >= 0.999 else Image.blend(src, painted, m)
        mask = self.source(s["origin"], j, "mask") if face > 0.001 and m > 0.001 else None
        if mask is not None:
            out = Image.composite(src, out, mask.point(lambda v: round(v * face)))
        return out

    def first_key(self, k: int) -> Image.Image:
        """What a dream's first key picture is: the last of the dream before it, else the picture it starts from."""
        s = self.shots[k]
        before = self.shots[k - 1]
        if before["kind"] == "dream" and self.keys(k - 1):
            return self._file(self.keys(k - 1)[-1])
        return self.source(s["origin"], s["lead"])

    # ----- a frame -----
    def shot_frame(self, k: int, i: int) -> Image.Image:
        kind = self.shots[k]["kind"]
        return self.dream_frame(k, i) if kind == "dream" else self.clip_frame(k, i) if kind == "clip" else self.view(k, i)

    def frame(self, f: int) -> Image.Image:
        k = self.index(f)
        s = self.shots[k]
        i = f - s["f0"]
        img = self.shot_frame(k, i)
        if not k and s["in"] in ("fade", "black"):              # the video's first picture comes out of the dark
            img = ImageEnhance.Brightness(img).enhance(smooth(i / max(1, round(s.get("fade", 2) * self.an["beat"] * FPS))))
        if k and s["in"] != "cut":
            n = FLASH["frames"] if s["in"] == "flash" else max(1, round(s.get("fade", 2) * self.an["beat"] * FPS))
            if i < n and s["in"] == "fade":
                img = Image.blend(self.shot_frame(k - 1, self.shots[k - 1]["n"] + i), img, smooth(i / n))
            elif i < n and s["in"] == "black":
                img = ImageEnhance.Brightness(img).enhance(smooth(i / n))
            elif i < n:
                img = Image.blend(img, Image.new("RGB", self.size, (255, 250, 240)), FLASH["light"] * (1 - i / n) ** 2)
        if k + 1 < len(self.shots) and self.shots[k + 1]["in"] == "black" and s["n"] - i <= BLACK_OUT:
            img = ImageEnhance.Brightness(img).enhance(smooth((s["n"] - i) / BLACK_OUT))
        img = self.accented(img, f)
        end = round(END_BEATS * self.an["beat"] * FPS)
        if self.total - f <= end:                               # … and its last one goes back into it
            img = ImageEnhance.Brightness(img).enhance(smooth((self.total - 1 - f) / end))
        if self.labels:
            self.label(img, f, s)
        return img

    def accented(self, img: Image.Image, f: int) -> Image.Image:
        import bisect
        pulse = 0.0
        for fa, strength, a in self.marks[bisect.bisect_left(self.mark_frames, f - max(PULSE["frames"], GLIMPSE["after"])):]:
            d = f - fa
            if d < -GLIMPSE["before"]:
                break
            if a["kind"] == "pulse" and 0 <= d < PULSE["frames"]:
                pulse = max(pulse, strength * (1 - d / PULSE["frames"]) ** 2)
            elif a["kind"] == "glimpse" and d < GLIMPSE["after"] and a.get("use") in self.by_id:
                e = smooth((d + GLIMPSE["before"]) / GLIMPSE["before"]) if d < 0 else (1 - d / GLIMPSE["after"]) ** 2
                over = self.shot_frame(self.by_id[a["use"]], 0)
                img = ImageChops.screen(img, over.point(lambda v: round(v * GLIMPSE["light"] * e)))
        if pulse > 0.01:
            w, h = self.size
            z = 1 + PULSE["zoom"] * pulse
            dx, dy = w * (1 - 1 / z) / 2, h * (1 - 1 / z) / 2
            img = img.resize(self.size, Image.BICUBIC, box=(dx, dy, w - dx, h - dy))
            img = ImageEnhance.Brightness(img).enhance(1 + PULSE["light"] * pulse)
        return img

    def label(self, img: Image.Image, f: int, s: dict) -> None:
        t = f / FPS
        bar = (t - self.an["origin"]) / (4 * self.an["beat"])
        text = f"{clock(t)}  bar {bar:5.1f}  {s['id']} {s['kind']}" + (f" {s['photo']}" if s.get("photo") else "")
        draw = ImageDraw.Draw(img)
        font = _font(max(11, self.size[1] // 34))
        draw.text((13, 11), text, fill=(0, 0, 0), font=font)
        draw.text((12, 10), text, fill=(255, 255, 255), font=font)


def key_count(n: int, key_step: float) -> int:
    """How many key pictures a dream of n frames has after its first."""
    return max(1, round(n / key_step))


def cut(reel: Reel, song: str, out: str, first: int = 0, last: int | None = None, crf: int = 17, say=None) -> str:
    """The video file: the reel's frames first…last on the song's own track (H.264, AAC)."""
    last = reel.total if last is None else min(reel.total, last)
    w, h = reel.size
    os.makedirs(os.path.dirname(out), exist_ok=True)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-",
           "-ss", f"{first / FPS:.4f}", "-t", f"{(last - first) / FPS:.4f}", "-i", song, "-map", "0:v", "-map", "1:a",
           "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k",
           "-movflags", "+faststart", "-shortest", out]
    enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t0 = time.time()
    try:
        for f in range(first, last):
            enc.stdin.write(reel.frame(f).tobytes())
            if say and (f - first) % (FPS * 10) == 0:
                say(f - first, last - first, time.time() - t0)
    finally:
        enc.stdin.close()
        code = enc.wait()
    if code:
        raise RuntimeError(f"ffmpeg ended with {code}")
    return out


# ---------- made on this Mac: the owner's pictures, drafts, dreams, wings ----------
def find_faces(img: Image.Image, finder=None) -> list:
    """Where faces are in a picture, [x0, y0, x1, y1] as shares – the whole picture and four overlapping parts of
    it (a small face in a group is only found close up). `finder(picture) -> [[cx, cy, half w, half h]]`; this Mac's
    is Apple's Vision (depth.py), elsewhere none: []."""
    if finder is None:
        try:
            import depth
            eng = depth.engine()
        except Exception:                                     # noqa: BLE001 - not a Mac, no model: no faces known
            return []

        def finder(part):
            return depth.placed(eng.faces(depth.fitted(part)), *part.size)
    w, h = img.size
    found = []
    for x0, y0, x1, y1 in ((0, 0, 1, 1), (0, 0, .6, .6), (.4, 0, 1, .6), (0, .4, .6, 1), (.4, .4, 1, 1)):
        part = img.crop((round(x0 * w), round(y0 * h), round(x1 * w), round(y1 * h)))
        for cx, cy, rx, ry in finder(part):
            found.append([x0 + (cx - rx) * (x1 - x0), y0 + (cy - ry) * (y1 - y0),
                          x0 + (cx + rx) * (x1 - x0), y0 + (cy + ry) * (y1 - y0)])
    out = []
    for f in sorted(found, key=lambda f: -(f[2] - f[0]) * (f[3] - f[1])):     # the same face seen twice counts once
        mx, my = (f[0] + f[2]) / 2, (f[1] + f[3]) / 2
        if not any(o[0] <= mx <= o[2] and o[1] <= my <= o[3] for o in out):
            out.append([round(max(0.0, min(1.0, v)), 4) for v in f])
    return out


def read_pictures(P: dict, told: list | None = None, finder=None) -> list:
    """The owner's pictures as the storyboard knows them: file, size (as seen, after a crop), faces, and what `told`
    says of them ([{file, what, mood, crop}] – a description never comes from here: nothing looks at the pictures)."""
    told = {t["file"]: t for t in told or [] if isinstance(t, dict) and t.get("file")}
    out = []
    for name in sorted(os.listdir(P["pictures"])) if os.path.isdir(P["pictures"]) else []:
        if not name.lower().endswith(PICTURE):
            continue
        t = told.get(name, {})
        try:
            img = open_picture(os.path.join(P["pictures"], name), t.get("crop"))
        except OSError:
            continue
        out.append({"file": name, "w": img.width, "h": img.height, "faces": find_faces(img, finder),
                    "what": _text(t.get("what"), TEXT_MAX), "mood": _text(t.get("mood"), TEXT_MAX),
                    **({"crop": t["crop"]} if t.get("crop") else {})})
    return out


def strength_of(shot: dict) -> float:
    return DREAM["least"] + DREAM["more"] * shot.get("depth", 0.5)


def dream_sig(reel: Reel, k: int) -> str:
    """What a dream's key pictures depend on, as a short code: its place and length, what it is dreamed from and
    towards. Keys painted for another code are painted anew – and never shown in the meantime."""
    s = reel.shots[k]
    before, origin = reel.shots[k - 1], reel.shots[s["origin"]]
    parts = [s["prompt"], reel.look, s["n"], s["lead"], s.get("depth"), origin.get("photo") or origin.get("prompt"),
             origin["kind"], origin["move"], origin["n"], origin.get("fit"), before.get("depth") if before["kind"] == "dream" else None]
    if s.get("to") and k + 1 < len(reel.shots):                # it arrives on a picture: on which, and on which file of it
        nxt = reel.shots[k + 1]
        path = reel.picture_file(k + 1) if nxt["kind"] != "photo" else None
        parts += [nxt.get("photo") or nxt.get("prompt"), nxt["move"], nxt.get("fit"),
                  os.path.basename(os.path.dirname(path)) if path else None, os.path.getsize(path) if path else None]
    return hashlib.sha256(json.dumps(parts, ensure_ascii=False).encode()).hexdigest()[:12]


def dream_keys(reel: Reel, k: int, paint, say=None) -> int:
    """Paints the key pictures of the dream shot k (a Reel of KEY_SIZE) into the work folder; returns how many were
    painted now. `paint(picture, prompt, prompt2, u, seed, seed2, strength)` is render.journey_key. Every key is
    painted from the picture the dream started on, seen where the camera has come by then – never from the key before
    (that collapses into patterns); the dream gets deeper with the strength, and with "to": "next" it is painted from
    more and more of the next shot's picture and ends on it."""
    s = reel.shots[k]
    n = key_count(s["n"], reel.key_step)
    folder = work(reel.P, "dreams", s["id"])
    os.makedirs(folder, exist_ok=True)
    sig = dream_sig(reel, k)
    if _read(os.path.join(folder, "sig")) != sig:               # painted for another storyboard: anew
        for name in os.listdir(folder):
            if re.fullmatch(r"k\d+\.jpg", name):
                os.remove(os.path.join(folder, name))
        with open(os.path.join(folder, "sig"), "w", encoding="utf-8") as f:
            f.write(sig)
    before, origin = reel.shots[k - 1], reel.shots[s["origin"]]
    said = before["prompt"] if before["kind"] == "dream" else origin.get("prompt") or reel.pics.get(origin.get("photo"), {}).get("what") or s["prompt"]
    goal_prompt = f"{s['prompt']}, {reel.look}" if reel.look else s["prompt"]
    s0 = strength_of(before) if before["kind"] == "dream" else DREAM["start"]
    s1 = strength_of(s)
    goal = reel.shot_frame(k + 1, 0) if s.get("to") and k + 1 < len(reel.shots) else None
    seed, done = seed_of("dream", s["id"]), 0
    for j in range(1, n + 1):
        path = os.path.join(folder, f"k{j:03d}.jpg")
        if os.path.isfile(path):
            continue
        u = j / n
        src = reel.source(s["origin"], s["lead"] + round(j * s["n"] / n))
        if goal is not None and j == n:
            img = goal
        elif goal is not None:
            low = s0 + (DREAM["start"] - s0) * u
            img = paint(Image.blend(src, goal, ways.ease(u)), said, goal_prompt, u, seed, seed + 1,
                        low + max(0.0, s1 - low) * math.sin(math.pi * u))
        else:
            img = paint(src, said, goal_prompt, u, seed, seed + 1, s0 + (s1 - s0) * ways.ease(u))
        img.convert("RGB").save(path, quality=93)
        done += 1
        if say:
            say(s["id"], j, n)
    return done


WINGS = {"size": (2048, 1152), "strength": 0.6}


def paint_wings(P: dict, story: dict, pictures: list, paint, say=None) -> int:
    """The sides of every upright picture shown whole ("fit": "wings"), dreamed on from the picture's own colours."""
    pics = {p["file"]: p for p in pictures}
    done = 0
    for name in sorted({s["photo"] for s in story["shots"] if s.get("fit") == "wings"}):
        path = work(P, "wings", os.path.splitext(name)[0] + ".jpg")
        if os.path.isfile(path):
            continue
        canvas, _ = wide_base(open_picture(os.path.join(P["pictures"], name), pics[name].get("crop")), WINGS["size"])
        words = ", ".join(x for x in (pics[name].get("what"), story.get("look")) if x) or "the same place, wider"
        seed = seed_of("wings", name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        paint(canvas.resize(KEY_SIZE, Image.LANCZOS), words, words, 0.0, seed, seed, WINGS["strength"]).convert("RGB").save(path, quality=93)
        done += 1
        if say:
            say(name)
    return done


DRAFT = {"model": "sd-turbo", "size": (768, 432)}


def paint_drafts(P: dict, todo: dict, paint, say=None) -> int:
    """A quick picture for every new picture of the storyboard, so the preview shows what is meant – painted anew
    when its prompt changed. `paint(model, prompt, w, h, seed)` is render.make_picture."""
    done, index = 0, _load(work(P, "draft", "index.json"), {})
    for job in todo["stills"]:
        path = work(P, "draft", job["id"] + ".jpg")
        sig = hashlib.sha256(f"{job['prompt']}|{job['seed']}".encode()).hexdigest()[:12]
        if os.path.isfile(path) and index.get(job["id"]) == sig:
            continue
        os.makedirs(os.path.dirname(path), exist_ok=True)
        paint(DRAFT["model"], job["prompt"], *DRAFT["size"], job["seed"]).convert("RGB").save(path, quality=90)
        index[job["id"]] = sig
        _save(work(P, "draft", "index.json"), index)
        done += 1
        if say:
            say(job["id"], done, len(todo["stills"]))
    return done


# ---------- made on the rented GPU: the new pictures and the clips ----------
POD = {"klein": (1536, 864), "sdxl": (1344, 768), "wait_picks_s": 600, "clip_frames": (61, 121), "long_s": 6.0,
       "look": ("", "lowres, blurry, watermark, text, letters, logo, deformed, extra limbs, extra fingers, cartoon")}


def pod_batch(folder: str, until: float | None = None, say=print, clock=time.time, sleep=time.sleep) -> dict:
    """The batch on the pod: every new picture in its variants (FLUX.2 klein, then SDXL – which also paints what klein
    could not), then – with the variants picked on the Mac meanwhile (picks.json; the first variant where none is
    named) – the clips. `until`: a time after which no further clip is begun. What is made lands in the folder at
    once; progress.json says how far it is."""
    import render
    todo = _load(os.path.join(folder, "jobs.json"), {"stills": [], "clips": []})
    state = {"state": "stills", "stills": 0, "of": sum(j["variants"] for j in todo["stills"]), "clips": 0,
             "of_clips": len(todo["clips"]), "skipped": [], "t0": clock()}

    def tell(**kw):
        state.update(kw, t=clock())
        _save(os.path.join(folder, "progress.json"), state)

    def still_path(job, v):
        return os.path.join(folder, "stills", f"{job['id']}-{v}.jpg")
    os.makedirs(os.path.join(folder, "stills"), exist_ok=True)

    def missing(model=None):
        return [(j, v) for j in todo["stills"] if model in (None, j["model"]) for v in range(j["variants"])
                if not os.path.isfile(still_path(j, v))]
    state["stills"] = state["of"] - len(missing())

    def paint(model, want):
        tell(model=model)

        def emit(i, img):
            img.convert("RGB").save(still_path(*want[i]), quality=95)
            tell(stills=state["stills"] + 1)
        try:
            (render.make_klein if model == "klein" else render.make_stills)(
                [(j["prompt"], j["seed"] + v) for j, v in want], emit, size=POD[model],
                **({"look": POD["look"]} if model == "sdxl" else {}))
        except Exception as e:  # noqa: BLE001 - one model failing must not cost the other's pictures or the clips
            tell(error=f"{model}: {type(e).__name__}: {str(e)[:200]}")
            return False
        return True
    ok = {model: paint(model, missing(model)) for model in ("klein", "sdxl") if missing(model)}
    if missing() and ok.get("sdxl", True):                    # what klein could not paint, SDXL paints
        paint("sdxl", missing())
    tell(state="picks")
    waited = clock()
    while todo["clips"] and not os.path.isfile(os.path.join(folder, "picks.json")) and clock() - waited < POD["wait_picks_s"]:
        sleep(5)
    picks = _load(os.path.join(folder, "picks.json"), {})
    tell(state="clips")
    took = []
    for c in todo["clips"]:
        out = os.path.join(folder, "clips", c["id"])
        frames = POD["clip_frames"][1 if c["seconds"] > POD["long_s"] else 0]
        if os.path.isfile(os.path.join(out, "done")):
            tell(clips=state["clips"] + 1)
            continue
        if until and took and clock() + max(took) * (2.1 if frames > POD["clip_frames"][0] else 1.0) > until:
            tell(skipped=state["skipped"] + [c["id"]])
            continue
        start = os.path.join(folder, "stills", f"{c['start']}-{int(picks.get(c['start'], 0))}.jpg")
        if not os.path.isfile(start):
            tell(skipped=state["skipped"] + [c["id"]])
            continue
        t = clock()
        try:
            made = render.make_motion(Image.open(start).convert("RGB"), c["action"], c["seed"], frames=frames,
                                      checkpoint=os.path.join(folder, "clips", c["id"] + ".ckpt"))
        except Exception as e:  # noqa: BLE001 - the next clip may still work
            tell(error=f"{c['id']}: {type(e).__name__}: {str(e)[:200]}", skipped=state["skipped"] + [c["id"]])
            continue
        os.makedirs(out, exist_ok=True)
        for i, f in enumerate(made):
            f.convert("RGB").save(os.path.join(out, f"f{i:04d}.jpg"), quality=95)
        open(os.path.join(out, "done"), "w").close()
        took.append((clock() - t) / (2.1 if frames > POD["clip_frames"][0] else 1.0))
        tell(clips=state["clips"] + 1, clip_s=round(took[-1], 1))
    tell(state="done")
    return state


def choose(P: dict, picks: dict) -> int:
    """The picked variant of every new picture becomes the picture the cut shows (the first where none is named)."""
    folder, n = work(P, "stills"), 0
    names = os.listdir(folder) if os.path.isdir(folder) else []
    for sid in sorted({m.group(1) for m in (re.fullmatch(r"(.+)-\d+\.jpg", x) for x in names) if m}):
        src = os.path.join(folder, f"{sid}-{int(picks.get(sid, 0))}.jpg")
        if not os.path.isfile(src):
            src = os.path.join(folder, f"{sid}-0.jpg")
        if os.path.isfile(src):
            Image.open(src).convert("RGB").save(os.path.join(folder, sid + ".jpg"), quality=95)
            n += 1
    return n


def sheet(P: dict, ids: list, variants: int, cell: tuple = (480, 270)) -> Image.Image:
    """The variants of some new pictures side by side, a row per picture – to pick from."""
    out = Image.new("RGB", (cell[0] * variants, cell[1] * max(1, len(ids))), (16, 16, 16))
    draw, font = ImageDraw.Draw(out), _font(18)
    for r, sid in enumerate(ids):
        for v in range(variants):
            path = work(P, "stills", f"{sid}-{v}.jpg")
            if os.path.isfile(path):
                out.paste(ImageOps.fit(Image.open(path).convert("RGB"), cell, Image.LANCZOS), (v * cell[0], r * cell[1]))
            draw.text((v * cell[0] + 7, r * cell[1] + 5), f"{sid}-{v}", fill=(0, 0, 0), font=font)
            draw.text((v * cell[0] + 6, r * cell[1] + 4), f"{sid}-{v}", fill=(255, 255, 255), font=font)
    return out


def smooth_clips(P: dict, factor: int = 2, say=None) -> int:
    """In-between frames for every clip (RIFE, finish.py) – a clip is shown slower than it was made."""
    import finish
    folder, n = work(P, "clips"), 0
    for sid in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        src, dst = os.path.join(folder, sid), os.path.join(folder, sid + "-smooth")
        if sid.endswith("-smooth") or not os.path.isfile(os.path.join(src, "done")) or os.path.isdir(dst):
            continue
        frames = [open(os.path.join(src, x), "rb").read() for x in sorted(os.listdir(src)) if x.endswith(".jpg")]
        more = finish.tween(frames, factor)
        if not more:
            continue
        os.makedirs(dst)
        for i, data in enumerate(more):
            with open(os.path.join(dst, f"f{i:05d}.jpg"), "wb") as f:
                f.write(data)
        n += 1
        if say:
            say(sid)
    return n


# ---------- the command ----------
def _say(text: str, **values) -> None:
    print(i18n.t(text, **values), flush=True)


def tell_story(story: dict, an: dict) -> str:
    """The storyboard as lines to read: chapters, every shot with its time, and the accents."""
    lines = [f"{story.get('title') or '(no title)'} – {story.get('idea', '')}", f"Look: {story.get('look', '')}", ""]
    chapters = {c["bar"]: c for c in story.get("chapters", [])}
    last = -1
    for s in spans(story, an):
        for bar in sorted(b for b in chapters if last < b <= s["bar"]):
            lines += ["", f"== {chapters[bar]['title']} (bar {bar}, {clock(bar_time(an, bar))}) – {chapters[bar]['why']}"]
        last = s["bar"]
        what = s.get("photo") or s.get("prompt", "")
        more = [s["in"] if s["in"] != "cut" else "", s["move"], f"depth {s['depth']}" if "depth" in s else "",
                "to next" if s.get("to") else "", s.get("model", ""), f"same as {s['same']}" if s.get("same") else "",
                s.get("fit", ""), "hits" if s.get("hits") else ""]
        lines.append(f"{clock(s['f0'] / FPS):>7} bar {s['bar']:6.2f} {s['n'] / FPS:5.1f}s {s['id']:<6} {s['kind']:<5} "
                     f"[{', '.join(m for m in more if m)}] {what}" + (f" | moves: {s['action']}" if s.get("action") else "")
                     + (f" ({s['note']})" if s.get("note") else ""))
    if story.get("accents"):
        lines += ["", "Accents: " + ", ".join(f"{a['kind']} at bar {a['bar']:g}" + (f" ({a['use']})" if a.get("use") else "")
                                              for a in story["accents"])]
    return "\n".join(lines)


def _need(P: dict, name: str):
    data = _load(work(P, name))
    if data is None:
        raise SystemExit(i18n.t("{file} is missing in the work folder – run the step before first.", file=name))
    return data


def stage_cmd(o, P: dict, an: dict, pics: list, story: dict) -> int:
    """The commands of the stage's way: plan, sides, probe, film, join."""
    pics = stagefilm.with_faces(P, pics, open_picture, facekeep.find)      # (as the keeper sees them, on this Mac)
    made, bad = stagefilm.plan(P, an, story, pics, getattr(o, "pieces", None))
    for n in made["notes"]:
        print("!", n)
    photos = any(c.get("photo") for c in made["plan"]["chapters"])
    if photos and not facekeep.there() and not stagefilm.keeps(made):
        _say("! No photo is known to show people: no face is listed and this machine cannot look (Apple's Vision).")
    if bad:
        for b in bad:
            print("✗", b)
        _say("The plan does not pass its gate: {n} places to mend. Nothing was written.", n=len(bad))
        return 1
    if o.cmd == "stage-plan":
        missing = stagefilm.prepare_photos(P, made, pics, open_picture)
        print(stageplan.table(made))
        for k, (a, b) in enumerate(made["pieces"]):
            print(f"  {stageplan.name_of(k, a, b)}  {clock(a)} – {clock(b)}")
        ch = made["plan"]["chapters"]
        _say("{motifs} motifs, {photos} photos, {cues} cues, {pieces} pieces. The plan: {file}", motifs=sum(not c.get("photo") for c in ch),
             photos=sum(bool(c.get("photo")) for c in ch), cues=len(made["plan"]["cues"]), pieces=len(made["pieces"]),
             file=stagefilm.stage(P, "plan.json"))
        if missing:
            _say("{n} upright photos have no painted sides yet (stage-sides): {files}", n=len(missing), files=", ".join(missing))
        return 0
    if o.cmd == "stage-sides":
        import render                                         # (the one command of these that paints: PyTorch)
        n = stagefilm.paint_sides(P, pics, open_picture, render.journey_key, o.again, say=lambda f: print(" ", f, flush=True))
        stagefilm.prepare_photos(P, made, pics, open_picture)
        _say("{n} pictures got their sides.", n=n)
        return 0
    if o.cmd == "stage-join":
        lines = None
        if o.takes:
            with open(o.takes, encoding="utf-8") as f:
                lines = f.read().splitlines()
        try:
            takes = stagefilm.pieces_of(P, lines)
        except RuntimeError as e:
            raise SystemExit(str(e)) from None
        if not takes:
            raise SystemExit(i18n.t("Nothing is filmed yet – run stage-film first."))
        code = stagefilm.plan_code(P)
        other = [os.path.basename(t["dir"]) for t in takes if t["plan"] and t["plan"] != code]
        if other:
            _say("Filmed with an earlier plan: {takes}", takes=", ".join(other))
        name = o.name or re.sub(r"[^\w -]", "", story.get("title") or "") or "video"
        got = stagefilm.join(P, song_of(P), made, takes, name, not o.no_title, o.phone_mb, first_s=o.first, last_s=o.last,
                             say=lambda a, b: print(f"  {clock(a / stagefilm.FPS)} / {clock(b / stagefilm.FPS)}", flush=True))
        _say("The video: {file}", file=got["video"])
        if got["phone"]:
            _say("For the phone: {file}", file=got["phone"])
        _say("The sheet: {file}", file=got["sheet"])
        if got["aligned"]:
            _say("Seams laid onto each other (the same photo in both takes): {at}", at=", ".join(clock(s) for s in got["aligned"]))
        return 0
    if stagefilm.keeps(made) and not facekeep.there():
        _say("✗ The plan keeps the people of its photos, but Apple's Vision is not here: film on the Mac.")
        return 1
    stagefilm.prepare_photos(P, made, pics, open_picture)
    try:
        opts = {"playwright": stagefilm.playwright_of(o.playwright), "port": o.port, "wait": o.wait, "level": made["brief"]["level"],
                "busy": [int(x) for x in o.busy.split(",") if x.strip()]}
        def say(what, piece):
            if what == "wait":
                _say("Waiting before {piece}: another Dream paints, or the file STOP is there.", piece=piece)
            else:
                _say("Filming {piece} …", piece=piece)
        if o.cmd == "stage-probe":
            for p in stagefilm.probe(P, song_of(P), made, opts, say=say):
                _say("Probe ({why}, {a} – {b}): {file}", why=p["why"], a=clock(p["from"]), b=clock(p["to"]), file=p["phone"] or p["video"])
            return 0
        only = [x.strip() for x in (o.only or "").split(",") if x.strip()]
        done = stagefilm.film(P, song_of(P), made, opts, only, o.again, say=say)
    except RuntimeError as e:
        print("✗", e)
        return 1
    _say("{n} pieces filmed now, {all} of {total} are there.", n=len(done), total=len(made["pieces"]),
         all=sum(bool(stagefilm.take_of(stagefilm.stage(P, "takes", stageplan.name_of(k, a, b)))) for k, (a, b) in enumerate(made["pieces"])))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="musicvideo.py", description="A music video from a song and pictures of one's own.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def cmd(name, **kw):
        p = sub.add_parser(name, **kw)
        p.add_argument("--dir", required=True, help="the video's folder")
        for k in ("music", "pictures", "work", "out"):
            p.add_argument("--" + k, help=f"the folder of the {k} inside it (default: {k}, or video.json)")
        return p
    p = cmd("analyse")
    p.add_argument("--bpm", type=float)
    p.add_argument("--marks", help='moments to react to: "2:04, 2:56-3:04"')
    p = cmd("pictures")
    p.add_argument("--told", help="a JSON file: what the pictures show ([{file, what, mood, crop}])")
    p = cmd("plan")
    p.add_argument("--rule", action="store_true", help="without Claude")
    cmd("check")
    cmd("draft")
    p = cmd("dream")
    p.add_argument("--only", help="shot ids, comma-separated")
    cmd("wings")
    p = cmd("cut")
    p.add_argument("--preview", action="store_true", help="small, with time, bar and shot written into the picture")
    p.add_argument("--from", dest="first", type=float, default=0.0, help="seconds")
    p.add_argument("--to", dest="last", type=float, help="seconds")
    p.add_argument("--name", help="the file's name in the out folder")
    p = cmd("sheet")
    p.add_argument("--clips", action="store_true", help="only the clips' start pictures")
    p = cmd("choose")
    p.add_argument("--picks", help='a JSON file: {"shot id": variant}')
    cmd("smooth")
    p = cmd("stage-plan")
    p.add_argument("--pieces", type=float, help="about how many seconds one filmed piece has (default: stage.json, 36)")
    p = cmd("stage-sides")
    p.add_argument("--again", action="store_true", help="paint all of them anew")
    for name in ("stage-probe", "stage-film"):
        p = cmd(name)
        p.add_argument("--playwright", help="where Playwright is (default: DREAM_PLAYWRIGHT, or where node finds it)")
        p.add_argument("--port", type=int, default=stagefilm.PORT, help="the port of the Dream that is filmed")
        p.add_argument("--wait", type=int, default=stagefilm.WAIT_MS, help="real milliseconds a frame waits")
        p.add_argument("--busy", default=",".join(map(str, stagefilm.BUSY)), help="ports of other Dreams: while one listens, nothing is filmed")
    p.add_argument("--only", help="pieces, comma-separated (s03 or the whole name)")
    p.add_argument("--again", action="store_true", help="film them anew and keep the earlier takes as a round")
    p = cmd("stage-join")
    p.add_argument("--takes", help="a file naming the takes, a line each: FOLDER [SECOND IT IS SHOWN FROM]")
    p.add_argument("--name", help="the files' name in the out folder")
    p.add_argument("--phone-mb", type=float, default=30.0, help="the phone copy's size at most (0: none)")
    p.add_argument("--no-title", action="store_true")
    p.add_argument("--from", dest="first", type=float, help="seconds")
    p.add_argument("--to", dest="last", type=float, help="seconds")
    p = sub.add_parser("pod")
    p.add_argument("folder")
    p.add_argument("--until", type=float, help="a time (epoch seconds) after which no further clip is begun")
    o = ap.parse_args(argv)
    if o.cmd == "pod":
        st = pod_batch(o.folder, o.until)
        return 0 if st["state"] == "done" else 1
    P = project(o.dir, **{k: getattr(o, k) for k in ("music", "pictures", "work", "out")})
    if o.cmd == "analyse":
        an = analyse(decode(song_of(P)), bpm=o.bpm or P["bpm"], marks=parse_marks(o.marks or P["marks"]))
        _save(work(P, "analysis.json"), an)
        print(tell_song(an))
        return 0
    if o.cmd == "pictures":
        pics = read_pictures(P, _load(o.told, []) if o.told else _load(work(P, "pictures.json"), []))
        _save(work(P, "pictures.json"), pics)
        _say("{n} pictures, {faces} with faces, {told} described.", n=len(pics), faces=sum(bool(p["faces"]) for p in pics),
             told=sum(bool(p["what"]) for p in pics))
        return 0
    an, pics = _need(P, "analysis.json"), _need(P, "pictures.json")
    if o.cmd in ("plan", "check"):
        if o.cmd == "plan":
            story, notes, who, usd = plan(an, pics, P["brief"], rule=o.rule)
            _say("Planned by {who} (Claude: {usd} $).", who=who, usd=f"{usd:.2f}")
        else:
            story, notes = normalise(_need(P, "story.json"), an, pics)
        _save(work(P, "story.json"), story)
        _save(work(P, "jobs.json"), jobs(story, an))
        text = tell_story(story, an)
        with open(work(P, "story.txt"), "w", encoding="utf-8") as f:
            f.write(text + "\n\n" + "\n".join(notes) + "\n")
        print(text)
        for n in notes:
            print("!", n)
        todo = jobs(story, an)
        _say("{shots} shots, {stills} new pictures, {clips} clips.", shots=len(story["shots"]), stills=len(todo["stills"]),
             clips=len(todo["clips"]))
        return 0
    story = _need(P, "story.json")
    if o.cmd.startswith("stage-"):
        return stage_cmd(o, P, an, pics, story)
    if o.cmd == "sheet":
        todo = jobs(story, an)
        ids = [j["id"] for j in todo["stills"] if not o.clips or j["variants"] == LIMITS["variants"]]
        os.makedirs(work(P, "sheets"), exist_ok=True)
        for a in range(0, len(ids), 8):
            sheet(P, ids[a:a + 8], LIMITS["variants"]).save(work(P, "sheets", f"sheet-{a // 8 + 1:02d}.jpg"), quality=88)
        _say("{n} sheets in {dir}", n=math.ceil(len(ids) / 8), dir=work(P, "sheets"))
        return 0
    if o.cmd == "choose":
        _say("{n} pictures chosen.", n=choose(P, _load(o.picks, {}) if o.picks else _load(work(P, "picks.json"), {})))
        return 0
    if o.cmd == "smooth":
        _say("{n} clips got in-between frames.", n=smooth_clips(P, say=lambda sid: print(" ", sid, flush=True)))
        return 0
    if o.cmd == "cut":
        size = PREVIEW_SIZE if o.preview else SIZE
        reel = Reel(P, story, an, pics, size=size, labels=o.preview)
        name = o.name or ("preview.mp4" if o.preview else (re.sub(r"[^\w -]", "", story.get("title") or "") or "video") + ".mp4")
        out = cut(reel, song_of(P), os.path.join(P["out"], name), round(o.first * FPS), round(o.last * FPS) if o.last else None,
                  crf=23 if o.preview else 17,
                  say=lambda a, b, s: print(f"  {clock(a / FPS)} / {clock(b / FPS)}  ({s:.0f} s)", flush=True))
        _say("The video: {file}", file=out)
        return 0
    import render                                             # from here on pictures are painted: PyTorch
    if o.cmd == "draft":
        n = paint_drafts(P, jobs(story, an), lambda m, prompt, w, h, seed: render.make_picture(m, prompt, w, h, seed, refine=False),
                         say=lambda sid, a, b: print(f"  {sid} ({a}/{b})", flush=True))
        _say("{n} drafts painted.", n=n)
    elif o.cmd == "wings":
        _say("{n} pictures got their sides.", n=paint_wings(P, story, pics, render.journey_key, say=lambda f: print(" ", f, flush=True)))
    elif o.cmd == "dream":
        reel = Reel(P, story, an, pics, size=KEY_SIZE)
        only = set((o.only or "").replace(" ", "").split(",")) - {""}
        n = 0
        for k, s in enumerate(reel.shots):
            if s["kind"] == "dream" and (not only or s["id"] in only):
                n += dream_keys(reel, k, render.journey_key, say=lambda sid, a, b: print(f"  {sid} {a}/{b}", flush=True))
        _say("{n} key pictures painted.", n=n)
    return 0


if __name__ == "__main__":
    sys.exit(main())
