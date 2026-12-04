"""Claude in Dream (#294, claude.py): one request with its cost in the ledger, the budgets per month and day (a call
whose worst case does not fit is never made), what Dream does without Claude (switched off, no SDK, not signed in, no
network, a refusal), the key (never in the ledger, a status or a page), only Dream's own pictures, and the card's
messages – only this Mac and Dream Control hear them, a guest changes nothing. The client is a fake one: no network,
no money."""
import json
import os
import time
import types

import pytest

from test_rights import ctl_session, saved_state, wait_until  # noqa: F401


def answer(text="ok", usage=None, stop="end_turn", blocks=None):
    return types.SimpleNamespace(content=blocks if blocks is not None else [{"type": "text", "text": text}],
                                 usage=usage or {"input_tokens": 1000, "output_tokens": 200}, stop_reason=stop)


class Fake:
    """A stand-in for anthropic.Anthropic: remembers every request, answers what it is given or raises."""
    def __init__(self, reply=None, error=None):
        self.calls, self.reply, self.error, self.checked = [], reply or answer(), error, []
        self.messages = types.SimpleNamespace(create=self._create)
        self.models = types.SimpleNamespace(retrieve=self._retrieve)

    def with_options(self, **kw):
        return self

    def _create(self, **kw):
        self.calls.append(kw)
        if self.error:
            raise self.error
        return self.reply

    def _retrieve(self, model):
        self.checked.append(model)
        if self.error:
            raise self.error
        return {"id": model}


def named(name):
    """An error of the SDK by its class name only (claude.py reads the name, the tests need no SDK)."""
    return type(name, (Exception,), {})("request failed: please do not show me")


@pytest.fixture
def claude(server, monkeypatch, saved_state):
    c = server.claude
    monkeypatch.setitem(server.hub.state, "claude", True)
    monkeypatch.setitem(server.hub.state, "claude_month", 20.0)
    monkeypatch.setitem(server.hub.state, "claude_day", 5.0)
    c.book.update(path=None, pending=0.0)          # the ledger of this test's state folder
    c.status.update(st="unknown", what="", t=0.0, last_usd=0.0)
    fake = Fake()
    c.use_client(fake)
    yield types.SimpleNamespace(mod=c, fake=fake)
    c.use_client(None)
    c.book.update(path=None, pending=0.0)


def ledger(c) -> list:
    with open(c.ledger_path()) as f:
        return [json.loads(line) for line in f]


def test_a_request_is_answered_and_booked(claude):
    c = claude.mod
    out = c.ask("covj", "live", "You direct the visuals.", "the music is calm")
    assert out["text"] == "ok" and out["model"] == c.TIERS["live"][0]
    rec = ledger(c)
    assert len(rec) == 1 and rec[0]["what"] == "covj"
    assert rec[0]["usd"] == pytest.approx(c.cost(c.TIERS["live"][0], {"input_tokens": 1000, "output_tokens": 200}), abs=1e-6)
    assert c.spent()["month"] == pytest.approx(rec[0]["usd"], abs=1e-4) and c.status["st"] == "ready"
    call = claude.fake.calls[0]
    assert call["output_config"]["effort"] == "low"
    assert call["system"][0]["cache_control"] == {"type": "ephemeral"}       # the same system text for every request
    assert call["messages"] == [{"role": "user", "content": [{"type": "text", "text": "the music is calm"}]}]


def test_cost_from_usage_with_the_cache(server):
    c = server.claude
    u = {"input_tokens": 1_000_000, "output_tokens": 1_000_000, "cache_read_input_tokens": 1_000_000,
         "cache_creation_input_tokens": 1_000_000}
    assert c.cost("claude-haiku-5-5", u) == pytest.approx(0.10 + 0.50 + 0.01 + 0.125)
    assert c.cost("claude-opus-5-5", u, batch=True) == pytest.approx((4 + 20 + 0.2 + 5) / 2)
    assert c.cost("claude-unknown-9", u) == c.cost("claude-opus-5-5", u)       # unknown: priced like the dearest
    # the worst case is never below what the call can cost
    assert c.worst_case("claude-opus-5-5", 4000, 1, 2000) >= c.cost("claude-opus-5-5", {"input_tokens": 4000 + 1600,
                                                                                        "output_tokens": 2000})


