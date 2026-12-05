"""#207: the language model (words.py) – Claude first, the local model through Ollama after: the spoken prompt, the AI
playlist and the words for calm and wild; "Words only on this Mac" keeps every word from Claude (also the Claude
field's); Ollama is started by Dream when it does not answer – once, also for two requests at once – and only that one
is ended with Dream; every request lets the model go after two minutes; without Ollama (not installed, the model
missing) the words stay as said and the panel says what to do. Fake clients only: Claude is the fake of test_claude,
Ollama a small HTTP server in this process – no network, no real process, no money."""
import asyncio
import json
import socket
import threading
import types
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from test_claude import Fake, answer, named
from test_rights import client, saved_state  # noqa: F401


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class Ollama:
    """A stand-in for `ollama serve`: /api/version and /api/generate; remembers every request."""
    def __init__(self, port: int, reply: str = "a lighthouse at night, stormy sea", missing: bool = False):
        self.asked, self.reply, self.missing = [], reply, missing
        me = self

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def _send(self, code, data):
                body = json.dumps(data).encode()
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self):
                self._send(200, {"version": "0.0-fake"}) if self.path == "/api/version" else self._send(404, {})

            def do_POST(self):
                req = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                me.asked.append(req)
                if me.missing:
                    self._send(404, {"error": f"model '{req['model']}' not found"})
                else:
                    self._send(200, {"response": me.reply, "done": True})

        self.http = ThreadingHTTPServer(("127.0.0.1", port), H)
        threading.Thread(target=self.http.serve_forever, daemon=True).start()

    def close(self):
        self.http.shutdown()
        self.http.server_close()


class Proc:
    """What `spawn` gives back: an `ollama serve` that is the fake server."""
    def __init__(self, ollama):
        self.ollama, self.ended = ollama, False

    def poll(self):
        return 0 if self.ended else None

    def terminate(self):
        self.ended = True
        self.ollama.close()

    def wait(self, timeout=None):
        return 0

    def kill(self):
        self.terminate()


@pytest.fixture
def words(server, monkeypatch, saved_state):
    """Claude's fake client, Ollama's address on a free port with nothing there yet, Ollama "installed"."""
    w = server.words
    port = free_port()
    monkeypatch.setattr(server.config, "OLLAMA", f"http://127.0.0.1:{port}")
    for k, v in (("claude", True), ("claude_month", 20.0), ("claude_day", 5.0), ("words_local", False)):
        monkeypatch.setitem(server.hub.state, k, v)
    server.claude.book.update(path=None, pending=0.0)
    server.claude.status.update(st="unknown", what="", t=0.0, last_usd=0.0)
    fake = Fake(answer("a lighthouse in a storm, painted in ink"))
    server.claude.use_client(fake)
    monkeypatch.setattr(w, "find", lambda: "/usr/local/bin/ollama")
    started, servers = [], []

    def spawn(exe, host, port_):
        o = Ollama(port_)
        servers.append(o)
        p = Proc(o)
        started.append(p)
        return p
    monkeypatch.setattr(w, "spawn", spawn)
    monkeypatch.setattr(w, "START_WAIT", 3.0)
    w.route.update(way="", what="", why="", ollama="unknown", own=False, t=0.0)
    w._own.update(proc=None, retry=0.0)
    ns = types.SimpleNamespace(mod=w, fake=fake, port=port, started=started, servers=servers, server=server)

    def running(**kw):                             # an Ollama that already runs (the app, another program)
        o = Ollama(port, **kw)
        servers.append(o)
        return o
    ns.running = running
    yield ns
    w.stop()
    for o in servers:
        o.close()
    server.claude.use_client(None)
    server.claude.book.update(path=None, pending=0.0)


def test_claude_writes_the_words_first(words):
    v = words.server.voice
    o = words.running()
    assert v.to_english_prompt("ein Leuchtturm im Sturm") == "a lighthouse in a storm, painted in ink"
    assert o.asked == [] and words.started == []                        # the local model was not asked
    call = words.fake.calls[0]
    assert call["model"] == words.server.claude.TIERS["words"][0]      # Haiku, as the Claude field
    assert call["messages"][0]["content"] == [{"type": "text", "text": "ein Leuchtturm im Sturm"}]
    assert words.mod.route["way"] == "claude" and words.mod.route["what"] == "voice"
    with open(words.server.claude.ledger_path()) as f:
        assert json.loads(f.readline())["what"] == "voice"            # booked against the budget


