"""The runner's line to the running Dream (#315): the normal control line `ws://127.0.0.1:<port>/ctl`, the one the
panel and Dream Control use. This Mac connects as the role "local" and may change every setting with
{"set": {…}} – exactly what the panel sends. The line keeps a mirror of Dream's settings (the greeting's "state",
then every "set" Dream tells), connects again by itself when Dream restarts, and keeps the greeting so a screenshot
page can be shown the same Dream (acceptance/shot.py)."""
import asyncio
import contextlib
import json
import time

from websockets.asyncio.client import connect
from websockets.exceptions import ConnectionClosed, InvalidHandshake, InvalidURI

GREETING_SECS = 1.0       # what Dream says in its first second is its greeting (ctl.py: role, feeds, cards, state)


class DreamLink:
    def __init__(self, port: int, on_change=None):
        self.url = f"ws://127.0.0.1:{port}/ctl"
        self.port = port
        self.state: dict | None = None    # the mirror of Dream's settings; None until the first greeting
        self.greeting: list = []          # Dream's greeting, message by message (for the screenshot page)
        self.connected = False
        self.on_change = on_change or (lambda: None)
        self.ready = asyncio.Event()      # set while connected with a state
        self._ws = None
        self._stop = False

    async def run(self) -> None:
        """Connects, reads, and connects again (every second) until `close`."""
        while not self._stop:
            try:
                async with connect(self.url, open_timeout=3, close_timeout=1, max_size=2 ** 24) as ws:
                    self._ws, opened, greeting = ws, time.monotonic(), []
                    async for raw in ws:
                        msg = _parse(raw)
                        if msg is None:
                            continue
                        # never a change or a status that came after the state (the mirror has it); the state itself
                        # comes with the status (ctl.py)
                        if time.monotonic() - opened < GREETING_SECS and ("state" in msg or not {"set", "live"} & msg.keys()):
                            greeting.append(msg)
                        self._take(msg)
                        if "state" in msg and isinstance(msg["state"], dict):
                            self.greeting = greeting      # the same list: what follows within the second joins it
                            self.connected = True
                            self.ready.set()
                            self.on_change()
            except (OSError, ConnectionClosed, InvalidHandshake, InvalidURI, asyncio.TimeoutError):
                pass
            finally:
                self._ws = None
                if self.connected:
                    self.connected = False
                    self.ready.clear()
                    self.on_change()
            if not self._stop:
                await asyncio.sleep(1.0)

    def _take(self, msg: dict) -> None:
        if isinstance(msg.get("state"), dict):
            self.state = dict(msg["state"])
        elif isinstance(msg.get("set"), dict) and self.state is not None:
            self.state.update(msg["set"])     # a change by someone else (Dream never echoes the runner's own)

    async def send_set(self, changes: dict) -> bool:
        """Sends the changes as the panel does; False when Dream is not connected (nothing sent)."""
        ws = self._ws
        if not changes:
            return True
        if ws is None or not self.connected:
            return False
        try:
            await ws.send(json.dumps({"set": changes}, ensure_ascii=False))
        except ConnectionClosed:
            return False
        self.state.update(changes)
        return True

    async def close(self) -> None:
        self._stop = True
        if self._ws is not None:
            with contextlib.suppress(Exception):
                await self._ws.close()


def _parse(raw) -> dict | None:
    if not isinstance(raw, str):
        return None                           # a camera picture or anything binary: not for the runner
    try:
        msg = json.loads(raw)
    except ValueError:
        return None
    return msg if isinstance(msg, dict) else None
