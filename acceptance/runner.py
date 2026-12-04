"""The guided acceptance (#315): `./acceptance/run 282 [279 …]` leads the owner through each story's flow
(acceptance/flows/<story>.json) in a small window beside Dream – the Presenter – applies every step's settings to the running
Dream over its control line (acceptance/link.py), frames what is new in a screenshot (acceptance/shot.py), keeps the
owner's verdicts and notes, and at the end – also on Ctrl-C or when the window is closed – brings Dream's settings
back to how they were (acceptance/flow.py `restore`) and writes the result into Dream's state folder.

  ./acceptance/run 282 279      the acceptance of these stories, one after the other
  ./acceptance/run --list       the stories that have a flow
  ./acceptance/run --restore    only bring back the settings an acceptance that was cut off left behind
  --no-window                   opens no window (prints the Presenter's address)

Nothing of Dream is changed for it: the runner is a client like the panel. Dream's port: DREAM_PORT (default 7860)."""
import argparse
import asyncio
import contextlib
import datetime
import json
import os
import re
import secrets
import shutil
import signal
import subprocess
import sys
import tempfile
import urllib.request
import webbrowser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import i18n  # noqa: E402 – Dream's own translations and folders, from the checkout the runner is in
import paths  # noqa: E402
from acceptance import flow as fl  # noqa: E402
from acceptance import shot  # noqa: E402
from acceptance.link import DreamLink  # noqa: E402

from websockets.asyncio.server import serve  # noqa: E402
from websockets.exceptions import ConnectionClosed  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
GUIDE = os.path.join(HERE, "guide.html")
ASSETS = re.compile(r"/static/(i18n\.js|i18n/[a-z]{2}\.json|icons/[\w.-]+\.(svg|png))")
DREAM_WAIT = 6.0            # seconds restoring waits for a Dream that is just (re)starting before it gives up
CLOSED_GRACE = 8.0          # seconds a closed guide window may take to come back (a reload) before the acceptance ends


def folder() -> str:
    """Where acceptances keep their results, screenshots and what is to be restored: $DREAM_STATE_DIR/acceptance."""
    path = os.path.join(paths.state_dir(), "acceptance")
    os.makedirs(path, mode=0o700, exist_ok=True)
    return path


def restore_file() -> str:
    return os.path.join(folder(), "restore.json")


def write_json(path: str, data) -> None:
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)


def now() -> str:
    return datetime.datetime.now().isoformat(timespec="seconds")


def git(*args) -> str:
    try:
        return subprocess.run(["git", "-C", ROOT, *args], capture_output=True, text=True, timeout=5).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def dream_build(port: int) -> str | None:
    """The fingerprint of the code the running Dream runs (#262), when it tells it."""
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/build", timeout=2) as r:
            return str(json.load(r).get("build") or "") or None
    except (OSError, ValueError):
        return None


def verdict_of(steps: list) -> str:
    """A story's verdict from its steps': "fail" when one does not pass, "pass" when every step with something to see
    passed, else "open"."""
    if any(s["verdict"] == "fail" for s in steps):
        return "fail"
    checks = [s for s in steps if s["check"]]
    return "pass" if checks and all(s["verdict"] == "pass" for s in checks) else "open"


