"""#342 A style LoRA of one's own: from 15–40 pictures (one's own, or drawn from a film by filmframes.py) to a LoRA
the dream interpreter can choose like the curated ones (styleloras.py, `own-<name>`).

  dream-subconscious lora new NAME --film FILE [--from 0:12:00 --to 0:18:30] [--count 30] [--trigger WORDS]
  dream-subconscious lora add NAME PICTURE…          pictures of one's own (copied without EXIF)
  dream-subconscious lora review NAME                the choice on a page of this Mac: click away, add spares,
                                                     correct the captions – saved with "Done"
  dream-subconscious lora caption NAME [--again] [--local]   Claude writes what each picture shows (never its style);
                                                     where Claude gives none, a picture model in Ollama on this Mac
  dream-subconscious lora plan NAME                  pictures, steps, minutes and dollars, the cap to name
  dream-subconscious lora train NAME --cap USD --ok  the training on a RunPod pod of its own ("dream-lora"), in
                                                     the background; only after the owner's yes with a cap
  dream-subconscious lora status [--json] | stop
  dream-subconscious lora try NAME [--looks ink,woodcut] [--prompt TEXT]   sample pictures on this Mac
  dream-subconscious lora list | remove NAME
  dream-subconscious lora show NAME | choose NAME < choice.json      for another page of this Mac (a planning board):
                                                     the set as JSON, the choice as JSON; most commands take --json

A set lives in the config folder (`lora-sets/<name>/`: set.json, pictures/, spare/, try/) – private, never in this
repository, and so does the film it came from (only its pictures are kept, never the film). The training pod gets
Dream's code and only the set's chosen pictures with their captions; it downloads SDXL itself, trains (lorafit.py)
and is deleted when it is done, at the cap, on stop and on any error – like the clip pod (subconscious_cloud.py,
whose provider and SSH it uses; the tests hand in fakes: no GPU, no money). The LoRA it brings back is put into
`styleloras.own_dir()` as `<name>.safetensors` with a `<name>.json` (trigger, strength, a few words for the
interpreter) – from then on a dream may choose it. A style taken from someone else's film is for private use only."""
from __future__ import annotations

import argparse
import contextlib
import html
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
import threading
import time

import filmframes
import i18n
import lorafit
import paths
import styleloras
import subconscious
import subconscious_cloud as sc

POD_NAME = "dream-lora"
DISK = 60                        # GB: Python, SDXL's weights (fp16), the set
SETUP_MIN = 15                   # minutes before the first step: pod, Python, SDXL's download, latents
STEP_S = 0.7                     # seconds a step on an RTX 4090 at 1024 px (estimate until the first real run)
CAPTION_BATCH = 6                # pictures Claude sees at once
MIN_PICTURES = 10
CAP_MARGIN = 1.5                 # the cap named: the estimate × this, at least 0.5 $
WORK = sc.WORK + "/lora"
NAME = styleloras.OWN_NAME


def _say(text: str, **values) -> None:
    print(i18n.t(text, **values), flush=True)


# ---------- the set ----------
def sets_dir() -> str:
    return os.path.join(paths.config_dir(), "subconscious", "lora-sets")


def set_dir(name: str) -> str:
    if not NAME.fullmatch(name or ""):
        raise ValueError("name")
    return os.path.join(sets_dir(), name.lower())


def load(name: str) -> dict:
    s = subconscious._read(os.path.join(set_dir(name), "set.json"), {})
    if not s.get("name"):
        raise KeyError(name)
    return s


def save(name: str, s: dict) -> None:
    os.makedirs(set_dir(name), mode=0o700, exist_ok=True)
    subconscious._write(os.path.join(set_dir(name), "set.json"), s)


def default_trigger(name: str) -> str:
    """A word of its own the LoRA learns to answer to (rare: not a style SDXL knows already)."""
    return f"{re.sub(r'[^a-z0-9]', '', name.lower()) or 'own'}_style"


def fresh(name: str, trigger: str = "") -> dict:
    try:
        return load(name)
    except KeyError:
        return {"name": name.lower(), "trigger": trigger or default_trigger(name), "looks": "", "pictures": [],
                "made": time.strftime("%Y-%m-%dT%H:%M:%S")}


def chosen(s: dict) -> list:
    return [p for p in s.get("pictures") or [] if p.get("on")]


def sets() -> list:
    try:
        names = sorted(os.listdir(sets_dir()))
    except OSError:
        return []
    out = []
    for n in names:
        with contextlib.suppress(KeyError, ValueError):
            out.append(load(n))
    return out


