"""#207: the language model – who writes Dream's words: the spoken wish rewritten into an English prompt
(`voice.to_english_prompt`), the AI playlist from a keyword (`playlists`), the words for "calm" and "wild"
(`voice.energy_words`).

- Claude first (`claude.ask`, the tier "words": Haiku, low effort), with the budget and the ledger of claude.py.
- Then the small local model through Ollama (`config.PROMPT_MODEL`, llama3.2:3b): when Claude cannot answer (switched
  off, not signed in, offline, the budget spent, a refusal) or the setting `words_local` ("Words only on this Mac") is
  on – then what was said or typed never goes to Claude.
- Ollama: if it does not answer, Dream starts `ollama serve` itself in the background, waits up to START_WAIT seconds
  and asks then. An Ollama that already runs (the app, another program) is left alone; Dream ends only the one it
  started, when Dream ends (`stop`). Every request asks Ollama to let the model go after KEEP_ALIVE without a request
  (2 minutes: warm for a few requests in a row, then the memory is the image models' again).
- Neither: None – the caller keeps today's way without a language model (the words as spoken, general words, "the
  language model did not answer").

`route` is what the panel and Dream Control show: which way answered last (claude, local, none) and how Ollama is
(`msg`, only to this Mac and Dream Control). Blocking – callers run it in an executor; nothing waits in the event
loop. The tests replace `spawn` and `find` (no real process, no network)."""
import atexit
import contextlib
import http.client
import json
import os
import shutil
import subprocess
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

import claude
import config
import hub
import outbox
import rights

KEEP_ALIVE = os.environ.get("DREAM_OLLAMA_KEEP_ALIVE") or "2m"   # Ollama's own format ("2m", "0", "-1")
START_WAIT = 15.0              # s: how long Dream waits for an `ollama serve` it started
RETRY = 30.0                   # s: after Ollama could not be had, it is not tried again before this (no start per request)
# where Ollama lives on a Mac besides the PATH (Homebrew on Apple Silicon and Intel, the app)
PLACES = ("/opt/homebrew/bin/ollama", "/usr/local/bin/ollama", "/Applications/Ollama.app/Contents/Resources/ollama")

WAYS = ("", "claude", "local", "none")
# how Ollama is: unknown (not asked yet), ready, starting (Dream started it and waits), noinstall, nomodel
# (`ollama pull` it), down (does not answer and could not be started)
OLLAMA = ("unknown", "ready", "starting", "noinstall", "nomodel", "down")

route: dict = {"way": "", "what": "", "why": "", "ollama": "unknown", "own": False, "t": 0.0}
_own: dict = {"proc": None, "retry": 0.0}
_start = threading.Lock()


# ---------- what the pages hear ----------
def msg() -> dict:
    return {"words": {**route, "local": bool(hub.state.get("words_local", False)), "model": config.PROMPT_MODEL}}


def tell() -> None:
    """To this Mac and Dream Control (a guest never hears it) – queued, safe from a worker thread."""
    text = json.dumps(msg(), ensure_ascii=False)
    for c in list(hub.clients):
        if rights.can(hub.roles.get(c), "control") and not rights.can(hub.roles.get(c), "eyes_only"):
            outbox.post(c, text)


def _say(**kw) -> None:
    if all(route.get(k) == v for k, v in kw.items()):
        return
    route.update(**kw)
    with contextlib.suppress(RuntimeError):    # outside the server nobody listens
        tell()


# ---------- Ollama ----------
def _local_host() -> tuple | None:
    """(host, port) of config.OLLAMA when it is this Mac – only such an Ollama is ever started by Dream."""
    u = urllib.parse.urlsplit(config.OLLAMA)
    if u.hostname in ("127.0.0.1", "localhost", "::1"):
        return u.hostname, u.port or 11434
    return None


def alive(timeout: float = 1.0) -> bool:
    try:
        with urllib.request.urlopen(config.OLLAMA + "/api/version", timeout=timeout) as r:
            return r.status == 200
    except (OSError, ValueError, http.client.HTTPException):   # also something else on the port that is not HTTP
        return False


def find() -> str | None:
    """The `ollama` program, or None when it is not installed."""
    return shutil.which("ollama") or next((p for p in PLACES if os.access(p, os.X_OK)), None)


