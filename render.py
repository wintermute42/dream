"""The painter: the image models (SD-Turbo, SDXL-Turbo, their ControlNets), one image-to-image step per picture, the
pictures and clips on request, and switching models without a gap. Used by both roles – the app on the Mac (MPS) and
the worker on the cloud GPU (CUDA). With styles.py the only part of Dream that loads PyTorch; what it paints with is
named in models.py."""
import contextlib
import gc
import io
import math
import os
import re
import sys
import threading
import time

import numpy as np
import torch
from PIL import Image, ImageOps

import config
import facekeep
import models
import styleloras
import styles
import ways

if torch.cuda.is_available():
    device, dtype = "cuda", torch.float16
    torch.backends.cuda.matmul.allow_tf32 = True
elif torch.backends.mps.is_available():
    device, dtype = "mps", torch.float16
else:
    device, dtype = "cpu", torch.float32

_pipes: dict = {}
_cn_models: dict = {}          # (model, kind) -> ControlNet
_ctl_pipes: dict = {}          # (model, kinds) -> the model with these ControlNets on top
_load_lock = threading.Lock()   # reading weights from disk, one at a time; a model holds it for its whole load, warm-up included
_build_lock = threading.Lock()  # #187: building on a loaded model (with ControlNets, the picture generator); taken before _load_lock
gpu_lock = threading.RLock()    # re-entrant: a library that empties the cache inside a step that holds it (see below)
# #129: on the Mac, a garbage collection set off by any thread (loading a model, the web server) could free GPU objects
# of the painting thread, and Metal aborts the whole app ("Cannot form weak reference to instance … of class
# MPSGraph"). So Python's cycle collector runs only between two pictures, holding the GPU, every 15 s.
if device == "mps":
    gc.disable()

    def _collect_between_pictures():
        while True:
            time.sleep(15)
            with gpu_lock:
                gc.collect()
    threading.Thread(target=_collect_between_pictures, daemon=True, name="gc").start()
_embeds: dict = {}            # (model, prompt) -> prompt embeddings, a few kept


def _guard_emptying():
    """#310: emptying the MPS cache frees the graphs of a picture being painted, and Metal aborts the whole app
    (SIGABRT in MPSGraph, 2026-12-03). Dream empties only under the GPU lock, but the libraries do it too: diffusers
    after reading a model's weights (from_pretrained), accelerate while placing them – and Dream loads models beside the
    one that paints (#61, #129: the full decoder for a picture on request, a ControlNet, the next model). So every
    emptying of the process waits for the GPU, whoever calls it."""
    mps = getattr(torch, "mps", None)
    raw = getattr(mps, "empty_cache", None)
    if raw is None or getattr(raw, "_dream_guarded", False):
        return

    def empty_cache():
        with gpu_lock:
            raw()
    empty_cache._dream_guarded = True
    mps.empty_cache = empty_cache


if device == "mps":
    _guard_emptying()


def _slerp(a, b, t):
    """Spherical blend of two noise tensors: stays Gaussian-like all the way (a plain mix would turn grey)."""
    fa, fb = a.flatten(), b.flatten()
    omega = torch.acos(torch.clamp(torch.dot(fa, fb) / (fa.norm() * fb.norm()), -1.0, 1.0))
    if omega.abs() < 1e-4:
        return (1 - t) * a + t * b
    so = torch.sin(omega)
    return (torch.sin((1 - t) * omega) / so) * a + (torch.sin(t * omega) / so) * b


@contextlib.contextmanager
def _blended_noise(pipe, seed, seed2, t):
    """Seed drift: the img2img start noise is a blend of two seeds' noise (pipelines draw it with randn_tensor)."""
    if seed2 is None or t <= 0:
        yield
        return
    mod = sys.modules[type(pipe).__module__]
    orig = mod.randn_tensor

    def blended(shape, generator=None, device=None, dtype=None, **kw):
        a = torch.randn(shape, generator=torch.Generator(device="cpu").manual_seed(seed))
        b = torch.randn(shape, generator=torch.Generator(device="cpu").manual_seed(seed2))
        return _slerp(a, b, min(float(t), 1.0)).to(device=device, dtype=dtype)

    mod.randn_tensor = blended
    try:
        yield
    finally:
        mod.randn_tensor = orig


def noise_start(strength: float) -> float:
    """How deep into the noise the input picture is put for this transformation (0..1 of the model's training range).
    Up to the middle as it is, above it gently at first and without a jump up to 1, where nothing of the input is left."""
    s = min(max(float(strength), 0.0), 1.0)
    return s if s <= 0.5 else 0.5 + 0.5 * ((s - 0.5) / 0.5) ** 1.5


def _noise_steps(kept, share: float, n: int) -> tuple[list, list]:
    """n steps from this share of the noise down: their places in the training range, and how much noise each has
    (one more: none at the end). kept: how much of a picture is left at every place (the scheduler's alphas_cumprod)."""
    top = len(kept) - 1
    at = [max(1.0, share * top * (n - k) / n) for k in range(n)]
    return at, [*(float(x) for x in np.interp(at, np.arange(len(kept)), np.sqrt((1 - kept) / kept))), 0.0]


@contextlib.contextmanager
def _started_at(pipe, share):
    """Paint from exactly this much noise on. diffusers only starts at one of the whole steps: a turbo model with one step
    took every transformation from 0.5 to 0.99 for the same 0.5 and jumped at 1. The steps asked for are spread evenly
    from there down. Only to be used with the pipeline's own strength at 1 (it then takes every step it is given)."""
    s = getattr(pipe, "scheduler", None)
    if s is None or not hasattr(s, "alphas_cumprod"):
        yield
        return
    plain = s.set_timesteps

    def placed(n, device=None, **kw):
        plain(n, device=device, **kw)                     # (also forgets the step the last picture ended with)
        at, sigmas = _noise_steps(s.alphas_cumprod.cpu().double().numpy(), share, n)
        s.timesteps = torch.tensor(at, dtype=s.timesteps.dtype, device=device)
        s.sigmas = torch.tensor(sigmas, dtype=torch.float32)

    s.set_timesteps = placed
    try:
        yield
    finally:
        del s.set_timesteps


def _prompt_embeds(p, key, prompt):
    """The encoded prompt, as the pipelines take it: {"prompt_embeds"} for SD, with {"pooled_prompt_embeds"} for SDXL
    (#187: SDXL ran its two text encoders for every picture). Encoding costs time: a few are kept. A style model
    changes SDXL's text encoders too (styles.py), so there the style and its amount belong to the key."""
    xl = models.MODELS[key][2]
    k = (key, prompt, styles.state["key"], styles.state["amt"]) if xl else (key, prompt)
    if k not in _embeds:
        if len(_embeds) >= 8:
            _embeds.pop(next(iter(_embeds)))
        if xl:
            e = p.encode_prompt(prompt=prompt, device=device, num_images_per_prompt=1, do_classifier_free_guidance=False)
            _embeds[k] = {"prompt_embeds": e[0], "pooled_prompt_embeds": e[2]}
        else:
            _embeds[k] = {"prompt_embeds": p.encode_prompt(prompt, device, 1, False)[0]}
    return _embeds[k]


def _prompt_args(p, key, prompt, prompt2=None, pt=0.0):
    """The prompt for one picture; with prompt2 and pt > 0 blended towards prompt2 (drift, scene changes)."""
    e = _prompt_embeds(p, key, prompt)
    if prompt2 is not None and prompt2 != prompt and pt > 0:
        e2, t = _prompt_embeds(p, key, prompt2), float(min(pt, 1.0))
        e = {name: torch.lerp(v, e2[name], t) for name, v in e.items()}
    return e


def _ready(key: str) -> bool:
    """Loaded and warmed up (a model is in _pipes from the moment its weights are there – its warm-up needs it)."""
    return key in _pipes and model_state["loading"] != key


def pipeline(key: str):
    """Loads a model on first use (the Mac in cloud mode never loads one)."""
    if _ready(key):                                     # #187: a model in use never waits for another one's load
        return _pipes[key]
    with _load_lock:
        if key not in _pipes:
            from diffusers import AutoencoderTiny, AutoPipelineForImage2Image
            repo, vae, _ = models.MODELS[key]
            print(f"Loading {repo} on {device} …", flush=True)
            # #129: read from disk beside the model that paints, but onto the GPU only between two pictures
            p = AutoPipelineForImage2Image.from_pretrained(repo, torch_dtype=dtype,
                                                           variant="fp16" if dtype == torch.float16 else None)
            p.vae = AutoencoderTiny.from_pretrained(vae, torch_dtype=dtype)
            if model_state["loading"] == key:
                model_state["first"] = False          # #238: downloaded – from here on it is loading, not downloading
            with gpu_lock:
                p = p.to(device)
            p.set_progress_bar_config(disable=True)
            _pipes[key] = p
            if models.MODELS[key][2] and device == "cuda" and os.environ.get("DREAM_WITH_REF") == "1":
                try:                                  # #131: a reference picture was in use – compile with its adapter
                    styles.ip_download()
                    styles.ip_ready(p)
                except Exception as e:                # the reference picture is a bonus: SDXL runs without it
                    print(f"style reference adapter not loaded: {e!r}", flush=True)
            if models.MODELS[key][2] and device == "cuda":
                try:
                    styles.prime(p)                   # #131: before compiling, so a style switch needs no new compile
                except Exception as e:
                    print(f"style models not primed: {e!r}", flush=True)
            if model_state["active"] in (None, key):  # #238: never beside a model that paints (it then runs uncompiled)
                _speed_up(key, p)
            _render(key, Image.new("RGB", (512, 512), (40, 20, 60)), "psychedelic colors", 0.5, 2, 1)  # warm up
            print(f"{key} ready.", flush=True)
    return _pipes[key]


COMPILE_CACHE = os.environ.get("DREAM_COMPILE_CACHE", os.path.join(config.HERE, "compile-cache"))
# #238: a model is compiled only before its first picture, while nothing paints – never on stage. Compiling beside a
# model that paints is not usable in one process (cloud test 2026-11-17: 0.2–0.4 pictures/s, because the compiler holds
# Python's lock, and broken pictures, because its tracing patches every module call of the process), and compiling
# inside a picture holds the stage for minutes. So after the compile PyTorch only runs what is compiled
# ("eager_on_recompile"): a picture the model was not compiled for (another size or format, pose or outlines, the
# reference picture's adapter) is painted uncompiled at once – the same look, somewhat slower, no pause.
compile_state = {"since": None, "cached": False, "shapes": None}   # the compile under way: since when, from the cache,
#                                                       and the kinds of pictures (_shape) painted during it
_compiled: dict = {}                                  # model -> the kinds of pictures it was compiled for
_plain = {"key": None}                                # the model whose last picture was painted uncompiled, compiling being on
_run_only = {"on": False}                             # PyTorch runs compiled code and compiles nothing new
RECOMPILE_AFTER = 3.0
# The pictures a model is compiled for at the start: the usual sizes, square and 16:9 (the stage widens a size to the
# next multiple of 64: static/index.html, dims()). Every one makes the start longer, so only these.
START_SIZES = (512, 384)
START_SHAPES = tuple((w, h) for wide in (False, True) for h in START_SIZES
                     for w in [round(h * 16 / 9 / 64) * 64 if wide else h])


