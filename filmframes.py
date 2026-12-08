"""#342 Training pictures from a film: the candidates a style LoRA of one's own learns from (loratrain.py).

A film (or one scene of it, `--from`/`--to`) is read by ffmpeg on this Mac: a picture every few seconds and the first
picture after a cut, so every shot is there. Of those, what is no good for learning a style goes:

- black and empty pictures, fades and dissolves (too little contrast), blurred ones (far less sharp than the film's
  middle, `BLUR_REL`)
- pictures with subtitles or text burnt in at the bottom (bright letters with a dark edge)
- the film's black bars (letterbox, pillarbox) and a channel's logo in a corner are cut off – the same cut for all
- too small ones (SDXL learns at about one megapixel: `MIN_PIXELS`)
- doubles: the same shot twice (a perceptual hash, `dhash`, or nearly the same colours and layout, `NEAR`)

and of the rest the most different ones are kept – `TARGET` (20–40), each next one the farthest from those kept
already (`diverse`) – with a few spares the owner can take instead. Everything is numpy and Pillow (tested on painted
pictures); only `extract` runs ffmpeg. The film, its pictures and the choice stay on this Mac, in the config folder
(`loratrain.set_dir`), never in this repository."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile

import numpy as np

TARGET = 30                     # pictures kept by default; the owner asks for 20–40
TARGET_RANGE = (20, 40)
SPARES = 15                     # the next most different ones, offered on the review page
MOST = 600                      # candidates read from a film at most (a picture every few seconds)
CUT = 0.3                       # ffmpeg's scene score for a cut
MIN_PIXELS = int(1024 * 1024 * 0.85)   # about SDXL's one megapixel (720p passes, a letterboxed 720p does not)
MIN_SIDE = 640
BLACK = 22.0                    # mean brightness (0–255) below this: black
FLAT = 12.0                     # spread of brightness below this: a fade, fog of a dissolve, an empty picture
BLUR_REL = 0.35                 # a picture far less sharp than the film's middle goes (a fade, a soft focus)
BLUR_MIN = 4.0                  # and every picture below this sharpness (a soft focus, a dissolve)
BAR = 18.0                      # a row darker than this in most pictures is a black bar
DOUBLE = 6                      # bits of the 64-bit hash: closer is the same shot
NEAR = 0.35                     # colours and layout this close: the same shot, moved a little (a pan, a drift)
TEXT = 0.0015                   # share of the bottom band that is letter edges: subtitles
WORK = 320                      # pictures are judged this wide
TEXT_WORK = 960                 # and their bottom band this wide, for letters
LOGO_WORK = 960                 # a logo is looked for this wide, in LOGO_SAMPLE pictures
LOGO_SAMPLE = 60
LOGO_SHARE = 0.004              # share of a corner that must be standing edges


# ---------- reading the film ----------
def probe(video: str) -> dict:
    """Length (s), width, height of a video (ffprobe)."""
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height:format=duration", "-of", "json", video],
                       capture_output=True, text=True, timeout=120, check=False)
    if r.returncode != 0:
        raise ValueError("not a video")
    d = json.loads(r.stdout or "{}")
    s = (d.get("streams") or [{}])[0]
    return {"secs": float((d.get("format") or {}).get("duration") or 0), "w": int(s.get("width") or 0),
            "h": int(s.get("height") or 0)}


def every_s(secs: float, most: int = MOST) -> float:
    """Seconds between two pictures so that a film gives at most `most` (never closer than one second)."""
    return max(1.0, round(secs / max(1, most), 2))


def extract(video: str, out: str, start: float | None = None, end: float | None = None, most: int = MOST) -> list:
    """The candidates of a film into `out` (JPEG, full size): one every `every_s`, and the first picture after a cut
    (not closer than a quarter of that). Returns their paths in film order."""
    info = probe(video)
    secs = (end or info["secs"]) - (start or 0)
    if secs <= 0:
        raise ValueError("empty part")
    gap = every_s(secs, most)
    pick = (f"select='isnan(prev_selected_t)+gte(t-prev_selected_t\\,{gap})"
            f"+gt(scene\\,{CUT})*gte(t-prev_selected_t\\,{gap / 4:.2f})'")
    cmd = ["ffmpeg", "-v", "error", "-nostdin"]
    if start:
        cmd += ["-ss", f"{start:.2f}"]
    cmd += ["-i", video]
    if end:
        cmd += ["-t", f"{secs:.2f}"]
    os.makedirs(out, exist_ok=True)
    cmd += ["-vf", pick, "-fps_mode", "vfr", "-q:v", "2", "-frames:v", str(int(most * 1.5)),
            os.path.join(out, "c%05d.jpg")]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=6 * 3600, check=False)
    if r.returncode != 0:
        raise RuntimeError((r.stderr or "ffmpeg").strip().splitlines()[-1][:200])
    return sorted(os.path.join(out, f) for f in os.listdir(out) if f.endswith(".jpg"))


# ---------- judging one picture ----------
def luma(img, width: int = WORK) -> np.ndarray:
    """The picture's brightness, `width` wide (float, 0–255)."""
    im = img.convert("L")
    w, h = im.size
    im = im.resize((width, max(1, round(h * width / w))))
    return np.asarray(im, dtype=np.float32)


