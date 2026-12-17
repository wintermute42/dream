"""The depth of Dream's pictures (#347, #344): how near every place of a picture is, as maps the stage's light reads.

One model for everything – Depth Anything V2 Small (Apache 2.0) as Apple's Core ML package. It runs on the Neural
Engine, so it takes nothing from the graphics card the dream is painted on (about 30 ms per picture) and loads no
PyTorch. It is fetched once, at a fixed revision, and kept compiled in the state folder.

A map is a small JPEG of its picture: red is how near a place is (bright = near), green and blue are which way its
surface faces (128 = towards the viewer) – worked out here from the fine numbers, because eight bits of nearness alone
would show steps. Beside it goes where faces are (Apple's Vision, on this Mac like the model; only their place, at most
four, never who it is), so that the stage keeps its patterns off them.

Two ways lead to a map:
- live (`live_map`, in a process of its own that depthfeed.py keeps): the picture the dream has just painted.
- ahead (`uv run python depth.py ahead`): every clip of the library and every picture or clip in the media folder gets its
  maps as soon as it exists – started by Dream and by the subconscious. One file per source in the state folder
  (`depth/ahead-<version>/<key>.dpt`), never beside the owner's video; smoothed in time both ways, so nothing flickers.

Without a Mac, without the package or with DREAM_DEPTH=off there is no depth and everything else works as before."""
import concurrent.futures
import contextlib
import fcntl
import importlib.util
import io
import json
import math
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import time

import numpy as np
from PIL import Image

import paths

REPO = "apple/coreml-depth-anything-v2-small"
REVISION = "cfef6f6f2a70783dedc0bfae40cecbc2052285d3"
PACKAGE = "DepthAnythingV2SmallF16.mlpackage"
W, H = 518, 392                  # the picture the model takes
SIDE = 384                       # the longer side of a map
RANGE = (1.0, 99.5)              # percentiles: what counts as farthest and nearest
SPAN = 0.25                      # a picture with less depth than this stays as flat as it is
RELIEF = 9.0                     # how strongly a slope tilts the surface
JUMP = 0.035                     # a step in depth (per map pixel) that is an edge between two things, not a slope
FPS = 12                         # maps per second of a clip
MAX_S = 600                      # a longer video gets none (it would take minutes and much room)
CHUNK, LAP = 240, 24             # maps smoothed together, and how many of them the next chunk looks at again
MAGIC = b"DRMZ"
VERSION = 2                      # (2: with the faces) – part of the folder's name, so all maps are made anew
FACES = 4                        # at most this many faces, the largest first
FACE_GAP = 3                     # so many pictures of a clip a face may be missed and still counts as there
PICTURES = (".jpg", ".jpeg", ".png", ".webp", ".gif")
VIDEOS = (".mp4", ".m4v", ".mov", ".webm")
SETTLES_S = 1.1                  # live: how slowly the range of a running dream or a camera is followed
SETTLE_S = 2.0                   # a file that is still being written is left alone


# ---------- maps: plain numbers, no model ----------
def _box(a: np.ndarray, r: int) -> np.ndarray:
    """The mean over a window of 2r+1 around every point (the edge repeats)."""
    n = 2 * r + 1
    for axis in (0, 1):
        p = np.pad(a, [(r + 1, r) if x == axis else (0, 0) for x in (0, 1)], mode="edge").astype(np.float64)
        c = np.cumsum(p, axis=axis)
        hi, lo = [slice(None)] * 2, [slice(None)] * 2
        hi[axis], lo[axis] = slice(n, None), slice(None, -n)
        a = ((c[tuple(hi)] - c[tuple(lo)]) / n).astype(np.float32)
    return a


def map_size(w: int, h: int) -> tuple:
    """(width, height) of the map of a picture of w × h: its shape, SIDE long."""
    k = SIDE / max(w, h)
    return max(8, round(w * k)), max(8, round(h * k))


def fitted(img: Image.Image) -> np.ndarray:
    """The picture as the model takes it. A wide or square one is stretched to W × H; an upright one keeps its shape
    between black bars (stretched, a person would be twice as wide)."""
    if img.width >= img.height:
        return np.asarray(img.convert("RGB").resize((W, H), Image.BILINEAR))
    inner = upright(img.width, img.height)
    out = np.zeros((H, W, 3), np.uint8)
    x = (W - inner) // 2
    out[:, x:x + inner] = np.asarray(img.convert("RGB").resize((inner, H), Image.BILINEAR))
    return out