def from_film(name: str, video: str, start: float | None = None, end: float | None = None,
              count: int = filmframes.TARGET, trigger: str = "") -> dict:
    """The film's best pictures into the set (added to what it has); returns the judgement."""
    s = fresh(name, trigger)
    os.makedirs(set_dir(name), mode=0o700, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=set_dir(name)) as tmp:
        res = filmframes.from_film(video, tmp, start, end, count)
        have = {p["file"] for p in s["pictures"]}
        for kind, on in (("keep", True), ("spare", False)):
            sub = "pictures" if on else "spare"
            os.makedirs(os.path.join(set_dir(name), sub), mode=0o700, exist_ok=True)
            for f in res[kind]:
                rel, n = f"{sub}/{f}", 1
                while rel in have:                         # a second film: its own names
                    rel, n = f"{sub}/{os.path.splitext(f)[0]}-{n}.jpg", n + 1
                shutil.move(os.path.join(tmp, sub, f), os.path.join(set_dir(name), rel))
                s["pictures"].append({"file": rel, "on": on, "caption": ""})
                have.add(rel)
    s["source"] = "film"
    save(name, s)
    return res


def add_pictures(name: str, files: list, trigger: str = "") -> dict:
    """Pictures of one's own into the set (RGB JPEG, no EXIF); too small ones are left out."""
    from PIL import Image, ImageOps
    s = fresh(name, trigger)
    folder = os.path.join(set_dir(name), "pictures")
    os.makedirs(folder, mode=0o700, exist_ok=True)
    added, small, bad = 0, 0, 0
    n = len(s["pictures"])
    for f in files:
        try:
            with Image.open(f) as im:
                im = ImageOps.exif_transpose(im).convert("RGB")
        except (OSError, ValueError):
            bad += 1
            continue
        if not filmframes.big_enough(im.size):
            small += 1
            continue
        n += 1
        rel = f"pictures/p{n:04d}.jpg"
        im.save(os.path.join(set_dir(name), rel), "JPEG", quality=95)   # a new file: no EXIF goes along
        s["pictures"].append({"file": rel, "on": True, "caption": ""})
        added += 1
    s.setdefault("source", "pictures")
    save(name, s)
    return {"added": added, "small": small, "bad": bad}


def apply_review(s: dict, answer: dict) -> dict:
    """What the review page sends ({"on": [file], "captions": {file: text}, "looks": text}) into the set – only files
    the set has."""
    files = {p["file"] for p in s["pictures"]}
    on = {f for f in answer.get("on") or [] if f in files}
    caps = answer.get("captions") or {}
    for p in s["pictures"]:
        p["on"] = p["file"] in on
        if isinstance(caps.get(p["file"]), str):
            p["caption"] = caps[p["file"]].strip()[:300]
    if isinstance(answer.get("looks"), str):
        s["looks"] = answer["looks"].strip()[:160]
    return s


def train_items(s: dict) -> list:
    """What the trainer learns: each chosen picture with its caption after the trigger words."""
    return [{"file": p["file"], "caption": ", ".join(x for x in (s["trigger"], p.get("caption", "")) if x)}
            for p in chosen(s)]


# ---------- captions ----------
CAPTION_SYSTEM = """You describe pictures for training a style LoRA (an image model learns the shared image language from
them, the captions name everything else). For every picture write one line of at most 25 words: what is shown, where,
the composition and the light. Never name the style, the medium, the colours' character, a film, an artist, a brand
or a real person's name – say "a man", "a woman". Also give, once for all pictures, a few words (at most 12) on the
image language they share, for choosing the style later."""
CAPTION_SCHEMA = {"type": "object", "properties": {
    "captions": {"type": "array", "items": {"type": "string"}},
    "looks": {"type": "string"}}, "required": ["captions", "looks"], "additionalProperties": False}


LOCAL_MODEL = os.environ.get("DREAM_CAPTION_MODEL", "qwen3-vl:8b")   # an Ollama model that sees pictures
LOCAL_SYSTEM = ("Describe the picture in one line of at most 25 words for training an image model: what is shown, "
                "where, the composition and the light. Never name the style, the medium, a film, an artist or a "
                "person's name. Only the line, nothing else.")
DECLINED = re.compile(r"^\s*(i can(no|')t|i('m| am) (sorry|unable|not able)|sorry|i won'?t|as an ai)", re.I)


def clean_caption(text) -> str:
    """One line of a caption, or "" for nothing usable (empty, a refusal)."""
    if not isinstance(text, str):
        return ""
    line = " ".join(text.replace("\n", " ").split()).strip().strip('"')[:300]
    return "" if not line or DECLINED.search(line) else line