def sharpness(lum: np.ndarray) -> float:
    """The spread of the Laplacian: high for sharp edges, low for blur, fades and dissolves."""
    if lum.shape[0] < 3 or lum.shape[1] < 3:
        return 0.0
    lap = (-4 * lum[1:-1, 1:-1] + lum[:-2, 1:-1] + lum[2:, 1:-1] + lum[1:-1, :-2] + lum[1:-1, 2:])
    return float(lap.std())


def dark_or_flat(lum: np.ndarray) -> str:
    """"black", "flat" or ""."""
    if lum.mean() < BLACK:
        return "black"
    if lum.std() < FLAT:
        return "flat"
    return ""


def subtitled(img) -> bool:
    """Letters burnt in at the bottom: in the lowest quarter, bright (white or yellow) pixels right beside dark ones –
    the outline subtitles have – along a line, more than TEXT of the band."""
    w, h = img.size
    y0 = int(h * 0.72)
    sw = min(w, TEXT_WORK)                              # letters need more than WORK pixels to stay letters
    band = np.asarray(img.convert("RGB").crop((0, y0, w, h)).resize((sw, max(1, round((h - y0) * sw / w)))),
                      dtype=np.int16)
    if band.size == 0:
        return False
    r, g, b = band[..., 0], band[..., 1], band[..., 2]
    bright = ((r > 205) & (g > 205) & (b > 205)) | ((r > 190) & (g > 170) & (b < 110))
    dark = (r + g + b) < 150
    near = np.zeros_like(dark)
    for dy, dx in ((0, 2), (0, -2), (2, 0), (-2, 0), (0, 1), (0, -1)):
        near |= np.roll(np.roll(dark, dy, 0), dx, 1)
    edge = bright & near
    if edge.mean() < TEXT:
        return False
    rows = edge.sum(1)                                  # letters sit on one or two lines, centred
    line = rows > max(2, edge.shape[1] * 0.02)
    cols = np.nonzero(edge.any(0))[0]
    centred = cols.size and abs((cols.min() + cols.max()) / 2 - edge.shape[1] / 2) < edge.shape[1] * 0.2
    return bool(line.sum() >= 2 and centred)


def dhash(img) -> int:
    """64 bits: whether each of 8×8 points is brighter than its right neighbour – the same shot gives nearly the same."""
    a = np.asarray(img.convert("L").resize((9, 8)), dtype=np.int16)
    bits = (a[:, 1:] > a[:, :-1]).flatten()
    return int(sum(1 << i for i, v in enumerate(bits) if v))


def hamming(a: int, b: int) -> int:
    return (a ^ b).bit_count()


def feature(img) -> np.ndarray:
    """What makes two pictures different for the choice: colours and layout of a 6×6 picture, and its brightness."""
    a = np.asarray(img.convert("RGB").resize((6, 6)), dtype=np.float32) / 255.0
    return a.flatten()


# ---------- the film as a whole ----------
def bars(lums: list) -> tuple:
    """The black bars all pictures share: (top, bottom, left, right) as shares of the height and width."""
    if not lums:
        return (0.0, 0.0, 0.0, 0.0)
    h = min(x.shape[0] for x in lums)
    w = min(x.shape[1] for x in lums)
    dark_rows = np.mean([(x[:h].mean(1) < BAR) for x in lums], axis=0) > 0.9
    dark_cols = np.mean([(x[:, :w].mean(0) < BAR) for x in lums], axis=0) > 0.9

    def run(flags):
        n = 0
        for f in flags:
            if not f:
                break
            n += 1
        return n
    top, bottom, left, right = run(dark_rows), run(dark_rows[::-1]), run(dark_cols), run(dark_cols[::-1])
    if top + bottom >= h * 0.8 or left + right >= w * 0.8:   # a dark film, not bars
        return (0.0, 0.0, 0.0, 0.0)
    pad = 2                                                    # bars' edges are soft
    return (min(0.4, (top + pad) / h) if top else 0.0, min(0.4, (bottom + pad) / h) if bottom else 0.0,
            min(0.4, (left + pad) / w) if left else 0.0, min(0.4, (right + pad) / w) if right else 0.0)