_no_compile = {"on": False}     # #335: the subconscious' journey paints its own size – compiling for the stage's is waste


def _compile_wanted() -> bool:
    return device == "cuda" and os.environ.get("DREAM_COMPILE", "1") != "0" and not _no_compile["on"]


def _stance(run_only: bool) -> None:
    """Whether PyTorch may compile (before a model's first picture) or only runs what is compiled (on stage)."""
    try:
        torch.compiler.set_stance("eager_on_recompile" if run_only else "default")
        _run_only["on"] = run_only
    except Exception as e:                            # a PyTorch without stances: as before #238, see compiling()
        _run_only["on"] = False
        print(f"compile stance not set ({str(e).splitlines()[0][:120]})", flush=True)


def _shape(img, control: bool, ref: bool) -> tuple:
    """What a compiled model is compiled for: the picture's size, pose/outlines on top, the reference adapter."""
    return (*img.size, bool(control), bool(ref))


def _note_shape(key, img, control, ref) -> None:
    """Notes what kind of picture is painted now: during the compile what the model is compiled for, afterwards
    whether this one is painted uncompiled. Only where models are compiled (the cloud GPU)."""
    if compile_state["shapes"] is not None:           # the compile's own pictures
        compile_state["shapes"].add(_shape(img, control, ref))
    elif _compile_wanted():
        _plain["key"] = key if _shape(img, control, ref) not in _compiled.get(key, ()) else None


def compiling(now: float | None = None) -> float | None:
    """Since when (time.time()) a model is being compiled, or None: nothing compiles. Without stances (an older
    PyTorch) a compiled model compiles again by itself, inside a picture, when something it was not compiled for
    arrives: a picture of a compiled model that has been in work for RECOMPILE_AFTER seconds is that."""
    if compile_state["since"]:
        return compile_state["since"]
    key, since = _busy["key"], _busy["since"]
    now = time.time() if now is None else now
    stuck = not _run_only["on"] and key in _compiled and since and now - since > RECOMPILE_AFTER
    return since if stuck else None


def _cache_file(key, p):
    """#131: the compiled code depends on GPU, PyTorch, model and adapter – one cache file for each such combination."""
    gpu = re.sub(r"[^A-Za-z0-9]+", "-", torch.cuda.get_device_name(0)).strip("-")
    ref = "-ref" if getattr(p, "_dream_ip", False) else ""
    shapes = f"-{len(START_SHAPES)}shapes"               # a cache of fewer shapes would never be completed (it is saved once)
    return os.path.join(COMPILE_CACHE, f"{gpu}-torch{torch.__version__.split('+')[0]}-{key}{ref}{shapes}.bin")


def _speed_up(key, p):
    """#100/#131: on an NVIDIA GPU (the cloud) the model is compiled before its first picture: torch.compile of the
    UNet and the tiny decoder, channels-last memory and TF32, one variant (the reference adapter only if it was in
    use). The compiled code is kept as a cache file that dream-cloud brings to the Mac and back to the next GPU of the
    same type: the first start on a GPU type compiles for some minutes, later ones about one. #238: afterwards nothing
    compiles any more (see above) – what was not compiled here is painted uncompiled.
    If compiling fails, the model simply runs as before. DREAM_COMPILE=0 switches it off."""
    if not _compile_wanted():
        return
    torch.backends.cuda.matmul.allow_tf32 = True
    torch.backends.cudnn.allow_tf32 = True
    torch.backends.cudnn.benchmark = True
    cache = _cache_file(key, p)
    if os.path.isfile(cache):
        try:
            with open(cache, "rb") as f:
                torch.compiler.load_cache_artifacts(f.read())
            print(f"{key}: compiling with the cache {os.path.basename(cache)} (about a minute) …", flush=True)
        except Exception as e:                           # an old or broken cache: compile from scratch
            print(f"{key}: cache not usable ({str(e).splitlines()[0][:120]})", flush=True)
            cache_hit = False
        else:
            cache_hit = True
    else:
        cache_hit = False
        print(f"{key}: compiling for this GPU type for the first time (some minutes; later starts about one) …", flush=True)
    eager = (p.unet, p.vae.decoder)
    t0 = time.time()
    compile_state.update(since=t0, cached=cache_hit, shapes=set())   # #238: /health and /stats say that it compiles
    _stance(run_only=False)
    try:
        p.unet.to(memory_format=torch.channels_last)
        p.unet = torch.compile(p.unet, fullgraph=False)
        p.vae.decoder = torch.compile(p.vae.decoder, fullgraph=False)
        look = {"ref": ""} if getattr(p, "_dream_ip", False) else None   # with the adapter: its one variant
        for shape in START_SHAPES:                       # the usual pictures, compiled now – nothing is compiled on stage
            _render(key, Image.new("RGB", shape, (40, 20, 60)), "psychedelic colors", 0.5, 2, 1, look=look)
        _compiled[key] = compile_state["shapes"]
        print(f"{key}: compiled for the GPU in {time.time() - t0:.0f} s", flush=True)
    except Exception as e:                               # compiling is a bonus: without it Dream still works
        p.unet, p.vae.decoder = eager
        print(f"{key}: compiling failed, running uncompiled ({str(e).splitlines()[0][:160]})", flush=True)
        return
    finally:
        compile_state.update(since=None, cached=False, shapes=None)
        _stance(run_only=True)                           # from here on: compiled code is run, nothing new is compiled
    if not cache_hit:
        try:
            art = torch.compiler.save_cache_artifacts()
            if art:
                os.makedirs(COMPILE_CACHE, exist_ok=True)
                with open(cache + ".part", "wb") as f:
                    f.write(art[0])
                os.replace(cache + ".part", cache)
                print(f"{key}: compile cache saved ({len(art[0]) // 1_000_000} MB)", flush=True)
        except Exception as e:
            print(f"{key}: compile cache not saved ({e!r})", flush=True)


def control_pipeline(key: str, kinds: tuple):
    """The same model with the ControlNets of these kinds on top (one or several; loaded on first use)."""
    if (key, kinds) in _ctl_pipes:                      # #187: built already – no lock, so a model that loads in the
        return _ctl_pipes[(key, kinds)]                 # background (it holds _load_lock) never stops these pictures
    with _build_lock:
        if (key, kinds) not in _ctl_pipes:
            from diffusers import AutoPipelineForImage2Image, ControlNetModel
            for k in kinds:
                if (key, k) not in _cn_models:
                    print(f"Loading ControlNet {models.CONTROLNETS[k][key]} …", flush=True)
                    with _load_lock:                    # only a ControlNet used for the first time waits for a load
                        cn = ControlNetModel.from_pretrained(models.CONTROLNETS[k][key], torch_dtype=dtype)
                    with gpu_lock:
                        _cn_models[(key, k)] = cn.to(device)
            cns = [_cn_models[(key, k)] for k in kinds]
            p = AutoPipelineForImage2Image.from_pipe(_pipes[key], controlnet=cns[0] if len(cns) == 1 else cns)
            p.set_progress_bar_config(disable=True)
            _ctl_pipes[(key, kinds)] = p
            print(f"{key} + {' + '.join(kinds)} ready.", flush=True)
    return _ctl_pipes[(key, kinds)]


# #348: the depth ControlNet comes in the background – the stage paints on without it until it is there
_guide: dict = {}                   # model -> "loading", "ready" or "failed"
_guide_rest: dict = {}              # model -> no new try before then (no network, no room, …)
GUIDE_REST_S = 60.0


def guide_ready(key: str) -> bool:
    """Is the depth ControlNet of this model there? The first time it is asked for, its load starts."""
    if (key, "depth") in _cn_models:
        _guide[key] = "ready"
        return True
    if _guide.get(key) != "loading" and time.monotonic() >= _guide_rest.get(key, 0.0):
        _guide[key] = "loading"
        threading.Thread(target=_load_guide, args=(key,), daemon=True).start()
    return False


def _load_guide(key: str):
    try:
        from huggingface_hub import snapshot_download
        name = "diffusion_pytorch_model"                 # downloaded before any lock is taken: outlines and pose go on meanwhile
        snapshot_download(models.CONTROLNETS["depth"][key], allow_patterns=["config.json", f"{name}.safetensors", f"{name}.bin"])
        control_pipeline(key, ("depth",))
        _guide[key] = "ready"
    except Exception as e:                               # never worth a picture: it is painted without
        print(f"depth ControlNet for {key} failed: {e!r}"[:300], flush=True)
        _guide[key], _guide_rest[key] = "failed", time.monotonic() + GUIDE_REST_S


def depth_image(near, size):
    """The depth map as the ControlNets learned it: grey, near is bright – the red channel of a map (depth.pack_map)."""
    return Image.merge("RGB", [near.getchannel("R").resize(size, Image.BICUBIC)] * 3)


def edge_map(img):
    """#113: the outlines of a picture, white on black (as the canny ControlNets learned them): a light blur against
    camera noise, the gradient strength (Sobel), the strongest ~10 % kept and thinned to the local maxima across the
    edge – thin lines along body, arms and furniture, like a canny edge picture."""
    from PIL import ImageFilter, ImageOps
    g = np.asarray(ImageOps.grayscale(img).filter(ImageFilter.GaussianBlur(1.4)), dtype=np.float32)
    p = np.pad(g, 1, mode="edge")
    gx = (p[:-2, 2:] + 2 * p[1:-1, 2:] + p[2:, 2:]) - (p[:-2, :-2] + 2 * p[1:-1, :-2] + p[2:, :-2])
    gy = (p[2:, :-2] + 2 * p[2:, 1:-1] + p[2:, 2:]) - (p[:-2, :-2] + 2 * p[:-2, 1:-1] + p[:-2, 2:])
    mag = np.hypot(gx, gy)
    # thin: keep a pixel only where it is the strongest along its gradient direction (horizontal or vertical step)
    m = np.pad(mag, 1, mode="edge")
    horiz = np.abs(gx) >= np.abs(gy)
    keep = np.where(horiz, (mag >= m[1:-1, :-2]) & (mag >= m[1:-1, 2:]), (mag >= m[:-2, 1:-1]) & (mag >= m[2:, 1:-1]))
    thr = max(float(np.percentile(mag, 90)), 20.0)
    out = ((mag >= thr) & keep).astype(np.uint8) * 255
    return Image.fromarray(out).convert("RGB")