class Session:
    """One acceptance: the steps of all its flows in a row, where the owner is, the verdicts and notes, the settings."""

    def __init__(self, flows: list, link: DreamLink, shooter=None, base: str | None = None):
        self.flows, self.link, self.shooter = flows, link, shooter
        self.steps = [(fi, si) for fi, f in enumerate(flows) for si in range(len(f["steps"]))]
        self.index = 0
        self.variant: dict = {}         # step → the variant shown
        self.verdict: dict = {}         # step → "pass" | "fail"
        self.note: dict = {}            # step → the owner's note
        self.visited: set = set()       # the steps Dream was set for
        self.start: dict | None = None  # Dream's settings when the acceptance began
        self.touched: set = set()       # every setting a flow named (restored even when it is in flow.KEEP)
        self.sent: dict = {}            # what the runner last set, per setting (a cut-off run found later: flow.restore_safe)
        self.applied_flow = None        # the flow whose settings Dream has
        self.unknown: list = []         # settings of the current flow this Dream does not know
        self.shots: dict = {}           # (step, variant) → {"state": "wait" | "ok" | "error", "file", "error"}
        self.restored: int | None = None
        self.finished: str | None = None
        self.started = now()
        stamp = datetime.datetime.now().strftime("%Y-%m-%d-%H%M%S")
        self.base = base or os.path.join(folder(), f"{stamp}-{'-'.join(str(f['story']) for f in flows)}")
        self.lang = None
        self.build = None               # the fingerprint of the code the running Dream runs (#262), when it tells it
        self.commit = git("rev-parse", "--short", "HEAD"), git("rev-parse", "--abbrev-ref", "HEAD")
        self.listeners: list = []       # called after every change (the guide windows)
        self.done = asyncio.Event()
        self._lock = asyncio.Lock()
        self._shooting = None

    # ---------- what the guide window does ----------
    def changed(self) -> None:
        for listen in list(self.listeners):
            listen()

    async def go(self, index: int) -> None:
        if self.finished:
            return
        self.index = min(max(int(index), 0), len(self.steps) - 1)
        await self.apply()
        self.save()

    async def pick(self, variant: int) -> None:
        step = self.current()
        if self.finished or not step.get("compare"):
            return
        self.variant[self.index] = min(max(int(variant), 0), len(step["compare"]) - 1)
        await self.apply()
        self.save()

    def judge(self, index: int, verdict) -> None:
        if 0 <= index < len(self.steps) and not self.finished:
            if verdict in ("pass", "fail"):
                self.verdict[index] = verdict
            else:
                self.verdict.pop(index, None)
            self.save()
            self.changed()

    def pass_unjudged(self) -> None:
        """The owner's "all without a note fit": every step with something to see that has neither a verdict nor a
        note passes. A step with a note keeps its open verdict – the note says something is not quite right."""
        if self.finished:
            return
        for n, (fi, si) in enumerate(self.steps):
            if "see" in self.flows[fi]["steps"][si] and n not in self.verdict and not self.note.get(n, "").strip():
                self.verdict[n] = "pass"
        self.save()
        self.changed()

    def write_note(self, index: int, text: str) -> None:
        if 0 <= index < len(self.steps) and not self.finished:
            text = str(text)[:4000]
            if text.strip():
                self.note[index] = text
            else:
                self.note.pop(index, None)
            self.save()
            self.changed()

    def current(self) -> dict:
        fi, si = self.steps[self.index]
        return self.flows[fi]["steps"][si]

    # ---------- Dream's settings ----------
    async def apply(self) -> None:
        """Gives Dream the settings of the step the owner is at: when the story changes, first everything back as it
        was, then what this step of its flow wants – in one message, only what differs."""
        async with self._lock:
            if self.finished or not self.link.connected or self.link.state is None:
                self.changed()
                return
            if self.start is None:
                self.start = dict(self.link.state)
            fi, si = self.steps[self.index]
            flow = self.flows[fi]
            want = fl.target(flow, si, self.variant.get(self.index, 0), self.start)
            changes = fl.restore(self.link.state, self.start, self.touched) if fi != self.applied_flow else {}
            changes.update(want)
            self.unknown = [k for k in fl.keys(flow) if k not in self.link.state]
            changes = {k: v for k, v in changes.items() if k in self.link.state and self.link.state[k] != v}
            self.touched |= set(want)
            self.sent.update(changes)
            self.keep_restore()                     # written before anything is changed: a cut-off run can be undone
            if await self.link.send_set(changes):
                self.applied_flow = fi
                self.visited.add(self.index)
        self.shoot()
        self.changed()

    def keep_restore(self) -> None:
        write_json(restore_file(), {"port": self.link.port, "since": self.started, "start": self.start,
                                    "touched": sorted(self.touched), "sent": self.sent})

    async def finish(self, why: str = "done") -> None:
        """Ends the acceptance: Dream's settings back (waiting a few seconds for Dream if it is just restarting), the
        result written. Runs once."""
        if self.finished:
            return
        self.finished = why
        async with self._lock:
            if self.start is not None:
                with contextlib.suppress(asyncio.TimeoutError):
                    await asyncio.wait_for(self.link.ready.wait(), DREAM_WAIT)
                changes = fl.restore(self.link.state or {}, self.start, self.touched)
                if self.link.connected and await self.link.send_set(changes):
                    self.restored = len(changes)
                    with contextlib.suppress(FileNotFoundError):
                        os.remove(restore_file())
            else:
                self.restored = 0
        if self._shooting:
            self._shooting.cancel()
        self.save()
        self.changed()
        self.done.set()

    # ---------- what is new, framed ----------
    def shot_key(self) -> tuple:
        return self.index, self.variant.get(self.index, 0)

    def shoot(self) -> None:
        """A screenshot of the step's new element, made in the background once Dream has the step's settings."""
        new = self.current().get("new")
        key = self.shot_key()
        if not new or self.shooter is None or self.finished or key in self.shots or self.link.state is None:
            return
        if self._shooting and not self._shooting.done():
            return                                  # one at a time; the next is asked for when this one is done
        out = f"{self.base}-step{key[0] + 1}-{key[1] + 1}.png"
        self.shots[key] = {"state": "wait"}

        async def make():
            try:
                await self.shooter.shot(new.get("page", "/"), new["selector"], new["label"], self.link.greeting,
                                        self.link.state, out)
                self.shots[key] = {"state": "ok", "file": out}
            except asyncio.CancelledError:
                raise
            except Exception as e:                  # no Chrome, a page that does not load: told, never fatal
                self.shots[key] = {"state": "error", "error": getattr(e, "kind", "failed")}
            self.changed()
            self.shoot()                            # the owner may have gone on meanwhile
        self._shooting = asyncio.create_task(make())

    # ---------- the result ----------
    def results(self) -> list:
        out = []
        for fi, f in enumerate(self.flows):
            steps = []
            for n, (gfi, si) in enumerate(self.steps):
                if gfi != fi:
                    continue
                step = f["steps"][si]
                entry = {"step": si + 1, "title": step["title"], "check": "see" in step, "verdict": self.verdict.get(n)}
                if self.note.get(n):
                    entry["note"] = self.note[n]
                if step.get("compare") and n in self.visited:
                    entry["variant"] = step["compare"][self.variant.get(n, 0)]["label"]
                steps.append(entry)
            out.append({"story": f["story"], "title": f["title"], "verdict": verdict_of(steps), "steps": steps})
        return out

    def save(self) -> None:
        """The result as JSON (for Claude) and Markdown (to read), written after every verdict and note."""
        data = {"stories": [f["story"] for f in self.flows], "started": self.started,
                "ended": now() if self.finished else None, "finished": self.finished,
                "dream": {"port": self.link.port, "build": self.build, "commit": self.commit[0],
                          "branch": self.commit[1]},
                "restored": self.restored, "results": self.results()}
        write_json(self.base + ".json", data)
        with open(self.base + ".md", "w", encoding="utf-8") as f:
            f.write(markdown(data, self.lang))

    # ---------- what the guide window shows ----------
    def view(self) -> dict:
        fi, si = self.steps[self.index]
        flow, step = self.flows[fi], self.current()
        key = self.shot_key()
        shot_ = dict(self.shots.get(key, {"state": "none" if not step.get("new") else "wait"}))
        shot_.pop("file", None)                 # the window asks for it by step and variant (/shot/<step>-<variant>.png)
        want = dict(step.get("set", {}))
        if step.get("compare"):
            want.update(step["compare"][self.variant.get(self.index, 0)]["set"])
        return {
            "index": self.index, "total": len(self.steps),
            "story": {"story": flow["story"], "title": flow["title"], "effect": flow["effect"], "needs": flow.get("needs", ""),
                      "count": len(flow["steps"]), "at": si},
            "step": {"title": step["title"], "do": step["do"], "see": step.get("see", ""), "more": step.get("more", ""),
                     "showcase": bool(step.get("showcase")), "set": want,
                     "compare": [v["label"] for v in step.get("compare", ())], "variant": self.variant.get(self.index, 0),
                     "new": step.get("new"), "shot": shot_},
            "unknown": [k for k in want if k in self.unknown],
            "steps": [{"story": self.flows[a]["story"], "title": self.flows[a]["steps"][b]["title"],
                       "check": "see" in self.flows[a]["steps"][b], "noted": bool(self.note.get(n, "").strip()),
                       "verdict": self.verdict.get(n)} for n, (a, b) in enumerate(self.steps)],
            "verdict": self.verdict.get(self.index), "note": self.note.get(self.index, ""),
            "dream": {"connected": self.link.connected, "port": self.link.port},
            "finished": bool(self.finished), "restored": self.restored,
            "results": self.results() if self.finished else None,
            "file": paths.shown(self.base + ".md"),
        }