def test_structured_answer(claude):
    claude.fake.reply = answer('{"prompt": "glass lilies", "calm": "still water"}')
    schema = {"type": "object", "properties": {"prompt": {"type": "string"}}, "required": ["prompt"]}
    out = claude.mod.ask("covj", "live", "sys", "now", schema=schema)
    assert out["data"]["prompt"] == "glass lilies"
    assert claude.fake.calls[0]["output_config"]["format"] == {"type": "json_schema", "schema": schema}
    claude.fake.reply = answer("not json")
    assert claude.mod.ask("covj", "live", "sys", "now", schema=schema) is None and claude.mod.status["st"] == "error"


def test_tool_calls_come_back_as_blocks(claude):
    claude.fake.reply = answer(blocks=[{"type": "text", "text": "Slower and bluer."},
                                       {"type": "tool_use", "id": "t1", "name": "set", "input": {"zoom": 0.002}},
                                       {"type": "thinking", "thinking": ""}], stop="tool_use")
    out = claude.mod.ask("words", "words", "sys", "slower please", tools=[{"name": "set", "input_schema": {"type": "object"}}])
    assert out["text"] == "Slower and bluer."
    assert out["blocks"][1] == {"type": "tool_use", "id": "t1", "name": "set", "input": {"zoom": 0.002}}
    assert len(out["blocks"]) == 2                                            # thinking is left out


def test_switched_off_asks_no_one(claude, server):
    server.hub.state["claude"] = False
    assert claude.mod.ask("covj", "live", "sys", "now") is None
    assert claude.fake.calls == [] and claude.mod.status["st"] == "off"
    assert claude.mod.check() == "off" and claude.fake.checked == []
    assert claude.mod.msg()["claude"]["st"] == "off"


def test_the_month_budget_stops_a_call_before_it_is_made(claude, server):
    c = claude.mod
    os.makedirs(os.path.dirname(c.ledger_path()), exist_ok=True)
    now = time.time()
    with open(c.ledger_path(), "w") as f:
        f.write(json.dumps({"t": now, "what": "plan", "model": "claude-opus-5-5", "usage": {}, "usd": 4.99}) + "\n")
        f.write(json.dumps({"t": now - 40 * 86400, "what": "plan", "usd": 50.0}) + "\n")   # another month: not counted
        f.write("not a line of the ledger\n")
    c.book.update(path=None)
    server.hub.state.update(claude_month=5.0, claude_day=5.0)
    assert c.spent()["month"] == pytest.approx(4.99) and c.spent()["day"] == pytest.approx(4.99)
    # an Opus request with 2000 tokens out costs up to 4 ct: it does not fit into the last cent
    assert c.ask("plan", "plan", "sys", "a night", max_tokens=2000) is None
    assert claude.fake.calls == [] and c.status["st"] == "budget"
    server.hub.state.update(claude_month=20.0, claude_day=20.0)
    assert c.ask("plan", "plan", "sys", "a night", max_tokens=2000) is not None


def test_the_day_budget_counts_too(claude, server):
    c = claude.mod
    server.hub.state.update(claude_month=20.0, claude_day=0.0)
    assert c.ask("covj", "live", "sys", "now") is None and c.status["st"] == "budget"
    assert claude.fake.calls == []


def test_calls_under_way_count_against_the_budget(claude, server):
    """Two co-VJ calls at the same time: the second sees the first one's worst case as spent."""
    c = claude.mod
    model = c.TIERS["plan"][0]
    worst = c.worst_case(model, 100, 0, 1000)
    server.hub.state.update(claude_month=worst * 1.5, claude_day=worst * 1.5)
    assert c._reserve(worst) and not c._reserve(worst)
    c._release(worst)
    assert c._reserve(worst)
    c._release(worst)


@pytest.mark.parametrize("error, state", [
    ("AuthenticationError", "noauth"), ("PermissionDeniedError", "noauth"), ("APIConnectionError", "offline"),
    ("APITimeoutError", "offline"), ("RateLimitError", "busy"), ("OverloadedError", "busy"),
    ("BadRequestError", "error")])
def test_without_claude_the_show_goes_on(claude, error, state, capsys):
    claude.fake.error = named(error)
    assert claude.mod.ask("covj", "live", "sys", "now") is None
    assert claude.mod.status["st"] == state
    assert claude.mod.book["pending"] == 0                 # nothing left reserved
    assert not os.path.exists(claude.mod.ledger_path())    # nothing answered, nothing booked
    assert "please do not show me" not in capsys.readouterr().out   # the error's text may quote a request