def logo(lums: list) -> tuple | None:
    """A channel's logo: a corner where the same edges stand in every picture while the film moves beneath.
    `lums`: the pictures inside the bars, LOGO_WORK wide. (x0, y0, x1, y1) as shares of that part, or None. Needs a
    dozen pictures to tell."""
    if len(lums) < 12:
        return None
    h = min(x.shape[0] for x in lums)
    w = min(x.shape[1] for x in lums)
    stack = np.stack([x[:h, :w] for x in lums])
    spread = stack.std(0)
    if spread.mean() < 10.0:                                  # a film that hardly moves: nothing to tell by
        return None
    mean = stack.mean(0)
    grad = np.abs(np.diff(mean, axis=1, prepend=mean[:, :1])) + np.abs(np.diff(mean, axis=0, prepend=mean[:1]))
    mark = (spread < 12.0) & (grad > 40.0)                    # edges that stand while the film moves
    best = None
    ch, cw = int(h * 0.25), int(w * 0.25)
    for y0, x0 in ((0, 0), (0, w - cw), (h - ch, 0), (h - ch, w - cw)):
        part = mark[y0:y0 + ch, x0:x0 + cw]
        if part.mean() < LOGO_SHARE:
            continue
        ys, xs = np.nonzero(part)
        box = ((x0 + xs.min()) / w, (y0 + ys.min()) / h, (x0 + xs.max() + 1) / w, (y0 + ys.max() + 1) / h)
        if best is None or part.mean() > best[0]:
            best = (part.mean(), box)
    return best[1] if best else None


def crop_box(size: tuple, bar: tuple, mark: tuple | None) -> tuple:
    """The part of a picture kept: inside the bars, and with the band that holds the logo cut off (the side that costs
    less of the picture)."""
    w, h = size
    top, bottom, left, right = bar
    x0, y0, x1, y1 = left * w, top * h, w - right * w, h - bottom * h
    if mark:                                                 # the logo's box is a share of the part inside the bars
        pw, ph = x1 - x0, y1 - y0
        lx0, ly0, lx1, ly1 = x0 + mark[0] * pw, y0 + mark[1] * ph, x0 + mark[2] * pw, y0 + mark[3] * ph
        gap = 0.01 * w
        cuts = []                                            # (area lost, new box)
        if ly1 < h / 2:
            cuts.append(((ly1 + gap - y0) * (x1 - x0), (x0, max(y0, ly1 + gap), x1, y1)))
        else:
            cuts.append(((y1 - (ly0 - gap)) * (x1 - x0), (x0, y0, x1, min(y1, ly0 - gap))))
        if lx1 < w / 2:
            cuts.append(((lx1 + gap - x0) * (y1 - y0), (max(x0, lx1 + gap), y0, x1, y1)))
        else:
            cuts.append(((x1 - (lx0 - gap)) * (y1 - y0), (x0, y0, min(x1, lx0 - gap), y1)))
        x0, y0, x1, y1 = min(cuts)[1]
    return (round(x0), round(y0), round(x1), round(y1))


def big_enough(size: tuple, min_pixels: int = MIN_PIXELS) -> bool:
    w, h = size
    return w * h >= min_pixels and min(w, h) >= MIN_SIDE


def diverse(feats: list, n: int, first: int = 0) -> list:
    """`n` indices, each next one the farthest (in `feats`) from all chosen so far – starting with `first`."""
    if not feats:
        return []
    f = np.stack(feats)
    chosen = [first]
    dist = np.linalg.norm(f - f[first], axis=1)
    while len(chosen) < min(n, len(feats)):
        i = int(dist.argmax())
        if dist[i] <= 0:
            break
        chosen.append(i)
        dist = np.minimum(dist, np.linalg.norm(f - f[i], axis=1))
    return chosen


