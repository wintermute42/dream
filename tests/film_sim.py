"""#342 A painted film for the tests of filmframes.py: shots of invented, different pictures (shapes, colours,
gradients), with black bars, a logo in a corner, a black gap, a fade and a stretch with subtitles – nothing real."""
from __future__ import annotations

import os
import random
import subprocess

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1920, 1080
BAR = 140                       # letterbox: 1920×800 of picture


def shot_picture(k: int, t: float, size=(W, H), bars=True, logo=True, subtitle=False, blur=0):
    rnd = random.Random(k)
    w, h = size
    im = Image.new("RGB", size, (0, 0, 0))
    top, bottom = (BAR, h - BAR) if bars else (0, h)
    sky = tuple(rnd.randrange(40, 230) for _ in range(3))
    ground = tuple(rnd.randrange(20, 200) for _ in range(3))
    d = ImageDraw.Draw(im)
    horizon = top + int((bottom - top) * rnd.uniform(0.3, 0.7))
    for y in range(top, bottom):                                   # a gradient sky and ground
        a = (y - top) / max(1, bottom - top)
        c = sky if y < horizon else ground
        d.line([(0, y), (w, y)], fill=tuple(int(v * (0.6 + 0.5 * a)) % 256 for v in c))
    for i in range(rnd.randrange(4, 9)):                           # shapes that drift with t
        x = int((rnd.uniform(0, w) + t * rnd.uniform(-40, 40)) % w)
        y = rnd.randrange(top + 20, bottom - 20)
        r = rnd.randrange(30, 160)
        col = tuple(rnd.randrange(256) for _ in range(3))
        (d.ellipse if i % 2 else d.rectangle)([x - r, y - r // 2, x + r, y + r // 2], fill=col, outline=(0, 0, 0), width=4)
    if blur:
        im = im.filter(ImageFilter.GaussianBlur(blur))
        d = ImageDraw.Draw(im)
    if bars:                                                       # the bars stay black whatever was drawn
        d.rectangle([0, 0, w, top - 1], fill=(0, 0, 0))
        d.rectangle([0, bottom, w, h], fill=(0, 0, 0))
    if logo:                                                       # the same small mark in the top right corner
        d.rectangle([w - 210, top + 30, w - 60, top + 90], outline=(240, 240, 240), width=5)
        d.line([w - 200, top + 60, w - 70, top + 60], fill=(240, 240, 240), width=5)
    if subtitle:
        font = ImageFont.load_default(size=52)
        text = "where the river turns we wait"
        tw = d.textlength(text, font=font)
        d.text(((w - tw) / 2, bottom - 120), text, font=font, fill=(255, 255, 255), stroke_width=4, stroke_fill=(0, 0, 0))
    return im


def make_film(path: str, shots: int = 24, secs_per_shot: float = 3.0, fps: int = 4, size=(W, H), bars=True,
              logo=True) -> dict:
    """Writes the film (H.264) and returns what is in it: shot numbers with subtitles, black and blurred."""
    frames = os.path.join(os.path.dirname(path), "film-frames")
    os.makedirs(frames, exist_ok=True)
    n, subtitled, black, blurred = 0, set(range(5, 8)), {10}, {14}
    for k in range(shots):
        per = int(secs_per_shot * fps)
        for f in range(per):
            if k in black:
                im = Image.new("RGB", size, (0, 0, 0))
            else:
                im = shot_picture(k, f / fps, size, bars, logo, subtitle=k in subtitled, blur=12 if k in blurred else 0)
            im.save(os.path.join(frames, f"{n:05d}.png"))
            n += 1
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(fps), "-i", os.path.join(frames, "%05d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", path], check=True)
    return {"shots": shots, "subtitled": subtitled, "black": black, "blurred": blurred}