def upright(w: int, h: int) -> int:
    return max(2, round(H * w / h / 2) * 2)


def unfitted(raw: np.ndarray, w: int, h: int) -> np.ndarray:
    """The model's answer for a picture of w × h, in the map's size (the bars of an upright picture taken off)."""
    if w < h:
        inner = upright(w, h)
        x = (raw.shape[1] - inner) // 2
        raw = raw[:, x:x + inner]
    return np.asarray(Image.fromarray(np.ascontiguousarray(raw, np.float32)).resize(map_size(w, h), Image.BILINEAR))


def reach(raw: np.ndarray) -> tuple:
    """(farthest, nearest) of a map, without its outliers."""
    lo, hi = np.percentile(raw[::2, ::2], RANGE)
    return float(lo), float(hi)


def near(raw: np.ndarray, lo: float, hi: float) -> np.ndarray:
    """0 (far) … 1 (near); a picture without depth gives nearly nothing instead of its noise blown up."""
    return np.clip((raw - lo) / max(hi - lo, SPAN), 0.0, 1.0).astype(np.float32)


def facing(z: np.ndarray) -> tuple:
    """Which way the surface faces at every place: x (right) and y (down), -1 … 1. At an edge between two things there
    is no surface, so it faces the viewer there – no bright or dark line runs around a figure."""
    gy, gx = np.gradient(_box(z, 2))
    keep = RELIEF * max(z.shape) / SIDE / (1.0 + (np.hypot(gx, gy) / JUMP) ** 2)
    nx, ny = -gx * keep, -gy * keep
    n = np.sqrt(nx * nx + ny * ny + 1.0)
    return _box(nx / n, 1), _box(ny / n, 1)


def pack_map(z: np.ndarray) -> bytes:
    """A map as it travels (see the top)."""
    nx, ny = facing(z)
    rgb = np.stack((z, nx * 0.5 + 0.5, ny * 0.5 + 0.5), axis=-1)
    buf = io.BytesIO()
    Image.fromarray((np.clip(rgb, 0, 1) * 255 + 0.5).astype(np.uint8)).save(buf, "JPEG", quality=90, subsampling=0)
    return buf.getvalue()


def centre(z: np.ndarray) -> tuple:
    """Where the near things are, as shares of the picture: the light goes around them."""
    w = np.clip(z - np.median(z, axis=1, keepdims=True) - 0.05, 0, None)     # what stands out beside itself: not the floor
    total = float(w.sum())
    if total < 1e-3 * z.size:
        return 0.5, 0.5
    h, wd = z.shape
    return (round(float((w.sum(0) * (np.arange(wd) + 0.5)).sum() / total / wd), 3),
            round(float((w.sum(1) * (np.arange(h) + 0.5)).sum() / total / h), 3))


def placed(boxes: list, w: int, h: int) -> list:
    """Faces as the model's picture holds them (x, y, width, height as shares, y from below, as Vision counts) → their
    middle and half size as shares of the picture of w × h, the largest first."""
    out = []
    for x, y, bw, bh in boxes:
        if w < h:                                        # the bars of an upright picture taken off
            inner = upright(w, h) / W
            x, bw = (x - (1 - inner) / 2) / inner, bw / inner
        out.append([round(v, 3) for v in (x + bw / 2, 1 - y - bh * 0.55, bw * 0.55, bh * 0.6)])   # (the box ends at the brows)
    return sorted(out, key=lambda f: -f[2] * f[3])[:FACES]


def bridged(faces: list) -> list:
    """The faces of a shot's pictures, picture by picture; where one has none it takes those of a close neighbour."""
    out = []
    for i, f in enumerate(faces):
        near_by = (faces[j] for n in range(1, FACE_GAP + 1) for j in (i - n, i + n) if 0 <= j < len(faces) and faces[j])
        out.append(f or next(near_by, []))
    return out


def small_grey(img: Image.Image, size: tuple) -> np.ndarray:
    return np.asarray(img.convert("L").resize(size, Image.BOX), np.float32) / 255.0


