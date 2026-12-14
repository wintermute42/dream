"""#319 The subconscious on RunPod: scenes of the subconscious's queue marked `--where runpod` are made on a clip pod of
their own, steered only from the command line (`dream-subconscious cloud …`, also by Claude) – never from Dream's pages.

  dream-subconscious cloud plan [--model ti2v-5b|a14b] [--cap USD] [--json]
        how many scenes, the estimated hours and dollars, and the cap – what Claude names before asking for the OK
  dream-subconscious cloud run --model … --cap USD --ok
        starts the pod (only with --ok: the owner's word) and works in the background until the batch is done
  dream-subconscious cloud status [--json] | stop
  dream-subconscious cloud auto [--min N --cap USD --month USD --ok | off]      (#333: the batch order)
  dream-subconscious cloud volume [create --dc EU-RO-1 --size GB --ok | delete --ok]   (#333: the models' volume)

The run, step by step (`Run.go`): a pod named "dream-clips" (never the live dream's "dream-gpu") in a European data
centre, without a volume – the models are downloaded on every start, nothing costs once it is gone; Dream's code and
the scenes go there, and of the owner's own files only the reference pictures and memories those scenes need; the pod
runs `subconscious.py batch` (the same scene generator as the Mac) and the Mac fetches every finished clip into its library
and marks the scene done. The pod is deleted when the batch is done, at the cap, on `stop`, and on any error – and it
removes itself at the cap's time should the Mac be gone (runpodctl and the pod's own key come with RunPod's images).
The provider (`Pod`, cloud_runpod.py) and the way to the pod (`Remote`, ssh/rsync) are handed in, so the tests use a
fake pod: no GPU, no money.

#333 "RunPod batch": the first real runs (2026-12-04) spent their caps downloading the models at about 1 MB/s. So: the
models (and Python) can live on a network volume of RunPod's in one European data centre – filled once, every later pod
starts without a download; before a pod downloads anything it measures its line for a few seconds and is deleted at
once when that is too slow (one other pod is tried); the cheapest card per scene goes first and a batch waits when none
is free; and a batch order (`cloud auto`, the owner's standing word with a cap per batch and per month) lets the
subconscious's service on the Mac start a batch by itself once enough scenes wait."""
from __future__ import annotations

import argparse
import contextlib
import json
import math
import os
import re
import shlex
import shutil
import subprocess
import sys
import time

import diary
import i18n
import styleloras
import subconscious

POD_NAME = "dream-clips"
# The models (render.MOTION_MODELS): the GPU each needs, its disk (code, Python, SDXL + refiner + IP-Adapter and the
# video model, downloaded on every start), the minutes before the first scene starts (pod, setup, download) and how
# much faster a scene is than on the measured Mac. #319: the speeds are estimates until the comparison run (only with
# the owner's OK) – every finished scene teaches the real one (`learn`).
# "gpus": tried in this order until one is free in Europe (owner 2026-12-04: one type alone was often taken)
MODELS = {"ti2v-5b": {"gpu": "RTX-4090", "gpus": ["RTX-4090", "RTX-5090", "L40S", "RTX-A6000", "A40"], "disk": 100, "setup_min": 40, "speed": 10.0,
                      "volume_gb": 80},
          "a14b": {"gpu": "H100", "gpus": ["H100"], "disk": 220, "setup_min": 60, "speed": 6.0, "volume_gb": 200}}
# dollars an hour, RunPod Secure Cloud on demand (pricing page as of 2026-12-03); the pod's own price wins once it runs
PRICE = {"RTX-4090": 0.89, "H100": 2.89}
# the fallbacks' prices, rough (the pod's own price wins once it runs, and the cap holds whatever it costs)
PRICE.update({"RTX-5090": 0.99, "L40S": 0.99, "RTX-A6000": 0.59, "A40": 0.49})
# #333: how fast each card makes a scene compared with the RTX 4090 (rough estimates from public benchmarks of diffusion
# models – no real run yet; the cap holds whatever a card really needs). The cards are tried cheapest per scene first.
GPU_SPEED = {"RTX-4090": 1.0, "RTX-5090": 1.25, "L40S": 0.95, "RTX-A6000": 0.6, "A40": 0.55, "H100": 1.0}
VOLUME_NAME = "dream-models"
VOLUME_PRICE = 0.07     # dollars per GB and month (RunPod network volume, standard, as of 2026-12)
VOLUME_SETUP_MIN = 8    # minutes before the first scene when the volume holds the models and Python already
DISK_WITH_VOLUME = 30   # the pod's own disk when the models live on the volume
DATA_CENTRE = "EU-RO-1"
# the speed check (#333): seconds it downloads, the least MB/s that is worth paying for, how many pods are tried
CHECK_S = 15
MIN_MB_S = 25.0
CHECK_PODS = 2
CHECK_URL = "https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0/resolve/main/sd_xl_base_1.0.safetensors"
# when a batch order waits after a run that could not work (no card free / a slow line / an error), in minutes
RETRY_MIN = {"nogpu": 20, "slow": 180, "error": 180}
# "--community": RunPod's Community Cloud (machines of private providers, more often free); the estimate keeps the
# Secure Cloud price, the pod's own price wins once it runs


def gpu_of_name(gpu: str, community: bool = False) -> str:
    return gpu + ("-community" if community else "")


def gpu_of(model: str, community: bool = False) -> str:
    return gpu_of_name(ranked(model)[0], community)


def ranked(model: str) -> list:
    """The model's cards, cheapest per scene first (price an hour / how fast it is)."""
    gs = MODELS[model]["gpus"]
    return sorted(gs, key=lambda g: (PRICE[g] / GPU_SPEED[g], gs.index(g)))