def spawn(exe: str, host: str, port: int):
    """Starts `ollama serve` in the background, in a session of its own (a Ctrl-C in Dream's terminal reaches Dream,
    which ends it in `stop`); its output is not Dream's."""
    env = {**os.environ, "OLLAMA_HOST": f"[{host}]:{port}" if ":" in host else f"{host}:{port}"}
    return subprocess.Popen([exe, "serve"], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL, env=env, start_new_session=True)


def ensure() -> bool:
    """Whether Ollama answers – started by Dream if it does not and it is installed on this Mac."""
    if alive():
        return True
    if time.monotonic() < _own["retry"]:       # just failed: the words go on without, nothing is started again
        return False
    with _start:                               # two requests at once start one Ollama
        if alive():
            return True
        if time.monotonic() < _own["retry"]:
            return False
        where = _local_host()
        exe = find() if where else None
        if where and not exe:
            return _failed("noinstall")
        if not where:
            return _failed("down")
        proc = _own["proc"]
        if proc is None or proc.poll() is not None:
            try:
                proc = _own["proc"] = spawn(exe, *where)
            except OSError as e:
                print("Ollama could not be started:", repr(e)[:200], flush=True)
                return _failed("down")
            print("Ollama was not running – Dream started it (it ends with Dream).", flush=True)
        _say(ollama="starting", own=True)
        end = time.monotonic() + START_WAIT
        while time.monotonic() < end:
            if alive(0.5):
                _say(ollama="ready")
                return True
            if proc.poll() is not None:        # it ended at once (a port taken, a broken install)
                break
            time.sleep(0.25)
        return _failed("down")


def _failed(state: str) -> bool:
    _own["retry"] = time.monotonic() + RETRY
    _say(ollama=state)
    return False


def local(prompt: str, temperature: float, timeout: float) -> str | None:
    """One answer of the local model, or None (route["ollama"] says why)."""
    if not ensure():
        return None
    body = json.dumps({"model": config.PROMPT_MODEL, "stream": False, "keep_alive": KEEP_ALIVE,
                       "options": {"temperature": temperature}, "prompt": prompt}).encode()
    req = urllib.request.Request(config.OLLAMA + "/api/generate", data=body, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            text = str(json.load(r).get("response", "")).strip()
    except urllib.error.HTTPError as e:
        _say(ollama="nomodel" if e.code == 404 else "down")   # 404: the model is not pulled
        return None
    except Exception:  # noqa: BLE001 - a broken answer, a dropped connection: the words go on without
        _say(ollama="down")
        return None
    _say(ollama="ready")
    return text or None


def stop() -> None:
    """When Dream ends: the Ollama Dream started ends too (never one that ran before)."""
    proc, _own["proc"] = _own["proc"], None
    if proc is None or proc.poll() is not None:
        return
    proc.terminate()
    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        proc.kill()
    route.update(own=False)


atexit.register(stop)                          # also when Dream ends without the server's shutdown


# ---------- one request: Claude first, then the local model ----------
def ask(what: str, system: str, text: str, *, temperature: float = 0.5, max_tokens: int = 600,
        timeout: float = 40.0, declined=None, without: str = "") -> str | None:
    """The answer to `text` under the instruction `system`, from Claude or the local model – or None. `what` names
    the request in the ledger and on the panel (voice, playlist, energy). `declined(answer)`: Claude's answer is a
    refusal in words – the local model is asked instead. `without`: Claude has just failed for this (the Claude field's
    state) – only the local model is asked."""
    if hub.state.get("words_local", False):
        why = "local"                          # the owner's switch: what was said never leaves this Mac
    elif without:
        why = without
    else:
        out = claude.ask(what, "words", system, text, max_tokens=max_tokens, timeout=min(timeout, 20.0), cache=True)
        answer = (out or {}).get("text", "").strip()
        if answer and not (declined and declined(answer)):
            _say(way="claude", what=what, why="", t=round(time.time(), 1))
            return answer
        why = claude.status["st"] if out is None else "refused" if answer else "error"
    answer = local(system + "\n\n" + text, temperature, timeout)
    _say(way="local" if answer else "none", what=what, why=why, t=round(time.time(), 1))
    return answer


hub.on_change("words_local", lambda: tell())
