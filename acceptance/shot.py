"""What is new, framed (#315): a screenshot of a page of Dream with the new element outlined.

The page is never the owner's running Dream: the runner serves the page's own files of this checkout (read only) on
a port of its own and answers its control line (`/ctl`) itself, with Dream's greeting as the runner heard it and the
settings Dream has right now – so the panel looks as it does on the Mac, while the page in the headless Chrome talks
to nobody else. It renders nothing, lends no camera and sends nothing on: every other line (`/ws`, `/out`, …) and every
other request is refused. Chrome is driven over its DevTools protocol (no packages: the same browser the JavaScript
tests use, tests/js/browser.mjs)."""
import asyncio
import base64
import contextlib
import json
import mimetypes
import os
import shutil
import subprocess
import tempfile
from http import HTTPStatus

from websockets.asyncio.client import connect
from websockets.asyncio.server import serve
from websockets.datastructures import Headers
from websockets.exceptions import ConnectionClosed
from websockets.http11 import Response

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC = os.path.join(ROOT, "static")
PAGES = {"/": "index.html", "/remote": "remote.html"}   # the pages that stand on their own (flow.schema.json)
VIEW = (1440, 900)


def find_chrome() -> str:
    """CHROME_BIN, else a Chrome or Chromium of this computer (also the one Playwright keeps), else ""."""
    if os.environ.get("CHROME_BIN"):
        return os.environ["CHROME_BIN"]
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser"):
        if shutil.which(name):
            return shutil.which(name)
    found = ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/Applications/Chromium.app/Contents/MacOS/Chromium"]
    cache = os.path.expanduser("~/Library/Caches/ms-playwright")
    if os.path.isdir(cache):
        for d in sorted((n for n in os.listdir(cache) if n.startswith("chromium-")), reverse=True):
            for sub in ("chrome-mac-arm64", "chrome-mac"):
                found += [os.path.join(cache, d, sub, "Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing"),
                          os.path.join(cache, d, sub, "Chromium.app/Contents/MacOS/Chromium")]
    return next((p for p in found if os.path.exists(p)), "")


def lang() -> str:
    """The language the owner reads Dream in (i18n.py: DREAM_LANG, else the system's)."""
    import i18n
    return i18n.fallback["lang"]


def from_here(request, port: int) -> bool:
    """A request of a page of this server only: for this very address (another name for it is DNS rebinding) and, if
    a browser says where it comes from, from this address too (a web page elsewhere may open a WebSocket here)."""
    here = f"127.0.0.1:{port}"
    origins = request.headers.get_all("Origin")
    return request.headers.get_all("Host") == [here] and origins in ([], [f"http://{here}"])


class Refused(RuntimeError):
    """Why a screenshot was not made: "chrome" (no Chrome or Chromium), "missing" (nothing matches the selector),
    "failed" (Chrome or the page did not work)."""

    def __init__(self, kind: str, detail: str = ""):
        super().__init__(detail or kind)
        self.kind = kind


def http(status: int, body: bytes = b"", kind: str = "text/plain") -> Response:
    return Response(status, HTTPStatus(status).phrase,
                    Headers({"Content-Type": kind, "Content-Length": str(len(body)), "Cache-Control": "no-store"}), body)


def static_file(path: str) -> str | None:
    """A file of static/ for a request path /static/…, never anything outside it."""
    if not path.startswith("/static/"):
        return None
    full = os.path.normpath(os.path.join(STATIC, path[len("/static/"):]))
    return full if full.startswith(STATIC + os.sep) and os.path.isfile(full) else None


def file_response(full: str) -> Response:
    with open(full, "rb") as f:
        body = f.read()
    kind = mimetypes.guess_type(full)[0] or "application/octet-stream"
    if kind.startswith("text/") or kind in ("application/javascript", "application/json"):
        kind += "; charset=utf-8"
    return http(200, body, kind)