MARGIN_S = 180          # the pod is gone this long before the cap would be reached
POLL_S = 30
START_MIN = 20          # a pod that is not reachable by then is deleted
WORK = "/opt/dream-work"


def folder() -> str:
    return os.path.join(subconscious.state_dir(), "cloud")


def _file(name: str) -> str:
    return os.path.join(folder(), name)


def scenes() -> list:
    """The scenes ready for the pod: for RunPod, and their start picture made on this Mac (#333)."""
    return [s for s in subconscious.queue() if s["state"] == "waiting" and s.get("where") == "runpod" and s.get("still")
            and subconscious.needs_pod(s)]                       # #335: camera moves and journeys stay on the Mac


def pending() -> list:
    """Scenes for RunPod whose start picture this Mac still paints (the service does it while nobody needs the Mac)."""
    return [s for s in subconscious.queue() if s["state"] == "waiting" and subconscious.still_first(s)]


# ---------- what it costs ----------
def speed(model: str) -> float:
    v = subconscious._read(_file("speed.json"), {}).get(model)
    return float(v) if isinstance(v, (int, float)) and v > 0 else MODELS[model]["speed"]


def learn(model: str, seconds: float, scene: dict, gpu: str = "") -> None:
    """A finished scene: how much faster than the Mac's estimate it really was (smoothed; as on an RTX 4090)."""
    if seconds > 0:
        seen = pod_estimate_s(scene) / seconds / GPU_SPEED.get(gpu, 1.0)
        all_ = subconscious._read(_file("speed.json"), {})
        all_[model] = round(speed(model) * 0.6 + seen * 0.4, 2)
        os.makedirs(folder(), mode=0o700, exist_ok=True)
        subconscious._write(_file("speed.json"), all_)


def pod_estimate_s(scene: dict) -> float:
    """The Mac's estimate of what the pod makes: everything after the start picture (#333)."""
    s = {**scene, "still": True}
    return sum(n * t for p, n, t in subconscious.parts_of(s) if not subconscious.still_part(s, p))


def scene_s(scene: dict, model: str, gpu: str = "") -> float:
    return pod_estimate_s(scene) / speed(model) / GPU_SPEED.get(gpu or MODELS[model]["gpu"], 1.0)


# ---------- the volume (#333) ----------
def volume() -> dict:
    """The models' volume as this Mac knows it: {"id", "dataCenter", "size", "ready": [models]} or {}."""
    return subconscious._read(_file("volume.json"), {})


def _set_volume(v: dict) -> None:
    os.makedirs(folder(), mode=0o700, exist_ok=True)
    subconscious._write(_file("volume.json"), v)


def volume_ready(model: str) -> bool:
    return model in (volume().get("ready") or [])


def setup_min(model: str, use_volume: bool) -> int:
    return VOLUME_SETUP_MIN if use_volume and volume_ready(model) else MODELS[model]["setup_min"]


def offer(model: str = "ti2v-5b", cap: float | None = None, community: bool = False) -> dict:
    """What Claude names before the owner's OK: count, hours, dollars, the cap (default: the estimate + 30 %), and what
    the same scenes take on the Mac (#333)."""
    if model not in MODELS:
        raise ValueError("model")
    todo, gpu = scenes(), ranked(model)[0]
    vol = volume() if not community else {}
    price = PRICE[gpu]
    work = sum(scene_s(s, model, gpu) for s in todo)
    secs = setup_min(model, bool(vol)) * 60 + work
    cost = secs / 3600 * price
    per = (work / len(todo) / 3600 * price) if todo else \
        pod_estimate_s({"action": "x"}) / speed(model) / GPU_SPEED[gpu] / 3600 * price
    mac = sum(pod_estimate_s(s) * subconscious.speed() for s in todo)
    return {"model": model, "gpu": gpu_of_name(gpu, community), "price_h": price, "scenes": len(todo),
            "ids": [s["id"] for s in todo], "hours": round(secs / 3600, 2), "cost": round(cost, 2),
            "per_scene": round(per, 2), "cap": float(cap) if cap else (math.ceil(cost * 1.3) if todo else 0.0),
            "mac_hours": round(mac / 3600, 1), "volume": bool(vol), "volume_ready": bool(vol) and volume_ready(model),
            "volume_month": round((vol.get("size") or 0) * VOLUME_PRICE, 2), "pending": len(pending())}


# ---------- the provider and the way to the pod (the tests hand in their own) ----------
class NoGPU(RuntimeError):
    """This GPU is not free in Europe right now (cloud_runpod's exit code NO_GPU)."""


class Pod:
    """RunPod through cloud_runpod.py (the key from the keychain, never printed)."""

    def __init__(self, name: str = POD_NAME):
        import cloud_runpod
        self.rp = cloud_runpod
        self.name = name                            # #342: the training pod has a name of its own

    def _do(self, fn, *a, **kw):
        try:
            return fn(*a, **kw)
        except SystemExit as e:                     # cloud_runpod says what went wrong on stderr and exits
            if e.code == self.rp.NO_GPU:
                raise NoGPU("no fitting GPU free in Europe") from None
            raise RuntimeError(f"RunPod: {e.code}") from None

    def find(self) -> dict | None:
        for p in self._do(self.rp.pods, self.name):
            if p.get("status") == "RUNNING":
                p = self._do(self.rp.call, "GET", f"/pods/{p['id']}")
            host, port = self.rp.ssh_of(p)
            return {"id": p["id"], "status": p.get("status", "?"), "host": host, "port": port,
                    "price_h": float(p.get("cost") or p.get("costPerHr") or 0)}
        return None

    def create(self, gpu: str, disk: int, volume: dict | None = None) -> str:
        return self._do(self.rp.create, gpu, self.name, disk, None, volume)

    def delete(self, pid: str) -> None:
        self._do(self.rp.cmd_delete, pid)

    def volumes(self) -> list:
        return self._do(self.rp.volumes, VOLUME_NAME)

    def create_volume(self, dc: str, size: int) -> dict:
        return self._do(self.rp.create_volume, VOLUME_NAME, dc, size)

    def delete_volume(self, vid: str) -> None:
        self._do(self.rp.delete_volume, vid)


