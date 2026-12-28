"""The music video's trial (scripts/slow_stage.cjs): faces of the input picture are kept while the AI dreams it on.

A renderer started with DREAM_KEEP_FACES=<file> reads that file before every picture ({"amt": 0…1}; no file, or 0: off)
and lays the faces of the picture it was given – found by Apple's Vision on this Mac, their place only – softly over the
picture it painted. The stage sends the input mixed with the dream's last picture, so a kept face stays the person's
from picture to picture, and with a falling amount the dream takes it over. Nothing is stored or sent; without Vision
(another system) nothing is kept. No PyTorch."""
from __future__ import annotations

import json
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

FILE = os.environ.get("DREAM_KEEP_FACES", "")
GROW = (1.4, 1.65)          # the kept oval, as a share of the box Vision gives (it ends at the brows and the chin)
SIDE = 640                  # Vision looks at the picture this wide
_vision: dict = {}


def amount() -> float:
    """How much of a face is kept right now (the file's "amt"); 0 without a file or with one that cannot be read."""
    if not FILE:
        return 0.0
    try:
        with open(FILE, encoding="utf-8") as f:
            return min(1.0, max(0.0, float(json.load(f).get("amt", 0))))
    except (OSError, ValueError, TypeError, AttributeError):
        return 0.0


def find(img: Image.Image) -> list:
    """[(x0, y0, x1, y1)] as shares of the picture, y from the top; [] where Vision is not there or finds none."""
    if _vision.get("off"):
        return []
    try:
        if not _vision:
            import objc
            import Quartz
            import Vision
            _vision.update(q=Quartz, v=Vision, pool=objc.autorelease_pool)
        q, v = _vision["q"], _vision["v"]
        w = SIDE
        h = max(16, round(img.height * w / img.width))
        rgb = np.asarray(img.convert("RGB").resize((w, h), Image.BILINEAR))
        with _vision["pool"]():
            _, pb = q.CVPixelBufferCreate(None, w, h, q.kCVPixelFormatType_32BGRA, None, None)
            q.CVPixelBufferLockBaseAddress(pb, 0)
            row = q.CVPixelBufferGetBytesPerRow(pb)
            px = np.frombuffer(q.CVPixelBufferGetBaseAddress(pb).as_buffer(row * h), np.uint8).reshape(h, row)
            bgra = np.full((h, w, 4), 255, np.uint8)
            bgra[..., :3] = rgb[..., ::-1]
            px[:, :w * 4] = bgra.reshape(h, w * 4)
            del px
            q.CVPixelBufferUnlockBaseAddress(pb, 0)
            ask = v.VNDetectFaceRectanglesRequest.alloc().init()
            hand = v.VNImageRequestHandler.alloc().initWithCVPixelBuffer_options_(pb, None)
            if not hand.performRequests_error_([ask], None)[0]:
                return []
            boxes = [f.boundingBox() for f in ask.results() or []]
            return [(b.origin.x, 1 - b.origin.y - b.size.height, b.origin.x + b.size.width, 1 - b.origin.y) for b in boxes]
    except ImportError:
        _vision["off"] = True
        return []


def mask(size, boxes) -> Image.Image:
    """Soft ovals over the faces: white where the given picture stays."""
    w, h = size
    m = Image.new("L", (w, h), 0)
    draw = ImageDraw.Draw(m)
    widest = 1.0
    for x0, y0, x1, y1 in boxes:
        cx, cy, rx, ry = (x0 + x1) / 2 * w, (y0 + y1) / 2 * h, (x1 - x0) / 2 * w * GROW[0], (y1 - y0) / 2 * h * GROW[1]
        draw.ellipse([cx - rx, cy - ry * 1.1, cx + rx, cy + ry * 0.9], fill=255)
        widest = max(widest, rx)
    return m.filter(ImageFilter.GaussianBlur(max(1.0, widest / 1.8)))


def keep(given: Image.Image, painted: Image.Image, boxes, amt: float) -> Image.Image:
    """The painted picture with the given picture's faces over it, amt strong."""
    if not boxes or amt <= 0:
        return painted
    src = given.convert("RGB")
    if src.size != painted.size:
        src = src.resize(painted.size, Image.BILINEAR)
    m = mask(painted.size, boxes)
    if amt < 1:
        m = m.point(lambda v: round(v * amt))
    return Image.composite(src, painted.convert("RGB"), m)


def apply(given, painted):
    """What render.dream hands on: the painted picture, with the given one's faces while the file says so."""
    amt = amount()
    if amt <= 0 or given is None or not isinstance(painted, Image.Image):
        return painted
    return keep(given, painted, find(given), amt)