def markdown(data: dict, lang: str | None) -> str:
    t = lambda text, **v: i18n.t(text, lang, **v)   # noqa: E731
    mark = {"pass": "✅", "fail": "❌", None: "–"}
    word = {"pass": t("passes"), "fail": t("does not pass"), "open": t("open")}
    d = data["dream"]
    lines = [f"# {t('Acceptance {date}: {stories}', date=data['started'][:10], stories=', '.join(f'#{s}' for s in data['stories']))}", "",
             t("Dream on port {port} · code {build} · git {commit} ({branch})", port=d["port"], build=d["build"] or "?",
               commit=d["commit"] or "?", branch=d["branch"] or "?"),
             t("Started {start}, ended {end}.", start=data["started"], end=data["ended"] or "–"), ""]
    if data["restored"] is not None:
        lines.append(t("Settings afterwards: back as before ({n} changed back).", n=data["restored"]))
    elif data["finished"]:
        lines.append(t("Settings afterwards: NOT back as before – run ./acceptance/run --restore while Dream runs."))
    for story in data["results"]:
        lines += ["", f"## #{story['story']} {story['title']} – {word[story['verdict']]}", ""]
        for s in story["steps"]:
            extra = f" ({s['variant']})" if s.get("variant") else ""
            note = f" – {s['note']}" if s.get("note") else ""
            lines.append(f"{s['step']}. {mark[s['verdict']]} {s['title']}{extra}{note}")
    return "\n".join(lines) + "\n"


