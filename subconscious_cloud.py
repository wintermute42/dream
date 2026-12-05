"""#319 The subconscious on RunPod: scenes of the subconscious's queue marked `--where runpod` are made on a clip pod of
their own, steered only from the command line (`dream-subconscious cloud …`, also by Claude) – never from Dream's pages.

  dream-subconscious cloud plan [--model ti2v-5b|a14b] [--cap USD] [--json]
        how many scenes, the estimated hours and dollars, and the cap – what Claude names before asking for the OK
  dream-subconscious cloud run --model … --cap USD --ok
        starts the pod (only with --ok: the owner's word) and works in the background until the batch is done
  dream-subconscious cloud status [--json] | stop

The run, step by step (`Run.go`): a pod named "dream-clips" (never the live dream's "dream-gpu") in a European data
centre, without a volume – the models are downloaded on every start, nothing costs once it is gone; Dream's code and
the scenes go there, and of the owner's own files only the reference pictures and memories those scenes need; the pod
runs `subconscious.py batch` (the same scene generator as the Mac) and the Mac fetches every finished clip into its library
and marks the scene done. The pod is deleted when the batch is done, at the cap, on `stop`, and on any error – and it
removes itself at the cap's time should the Mac be gone (runpodctl and the pod's own key come with RunPod's images).
The provider (`Pod`, cloud_runpod.py) and the way to the pod (`Remote`, ssh/rsync) are handed in, so the tests use a
fake pod: no GPU, no money."""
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
import subconscious

POD_NAME = "dream-clips"
# The models (render.MOTION_MODELS): the GPU each needs, its disk (code, Python, SDXL + refiner + IP-Adapter and the
# video model, downloaded on every start), the minutes before the first scene starts (pod, setup, download) and how
# much faster a scene is than on the measured Mac. #319: the speeds are estimates until the comparison run (only with
# the owner's OK) – every finished scene teaches the real one (`learn`).
# "gpus": tried in this order until one is free in Europe (owner 2026-12-04: one type alone was often taken)
MODELS = {"ti2v-5b": {"gpu": "RTX-4090", "gpus": ["RTX-4090", "RTX-5090", "L40S", "RTX-A6000", "A40"], "disk": 100, "setup_min": 40, "speed": 10.0},
          "a14b": {"gpu": "H100", "gpus": ["H100"], "disk": 220, "setup_min": 60, "speed": 6.0}}
# dollars an hour, RunPod Secure Cloud on demand (pricing page as of 2026-12-03); the pod's own price wins once it runs
PRICE = {"RTX-4090": 0.89, "H100": 2.89}
# the fallbacks' prices, rough (the pod's own price wins once it runs, and the cap holds whatever it costs)
PRICE.update({"RTX-5090": 0.99, "L40S": 0.99, "RTX-A6000": 0.59, "A40": 0.49})
# "--community": RunPod's Community Cloud (machines of private providers, more often free); the estimate keeps the
# Secure Cloud price, the pod's own price wins once it runs


def gpu_of_name(gpu: str, community: bool = False) -> str:
    return gpu + ("-community" if community else "")


def gpu_of(model: str, community: bool = False) -> str:
    return gpu_of_name(MODELS[model]["gpu"], community)
MARGIN_S = 180          # the pod is gone this long before the cap would be reached
POLL_S = 30
START_MIN = 20          # a pod that is not reachable by then is deleted
WORK = "/opt/dream-work"


def folder() -> str:
    return os.path.join(subconscious.state_dir(), "cloud")


def _file(name: str) -> str:
    return os.path.join(folder(), name)


def scenes() -> list:
    return [s for s in subconscious.queue() if s["state"] == "waiting" and s.get("where") == "runpod"]


# ---------- what it costs ----------
def speed(model: str) -> float:
    v = subconscious._read(_file("speed.json"), {}).get(model)
    return float(v) if isinstance(v, (int, float)) and v > 0 else MODELS[model]["speed"]


def learn(model: str, seconds: float, scene: dict) -> None:
    """A finished scene: how much faster than the Mac's estimate it really was (smoothed)."""
    if seconds > 0:
        seen = subconscious.estimate_s(scene) / seconds
        all_ = subconscious._read(_file("speed.json"), {})
        all_[model] = round(speed(model) * 0.6 + seen * 0.4, 2)
        os.makedirs(folder(), mode=0o700, exist_ok=True)
        subconscious._write(_file("speed.json"), all_)