def choose(paths_: list, target: int = TARGET, spares: int = SPARES, min_pixels: int = MIN_PIXELS) -> dict:
    """The whole judgement over the candidates (paths in film order): {"keep": [(path, box)], "spare": [(path, box)],
    "why": {reason: count}, "box": the shared crop, "size": its size}. Pure but for reading the pictures."""
    from PIL import Image
    target = max(TARGET_RANGE[0], min(TARGET_RANGE[1], int(target)))
    why = {"black": 0, "flat": 0, "blurred": 0, "subtitles": 0, "small": 0, "double": 0}
    seen, lums = [], []
    for p in paths_:
        with Image.open(p) as im:
            im.load()
            lum = luma(im)
            seen.append({"path": p, "size": im.size, "lum": lum})
            lums.append(lum)
    lit = [s for s in seen if not dark_or_flat(s["lum"])]
    bar = bars([s["lum"] for s in lit])
    sample = lit[::max(1, len(lit) // LOGO_SAMPLE)][:LOGO_SAMPLE]
    inner = []
    for s in sample:
        with Image.open(s["path"]) as im:
            box = crop_box(im.size, bar, None)
            inner.append(luma(im.convert("RGB").crop(box), LOGO_WORK))
    mark = logo(inner)
    alive = []
    for s in seen:
        bad = dark_or_flat(s["lum"])
        if bad:
            why[bad] += 1
            continue
        box = crop_box(s["size"], bar, mark)
        if not big_enough((box[2] - box[0], box[3] - box[1]), min_pixels):
            why["small"] += 1
            continue
        with Image.open(s["path"]) as im:
            part = im.convert("RGB").crop(box)
        if subtitled(part):
            why["subtitles"] += 1
            continue
        s.update(box=box, sharp=sharpness(luma(part)), hash=dhash(part), feat=feature(part))
        alive.append(s)
    if alive:
        sharp = sorted(s["sharp"] for s in alive)
        floor = max(BLUR_MIN, BLUR_REL * sharp[len(sharp) // 2])
        kept = [s for s in alive if s["sharp"] >= floor]
        why["blurred"] += len(alive) - len(kept)
        alive = kept
    unique = []
    for s in sorted(alive, key=lambda s: -s["sharp"]):      # of two doubles the sharper stays
        if any(hamming(s["hash"], u["hash"]) <= DOUBLE or float(np.linalg.norm(s["feat"] - u["feat"])) < NEAR
               for u in unique):
            why["double"] += 1
            continue
        unique.append(s)
    order = diverse([u["feat"] for u in unique], target + spares)
    picked = [unique[i] for i in order]
    keep = sorted(picked[:target], key=lambda s: paths_.index(s["path"]))
    spare = picked[target:]
    box = crop_box(seen[0]["size"], bar, mark) if seen else (0, 0, 0, 0)
    return {"keep": [(s["path"], s["box"]) for s in keep], "spare": [(s["path"], s["box"]) for s in spare],
            "why": why, "candidates": len(paths_), "bars": bar, "logo": mark,
            "size": [box[2] - box[0], box[3] - box[1]]}


def from_film(video: str, dest: str, start: float | None = None, end: float | None = None, target: int = TARGET,
              min_pixels: int = MIN_PIXELS) -> dict:
    """Reads the film, judges the candidates and writes the chosen ones (cut, JPEG) to dest/pictures and the spares to
    dest/spare. The candidates are gone afterwards. Returns the judgement without the paths."""
    from PIL import Image
    with tempfile.TemporaryDirectory(prefix="dream-frames-") as tmp:
        cands = extract(video, tmp, start, end)
        res = choose(cands, target, min_pixels=min_pixels)
        names = {}
        for kind in ("keep", "spare"):
            folder = os.path.join(dest, "pictures" if kind == "keep" else "spare")
            os.makedirs(folder, mode=0o700, exist_ok=True)
            for p, box in res[kind]:
                name = "f" + os.path.basename(p)[1:]
                with Image.open(p) as im:
                    im.convert("RGB").crop(box).save(os.path.join(folder, name), "JPEG", quality=95)
                names.setdefault(kind, []).append(name)
    return {"keep": names.get("keep", []), "spare": names.get("spare", []), "why": res["why"],
            "candidates": res["candidates"], "bars": res["bars"], "logo": res["logo"], "size": res["size"]}


def have_ffmpeg() -> bool:
    return bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))
