"""The music video's trial (scripts/slow_stage.cjs): faces of the input picture are kept while the AI dreams it on.

A renderer started with DREAM_KEEP_FACES=<file> reads that file before every picture ({"amt": 0…1}; no file, or 0: off)
and lays the faces of the picture it was given – found by Apple's Vision on this Mac, their place only – softly over the
picture it painted. The stage sends the input mixed with the dream's last picture, so a kept face stays the person's
from picture to picture, and with a falling amount the dream takes it over. With "people": 0…1 in that file the whole
persons stay as given (Vision's person segmentation: their outline, a little wider, softly) and only what lies around
them is dreamed; where Vision outlines nobody, the faces are kept that strongly instead. Nothing is stored or sent;
without Vision (another system) nothing is kept. No PyTorch."""
from __future__ import annotations

import json
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

FILE = os.environ.get("DREAM_KEEP_FACES", "")
GROW = (1.4, 1.65)          # the kept oval, as a share of the box Vision gives (it ends at the brows and the chin)
SIDE = 640                  # Vision looks at the picture this wide
PEOPLE_SIDE = 1024          # … and this wide for the persons' outline (the mask is as fine as what it is given)
WIDER = 0.004               # the kept persons, wider than their outline by this share of the picture's width …
SOFT = 0.003                # … and running out softly over this share (no hard rim, no painted double beside them)
_vision: dict = {}


def amount(key: str = "amt") -> float:
    """How much of a face ("amt") or of the whole persons ("people") is kept right now, as the file says; 0 without a
    file or with one that cannot be read."""
    if not FILE:
        return 0.0
    try:
        with open(FILE, encoding="utf-8") as f:
            return min(1.0, max(0.0, float(json.load(f).get(key, 0))))
    except (OSError, ValueError, TypeError, AttributeError):
        return 0.0


def _ready() -> bool:
    """Whether Vision is there (asked once)."""
    if _vision.get("off"):
        return False
    if not _vision:
        try:
            import objc
            import Quartz
            import Vision
        except ImportError:
            _vision["off"] = True
            return False
        _vision.update(q=Quartz, v=Vision, pool=objc.autorelease_pool)
    return True


def _buffer(img: Image.Image, w: int):
    """The picture as Vision takes it, w wide → (pixel buffer, w, h); inside an autorelease pool."""
    q = _vision["q"]
    h = max(16, round(img.height * w / img.width))
    rgb = np.asarray(img.convert("RGB").resize((w, h), Image.BILINEAR))
    _, pb = q.CVPixelBufferCreate(None, w, h, q.kCVPixelFormatType_32BGRA, None, None)
    q.CVPixelBufferLockBaseAddress(pb, 0)
    row = q.CVPixelBufferGetBytesPerRow(pb)
    px = np.frombuffer(q.CVPixelBufferGetBaseAddress(pb).as_buffer(row * h), np.uint8).reshape(h, row)
    bgra = np.full((h, w, 4), 255, np.uint8)
    bgra[..., :3] = rgb[..., ::-1]
    px[:, :w * 4] = bgra.reshape(h, w * 4)
    del px
    q.CVPixelBufferUnlockBaseAddress(pb, 0)
    return pb, w, h


def there() -> bool:
    """Whether faces and persons can be kept on this machine at all (Apple's Vision)."""
    return _ready()


def find(img: Image.Image) -> list:
    """[(x0, y0, x1, y1)] as shares of the picture, y from the top; [] where Vision is not there or finds none."""
    if not _ready():
        return []
    v = _vision["v"]
    with _vision["pool"]():
        pb, _, _ = _buffer(img, SIDE)
        ask = v.VNDetectFaceRectanglesRequest.alloc().init()
        hand = v.VNImageRequestHandler.alloc().initWithCVPixelBuffer_options_(pb, None)
        if not hand.performRequests_error_([ask], None)[0]:
            return []
        boxes = [f.boundingBox() for f in ask.results() or []]
        return [(b.origin.x, 1 - b.origin.y - b.size.height, b.origin.x + b.size.width, 1 - b.origin.y) for b in boxes]


def people(img: Image.Image):
    """Where persons are in the picture: a mask ("L", the picture's size, white: a person) from Vision's person
    segmentation; None where Vision is not there, cannot do it or outlines nobody."""
    if not _ready():
        return None
    q, v = _vision["q"], _vision["v"]
    try:
        with _vision["pool"]():
            pb, _, _ = _buffer(img, min(PEOPLE_SIDE, max(64, img.width)))
            ask = v.VNGeneratePersonSegmentationRequest.alloc().initWithCompletionHandler_(None)
            ask.setQualityLevel_(v.VNGeneratePersonSegmentationRequestQualityLevelAccurate)
            ask.setOutputPixelFormat_(q.kCVPixelFormatType_OneComponent8)
            hand = v.VNImageRequestHandler.alloc().initWithCVPixelBuffer_options_(pb, None)
            if not hand.performRequests_error_([ask], None)[0]:
                return None
            seen = ask.results() or []
            if not seen:
                return None
            out = seen[0].pixelBuffer()
            q.CVPixelBufferLockBaseAddress(out, 1)             # (read only)
            w, h, row = q.CVPixelBufferGetWidth(out), q.CVPixelBufferGetHeight(out), q.CVPixelBufferGetBytesPerRow(out)
            a = np.frombuffer(q.CVPixelBufferGetBaseAddress(out).as_buffer(row * h), np.uint8).reshape(h, row)[:, :w].copy()
            q.CVPixelBufferUnlockBaseAddress(out, 1)
    except AttributeError:                                     # (a system whose Vision has no person segmentation)
        return None
    if a.max() < 128:
        return None
    return Image.fromarray(a, "L").resize(img.size, Image.BILINEAR)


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
    return m.filter(ImageFilter.GaussianBlur(max(1.0, widest / 3)))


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


def keep_people(given: Image.Image, painted: Image.Image, who: Image.Image, amt: float) -> Image.Image:
    """The painted picture with the given picture's persons over it (who: their mask), amt strong: a little wider than
    their outline and running out softly, so what was painted of them underneath does not show beside them."""
    if who is None or amt <= 0:
        return painted
    src = given.convert("RGB")
    if src.size != painted.size:
        src = src.resize(painted.size, Image.BILINEAR)
    m = who if who.size == painted.size else who.resize(painted.size, Image.BILINEAR)
    wide, soft = max(1, round(WIDER * painted.width)), max(1.0, SOFT * painted.width)
    m = m.filter(ImageFilter.MaxFilter(2 * wide + 1)).filter(ImageFilter.GaussianBlur(soft))
    if amt < 1:
        m = m.point(lambda v: round(v * amt))
    return Image.composite(src, painted.convert("RGB"), m)


def apply(given, painted):
    """What render.dream hands on: the painted picture, with the given one's persons or faces while the file says so."""
    amt, whole = amount(), amount("people")
    if (amt <= 0 and whole <= 0) or given is None or not isinstance(painted, Image.Image):
        return painted
    out = painted
    if whole > 0:
        who = people(given)
        if who is None:
            amt = max(amt, whole)                              # nobody outlined: at least the faces stay
        else:
            out = keep_people(given, out, who, whole)
    return keep(given, out, find(given), amt) if amt > 0 else out