def scene_s(scene: dict, model: str) -> float:
    return subconscious.estimate_s(scene) / speed(model)


def offer(model: str = "ti2v-5b", cap: float | None = None, community: bool = False) -> dict:
    """What Claude names before the owner's OK: count, hours, dollars, the cap (default: the estimate + 30 %)."""
    if model not in MODELS:
        raise ValueError("model")
    m, todo = MODELS[model], scenes()
    price = PRICE[m["gpu"]]
    secs = m["setup_min"] * 60 + sum(scene_s(s, model) for s in todo)
    cost = secs / 3600 * price
    per = (sum(scene_s(s, model) for s in todo) / len(todo) / 3600 * price) if todo else \
        subconscious.estimate_s({"action": "x"}) / speed(model) / 3600 * price
    return {"model": model, "gpu": gpu_of(model, community), "price_h": price, "scenes": len(todo),
            "ids": [s["id"] for s in todo], "hours": round(secs / 3600, 2), "cost": round(cost, 2),
            "per_scene": round(per, 2), "cap": float(cap) if cap else (math.ceil(cost * 1.3) if todo else 0.0)}


# ---------- the provider and the way to the pod (the tests hand in their own) ----------
class NoGPU(RuntimeError):
    """This GPU is not free in Europe right now (cloud_runpod's exit code NO_GPU)."""