# time spent rendering and pictures made (for the load display); #238: the picture in work – its model, since when
_busy = {"t": 0.0, "n": 0, "key": None, "since": None}

# ---------- measuring (#180): where the time of a picture goes ----------
# Off it costs nothing. During a measurement run every part of a picture is timed – synchronised with the GPU, so the
# times are real (that makes the run itself a little slower) – and gathered as milliseconds per part.
_perf: dict = {"on": False, "steps": {}, "frames": 0}
_perf_frame = threading.local()


def _gpu_sync():
    with contextlib.suppress(Exception):
        if device == "mps":
            torch.mps.synchronize()
        elif device == "cuda":
            torch.cuda.synchronize()


def perf_add(name: str, ms: float):
    if _perf["on"]:
        _perf["steps"].setdefault(name, []).append(ms)


@contextlib.contextmanager
def _perf_part(label: str):
    """Adds the time of one part of the current picture (only while measuring)."""
    cur = getattr(_perf_frame, "cur", None)
    if not _perf["on"] or cur is None:
        yield
        return
    _gpu_sync()
    t = time.perf_counter()
    try:
        yield
    finally:
        _gpu_sync()
        cur[label] = cur.get(label, 0.0) + (time.perf_counter() - t) * 1000


def _perf_wrap(obj, name: str, label: str):
    """Times a method of a model part (UNet, decoder, text encoding) from now on; costs nothing while not measuring."""
    f = getattr(obj, name, None)
    if f is None or getattr(f, "_dream_perf", False):
        return

    def timed(*a, **k):
        with _perf_part(label):
            return f(*a, **k)
    timed._dream_perf = True
    setattr(obj, name, timed)


# #361: pictures take the card in turns, in the order they asked for it. A lock alone is not fair: the live dream
# took it back at once after every picture, and a clip made beside it (✨ Clip from the dream) waited – measured with
# SD-Turbo at 512 px: 9 s alone, 62 s beside the dream. In turns the two share the card evenly while the clip is made.
_turns = threading.Condition()
_queue: list = []
_in_turn = threading.local()
TURN_WAIT_S = 5.0                                     # never stuck behind a turn that does not end


@contextlib.contextmanager
def _gpu_turn():
    """The GPU for one picture, in turn – and, while measuring, how long the picture waited for it."""
    t = time.perf_counter()
    nested = getattr(_in_turn, "on", False)
    me = object()
    if not nested:
        with _turns:
            _queue.append(me)
            _turns.wait_for(lambda: _queue[0] is me, timeout=TURN_WAIT_S)
    try:
        with gpu_lock:
            _in_turn.on = True
            cur = getattr(_perf_frame, "cur", None)
            if cur is not None:
                cur["wait_gpu"] = cur.get("wait_gpu", 0.0) + (time.perf_counter() - t) * 1000
            try:
                yield
            finally:
                _in_turn.on = nested
    finally:
        if not nested:
            with _turns:
                if me in _queue:
                    _queue.remove(me)
                _turns.notify_all()


def _render(key, img, prompt, strength, steps, seed, pose=None, pose_scale=0.8, seed2=None, st=0.0, prompt2=None, pt=0.0,
            edges=0.0, look=None, near=None, near_scale=0.5):
    """seed2/st: start noise blended from seed towards seed2; prompt2/pt: prompt blended towards prompt2 (drift);
    edges: how strongly the input's outlines lead (0 = off, #113); near/near_scale: its depth map and how strongly that
    leads (#348); look: the real style for SDXL (#123):
    {"style": key, "sa": amount, "ref": reference hash, "ra": amount}."""
    t0 = time.time()
    _perf_frame.cur = {} if _perf["on"] else None     # #180
    _busy.update(key=key, since=t0)
    try:
        return _render_now(key, img, prompt, strength, steps, seed, pose, pose_scale, seed2, st, prompt2, pt, edges, look,
                           near, near_scale)
    finally:
        _busy.update(key=None, since=None)
        _busy["t"] += time.time() - t0
        _busy["n"] += 1
        cur, _perf_frame.cur = _perf_frame.cur, None
        if cur is not None and _perf["on"]:
            _perf["frames"] += 1
            for k, v in cur.items():
                perf_add(k, v)
            perf_add("render", (time.time() - t0) * 1000)


def _render_now(key, img, prompt, strength, steps, seed, pose, pose_scale, seed2, st, prompt2, pt, edges=0.0, look=None,
                near=None, near_scale=0.5):
    p = _pipes[key]
    # SD/SDXL-Turbo denoise int(steps * strength) times, at least once, from the noise of this transformation on
    steps, start = max(1, int(steps * strength)), noise_start(strength)
    gen = torch.Generator(device="cpu").manual_seed(seed)    # same noise every frame = calmer motion
    args = dict(image=img, strength=1.0, num_inference_steps=steps, guidance_scale=0.0,
                generator=gen, output_type="pil")
    if _perf["on"]:                                            # #180: time the parts of the picture
        _perf_wrap(p.unet, "forward", "unet")
        _perf_wrap(p.vae, "decode", "decode")
    with _gpu_turn(), torch.no_grad():
        if models.MODELS[key][2]:                                    # #123: style model and reference picture (SDXL only)
            look = look or {}
            styles.apply(p, look.get("style"), look.get("sa", 0))
            if look.get("ref") and not getattr(p, "_dream_ip", False):
                styles.ip_load_later(p)                       # first reference picture: the adapter comes in the background
                if getattr(p, "_dream_ip", False) and hasattr(p.unet, "_orig_mod"):
                    _compiled.pop(key, None)
                    p.unet = p.unet._orig_mod                 # #131: with the adapter it paints uncompiled (a new
                    for (k, _), cp in _ctl_pipes.items():     # compile would hold the stage for minutes); the next
                        if k == key:                          # cloud start compiles it with the adapter
                            cp.unet = p.unet
            args.update(styles.ip_args(p, look.get("ref"), look.get("ra", 0)))
        with _perf_part("prompt"):                            # #187: encoded once per prompt, for every way to paint
            args.update(_prompt_args(p, key, prompt, prompt2, pt))
        if pose is not None or edges > 0 or near is not None:  # skeleton, outlines and/or depth shape the picture
            kinds, imgs, scales = [], [], []
            if pose is not None:
                kinds.append("pose"); imgs.append(pose.resize(img.size)); scales.append(float(pose_scale))
            if edges > 0:
                kinds.append("edges"); imgs.append(edge_map(img)); scales.append(float(edges))
            if near is not None:
                kinds.append("depth"); imgs.append(depth_image(near, img.size)); scales.append(float(near_scale))
            pp = _ctl_pipes[(key, tuple(kinds))]
            _note_shape(key, img, True, "ip_adapter_image_embeds" in args)
            if _perf["on"]:
                _perf_wrap(pp.controlnet, "forward", "controlnet")
            one = len(kinds) == 1
            with _started_at(pp, start), _blended_noise(pp, seed, seed2, st):
                out = pp(control_image=imgs[0] if one else imgs,
                         controlnet_conditioning_scale=scales[0] if one else scales, **args)
        else:
            _note_shape(key, img, False, "ip_adapter_image_embeds" in args)
            with _started_at(p, start), _blended_noise(p, seed, seed2, st):
                out = p(**args)
    return out.images[0]


# ---------- switching models without a gap (#61) ----------
# The model in use keeps dreaming while the next one loads in the background; then the old one is freed.
model_state = {"active": None, "loading": None, "error": None, "error_key": None, "error_at": 0.0, "first": False}


def _free_memory():
    with gpu_lock:                                   # #129: never while a picture is being painted
        _free_memory_now()


def _free_memory_now():
    gc.collect()
    if device == "mps":
        torch.mps.empty_cache()
    elif device == "cuda":
        torch.cuda.empty_cache()


def release(key):
    """Frees a model and everything built on it (pose ControlNet, picture generator, prompt cache)."""
    with _build_lock, _load_lock, gpu_lock:
        for d in (_pipes, _t2i, _full_vae):
            d.pop(key, None)
        _compiled.pop(key, None)
        for d in (_cn_models, _ctl_pipes):
            for k in [k for k in d if k[0] == key]:
                d.pop(k, None)
        for k in [k for k in _embeds if k[0] == key]:
            _embeds.pop(k, None)
        if models.MODELS.get(key, (0, 0, False))[2]:
            styles.forget()
    _free_memory()
    print(f"{key} freed.", flush=True)


def _room_for(key) -> bool:
    """Is there room to load key while the current model stays? (unknown → yes, the OS will cope)"""
    try:
        import psutil
        return psutil.virtual_memory().available / 1e9 > models.NEED_GB.get(key, 9.0) + 2.0
    except Exception:
        return True


def _load_in_background(key):
    def run():
        try:
            old = model_state["active"]
            if old and old != key and not _room_for(key):
                # too little memory for both: free the old one first (the stage holds its last picture meanwhile)
                print(f"little memory: freeing {old} before loading {key}", flush=True)
                model_state["active"] = None
                release(old)
            pipeline(key)
            model_state["error"] = model_state["error_key"] = None
        except Exception as e:                       # e.g. not downloaded, no network: keep the old one
            print(f"loading {key} failed: {e!r}", flush=True)
            model_state.update(error=f"{type(e).__name__}: {e}"[:300], error_key=key, error_at=time.time())
            _pipes.pop(key, None)
            _free_memory()
        finally:
            model_state["loading"] = None

    model_state["loading"] = key
    threading.Thread(target=run, daemon=True, name=f"load-{key}").start()


def _drop_others(keep):
    for old in [k for k in list(_pipes) if k != keep]:
        release(old)


def downloaded_gb(repo: str, cache: str | None = None) -> float | None:
    """#238: how much of a model has arrived in the download cache (finished and unfinished files); None: not known."""
    try:
        if cache is None:
            from huggingface_hub.constants import HF_HUB_CACHE as cache
        with os.scandir(os.path.join(cache, "models--" + repo.replace("/", "--"), "blobs")) as files:
            return round(sum(f.stat().st_size for f in files if f.is_file()) / 1e9, 2)
    except Exception:
        return None


def progress(now: float | None = None) -> dict:
    """#238: where the renderer stands, for /health and /stats – so a cloud GPU that loads or compiles says so itself
    instead of just sending no pictures. "ready": the next picture comes at once. "painting": a model is there and
    paints (while it is compiled before its first picture it does not); "unoptimized": it painted its last picture
    uncompiled, because it was not compiled for that kind of picture – slower, but without a pause."""
    now = time.time() if now is None else now
    loading, since = model_state["loading"], compiling(now)
    out = {"model": model_state["active"], "loading": loading, "model_error": model_state["error"],
           "first_download": bool(model_state["first"]), "compiling": since is not None}
    if since is not None:
        out.update(compiling_s=int(now - since), compile_cached=bool(compile_state["cached"]))
    if loading and model_state["first"]:
        got = downloaded_gb(models.MODELS[loading][0])
        if got is not None:
            out["download_gb"] = got
    paints = _ready(model_state["active"])            # the model in use paints on while another one loads
    out["failed"] = bool(model_state["error"]) and not _pipes and not loading   # nothing to paint with, nothing coming
    out["ready"] = since is None and (paints or not loading) and not out["failed"]
    out["painting"] = paints and since is None
    out["unoptimized"] = out["painting"] and _plain["key"] is not None and _plain["key"] == model_state["active"]
    return out