@pytest.mark.parametrize("state,error,why", [
    ({"claude": False}, None, "off"),
    ({}, named("APIConnectionError"), "offline"),
    ({"claude_day": 0.0}, None, "budget"),
])
def test_without_claude_the_local_model_answers(words, monkeypatch, state, error, why):
    for k, v in state.items():
        monkeypatch.setitem(words.server.hub.state, k, v)
    words.fake.error = error
    o = words.running()
    assert words.server.voice.to_english_prompt("ein Leuchtturm") == "a lighthouse at night, stormy sea"
    req = o.asked[0]
    assert req["model"] == "llama3.2:3b" and req["keep_alive"] == "2m" and req["stream"] is False
    assert "ein Leuchtturm" in req["prompt"]
    assert words.mod.route["way"] == "local" and words.mod.route["why"] == why
    assert words.started == []                                          # it ran already: left alone


def test_words_only_on_this_mac_never_reach_claude(words, monkeypatch):
    monkeypatch.setitem(words.server.hub.state, "words_local", True)
    o = words.running(reply="calm: glassy sea, soft mist\nwild: raging storm, foam")
    assert words.server.voice.to_english_prompt("ein Leuchtturm") == "calm: glassy sea, soft mist\nwild: raging storm, foam"
    assert words.server.voice.energy_words("an ocean")["source"] == "model"
    assert words.fake.calls == [] and len(o.asked) == 2
    assert words.mod.route["way"] == "local" and words.mod.route["why"] == "local"


def test_the_claude_field_keeps_the_words_too(words, monkeypatch):
    """The switch also holds the Claude field: no request to Claude, the words become the prompt (by the local model)."""
    monkeypatch.setitem(words.server.hub.state, "words_local", True)
    taken = _Taken()
    monkeypatch.setattr(words.server.wish, "_take", taken)
    o = words.running()
    asyncio.run(words.server.wish.wish("un faro di notte"))
    assert words.fake.calls == []
    assert taken.calls == [({"prompt": "a lighthouse at night, stormy sea"}, "fallback", "local")]
    assert len(o.asked) == 1 and words.mod.route["way"] == "local"   # the panel's line names the way


def test_a_refusal_in_words_by_claude_asks_the_local_model(words):
    words.fake.reply = answer("I can't help with that.")
    o = words.running()
    assert words.server.voice.to_english_prompt("ein Leuchtturm") == "a lighthouse at night, stormy sea"
    assert len(o.asked) == 1 and words.mod.route["way"] == "local" and words.mod.route["why"] == "refused"


def test_an_ollama_that_cannot_start_is_not_started_for_every_request(words, monkeypatch):
    words.fake.error = named("APIConnectionError")
    dead = []

    def spawn(exe, host, port):
        p = types.SimpleNamespace(poll=lambda: 1, terminate=lambda: None, wait=lambda timeout=None: 1, kill=lambda: None)
        dead.append(p)
        return p
    monkeypatch.setattr(words.mod, "spawn", spawn)
    v = words.server.voice
    assert v.to_english_prompt("the words as spoken") == "the words as spoken"
    assert v.energy_words("an ocean")["source"] == "fallback"
    assert len(dead) == 1 and words.mod.route["ollama"] == "down"   # the second request did not start another


def test_something_else_on_the_port_is_no_answer(words, monkeypatch):
    """Not HTTP on Ollama's port (or a dropped connection): the words as spoken, never an error page."""
    import http.server

    class Garbage(http.server.BaseHTTPRequestHandler):
        def handle(self):
            self.request.sendall(b"not http at all\r\n\r\n")
    junk = http.server.ThreadingHTTPServer(("127.0.0.1", words.port), Garbage)
    threading.Thread(target=junk.serve_forever, daemon=True).start()
    try:
        words.fake.error = named("APIConnectionError")
        assert words.server.voice.to_english_prompt("the words as spoken") == "the words as spoken"
    finally:
        junk.shutdown()
        junk.server_close()


class _Taken:
    def __init__(self):
        self.calls = []

    async def __call__(self, changes, heard, said, st, error="", picture=False):
        self.calls.append((changes, st, error))