def hf_token() -> str:
    """The Mac's Hugging Face sign-in (HF_TOKEN or `hf auth login`), if any: anonymous downloads are throttled – the first
    real run spent its whole cap fetching the model (2026-12-04). Never printed or logged."""
    try:
        from huggingface_hub import get_token
        return get_token() or ""
    except Exception:                       # noqa: BLE001 - no sign-in, no package: download anonymously
        return ""


def _token_lines(token: str) -> str:
    """Shell lines that put the token into the pod's Hugging Face cache (0600; it goes with the pod)."""
    if not token or not re.fullmatch(r"[\w-]+", token):
        return ""
    return (f"(umask 077; mkdir -p /root/.cache/huggingface && printf %s {shlex.quote(token)} "
            f"> /root/.cache/huggingface/token)\n")


# #333: on a pod with the volume, Python, uv's cache and the models live there (never the token, never a scene: the
# Hugging Face sign-in stays in /root/.cache, the scenes in WORK on the pod's own disk – both go with the pod)
VOLUME_ENV = "export UV_PROJECT_ENVIRONMENT=/workspace/venv UV_CACHE_DIR=/workspace/uv-cache " \
             "UV_PYTHON_INSTALL_DIR=/workspace/uv-python"


class Remote:
    """The pod over SSH and rsync (as root, a known_hosts file of its own per pod)."""

    def __init__(self, pid: str, host: str, port: int, key: str | None = None):
        self.host = f"root@{host}"
        if key is None:
            import cloud_runpod
            key = cloud_runpod.key_file()
        # The key whose public half the pod got, offered explicitly: an IdentityFile in ~/.ssh/config would offer
        # another one and the pod would refuse (Mac run 2026-12-04).
        ident = ["-i", key, "-o", "IdentitiesOnly=yes"] if key else []
        self.opts = [*ident, "-4", "-p", str(port), "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=accept-new",
                     "-o", f"UserKnownHostsFile={_file('known_hosts_' + pid)}", "-o", "ConnectTimeout=10",
                     "-o", "ServerAliveInterval=30"]

    def _ssh(self, script: str, timeout=None) -> str:
        r = subprocess.run(["ssh", *self.opts, self.host, "bash", "-s"], input=script, capture_output=True, text=True,
                           timeout=timeout)
        if r.returncode != 0:
            last = (r.stderr or r.stdout).strip().splitlines()
            raise RuntimeError(last[-1] if last else f"ssh {r.returncode}")
        return r.stdout

    def _rsync(self, *args) -> None:
        subprocess.run(["rsync", "-az", "-e", "ssh " + " ".join(shlex.quote(o) for o in self.opts), *args],
                       check=True, capture_output=True, timeout=3600)

    def reachable(self) -> bool:
        try:
            self._ssh("true", timeout=30)
            return True
        except (RuntimeError, subprocess.SubprocessError, OSError):
            return False

    def prepare(self, deadline_s: int) -> None:
        """First thing on a new pod: its own deadline (the cap), the Hugging Face sign-in, the tools."""
        self._ssh(f"""set -euo pipefail
# the cap on the pod itself: should the Mac be gone, the pod removes itself
nohup sh -c 'sleep {int(deadline_s)}; runpodctl pod delete "$RUNPOD_POD_ID" || runpodctl remove pod "$RUNPOD_POD_ID"' \\
  >/dev/null 2>&1 &
mkdir -p {WORK} && chmod 700 {WORK}
{_token_lines(hf_token())}""", timeout=120)
        self._ssh("command -v rsync >/dev/null && command -v ffmpeg >/dev/null && command -v curl >/dev/null || "
                  "{ apt-get update -qq && apt-get install -y -qq rsync ffmpeg curl; } >/dev/null 2>&1", timeout=900)

    def line_mb_s(self) -> float:
        """#333: how fast this pod downloads from Hugging Face – CHECK_S seconds of a large model file, then stopped."""
        out = self._ssh(f"""f=/root/.cache/huggingface/token; h=()
[ -s "$f" ] && h=(-H "Authorization: Bearer $(cat "$f")")
curl -sL -o /dev/null --max-time {CHECK_S} -w '%{{size_download}} %{{time_total}}' "${{h[@]}}" {shlex.quote(CHECK_URL)} || true
""", timeout=CHECK_S + 60)
        try:
            size, secs = (float(x) for x in out.split()[-2:])
        except ValueError:
            return 0.0
        return round(size / 1e6 / secs, 1) if secs > 0 else 0.0

    def setup(self, model: str, use_volume: bool = False) -> None:
        """Dream's code and Python (on the volume when there is one: kept for the next pod)."""
        self._rsync("--delete", "--exclude", ".venv*", "--exclude", "__pycache__", "--exclude", ".git",
                    subconscious.HERE + "/", f"{self.host}:/opt/dream/")
        self._ssh(f"""set -euo pipefail
{VOLUME_ENV + " && ln -sfn /workspace/venv /opt/dream/.venv" if use_volume else ""}
bash /opt/dream/scripts/pod-python.sh
""", timeout=3600)

    def mark_ready(self, model: str) -> None:
        """The volume holds this model now (#333): later pods start without a download."""
        self._ssh(f"touch /workspace/.dream-ready-{shlex.quote(model)}", timeout=60)

    def upload(self, local_root: str) -> None:
        self._rsync(local_root + "/", f"{self.host}:{WORK}/")

    def start(self, model: str, use_volume: bool = False) -> None:
        self._ssh(f"""cd /opt/dream
{VOLUME_ENV if use_volume else ""}
nohup env {"HF_HUB_CACHE=/workspace/hf-hub " if use_volume else ""}DREAM_STATE_DIR={WORK}/state DREAM_CONFIG_DIR={WORK}/config DREAM_SAVE_DIR={WORK}/save \\
  DREAM_MOTION_MODEL={shlex.quote(model)} DREAM_ZIMAGE=off HF_HUB_DISABLE_TELEMETRY=1 DO_NOT_TRACK=1 HF_XET_HIGH_PERFORMANCE=1 \\
  .venv/bin/python subconscious.py batch </dev/null >/var/log/subconscious.log 2>&1 &
""", timeout=60)

    def progress(self) -> dict:
        out = self._ssh(f"cat {WORK}/state/subconscious/batch.json 2>/dev/null || true", timeout=60)
        try:
            return json.loads(out) if out.strip() else {}
        except ValueError:
            return {}

    def fetch(self, cid: str, dest: str) -> None:
        if not re.fullmatch(r"[\w.-]+", cid):
            raise ValueError("clip id")
        self._rsync(f"{self.host}:{WORK}/save/Library/{cid}.*", dest + "/")

    def no_more(self) -> None:
        self._ssh(f"touch {WORK}/state/subconscious/batch.stop", timeout=60)