def preload(keys) -> None:
    """DREAM_PRELOAD (the cloud GPU): the models are loaded at the start – #238: beside the server, which answers
    meanwhile and tells how far the load is (downloading, loading, compiling)."""
    def run():
        if KLEIN_LIVE:                                # the music video's trial: klein is there before the worker is ready
            try:
                _klein_pipe()
            except Exception as e:
                print(f"loading klein failed: {e!r}", flush=True)
        for key in keys:
            model_state.update(loading=key, first=not _in_cache(models.MODELS[key][0]))
            try:
                pipeline(key)
            except Exception as e:
                print(f"loading {key} failed: {e!r}", flush=True)
                model_state.update(error=f"{type(e).__name__}: {e}"[:300], error_key=key, error_at=time.time())
                _pipes.pop(key, None)
            finally:
                model_state.update(loading=None, first=False)

    if keys:
        model_state["loading"] = keys[0]              # said before the server answers its first question
        threading.Thread(target=run, daemon=True, name="preload").start()


def _in_cache(repo: str) -> bool:
    """#179: whether a model is already downloaded (else its first load is a download of gigabytes)."""
    try:
        from huggingface_hub import try_to_load_from_cache
        return isinstance(try_to_load_from_cache(repo, "model_index.json"), str)
    except Exception:
        return True                                    # unknown: no download hint rather than a wrong one


def use_model(key) -> str:
    """The model to paint the next picture with: the wanted one once it is ready, the current one until then."""
    key = key if key in models.MODELS else "sd-turbo"
    active = model_state["active"]
    if not _ready(key):                               # #187: not before its warm-up picture is through either
        if active in _pipes:                          # keep painting with the current model meanwhile
            failed_lately = model_state["error_key"] == key and time.time() - model_state["error_at"] < 60
            if not model_state["loading"] and not failed_lately:
                _load_in_background(key)
            if not model_state["loading"]:
                _drop_others(active)                  # e.g. switched there and back: the half-wanted one goes
            return active
        # nothing to paint with: wait for it (the stage holds its picture) – and say so (#179: on the very first start the
        # model is downloaded first, which takes minutes; the stage shows it instead of an empty "Connected")
        if model_state["loading"] != key:             # #238: else the worker loads it already and has said so
            model_state["loading"], model_state["first"] = key, not _in_cache(models.MODELS[key][0])
        try:
            pipeline(key)
        finally:
            model_state["loading"], model_state["first"] = None, False
    if key != active:
        model_state["active"] = key
        if model_state["error_key"] == key:
            model_state["error"] = model_state["error_key"] = None
    if not model_state["loading"]:
        _drop_others(key)                             # the old model goes once the new one paints
    return key


def dream(key, img, prompt, strength, steps, seed, pose=None, pose_scale=0.8, edges=0.0, look=None, near=None, near_scale=0.5, **drift):
    if facekeep.FILE:                                  # the music video's trial: the input's faces stay (facekeep.py)
        out, used = _dream(key, img, prompt, strength, steps, seed, pose, pose_scale, edges, look, near, near_scale, **drift)
        return facekeep.apply(img, out), used
    return _dream(key, img, prompt, strength, steps, seed, pose, pose_scale, edges, look, near, near_scale, **drift)


def _dream(key, img, prompt, strength, steps, seed, pose=None, pose_scale=0.8, edges=0.0, look=None, near=None, near_scale=0.5, **drift):
    if KLEIN_LIVE:                                     # the music video's trial: see klein_dream
        return klein_dream(img, prompt, strength, steps, seed, **{k: drift[k] for k in ("seed2", "st", "prompt2", "pt") if k in drift}), key
    key = use_model(key)
    if near is not None and not guide_ready(key):
        near = None
    kinds = tuple(k for k, on in (("pose", pose is not None), ("edges", edges > 0), ("depth", near is not None)) if on)
    if kinds:
        control_pipeline(key, kinds)
    return _render(key, img, prompt, strength, steps, seed, pose, pose_scale, edges=edges, look=look, near=near,
                   near_scale=near_scale, **drift), key


# ---------- pictures and clips on request (picture generator, #56) ----------
_t2i: dict = {}
_full_vae: dict = {}


def _maker(key):
    """Text-to-image pipeline sharing the weights of the live pipeline (no extra download, no extra memory)."""
    p = pipeline(key)
    if key in _t2i and key in _full_vae:              # #187: built already – no lock
        return _t2i[key]
    with _build_lock:
        if key not in _t2i:
            from diffusers import AutoPipelineForText2Image
            t = AutoPipelineForText2Image.from_pipe(p)
            t.set_progress_bar_config(disable=True)
            _t2i[key] = t
        if key not in _full_vae:                  # the full decoder draws finer detail than the live one (SD only:
            _full_vae[key] = None                 # the SDXL decoder turns black in fp16 on the Mac)
            if not models.MODELS[key][2]:
                try:
                    from diffusers import AutoencoderKL
                    with _load_lock:
                        _full_vae[key] = AutoencoderKL.from_pretrained(
                            models.MODELS[key][0], subfolder="vae", torch_dtype=dtype, local_files_only=True,
                            variant="fp16" if dtype == torch.float16 else None).to(device)
                except Exception as e:            # not in the cache: the live decoder will do
                    print(f"full VAE for {key} not available ({type(e).__name__}); using the fast one", flush=True)
    return _t2i[key]


@contextlib.contextmanager
def _decoder(p, key):
    """Uses the full decoder for one call, then gives the pipeline its fast decoder back."""
    full = _full_vae.get(key)
    if full is None:
        yield
        return
    fast = p.vae
    p.vae = full
    try:
        yield
    finally:
        p.vae = fast


# #352: a picture or clip made in the background (made by itself) leaves the live dream most of the graphics card: after
# each pass it waits so long that it takes at most GENTLE_SHARE of the time; the live pictures are painted meanwhile
# (they wait for the same gpu_lock). One pass still holds the card for its own length (about half a second on the Mac).
GENTLE_SHARE = 0.25
GENTLE_MAX_S = 6.0


def gentle(busy_s: float, sleep=time.sleep) -> float:
    """Waits after a pass that held the graphics card for busy_s seconds; returns how long."""
    wait = min(GENTLE_MAX_S, max(0.0, busy_s) * (1 / GENTLE_SHARE - 1))
    if wait > 0:
        sleep(wait)
    return wait