def ollama_caption(jpeg: bytes, model: str = LOCAL_MODEL, timeout: float = 180.0) -> str:
    """The caption from a picture model in Ollama on this Mac – nothing leaves it. "" when there is none."""
    import base64
    import urllib.request

    import config
    body = json.dumps({"model": model, "stream": False, "think": False, "keep_alive": "2m",
                       "options": {"temperature": 0.3},
                       "messages": [{"role": "system", "content": LOCAL_SYSTEM},
                                    {"role": "user", "content": "The picture:",
                                     "images": [base64.b64encode(jpeg).decode()]}]}).encode()
    try:
        req = urllib.request.Request(config.OLLAMA + "/api/chat", data=body, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return clean_caption((json.load(r).get("message") or {}).get("content", ""))
    except (OSError, ValueError):
        return ""


def caption(name: str, again: bool = False, ask=None, local=None, only_local: bool = False) -> dict:
    """The captions of the chosen pictures still without one (all with `again`): Claude first, from small pictures;
    a picture Claude gives none for (no Claude, a refusal, an empty line) is described by the picture model in
    Ollama on this Mac (`local`), and with `only_local` no picture leaves the Mac. Without either the picture keeps
    none: the trigger words alone carry it."""
    from PIL import Image

    import interpreter
    local = local or ollama_caption
    if ask is None and not only_local:
        import claude
        ask = claude.ask
        pic = claude.Picture
    else:
        pic = lambda b: b                                    # noqa: E731 – the tests' stand-in sees the bytes
    s = load(name)
    todo = [p for p in chosen(s) if again or not p.get("caption")]
    done = by_local = 0
    for i in range(0, len(todo), CAPTION_BATCH):
        part = todo[i:i + CAPTION_BATCH]
        small = []
        for p in part:
            with Image.open(os.path.join(set_dir(name), p["file"])) as im:
                small.append(interpreter.small_jpeg(im, 512))
        caps = []
        if not only_local:
            content = []
            for k, b in enumerate(small):
                content += [f"Picture {k + 1}:", pic(b)]
            out = ask("subconscious", "write", CAPTION_SYSTEM, content, schema=CAPTION_SCHEMA, max_tokens=1500,
                      timeout=120.0)
            data = (out or {}).get("data") or {}
            caps = data.get("captions") or []
            if not s.get("looks") and clean_caption(data.get("looks")):
                s["looks"] = clean_caption(data["looks"])[:160]
        for k, p in enumerate(part):
            c = clean_caption(caps[k]) if k < len(caps) else ""
            if not c:
                c = local(small[k])
                by_local += bool(c)
            if c:
                p["caption"] = c
                done += 1
        save(name, s)
    return {"captions": done, "of": len(todo), "local": by_local}


# ---------- the review page (this Mac only) ----------
PAGE = """<!doctype html><html><head><meta charset="utf-8"><title>{title}</title><style>
body{{margin:0;background:#101014;color:#e8e4da;font:15px/1.4 -apple-system,system-ui,sans-serif}}
header{{position:sticky;top:0;background:#101014ee;padding:14px 20px;display:flex;gap:16px;align-items:center;z-index:2}}
h1{{font-size:18px;margin:0;font-weight:600}} .n{{opacity:.75}} input.looks{{flex:1;background:#1c1c22;color:inherit;border:1px solid #333;padding:6px 8px;border-radius:6px}}
button{{background:#d8b45a;color:#101014;border:0;border-radius:6px;padding:8px 18px;font-weight:600;cursor:pointer}}
button:hover{{filter:brightness(1.1)}} button:active{{transform:translateY(1px)}}
main{{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px;padding:16px 20px}}
h2{{grid-column:1/-1;font-size:15px;margin:18px 0 0;opacity:.8}}
.t{{background:#1c1c22;border-radius:8px;overflow:hidden;border:2px solid #d8b45a;transition:opacity .15s}}
.t.off{{opacity:.35;border-color:transparent}} .t:hover{{opacity:1}}
.t img{{width:100%;aspect-ratio:16/9;object-fit:cover;display:block;cursor:pointer}}
.t textarea{{width:100%;box-sizing:border-box;background:transparent;color:inherit;border:0;padding:6px 8px;font-family:inherit;font-size:13px;line-height:1.3;resize:vertical;min-height:44px}}
.done{{padding:40px;font-size:18px}}
</style></head><body><header><h1>{title}</h1><span class="n" id="n"></span>
<input class="looks" id="looks" placeholder="{looks_ph}" title="{looks_ph}" value="{looks}"><button id="save">{done}</button></header>
<main id="grid"></main><script>
const KEY={key}, PICS={pics}, T={texts};
const grid=document.getElementById('grid'), n=document.getElementById('n');
function count(){{n.textContent=T.count.replace('{{n}}',document.querySelectorAll('.t:not(.off)').length);}}
function tile(p){{const d=document.createElement('div');d.className='t'+(p.on?'':' off');d.dataset.file=p.file;
 const im=document.createElement('img');im.src='/pic/'+encodeURIComponent(p.file)+'?k='+KEY;im.title=T.toggle;im.loading='lazy';
 im.onclick=()=>{{d.classList.toggle('off');count();}};
 const c=document.createElement('textarea');c.value=p.caption||'';c.placeholder=T.caption;d.append(im,c);return d;}}
for(const [head,list] of [[T.chosen,PICS.filter(p=>!p.spare)],[T.spares,PICS.filter(p=>p.spare)]]){{
 if(!list.length)continue;const h=document.createElement('h2');h.textContent=head;grid.append(h);list.forEach(p=>grid.append(tile(p)));}}
count();
document.getElementById('save').onclick=async()=>{{
 const on=[...document.querySelectorAll('.t:not(.off)')].map(d=>d.dataset.file);
 const captions={{}};document.querySelectorAll('.t').forEach(d=>captions[d.dataset.file]=d.querySelector('textarea').value);
 const r=await fetch('/save?k='+KEY,{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify({{on,captions,looks:document.getElementById('looks').value}})}});
 document.body.innerHTML='<div class="done">'+(r.ok?T.saved:T.failed)+'</div>';}};
</script></body></html>"""


def page(s: dict, key: str) -> str:
    texts = {"count": i18n.t("{n} pictures chosen"), "toggle": i18n.t("Click: in or out of the training"),
             "caption": i18n.t("What the picture shows (not its style)"), "chosen": i18n.t("Chosen"),
             "spares": i18n.t("Spares – click one to take it"),
             "saved": i18n.t("Saved. You can close this page."), "failed": i18n.t("Not saved – try again.")}
    pics = [{"file": p["file"], "on": bool(p.get("on")), "caption": p.get("caption", ""),
             "spare": p["file"].startswith("spare/")} for p in s["pictures"]]
    return PAGE.format(title=html.escape(i18n.t("Style LoRA {name}: the pictures", name=s["name"])),
                       looks_ph=html.escape(i18n.t("A few words on the image language (for the dream interpreter)")),
                       looks=html.escape(s.get("looks", "")), done=html.escape(i18n.t("Done")),
                       key=json.dumps(key), pics=json.dumps(pics).replace("</", "<\\/"),
                       texts=json.dumps(texts).replace("</", "<\\/"))


def server(name: str):
    """The review page's server on 127.0.0.1 (a free port, a key of its own in every request); returns
    (httpd, url, finished-event). Serves only the set's own pictures."""
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    from urllib.parse import parse_qs, unquote, urlparse
    key = secrets.token_urlsafe(16)
    done = threading.Event()
    root = set_dir(name)

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):                          # nothing of it in a log
            pass

        def _ok(self) -> bool:
            return parse_qs(urlparse(self.path).query).get("k") == [key]

        def _send(self, code, body=b"", kind="text/plain"):
            self.send_response(code)
            self.send_header("Content-Type", kind)
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            u = urlparse(self.path)
            if not self._ok():
                return self._send(403)
            if u.path == "/":
                return self._send(200, page(load(name), key).encode(), "text/html; charset=utf-8")
            if u.path.startswith("/pic/"):
                asked = unquote(u.path[5:])
                # the set's own entry, never the asked text, makes the path – and it must stay inside the set
                files = {p["file"]: p["file"] for p in load(name)["pictures"]
                         if re.fullmatch(r"(pictures|spare)/[\w-]+\.jpg", p["file"])}
                rel = files.get(asked)
                if rel is None:
                    return self._send(404)
                path = os.path.realpath(os.path.join(root, rel))
                if not path.startswith(os.path.realpath(root) + os.sep) or not os.path.isfile(path):
                    return self._send(404)
                with open(path, "rb") as f:
                    return self._send(200, f.read(), "image/jpeg")
            return self._send(404)

        def do_POST(self):
            if urlparse(self.path).path != "/save" or not self._ok():
                return self._send(403)
            try:
                n = int(self.headers.get("Content-Length") or 0)
                answer = json.loads(self.rfile.read(min(n, 2_000_000)) or b"{}")
                if not isinstance(answer, dict):
                    raise ValueError
            except ValueError:
                return self._send(400)
            save(name, apply_review(load(name), answer))
            self._send(200, b"ok")
            done.set()

    httpd = ThreadingHTTPServer(("127.0.0.1", 0), H)
    return httpd, f"http://127.0.0.1:{httpd.server_address[1]}/?k={key}", done