# ---------- a run ----------
def _status(**kw) -> dict:
    os.makedirs(folder(), mode=0o700, exist_ok=True)
    st = {**subconscious._read(_file("status.json"), {}), **kw, "updated": round(time.time(), 1)}
    subconscious._write(_file("status.json"), st)
    return st


def status() -> dict:
    return subconscious._read(_file("status.json"), {"state": "idle"})


# ---------- what was spent, per month (#333) ----------
def _month(t: float | None = None) -> str:
    return time.strftime("%Y-%m", time.localtime(t))


def book(dollars: float) -> None:
    if dollars > 0:
        os.makedirs(folder(), mode=0o700, exist_ok=True)
        led = subconscious._read(_file("ledger.json"), {})
        led[_month()] = round(float(led.get(_month(), 0)) + dollars, 2)
        subconscious._write(_file("ledger.json"), led)


def month_spent() -> float:
    """The pods' dollars this month (the volume's monthly price comes on top, see `offer`)."""
    return float(subconscious._read(_file("ledger.json"), {}).get(_month(), 0))


# ---------- the batch order (#333): the owner's standing word ----------
def order() -> dict:
    return subconscious._read(_file("auto.json"), {})


def set_order(min_scenes: int, cap: float, month: float, model: str = "ti2v-5b") -> dict:
    if model not in MODELS or min_scenes < 1 or cap <= 0 or month < cap:
        raise ValueError("order")
    o = {"min": int(min_scenes), "cap": float(cap), "month": float(month), "model": model,
         "since": time.strftime("%Y-%m-%dT%H:%M:%S")}
    os.makedirs(folder(), mode=0o700, exist_ok=True)
    subconscious._write(_file("auto.json"), o)
    return o


def clear_order() -> None:
    with contextlib.suppress(OSError):
        os.remove(_file("auto.json"))


def under_way(st: dict | None = None) -> bool:
    st = status() if st is None else st
    return st.get("state") not in (None, "idle", "done") and _alive(st.get("pid"))


def why_not(now: float | None = None) -> str:
    """Why the batch order starts nothing right now ("" = it starts): no order, a run under way, too few scenes, a
    pause after a run that could not work, the month's cap."""
    o, now = order(), time.time() if now is None else now
    if not o:
        return "no order"
    st = status()
    if under_way(st):
        return "under way"
    n = len(scenes())
    if n < o["min"]:
        return f"{n} of {o['min']} scenes"
    kind, ended = str(st.get("reason") or "").split(":")[0], float(st.get("ended") or 0)
    if st.get("auto") and st.get("state") not in (None, "idle", "done"):   # a run that died without a word
        kind, ended = "error", float(st.get("updated") or 0)
    if st.get("auto") and kind in RETRY_MIN and now < ended + RETRY_MIN[kind] * 60:
        return f"pause after {kind}"
    if st.get("pod_left"):
        return "a pod was left"
    if month_spent() + o["cap"] > o["month"]:
        return "month cap"
    return ""


def tick(now: float | None = None) -> bool:
    """One look of the subconscious's service on the Mac (every few seconds): starts a batch when the order says so."""
    if why_not(now):
        return False
    o = order()
    _status(state="starting", reason=None, cap=o["cap"], model=o["model"], pid=None, auto=True)
    _status(pid=detach(["run", "--model", o["model"], "--cap", str(o["cap"]), "--ok", "--auto"]))
    return True


def start_pictures(todo: list, root: str) -> None:
    """#333: the start pictures this Mac made go to the pod in the scenes' folders (the pod goes on from there);
    #339: and the new act pictures a Z-Image dream's cuts and crossfades begin on (and the mark that Z-Image painted)."""
    for s in todo:
        here = subconscious.scene_dir(s["id"])
        src = os.path.join(here, "start.png")
        if not os.path.isfile(src):
            raise RuntimeError(f"the start picture of {s['id']} is gone")
        dst = os.path.join(root, "state", "subconscious", "scenes", s["id"])
        os.makedirs(dst, mode=0o700, exist_ok=True)
        shutil.copyfile(src, os.path.join(dst, "start.png"))
        for name in sorted(os.listdir(here)):
            if re.fullmatch(r"shot-act\d\.png|zimage\.used", name):
                shutil.copyfile(os.path.join(here, name), os.path.join(dst, name))


