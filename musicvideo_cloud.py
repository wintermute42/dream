"""The music video's new pictures and clips on a rented GPU (RunPod) – steered only from the command line.

  python musicvideo_cloud.py plan   --dir FOLDER [--cap USD]      what would be made, the estimated time and dollars
  python musicvideo_cloud.py run    --dir FOLDER --cap USD --ok   starts the pod (only with --ok: the owner's word)
  python musicvideo_cloud.py status --dir FOLDER
  python musicvideo_cloud.py stop   --dir FOLDER

The run, step by step (`Run.go`): a pod of its own, "dream-video" (never the live dream's, never the subconscious's), in
a European data centre, without a volume – the models are downloaded, nothing costs once it is gone. Before it
downloads anything the pod's line is measured; a slow pod goes at once and one other is tried. Dream's code goes there
and the work folder's `jobs.json`: prompts, seeds and sizes – never one of the owner's pictures, never the song. The
pod runs `musicvideo.py pod`: the new pictures in their variants (FLUX.2 klein, then SDXL), then the clips (Wan). The
Mac fetches what is done while the pod works; as soon as the clips' start pictures are there it makes a sheet of them
(`work/sheets/`), and a `picks.json` put into the work folder until the pictures are done says which variant each clip
starts from (none: the first). The pod is deleted when the batch is done, at the cap, on `stop` and on any error – and
it removes itself at the cap's time should the Mac be gone. What was spent is booked with the subconscious's pods."""
from __future__ import annotations

import argparse
import contextlib
import json
import math
import os
import shlex
import subprocess
import sys
import tempfile
import time

import i18n
import musicvideo
import subconscious_cloud as cloud

POD_NAME = "dream-video"
REMOTE_DIR = cloud.WORK + "/video"
MODEL = "ti2v-5b"                       # the card and the disk the clips' video model needs fit the painters too
POLL_S = 30
FETCH_S = 150                           # the last pictures and clips are fetched this long before the cap's margin
# estimated, not measured on a pod: seconds per picture and clip on an RTX 4090, the minutes before the first picture
# (the pod's start, Python, 65 GB of models at a good line)
EST = {"klein": 6.0, "sdxl": 14.0, "clip": 240.0, "clip_long": 510.0, "setup_min": 22.0}


def estimate(todo: dict, price: float | None = None) -> dict:
    """{"minutes", "usd", "stills", "clips"} for the jobs – a guess to name before the owner's word, not a promise."""
    price = price or cloud.PRICE[cloud.ranked(MODEL)[0]]
    secs = sum(EST[j["model"]] * j["variants"] for j in todo["stills"])
    secs += sum(EST["clip_long" if c["seconds"] > musicvideo.POD["long_s"] else "clip"] for c in todo["clips"])
    minutes = EST["setup_min"] + secs / 60
    return {"minutes": round(minutes), "usd": round(minutes / 60 * price, 2), "price_h": price,
            "stills": sum(j["variants"] for j in todo["stills"]), "clips": len(todo["clips"])}


class Remote(cloud.Remote):
    """The video's pod over SSH and rsync."""

    def start_video(self, until: float) -> None:
        self._ssh(f"""cd /opt/dream
nohup env DREAM_STATE_DIR={cloud.WORK}/state DREAM_CONFIG_DIR={cloud.WORK}/config DREAM_SAVE_DIR={cloud.WORK}/save \\
  HF_HUB_DISABLE_TELEMETRY=1 DO_NOT_TRACK=1 HF_XET_HIGH_PERFORMANCE=1 \\
  .venv/bin/python musicvideo.py pod {shlex.quote(REMOTE_DIR)} --until {int(until)} </dev/null >/var/log/musicvideo.log 2>&1 &
""", timeout=60)

    def video_progress(self) -> dict:
        out = self._ssh(f"cat {shlex.quote(REMOTE_DIR)}/progress.json 2>/dev/null || true", timeout=60)
        try:
            return json.loads(out) if out.strip() else {}
        except ValueError:
            return {}

    def alive(self) -> bool:
        return self._ssh("pgrep -f 'musicvideo.py pod' >/dev/null && echo yes || echo no", timeout=60).strip() == "yes"

    def last_words(self) -> str:
        return self._ssh("tail -n 3 /var/log/musicvideo.log 2>/dev/null || true", timeout=60).strip()[-300:]

    def fetch_video(self, dest: str) -> None:
        self._rsync("--exclude", "*.ckpt*", "--exclude", "*.tmp", f"{self.host}:{REMOTE_DIR}/stills",
                    f"{self.host}:{REMOTE_DIR}/clips", dest + "/")

    def send_picks(self, path: str) -> None:
        self._rsync(path, f"{self.host}:{REMOTE_DIR}/picks.json")