def test_dream_starts_ollama_once_and_ends_only_its_own(words, monkeypatch):
    words.fake.error = named("APIConnectionError")
    v = words.server.voice
    out = []
    threads = [threading.Thread(target=lambda: out.append(v.to_english_prompt("ein Leuchtturm"))) for _ in range(2)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(10)
    assert out == ["a lighthouse at night, stormy sea"] * 2
    assert len(words.started) == 1                                      # two requests at once: one Ollama
    assert words.mod.route["ollama"] == "ready" and words.mod.route["own"] is True
    words.mod.stop()                                                    # Dream ends: its Ollama ends with it
    assert words.started[0].ended and words.mod.route["own"] is False


def test_an_ollama_that_ran_before_is_never_ended(words):
    words.fake.error = named("APIConnectionError")
    o = words.running()
    words.server.voice.to_english_prompt("ein Leuchtturm")
    words.mod.stop()
    assert words.started == [] and words.mod.alive()                   # still there


def test_the_first_start_shows_and_then_answers(words, monkeypatch):
    """While Ollama starts, the panel hears "starting"; the request waits in its worker thread, never in the loop."""
    words.fake.error = named("APIConnectionError")
    told = []
    monkeypatch.setattr(words.mod, "tell", lambda: told.append(words.mod.route["ollama"]))
    assert words.server.voice.to_english_prompt("x y") == "a lighthouse at night, stormy sea"
    assert "starting" in told and told[-1] == "ready"


@pytest.mark.parametrize("installed,missing,state", [(False, False, "noinstall"), (True, True, "nomodel")])
def test_without_ollama_the_words_stay_and_dream_says_why(words, monkeypatch, installed, missing, state):
    words.fake.error = named("APIConnectionError")
    if not installed:
        monkeypatch.setattr(words.mod, "find", lambda: None)
    else:
        words.running(missing=True)
    v = words.server.voice
    assert v.to_english_prompt("the words as spoken") == "the words as spoken"
    assert v.energy_words("an ocean")["source"] == "fallback"
    assert words.mod.route["way"] == "none" and words.mod.route["ollama"] == state
    assert words.started == []


def test_ollama_elsewhere_is_never_started(words, monkeypatch):
    monkeypatch.setattr(words.server.config, "OLLAMA", "http://192.0.2.1:9")   # not this Mac (a test address)
    monkeypatch.setattr(words.mod, "alive", lambda timeout=1.0: False)
    words.fake.error = named("APIConnectionError")
    assert words.mod.ask("voice", "sys", "text") is None and words.started == []


def test_the_ai_playlist_from_claude_and_from_the_local_model(words, monkeypatch):
    lines = "\n".join(f"{i}. a glowing jellyfish city under a violet sea number {i}" for i in range(8))
    words.fake.reply = answer(lines)
    c = client(words.server, "local")
    r = c.post("/playlists/generate", json={"topic": "Quallen"})
    assert r.status_code == 200 and len(r.json()["prompts"]) == 8 and words.mod.route["way"] == "claude"
    assert words.fake.calls[-1]["messages"][0]["content"][0]["text"] == "Theme: Quallen"
    monkeypatch.setitem(words.server.hub.state, "words_local", True)
    words.running(reply=lines)
    r = c.post("/playlists/generate", json={"topic": "Quallen"})
    assert r.status_code == 200 and words.mod.route["way"] == "local" and len(words.fake.calls) == 1
    c.delete("/playlists/" + r.json()["name"])


def test_no_playlist_when_nobody_answers(words, monkeypatch):
    words.fake.error = named("APIConnectionError")
    monkeypatch.setattr(words.mod, "find", lambda: None)
    r = client(words.server, "local").post("/playlists/generate", json={"topic": "Quallen"})
    assert r.status_code == 503 and r.json() == {"error": "ollama", "why": "noinstall"}


def test_the_way_is_told_only_to_this_mac_and_dream_control(words, monkeypatch):
    posted = []
    monkeypatch.setattr(words.mod.outbox, "post", lambda sock, text: posted.append((sock, json.loads(text))) or True)
    socks = {r: object() for r in ("local", "control", "guest", "eyes")}
    for r, s in socks.items():
        monkeypatch.setitem(words.server.hub.roles, s, r)
        monkeypatch.setitem(words.server.hub.clients, s, "remote")
    words.mod.ask("voice", "sys", "a wish")
    heard = {next(r for r, s in socks.items() if s is sock) for sock, m in posted if "words" in m}
    assert heard == {"local", "control"}
    m = posted[-1][1]["words"]
    assert m["way"] == "claude" and m["local"] is False and m["model"] == "llama3.2:3b"
    assert "a wish" not in json.dumps(m)                               # never the words themselves


def test_the_switch_is_no_guests(server):
    s = server.settings
    assert s.SETTINGS["words_local"].default is False and "words_local" not in s.GUEST_KEYS


def test_every_request_lets_the_model_go(words):
    """No request leaves the model loaded for longer than KEEP_ALIVE (the memory is the image models')."""
    o = words.running()
    words.fake.error = named("APIConnectionError")
    words.server.voice.to_english_prompt("a")
    words.server.voice.energy_words("b")
    assert [r["keep_alive"] for r in o.asked] == ["2m", "2m"]