class Slow(RuntimeError):
    """The pod's line is too slow to download the models (#333)."""


class Run:
    def __init__(self, model: str, cap: float, pod=None, remote=None, clock=time.time, sleep=time.sleep,
                 community: bool = False, auto: bool = False):
        if model not in MODELS:
            raise ValueError("model")
        if not cap or cap <= 0:
            raise ValueError("cap")
        self.model, self.cap, self.community, self.auto = model, float(cap), community, auto
        self.pod = pod or Pod()
        self.remote = remote or Remote
        self.clock, self.sleep = clock, sleep
        self.paid = 0.0                      # pods already deleted in this run (a slow line's, #333)

    def spent(self) -> float:
        return self.paid + (self.clock() - self.since) / 3600 * self.price if self.since is not None else self.paid

    def private_files(self, todo: list, root: str) -> None:
        """The scenes (as the pod's queue) and only what they need of the owner's own files, into `root` – the folder
        that goes to the pod as it is (state/, config/)."""
        state, config = os.path.join(root, "state", "subconscious"), os.path.join(root, "config", "subconscious")
        os.makedirs(state, mode=0o700)
        os.makedirs(config, mode=0o700)
        subconscious._write(os.path.join(state, "queue.json"), todo)
        arch, infl = subconscious.archetypes(), []
        need = {s["archetype"] for s in todo if s.get("archetype")} | {  # #331: every figure of a scene
            f["archetype"] for s in todo for f in s.get("figures") or [] if f.get("archetype")}
        subconscious._write(os.path.join(config, "archetypes.json"), {k: v for k, v in arch.items() if k in need})
        for k in need & set(arch):
            folder = subconscious.archetype_folder(k)
            lora = subconscious.lora_path(k)
            for p in subconscious.archetype_pictures(k) + subconscious.face_pictures(k) + ([lora] if lora else []):
                dst = os.path.join(config, "archetypes", k, os.path.relpath(p, folder))
                os.makedirs(os.path.dirname(dst), mode=0o700, exist_ok=True)
                shutil.copyfile(p, dst)
        for name in {s["style"] for s in todo if s.get("style")} & set(subconscious.styles()):
            os.makedirs(os.path.join(config, "styles"), mode=0o700, exist_ok=True)
            shutil.copyfile(subconscious.style_path(name), os.path.join(config, "styles", name + ".jpg"))
        own = styleloras.own()                         # #338: an own style LoRA goes along (a curated one the pod
        for key in {s["lora"] for s in todo if s.get("lora")} & set(own):    # downloads itself into its HF cache)
            src = own[key]["path"]
            os.makedirs(os.path.join(config, "loras"), mode=0o700, exist_ok=True)
            for p in (src, os.path.splitext(src)[0] + ".json"):
                if os.path.isfile(p):
                    shutil.copyfile(p, os.path.join(config, "loras", os.path.basename(p)))
        for pid in {s["memory"] for s in todo if s.get("memory")}:
            src = subconscious.memory_path(pid)
            if os.path.isfile(src):
                os.makedirs(os.path.join(config, "influences"), mode=0o700, exist_ok=True)
                shutil.copyfile(src, os.path.join(config, "influences", pid + ".jpg"))
                infl.append({"text": "", "kind": "", "picture": pid})
        subconscious._write(os.path.join(config, "influences.json"), infl)
        for did in {s["continues"] for s in todo if s.get("continues")}:   # #332: the picture a dream goes on from
            src = diary.last_frame(did)
            if os.path.isfile(src):
                os.makedirs(os.path.join(config, "diary", "last"), mode=0o700, exist_ok=True)
                shutil.copyfile(src, os.path.join(config, "diary", "last", did + ".jpg"))

    def volume(self) -> dict | None:
        """The models' volume, when there is one and RunPod still has it (#333; never with the Community Cloud)."""
        v = volume()
        if not v.get("id") or self.community:
            return None
        if not any(x.get("id") == v["id"] for x in self.pod.volumes()):
            _set_volume({})                                  # deleted in the RunPod console: forget it
            return None
        return {"id": v["id"], "dataCenter": v["dataCenter"]}

    def a_pod(self, vol) -> tuple:
        """Creates a pod on the cheapest free card, waits until it answers over SSH; (id, remote, gpu)."""
        m, pid = MODELS[self.model], None
        for g in ranked(self.model):
            try:
                pid = self.pod.create(gpu_of_name(g, self.community), DISK_WITH_VOLUME if vol else m["disk"],
                                      **({"volume": vol} if vol else {}))
            except NoGPU:
                continue
            self.gpu, self.price, self.since = g, PRICE[g], self.clock()
            self.pid = pid
            _status(pod=pid, gpu=gpu_of_name(g, self.community))
            break
        if pid is None:
            where = f"the volume's data centre {vol['dataCenter']}" if vol else "Europe"
            raise NoGPU(f"none of {', '.join(ranked(self.model))} free in {where}")
        p, t = None, self.clock()
        while self.clock() - t < START_MIN * 60:
            p = self.pod.find()
            if p and p["status"] == "RUNNING" and p["host"] not in ("", "-") and p["port"]:
                break
            p = None
            self.sleep(10)
        if p is None:
            raise RuntimeError("the pod did not start")
        self.price = p["price_h"] or self.price
        remote = self.remote(pid, p["host"], p["port"])
        while not remote.reachable():
            if self.clock() - t > START_MIN * 60:
                raise RuntimeError("no SSH to the pod")
            self.sleep(10)
        return pid, remote

    def go(self, stop=lambda: os.path.exists(_file("stop"))) -> dict:
        """The whole run. Whatever happens, the pod is deleted at the end (and looked for once more)."""
        import tempfile
        with contextlib.suppress(OSError):
            os.remove(_file("stop"))
        todo = scenes()
        if not todo:
            return _status(state="done", reason="empty", made=0)
        self.t0, self.since, self.pid, self.gpu = self.clock(), None, None, ranked(self.model)[0]
        self.price = PRICE[self.gpu]
        made, failed, reason, line = [], [], "done", None
        _status(state="starting", model=self.model, gpu=gpu_of(self.model, self.community), cap=self.cap,
                scenes=len(todo), made=0, failed=0, spent=0.0, started=round(self.t0, 1), reason=None, pod=None,
                auto=self.auto, line=None, volume=None)
        try:
            if self.pod.find():
                raise RuntimeError("a clip pod is there already")
            vol = self.volume()
            ready = bool(vol) and volume_ready(self.model)
            _status(volume="ready" if ready else ("filling" if vol else None))
            for attempt in range(CHECK_PODS):
                pid, remote = self.a_pod(vol)
                _status(state="checking")
                remote.prepare(int(max(60, (self.cap - self.spent()) / self.price * 3600)))
                if ready:                                    # nothing to download: no check needed
                    break
                line = remote.line_mb_s()
                _status(line=line)
                if line >= MIN_MB_S:
                    break
                if not self.end(pid):                        # too slow: this pod goes at once, one other is tried
                    raise RuntimeError("a slow pod could not be deleted")
                self.paid, self.since, self.pid = self.spent(), None, None
                if attempt == CHECK_PODS - 1:
                    raise Slow(f"the pods' line is too slow ({line} MB/s, at least {MIN_MB_S:g})")
            _status(state="setting up")
            remote.setup(self.model, bool(vol))
            with tempfile.TemporaryDirectory() as root:
                self.private_files(todo, root)
                start_pictures(todo, root)
                remote.upload(root)
            remote.start(self.model, bool(vol))
            _status(state="working")
            by_id, fetched, told_no_more = {s["id"]: s for s in todo}, set(), False
            from library import folder as library_folder
            while True:
                prog = remote.progress()
                for sid, d in (prog.get("done") or {}).items():
                    if sid in fetched or sid not in by_id:
                        continue
                    os.makedirs(library_folder(), exist_ok=True)
                    remote.fetch(d["clip"], library_folder())
                    fetched.add(sid)
                    made.append(sid)
                    subconscious.change(sid, lambda s, d=d: s.update(state="done", clip=d["clip"], where="runpod",
                                                                 made=time.strftime("%Y-%m-%dT%H:%M:%S")))
                    diary.remember(by_id[sid], d["clip"])     # #332: the memory (no last picture from the pod)
                    with contextlib.suppress(OSError, ValueError):   # #333: the start picture is in the clip now
                        shutil.rmtree(subconscious.scene_dir(sid))
                    if len(made) == 1 and vol and not ready:    # the models are on the volume now
                        with contextlib.suppress(Exception):
                            remote.mark_ready(self.model)
                            v = volume()
                            _set_volume({**v, "ready": sorted({*(v.get("ready") or []), self.model})})
                            _status(volume="ready")
                    if len(made) > 1 or ready:  # the first scene's time holds the models' download
                        learn(self.model, float(d.get("secs") or 0), by_id[sid], self.gpu)
                for sid, err in (prog.get("failed") or {}).items():
                    if sid in by_id and sid not in failed:
                        failed.append(sid)
                        subconscious.change(sid, lambda s, err=err: s.update(state="failed", error=f"RunPod: {err}"[:300]))
                spent = self.spent()
                _status(made=len(made), failed=len(failed), spent=round(spent, 2), current=prog.get("current"))
                if prog.get("finished"):
                    break
                if stop():
                    reason = "stopped"
                    break
                if spent >= self.cap - self.price * MARGIN_S / 3600:
                    reason = "cap"
                    break
                left = [by_id[s] for s in by_id if s not in fetched and s not in failed and s != prog.get("current")]
                if left and not told_no_more:   # the next scene would not fit under the cap: none starts after this one
                    cur = by_id.get(prog.get("current") or "")
                    need = (scene_s(cur, self.model, self.gpu) if cur else 0) + scene_s(left[0], self.model, self.gpu)
                    if spent + need / 3600 * self.price > self.cap:
                        remote.no_more()
                        told_no_more = True
                self.sleep(POLL_S)
        except NoGPU as e:
            reason = f"nogpu: {e}"[:300]
        except Slow as e:
            reason = f"slow: {e}"[:300]
        except Exception as e:               # noqa: BLE001 - whatever it was, the pod goes and the status says why
            reason = f"error: {type(e).__name__}: {e}"[:300]
        finally:
            gone = self.end(self.pid)
            spent = round(self.spent(), 2)
            book(spent)
        return _status(state="done", reason=reason, made=len(made), failed=len(failed), spent=spent,
                       pod=None if gone else self.pid, pod_left=not gone, ended=round(self.clock(), 1))

    def check(self, pods: int = 1) -> dict:
        """`cloud check` (#333): only the speed check – a pod on the cheapest free card, its line measured, deleted at
        once; with `pods` > 1 one after the other (each a new machine). Nothing of the owner's goes to the pod."""
        self.t0, self.since, self.pid, self.gpu = self.clock(), None, None, ranked(self.model)[0]
        self.price, lines, reason = PRICE[self.gpu], [], "done"
        _status(state="checking", model=self.model, cap=self.cap, scenes=0, made=0, failed=0, spent=0.0,
                started=round(self.t0, 1), reason=None, pod=None, auto=False, line=None, lines=[], volume=None)
        try:
            if self.pod.find():
                raise RuntimeError("a clip pod is there already")
            for _ in range(max(1, pods)):
                if self.spent() >= self.cap:
                    reason = "cap"
                    break
                pid, remote = self.a_pod(None)
                remote.prepare(int(max(60, (self.cap - self.spent()) / self.price * 3600)))
                line = remote.line_mb_s()
                lines.append({"gpu": self.gpu, "mb_s": line})
                _status(line=line, lines=lines)
                if not self.end(pid):
                    raise RuntimeError("the pod could not be deleted")
                self.paid, self.since, self.pid = self.spent(), None, None
        except NoGPU as e:
            reason = f"nogpu: {e}"[:300]
        except Exception as e:               # noqa: BLE001 - whatever it was, the pod goes and the status says why
            reason = f"error: {type(e).__name__}: {e}"[:300]
        finally:
            gone = self.end(self.pid)
            spent = round(self.spent(), 2)
            book(spent)
        return _status(state="done", reason=reason, spent=spent, lines=lines, pod=None if gone else self.pid,
                       pod_left=not gone, ended=round(self.clock(), 1), fast=bool(lines) and
                       all(x["mb_s"] >= MIN_MB_S for x in lines))

    def end(self, pid) -> bool:
        """Deletes the pod and checks it is gone (three tries); False: it is still there – the status says so loudly."""
        if pid is None:
            return True
        for _ in range(3):
            with contextlib.suppress(Exception):
                self.pod.delete(pid)
            with contextlib.suppress(Exception):
                if self.pod.find() is None:
                    return True
            self.sleep(10)
        return False