def test_no_sign_in_at_all(claude):
    claude.fake.error = TypeError("Could not resolve authentication method.")
    assert claude.mod.check() == "noauth"


def test_a_refusal_is_booked_but_not_used(claude):
    claude.fake.reply = answer("", stop="refusal")
    assert claude.mod.ask("covj", "live", "sys", "now") is None
    assert claude.mod.status["st"] == "refused" and len(ledger(claude.mod)) == 1   # it was paid for


def test_without_the_sdk(claude, monkeypatch):
    import builtins
    real = builtins.__import__
    monkeypatch.setattr(builtins, "__import__", lambda name, *a, **k: (_ for _ in ()).throw(ImportError(name))
                        if name == "anthropic" else real(name, *a, **k))
    claude.mod.use_client(None)
    assert claude.mod.ask("covj", "live", "sys", "now") is None and claude.mod.status["st"] == "nolib"


def test_check_is_free(claude):
    assert claude.mod.check() == "ready"
    assert claude.fake.checked == [claude.mod.TIERS["live"][0]] and claude.fake.calls == []
    assert not os.path.exists(claude.mod.ledger_path())


def test_only_dreams_own_pictures(claude):
    c = claude.mod
    out = c.ask("covj", "live", "sys", [c.Picture(b"\xff\xd8jpeg"), "what the stage shows"])
    assert out is not None
    img = claude.fake.calls[0]["messages"][0]["content"][0]
    assert img["type"] == "image" and img["source"]["media_type"] == "image/jpeg"
    with pytest.raises(TypeError):
        c.ask("covj", "live", "sys", [b"\xff\xd8a camera frame"])            # never raw bytes – only a Picture


def test_the_key_from_dream_env_and_never_anywhere_else(claude, monkeypatch, sandbox):
    c = claude.mod
    monkeypatch.delenv("DREAM_ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("DREAM_ENV", raising=False)
    os.makedirs(sandbox["DREAM_CONFIG_DIR"], exist_ok=True)
    with open(os.path.join(sandbox["DREAM_CONFIG_DIR"], "dream.env"), "w") as f:
        f.write("DREAM_PORT=7860\nexport DREAM_ANTHROPIC_API_KEY='sk-ant-test-0123'\n")
    assert c.read_key() == "sk-ant-test-0123"
    monkeypatch.setenv("DREAM_ANTHROPIC_API_KEY", "sk-ant-env-4567")
    assert c.read_key() == "sk-ant-env-4567"
    c.ask("covj", "live", "sys", "now")
    seen = json.dumps(c.msg()) + open(c.ledger_path()).read()
    assert "sk-ant" not in seen


def test_the_card_hears_it_only_with_control(server, claude, monkeypatch):
    posted = []
    monkeypatch.setattr(server.claude.outbox, "post", lambda sock, text: posted.append((sock, json.loads(text))) or True)
    socks = {r: object() for r in ("local", "control", "guest", "eyes")}
    for r, s in socks.items():
        monkeypatch.setitem(server.hub.roles, s, r)
        monkeypatch.setitem(server.hub.clients, s, "remote")
    claude.mod.ask("covj", "live", "sys", "now")
    heard = {next(r for r, s in socks.items() if s is sock) for sock, m in posted if "claude" in m}
    assert heard == {"local", "control"}
    m = posted[-1][1]["claude"]
    assert m["st"] == "ready" and m["month_cap"] == 20.0 and "models" in m


def test_dream_control_checks_and_a_guest_cannot(server, claude):
    first = ctl_session(server, "control", [{"claude_check": True}], lambda: claude.fake.checked)
    assert first and claude.mod.status["st"] == "ready"
    claude.fake.checked.clear()
    ctl_session(server, "guest", [{"claude_check": True}, {"set": {"claude": False, "claude_month": 100}}],
                lambda: True)
    time.sleep(0.2)
    assert claude.fake.checked == [] and server.hub.state["claude"] is True and server.hub.state["claude_month"] == 20.0


def test_the_budgets_are_settings_a_guest_cannot_touch(server):
    s = server.settings
    assert {"claude", "claude_month", "claude_day"} <= set(s.SETTINGS)
    assert not ({"claude", "claude_month", "claude_day"} & s.GUEST_KEYS)
    assert s.coerce("claude_month", 1e9) == 100.0 and s.coerce("claude_day", -3) == 0.0
