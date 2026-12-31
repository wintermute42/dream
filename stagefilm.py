"""A music video filmed from Dream's real stage: what `stageplan.py` plans is prepared, filmed piece by piece through
`scripts/slow_stage.cjs`, and joined onto the song – the files and the processes of it (the plan itself is pure).

Everything lives in the video's own folder (`work/stage/`), never in this repository:
  plan.json, plan.txt, pieces.json      the plan, the plan to read, the song's pieces (seconds)
  photos/                               the owner's pictures as the stage gets them (turned, framed, with painted sides)
  sides/                                an upright picture's painted sides
  takes/<piece>/                        a piece's frames (take.json: from, to, fps, the plan it was filmed with)
  rounds/rN/<piece>/                    an earlier take, kept when a piece is filmed again
  sandbox/                              the folders of the Dream that is filmed: never the owner's Dream
The Dream that is filmed is started here on a port of its own and stopped afterwards. Only `paint_sides` paints
(through `render.py`); the title and the seams are numpy and Pillow.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import shutil
import socket
import subprocess
import sys
import time
import urllib.request

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

import stageplan

FPS = 30
SIZE = (1920, 1080)
TAIL_S = 1.5          # a piece is filmed this far past its end: the next one fades in over it
BLEND_S = 1.0
PORT = 7895           # the filmed Dream's port (the https and the sensor port lie below it)
BUSY = (7860,)        # while a Dream listens here (the owner's own, on its usual port) no piece is begun: one GPU
WAIT_MS = 900         # real milliseconds a frame waits: time for the AI's pictures (SDXL-Turbo on an M2 Max)
LEAD_S = 8
PHOTO = {"wide": (2304, 1296), "side": 2400, "sides": (2048, 1152), "side_paint": (576, 960), "strength": 0.8}
# the stage's controls a filmed run begins with (as a hand sets them), what an earlier run left is taken back (as Dream
# changes a setting), and what is held throughout
SET = "auto=1,music=file,aspect=wide,model=sdxl-turbo,size=1024,quality=2,auto_level={level},auto_plan=1,words_local=1,auto_depth=1"
RESET = "style=,body_amt=0,body_grow=1,depth_light=0,depth_gobo=0,edges=false,inspire="
PIN = "depth_lines=0,depth_light<=0.3"
WATCH = ("prompt,zoom,rot,drift,strength,body_amt,body_look,body_grow,depth_light,depth_move,depth_gobo,depth_gobo_look,"
         "edges,edges_scale,style,fx,fx_amt,mix")
# before the song: "Dream only" as the input, a file in the music player (the music input "file" listens to that
# player; what it hears is the song's spectrum, given by the harness), the world's own drift off, and a new motif's
# still fades in slowly while the old one lets go fast – so one motif turns into the next instead of two stills
# cross-fading
SETUP_JS = """(() => {
  const b = document.querySelector('#modes button[data-m="dream"]'); if (b) b.click();
  const player = document.getElementById('player'); if (player) player.setAttribute('src', '/static/awake.webm');
  const sw = document.querySelector('#worldband .wb-switch');
  if (sw && sw.getAttribute('aria-checked') === 'true') sw.click();
})();
window.dreamTrial = { turn: { in: 3000, out: 1500 } };
"""
TITLE = {"from": 0.3, "to": 8.0, "fade": 1.3, "part": 2.0, "cross": 0.5, "dim": 0.66, "push": 0.035, "width": 0.765,
         "height": 0.8}
FONTS = ("/System/Library/Fonts/Supplemental/Arial Black.ttf", "/System/Library/Fonts/Supplemental/Impact.ttf",
         "/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
# two takes of one photo at a seam: how far apart they may be framed, how sure a look must be (measured on real takes:
# 0.37–0.5 for the same photo, 0.03 for two different pictures), and how far two neighbouring looks along the seam may
# differ (both takes' cameras move, so the fit changes along it – scale, degrees, the move as a share of the width)
ALIGN = {"side": 384, "angles": (-4.0, 4.0, 0.5), "scales": (0.90, 1.10, 0.02), "peak": 0.2, "looks": 9,
         "step": (0.05, 2.5, 0.03)}


def stage(P: dict, *parts) -> str:
    return os.path.join(P["work"], "stage", *parts)


def _load(path: str, default=None):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def _save(path: str, data) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)


def smooth(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


# ---------- the plan and what the stage gets ----------
def facts_of(pictures: list) -> tuple:
    """What the planner needs to know of the owner's pictures → (facts, told)."""
    facts = {p["file"]: {"faces": bool(p.get("faces")), "upright": p.get("h", 0) > p.get("w", 0)} for p in pictures}
    return facts, {p["file"]: p.get("what") or "" for p in pictures}


def with_faces(P: dict, pictures: list, opener, find) -> list:
    """The pictures with the faces the keeper itself finds, where the list names none (a list written on another
    machine knows no face): what is kept while filming is what the plan counts on. `find(picture)` gives boxes as
    shares, [] where it cannot look."""
    out = []
    for p in pictures:
        if not p.get("faces"):
            try:
                found = [[round(float(v), 4) for v in box] for box in find(opener(os.path.join(P["pictures"], p["file"]), p.get("crop")))]
            except OSError:
                found = []
            p = {**p, "faces": found} if found else p
        out.append(p)
    return out


def keeps(made: dict) -> bool:
    """Whether the plan counts on faces and persons being kept (a photo with people in it)."""
    return any(((c.get("write") or {}).get("faces.json") or {}).get("people") for c in made["plan"]["cues"])


