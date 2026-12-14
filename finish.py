"""#331 The finish of a dream scene, made once by the subconscious when it joins a clip – never live, so Dream's
graphics card stays free for the show:

- the colouring: a 3D LUT made of the style world's palette (dark to light), mixed with the picture as strongly as the
  look wants (black and white looks: no palette, grey with a slightly warm paper), then grain and a vignette – one
  ffmpeg filter chain (`chain`), applied while the clip is encoded (media.encode_clip's `vf`);
- the in-between frames for Dream's strong slow motion: RIFE (rife-ncnn-vulkan and its models under the MIT licence;
  a binary for the Mac, `dream-subconscious rife`) computes 2–4× as many frames – the clip then has 48–96 frames per second and plays
  smoothly at a quarter of its speed; without RIFE ffmpeg's motion interpolation does it (slower, softer).

Pure apart from `tween`/`install_rife` (they run programs); nothing here loads PyTorch."""
from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
import urllib.request
import zipfile

import paths

# a world's palette from dark to light (RGB 0-255): the LUT maps a picture's brightness onto it
PALETTES = {
    "classic": [(10, 0, 20), (120, 0, 140), (0, 200, 220), (255, 200, 255)],
    "deepsea": [(0, 6, 20), (0, 50, 90), (0, 150, 160), (170, 255, 250)],
    "ink": [(12, 12, 20), (40, 45, 90), (180, 180, 190), (248, 246, 238)],
    "etching": [(30, 18, 10), (110, 60, 30), (190, 130, 80), (250, 236, 210)],
    "aurora": [(2, 8, 20), (0, 90, 80), (90, 200, 140), (230, 200, 255)],
    "smoke": [(14, 16, 20), (70, 78, 92), (150, 158, 170), (236, 238, 242)],
    "fractal": [(20, 0, 40), (90, 30, 160), (40, 200, 190), (255, 220, 120)],
    "yantra": [(14, 10, 50), (160, 20, 40), (240, 140, 20), (255, 230, 150)],
    "geometry": [(20, 30, 70), (30, 80, 200), (250, 110, 90), (250, 250, 250)],
    "mushroom": [(30, 20, 12), (110, 80, 50), (160, 220, 140), (250, 240, 220)],
    "organic": [(10, 24, 10), (40, 90, 40), (120, 170, 80), (240, 230, 200)],
}
PAPER = [(0, 0, 0), (128, 124, 118), (250, 246, 236)]      # black and white looks: grey on a slightly warm paper
LUT_SIZE = 17
RIFE_URL = "https://github.com/nihui/rife-ncnn-vulkan/releases/download/20221029/rife-ncnn-vulkan-20221029-macos.zip"
RIFE_MODEL = "rife-v4.6"
TWEENS = (1, 2, 3, 4)


def _ramp(stops: list, t: float) -> tuple:
    t = min(1.0, max(0.0, t)) * (len(stops) - 1)
    i = min(int(t), len(stops) - 2)
    f = t - i
    a, b = stops[i], stops[i + 1]
    return tuple((a[k] + (b[k] - a[k]) * f) / 255 for k in range(3))


def lut(world: str, grade: dict, stops: list | None = None, size: int = LUT_SIZE) -> str:
    """The .cube text: every colour → mix(colour, palette at its brightness, strength). Black and white: the paper's
    grey only. `stops`: the dream's own palette (#337), else the world's. The order of a .cube: red changes fastest."""
    mono = bool(grade.get("mono"))
    stops = PAPER if mono else (stops or PALETTES.get(world, PALETTES["smoke"]))
    k = 1.0 if mono else float(grade.get("palette", 0.0))
    rows = [f"LUT_3D_SIZE {size}"]
    for b in range(size):
        for g in range(size):
            for r in range(size):
                c = (r / (size - 1), g / (size - 1), b / (size - 1))
                y = 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
                p = _ramp(stops, y)
                rows.append(" ".join(f"{c[i] * (1 - k) + p[i] * k:.4f}" for i in range(3)))
    return "\n".join(rows) + "\n"