def is_cut(a: np.ndarray, b: np.ndarray) -> bool:
    """Two neighbouring pictures of a clip that have nothing to do with each other: a new shot. Compared coarsely and
    without their overall brightness, so neither a movement nor a flash counts."""
    s = (16, 9)
    p, q = (np.asarray(Image.fromarray(x).resize(s, Image.BOX)) for x in (a, b))
    p, q = p - p.mean(), q - q.mean()
    size = float(np.abs(p).mean() + np.abs(q).mean())
    return float(np.abs(p - q).mean()) > max(0.04, 0.6 * size)


def _along(v: np.ndarray, r: int) -> np.ndarray:
    """A row of numbers, each the mean of its neighbours within r (fewer at the ends)."""
    c = np.concatenate(([0.0], np.cumsum(v)))
    i = np.arange(len(v))
    lo, hi = np.maximum(0, i - r), np.minimum(len(v), i + r + 1)
    return (c[hi] - c[lo]) / (hi - lo)


def calm(raws: list, greys: list) -> list:
    """The maps of one shot without flicker: the range they are measured in changes slowly, and every place follows
    its neighbours in time, forward and backward – slowly where the picture stands still, at once where it moves."""
    if not raws:
        return []
    ends = np.array([reach(r) for r in raws])
    lo, hi = _along(ends[:, 0], FPS), _along(ends[:, 1], FPS)
    zs = [near(r, a, b) for r, a, b in zip(raws, lo, hi)]
    if len(zs) < 2:
        return zs
    moved = [np.clip((_box(np.abs(b - a), 3) - 0.015) / 0.06, 0, 1) * 0.7 + 0.25 for a, b in zip(greys, greys[1:])]
    there = [zs[0]]
    for z, m in zip(zs[1:], moved):
        there.append(there[-1] + (z - there[-1]) * m)
    out = [zs[-1]]
    for z, m in zip(zs[-2::-1], moved[::-1]):
        out.append(out[-1] + (z - out[-1]) * m)
    out.reverse()
    return [(a + b) / 2 for a, b in zip(there, out)]


# ---------- the model ----------
class ModelError(Exception):
    """The model itself does not work (never the fault of a clip: nothing is marked)."""


def folder() -> str:
    return os.path.join(paths.state_dir(), "depth")


def available() -> bool:
    return (sys.platform == "darwin" and os.environ.get("DREAM_DEPTH") != "off"
            and all(importlib.util.find_spec(m) is not None for m in ("CoreML", "Quartz", "Vision")))


def model_path() -> str:
    return os.path.join(folder(), f"model-{REVISION[:12]}.mlmodelc")


def fetch_model() -> str:
    """The compiled model; the first time it is fetched (about 50 MB) and compiled, which takes a moment."""
    out = model_path()
    if os.path.isdir(out):
        return out
    import CoreML
    from Foundation import NSURL
    from huggingface_hub import snapshot_download
    os.makedirs(folder(), mode=0o700, exist_ok=True)
    with locked("model"):                                # live and ahead may both want it
        if os.path.isdir(out):
            return out
        src = os.path.join(snapshot_download(REPO, revision=REVISION, allow_patterns=[PACKAGE + "/*"]), PACKAGE)
        with tempfile.TemporaryDirectory(dir=folder()) as tmp:
            package = os.path.join(tmp, PACKAGE)
            shutil.copytree(src, package)                # Core ML does not follow the cache's links to the weights
            url, err = CoreML.MLModel.compileModelAtURL_error_(NSURL.fileURLWithPath_(package), None)
            if url is None:
                raise ModelError(f"the depth model could not be compiled: {err}")
            shutil.copytree(url.path(), os.path.join(tmp, "compiled"))
            shutil.rmtree(url.path(), ignore_errors=True)
            os.replace(os.path.join(tmp, "compiled"), out)
    return out


