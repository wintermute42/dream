"""#380: people stay real, only their surroundings dream – where the persons in a picture are, and how the stage's
picture keeps them.

- `outline` finds every person of a picture with Apple's Vision (its person segmentation, on this Mac like the depth
  model's faces; no PyTorch, no network, nothing kept): a soft mask, white where somebody is. Without Vision (another
  system, DREAM_PEOPLE=off) there is none and nothing is kept. It runs in the live depth process (depthfeed.py, route
  `POST /depth/people`, this Mac only); the stage lays the very picture it asked about over the dream inside that mask
  (static/keeppeople.js, drawn by gl-stage.js), so a person moves as fast as their camera, not as the AI's pictures.
- `widen` and `lay` are the same for the Syphon source (output.py): plain numbers, tested without Vision.

The quality Vision works at is `QUALITY` (DREAM_PEOPLE_QUALITY: fast, balanced or accurate) – measured on the Mac
(README "People stay real")."""
from __future__ import annotations

import importlib.util
import io
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

QUALITIES = ("fast", "balanced", "accurate")
QUALITY = os.environ.get("DREAM_PEOPLE_QUALITY", "balanced")
QUALITY = QUALITY if QUALITY in QUALITIES else "balanced"
SIDE = 512                  # Vision looks at the picture at most this wide (the mask is as fine as what it is given)
MASK_SIDE = 320             # the longer side of the mask the stage gets
SOMEBODY = 128              # a mask without a place this sure is nobody
WIDER = 0.006               # the kept persons, wider than their outline by this share of the picture's width …
SOFT = 0.006                # … and running out softly over this share: no hard rim, nothing painted of them beside them
_vision: dict = {}


def available() -> bool:
    return (sys.platform == "darwin" and os.environ.get("DREAM_PEOPLE") != "off"
            and all(importlib.util.find_spec(m) is not None for m in ("Quartz", "Vision", "objc")))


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


def _buffer(rgb: np.ndarray):
    """The picture as Vision takes it (a pixel buffer); inside an autorelease pool."""
    q = _vision["q"]
    h, w = rgb.shape[:2]
    _, pb = q.CVPixelBufferCreate(None, w, h, q.kCVPixelFormatType_32BGRA, None, None)
    q.CVPixelBufferLockBaseAddress(pb, 0)
    row = q.CVPixelBufferGetBytesPerRow(pb)
    px = np.frombuffer(q.CVPixelBufferGetBaseAddress(pb).as_buffer(row * h), np.uint8).reshape(h, row)
    bgra = np.full((h, w, 4), 255, np.uint8)
    bgra[..., :3] = rgb[..., ::-1]
    px[:, :w * 4] = bgra.reshape(h, w * 4)
    del px
    q.CVPixelBufferUnlockBaseAddress(pb, 0)
    return pb


def fitted(img: Image.Image) -> np.ndarray:
    """The picture as Vision is given it: RGB, at most SIDE wide (never larger than it is)."""
    w = min(SIDE, img.width)
    h = max(16, round(img.height * w / img.width))
    return np.asarray(img.convert("RGB").resize((w, h), Image.BILINEAR))


def outline(rgb: np.ndarray, quality: str = QUALITY) -> np.ndarray | None:
    """Where persons are: a mask (rows × columns, 8 bit, white: a person) of Vision's size; None where Vision is not there,
    cannot do it or outlines nobody."""
    if not _ready():
        return None
    q, v = _vision["q"], _vision["v"]
    level = {"fast": v.VNGeneratePersonSegmentationRequestQualityLevelFast,
             "balanced": v.VNGeneratePersonSegmentationRequestQualityLevelBalanced}.get(
        quality, v.VNGeneratePersonSegmentationRequestQualityLevelAccurate)
    try:
        with _vision["pool"]():
            # (the plain init is not available for this request: only the one with a completion handler)
            ask = v.VNGeneratePersonSegmentationRequest.alloc().initWithCompletionHandler_(None)
            ask.setQualityLevel_(level)
            ask.setOutputPixelFormat_(q.kCVPixelFormatType_OneComponent8)
            hand = v.VNImageRequestHandler.alloc().initWithCVPixelBuffer_options_(_buffer(rgb), None)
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
    return a if a.max() >= SOMEBODY else None


def pack(mask: np.ndarray, w: int, h: int) -> bytes:
    """The mask as the stage gets it: a grey JPEG in the picture's shape, MASK_SIDE long."""
    k = MASK_SIDE / max(w, h)
    size = max(8, round(w * k)), max(8, round(h * k))
    out = io.BytesIO()
    Image.fromarray(mask, "L").resize(size, Image.BILINEAR).save(out, "JPEG", quality=85)
    return out.getvalue()


def live_mask(jpeg: bytes) -> bytes:
    """Asked of the live depth process: the mask of the persons in this picture, or b"" (nobody, or no Vision).
    Raises ValueError for what is not a picture."""
    try:
        img = Image.open(io.BytesIO(jpeg))
        img.load()
    except (OSError, Image.DecompressionBombError) as e:
        raise ValueError("not a picture") from e
    mask = outline(fitted(img))
    return pack(mask, *img.size) if mask is not None else b""


def live_ready() -> bool:
    """Vision's model is loaded with its first picture (about 3 s): done once, on a blank picture."""
    outline(np.zeros((288, SIDE, 3), np.uint8))
    return True


# ---------- the same for the Syphon source: plain numbers ----------
def widen(mask: Image.Image, w: int, h: int) -> np.ndarray:
    """The mask (any size) at w × h, a little wider than the outline and running out softly: 0…256 per pixel."""
    m = mask.convert("L")
    grow, soft = max(1, round(WIDER * m.width)), max(1.0, SOFT * m.width)
    m = m.filter(ImageFilter.MaxFilter(2 * grow + 1)).filter(ImageFilter.GaussianBlur(soft))
    a = np.asarray(m.resize((w, h), Image.BILINEAR), np.uint16)
    return a + (a >> 7)                                        # 255 → 256: fully kept


def lay(dream: np.ndarray, frame: np.ndarray, alpha: np.ndarray) -> np.ndarray:
    """The dream (rows × columns × 3 or 4, 8 bit) with the frame's persons over it (frame: the same shape, alpha: 0…256)."""
    if dream.shape[:2] != frame.shape[:2] or dream.shape[:2] != alpha.shape:
        return dream
    a = alpha[..., None]
    out = dream.copy()
    c = min(3, dream.shape[2], frame.shape[2])
    out[..., :c] = ((dream[..., :c].astype(np.uint16) * (256 - a) + frame[..., :c].astype(np.uint16) * a) >> 8).astype(np.uint8)
    return out


def pair_for(frame_jpeg: bytes, mask_jpeg: bytes, k: float, size: tuple, master: float = 1.0):
    """(frame, alpha) at size (w, h) for `lay`, k strong and dimmed like the dream (master) – or None for what is not
    two pictures."""
    try:
        w, h = size
        frame = Image.open(io.BytesIO(frame_jpeg)).convert("RGB").resize((w, h), Image.BILINEAR)
        alpha = widen(Image.open(io.BytesIO(mask_jpeg)), w, h)
    except (OSError, ValueError, Image.DecompressionBombError):
        return None
    f = np.asarray(frame)
    if master < 1:
        f = (f.astype(np.float32) * max(0.0, master)).astype(np.uint8)
    k = min(1.0, max(0.0, float(k)))
    return np.ascontiguousarray(f), (alpha.astype(np.float32) * k).astype(np.uint16)