class Pod:
    """RunPod through cloud_runpod.py (the key from the keychain, never printed)."""

    def __init__(self):
        import cloud_runpod
        self.rp = cloud_runpod

    def _do(self, fn, *a, **kw):
        try:
            return fn(*a, **kw)
        except SystemExit as e:                     # cloud_runpod says what went wrong on stderr and exits
            if e.code == self.rp.NO_GPU:
                raise NoGPU("no fitting GPU free in Europe") from None
            raise RuntimeError(f"RunPod: {e.code}") from None

    def find(self) -> dict | None:
        for p in self._do(self.rp.pods, POD_NAME):
            if p.get("status") == "RUNNING":
                p = self._do(self.rp.call, "GET", f"/pods/{p['id']}")
            host, port = self.rp.ssh_of(p)
            return {"id": p["id"], "status": p.get("status", "?"), "host": host, "port": port,
                    "price_h": float(p.get("cost") or p.get("costPerHr") or 0)}
        return None

    def create(self, gpu: str, disk: int) -> str:
        return self._do(self.rp.create, gpu, POD_NAME, disk)

    def delete(self, pid: str) -> None:
        self._do(self.rp.cmd_delete, pid)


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

    def setup(self, model: str, deadline_s: int) -> None:
        token = hf_token()
        self._ssh("command -v rsync >/dev/null && command -v ffmpeg >/dev/null || "
                  "{ apt-get update -qq && apt-get install -y -qq rsync ffmpeg; } >/dev/null 2>&1", timeout=900)
        self._rsync("--delete", "--exclude", ".venv*", "--exclude", "__pycache__", "--exclude", ".git",
                    subconscious.HERE + "/", f"{self.host}:/opt/dream/")
        self._ssh(f"""set -euo pipefail
# the cap on the pod itself: should the Mac be gone, the pod removes itself
nohup sh -c 'sleep {int(deadline_s)}; runpodctl pod delete "$RUNPOD_POD_ID" || runpodctl remove pod "$RUNPOD_POD_ID"' \\
  >/dev/null 2>&1 &
mkdir -p {WORK} && chmod 700 {WORK}
{_token_lines(token)}bash /opt/dream/scripts/pod-python.sh
""", timeout=3600)

    def upload(self, local_root: str) -> None:
        self._rsync(local_root + "/", f"{self.host}:{WORK}/")

    def start(self, model: str) -> None:
        self._ssh(f"""cd /opt/dream
nohup env DREAM_STATE_DIR={WORK}/state DREAM_CONFIG_DIR={WORK}/config DREAM_SAVE_DIR={WORK}/save \\
  DREAM_MOTION_MODEL={shlex.quote(model)} HF_HUB_DISABLE_TELEMETRY=1 DO_NOT_TRACK=1 HF_XET_HIGH_PERFORMANCE=1 \\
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


class Run:
    def __init__(self, model: str, cap: float, pod=None, remote=None, clock=time.time, sleep=time.sleep,
                 community: bool = False):
        if model not in MODELS:
            raise ValueError("model")
        if not cap or cap <= 0:
            raise ValueError("cap")
        self.model, self.cap, self.community = model, float(cap), community
        self.pod = pod or Pod()
        self.remote = remote or Remote
        self.clock, self.sleep = clock, sleep

    def spent(self) -> float:
        return (self.clock() - self.t0) / 3600 * self.price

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

    def go(self, stop=lambda: os.path.exists(_file("stop"))) -> dict:
        """The whole run. Whatever happens, the pod is deleted at the end (and looked for once more)."""
        import tempfile
        with contextlib.suppress(OSError):
            os.remove(_file("stop"))
        todo, m = scenes(), MODELS[self.model]
        if not todo:
            return _status(state="done", reason="empty", made=0)
        self.price, self.t0, pid = PRICE[m["gpu"]], self.clock(), None
        made, failed, reason = [], [], "done"
        _status(state="starting", model=self.model, gpu=gpu_of(self.model, self.community), cap=self.cap, scenes=len(todo), made=0, spent=0.0,
                started=round(self.t0, 1), reason=None, pod=None)
        try:
            if self.pod.find():
                raise RuntimeError("a clip pod is there already")
            pid = None
            for g in m["gpus"]:
                try:
                    pid = self.pod.create(g + ("-community" if self.community else ""), m["disk"])
                except NoGPU:
                    continue
                self.price = PRICE[g]
                _status(pod=pid, gpu=gpu_of_name(g, self.community))
                break
            if pid is None:
                raise NoGPU(f"none of {', '.join(m['gpus'])} free in Europe")
            p = None
            while self.clock() - self.t0 < START_MIN * 60:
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
                if self.clock() - self.t0 > START_MIN * 60:
                    raise RuntimeError("no SSH to the pod")
                self.sleep(10)
            _status(state="setting up")
            remote.setup(self.model, int(self.cap / self.price * 3600))
            with tempfile.TemporaryDirectory() as root:
                self.private_files(todo, root)
                remote.upload(root)
            remote.start(self.model)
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
                    if len(made) > 1:          # the first scene's time holds the models' download
                        learn(self.model, float(d.get("secs") or 0), by_id[sid])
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
                    need = (scene_s(cur, self.model) if cur else 0) + scene_s(left[0], self.model)
                    if spent + need / 3600 * self.price > self.cap:
                        remote.no_more()
                        told_no_more = True
                self.sleep(POLL_S)
        except Exception as e:               # noqa: BLE001 - whatever it was, the pod goes and the status says why
            reason = f"error: {type(e).__name__}: {e}"[:300]
        finally:
            gone = self.end(pid)
        return _status(state="done", reason=reason, made=len(made), failed=len(failed),
                       spent=round(self.spent(), 2), pod=None if gone else pid, pod_left=not gone)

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
    sub.add_parser("status").add_argument("--json", action="store_true")
    sub.add_parser("stop")
    o = ap.parse_args(argv)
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
            st = status()
            if st.get("state") not in (None, "idle", "done") and _alive(st.get("pid")):
                _say("A RunPod run is under way already (dream-subconscious cloud status).")
                return 2
            _status(state="starting", reason=None, cap=o.cap, model=o.model, pid=None)
            pid = detach(["run", "--model", o.model, "--cap", str(o.cap), "--ok"] + (["--community"] if o.community else []))
            _say("The RunPod run works in the background (dream-subconscious cloud status; log in the state folder).")
            _status(pid=pid)
            return 0
        st = Run(o.model, o.cap, community=o.community).go()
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
        return 0
    if o.cmd == "stop":
        os.makedirs(folder(), mode=0o700, exist_ok=True)
        open(_file("stop"), "w").close()
        _say("The RunPod run stops; the pod is deleted (finished clips are kept).")
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