def chain(lut_path: str, grade: dict, tween: int = 1, fps: int = 24, rife: bool = True) -> str:
    """The ffmpeg filters of the finish: the LUT, grain, the vignette, and – without RIFE – the interpolation."""
    out = []
    if lut_path:
        out.append(f"lut3d=file='{lut_path}':interp=tetrahedral")
    grain = int(grade.get("grain", 0))
    if grain > 0:
        out.append(f"noise=alls={min(40, grain)}:allf=t+u")
    v = float(grade.get("vignette", 0))
    if v > 0:
        out.append(f"vignette=angle={0.2 + 0.5 * min(1.0, v):.3f}")
    if tween > 1 and not rife:
        out.append(f"minterpolate=fps={fps * tween}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none")
    return ",".join(out)


def tools_dir() -> str:
    return os.path.join(paths.state_dir(), "subconscious", "tools")


def rife_binary() -> str | None:
    """rife-ncnn-vulkan: DREAM_RIFE, on the PATH, or installed by `dream-subconscious rife` into the state folder."""
    for c in (os.environ.get("DREAM_RIFE", ""), shutil.which("rife-ncnn-vulkan") or ""):
        if c and os.path.isfile(c) and os.access(c, os.X_OK):
            return c
    root = tools_dir()
    if os.path.isdir(root):
        for name in sorted(os.listdir(root), reverse=True):
            c = os.path.join(root, name, "rife-ncnn-vulkan")
            if os.path.isfile(c) and os.access(c, os.X_OK):
                return c
    return None


def install_rife(url: str = RIFE_URL, fetch=urllib.request.urlretrieve) -> str:
    """Downloads the Mac's rife-ncnn-vulkan (about 440 MB with all its models) into the state folder once."""
    os.makedirs(tools_dir(), mode=0o700, exist_ok=True)
    zpath = os.path.join(tools_dir(), "rife.zip.part")
    fetch(url, zpath)
    with zipfile.ZipFile(zpath) as z:
        for m in z.namelist():                         # nothing outside the tools folder
            if m.startswith("/") or ".." in m.split("/"):
                raise ValueError("unsafe archive")
        z.extractall(tools_dir())
    os.remove(zpath)
    for name in os.listdir(tools_dir()):              # a zip keeps no file modes: the program is made runnable
        c = os.path.join(tools_dir(), name, "rife-ncnn-vulkan")
        if os.path.isfile(c):
            os.chmod(c, 0o755)
    found = rife_binary()
    if not found:
        raise FileNotFoundError("rife-ncnn-vulkan")
    return found


def tween(frames: list, factor: int, binary: str | None = None, run=subprocess.run) -> list | None:
    """The frames (JPEG bytes) with factor× as many by RIFE, or None (no RIFE, or it failed: ffmpeg then
    interpolates). The last frame stays the last: n frames become (n - 1) × factor + 1."""
    binary = binary or rife_binary()
    if factor <= 1 or not binary or len(frames) < 2:
        return None
    with tempfile.TemporaryDirectory() as tmp:
        src, dst = os.path.join(tmp, "in"), os.path.join(tmp, "out")
        os.makedirs(src)
        os.makedirs(dst)
        for i, f in enumerate(frames):
            with open(os.path.join(src, f"{i:06d}.jpg"), "wb") as out:
                out.write(f)
        want = (len(frames) - 1) * factor + 1
        model = os.path.join(os.path.dirname(binary), RIFE_MODEL)
        cmd = [binary, "-i", src, "-o", dst, "-n", str(want), "-f", "%08d.jpg"]
        if os.path.isdir(model):
            cmd += ["-m", model]
        try:
            r = run(cmd, capture_output=True, timeout=max(600, len(frames) * factor * 2))
        except (OSError, subprocess.SubprocessError):
            return None
        names = sorted(n for n in os.listdir(dst) if n.endswith(".jpg"))
        if getattr(r, "returncode", 1) != 0 or len(names) < want:
            return None
        out = []
        for n in names[:want]:
            with open(os.path.join(dst, n), "rb") as f:
                out.append(f.read())
        return out