class PageServer:
    """The page's stand-in Dream: its files, and a control line that greets with `greeting` and `state`."""

    def __init__(self):
        self.greeting: list = []
        self.state: dict = {}
        self._server = None
        self.port = 0

    async def start(self) -> None:
        self._server = await serve(self._ctl, "127.0.0.1", 0, process_request=self._request, max_size=2 ** 22)
        self.port = self._server.sockets[0].getsockname()[1]

    async def stop(self) -> None:
        if self._server is not None:
            self._server.close()
            with contextlib.suppress(Exception):
                await self._server.wait_closed()

    def _request(self, connection, request):
        if not from_here(request, self.port):
            return http(403)
        path = request.path.split("?", 1)[0]
        if path == "/ctl":
            return None                               # the control line: answered by _ctl
        if path in PAGES:
            return file_response(os.path.join(STATIC, PAGES[path]))
        full = static_file(path)
        return file_response(full) if full else http(404)

    async def _ctl(self, ws) -> None:
        for msg in self.greeting:
            if "state" in msg:
                msg = {**msg, "state": self.state}
            await ws.send(json.dumps(msg, ensure_ascii=False))
        with contextlib.suppress(ConnectionClosed):
            async for _ in ws:                      # what the page says is heard by nobody
                pass


# outlines every element the selector matches (their <details> opened, the first one scrolled into view) and answers
# the part of the page to keep: the frame with room around it – or null when nothing matches
FRAME = r"""
(sel, label) => {
  const els = [...document.querySelectorAll(sel)];
  if (!els.length) return null;
  for (const e of els) for (let d = e.closest('details'); d; d = d.parentElement && d.parentElement.closest('details')) d.open = true;
  els[0].scrollIntoView({ block: 'center', inline: 'nearest' });
  const rs = els.map(e => e.getBoundingClientRect()).filter(r => r.width || r.height);
  if (!rs.length) return null;
  const x = Math.min(...rs.map(r => r.left)) - 8, y = Math.min(...rs.map(r => r.top)) - 8;
  const w = Math.max(...rs.map(r => r.right)) + 8 - x, h = Math.max(...rs.map(r => r.bottom)) + 8 - y;
  const f = document.createElement('div');
  f.style.cssText = `position:fixed;left:${x}px;top:${y}px;width:${w}px;height:${h}px;border:4px solid #ff4fd8;` +
    'border-radius:12px;box-shadow:0 0 0 4px rgba(0,0,0,.55),0 0 28px 6px rgba(255,79,216,.75);z-index:2147483647;pointer-events:none';
  const t = document.createElement('div');
  t.textContent = label;
  t.style.cssText = `position:fixed;left:${Math.max(4, x)}px;top:${Math.max(4, y - 34)}px;max-width:420px;padding:4px 10px;` +
    'border-radius:999px;background:#ff4fd8;color:#140b1f;font:600 14px/1.4 -apple-system,system-ui,sans-serif;' +
    'white-space:nowrap;overflow:hidden;text-overflow:ellipsis;z-index:2147483647;pointer-events:none';
  document.body.append(f, t);
  const W = innerWidth, H = innerHeight, cx = x + w / 2, cy = y + h / 2;
  const cw = Math.min(W, Math.max(w + 320, 560)), ch = Math.min(H, Math.max(h + 280, 360));
  const left = Math.min(Math.max(0, cx - cw / 2), W - cw), top = Math.min(Math.max(0, cy - ch / 2), H - ch);
  return { x: Math.round(left + scrollX), y: Math.round(top + scrollY), width: Math.round(cw), height: Math.round(ch) };   // page coordinates
}
"""