def plan(P: dict, an: dict, story: dict, pictures: list, target: float | None = None) -> tuple:
    """The plan of the video in the folder → (made, problems). Written only when the gate lets it through."""
    facts, told = facts_of(pictures)
    made = stageplan.build(an, story, _load(os.path.join(P["root"], "stage.json")), facts, told)
    bad = stageplan.check(made)
    old = [tuple(x) for x in _load(stage(P, "pieces.json")) or []] if target is None else []
    whole = old and old[0][0] == 0 and abs(old[-1][1] - made["end"]) < 0.01 and all(a[1] == b[0] for a, b in zip(old, old[1:]))
    pieces = old if whole else stageplan.sections(made, target)     # (pieces chosen by hand stay while they fit the song)
    bad += stageplan.check_sections(made, pieces)
    for c in made["plan"]["cues"]:                             # a picture the brief names beside a photo must be there
        f = c.get("picture", "")
        if f and not any(f == "photos/" + p["shot"]["photo"] for p in made["parts"] if p["shot"]["kind"] == "photo") \
                and not os.path.isfile(stage(P, f)):
            bad.append(f"{f} is not in the stage folder (stage.json: steps)")
    if not bad:
        _save(stage(P, "plan.json"), made["plan"])
        _save(stage(P, "sides.json"), made["sides"])
        _save(stage(P, "pieces.json"), pieces)
        with open(stage(P, "plan.txt"), "w", encoding="utf-8") as f:
            f.write(stageplan.table(made) + "\n")
    made["pieces"] = pieces
    return made, bad