# ---------- the guide window: a page of the runner and its line ----------
class Guide:
    def __init__(self, session: Session):
        self.session = session
        self.token = secrets.token_urlsafe(16)
        self.clients: set = set()
        self.seen = False               # a window was there once
        self._closing = None
        self.port = 0
        session.listeners.append(self.push)

    async def start(self) -> str:
        self._server = await serve(self._line, "127.0.0.1", 0, process_request=self._request)
        self.port = self._server.sockets[0].getsockname()[1]
        return f"http://127.0.0.1:{self.port}/?t={self.token}"

    async def stop(self) -> None:
        if not self.port:
            return
        self._server.close()
        with contextlib.suppress(Exception):
            await asyncio.wait_for(self._server.wait_closed(), 2)

    def _request(self, connection, request):
        if not shot.from_here(request, self.port):  # another name for this address, or a page elsewhere
            return shot.http(403)
        path, _, query = request.path.partition("?")
        if ASSETS.fullmatch(path):
            return shot.file_response(os.path.join(ROOT, path.lstrip("/")))
        if f"t={self.token}" not in query.split("&"):
            return shot.http(403)
        if path == "/guide":
            return None
        if path == "/":
            return shot.file_response(GUIDE)
        m = re.fullmatch(r"/shot/(\d+)-(\d+)\.png", path)
        made = self.session.shots.get((int(m[1]), int(m[2])), {}) if m else {}
        return shot.file_response(made["file"]) if made.get("file") and os.path.isfile(made["file"]) else shot.http(404)

    async def _line(self, ws) -> None:
        self.clients.add(ws)
        self.seen = True
        if self._closing:
            self._closing.cancel()
        try:
            await ws.send(json.dumps(self.session.view(), ensure_ascii=False))
            async for raw in ws:
                with contextlib.suppress(ValueError, TypeError, KeyError, OverflowError):
                    await self.act(json.loads(raw))
        except ConnectionClosed:
            pass
        finally:
            self.clients.discard(ws)
            if not self.clients and not self.session.finished:
                self._closing = asyncio.create_task(self._closed())

    async def act(self, msg: dict) -> None:
        s = self.session
        if not isinstance(msg, dict):
            return
        if msg.get("lang") in i18n.LANGS:
            s.lang = next(lang for lang in i18n.LANGS if lang == msg["lang"])   # Dream's own value, not the message's
        if "go" in msg:
            await s.go(int(msg["go"]))
        if "variant" in msg:
            await s.pick(int(msg["variant"]))
        if "verdict" in msg:
            s.judge(int(msg.get("step", s.index)), msg["verdict"])
        if "note" in msg:
            s.write_note(int(msg.get("step", s.index)), msg["note"])
        if msg.get("pass_unjudged") is True:
            s.pass_unjudged()
        if msg.get("finish") is True:
            await s.finish("done")

    async def _closed(self) -> None:
        await asyncio.sleep(CLOSED_GRACE)
        if not self.clients:
            await self.session.finish("window closed")

    def push(self) -> None:
        data = json.dumps(self.session.view(), ensure_ascii=False)
        for ws in list(self.clients):
            asyncio.ensure_future(_send(ws, data))