class Shooter:
    """One headless Chrome for the whole acceptance, a fresh tab per screenshot."""

    def __init__(self, chrome: str | None = None):
        self.chrome = find_chrome() if chrome is None else chrome
        self.pages = PageServer()
        self._proc = None
        self._profile = None
        self._ws = None
        self._seq = 0
        self._waiting: dict = {}
        self._reader = None
        self._lock = asyncio.Lock()

    async def _start(self) -> None:
        if not self.chrome:
            raise Refused("chrome")
        try:
            if not self.pages.port:
                await self.pages.start()
            self._profile = tempfile.mkdtemp(prefix="dream-accept-shot-")
            self._proc = subprocess.Popen(
                [self.chrome, "--headless=new", "--remote-debugging-port=0", f"--user-data-dir={self._profile}",
                 "--no-first-run", "--no-default-browser-check", "--mute-audio", f"--lang={lang()}", "--force-device-scale-factor=1",
                 "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist",
                 "--deny-permission-prompts", "--use-mock-keychain", "--password-store=basic", f"--window-size={VIEW[0]},{VIEW[1]}", "about:blank"],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            port_file = os.path.join(self._profile, "DevToolsActivePort")
            for _ in range(400):                    # up to 40 s: a busy CI runner starts Chrome slowly
                lines = open(port_file).read().split() if os.path.exists(port_file) else []
                if len(lines) >= 2:
                    break
                if self._proc.poll() is not None:
                    raise Refused("failed", "Chrome ended at once")
                await asyncio.sleep(0.1)
            else:
                raise Refused("failed", "Chrome did not open its DevTools port")
            self._ws = await connect(f"ws://127.0.0.1:{lines[0]}{lines[1]}", max_size=2 ** 26, open_timeout=10)
            self._reader = asyncio.create_task(self._read())
        except Exception:
            await self._end_chrome()                  # nothing of a failed start stays behind; the next shot tries again
            raise

    async def _read(self) -> None:
        with contextlib.suppress(ConnectionClosed):
            async for raw in self._ws:
                msg = json.loads(raw)
                fut = self._waiting.pop(msg.get("id"), None)
                if fut and not fut.done():
                    fut.set_result(msg)
        for fut in self._waiting.values():
            if not fut.done():
                fut.set_exception(RuntimeError("Chrome went away"))

    async def _call(self, method: str, params: dict | None = None, session: str | None = None, timeout: float = 20) -> dict:
        self._seq += 1
        fut = asyncio.get_running_loop().create_future()
        self._waiting[self._seq] = fut
        await self._ws.send(json.dumps({"id": self._seq, "method": method, "params": params or {},
                                        **({"sessionId": session} if session else {})}))
        msg = await asyncio.wait_for(fut, timeout)
        if "error" in msg:
            raise RuntimeError(f"{method}: {msg['error'].get('message')}")
        return msg.get("result", {})

    async def _eval(self, session: str, expr: str):
        r = await self._call("Runtime.evaluate", {"expression": expr, "returnByValue": True, "awaitPromise": True}, session)
        return r.get("result", {}).get("value")

    async def shot(self, page: str, selector: str, label: str, greeting: list, state: dict, out: str, wait: float = 15.0) -> None:
        """Writes the page with the selector's elements framed to `out` (PNG). Refused when it cannot (no Chrome,
        nothing matches within `wait` seconds, …); anything else that breaks is an error of Chrome or the page."""
        async with self._lock:
            if self._ws is None:
                await self._start()
            self.pages.greeting, self.pages.state = list(greeting), dict(state)
            target = (await self._call("Target.createTarget", {"url": "about:blank"}))["targetId"]
            try:
                session = (await self._call("Target.attachToTarget", {"targetId": target, "flatten": True}))["sessionId"]
                await self._call("Page.enable", {}, session)
                await self._call("Emulation.setDeviceMetricsOverride",
                                 {"width": VIEW[0], "height": VIEW[1], "deviceScaleFactor": 1, "mobile": False}, session)
                # the page in the language the owner reads Dream in
                await self._call("Page.addScriptToEvaluateOnNewDocument", {"source":
                                 f"try {{ localStorage.setItem('dream-lang', '{lang()}'); }} catch (e) {{}}"}, session)
                await self._call("Page.navigate", {"url": f"http://127.0.0.1:{self.pages.port}{page}"}, session)
                sel = json.dumps(selector)
                for _ in range(int(wait / 0.15)):
                    if await self._eval(session, f"document.readyState === 'complete' && !!document.querySelector({sel})"):
                        break
                    await asyncio.sleep(0.15)
                else:
                    raise Refused("missing", f"nothing on {page} matches {selector}")
                await asyncio.sleep(1.5)                         # the greeting is in, the sliders are drawn
                clip = await self._eval(session, f"({FRAME})({sel}, {json.dumps(label)})")
                if not clip:
                    raise Refused("missing", f"{selector} is not visible on {page}")
                await asyncio.sleep(0.3)
                png = await self._call("Page.captureScreenshot", {"format": "png", "clip": {**clip, "scale": 1}}, session)
                os.makedirs(os.path.dirname(out), exist_ok=True)
                with open(out, "wb") as f:
                    f.write(base64.b64decode(png["data"]))
            finally:
                with contextlib.suppress(Exception):
                    await self._call("Target.closeTarget", {"targetId": target}, timeout=5)

    async def _end_chrome(self) -> None:
        if self._ws is not None:
            with contextlib.suppress(Exception):
                await self._ws.close()
        if self._reader is not None:
            self._reader.cancel()
        if self._proc is not None and self._proc.poll() is None:
            self._proc.terminate()
            with contextlib.suppress(Exception):
                await asyncio.get_running_loop().run_in_executor(None, self._proc.wait, 5)
        if self._profile:
            shutil.rmtree(self._profile, ignore_errors=True)
        self._ws = self._reader = self._proc = self._profile = None

    async def close(self) -> None:
        await self._end_chrome()
        await self.pages.stop()