def plan_code(P: dict) -> str:
    try:
        with open(stage(P, "plan.json"), "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()[:12]
    except OSError:
        return ""


def widen(photo: Image.Image, painted: Image.Image) -> Image.Image:
    """An upright picture whole in a wide one: the painted sides run softly into it."""
    cw, ch = PHOTO["wide"]
    pw = round(photo.width * ch / photo.height)
    x0, f = (cw - pw) // 2, max(2, round(pw * 0.12))
    canvas = painted.convert("RGB").resize(PHOTO["wide"], Image.LANCZOS)
    edge = Image.new("L", (pw, ch), 255)
    draw = ImageDraw.Draw(edge)
    for x in range(f):
        v = round(255 * smooth(x / f))
        draw.line([(x, 0), (x, ch)], fill=v)
        draw.line([(pw - 1 - x, 0), (pw - 1 - x, ch)], fill=v)
    canvas.paste(photo.resize((pw, ch), Image.LANCZOS), (x0, 0), edge)
    return canvas


def framed(photo: Image.Image, faces: list) -> Image.Image:
    """A wide picture with faces: the wide frame around them, they in its upper part (what lies before them stays in) –
    wherever the stage's camera begins in it, it is with the people."""
    x0, x1 = min(f[0] for f in faces), max(f[2] for f in faces)
    y0, y1 = min(f[1] for f in faces), max(f[3] for f in faces)
    w = min(1.0, max(0.62, (x1 - x0) * 2.2, (y1 - y0) * 3.4 * (photo.height / photo.width) * 16 / 9))
    h = w * photo.width * 9 / 16 / photo.height
    if h > 1:
        w, h = w / h, 1.0
    left = min(max(0.0, (x0 + x1) / 2 - w / 2), 1 - w)
    top = min(max(0.0, (y0 + y1) / 2 - h * 0.38), 1 - h)
    return photo.crop((round(left * photo.width), round(top * photo.height), round((left + w) * photo.width),
                       round((top + h) * photo.height)))


def stage_photo(photo: Image.Image, faces: list, painted: Image.Image | None = None) -> Image.Image:
    """One of the owner's pictures as the stage gets it. Upright: whole between its painted sides – until those are
    painted, the square around its faces (the stage covers its frame: of a tall picture only a band would show)."""
    if photo.height > photo.width:
        if painted is not None:
            photo = widen(photo, painted)
        else:
            mid = sum((f[1] + f[3]) / 2 for f in faces) / len(faces) if faces else 0.4
            top = min(max(0, round(mid * photo.height - photo.width / 2)), photo.height - photo.width)
            photo = photo.crop((0, top, photo.width, top + photo.width))
    elif faces:
        photo = framed(photo, faces)
    photo.thumbnail((PHOTO["side"], PHOTO["side"]), Image.LANCZOS)
    return photo


def side_file(P: dict, name: str) -> str:
    return stage(P, "sides", os.path.splitext(name)[0] + ".jpg")


def prepare_photos(P: dict, made: dict, pictures: list, opener) -> list:
    """Every photo of the plan into the stage folder → the upright ones whose sides are not painted yet."""
    pics, missing = {p["file"]: p for p in pictures}, []
    os.makedirs(stage(P, "photos"), exist_ok=True)
    for name in sorted({p["shot"]["photo"] for p in made["parts"] if p["shot"]["kind"] == "photo"}):
        pic = pics.get(name, {})
        photo = opener(os.path.join(P["pictures"], name), pic.get("crop"))
        side = side_file(P, name)
        painted = Image.open(side) if os.path.isfile(side) else None
        if photo.height > photo.width and painted is None:
            missing.append(name)
        stage_photo(photo, pic.get("faces") or [], painted).save(stage(P, "photos", name), quality=93)
    return missing


def side_base(photo: Image.Image) -> Image.Image:
    """What an upright picture's sides are painted from: the picture in the middle, beside it its own rim mirrored
    outwards and stretched – its colours without its shapes (a mirrored figure would be painted as a second person)."""
    cw, ch = PHOTO["sides"]
    pw = round(photo.width * ch / photo.height)
    pic, x0, rim = photo.resize((pw, ch), Image.LANCZOS), (cw - pw) // 2, max(8, pw // 5)
    canvas = Image.new("RGB", PHOTO["sides"])
    canvas.paste(ImageOps.mirror(pic.crop((0, 0, rim, ch))).resize((x0, ch), Image.BICUBIC), (0, 0))
    canvas.paste(ImageOps.mirror(pic.crop((pw - rim, 0, pw, ch))).resize((cw - x0 - pw, ch), Image.BICUBIC), (x0 + pw, 0))
    canvas = canvas.filter(ImageFilter.GaussianBlur(ch / 40))
    canvas.paste(pic, (x0, 0))
    return canvas


def paint_sides(P: dict, pictures: list, opener, paint, again: bool = False, say=None) -> int:
    """The sides of the upright photos (sides.json, written with the plan), painted once: each side a picture of its
    own (the model puts its subject into the middle of what it paints – painted as one wide picture, the subject lay
    under the photo and the sides stayed blurred colour). Other words or another strength: painted anew.
    `paint(picture, words, words, 0.0, seed, seed, strength) -> picture` is `render.journey_key`."""
    pics, done = {p["file"]: p for p in pictures}, 0
    for job in _load(stage(P, "sides.json"), []):
        name, out = job["file"], side_file(P, job["file"])
        how = job.get("strength", PHOTO["strength"])
        words = job["words"] + ("" if how == PHOTO["strength"] else f" @{how}")
        told = os.path.splitext(out)[0] + ".txt"
        try:
            with open(told, encoding="utf-8") as f:
                same = f.read() == words
        except OSError:
            same = False
        if os.path.isfile(out) and same and not again:
            continue
        photo = opener(os.path.join(P["pictures"], name), pics.get(name, {}).get("crop"))
        start = side_base(photo)
        cw, ch = PHOTO["sides"]
        pw = round(photo.width * ch / photo.height)
        x0, under = (cw - pw) // 2, round(pw * 0.14)           # (each side reaches a little under the photo)
        seed = int(hashlib.sha256(name.encode()).hexdigest()[:8], 16) % 1000000
        wide = start.copy()
        for k, box in enumerate(((0, 0, x0 + under, ch), (cw - x0 - under, 0, cw, ch))):
            part = paint(start.crop(box).resize(PHOTO["side_paint"], Image.LANCZOS), job["words"], job["words"], 0.0,
                         seed + k, seed + k, how).convert("RGB")
            wide.paste(part.resize((box[2] - box[0], box[3] - box[1]), Image.LANCZOS), box[:2])
        os.makedirs(os.path.dirname(out), exist_ok=True)
        wide.save(out, quality=93)
        with open(told, "w", encoding="utf-8") as f:
            f.write(words)
        done += 1
        if say:
            say(name)
    return done


# ---------- filming: the Dream of its own, the harness, piece by piece ----------
def listening(port: int) -> bool:
    with socket.socket() as s:
        s.settimeout(0.5)
        return s.connect_ex(("127.0.0.1", int(port))) == 0


def sandbox_env(P: dict, port: int = PORT) -> dict:
    """The environment of the Dream that is filmed: folders of its own inside the video's folder, no device, no
    language model, its faces file beside the plan."""
    box = stage(P, "sandbox")
    return {**os.environ, "PORT": str(port), "DREAM_PORT": str(port), "DREAM_HTTPS_PORT": str(port - 400),
            "DREAM_SENSOR_PORT": str(port - 700), "DREAM_STATE_DIR": os.path.join(box, "state"),
            "DREAM_CONFIG_DIR": os.path.join(box, "config"), "DREAM_SAVE_DIR": os.path.join(box, "save"),
            "DREAM_ENV": os.path.join(box, "config", "dream.env"), "DREAM_AIMASK": "0", "DREAM_RECEIVER": "off",
            "DREAM_OLLAMA": "http://192.0.2.1:11434",          # (an address nobody answers at: no language model)
            "DREAM_KEEP_FACES": stage(P, "faces.json"), "HF_HUB_DISABLE_TELEMETRY": "1", "DO_NOT_TRACK": "1",
            "PYTORCH_ENABLE_MPS_FALLBACK": "1"}


class Sandbox:
    """The Dream that is filmed: started on its own port, stopped by its process id – never another Dream."""
    def __init__(self, P: dict, port: int = PORT, code: str | None = None, ready_s: float = 600):
        self.P, self.port, self.ready_s, self.proc = P, port, ready_s, None
        self.code = code or os.path.dirname(os.path.abspath(__file__))

    def __enter__(self):
        if listening(self.port):
            raise RuntimeError(f"port {self.port} is in use")
        env = sandbox_env(self.P, self.port)
        for k in ("DREAM_STATE_DIR", "DREAM_CONFIG_DIR", "DREAM_SAVE_DIR"):
            os.makedirs(env[k], exist_ok=True)
        _save(stage(self.P, "faces.json"), {"amt": 0})
        self.log = open(stage(self.P, "sandbox", "dream.log"), "ab")
        self.proc = subprocess.Popen([sys.executable, "-m", "uvicorn", "server:app", "--host", "127.0.0.1", "--port",
                                      str(self.port)], cwd=self.code, env=env, stdout=self.log, stderr=subprocess.STDOUT)
        until = time.time() + self.ready_s
        while time.time() < until:
            if self.proc.poll() is not None:
                raise RuntimeError(f"the Dream to film ended at once (see {self.log.name})")
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{self.port}/health", timeout=3) as r:
                    if r.status == 200:
                        return self
            except OSError:
                time.sleep(2)
        self.__exit__()
        raise RuntimeError("the Dream to film did not come up")

    def __exit__(self, *exc):
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()
            try:
                self.proc.wait(30)
            except subprocess.TimeoutExpired:
                self.proc.kill()
        self.log.close()


def playwright_of(given: str | None = None) -> str:
    """Where Playwright is: as given, as DREAM_PLAYWRIGHT says, or where node finds it."""
    path = given or os.environ.get("DREAM_PLAYWRIGHT")
    if path:
        return path
    try:
        return subprocess.run(["node", "-e", "process.stdout.write(require.resolve('playwright'))"], capture_output=True,
                              text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        raise RuntimeError("Playwright was not found: give --playwright or set DREAM_PLAYWRIGHT") from None


def harness(P: dict, song: str, a: float, b: float, out: str, o: dict) -> list:
    """The call of scripts/slow_stage.cjs for the song's seconds a…b."""
    setup = stage(P, "setup.js")
    with open(setup, "w", encoding="utf-8") as f:
        f.write(SETUP_JS)
    code = o.get("code") or os.path.dirname(os.path.abspath(__file__))
    return ["node", os.path.join(code, "scripts", "slow_stage.cjs"), o["playwright"], "--song", song, "--out", out,
            "--from", f"{a:g}", "--to", f"{b:g}", "--fps", str(FPS), "--wait", str(o.get("wait", WAIT_MS)),
            "--lead", str(LEAD_S), "--plan", stage(P, "plan.json"), "--log", os.path.join(out, "stage.tsv"),
            "--size", f"{SIZE[0]}x{SIZE[1]}", "--watch", WATCH, "--set", SET.format(level=o.get("level", 0.85)),
            "--reset", RESET, "--pin", PIN, "--eval", setup]


def frames_in(folder: str) -> int:
    try:
        return sum(1 for f in os.listdir(folder) if f.startswith("f") and f.endswith(".jpg"))
    except OSError:
        return 0


def take_of(folder: str) -> dict | None:
    """A finished take: {from, to, fps, frames, plan} – None while it is not complete."""
    t = _load(os.path.join(folder, "take.json"))
    return t if t and frames_in(folder) >= t.get("frames", 1) else None


def _run(cmd: list, env: dict, log: str) -> int:
    with open(log, "ab") as f:
        return subprocess.run(cmd, env=env, stdout=f, stderr=subprocess.STDOUT).returncode


def shoot(P: dict, song: str, a: float, b: float, out: str, end: float, o: dict, run=_run) -> dict:
    """One span of the song filmed into `out`, a little past its end → the take. Raises when the run did not end well
    (the harness stops when a command cannot reach the stage) or frames are missing."""
    to = min(end, b + TAIL_S)
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):                                  # (what an earlier, broken run left would count as this one's)
        if f.startswith("f") and f.endswith(".jpg") or f == "take.json":
            os.remove(os.path.join(out, f))
    _save(stage(P, "faces.json"), {"amt": 0})
    code = run(harness(P, song, a, to, out, o), {**os.environ, "PORT": str(o.get("port", PORT))}, os.path.join(out, "run.log"))
    want = round((to - a) * FPS)
    if code or frames_in(out) < want:
        raise RuntimeError(f"{os.path.basename(out)}: the run ended with {code}, {frames_in(out)} of {want} frames "
                           f"(see {os.path.join(out, 'run.log')})")
    take = {"from": a, "to": to, "fps": FPS, "frames": want, "plan": plan_code(P)}
    _save(os.path.join(out, "take.json"), take)
    return take


def next_round(P: dict) -> str:
    n = 1
    while os.path.exists(stage(P, "rounds", f"r{n}")):
        n += 1
    return stage(P, "rounds", f"r{n}")


def film(P: dict, song: str, made: dict, o: dict, only=None, again: bool = False, run=_run, sandbox=Sandbox,
         sleep=time.sleep, say=None) -> list:
    """The pieces of the song filmed one after the other → the names of those filmed now. A finished piece is skipped;
    `again` films it anew and keeps the earlier take as a round. A file STOP in the stage folder pauses between pieces;
    while another Dream paints (o["busy"]: ports) no piece begins."""
    pieces = [(stageplan.name_of(k, a, b), a, b) for k, (a, b) in enumerate(made["pieces"])]
    todo = [p for p in pieces if not only or p[0] in only or p[0].split("_")[0] in only]
    unknown = [x for x in only or [] if not any(x in (p[0], p[0].split("_")[0]) for p in pieces)]
    if unknown:
        raise RuntimeError(f"no such piece: {', '.join(unknown)}")
    if again:
        keep = None
        for name, a, b in todo:
            if os.path.isdir(stage(P, "takes", name)):
                keep = keep or next_round(P)
                os.makedirs(keep, exist_ok=True)
                shutil.move(stage(P, "takes", name), os.path.join(keep, name))
    todo = [p for p in todo if not take_of(stage(P, "takes", p[0]))]
    done = []
    if not todo:
        return done
    with sandbox(P, o.get("port", PORT)):
        for name, a, b in todo:
            while os.path.exists(stage(P, "STOP")) or any(listening(p) for p in o.get("busy", BUSY)):
                if say:
                    say("wait", name)
                sleep(30)
            if say:
                say("film", name)
            shoot(P, song, a, b, stage(P, "takes", name), made["end"], o, run)
            done.append(name)
    return done


# ---------- joining: the takes on the song ----------
def pieces_of(P: dict, lines: list | None = None) -> list:
    """The takes a video is joined of, in the song's order: [{dir, from, to, seam}] – a take is shown from its seam
    (its own beginning, or the second a line names after its folder) until the next one's. Without lines: every
    finished take of the stage folder. A line: "takes/s03_084_116" or "rounds/r1/s03_084_116 96.5"."""
    if lines is None:
        root = stage(P, "takes")
        lines = sorted(os.path.join("takes", d) for d in (os.listdir(root) if os.path.isdir(root) else [])
                       if take_of(os.path.join(root, d)))
    out = []
    for line in lines:
        words = line.split("#")[0].split()
        if not words:
            continue
        folder = stage(P, words[0])
        take = take_of(folder)
        if not take:
            raise RuntimeError(f"{words[0]} is no finished take")
        out.append({"dir": folder, "from": take["from"], "to": take["to"], "seam": float(words[1]) if len(words) > 1 else take["from"],
                    "plan": take.get("plan", "")})
    out.sort(key=lambda p: p["seam"])
    for a, b in zip(out, out[1:]):
        if not (b["from"] <= b["seam"] <= a["to"]):
            raise RuntimeError(f"nothing is filmed between {a['to']:g} s and {b['seam']:g} s "
                               f"({os.path.basename(a['dir'])}, {os.path.basename(b['dir'])})")
    for p in out:
        if not (p["from"] <= p["seam"] < p["to"]):
            raise RuntimeError(f"{os.path.basename(p['dir'])} does not hold the second {p['seam']:g}")
    return out


def _small(img: Image.Image, side: int) -> Image.Image:
    return img.convert("L").resize((side, max(16, round(side * img.height / img.width))), Image.BILINEAR)


def _edges(small: Image.Image) -> np.ndarray:
    """What has edges in a small picture, faded out towards its rim (so a shift is read from the picture's inside)."""
    a = np.asarray(small, np.float32) - np.asarray(small.filter(ImageFilter.GaussianBlur(small.width / 64)), np.float32)
    return a * np.hanning(a.shape[0]).astype(np.float32)[:, None] * np.hanning(a.shape[1]).astype(np.float32)[None, :]


def _shift(a: np.ndarray, b: np.ndarray) -> tuple:
    """How far b must be moved to lie on a → (dx, dy, how sure: 0…1), by phase correlation."""
    fa, fb = np.fft.rfft2(a), np.fft.rfft2(b)
    cross = fa * np.conj(fb)
    corr = np.fft.irfft2(cross / np.maximum(np.abs(cross), 1e-9), s=a.shape)
    y, x = np.unravel_index(int(np.argmax(corr)), corr.shape)
    h, w = a.shape

    def fine(m, c, p):                                         # (between the pixels: the top of a parabola through three)
        d = m - 2 * c + p
        return 0.0 if abs(d) < 1e-9 else max(-0.5, min(0.5, 0.5 * (m - p) / d))
    fx = fine(corr[y, x - 1], corr[y, x], corr[y, (x + 1) % w])
    fy = fine(corr[y - 1, x], corr[y, x], corr[(y + 1) % h, x])
    return (x if x <= w // 2 else x - w) + fx, (y if y <= h // 2 else y - h) + fy, float(corr[y, x])


def warp(img: Image.Image, scale: float, angle: float, dx: float, dy: float, fill=None) -> Image.Image:
    """The picture turned by `angle` degrees and scaled about its middle, then moved (pixels)."""
    w, h = img.size
    c, s = math.cos(math.radians(angle)) / scale, math.sin(math.radians(angle)) / scale
    cx, cy = w / 2, h / 2
    # (Pillow asks where an output pixel comes from: the inverse)
    return img.transform(img.size, Image.AFFINE, (c, s, cx - c * (cx + dx) - s * (cy + dy), -s, c, cy + s * (cx + dx) - c * (cy + dy)),
                         resample=Image.BICUBIC, fillcolor=fill)


def similar(a: Image.Image, b: Image.Image) -> tuple | None:
    """How b lies in a when both show the same picture framed a little differently → (scale, angle, dx, dy) to lay b
    onto a, or None when they do not show the same."""
    def best_of(side, scales, angles):
        ga, small = _edges(_small(a, side)), _small(b, side)
        best = None
        for sc in scales:
            for an in angles:
                dx, dy, peak = _shift(ga, _edges(warp(small, sc, an, 0, 0)))
                if best is None or peak > best[4]:
                    best = (sc, an, dx * a.width / small.width, dy * a.height / small.height, peak)
        return best
    lo, hi, st = ALIGN["scales"]
    alo, ahi, ast = ALIGN["angles"]
    sc, an, *_ = best_of(ALIGN["side"] // 2, np.arange(lo, hi + 1e-6, st), np.arange(alo, ahi + 1e-6, ast))   # roughly, small
    sc, an, dx, dy, peak = best_of(ALIGN["side"], np.arange(sc - st, sc + st + 1e-6, st / 2), np.arange(an - ast, an + ast + 1e-6, ast / 2))
    if peak < ALIGN["peak"]:
        return None
    return float(sc), float(an), float(dx), float(dy)


def fit_along(looks: list) -> np.ndarray | None:
    """Looks along a seam ([(u, scale, angle, dx, dy)], u: 0…1) as one way through it → the looks, smoothed, to read
    between (`fit_at`); None when there are too few or they jump (what two different pictures seem to share is another
    thing at every look)."""
    if len(looks) < max(3, ALIGN["looks"] // 2):
        return None
    arr = np.array(sorted(looks), np.float64)
    step = np.abs(np.diff(arr[:, 1:], axis=0))
    limit = np.array(ALIGN["step"][:2] + (ALIGN["step"][2],) * 2)
    if (step > limit).any():
        return None
    vals = arr[:, 1:].copy()
    vals[1:-1] = 0.25 * arr[:-2, 1:] + 0.5 * arr[1:-1, 1:] + 0.25 * arr[2:, 1:]   # (a look is a little off by itself)
    return np.column_stack([arr[:, 0], vals])


def fit_at(way: np.ndarray, u: float) -> tuple:
    return tuple(float(np.interp(u, way[:, 0], way[:, c])) for c in range(1, 5))


def fade(a: Image.Image, b: Image.Image, u: float, fit: tuple | None = None) -> Image.Image:
    """From a to b (u: 0…1). With a fit (how b lies in a), both are moved to a framing in between while they fade –
    two takes of one photo frame it a little differently, and faded plainly its persons stood there twice."""
    u = smooth(u)
    if fit is None:
        return Image.blend(a, b, u)
    sc, an, dx, dy = fit
    part = lambda v: (sc ** v, an * v, dx * v, dy * v)
    back = lambda v: (sc ** -v, -an * v, -dx * v, -dy * v)
    f = max(2, a.width // 40)                                  # (a moved picture ends softly: its rim would show as a line)
    white = Image.new("L", a.size, 0)
    white.paste(255, (f, f, a.width - f, a.height - f))
    white = white.filter(ImageFilter.GaussianBlur(f / 2))
    wa, wb = warp(a, *back(u)), warp(b, *part(1 - u))
    ma = np.asarray(warp(white, *back(u), fill=0), np.float32) / 255 * (1 - u)
    mb = np.asarray(warp(white, *part(1 - u), fill=0), np.float32) / 255 * u
    total = ma + mb
    plain = np.asarray(Image.blend(a, b, u), np.float32)
    mix = (np.asarray(wa, np.float32) * ma[..., None] + np.asarray(wb, np.float32) * mb[..., None]) / np.maximum(total, 1e-6)[..., None]
    return Image.fromarray(np.where(total[..., None] > 0.02, mix, plain).clip(0, 255).astype(np.uint8))


class Joined:
    """The video's frames from its takes: frame n is the song's second n / FPS."""
    def __init__(self, pieces: list, end: float | None = None, guarded: list | None = None, size: tuple | None = None):
        self.pieces, self.guarded = pieces, guarded or []
        if size is None:                                       # (the takes' own size: that of the first frame)
            with Image.open(os.path.join(pieces[0]["dir"], "f000000.jpg")) as first:
                size = first.size
        self.size = size
        self.first = pieces[0]["seam"]
        self.end = min(end or pieces[-1]["to"], pieces[-1]["to"])
        self.total = round((self.end - self.first) * FPS)
        self.fits: dict = {}

    def piece_at(self, t: float) -> int:
        return max(k for k, p in enumerate(self.pieces) if p["seam"] <= t + 1e-6)

    def raw(self, k: int, t: float) -> Image.Image | None:
        p = self.pieces[k]
        path = os.path.join(p["dir"], f"f{round((t - p['from']) * FPS):06d}.jpg")
        if t < p["from"] - 1e-6 or not os.path.isfile(path):
            return None
        img = Image.open(path).convert("RGB")
        return img if img.size == self.size else img.resize(self.size, Image.LANCZOS)

    def fit(self, k: int, u: float = 0.5) -> tuple | None:
        """How the take k lies in the one before, `u` of the way through their seam – looked for only where a photo is
        in the picture, at a few places along the seam."""
        if k not in self.fits:
            seam, looks = self.pieces[k]["seam"], []
            if any(a < seam + BLEND_S and seam < b for a, b in self.guarded):
                for v in np.linspace(0, 1, ALIGN["looks"]):
                    a, b = self.raw(k - 1, seam + v * BLEND_S), self.raw(k, seam + v * BLEND_S)
                    found = similar(a, b) if a and b else None
                    if found:
                        looks.append((v, found[0], found[1], found[2] / self.size[0], found[3] / self.size[0]))
            self.fits[k] = fit_along(looks)
        way = self.fits[k]
        if way is None:
            return None
        sc, an, dx, dy = fit_at(way, u)
        return sc, an, dx * self.size[0], dy * self.size[0]    # (the move is kept as a share of the picture's width)

    def frame(self, n: int) -> Image.Image:
        t = self.first + n / FPS
        k = self.piece_at(t)
        img = self.raw(k, t) or self.raw(k, self.pieces[k]["to"] - 1 / FPS) or Image.new("RGB", self.size)
        seam = self.pieces[k]["seam"]
        if k and t - seam < BLEND_S:
            before = self.raw(k - 1, t)
            if before is not None:
                u = (t - seam) / BLEND_S
                img = fade(before, img, u, self.fit(k, u))
        return img


# ---------- the title: letters in which other pictures of the video run ----------
def _font(size: int, path: str | None = None):
    for f in ([path] if path else []) + list(FONTS):
        try:
            return ImageFont.truetype(f, size), 0
        except OSError:
            continue
    return ImageFont.load_default(size=size), max(1, size // 16)       # (Pillow's own, made bolder by a stroke)


def title_mask(lines: list, size: tuple = SIZE, font: str | None = None) -> Image.Image:
    """The title as a mask: up to three lines, each set to the same width, the block in the picture's middle."""
    w, h = size
    lines = [str(x).strip() for x in lines if str(x).strip()][:3]
    if not lines:
        raise ValueError("a title needs a line")
    width, gap, rows = w * TITLE["width"], h * 0.02, []
    probe = ImageDraw.Draw(Image.new("L", (8, 8)))
    for text in lines:
        fnt, stroke = _font(200, font)
        box = probe.textbbox((0, 0), text, font=fnt, stroke_width=stroke)
        rows.append((text, 200 * width / max(1, box[2] - box[0])))

    def laid(k):
        out = []
        for text, s in rows:
            fnt, stroke = _font(max(8, round(s * k)), font)
            out.append((text, fnt, stroke, probe.textbbox((0, 0), text, font=fnt, stroke_width=stroke)))
        return out, sum(b[3] - b[1] for *_, b in out) + gap * (len(out) - 1)
    out, total = laid(1.0)
    if total > h * TITLE["height"]:
        out, total = laid(h * TITLE["height"] / total)
    mask = Image.new("L", size, 0)
    draw = ImageDraw.Draw(mask)
    y = (h - total) / 2
    for text, fnt, stroke, box in out:
        draw.text(((w - (box[2] - box[0])) / 2 - box[0], y - box[1]), text, font=fnt, fill=255, stroke_width=stroke, stroke_fill=255)
        y += (box[3] - box[1]) + gap
    return mask


def title_times(made: dict, n: int = 4) -> list:
    """Which seconds of the video run inside the letters when the brief names none: motifs far apart, never a photo."""
    shows = [c["shows"] + 2 for c in made["plan"]["chapters"] if not c.get("photo") and c["shows"] > 20]
    return [shows[round(k)] for k in np.linspace(len(shows) * 0.3, len(shows) - 1, n)] if len(shows) >= n else shows


class Title:
    """The title over the video's beginning: the letters come softly, grow a little, other pictures of the video run
    inside them one after the other, the picture around them is dimmed, and they go before the first photo."""
    def __init__(self, cfg: dict, source, size: tuple = SIZE, inside: list | None = None):
        self.t0, self.t1 = float(cfg.get("from", TITLE["from"])), float(cfg.get("to", TITLE["to"]))
        self.inside = [float(x) for x in cfg.get("inside") or inside or []]
        self.source, self.size = source, size                 # source(seconds) -> the video's own picture there, or None
        self.mask = title_mask(cfg.get("lines") or [], size, cfg.get("font"))
        self.k = size[1] / 1080

    def covers(self, t: float) -> bool:
        return self.t0 <= t < self.t1

    def inner(self, t: float, base: Image.Image) -> Image.Image:
        if not self.inside:
            return base
        tau = t - self.t0
        i = int(tau // TITLE["part"])
        at = lambda j, off: self.source(max(0.0, self.inside[j % len(self.inside)] + off)) or base
        img = at(i, tau - i * TITLE["part"])
        left = (i + 1) * TITLE["part"] - tau
        if left < TITLE["cross"]:                             # the next picture comes through the last half second
            img = Image.blend(img, at(i + 1, -left), smooth(1 - left / TITLE["cross"]))
        img = ImageEnhance.Color(img).enhance(1.15)
        return img.point(lambda v: min(255, round(255 * (v / 255) ** 0.72 + 10)))   # (lighter: dark pictures left the letters unreadable)

    def frame(self, t: float, base: Image.Image) -> Image.Image:
        if not self.covers(t):
            return base
        k, length = self.k, self.t1 - self.t0
        a = smooth((t - self.t0) / TITLE["fade"]) * (1 - smooth((t - (self.t1 - TITLE["fade"])) / TITLE["fade"]))
        s = 1 - TITLE["push"] + TITLE["push"] * (t - self.t0) / length
        mask = warp(self.mask, s, 0, 0, 0, fill=0)
        m = np.asarray(mask, np.float32)[..., None] / 255 * a
        glow = np.asarray(mask.filter(ImageFilter.GaussianBlur(26 * k)), np.float32)[..., None] / 255
        wide = mask.filter(ImageFilter.MaxFilter(2 * round(2.5 * k) + 1)).filter(ImageFilter.GaussianBlur(max(0.5, k)))
        rim = np.asarray(ImageChops.subtract(wide, mask), np.float32)[..., None] / 255
        around = np.asarray(base.filter(ImageFilter.GaussianBlur(5 * k * a)) if a > 0.02 else base, np.float32)
        around = around * (1 - TITLE["dim"] * a) * (1 - 0.55 * a * glow)
        around = around + (255 - around) * rim * 0.9 * a
        inner = np.asarray(self.inner(t, base), np.float32)
        return Image.fromarray((around * (1 - m) + inner * m).clip(0, 255).astype(np.uint8))


# ---------- the files: the video, a copy for the phone, a sheet to look through ----------
def encode(frames, song: str, out: str, first_s: float, n: int, size: tuple = SIZE, crf: int = 17, say=None) -> str:
    """The frames on the song's own track from `first_s` on (H.264, AAC)."""
    os.makedirs(os.path.dirname(out), exist_ok=True)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{size[0]}x{size[1]}", "-r", str(FPS),
           "-i", "-", "-ss", f"{first_s:.4f}", "-t", f"{n / FPS:.4f}", "-i", song, "-map", "0:v", "-map", "1:a",
           "-c:v", "libx264", "-preset", "slow", "-crf", str(crf), "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k",
           "-movflags", "+faststart", "-shortest", out]
    enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        for k, img in enumerate(frames):
            enc.stdin.write(img.tobytes())
            if say and k % (FPS * 10) == 0:
                say(k, n)
    finally:
        enc.stdin.close()
        code = enc.wait()
    if code:
        raise RuntimeError(f"ffmpeg ended with {code}")
    return out


def phone_copy(src: str, out: str, seconds: float, mb: float = 30.0, width: int = 854, run=subprocess.run) -> str:
    """A small copy that stays under `mb` megabytes (a phone's limit for a file in a chat)."""
    audio = 128
    rate = max(150.0, mb * 8192 * 0.93 / max(1.0, seconds) - audio)
    for _ in range(3):
        run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vf", f"scale={width}:-2", "-c:v", "libx264", "-preset", "slow",
             "-b:v", f"{rate:.0f}k", "-maxrate", f"{rate * 1.5:.0f}k", "-bufsize", f"{rate * 2:.0f}k", "-c:a", "aac",
             "-b:a", f"{audio}k", "-movflags", "+faststart", out], check=True)
        got = os.path.getsize(out) / 1048576
        if got <= mb:
            break
        rate *= 0.95 * mb / got
    return out


def sheet(thumbs: list, cell: tuple = (240, 135), cols: int = 8) -> Image.Image:
    """Small pictures with their time, row by row: the whole video at a glance. thumbs: [(seconds, picture)]."""
    rows = max(1, math.ceil(len(thumbs) / cols))
    img = Image.new("RGB", (cols * cell[0], rows * cell[1]), (12, 12, 12))
    draw = ImageDraw.Draw(img)
    for i, (t, pic) in enumerate(thumbs):
        x, y = (i % cols) * cell[0], (i // cols) * cell[1]
        img.paste(pic.resize(cell, Image.BILINEAR), (x, y))
        label = f"{int(t // 60)}:{t % 60:04.1f}"
        draw.rectangle([x, y, x + 46, y + 13], fill=(0, 0, 0))
        draw.text((x + 3, y + 1), label, fill=(255, 255, 255))
    return img


def join(P: dict, song: str, made: dict | None, pieces: list, name: str, title: bool = True, phone_mb: float = 30.0,
         every_s: float = 4.0, first_s: float | None = None, last_s: float | None = None, say=None) -> dict:
    """The video from its takes → {video, phone, sheet, seconds, aligned: the seams that were laid onto each other}."""
    reel = Joined(pieces, made["end"] if made else None, stageplan.guarded(made["parts"]) if made else [])
    cfg = made["brief"].get("title") if made and title else None
    head = Title(cfg, lambda t: reel.frame(round((t - reel.first) * FPS)) if reel.first <= t < reel.end else None,
                 reel.size, title_times(made)) if cfg else None
    n0 = round(((first_s or reel.first) - reel.first) * FPS)
    n1 = min(reel.total, round(((last_s or reel.end) - reel.first) * FPS))
    thumbs = []

    def frames():
        for n in range(n0, n1):
            t = reel.first + n / FPS
            img = reel.frame(n)
            if head:
                img = head.frame(t, img)
            if (n - n0) % round(every_s * FPS) == 0:
                thumbs.append((t, img.resize((240, 135), Image.BILINEAR)))
            yield img
    video = encode(frames(), song, os.path.join(P["out"], name + ".mp4"), reel.first + n0 / FPS, n1 - n0, reel.size, say=say)
    seconds = (n1 - n0) / FPS
    page = os.path.join(P["out"], name + "-sheet.jpg")
    sheet(thumbs).save(page, quality=85)
    phone = phone_copy(video, os.path.join(P["out"], name + "-phone.mp4"), seconds, phone_mb) if phone_mb else None
    return {"video": video, "phone": phone, "sheet": page, "seconds": seconds,
            "aligned": [reel.pieces[k]["seam"] for k, f in reel.fits.items() if f is not None]}


def probe(P: dict, song: str, made: dict, o: dict, run=_run, sandbox=Sandbox, say=None) -> list:
    """Whether the look carries, before the whole song is filmed: the plan's two telling places filmed and cut small."""
    spans, out = stageplan.probes(made), []
    with sandbox(P, o.get("port", PORT)):
        for k, (a, b, why) in enumerate(spans):
            folder = stage(P, "probe", f"p{k + 1}_{round(a):03d}_{round(b):03d}_{why}")
            if not take_of(folder):
                if say:
                    say("film", os.path.basename(folder))
                take = shoot(P, song, a, b - TAIL_S, folder, made["end"], o, run)
            else:
                take = take_of(folder)
            out.append({"dir": folder, "from": take["from"], "to": take["to"], "seam": take["from"], "why": why})
    return [{**p, **join(P, song, None, [p], f"probe-{k + 1}-{p['why']}", title=False, phone_mb=12, every_s=1.0)}
            for k, p in enumerate(out)]