# ---------- the command ----------
def _say(text: str, **values) -> None:
    print(i18n.t(text, **values), flush=True)


def _offer_lines(o: dict) -> None:
    _say("{n} scenes on RunPod with {model} ({gpu}, {price} $/h): about {h} h and {cost} $ ({per} $ a scene), cap {cap} $.",
         n=o["scenes"], model=o["model"], gpu=o["gpu"], price=o["price_h"], h=o["hours"], cost=o["cost"],
         per=o["per_scene"], cap=o["cap"])
    if o["scenes"]:
        _say("On this Mac the same scenes take about {h} h (free, but the Mac is busy).", h=o["mac_hours"])
    if o.get("pending"):
        _say("{n} more scenes for RunPod wait for their start picture on this Mac.", n=o["pending"])
    if o["volume"]:
        _say("The models' volume ({state}) costs about {m} $ a month on top.",
             state=i18n.t("ready") if o["volume_ready"] else i18n.t("filled on the next run"), m=o["volume_month"])
    else:
        _say("No volume: every run downloads the models first (dream-subconscious cloud volume create).")


def _order_lines() -> None:
    o = order()
    if not o:
        _say("No batch order: RunPod starts only with cloud run.")
        return
    _say("Batch order: from {min} scenes, at most {cap} $ a batch and {month} $ a month ({spent} $ spent this month).",
         min=o["min"], cap=o["cap"], month=o["month"], spent=round(month_spent(), 2))
    w = why_not()
    if w:
        _say("Waits: {why}.", why=w)