def review(name: str, wait_s: float = 3600, open_page=True) -> bool:
    """Opens the page in the browser and waits until "Done" (or an hour); True when saved."""
    load(name)
    httpd, url, done = server(name)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    try:
        if open_page:
            if sys.platform == "darwin":
                subprocess.run(["open", url], check=False)
            else:
                import webbrowser
                webbrowser.open(url)
        _say("The pictures are open in the browser: {url} – \"Done\" saves the choice.", url=url)
        return done.wait(wait_s)
    finally:
        httpd.shutdown()
        httpd.server_close()


# ---------- what it costs ----------
def plan(name: str, steps: int | None = None) -> dict:
    s = load(name)
    n = len(chosen(s))
    steps = int(steps or lorafit.steps_for(n))
    gpu = sc.ranked("ti2v-5b")[0]
    minutes = SETUP_MIN + steps * STEP_S / sc.GPU_SPEED[gpu] / 60
    cost = minutes / 60 * sc.PRICE[gpu]
    return {"name": s["name"], "pictures": n, "captions": sum(1 for p in chosen(s) if p.get("caption")),
            "steps": steps, "gpu": gpu, "price_h": sc.PRICE[gpu], "minutes": round(minutes),
            "cost": round(cost, 2), "cap": round(max(0.5, cost * CAP_MARGIN), 1), "trigger": s["trigger"],
            "enough": n >= MIN_PICTURES}