class Run:
    def __init__(self, P: dict, cap: float, pod=None, remote=None, clock=time.time, sleep=time.sleep):
        if not cap or cap <= 0:
            raise ValueError("cap")
        self.P, self.cap = P, float(cap)
        self.pod = pod or cloud.Pod(POD_NAME)
        self.remote = remote or Remote
        self.clock, self.sleep = clock, sleep
        self.paid, self.since, self.pid, self.price, self.gpu = 0.0, None, None, 0.0, ""

    def file(self, name: str) -> str:
        return musicvideo.work(self.P, name)

    def status(self, **kw) -> dict:
        st = {**(musicvideo._load(self.file("cloud.json")) or {}), **kw, "updated": round(self.clock(), 1)}
        musicvideo._save(self.file("cloud.json"), st)
        return st

    def spent(self) -> float:
        return self.paid + ((self.clock() - self.since) / 3600 * self.price if self.since is not None else 0.0)

    def a_pod(self) -> tuple:
        """Creates the pod on the cheapest free card and waits until it answers over SSH: (id, remote)."""
        m, pid = cloud.MODELS[MODEL], None
        for g in cloud.ranked(MODEL):
            try:
                pid = self.pod.create(cloud.gpu_of_name(g), m["disk"])
            except cloud.NoGPU:
                continue
            self.gpu, self.price, self.since, self.pid = g, cloud.PRICE[g], self.clock(), pid
            break
        if pid is None:
            raise cloud.NoGPU("no fitting card free in Europe")
        self.status(pod=pid, gpu=self.gpu)
        p, t = None, self.clock()
        while self.clock() - t < cloud.START_MIN * 60:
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
            if self.clock() - t > cloud.START_MIN * 60:
                raise RuntimeError("no SSH to the pod")
            self.sleep(10)
        return pid, remote

    def end(self, pid) -> bool:
        """Deletes the pod and checks it is gone (three tries)."""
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

    def left_s(self) -> float:
        """Seconds the pod may still work before it has to go (the cap, less the margin)."""
        return (self.cap - self.spent()) / max(self.price, 0.01) * 3600 - cloud.MARGIN_S

    def go(self, stop=None) -> dict:
        """The whole run. Whatever happens, the pod is deleted at the end."""
        stop = stop or (lambda: os.path.exists(self.file("cloud.stop")))
        with contextlib.suppress(OSError):
            os.remove(self.file("cloud.stop"))
        todo = musicvideo._load(self.file("jobs.json")) or {"stills": [], "clips": []}
        if not todo["stills"] and not todo["clips"]:
            return self.status(state="done", reason="empty", spent=0.0)
        self.status(state="starting", cap=self.cap, spent=0.0, reason=None, pod=None, pod_left=False, line=None,
                    stills=0, of=sum(j["variants"] for j in todo["stills"]), clips=0, of_clips=len(todo["clips"]),
                    started=round(self.clock(), 1))
        reason, prog, sheet_made, picks_sent = "done", {}, False, False
        starts = [j["id"] for j in todo["stills"] if j["variants"] == musicvideo.LIMITS["variants"]]
        try:
            if self.pod.find():
                raise RuntimeError("a video pod is there already")
            for attempt in range(cloud.CHECK_PODS):
                pid, remote = self.a_pod()
                self.status(state="checking")
                remote.prepare(int(max(60, (self.cap - self.spent()) / self.price * 3600)))
                line = remote.line_mb_s()
                self.status(line=line)
                if line >= cloud.MIN_MB_S:
                    break
                if not self.end(pid):
                    raise RuntimeError("a slow pod could not be deleted")
                self.paid, self.since, self.pid = self.spent(), None, None
                if attempt == cloud.CHECK_PODS - 1:
                    raise cloud.Slow(f"the pods' line is too slow ({line} MB/s, at least {cloud.MIN_MB_S:g})")
            self.status(state="setting up")
            remote.setup(MODEL)
            with tempfile.TemporaryDirectory() as root:                # only the jobs travel: text and numbers
                musicvideo._save(os.path.join(root, "video", "jobs.json"), todo)
                remote.upload(root)
            remote.start_video(self.clock() + self.left_s() - FETCH_S)
            self.status(state="working")
            quiet = 0
            while True:
                self.sleep(POLL_S)
                prog = remote.video_progress() or prog
                with contextlib.suppress(subprocess.SubprocessError, OSError):
                    remote.fetch_video(self.P["work"])
                if starts and not sheet_made and all(
                        os.path.isfile(self.file(os.path.join("stills", f"{s}-{v}.jpg")))
                        for s in starts for v in range(musicvideo.LIMITS["variants"])):
                    os.makedirs(self.file("sheets"), exist_ok=True)
                    for a in range(0, len(starts), 8):
                        musicvideo.sheet(self.P, starts[a:a + 8], musicvideo.LIMITS["variants"]).save(
                            self.file(os.path.join("sheets", f"clips-{a // 8 + 1:02d}.jpg")), quality=88)
                    sheet_made = True
                if not picks_sent and os.path.isfile(self.file("picks.json")) and prog.get("state") in ("stills", "picks"):
                    remote.send_picks(self.file("picks.json"))
                    picks_sent = True
                self.status(spent=round(self.spent(), 2), sheet=sheet_made, picks=picks_sent,
                            **{k: prog[k] for k in ("stills", "clips", "skipped", "error", "clip_s") if k in prog},
                            step=prog.get("state"))
                if prog.get("state") == "done":
                    break
                if stop():
                    reason = "stopped"
                    break
                if self.left_s() <= 0:
                    reason = "cap"
                    break
                quiet = 0 if remote.alive() else quiet + 1
                if quiet >= 3:                                      # the batch ended without saying so
                    reason = f"error: the batch stopped: {remote.last_words()}"[:300]
                    break
            with contextlib.suppress(subprocess.SubprocessError, OSError):
                remote.fetch_video(self.P["work"])
        except cloud.NoGPU as e:
            reason = f"nogpu: {e}"[:300]
        except cloud.Slow as e:
            reason = f"slow: {e}"[:300]
        except Exception as e:               # noqa: BLE001 - whatever it was, the pod goes and the status says why
            reason = f"error: {type(e).__name__}: {e}"[:300]
        finally:
            gone = self.end(self.pid)
            spent = round(self.spent(), 2)
            self.since = None
            self.paid = spent
            cloud.book(spent)
        return self.status(state="done", reason=reason, spent=spent, pod=None if gone else self.pid, pod_left=not gone,
                           ended=round(self.clock(), 1))