def _alive(pid) -> bool:
    try:
        os.kill(int(pid), 0)
        return True
    except (OSError, TypeError, ValueError):
        return False


def detach(argv: list) -> int:
    """The run goes on without the shell that started it (a session of its own; on a Mac it keeps it awake)."""
    os.makedirs(folder(), mode=0o700, exist_ok=True)
    log = open(_file("run.log"), "a")
    cmd = [sys.executable, os.path.abspath(__file__), *argv, "--here"]
    if sys.platform == "darwin":
        cmd = ["caffeinate", "-i", *cmd]
    p = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=log, stderr=log, start_new_session=True)
    return p.pid


def _auto(o) -> int:
    if o.off:
        clear_order()
        _say("Batch order ended: RunPod starts only with cloud run.")
        return 0
    if o.min is None and o.cap is None and o.month is None:
        _order_lines()
        return 0
    if not (o.min and o.cap and o.month and o.ok):
        _say("A batch order needs --min, --cap, --month and --ok (the owner's yes in words).")
        return 2
    try:
        set_order(o.min, o.cap, o.month, o.model)
    except ValueError:
        _say("A batch order needs --min 1 or more, --cap above 0 and --month at least --cap.")
        return 2
    _order_lines()
    return 0


def _volume(o, pod=None) -> int:
    v = volume()
    if o.action == "status":
        if not v:
            _say("No models' volume (dream-subconscious cloud volume create --ok).")
        else:
            _say("Models' volume {id} in {dc}: {size} GB, about {m} $ a month; ready for: {ready}.", id=v["id"],
                 dc=v["dataCenter"], size=v["size"], m=round(v["size"] * VOLUME_PRICE, 2),
                 ready=", ".join(v.get("ready") or []) or "–")
        return 0
    if not o.ok:
        _say("Creating or deleting the volume needs --ok (the owner's yes in words).")
        return 2
    pod = pod or Pod()
    if under_way():
        _say("A RunPod run is under way already (dream-subconscious cloud status).")
        return 2
    if o.action == "create":
        if v or pod.volumes():
            _say("There is a models' volume already (dream-subconscious cloud volume).")
            return 2
        size = o.size or MODELS[o.model]["volume_gb"]
        d = pod.create_volume(o.dc, size)
        _set_volume({"id": d["id"], "dataCenter": d.get("dataCenter", o.dc), "size": d.get("size", size), "ready": []})
        _say("Models' volume {id} in {dc}: {size} GB, about {m} $ a month until it is deleted.", id=d["id"],
             dc=d.get("dataCenter", o.dc), size=d.get("size", size), m=round(d.get("size", size) * VOLUME_PRICE, 2))
        return 0
    gone = [x["id"] for x in pod.volumes()]
    for vid in gone:
        pod.delete_volume(vid)
    _set_volume({})
    _say("Models' volume deleted ({n}); nothing costs any more.", n=len(gone))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="dream-subconscious cloud", description="The subconscious's scenes on RunPod (#319).")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("plan", "run"):
        p = sub.add_parser(name)
        p.add_argument("--model", default="ti2v-5b", choices=list(MODELS))
        p.add_argument("--cap", type=float, default=None, help="dollars at most; the pod is gone before")
        p.add_argument("--json", action="store_true")
        p.add_argument("--community", action="store_true", help="RunPod's Community Cloud (private providers)")
        if name == "run":
            p.add_argument("--ok", action="store_true", help="the owner said yes to this plan, in words")
            p.add_argument("--here", action="store_true", help=argparse.SUPPRESS)
            p.add_argument("--auto", action="store_true", help=argparse.SUPPRESS)
    sub.add_parser("status").add_argument("--json", action="store_true")
    sub.add_parser("stop")
    p = sub.add_parser("check", help="only the speed check: a pod, its line measured, deleted at once (#333)")
    p.add_argument("--model", default="ti2v-5b", choices=list(MODELS))
    p.add_argument("--cap", type=float, default=0.5, help="dollars at most (default 0.5)")
    p.add_argument("--pods", type=int, default=1, help="how many pods one after the other (each a new machine)")
    p.add_argument("--community", action="store_true", help="RunPod's Community Cloud (private providers)")
    p.add_argument("--ok", action="store_true", help="the owner said yes, in words (it costs a few cents)")
    p = sub.add_parser("auto", help="the batch order: a batch starts by itself once enough scenes wait (#333)")
    p.add_argument("off", nargs="?", choices=("off",))
    p.add_argument("--min", type=int, default=None, help="scenes that must wait before a batch starts")
    p.add_argument("--cap", type=float, default=None, help="dollars at most per batch")
    p.add_argument("--month", type=float, default=None, help="dollars at most per month (all batches)")
    p.add_argument("--model", default="ti2v-5b", choices=list(MODELS))
    p.add_argument("--ok", action="store_true", help="the owner said yes to this order, in words")
    p = sub.add_parser("volume", help="the models' network volume (#333): status | create | delete")
    p.add_argument("action", nargs="?", default="status", choices=("status", "create", "delete"))
    p.add_argument("--dc", default=DATA_CENTRE, help="the European data centre (the pods must run there)")
    p.add_argument("--size", type=int, default=None, help="GB (default: what the model needs)")
    p.add_argument("--model", default="ti2v-5b", choices=list(MODELS))
    p.add_argument("--ok", action="store_true", help="the owner said yes, in words (it costs every month)")
    o = ap.parse_args(argv)
    if o.cmd == "auto":
        return _auto(o)
    if o.cmd == "check":
        if not o.ok:
            _say("The speed check starts a pod (a few cents): only with --ok, after the owner said yes.")
            return 2
        if under_way():
            _say("A RunPod run is under way already (dream-subconscious cloud status).")
            return 2
        st = Run(o.model, o.cap, community=o.community).check(o.pods)
        for x in st.get("lines", []):
            _say("{gpu}: {mb} MB/s (at least {min} needed).", gpu=x["gpu"], mb=x["mb_s"], min=MIN_MB_S)
        _say("Speed check: {reason}, {spent} $.", reason=st["reason"], spent=st["spent"])
        if st.get("pod_left"):
            _say("The pod {pod} could not be deleted – delete it in the RunPod console now.", pod=st.get("pod"))
        return 0 if st["reason"] == "done" and not st.get("pod_left") else 1
    if o.cmd == "volume":
        return _volume(o)
    if o.cmd == "plan":
        off = offer(o.model, o.cap, o.community)
        print(json.dumps(off, indent=1)) if o.json else _offer_lines(off)
        return 0
    if o.cmd == "run":
        off = offer(o.model, o.cap, o.community)
        if not off["scenes"]:
            _say("No scene waits for RunPod (dream-subconscious add … --where runpod).")
            return 2
        if not o.ok or not o.cap:
            _offer_lines(off)
            _say("Starts only with --cap and --ok, after the owner said yes to this plan.")
            return 2
        if not o.here:
            if under_way():
                _say("A RunPod run is under way already (dream-subconscious cloud status).")
                return 2
            _status(state="starting", reason=None, cap=o.cap, model=o.model, pid=None)
            pid = detach(["run", "--model", o.model, "--cap", str(o.cap), "--ok"] + (["--community"] if o.community else []))
            _say("The RunPod run works in the background (dream-subconscious cloud status; log in the state folder).")
            _status(pid=pid)
            return 0
        st = Run(o.model, o.cap, community=o.community, auto=o.auto).go()
        return 0 if st.get("reason") == "done" and not st.get("pod_left") else 1
    if o.cmd == "status":
        st = status()
        if o.json:
            print(json.dumps(st, indent=1))
        else:
            _say("RunPod: {state} – {made} of {n} scenes, {spent} $ of {cap} $.", state=st.get("state", "idle"),
                 made=st.get("made", 0), n=st.get("scenes", 0), spent=st.get("spent", 0), cap=st.get("cap", 0))
            if st.get("pod_left"):
                _say("The pod {pod} could not be deleted – delete it in the RunPod console now.", pod=st.get("pod"))
            if st.get("reason") and st.get("reason") not in ("done", "empty"):
                print(st["reason"])
            if st.get("line") is not None:
                _say("Line of the last pod: {mb} MB/s.", mb=st["line"])
            _order_lines()
        return 0
    if o.cmd == "stop":
        os.makedirs(folder(), mode=0o700, exist_ok=True)
        open(_file("stop"), "w").close()
        _say("The RunPod run stops; the pod is deleted (finished clips are kept).")
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