# ---------- the training run ----------
def _file(name: str) -> str:
    return os.path.join(sc.folder(), name)


def _status(**kw) -> dict:
    os.makedirs(sc.folder(), mode=0o700, exist_ok=True)
    st = {**subconscious._read(_file("lora-status.json"), {}), **kw, "updated": round(time.time(), 1)}
    subconscious._write(_file("lora-status.json"), st)
    return st


def status() -> dict:
    return subconscious._read(_file("lora-status.json"), {})


def under_way(st: dict | None = None) -> bool:
    st = status() if st is None else st
    return st.get("state") not in (None, "done") and sc._alive(st.get("pid"))


class Remote(sc.Remote):
    """The training pod: the clip pod's way there (SSH, rsync, Python), and the training's own steps."""

    def upload_set(self, local: str) -> None:
        self._ssh(f"mkdir -p {WORK} && chmod 700 {WORK}", timeout=60)
        self._rsync(local + "/", f"{self.host}:{WORK}/set/")

    def start_train(self, steps: int) -> None:
        self._ssh(f"""cd /opt/dream
nohup env HF_HUB_DISABLE_TELEMETRY=1 DO_NOT_TRACK=1 HF_XET_HIGH_PERFORMANCE=1 \\
  .venv/bin/python lorafit.py {WORK}/set {WORK}/out --steps {int(steps)} </dev/null >/var/log/lorafit.log 2>&1 &
""", timeout=60)

    def train_progress(self) -> dict:
        out = self._ssh(f"cat {WORK}/out/progress.json 2>/dev/null || true", timeout=60)
        try:
            return json.loads(out) if out.strip() else {}
        except ValueError:
            return {}

    def stop_train(self) -> None:
        self._ssh(f"mkdir -p {WORK}/out && touch {WORK}/out/stop", timeout=60)

    def fetch_lora(self, dest: str) -> None:
        self._rsync(f"{self.host}:{WORK}/out/lora.safetensors", dest)