def make_picture(key, prompt, w, h, seed, refine=True, steps=4, rest=None):
    """One picture from text: 4 steps at the live size, then a light pass at 1.5× size for detail.
    #160: steps=1 for a quick sketch (a Dreamy Eyes mask) that holds the stage only a moment.
    #352: rest(seconds) – called after each pass with the time it held the graphics card (see `gentle`)."""
    if KLEIN_LIVE:                                     # the music video's trial: a klein worker paints the stills too
        t0 = time.time()
        img = klein_still(prompt, w, h, seed, refine)
        if rest:
            rest(time.time() - t0)
        return img
    key = key if _ready(key) else (model_state["active"] or key)
    key = key if key in models.MODELS else "sd-turbo"
    t = _maker(key)
    gen = torch.Generator(device="cpu").manual_seed(seed)
    t0 = time.time()
    try:
        with gpu_lock, torch.no_grad(), _decoder(t, key):
            img = t(prompt=prompt, width=w, height=h, num_inference_steps=steps, guidance_scale=0.0,
                    generator=gen, output_type="pil").images[0]
        if rest:
            rest(time.time() - t0)
        if refine:
            t1 = time.time()
            big = img.resize((int(w * 1.5) // 8 * 8, int(h * 1.5) // 8 * 8), Image.LANCZOS)
            p = _pipes[key]
            with gpu_lock, torch.no_grad(), _decoder(p, key):
                img = p(prompt=prompt, image=big, strength=0.3, num_inference_steps=4, guidance_scale=0.0,
                        generator=torch.Generator(device="cpu").manual_seed(seed), output_type="pil").images[0]
            if rest:
                rest(time.time() - t1)
        return img
    finally:
        _busy["t"] += time.time() - t0
        _busy["n"] += 1


def _step_view(img, zoom, rot):
    """The next camera position of a clip: a little closer and turned (same size)."""
    w, h = img.size
    out = img.rotate(rot, resample=Image.BICUBIC, expand=False, fillcolor=None)
    dx, dy = w * zoom / 2, h * zoom / 2
    return out.crop((dx, dy, w - dx, h - dy)).resize((w, h), Image.BICUBIC)


def _view_at(img, zoom, rot, i):
    """The picture as seen after i camera steps (for anchoring the clip to its first picture)."""
    w, h = img.size
    scale = (1 - zoom) ** i
    out = img.rotate(rot * i, resample=Image.BICUBIC)
    dx, dy = w * (1 - scale) / 2, h * (1 - scale) / 2
    return out.crop((dx, dy, w - dx, h - dy)).resize((w, h), Image.BICUBIC)


def make_clip(key, start, prompt, frames, zoom, rot, strength, seed, emit, rest=None):
    """A clip from a picture: the view moves in while the dream keeps painting. Each frame grows out of the one
    before (smooth), held half-way to the first picture seen from the same place (no drift into mush).
    #352: rest(seconds) – called after each frame with the time it took (see `gentle`)."""
    key = key if _ready(key) else (model_state["active"] or key)
    key = key if key in models.MODELS else "sd-turbo"
    pipeline(key)
    img = start
    for i in range(1, frames + 1):
        moved = Image.blend(_step_view(img, zoom, rot), _view_at(start, zoom, rot, i), 0.5)
        t = time.time()
        img = _render(key, moved, prompt, strength, 4, seed)
        if rest:
            rest(time.time() - t)
        emit(i - 1, img)


def journey_key(img, prompt, prompt2, u, seed, seed2, strength=None):
    """#335: one key picture of the subconscious' journey (ways.py): the picture before, seen a little closer, painted on
    while the prompt and the start noise are at u of the way from prompt/seed to prompt2/seed2 – the live dream's morph,
    with more steps (ways.JOURNEY). The video model goes first: the two never share the memory. `strength`: more for
    the journey's goal picture."""
    J = ways.JOURNEY
    if _motion:
        with gpu_lock:
            _motion.clear()
        _free_memory()
    _no_compile["on"] = True                           # the worker paints nothing else: it stays so in this process
    pipeline(J["model"])
    return _render(J["model"], img, prompt, strength or J["strength"], J["steps"], seed, seed2=seed2, st=u,
                   prompt2=prompt2, pt=u)


# #318 "Real motion": a video model moves a picture of Dream's – Wan 2.2 TI2V-5B (Apache 2.0), its image-to-video
# mode. 61 frames at 24 fps (2.5 s; the library plays them forth and back: 5 s), at about 960 × 544 pixels (its native
# size is 1280 × 704 – a third of the pixels is much faster). The text encoder (11 GB) runs first and goes before the
# model itself (10 GB in bfloat16) is loaded, so the two never sit in memory together. The first use downloads 34 GB.
MOTION = {"repo": "Wan-AI/Wan2.2-TI2V-5B-Diffusers", "frames": 61, "fps": 24, "steps": 30, "guidance": 5.0,
          "area": 960 * 544, "multiple": 32, "download_gb": 34.2,
          "words": "slow dreamlike motion, gentle flowing movement",
          "negative": "static, still picture, frozen, blurry, low quality, jpeg artifacts, deformed, distorted limbs, "
                      "extra fingers, watermark, text, subtitles, logo"}
# #319: on a rented GPU the subconscious may take the larger Wan 2.2 A14B (picture → video, two experts of 14B –
# transformer and transformer_2 –, an 80 GB GPU); DREAM_MOTION_MODEL chooses, the Mac keeps TI2V-5B
MOTION_MODELS = {"ti2v-5b": "Wan-AI/Wan2.2-TI2V-5B-Diffusers", "a14b": "Wan-AI/Wan2.2-I2V-A14B-Diffusers"}
MOTION_DEFAULT = MOTION["repo"]


def motion_repo(name: str) -> str:
    return MOTION_MODELS.get(name or "", MOTION_DEFAULT)


MOTION["repo"] = motion_repo(os.environ.get("DREAM_MOTION_MODEL", ""))
MOTION_FILES = ["model_index.json", "scheduler/*", "text_encoder/*", "tokenizer/*", "transformer/*", "transformer_2/*",
                "vae/*"]
_motion: dict = {}


def motion_size(w, h, area=None) -> tuple:
    """The video's size: the picture's shape at about MOTION["area"] pixels, both sides a multiple of 32."""
    m = MOTION["multiple"]
    s = math.sqrt((area or MOTION["area"]) / (w * h))
    return max(m, round(w * s / m) * m), max(m, round(h * s / m) * m)


def motion_ready() -> bool:
    """Whether the video model is downloaded completely (its parts are many files; the transformer's index is last)."""
    try:
        from huggingface_hub import try_to_load_from_cache
        return all(isinstance(try_to_load_from_cache(MOTION["repo"], f), str) for f in
                   ("model_index.json", "transformer/diffusion_pytorch_model.safetensors.index.json",
                    "text_encoder/model.safetensors.index.json", "vae/diffusion_pytorch_model.safetensors"))
    except Exception:
        return False


def motion_download(stop=None, report=None, wait=0.5) -> bool:
    """Downloads the video model once (34 GB, resumes where it stopped). report(gb) while it arrives. False: stop was
    set – the download goes on in the background and the next job takes it up."""
    if motion_ready():
        return True
    box = {}

    def run():
        try:
            from huggingface_hub import snapshot_download
            snapshot_download(MOTION["repo"], allow_patterns=MOTION_FILES)
        except Exception as e:
            box["error"] = e
        finally:
            box["done"] = True
    threading.Thread(target=run, daemon=True, name="motion-download").start()
    while not box.get("done"):
        if stop is not None and stop.is_set():
            return False
        if report:
            report(downloaded_gb(MOTION["repo"]) or 0.0)
        time.sleep(wait)
    if "error" in box:
        raise box["error"]
    return True


def _motion_dtype():
    return torch.bfloat16 if device in ("mps", "cuda") else torch.float32


def _motion_embeds(prompt):
    """The prompt (and what is not wanted) through the text encoder – loaded for this, then let go again."""
    from diffusers import WanImageToVideoPipeline
    with _load_lock:
        enc = WanImageToVideoPipeline.from_pretrained(MOTION["repo"], transformer=None, vae=None,
                                                      torch_dtype=_motion_dtype(), local_files_only=True)
    try:
        with gpu_lock, torch.no_grad():
            enc.text_encoder.to(device)
            pe, ne = enc.encode_prompt(prompt=prompt, negative_prompt=MOTION["negative"], do_classifier_free_guidance=True,
                                       max_sequence_length=512, device=device)
        return pe, ne
    finally:
        del enc
        _free_memory()


def _motion_pipe():
    """The video model without its text encoder (the prompt comes as embeddings), kept until release_unused()."""
    if "pipe" not in _motion:
        from diffusers import AutoencoderKLWan, WanImageToVideoPipeline
        with _load_lock:
            vae = AutoencoderKLWan.from_pretrained(MOTION["repo"], subfolder="vae", torch_dtype=torch.float32,
                                                   local_files_only=True)
            pipe = WanImageToVideoPipeline.from_pretrained(MOTION["repo"], vae=vae, text_encoder=None, tokenizer=None,
                                                           torch_dtype=_motion_dtype(),
                                                           local_files_only=True)
        with gpu_lock:
            pipe.to(device)
        with contextlib.suppress(Exception):
            pipe.vae.enable_tiling()                   # the decoder in tiles: the 61 frames need far less memory at once
        pipe.set_progress_bar_config(disable=True)
        _motion["pipe"] = pipe
    return _motion["pipe"]


def make_motion(start, prompt, seed, step=None, frames=None, steps=None, area=None, times=None, checkpoint=None,
                guidance=None) -> list:
    """#318: the picture moves – frames (PIL) of a video whose first frame is the picture. step(i, steps) after every
    step of the model, and it may raise to stop it (the clip queue gives way to the live dream; the step under way
    is finished first – the GPU cannot be taken from it). times, a dict: seconds per part, for scripts/measure_motion.py.
    #326 checkpoint: a file path – after every step the video's state is kept there (`<path>` and the prompt's
    embeddings beside it); a later call with the same path goes on from the last step kept, so a process that is
    killed loses at most the step under way."""
    frames, steps = frames or MOTION["frames"], steps or MOTION["steps"]
    times = {} if times is None else times
    w, h = motion_size(*start.size, area=area)
    img = start.convert("RGB").resize((w, h), Image.LANCZOS)
    t0 = time.time()
    pe, ne = _motion_prompt(f"{prompt}, {MOTION['words']}", checkpoint)
    t1 = time.time()
    pipe = _motion_pipe()
    t2 = time.time()
    saved = _ckpt_load(checkpoint) if checkpoint and os.path.isfile(checkpoint) else None
    if saved and (saved.get("steps") != steps or saved.get("frames") != frames or saved.get("size") != [w, h]):
        saved = None                                   # kept for another video: start afresh
    first = saved["step"] if saved else 0
    marks = []

    def each(p, i, t, kw):
        marks.append(time.time())
        if checkpoint:
            _ckpt_save(checkpoint, {"step": first + i + 1, "steps": steps, "frames": frames, "size": [w, h],
                                    "latents": _to(kw["latents"], "cpu"),
                                    "scheduler": _sched_state(getattr(p.scheduler, "inner", p.scheduler))})
        if step:
            step(first + i, steps)
        return kw
    more = {"latents": _to(saved["latents"], device)} if saved else {}
    with gpu_lock, torch.no_grad(), _resumed(pipe, saved, steps):
        out = pipe(image=img, prompt_embeds=pe, negative_prompt_embeds=ne, height=h, width=w, num_frames=frames,
                   num_inference_steps=steps, guidance_scale=guidance or MOTION["guidance"],
                   generator=torch.Generator(device="cpu").manual_seed(seed), output_type="pil",
                   callback_on_step_end=each, **more).frames[0]
    t3 = time.time()
    times.update(size=[w, h], frames=frames, steps=steps, encode_s=round(t1 - t0, 1), load_s=round(t2 - t1, 1),
                 step_s=round((marks[-1] - t2) / len(marks), 1) if marks else None,
                 decode_s=round(t3 - marks[-1], 1) if marks else None, total_s=round(t3 - t0, 1), resumed_at=first)
    return list(out)


# ---------- #326: a video that goes on where it stopped ----------
def _ckpt_save(path, data):
    """Written beside and then renamed: a kill in the middle leaves the last complete state."""
    tmp = path + ".part"
    torch.save(data, tmp)
    os.replace(tmp, path)


def _ckpt_load(path):
    try:
        return torch.load(path, map_location="cpu", weights_only=False)     # our own file in the state folder
    except Exception as e:                            # a broken file: the act starts afresh
        print(f"checkpoint {os.path.basename(path)} unreadable: {e!r}", flush=True)
        return None


def _to(v, dev):
    """Tensors (also in lists and tuples) on another device; everything else as it is."""
    if isinstance(v, (list, tuple)):
        return type(v)(_to(x, dev) for x in v)
    if hasattr(v, "detach") and hasattr(v, "to"):
        return v.detach().to(dev)
    return v


def _sched_state(s) -> dict:
    """The scheduler's whole state (a multistep solver remembers the last outputs) – its config is made anew."""
    return {k: _to(v, "cpu") for k, v in vars(s).items() if k != "_internal_dict"}


def _motion_prompt(prompt, checkpoint):
    """The prompt's embeddings – kept beside the checkpoint, so going on needs no text encoder (11 GB) again."""
    path = checkpoint + ".prompt" if checkpoint else None
    if path and os.path.isfile(path):
        kept = _ckpt_load(path)
        if kept and kept.get("prompt") == prompt:
            return _to(kept["pe"], device), _to(kept["ne"], device)
    pe, ne = _motion_embeds(prompt)
    if path:
        _ckpt_save(path, {"prompt": prompt, "pe": _to(pe, "cpu"), "ne": _to(ne, "cpu")})
    return pe, ne


class _Resumed:
    """The scheduler of a video going on at step k: its state as kept, the steps from k on. diffusers' pipeline calls
    set_timesteps and walks `timesteps`; the solver itself keeps counting with all of them."""
    def __init__(self, inner, k):
        self.inner, self.k = inner, k

    def set_timesteps(self, *a, **kw):
        pass                                          # the state was restored already

    @property
    def timesteps(self):
        return self.inner.timesteps[self.k:]

    def __getattr__(self, name):
        return getattr(self.inner, name)


@contextlib.contextmanager
def _resumed(pipe, saved, steps):
    if not saved:
        yield
        return
    inner = pipe.scheduler
    inner.set_timesteps(steps, device=device)
    for k, v in saved["scheduler"].items():
        fresh = getattr(inner, k, None)
        setattr(inner, k, _to(v, fresh.device if hasattr(fresh, "device") else device))
    object.__setattr__(pipe, "scheduler", _Resumed(inner, saved["step"]))   # not as a new part of the pipeline
    try:
        yield
    finally:
        object.__setattr__(pipe, "scheduler", inner)


# ---------- #326: a scene's start picture ----------
# Painted slowly and finely: SDXL 1.0 and its refiner (CreativeML Open RAIL++-M), film look, 35 steps (~75 s on a
# 32 GB Mac). #327: an archetype's reference pictures (several) go in through the IP-Adapter plus (Apache 2.0) as one
# mix of their features – weighted anew for every scene and weaker than a copy (0.4), so the figure is recognisable but
# looks different each time; a memory (a frame the video model dreamed out of a photo) is the start of the picture,
# painted over strongly (img2img), never kept as it is. Loaded for the picture and let go again – never beside the
# video model.
STILL = {"base": "stabilityai/stable-diffusion-xl-base-1.0", "refiner": "stabilityai/stable-diffusion-xl-refiner-1.0",
         "size": (1344, 768), "steps": 35, "high_noise": 0.8, "guidance": 6.0, "ref_scale": 0.2, "memory": 0.75,
         "adapter": ("h94/IP-Adapter", "sdxl_models", "ip-adapter-plus_sdxl_vit-h.safetensors", "models/image_encoder"),
         "words": "35mm film still, cinematic lighting, subtle film grain, shallow depth of field, rich colour",
         "negative": "cartoon, comic, kitsch, plastic skin, oversaturated, lowres, blurry, watermark, text, logo, "
                     "deformed, extra limbs"}


def _still_pipe(cls, repo):
    dt = torch.float16 if device != "cpu" else torch.float32
    with _load_lock:
        p = cls.from_pretrained(repo, torch_dtype=dt, use_safetensors=True,
                                **({"variant": "fp16"} if dt == torch.float16 else {}))
    p.set_progress_bar_config(disable=True)
    return p


CHUNK = 75              # CLIP reads 77 tokens: start, 75 words' tokens, end


def chunks(tokenizer, text: str, size: int = CHUNK) -> list:
    """#327: a prompt longer than CLIP reads, cut into pieces it reads whole (by its tokens, so nothing is lost)."""
    ids = tokenizer(text, add_special_tokens=False).input_ids
    if len(ids) <= size:
        return [text]
    return [tokenizer.decode(ids[i:i + size]) for i in range(0, len(ids), size)]


def long_prompt(p, prompt: str, negative: str) -> dict:
    """The prompt's embeddings for an SDXL pipeline (base or refiner) without cutting it at 77 tokens: each piece
    through both text encoders, the pieces side by side (the pooled one from the first), the negative padded with
    empty pieces to the same length."""
    tok = p.tokenizer or p.tokenizer_2
    parts = chunks(tok, prompt)
    negs = (chunks(tok, negative) + [""] * len(parts))[:max(len(parts), 1)]
    parts += [""] * (len(negs) - len(parts))
    pe, ne, pp, npool = [], [], None, None
    for a, b in zip(parts, negs):
        e, n, pool, npl = p.encode_prompt(prompt=a, device=device, num_images_per_prompt=1,
                                          do_classifier_free_guidance=True, negative_prompt=b)
        pe.append(e)
        ne.append(n)
        if pp is None:
            pp, npool = pool, npl
    return {"prompt_embeds": torch.cat(pe, dim=1), "negative_prompt_embeds": torch.cat(ne, dim=1),
            "pooled_prompt_embeds": pp, "negative_pooled_prompt_embeds": npool}


def ref_mix(p, refs, weights, slot=0, slots=1):
    """#327: the reference pictures' IP-Adapter features as one weighted mean (with the empty picture's for the
    guidance, as diffusers puts them: [negative, positive]). #331: for adapter `slot` of `slots` loaded together."""
    total = float(sum(weights)) or 1.0
    mixed = None
    for img, w in zip(refs, weights):
        e = p.prepare_ip_adapter_image_embeds([img.convert("RGB")] * slots, None, device, 1, True)[slot]
        mixed = e * (w / total) if mixed is None else mixed + e * (w / total)
    return mixed


# #331: a figure's face crops through the IP-Adapter plus-face (Apache 2.0), each limited to its part of the picture by a
# mask, so two people's features never run into each other; a style picture through the IP-Adapter plus in the style
# block only (InstantStyle: the look, not the content); a drawn look over a realistic first picture: its outlines
# (edge_map, the canny ControlNet xinsir/controlnet-canny-sdxl-1.0, Apache 2.0) hold the shapes and the faces while
# SDXL paints anew in the look; at the end every face once more on its own, with only its own person's crops.
FACES = {"adapter": "ip-adapter-plus-face_sdxl_vit-h.safetensors",
         "scale": float(os.environ.get("DREAM_FACE_SCALE") or 0.5),     # measured on the Mac 2026-12-05: 0.5
         "style_scale": float(os.environ.get("DREAM_STYLE_SCALE") or 0.5),
         "canny": "xinsir/controlnet-canny-sdxl-1.0", "control": 0.6, "restyle_steps": 35,
         "face_px": 1024, "face_steps": 40,
         "face_strength": float(os.environ.get("DREAM_FACE_STRENGTH") or 0.55)}   # 0.45 kept too little of the person
MASK_BOXES = {"left": (0.0, 0.58), "right": (0.42, 1.0), "full": (0.0, 1.0)}


def part_mask(part: str, w: int, h: int):
    """A figure's part of the picture: a soft-edged band (the two halves overlap a little in the middle)."""
    from PIL import ImageDraw, ImageFilter
    a, b = MASK_BOXES.get(part, MASK_BOXES["full"])
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rectangle((a * w, 0, b * w, h), fill=255)
    return m.filter(ImageFilter.GaussianBlur(max(4, w // 34)))


def _adapters(p, w, h, refs=(), weights=(), figures=(), style=None):
    """Loads the IP-Adapters a picture needs on p (one call: the reference mix, a face adapter per figure, the style)
    and returns what makes the pipeline's extra arguments once p is on the GPU (their features and, with figures, their
    masks) – or None when the picture needs none."""
    repo, sub, plus, enc = STILL["adapter"]
    files, scales, kinds = [], [], []
    if refs:
        files.append(plus)
        scales.append(STILL["ref_scale"])
        kinds.append("refs")
    for f in figures:
        files.append(FACES["adapter"])
        scales.append(float(f.get("scale") or FACES["scale"]))
        kinds.append("face")
    if style is not None:
        files.append(plus)
        kinds.append("style")
        strength = float(style[1]) if isinstance(style, tuple) else FACES["style_scale"]
        scales.append({"up": {"block_0": [0.0, strength, 0.0]}})
    if not files:
        return None
    with _load_lock:
        p.load_ip_adapter(repo, subfolder=[sub] * len(files), weight_name=files, image_encoder_folder=enc)
    p.set_ip_adapter_scale(scales if len(scales) > 1 else scales[0])

    def mixed(pics, ws, slot):
        return ref_mix(p, pics, ws, slot, len(files))
    return lambda: _adapter_args(w, h, kinds, refs, weights, figures, style, mixed)


def _adapter_args(w, h, kinds, refs, weights, figures, style, mixed):
    embeds, fi = [], 0
    for slot, kind in enumerate(kinds):
        if kind == "refs":
            embeds.append(mixed(refs, list(weights or [1.0] * len(refs)), slot))
        elif kind == "face":
            faces = figures[fi]["faces"]
            embeds.append(mixed(faces, [1.0] * len(faces), slot))
            fi += 1
        else:
            img = style[0] if isinstance(style, tuple) else style
            embeds.append(mixed([img], [1.0], slot))
    more = {"ip_adapter_image_embeds": embeds}
    if figures:
        from diffusers.image_processor import IPAdapterMaskProcessor
        parts, fi = [], 0
        for kind in kinds:
            parts.append(part_mask(figures[fi]["part"] if kind == "face" else "full", w, h))
            fi += kind == "face"
        masks = IPAdapterMaskProcessor().preprocess(parts, height=h, width=w)
        more["cross_attention_kwargs"] = {"ip_adapter_masks": [m.unsqueeze(0) for m in masks]}
    return more


def _lora(p, figures) -> bool:
    """#331 stage 2: an archetype's own small model (a LoRA it was trained into once, in its private folder) – only
    with one figure in the picture, so it never bends another person's face."""
    paths_ = [f.get("lora") for f in figures or () if f.get("lora")]
    if len(figures or ()) != 1 or not paths_:
        return False
    with _load_lock:
        p.load_lora_weights(paths_[0], adapter_name="figure")
    return True


def _style_weights(path: str):
    """A style LoRA as diffusers can read it: the file, or its weights renamed when it uses mixed names
    (styleloras.kohya_names)."""
    try:
        from safetensors import safe_open
        with safe_open(path, framework="pt") as f:
            names = list(f.keys())
    except Exception:                                  # noqa: BLE001 – not readable here: diffusers says why
        return path
    if not any(styleloras.MIXED.search(k) for k in names):
        return path
    from safetensors.torch import load_file
    return styleloras.kohya_names(load_file(path))


def _loras(p, figures, lora) -> list:
    """#338: the archetype's own LoRA (#331, at full weight) and the dream's style LoRA side by side, each a named
    adapter on p with its own weight – returns the adapters loaded. lora: {"path", "strength", "trigger"} or None."""
    names, weights = [], []
    if _lora(p, figures):
        names.append("figure")
        weights.append(1.0)
    if lora and lora.get("path"):
        try:
            with _load_lock:
                p.load_lora_weights(_style_weights(lora["path"]), adapter_name="style")
            names.append("style")
            weights.append(float(lora.get("strength") or 0.8))
        except Exception as e:                         # noqa: BLE001 – a style is never worth a lost picture
            print(f"style LoRA {lora.get('key') or lora['path']}: cannot be loaded ({type(e).__name__}: {e}"[:300]
                  + ") – painted without", flush=True)
            with contextlib.suppress(Exception):
                p.delete_adapters("style")
            lora["failed"] = True
    if "style" in names:
        p.set_adapters(names, adapter_weights=weights)
    return names


def _unload_loras(p, names) -> None:
    """#338: the LoRAs go with the picture (the pipeline is loaded anew for every picture anyway – this makes sure
    nothing of a style stays should one ever be kept)."""
    if names:
        with contextlib.suppress(Exception):
            p.unload_lora_weights()


def make_still(prompt, seed, refs=None, weights=None, init=None, step=None, size=None, look=None, figures=None,
               style=None, lora=None):
    """#326: a scene's start picture (PIL). #327 refs: an archetype's reference pictures (PIL) mixed with weights;
    init: a memory to paint from (PIL, painted over with STILL["memory"]). #331 look: (words, negative) of the
    interpreter's look instead of the film look; figures: [{"faces": [PIL], "part": "left|right|full", "lora": path}] –
    each figure's face crops limited to its part; style: a style picture (PIL, or (PIL, scale)). #338 lora: the dream's
    style LoRA ({"path", "strength", "trigger"}) on the base model, its trigger words after the prompt (the refiner is
    another model: it paints without). step(i, n) after every step; it may raise to stop (the picture is then lost –
    one step of a scene)."""
    from diffusers import StableDiffusionXLImg2ImgPipeline, StableDiffusionXLPipeline
    S = STILL
    w, h = size or S["size"]
    words, negative = look or (S["words"], S["negative"])
    n, full = S["steps"], f"{prompt}, {words}"
    refs = list(refs or [])
    weights = list(weights or [1.0] * len(refs))
    figures = list(figures or [])

    def each(offset):
        def cb(p, i, t, kw):
            if step:
                step(min(n - 1, offset + i), n)
            return kw
        return cb
    base = _still_pipe(StableDiffusionXLImg2ImgPipeline if init is not None else StableDiffusionXLPipeline, S["base"])
    done = [0]
    loaded = []

    def counted(p, i, t, kw):
        done[0] = i + 1
        return each(0)(p, i, t, kw)
    try:
        late = _adapters(base, w, h, refs, weights, figures, style)
        loaded = _loras(base, figures, lora)
        with gpu_lock:
            base.to(device)
        with gpu_lock, torch.no_grad():
            more = late() if late else {}
            if init is not None:
                more.update(image=ImageOps.fit(init.convert("RGB"), (w, h), Image.LANCZOS), strength=S["memory"])
            else:
                more.update(width=w, height=h)
            latents = base(**long_prompt(base, styleloras.prompt_with(full, lora), negative), num_inference_steps=n,
                           denoising_end=S["high_noise"], guidance_scale=S["guidance"],
                           generator=torch.Generator(device="cpu").manual_seed(seed), output_type="latent",
                           callback_on_step_end=counted, **more).images
    finally:
        _unload_loras(base, loaded)
        del base
        _free_memory()
    refiner = _still_pipe(StableDiffusionXLImg2ImgPipeline, S["refiner"])
    try:
        with gpu_lock:
            refiner.to(device)
        with gpu_lock, torch.no_grad():
            img = refiner(**long_prompt(refiner, full, negative), image=latents, num_inference_steps=n,
                          denoising_start=S["high_noise"], guidance_scale=S["guidance"],
                          generator=torch.Generator(device="cpu").manual_seed(seed), callback_on_step_end=each(done[0]),
                          ).images[0]
    finally:
        del refiner, latents
        _free_memory()
    return img.convert("RGB")


# ---------- #339: Z-Image-Turbo, the second model for a subconscious picture ----------
class ZImageUnavailable(RuntimeError):
    """Z-Image cannot paint here (no pipeline in this diffusers, too little free memory, switched off): SDXL paints."""


def zimage_free_gb() -> float | None:
    """What is free for Z-Image: the graphics card's memory on CUDA, the Mac's free memory otherwise (None: unknown)."""
    try:
        if device == "cuda":
            return torch.cuda.mem_get_info()[0] / 1e9
        import psutil
        return psutil.virtual_memory().available / 1e9
    except Exception:
        return None


def zimage_check() -> None:
    """Raises ZImageUnavailable when Z-Image cannot paint now – before anything is loaded or downloaded."""
    if (os.environ.get("DREAM_ZIMAGE") or "").lower() in ("0", "off", "no"):
        raise ZImageUnavailable("switched off (DREAM_ZIMAGE)")
    try:
        from diffusers import ZImagePipeline  # noqa: F401
    except ImportError as e:
        raise ZImageUnavailable(f"this diffusers has no ZImagePipeline: {e}") from None
    free, need = zimage_free_gb(), models.ZIMAGE["need_gb"]
    if free is not None and free < need:
        raise ZImageUnavailable(f"too little free memory ({free:.1f} GB, it needs {need:g} GB)")


def make_zimage(prompt, seed, step=None, size=None, look=None):
    """#339: a picture by Z-Image-Turbo (PIL) – the same prompt and look words as make_still (no negative: the turbo
    model paints without guidance). Its text encoder is loaded first, reads the prompt and goes; then the transformer
    paints and goes too – never both at once, and nothing is kept: the video model comes after it."""
    zimage_check()
    from diffusers import ZImagePipeline
    Z = models.ZIMAGE
    w, h = size or STILL["size"]
    w, h = w // 16 * 16, h // 16 * 16                  # the transformer reads 16 px patches
    words = (look or (STILL["words"], ""))[0]
    n, dt = Z["steps"], (torch.bfloat16 if device in ("mps", "cuda") else torch.float32)
    with _load_lock:
        enc = ZImagePipeline.from_pretrained(Z["repo"], transformer=None, vae=None, torch_dtype=dt)
    try:
        with gpu_lock, torch.no_grad():
            enc.text_encoder.to(device)
            embeds, _ = enc.encode_prompt(prompt=f"{prompt}, {words}", device=device, do_classifier_free_guidance=False)
    finally:
        del enc
        _free_memory()
    with _load_lock:
        p = ZImagePipeline.from_pretrained(Z["repo"], text_encoder=None, tokenizer=None, torch_dtype=dt)
    p.set_progress_bar_config(disable=True)

    def cb(pp, i, t, kw):
        if step:
            step(min(i, n - 1), n)
        return kw
    try:
        with gpu_lock:
            p.to(device)
        with gpu_lock, torch.no_grad():
            img = p(prompt_embeds=embeds, width=w, height=h, num_inference_steps=n, guidance_scale=Z["guidance"],
                    generator=torch.Generator(device="cpu").manual_seed(seed), callback_on_step_end=cb).images[0]
    finally:
        del p, embeds
        _free_memory()
    return img.convert("RGB")


# ---------- the music video's painters (musicvideo.py): many pictures, each model loaded once ----------
def make_klein(jobs, emit=None, size=None) -> list:
    """Pictures by FLUX.2 [klein] 4B (models.KLEIN) for a list of (prompt, seed). Its text encoder reads every prompt
    first and goes; then the transformer paints them one after the other – never both at once, each loaded once for
    all pictures. emit(i, picture) as each is done (nothing is kept then: returns []); without it the pictures come
    back as a list."""
    from diffusers import Flux2KleinPipeline
    K = models.KLEIN
    w, h = size or K["size"]
    w, h = w // 16 * 16, h // 16 * 16                  # the transformer reads 16 px patches
    dt = torch.bfloat16 if device in ("mps", "cuda") else torch.float32
    with _load_lock:
        enc = Flux2KleinPipeline.from_pretrained(K["repo"], transformer=None, vae=None, torch_dtype=dt)
    embeds = []
    try:
        with gpu_lock, torch.no_grad():
            enc.text_encoder.to(device)
            for prompt, _ in jobs:
                embeds.append(enc.encode_prompt(prompt=prompt, device=device)[0].to("cpu"))
    finally:
        del enc
        _free_memory()
    with _load_lock:
        p = Flux2KleinPipeline.from_pretrained(K["repo"], text_encoder=None, tokenizer=None, torch_dtype=dt)
    p.set_progress_bar_config(disable=True)
    out = []
    try:
        with gpu_lock:
            p.to(device)
        for i, (_, seed) in enumerate(jobs):
            with gpu_lock, torch.no_grad():
                img = p(prompt_embeds=embeds[i].to(device), width=w, height=h, num_inference_steps=K["steps"],
                        guidance_scale=K["guidance"], generator=torch.Generator(device="cpu").manual_seed(seed)).images[0]
            img = img.convert("RGB")
            if emit:
                emit(i, img)
            else:
                out.append(img)
    finally:
        del p, embeds
        _free_memory()
    return out


# The music video's trial (slow stage, scripts/slow_stage.cjs): a worker started with DREAM_KLEIN=noise|ref paints every
# picture of the stage with FLUX.2 [klein] instead of the model the stage names – to see how the dream would look with
# it. "noise": the picture before is noised to the transformation's share and painted on from there (as the Turbo
# models do; the share is where the flow's time begins, after the scheduler's shift). "ref": the picture before is the
# model's reference picture and the prompt paints anew (the transformation is not read). Slow: never for a live show.
# Such a worker loads klein before it says it is ready and paints the stills of /make with it too (klein_still).
KLEIN_LIVE = os.environ.get("DREAM_KLEIN", "")
try:                                                   # DREAM_KLEIN_GAIN: the transformation's share times this (a flow
    KLEIN_GAIN = float(os.environ.get("DREAM_KLEIN_GAIN") or 1)   # model changes less at the same share than a Turbo model)
except ValueError:
    KLEIN_GAIN = 1.0
_klein: dict = {}


def _klein_pipe():
    if "p" not in _klein:
        from diffusers import Flux2KleinPipeline
        dt = torch.bfloat16 if device in ("mps", "cuda") else torch.float32
        with _load_lock:
            p = Flux2KleinPipeline.from_pretrained(models.KLEIN["repo"], torch_dtype=dt)
        p.set_progress_bar_config(disable=True)
        with gpu_lock:
            p.to(device)
        _klein.update(p=p, words={})
    return _klein["p"]


def _klein_words(p, prompt):
    words = _klein["words"]
    if prompt not in words:
        if len(words) > 64:
            words.clear()
        words[prompt] = p.encode_prompt(prompt=prompt, device=device)[0]
    return words[prompt]


def klein_dream(img, prompt, strength, steps, seed, seed2=None, st=0.0, prompt2=None, pt=0.0, way=None):
    """One picture of the dream by FLUX.2 [klein]: from the picture before (img), in its size."""
    from diffusers.pipelines.flux2.pipeline_flux2_klein import compute_empirical_mu
    way = way or KLEIN_LIVE
    p = _klein_pipe()
    w, h = max(16, img.width // 16 * 16), max(16, img.height // 16 * 16)
    src = img.convert("RGB").resize((w, h)) if (w, h) != img.size else img.convert("RGB")
    steps = max(1, min(int(steps), 8))
    with gpu_lock, torch.no_grad():
        words = _klein_words(p, prompt)
        if prompt2 and pt > 0:
            words = torch.lerp(words, _klein_words(p, prompt2), float(pt))
        gen = torch.Generator(device="cpu").manual_seed(seed)
        args = dict(prompt_embeds=words, width=w, height=h, guidance_scale=models.KLEIN["guidance"], generator=gen)
        if way == "ref":
            out = p(image=src, num_inference_steps=max(steps, models.KLEIN["steps"]), **args).images[0]
        else:
            x0 = p._encode_vae_image(p.image_processor.preprocess(src, height=h, width=w).to(device, p.vae.dtype), gen)
            noise = torch.randn(x0.shape, generator=gen, dtype=torch.float32)
            if seed2 is not None and st > 0:
                noise = _slerp(noise, torch.randn(x0.shape, generator=torch.Generator(device="cpu").manual_seed(seed2),
                                                  dtype=torch.float32), st)
            noise = noise.to(x0.device, x0.dtype)
            # the scheduler shifts the times: choose them so the first, shifted, is the transformation's share
            share = min(max(float(strength) * KLEIN_GAIN, 0.02), 1.0)
            mu = compute_empirical_mu(image_seq_len=x0.shape[2] * x0.shape[3], num_steps=steps)
            first = 1.0 if share >= 1 else 1 / (1 + math.exp(mu) * (1 / share - 1))
            sigmas = [first * (steps - i) / steps for i in range(steps)]
            p.scheduler.set_timesteps(sigmas=sigmas, mu=mu, device=device)
            at = float(p.scheduler.sigmas[0])            # where the flow really begins
            out = p(latents=(1 - at) * x0 + at * noise, num_inference_steps=steps, sigmas=sigmas, **args).images[0]
    out = out.convert("RGB")
    return out if out.size == img.size else out.resize(img.size)


def klein_still(prompt, w, h, seed, refine=True):
    """One picture from text by FLUX.2 [klein], for a klein worker's /make: at 1.5× the size where make_picture
    refines (no second pass – klein paints the detail at once), never above about 2.4 megapixels."""
    p = _klein_pipe()
    f = min(1.5, math.sqrt(2.4e6 / (w * h))) if refine else 1.0
    w, h = max(16, int(w * f) // 16 * 16), max(16, int(h * f) // 16 * 16)
    with gpu_lock, torch.no_grad():
        out = p(prompt_embeds=_klein_words(p, prompt), width=w, height=h, num_inference_steps=models.KLEIN["steps"],
                guidance_scale=models.KLEIN["guidance"], generator=torch.Generator(device="cpu").manual_seed(seed)).images[0]
    return out.convert("RGB")


def make_stills(jobs, emit=None, size=None, look=None) -> list:
    """make_still for a list of (prompt, seed), without references: the base model paints the first part of every
    picture and goes, then the refiner finishes them – each loaded once for all pictures. look: (words, negative).
    emit(i, picture) as in make_klein."""
    from diffusers import StableDiffusionXLImg2ImgPipeline, StableDiffusionXLPipeline
    S = STILL
    w, h = size or S["size"]
    words, negative = look or (S["words"], S["negative"])
    n = S["steps"]

    def full(prompt):
        return f"{prompt}, {words}" if words else prompt
    base = _still_pipe(StableDiffusionXLPipeline, S["base"])
    latents = []
    try:
        with gpu_lock:
            base.to(device)
        for prompt, seed in jobs:
            with gpu_lock, torch.no_grad():
                lat = base(**long_prompt(base, full(prompt), negative), width=w, height=h, num_inference_steps=n,
                           denoising_end=S["high_noise"], guidance_scale=S["guidance"],
                           generator=torch.Generator(device="cpu").manual_seed(seed), output_type="latent").images
            latents.append(lat.to("cpu"))
    finally:
        del base
        _free_memory()
    refiner = _still_pipe(StableDiffusionXLImg2ImgPipeline, S["refiner"])
    out = []
    try:
        with gpu_lock:
            refiner.to(device)
        for i, (prompt, seed) in enumerate(jobs):
            with gpu_lock, torch.no_grad():
                img = refiner(**long_prompt(refiner, full(prompt), negative), image=latents[i].to(device),
                              num_inference_steps=n, denoising_start=S["high_noise"], guidance_scale=S["guidance"],
                              generator=torch.Generator(device="cpu").manual_seed(seed)).images[0]
            img = img.convert("RGB")
            if emit:
                emit(i, img)
            else:
                out.append(img)
    finally:
        del refiner, latents
        _free_memory()
    return out


def make_restyle(img, prompt, seed, look, figures=None, style=None, step=None, control=None, over=None, lora=None):
    """#331: a picture painted anew in another look – its outlines (edge_map → the canny ControlNet) hold the shapes and
    the faces, each figure's own face crops in its part keep the likeness. A drawn face of an archetype: realistic
    first (make_still with the film look), then this. Also the look's change at an act boundary.
    over (0…1): the picture itself is painted over (img2img at that strength, its outlines held as well) – the
    subconscious paints a photo closely so (#335 addendum: the start picture stays near the remembered photo).
    #338 lora: the dream's style LoRA, as in make_still."""
    from diffusers import ControlNetModel, StableDiffusionXLControlNetImg2ImgPipeline, StableDiffusionXLControlNetPipeline
    words, negative = look
    n = FACES["restyle_steps"]
    figures = list(figures or [])
    img = img.convert("RGB")
    w, h = img.size
    with _load_lock:
        cn = ControlNetModel.from_pretrained(FACES["canny"], torch_dtype=torch.float16 if device != "cpu" else torch.float32)
    dt = torch.float16 if device != "cpu" else torch.float32
    with _load_lock:
        cls = StableDiffusionXLControlNetImg2ImgPipeline if over else StableDiffusionXLControlNetPipeline
        p = cls.from_pretrained(STILL["base"], controlnet=cn, torch_dtype=dt,
                                                                use_safetensors=True,
                                                                **({"variant": "fp16"} if dt == torch.float16 else {}))
    p.set_progress_bar_config(disable=True)

    total = max(1, int(n * float(over))) if over else n     # img2img makes only its share of the steps

    def cb(pp, i, t, kw):
        if step:
            step(min(n - 1, (i + 1) * n // total - 1), n)
        return kw
    loaded = []
    try:
        late = _adapters(p, w, h, (), (), figures, style)
        loaded = _loras(p, (), lora)
        with gpu_lock:
            p.to(device)
        with gpu_lock, torch.no_grad():
            more = late() if late else {}
            edges = edge_map(img)
            pics = {"image": img, "control_image": edges, "strength": float(over)} if over else {"image": edges}
            out = p(**long_prompt(p, styleloras.prompt_with(f"{prompt}, {words}", lora), negative), **pics,
                    width=w, height=h,
                    controlnet_conditioning_scale=float(control if control is not None else FACES["control"]),
                    num_inference_steps=n, guidance_scale=STILL["guidance"],
                    generator=torch.Generator(device="cpu").manual_seed(seed), callback_on_step_end=cb, **more).images[0]
    finally:
        _unload_loras(p, loaded)
        del p, cn
        _free_memory()
    return out.convert("RGB")


def make_face(img, box, faces, prompt, look, seed, step=None, strength=None, lora=None):
    """#331: one face of a picture painted once more with only this person's face crops: the box (fractions) cut out,
    enlarged, painted over in the picture's own look (img2img), shrunk and laid back with a soft oval. One person per
    call – never two people's crops in one pass. #338 lora: the dream's style LoRA, given weaker by the caller
    (styleloras.FACE_SHARE) – the face keeps the picture's style and stays the person's."""
    from diffusers import StableDiffusionXLImg2ImgPipeline
    from PIL import ImageDraw, ImageFilter
    words, negative = look
    img = img.convert("RGB")
    W, H = img.size
    x0, y0, x1, y1 = round(box[0] * W), round(box[1] * H), round(box[2] * W), round(box[3] * H)
    crop = img.crop((x0, y0, x1, y1))
    side = FACES["face_px"]
    big = crop.resize((side, round(side * crop.height / max(1, crop.width)) // 8 * 8), Image.LANCZOS)
    n = FACES["face_steps"]
    p = _still_pipe(StableDiffusionXLImg2ImgPipeline, STILL["base"])

    def cb(pp, i, t, kw):
        if step:
            step(i, n)
        return kw
    loaded = []
    try:
        late = _adapters(p, *big.size, (), (), [{"faces": faces, "part": "full"}])
        loaded = _loras(p, (), lora)
        with gpu_lock:
            p.to(device)
        with gpu_lock, torch.no_grad():
            more = late() if late else {}
            more.pop("cross_attention_kwargs", None)       # one face: no mask
            new = p(**long_prompt(p, styleloras.prompt_with(f"{prompt}, {words}", lora), negative), image=big,
                    strength=float(strength or FACES["face_strength"]), num_inference_steps=n,
                    guidance_scale=STILL["guidance"], generator=torch.Generator(device="cpu").manual_seed(seed),
                    callback_on_step_end=cb, **more).images[0]
    finally:
        _unload_loras(p, loaded)
        del p
        _free_memory()
    small = new.resize(crop.size, Image.LANCZOS)
    w, h = crop.size
    m = Image.new("L", crop.size, 0)
    ImageDraw.Draw(m).ellipse((w * 0.12, h * 0.08, w * 0.88, h * 0.95), fill=255)
    out = img.copy()
    out.paste(small, (x0, y0), m.filter(ImageFilter.GaussianBlur(max(2, w * 0.06))))
    return out


def release_all():
    """#318: before the video model – every picture model goes, the dream's own too (the dream rests while a job runs;
    its next picture loads its model again, a few seconds). On a 32 GB Mac the video model needs nearly all memory."""
    for key in list(_pipes):
        if model_state["active"] == key:
            model_state["active"] = None
        release(key)


def release_motion():
    """#333: the video model goes – a scene's memory (a video) is followed by its start picture (SDXL) in the same process;
    kept, the two together pushed a 32 GB Mac into swap (2026-12-05: 48 s a step instead of 2)."""
    if _motion:
        with gpu_lock:
            _motion.clear()
        _free_memory()


def release_unused():
    """#316: after background work (or when the live dream comes back): every model the live dream does not paint with
    goes, and the video model too – the memory is the dream's again."""
    for key in [k for k in list(_pipes) if k != model_state["active"] and k != model_state["loading"]]:
        release(key)
    if _motion:
        with gpu_lock:
            _motion.clear()
        _free_memory()



def _jpeg(img, q=92) -> bytes:
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=q)
    return buf.getvalue()


preload([m for m in os.environ.get("DREAM_PRELOAD", "").split(",") if m in models.MODELS])


def gpu_memory_gb() -> float | None:
    """What the Apple GPU holds for Dream right now (for the load display); None where that cannot be asked."""
    try:
        if device == "mps":
            return round(torch.mps.driver_allocated_memory() / 1e9, 1)
    except Exception:
        pass
    return None


def free_after_error():
    """After "out of memory": give back what the GPU still holds, so the next (smaller) picture has room. Under the
    GPU lock like every other emptying (#129): emptying the MPS graph cache while another picture is painted crashed
    the whole app (SIGABRT in MPSGraph, 2026-12-03 – a second picture was being painted for another page). Blocking:
    callers in the event loop run it in an executor."""
    gc.collect()
    with gpu_lock, contextlib.suppress(Exception):
        torch.mps.empty_cache() if device == "mps" else torch.cuda.empty_cache()