async def _send(ws, data: str) -> None:
    with contextlib.suppress(ConnectionClosed):
        await ws.send(data)


def open_window(url: str, profile: str):
    """The Presenter in a small window of its own (a Chrome app window with a fresh profile of its own, so it never becomes
    a tab beside the stage nor joins a Chrome of an earlier run), else in the default browser. The Chrome process,
    when there is one."""
    chrome = shot.find_chrome()
    if chrome and "Testing" not in chrome:
        return subprocess.Popen([chrome, f"--user-data-dir={profile}", "--no-first-run", "--no-default-browser-check",
                                 "--use-mock-keychain", f"--lang={shot.lang()}", f"--app={url}", "--window-size=520,960",
                                 "--window-position=40,40"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    webbrowser.open(url)
    return None


async def restore_left(port: int, full: bool = False) -> tuple:
    """Brings back what an acceptance that was cut off (killed, crashed) left changed: with `full` everything as it was
    before it (flow.restore – `--restore`), else only what it set and what still stands as it set it
    (flow.restore_safe – the start of the next acceptance, maybe days later). (None, port): nothing was left; (True,
    port): done; (False, port): Dream did not answer on the port of that run (the file stays for the next try)."""
    try:
        with open(restore_file(), encoding="utf-8") as f:
            left = json.load(f)
        start, touched, sent = dict(left["start"]), set(left.get("touched", ())), dict(left.get("sent", {}))
        port = int(left.get("port") or port)
    except FileNotFoundError:
        return None, port
    except (ValueError, KeyError, TypeError):
        os.remove(restore_file())               # unreadable: nothing anyone could restore from it
        return None, port
    link = DreamLink(port)
    task = asyncio.create_task(link.run())
    try:
        await asyncio.wait_for(link.ready.wait(), DREAM_WAIT)
        changes = fl.restore(link.state, start, touched) if full else fl.restore_safe(link.state, start, sent)
        if not await link.send_set(changes):
            return False, port
        os.remove(restore_file())
        return True, port
    except asyncio.TimeoutError:
        return False, port
    finally:
        await link.close()
        task.cancel()


async def run(stories: list, port: int, window: bool = True) -> int:
    say = lambda text, **v: print(i18n.t(text, **v), flush=True)   # noqa: E731
    left, at = await restore_left(port)
    if left is False:
        say("Dream does not answer on port {port}: the settings an earlier acceptance changed are still to be brought back. Start Dream and run this again.", port=at)
        return 1
    if left:
        say("Brought back the settings an earlier acceptance had changed.")
    try:
        flows = [fl.load(s) for s in stories]
    except FileNotFoundError as e:
        say("No flow file {file}. Stories with a flow: {list}", file=os.path.relpath(str(e), ROOT), list=", ".join(map(str, fl.available())) or "–")
        return 2
    except ValueError as e:
        say("The flow file is not valid: {error}", error=str(e))
        return 2
    session = None
    link = DreamLink(port, on_change=lambda: session and asyncio.ensure_future(session.apply()))
    shooter = shot.Shooter()
    session = Session(flows, link, shooter)
    session.build = dream_build(port)
    session.save()
    link_task = asyncio.create_task(link.run())
    guide = Guide(session)
    stop = asyncio.Event()
    proc, profile = None, tempfile.mkdtemp(prefix="guide-", dir=folder())

    def interrupt():
        stop.set()
        asyncio.ensure_future(session.finish("stopped"))
    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        loop.add_signal_handler(sig, interrupt)
    try:
        url = await guide.start()
        try:
            await asyncio.wait_for(link.ready.wait(), 3)
        except asyncio.TimeoutError:
            say("Waiting for Dream on port {port} – start it (./dream.sh); the Presenter goes on once it answers.", port=port)
        proc = open_window(url, profile) if window else None
        say("Presenter: {url} – Ctrl-C ends the acceptance and brings Dream's settings back.", url=url)
        while not session.done.is_set():
            with contextlib.suppress(asyncio.TimeoutError):
                await asyncio.wait_for(session.done.wait(), 0.5)
            # the window's own Chrome ended (its line is watched too: Guide._closed)
            if proc is not None and proc.poll() is not None and guide.seen and not guide.clients:
                await session.finish("window closed")
        if session.restored is None and session.start is not None:
            say("Dream's settings are NOT back as before (Dream did not answer). Run ./acceptance/run --restore once Dream runs.")
        else:
            say("Dream's settings are back as before ({n} changed back).", n=session.restored or 0)
        say("Result: {file}", file=paths.shown(session.base + ".md"))
        if session.finished == "done" and proc is not None and guide.clients:
            say("The Presenter shows the summary – close it when you have read it.")
            while guide.clients and not stop.is_set():     # on macOS a closed window leaves its Chrome running: ended below
                with contextlib.suppress(asyncio.TimeoutError):
                    await asyncio.wait_for(stop.wait(), 0.5)
    finally:
        await session.finish("error")            # nothing when it ended already; else Dream's settings back first
        if proc is not None and proc.poll() is None:
            proc.terminate()
            with contextlib.suppress(subprocess.TimeoutExpired):
                await loop.run_in_executor(None, proc.wait, 5)
        await guide.stop()
        await shooter.close()
        await link.close()
        link_task.cancel()
        shutil.rmtree(profile, ignore_errors=True)
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="./acceptance/run", description="Guided acceptance of Dream stories (#315).")
    p.add_argument("stories", nargs="*", help="story numbers, e.g. 282 279")
    p.add_argument("--list", action="store_true", help="the stories that have a flow")
    p.add_argument("--restore", action="store_true", help="only bring back what a cut-off acceptance changed")
    p.add_argument("--no-window", action="store_true", help="open no window; print the Presenter's address")
    a = p.parse_args(argv)
    port = int(os.environ.get("DREAM_PORT") or 7860)
    if a.list:
        print(" ".join(map(str, fl.available())))
        return 0
    if a.restore:
        left, port = asyncio.run(restore_left(port, full=True))
        if left is None:
            print(i18n.t("Nothing to bring back."))
        elif left:
            print(i18n.t("Brought back the settings an earlier acceptance had changed."))
        else:
            print(i18n.t("Dream does not answer on port {port}.", port=port))
        return 1 if left is False else 0
    if not a.stories:
        p.print_usage()
        return 2
    return asyncio.run(run(a.stories, port, window=not a.no_window))


if __name__ == "__main__":
    sys.exit(main())