class Train:
    """One training: a pod on the cheapest free card, the set up, lorafit.py, the LoRA back, the pod gone."""
    POLL_S = 30
    STOP_WAIT_S = 300                 # how long a stopped training may take to save what it has

    def __init__(self, name: str, cap: float, pod=None, remote=None, clock=time.time, sleep=time.sleep):
        if not cap or cap <= 0:
            raise ValueError("cap")
        self.name, self.cap = name, float(cap)
        self.pod = pod or sc.Pod(POD_NAME)
        self.remote = remote or Remote
        self.clock, self.sleep = clock, sleep
        self.since, self.pid, self.price, self.paid = None, None, 0.0, 0.0

    def spent(self) -> float:
        return self.paid + ((self.clock() - self.since) / 3600 * self.price if self.since is not None else 0.0)

    def a_pod(self):
        for g in sc.ranked("ti2v-5b"):
            try:
                pid = self.pod.create(sc.gpu_of_name(g), DISK)
            except sc.NoGPU:
                continue
            self.pid, self.gpu, self.price, self.since = pid, g, sc.PRICE[g], self.clock()
            _status(pod=pid, gpu=g)
            break
        else:
            raise sc.NoGPU(f"none of {', '.join(sc.ranked('ti2v-5b'))} free in Europe")
        t = self.clock()
        while True:
            p = self.pod.find()
            if p and p["status"] == "RUNNING" and p["host"] not in ("", "-") and p["port"]:
                break
            if self.clock() - t > sc.START_MIN * 60:
                raise RuntimeError("the pod did not start")
            self.sleep(10)
        self.price = p["price_h"] or self.price
        remote = self.remote(self.pid, p["host"], p["port"])
        while not remote.reachable():
            if self.clock() - t > sc.START_MIN * 60:
                raise RuntimeError("no SSH to the pod")
            self.sleep(10)
        return remote

    def end(self) -> bool:
        if self.pid is None:
            return True
        for _ in range(3):
            with contextlib.suppress(Exception):
                self.pod.delete(self.pid)
            with contextlib.suppress(Exception):
                if self.pod.find() is None:
                    return True
            self.sleep(10)
        return False

    def go(self, stop=lambda: os.path.exists(_file("lora-stop"))) -> dict:
        with contextlib.suppress(OSError):
            os.remove(_file("lora-stop"))
        s = load(self.name)
        items = train_items(s)
        p = plan(self.name)
        _status(state="starting", name=s["name"], cap=self.cap, steps=p["steps"], step=0, spent=0.0, reason=None,
                pod=None, started=round(self.clock(), 1), installed=None)
        reason, got = "done", None
        try:
            if len(items) < MIN_PICTURES:
                raise ValueError(f"only {len(items)} pictures (at least {MIN_PICTURES})")
            if self.pod.find():
                raise RuntimeError("a training pod is there already")
            remote = self.a_pod()
            _status(state="checking")
            remote.prepare(int(max(60, (self.cap - self.spent()) / self.price * 3600)))
            line = remote.line_mb_s()
            _status(line=line)
            if line < sc.MIN_MB_S:
                raise sc.Slow(f"the pod's line is too slow ({line} MB/s, at least {sc.MIN_MB_S:g})")
            _status(state="setting up")
            remote.setup("lora")
            with tempfile.TemporaryDirectory() as root:          # only the chosen pictures and their captions
                for it in items:
                    dst = os.path.join(root, it["file"])
                    os.makedirs(os.path.dirname(dst), exist_ok=True)
                    shutil.copyfile(os.path.join(set_dir(self.name), it["file"]), dst)
                subconscious._write(os.path.join(root, "train.json"), {"pictures": items})
                remote.upload_set(root)
            remote.start_train(p["steps"])
            _status(state="training")
            stopping = None
            while True:
                prog = remote.train_progress()
                spent = self.spent()
                _status(step=prog.get("step", 0), loss=prog.get("loss"), spent=round(spent, 2))
                if prog.get("state") == "failed":
                    raise RuntimeError(prog.get("error") or "the training failed")
                if prog.get("state") == "done":
                    if prog.get("stopped"):
                        reason = reason if reason != "done" else "stopped"
                    break
                if stopping is None and (stop() or spent >= self.cap - self.price * (sc.MARGIN_S + self.STOP_WAIT_S) / 3600):
                    reason = "stopped" if stop() else "cap"
                    remote.stop_train()                       # it saves what it has learnt so far
                    stopping = self.clock()
                if stopping is not None and self.clock() - stopping > self.STOP_WAIT_S:
                    raise RuntimeError("the training did not stop in time")
                self.sleep(self.POLL_S)
            with tempfile.TemporaryDirectory() as tmp:
                remote.fetch_lora(os.path.join(tmp, "lora.safetensors"))
                got = install(self.name, os.path.join(tmp, "lora.safetensors"))
        except sc.NoGPU as e:
            reason = f"nogpu: {e}"[:300]
        except sc.Slow as e:
            reason = f"slow: {e}"[:300]
        except Exception as e:                # noqa: BLE001 – whatever it was, the pod goes and the status says why
            reason = f"error: {type(e).__name__}: {e}"[:300]
        finally:
            gone = self.end()
            spent = round(self.spent(), 2)
            sc.book(spent)
        return _status(state="done", reason=reason, spent=spent, installed=got, pod=None if gone else self.pid,
                       pod_left=not gone, ended=round(self.clock(), 1))


def install(name: str, file: str) -> str:
    """The trained LoRA into the owner's own LoRAs (an earlier one of the name kept in the set as previous)."""
    s = load(name)
    os.makedirs(styleloras.own_dir(), mode=0o700, exist_ok=True)
    dst = os.path.join(styleloras.own_dir(), s["name"] + ".safetensors")
    if os.path.isfile(dst):
        shutil.move(dst, os.path.join(set_dir(name), "previous.safetensors"))
    shutil.copyfile(file, dst)
    subconscious._write(os.path.join(styleloras.own_dir(), s["name"] + ".json"),
                        {"trigger": s["trigger"], "strength": styleloras.OWN_STRENGTH,
                         "looks": s.get("looks") or f"the owner's own style {s['name']}"})
    s["trained"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    save(name, s)
    return "own-" + s["name"]


# ---------- sample pictures on this Mac ----------
TRY_PROMPT = "a lighthouse on a cliff above a stormy sea at dusk, a figure walking along the path, birds in the wind"


def try_looks(name: str, looks: list | None = None, prompt: str = TRY_PROMPT, seed: int = 342,
              painter=None) -> list:
    """One picture per look with the LoRA (and one without it in the first look, to compare) into the set's try/."""
    import interpreter
    key = "own-" + load(name)["name"]
    entry = styleloras.own().get(key)
    if not entry:
        raise KeyError(key)
    if painter is None:
        import render
        painter = render.make_still
    looks = looks or ["painted", "ink", "woodcut", "gouache"]
    lora = {"key": key, "path": entry["path"], "strength": entry["strength"], "trigger": entry["trigger"]}
    out_dir = os.path.join(set_dir(name), "try")
    os.makedirs(out_dir, mode=0o700, exist_ok=True)
    made = []
    for i, lk in enumerate(looks):
        for with_lora in ((True, False) if i == 0 else (True,)):
            img = painter(prompt, seed, look=interpreter.still_words(lk), lora=dict(lora) if with_lora else None)
            path = os.path.join(out_dir, f"{lk}{'' if with_lora else '-without'}.jpg")
            img.convert("RGB").save(path, "JPEG", quality=90)
            made.append(path)
    return made


# ---------- the command ----------
def seconds(text: str | None) -> float | None:
    """'0:12:30', '12:30' or '750' as seconds."""
    if not text:
        return None
    parts = [float(x) for x in text.split(":")]
    if len(parts) > 3 or any(x < 0 for x in parts):
        raise ValueError("time")
    out = 0.0
    for x in parts:
        out = out * 60 + x
    return out


def detach(argv: list) -> int:
    os.makedirs(sc.folder(), mode=0o700, exist_ok=True)
    log = open(_file("lora.log"), "a")
    cmd = [sys.executable, os.path.abspath(__file__), *argv, "--here"]
    if sys.platform == "darwin":
        cmd = ["caffeinate", "-i", *cmd]
    return subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=log, stderr=log, start_new_session=True).pid