# ---------- the command ----------
def _say(text: str, **values) -> None:
    print(i18n.t(text, **values), flush=True)


def detach(argv: list, log_path: str) -> int:
    """The run goes on without the shell that started it (a session of its own; on a Mac it keeps it awake)."""
    os.makedirs(os.path.dirname(log_path), exist_ok=True)
    log = open(log_path, "a")
    cmd = [sys.executable, os.path.abspath(__file__), *argv, "--here"]
    if sys.platform == "darwin":
        cmd = ["caffeinate", "-i", *cmd]
    return subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=log, stderr=log, start_new_session=True).pid


def _status_lines(st: dict) -> None:
    _say("State: {state}{reason} – spent about {spent} $ of {cap} $.", state=st.get("state", "idle"),
         reason=f" ({st['reason']})" if st.get("reason") else "", spent=f"{st.get('spent', 0):.2f}", cap=f"{st.get('cap', 0):g}")
    if st.get("of") is not None:
        _say("Pictures {a} of {b}, clips {c} of {d}.", a=st.get("stills", 0), b=st.get("of", 0), c=st.get("clips", 0),
             d=st.get("of_clips", 0))
    if st.get("error"):
        _say("The pod said: {e}", e=st["error"])
    if st.get("pod_left"):
        _say("✖ The pod {pod} could not be deleted – delete it in the RunPod console, it costs money.", pod=st.get("pod"))


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    ap = argparse.ArgumentParser(prog="musicvideo_cloud.py", description="The music video's pictures and clips on a rented GPU.")
    ap.add_argument("cmd", choices=("plan", "run", "status", "stop"))
    ap.add_argument("--dir", required=True, help="the video's folder")
    ap.add_argument("--work", help="the work folder inside it")
    ap.add_argument("--cap", type=float, help="dollars this run may cost at most")
    ap.add_argument("--ok", action="store_true", help="the owner's word: start the pod")
    ap.add_argument("--here", action="store_true", help="stay in this shell instead of going on in the background")
    o = ap.parse_args(argv)
    P = musicvideo.project(o.dir, work=o.work)
    todo = musicvideo._load(musicvideo.work(P, "jobs.json"))
    if o.cmd == "status":
        _status_lines(musicvideo._load(musicvideo.work(P, "cloud.json")) or {"state": "idle"})
        return 0
    if o.cmd == "stop":
        open(musicvideo.work(P, "cloud.stop"), "w").close()
        _say("The run ends after its current check; the pod is deleted then.")
        return 0
    if not todo:
        _say("{file} is missing in the work folder – run the step before first.", file="jobs.json")
        return 1
    est = estimate(todo)
    _say("{stills} pictures and {clips} clips: about {min} minutes, about {usd} $ at {price} $ per hour (estimated, not measured).",
         stills=est["stills"], clips=est["clips"], min=est["minutes"], usd=f"{est['usd']:.2f}", price=f"{est['price_h']:g}")
    if o.cmd == "plan":
        if o.cap:
            _say("With a cap of {cap} $ the pod is gone after {min} minutes at the latest.", cap=f"{o.cap:g}",
                 min=math.floor(o.cap / est["price_h"] * 60))
        return 0
    if not o.cap or o.cap <= 0 or not o.ok:
        _say("A run needs --cap USD and --ok (the owner's word).")
        return 1
    if not o.here:
        pid = detach(argv, musicvideo.work(P, "cloud.log"))
        _say("The run goes on in the background (process {pid}); `status` says how far it is.", pid=pid)
        return 0
    st = Run(P, o.cap).go()
    _status_lines(st)
    return 0 if st.get("reason") == "done" and not st.get("pod_left") else 1


if __name__ == "__main__":
    sys.exit(main())