class Engine:
    """The model, loaded: a picture of W × H in, how near every place is out (bigger = nearer, its own scale); `faces`:
    where faces are in it."""

    def __init__(self):
        import CoreML
        import objc
        import Quartz
        import Vision
        from Foundation import NSURL
        self.ml, self.q, self.vision, self.pool = CoreML, Quartz, Vision, objc.autorelease_pool
        conf = CoreML.MLModelConfiguration.alloc().init()
        conf.setComputeUnits_(CoreML.MLComputeUnitsCPUAndNeuralEngine)    # never the graphics card: the dream needs it
        self.model, err = CoreML.MLModel.modelWithContentsOfURL_configuration_error_(
            NSURL.fileURLWithPath_(fetch_model()), conf, None)
        if self.model is None:
            raise ModelError(f"the depth model could not be loaded: {err}")
        # everything once, here: the frameworks' names are looked up at their first use, and two threads doing that at the
        # same moment (`Live`: the depth and the faces) can fail with a KeyError
        blank = np.zeros((H, W, 3), np.uint8)
        self(blank)
        self._look(blank)

    def _buffer(self, rgb: np.ndarray):
        q = self.q
        _, pb = q.CVPixelBufferCreate(None, W, H, q.kCVPixelFormatType_32BGRA, None, None)
        q.CVPixelBufferLockBaseAddress(pb, 0)
        row = q.CVPixelBufferGetBytesPerRow(pb)
        px = np.frombuffer(q.CVPixelBufferGetBaseAddress(pb).as_buffer(row * H), np.uint8).reshape(H, row)
        bgra = np.full((H, W, 4), 255, np.uint8)
        bgra[..., :3] = rgb[..., ::-1]
        px[:, :W * 4] = bgra.reshape(H, W * 4)
        del px
        q.CVPixelBufferUnlockBaseAddress(pb, 0)
        return pb

    def faces(self, rgb: np.ndarray) -> list:
        """[(x, y, width, height)] as shares, y from below. A face that fills the picture is only found with room around
        it: where none is found the picture is looked at once more, half as large on grey."""
        got = self._look(rgb)
        if not got:
            small = np.full_like(rgb, 110)
            small[H // 4:H // 4 + H // 2, W // 4:W // 4 + W // 2] = np.asarray(
                Image.fromarray(rgb).resize((W // 2, H // 2), Image.BOX))
            x0, y0 = W // 4 / W, 1 - (H // 4 + H // 2) / H
            got = [((x - x0) * 2, (y - y0) * 2, w * 2, h * 2) for x, y, w, h in self._look(small)]
        return got

    def _look(self, rgb: np.ndarray) -> list:
        """A picture Vision cannot read has no faces: the map counts."""
        with self.pool():
            ask = self.vision.VNDetectFaceRectanglesRequest.alloc().init()
            hand = self.vision.VNImageRequestHandler.alloc().initWithCVPixelBuffer_options_(self._buffer(rgb), None)
            if not hand.performRequests_error_([ask], None)[0]:
                return []
            boxes = [f.boundingBox() for f in ask.results() or []]
            return [(b.origin.x, b.origin.y, b.size.width, b.size.height) for b in boxes]

    def __call__(self, rgb: np.ndarray) -> np.ndarray:
        q, ml = self.q, self.ml
        with self.pool():
            pb = self._buffer(rgb)
            given, _ = ml.MLDictionaryFeatureProvider.alloc().initWithDictionary_error_(
                {"image": ml.MLFeatureValue.featureValueWithPixelBuffer_(pb)}, None)
            got, err = self.model.predictionFromFeatures_error_(given, None)
            if got is None:
                raise ModelError(f"the depth model gave no answer: {err}")
            pb = got.featureValueForName_("depth").imageBufferValue()
            q.CVPixelBufferLockBaseAddress(pb, 1)
            w, h, row = q.CVPixelBufferGetWidth(pb), q.CVPixelBufferGetHeight(pb), q.CVPixelBufferGetBytesPerRow(pb)
            out = (np.frombuffer(q.CVPixelBufferGetBaseAddress(pb).as_buffer(row * h), np.float16)
                   .reshape(h, row // 2)[:, :w].astype(np.float32))          # (astype copies: the buffer goes away)
            q.CVPixelBufferUnlockBaseAddress(pb, 1)
            return out


_engine: dict = {"it": None}


def engine():
    if _engine["it"] is None:
        _engine["it"] = Engine()
    return _engine["it"]


# ---------- live: the picture just painted ----------
class Live:
    """The maps of a running dream. The range they are measured in follows slowly from picture to picture, so the
    space does not breathe; a new scene takes its own at once."""

    def __init__(self, model=None):
        self.model, self.ends, self.grey, self.at = model, None, None, 0.0
        self.eyes = concurrent.futures.ThreadPoolExecutor(1)                  # the faces are looked for beside the depth

    def map(self, jpeg: bytes, at: float | None = None) -> tuple:
        at = time.monotonic() if at is None else at
        img = Image.open(io.BytesIO(jpeg))
        model, rgb = self.model or engine(), fitted(img)
        faces = self.eyes.submit(model.faces, rgb)
        raw = unfitted(model(rgb), *img.size)
        grey, ends = small_grey(img, (32, 18)), reach(raw)
        fresh = self.ends is None or is_cut(self.grey, grey)
        share = 1 - math.exp(-max(0.0, at - self.at) / SETTLES_S)
        self.ends, self.at = ends if fresh else tuple(a + (b - a) * share for a, b in zip(self.ends, ends)), at
        self.grey = grey
        z = near(raw, *self.ends)
        return pack_map(z), centre(z), placed(faces.result(), *img.size)


_live: dict = {}


def live_map(jpeg: bytes, of: str = "shown") -> tuple:
    """(map, centre of the near things, faces) – asked of the live process. `of`: which row of pictures this one belongs to
    (the ones shown, or the input's, #348) – each keeps its own range."""
    if of not in _live:
        _live[of] = Live()
    return _live[of].map(jpeg)


def live_ready() -> bool:
    """Asked of the live process first: fetches and loads the model."""
    engine()
    return True


# ---------- ahead: files with the maps of a clip or a picture ----------
def ahead_dir() -> str:
    return os.path.join(folder(), f"ahead-{VERSION}")


def ahead_path(key: str) -> str:
    return os.path.join(ahead_dir(), key + ".dpt")


def kept() -> list:
    """The keys of all files of maps."""
    try:
        return [n[:-4] for n in os.listdir(ahead_dir()) if n.endswith(".dpt")]
    except OSError:
        return []


class Writer:
    """One file: MAGIC, length of the description (4 bytes), description (JSON), then the maps one after the other.
    Appears under its name only when it is complete."""

    def __init__(self, path: str):
        self.path, self.sizes, self.centres, self.faces = path, [], [], []
        os.makedirs(os.path.dirname(path), mode=0o700, exist_ok=True)
        self.body = tempfile.TemporaryFile(dir=os.path.dirname(path))

    def add(self, z: np.ndarray, faces: list):
        data = pack_map(z)
        self.body.write(data)
        self.sizes.append(len(data))
        self.centres.append(centre(z))
        self.faces.append(faces)

    def close(self, fps: float, w: int, h: int):
        head = json.dumps({"v": VERSION, "fps": fps, "n": len(self.sizes), "w": w, "h": h, "sizes": self.sizes,
                           "centres": self.centres, "faces": self.faces}, separators=(",", ":")).encode()
        tmp = f"{self.path}.{os.getpid()}.part"
        self.body.seek(0)
        with open(os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "wb") as f:
            f.write(MAGIC + struct.pack(">I", len(head)) + head)
            shutil.copyfileobj(self.body, f)
        os.replace(tmp, self.path)


def read_head(key: str) -> dict | None:
    """What a file of maps holds, with "at" (where each map begins); None when there is none (or of another version)."""
    try:
        with open(ahead_path(key), "rb") as f:
            start = f.read(8)
            if start[:4] != MAGIC:
                return None
            n = struct.unpack(">I", start[4:])[0]
            head = json.loads(f.read(n))
        if not isinstance(head, dict) or head.get("v") != VERSION or not head["n"] == len(head["sizes"]) == len(head["faces"]) or head["n"] < 1:
            return None
        head["at"] = (np.cumsum([0, *head["sizes"]]) + 8 + n).tolist()
        return head
    except (OSError, ValueError, KeyError, TypeError, struct.error):
        return None


def read_map(key: str, i: int, head: dict | None = None) -> bytes | None:
    head = head or read_head(key)
    if head is None or not 0 <= i < head["n"]:
        return None
    try:
        with open(ahead_path(key), "rb") as f:
            f.seek(head["at"][i])
            return f.read(head["sizes"][i])
    except OSError:
        return None


def library_dir() -> str:
    return os.path.join(paths.save_dir(), "Library")          # (library.folder, without the app it brings along)


def media_dir() -> str:
    return os.path.join(paths.state_dir(), "media")


def sources() -> tuple:
    """Every clip of the library and every picture or clip of the media folder (uploads, pictures made on request, what
    the looks keep): [(key, path)], the newest first – and whether that is all (a disk may not be there right now; then
    nothing is thrown away)."""
    found, whole = [], True
    library = library_dir()
    for base, kinds in ((library, VIDEOS), (media_dir(), VIDEOS + PICTURES)):
        if not os.path.isdir(base):
            whole = whole and (base != library or os.path.isdir(os.path.dirname(library)))     # (else: no clip yet)
            continue
        try:
            for e in os.scandir(base):
                stem, ext = os.path.splitext(e.name)
                if (ext.lower() not in kinds or e.name.startswith(".") or stem.endswith(".part")
                        or (e.name.startswith("g-") and stem.endswith("-t"))):     # the gallery's small pictures
                    continue
                with contextlib.suppress(OSError):
                    if e.is_file():
                        found.append((e.stat().st_mtime, paths.file_key(e.path), e.path))
        except OSError:
            whole = False
    return [(k, p) for _, k, p in sorted(found, reverse=True)], whole


def missing(now: float | None = None) -> list:
    """The sources that have no maps yet. Cheap: asked every few seconds."""
    now = now or time.time()
    try:
        have = {os.path.splitext(n)[0] for n in os.listdir(ahead_dir()) if n.endswith((".dpt", ".none"))}
    except OSError:
        have = set()
    films = shutil.which("ffmpeg") and shutil.which("ffprobe")       # without them a clip waits, it is not given up
    out = []
    for key, path in sources()[0]:
        with contextlib.suppress(OSError):
            if not films and path.lower().endswith(VIDEOS):
                continue
            if key not in have and now - os.path.getmtime(path) > SETTLE_S:
                out.append((key, path))
    return out


def tidy() -> int:
    """Maps whose clip or picture is gone go too."""
    there, whole = sources()
    if not whole or not os.path.isdir(ahead_dir()):
        return 0
    keys, n = {k for k, _ in there}, 0
    for name in os.listdir(ahead_dir()):
        stem, ext = os.path.splitext(name)
        if ext in (".dpt", ".none") and stem not in keys or ext == ".part":      # (only the holder of the lock tidies)
            with contextlib.suppress(OSError):
                os.remove(os.path.join(ahead_dir(), name))
                n += 1
    return n


def _ffmpeg(args: list) -> list:
    return ["ffmpeg", "-nostdin", "-loglevel", "error", *args]


def video_size(path: str) -> tuple:
    """Its width and height as it is shown (turned as the file says)."""
    out = subprocess.run(_ffmpeg(["-i", path, "-frames:v", "1", "-c:v", "png", "-f", "image2pipe", "-"]),
                         capture_output=True, timeout=60, check=True).stdout
    return Image.open(io.BytesIO(out)).size


def video_secs(path: str) -> float | None:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True, timeout=30).stdout.strip()
    with contextlib.suppress(ValueError):
        return float(out)
    return None


def pictures_of(path: str, w: int, h: int):
    """The pictures of a video, FPS a second, as the model takes them."""
    inner = W if w >= h else upright(w, h)
    proc = subprocess.Popen(_ffmpeg(["-threads", "2", "-i", path, "-vf", f"fps={FPS},scale={inner}:{H}", "-an",
                                     "-pix_fmt", "rgb24", "-f", "rawvideo", "-"]), stdout=subprocess.PIPE)
    try:
        size = inner * H * 3
        while len(data := proc.stdout.read(size)) == size:
            part = np.frombuffer(data, np.uint8).reshape(H, inner, 3)
            if inner == W:
                yield part
            else:
                full = np.zeros((H, W, 3), np.uint8)
                x = (W - inner) // 2
                full[:, x:x + inner] = part
                yield full
        if proc.wait(timeout=30):
            raise RuntimeError(f"ffmpeg ended with {proc.returncode}")
    finally:
        proc.kill()
        proc.stdout.close()
        proc.wait()


class TooLong(Exception):
    pass


def make_ahead(key: str, path: str, model) -> int:
    """The maps of one clip or picture; how many."""
    if os.path.splitext(path)[1].lower() in PICTURES:
        img = Image.open(path)
        rgb = fitted(img)
        z = near(raw := unfitted(model(rgb), *img.size), *reach(raw))
        out = Writer(ahead_path(key))
        out.add(z, placed(model.faces(rgb), *img.size))
        out.close(0, *map_size(*img.size))
        return 1
    secs = video_secs(path)
    if secs is not None and secs > MAX_S:
        raise TooLong(f"longer than {MAX_S // 60} minutes")
    w, h = video_size(path)
    size, out = map_size(w, h), Writer(ahead_path(key))
    raws, greys, seen, lap = [], [], [], 0                         # lap: how many at the front were written with the chunk before

    def write(last: bool):
        """Smooths what is there and writes it; keeps the end for the next chunk unless the shot is over."""
        nonlocal raws, greys, seen, lap
        done, where = calm(raws, greys), bridged(seen)
        upto = len(done) if last else len(done) - LAP // 2
        for z, faces in zip(done[lap:upto], where[lap:upto]):
            out.add(z, faces)
        raws, greys, seen, lap = ([], [], [], 0) if last else (raws[-LAP:], greys[-LAP:], seen[-LAP:], LAP - LAP // 2)

    for rgb in pictures_of(path, w, h):
        grey = unfitted(np.asarray(Image.fromarray(rgb).convert("L"), np.float32) / 255.0, w, h)
        if greys and is_cut(greys[-1], grey):
            write(True)
        raws.append(unfitted(model(rgb), w, h))
        greys.append(grey)
        seen.append(placed(model.faces(rgb), w, h))
        if len(raws) >= CHUNK:
            write(False)
    write(True)
    if not out.sizes:
        raise RuntimeError("no picture in it")
    out.close(FPS, *size)
    return len(out.sizes)


@contextlib.contextmanager
def locked(name: str):
    """One process at a time (the others wait); let go by the system however a process ends."""
    os.makedirs(folder(), mode=0o700, exist_ok=True)
    with open(os.path.join(folder(), name + ".lock"), "w") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        yield


def _none(key: str, why: str):
    with open(os.path.join(ahead_dir(), key + ".none"), "w", encoding="utf-8") as f:
        f.write(why[:300])


def ahead(model=None) -> int:
    """Everything that has no maps yet, the newest first (looked up again after each, so a clip just made comes next)."""
    n = 0
    with locked("ahead"):
        os.makedirs(ahead_dir(), mode=0o700, exist_ok=True)
        tidy()
        while todo := missing():
            key, path = todo[0]
            t = time.time()
            if model is None:
                model = engine()                         # no model, no network: ends here, nothing is marked
            try:
                maps = make_ahead(key, path, model)
                print(f"depth: {maps} maps in {time.time() - t:.1f} s", flush=True)   # never the file's name: a log
                n += 1
            except (OSError, ValueError, RuntimeError, subprocess.SubprocessError, TooLong, Image.DecompressionBombError) as e:
                if not os.path.exists(path):
                    continue                             # gone meanwhile
                if isinstance(e, OSError) and e.errno == 28:
                    raise                                # the disk is full: nothing wrong with the clip
                _none(key, type(e).__name__)
                print(f"depth: no maps for one source: {type(e).__name__}", flush=True)
    return n


def leave_with_parent():
    """The process ends when the one that started it is gone, however that ended."""
    import flow
    flow.leave_with_parent()


def wanted() -> bool:
    """The setting `depth_ahead`, for who runs without Dream (the subconscious): as Dream wrote it last, on by default."""
    try:
        with open(os.path.join(paths.state_dir(), "state.json"), encoding="utf-8") as f:
            return json.load(f).get("depth_ahead", True) is not False
    except (OSError, ValueError, AttributeError):
        return True


def start_ahead(here: str) -> subprocess.Popen:
    """The process that makes what is missing, at low priority."""
    return subprocess.Popen([sys.executable, os.path.join(here, "depth.py"), "ahead"], cwd=here,
                            stdin=subprocess.DEVNULL, env={**os.environ, "OMP_NUM_THREADS": "1"})


def main(argv: list) -> int:
    if argv != ["ahead"]:
        print("uv run python depth.py ahead", file=sys.stderr)
        return 2
    if not available():
        print("depth: not on this computer", flush=True)
        return 1
    os.nice(15)
    leave_with_parent()
    ahead()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