def _plan_lines(p: dict) -> None:
    _say("Style LoRA {name}: {n} pictures ({c} with a caption), {steps} steps on {gpu} ({price} $/h): about {min} min and {cost} $; name a cap of {cap} $.",
         name=p["name"], n=p["pictures"], c=p["captions"], steps=p["steps"],
         gpu=p["gpu"], price=p["price_h"], min=p["minutes"], cost=p["cost"], cap=p["cap"])
    if not p["enough"]:
        _say("At least {n} pictures are needed.", n=MIN_PICTURES)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="dream-subconscious lora", description="A style LoRA of one's own (#342).")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("new", help="a set from a film: its best pictures")
    p.add_argument("name")
    p.add_argument("--film", required=True)
    p.add_argument("--from", dest="start", default=None, help="where the scene begins (0:12:00)")
    p.add_argument("--to", dest="end", default=None, help="where it ends")
    p.add_argument("--count", type=int, default=filmframes.TARGET, help="pictures kept (20–40)")
    p.add_argument("--trigger", default="", help="the words the LoRA answers to (default NAME_style)")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("add", help="pictures of one's own into a set")
    p.add_argument("name")
    p.add_argument("files", nargs="+")
    p.add_argument("--trigger", default="")
    p.add_argument("--json", action="store_true")
    sub.add_parser("review", help="the choice on a page of this Mac").add_argument("name")
    p = sub.add_parser("show", help="a set as JSON (its folder, pictures, captions) – for another page of this Mac")
    p.add_argument("name")
    sub.add_parser("choose", help="the choice as JSON on stdin ({on, captions, looks}) – what the review page saves"
                   ).add_argument("name")
    p = sub.add_parser("caption", help="Claude writes what each picture shows (Ollama on this Mac where it does not)")
    p.add_argument("name")
    p.add_argument("--again", action="store_true")
    p.add_argument("--local", action="store_true", help="only the picture model in Ollama: no picture leaves this Mac")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("plan")
    p.add_argument("name")
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("train", help="the training on RunPod (only with --cap and --ok)")
    p.add_argument("name")
    p.add_argument("--cap", type=float, default=None)
    p.add_argument("--ok", action="store_true", help="the owner said yes to this plan, in words")
    p.add_argument("--here", action="store_true", help=argparse.SUPPRESS)
    sub.add_parser("status").add_argument("--json", action="store_true")
    sub.add_parser("stop")
    p = sub.add_parser("try", help="sample pictures with the trained LoRA on this Mac")
    p.add_argument("name")
    p.add_argument("--looks", default="", help="looks, comma-separated (default painted,ink,woodcut,gouache)")
    p.add_argument("--prompt", default=TRY_PROMPT)
    p.add_argument("--json", action="store_true")
    sub.add_parser("list").add_argument("--json", action="store_true")
    sub.add_parser("remove").add_argument("name")
    o = ap.parse_args(argv)
    name = getattr(o, "name", None)
    if name is not None and not NAME.fullmatch(name):
        _say("A name of letters, digits, - and _ (at most 40).")
        return 2
    if o.cmd == "new":
        if not filmframes.have_ffmpeg():
            _say("ffmpeg is needed (brew install ffmpeg).")
            return 2
        if not os.path.isfile(o.film):
            _say("No such film.")
            return 2
        res = from_film(name, o.film, seconds(o.start), seconds(o.end), o.count, o.trigger)
        if o.json:
            print(json.dumps(res, indent=1))
            return 0 if res["keep"] else 1
        w = res["why"]
        _say("{n} pictures chosen of {c} ({spare} spares). Left out: {black} black, {flat} fades, {blur} blurred, {sub} with subtitles, {small} too small, {double} doubles.",
             n=len(res["keep"]), c=res["candidates"],
             spare=len(res["spare"]), black=w["black"], flat=w["flat"], blur=w["blurred"], sub=w["subtitles"],
             small=w["small"], double=w["double"])
        if res["logo"]:
            _say("A logo in a corner was cut off.")
        if any(res["bars"]):
            _say("The black bars were cut off.")
        _say("Next: dream-subconscious lora review {name} (the choice), then lora caption {name}.", name=name)
        return 0 if res["keep"] else 1
    if o.cmd == "add":
        r = add_pictures(name, o.files, o.trigger)
        if o.json:
            print(json.dumps(r))
            return 0 if r["added"] else 1
        _say("{n} pictures added ({small} too small, {bad} unreadable).", n=r["added"], small=r["small"], bad=r["bad"])
        return 0 if r["added"] else 1
    if o.cmd == "list":
        if o.json:
            print(json.dumps([{"name": s["name"], "pictures": len(chosen(s)), "trigger": s["trigger"],
                               "trained": s.get("trained"), "looks": s.get("looks", ""),
                               "lora": "own-" + s["name"] if s.get("trained") else None} for s in sets()], indent=1))
            return 0
        for s in sets():
            print(f"{s['name']:<20} {len(chosen(s)):>3}  {s['trigger']:<24} {s.get('trained') or '–'}  {s.get('looks', '')}")
        return 0
    if o.cmd == "status":
        st = status()
        if o.json:
            print(json.dumps(st, indent=1))
        else:
            _say("Training: {state} – step {step} of {steps}, {spent} $ of {cap} $.", state=st.get("state", "idle"),
                 step=st.get("step", 0), steps=st.get("steps", 0), spent=st.get("spent", 0), cap=st.get("cap", 0))
            if st.get("reason") and st.get("reason") != "done":
                print(st["reason"])
            if st.get("installed"):
                _say("Installed as {key}: the dream interpreter may choose it now.", key=st["installed"])
            if st.get("pod_left"):
                _say("The pod {pod} could not be deleted – delete it in the RunPod console now.", pod=st.get("pod"))
        return 0
    if o.cmd == "stop":
        os.makedirs(sc.folder(), mode=0o700, exist_ok=True)
        open(_file("lora-stop"), "w").close()
        _say("The training stops and keeps what it has learnt; the pod is deleted.")
        return 0
    try:
        load(name)
    except KeyError:
        _say("No such set (dream-subconscious lora list).")
        return 2
    if o.cmd == "review":
        return 0 if review(name) else 1
    if o.cmd == "show":
        print(json.dumps({**load(name), "folder": set_dir(name)}, indent=1))
        return 0
    if o.cmd == "choose":
        try:
            answer = json.loads(sys.stdin.read() or "{}")
            if not isinstance(answer, dict):
                raise ValueError
        except ValueError:
            _say("The choice must be one JSON object.")
            return 2
        save(name, apply_review(load(name), answer))
        return 0
    if o.cmd == "caption":
        r = caption(name, o.again, only_local=o.local)
        if o.json:
            print(json.dumps(r))
            return 0
        _say("{n} of {m} captions written ({k} of them on this Mac).", n=r["captions"], m=r["of"], k=r["local"])
        return 0
    if o.cmd == "plan":
        p = plan(name)
        print(json.dumps(p, indent=1)) if o.json else _plan_lines(p)
        return 0
    if o.cmd == "train":
        p = plan(name)
        if not p["enough"]:
            _plan_lines(p)
            return 2
        if not o.ok or not o.cap:
            _plan_lines(p)
            _say("Starts only with --cap and --ok, after the owner said yes to this plan.")
            return 2
        if not o.here:
            if under_way():
                _say("A training is under way already (dream-subconscious lora status).")
                return 2
            _status(state="starting", name=name, cap=o.cap, reason=None, pid=None)
            _status(pid=detach(["train", name, "--cap", str(o.cap), "--ok"]))
            _say("The training works in the background (dream-subconscious lora status).")
            return 0
        st = Train(name, o.cap).go()
        return 0 if st["reason"] == "done" and not st.get("pod_left") else 1
    if o.cmd == "try":
        try:
            made = try_looks(name, [x for x in o.looks.split(",") if x] or None, o.prompt)
        except KeyError:
            _say("Not trained yet (dream-subconscious lora train).")
            return 2
        if o.json:
            print(json.dumps(made))
            return 0
        for m in made:
            print(m)
        return 0
    if o.cmd == "remove":
        shutil.rmtree(set_dir(name), ignore_errors=True)
        _say("The set is gone; a trained LoRA stays in the LoRA folder.")
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
