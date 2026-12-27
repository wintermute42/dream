"""Claude as the director (#368, director.py): the plan of the autopilot's next chapters. The gate (`normalise`) lets
no value outside the catalog through; Claude (a fake client) first, then the local model (a stand-in), else nothing;
"Words only on this Mac" asks no Claude; a picture of Dream's output goes only to Claude and never while the input is
the camera; only this Mac and Dream Control may ask, one request at a time and not more often than every 20 s. No
network, no money."""
import asyncio
import base64
import json
import time
import types

import pytest

from test_claude import Fake, answer, named
from test_rights import ctl_session, saved_state, wait_until  # noqa: F401

MOTIF = "a forest of glass ferns under a violet moon, slow mist between the stems"


def chapter(**over):
    c = {"title": "Glass forest", "why": "The forest breathes; then its light turns to water.", "motif": MOTIF,
         "inspire": ["moon"], "world": "deepsea", "style": "", "move": "drift", "layer": "", "body": "", "light": "",
         "colour": "calm", "arc": "rise", "secs": 180,
         "variations": [{"vary": "light", "to": "water", "say": "Water light over the ferns"},
                        {"vary": "layer", "to": "mirror", "say": "The forest mirrors itself"}]}
    c.update(over)
    return c


def planned(*chapters):
    return answer(json.dumps({"chapters": list(chapters)}))


@pytest.fixture
def d(server, monkeypatch, saved_state):
    c = server.claude
    monkeypatch.setitem(server.hub.state, "claude", True)
    monkeypatch.setitem(server.hub.state, "claude_month", 20.0)
    monkeypatch.setitem(server.hub.state, "claude_day", 5.0)
    monkeypatch.setitem(server.hub.state, "words_local", False)
    monkeypatch.setitem(server.hub.state, "mode", "dream")
    c.book.update(path=None, pending=0.0)
    fake = Fake(planned(chapter()))
    c.use_client(fake)
    local = types.SimpleNamespace(calls=[], answer=None)

    def local_model(prompt, temperature, timeout):
        local.calls.append(prompt)
        return local.answer
    monkeypatch.setattr(server.words, "local", local_model)
    server.director.gate.update(t=-1e9, task=None)
    yield types.SimpleNamespace(mod=server.director, fake=fake, local=local)
    c.use_client(None)
    server.director.gate.update(t=-1e9, task=None)


def ctx(**over):
    return {"level": 0.3, "lang": "de", "music": "", "played": [], "sight": "", "wish": "", "count": 2, **over}


# ---------- the gate ----------
def test_a_good_chapter_passes_as_it_is(server):
    n = server.director.normalise({"chapters": [chapter()]})
    assert len(n) == 1 and n[0]["v"] == 1 and n[0]["world"] == "deepsea" and n[0]["motif"] == MOTIF
    assert [v["vary"] for v in n[0]["variations"]] == ["light", "layer"]


def test_nonsense_is_no_plan(server):
    norm = server.director.normalise
    for junk in (None, "plan", 3, {"chapters": "x"}, [None, 1, "a", []], {"no": []}):
        assert norm(junk) == []
    assert norm([chapter(title="")]) == []                        # no title
    assert norm([chapter(motif="ferns")]) == []                   # a motif of one word is none
    assert norm([chapter(variations=[])]) == []                   # a theme without variations
    assert norm([chapter(variations=[{"vary": "zoom", "to": "1"}, {"vary": "world", "to": "lava"},
                                     {"vary": "world", "to": "deepsea"}])]) == []   # unknown, out of catalog, no change


def test_values_outside_the_catalog_are_repaired(server):
    cat = server.director.catalog()
    n = server.director.normalise([chapter(world="lava", style="oil", move="warp", layer="kaleido+mirror", body="x",
                                           light="strobe", colour="neon", arc="up", secs=9999,
                                           title="T" * 200, why="W " * 200, inspire=["a", "b", "c", 5],
                                           motif=" ".join(["fern"] * 50),
                                           variations=[{"vary": "layer", "to": "strobe"},
                                                       {"vary": "world", "to": "INK", "say": "S" * 300}])])[0]
    assert (n["world"], n["style"], n["move"], n["layer"], n["body"], n["light"]) == ("", "", "drift", "", "", "")
    assert (n["colour"], n["arc"], n["secs"]) == ("shift", "wave", 360)
    assert len(n["title"]) <= 60 and len(n["why"]) <= 140 and n["inspire"] == ["a", "b"]
    assert len(n["motif"].split()) == 30
    assert n["variations"] == [{"vary": "world", "to": "ink", "say": "S" * 80}]
    for k, vals in cat.items():
        assert n[k] in vals or n[k] == ""
    assert server.director.normalise([chapter(secs=1)])[0]["secs"] == 60
    assert server.director.normalise([chapter(secs="nan")])[0]["secs"] == 180
    assert server.director.normalise([chapter(style="aquarell")])[0]["style"] == "watercolour"   # an old key


def test_at_most_four_chapters_and_five_variations(server):
    vs = [{"vary": "world", "to": w} for w in ("ink", "etching", "aurora", "smoke", "fractal", "yantra", "geometry")]
    n = server.director.normalise([chapter(title=f"C{i}", variations=vs) for i in range(9)])
    assert len(n) == 4 and all(len(c["variations"]) == 5 for c in n)


def test_a_motif_variation_is_a_prompt(server):
    n = server.director.normalise([chapter(variations=[{"vary": "motif", "to": "moon"},
                                                       {"vary": "motif", "to": "the ferns turn to coral in a slow warm current"}])])
    assert n[0]["variations"] == [{"vary": "motif", "to": "the ferns turn to coral in a slow warm current", "say": ""}]


def test_the_catalog_comes_from_the_settings(server):
    cat, s = server.director.catalog(), server.settings
    assert set(cat["world"]) == set(s.WORLDS) and set(cat["body"]) == set(s.BODY_LOOKS)
    assert set(cat["light"]) == set(s.LIGHT_WAYS) and set(cat["layer"]) == set(server.director.playlists.FX)
    assert set(cat["style"]) == set(server.director.playlists.PICTURE_STYLES)


def test_the_context_is_made_safe(server):
    c = server.director.context({"level": 7, "lang": "fr", "count": 9, "music": "x" * 999, "played": [{"title": 3}] * 30,
                                 "picture": "not a picture", "id": {"a": 1}})
    assert (c["level"], c["lang"], c["count"], len(c["music"]), len(c["played"])) == (1.0, "en", 3, 200, 12)
    assert c["picture"] is None and c["id"] is None
    assert server.director.context("junk")["level"] == 0.5


# ---------- what the model is asked ----------
def test_asking_tells_the_job_and_the_moment(server):
    system, text = server.director.asking(server.director.context(ctx(level=0.9, music="fast techno, a drop soon",
                                                                      played=[{"title": "Ink sea", "world": "ink"}],
                                                                      wish="more red")))
    assert "exactly one" in system and "one abstracting layer" in system and "Never a strobe" in system
    assert "deepsea" in system and "kaleido" in system and "henna" in system
    assert "wild" in text and "fast techno" in text and "Ink sea" in text and "more red" in text and "de" in text


# ---------- the way to the plan ----------
def test_claude_plans(d, server):
    out = asyncio.run(d.mod.plan(d.mod.context(ctx())))
    assert out["by"] == "claude" and out["state"] == "ready" and out["plan"][0]["title"] == "Glass forest"
    call = d.fake.calls[0]
    assert call["model"] == server.claude.TIERS["words"][0]
    assert call["output_config"]["format"]["type"] == "json_schema"
    assert [p["type"] for p in call["messages"][0]["content"]] == ["text"]
    assert d.local.calls == []


@pytest.mark.parametrize("off", ["switch", "error", "junk", "budget"])
def test_without_claude_the_local_model_plans(d, server, off):
    if off == "switch":
        server.hub.state["claude"] = False
    elif off == "error":
        d.fake.error = named("APIConnectionError")
    elif off == "junk":
        d.fake.reply = planned({"title": "nothing valid"})
    else:
        server.hub.state["claude_day"] = 0.0
    d.local.answer = "Here is the plan:\n```json\n" + json.dumps({"chapters": [chapter(title="Local")]}) + "\n```\nEnjoy!"
    out = asyncio.run(d.mod.plan(d.mod.context(ctx())))
    assert out["by"] == "local" and out["plan"][0]["title"] == "Local"
    assert out["state"] == {"switch": "off", "error": "offline", "junk": "error", "budget": "budget"}[off]
    assert server.words.route["way"] == "local" and server.words.route["what"] == "director"


def test_neither_answers_no_plan(d, server):
    d.fake.error = named("APIConnectionError")
    d.local.answer = "I cannot do that."
    out = asyncio.run(d.mod.plan(d.mod.context(ctx())))
    assert out == {"plan": [], "by": "", "state": "offline"}


def test_words_only_on_this_mac_never_asks_claude(d, server):
    server.hub.state["words_local"] = True
    d.local.answer = json.dumps([chapter()])
    pic = base64.b64encode(b"\xff\xd8\xff\xe0" + b"0" * 100).decode()
    out = asyncio.run(d.mod.plan(d.mod.context(ctx(picture=pic))))
    assert d.fake.calls == [] and out["by"] == "local" and out["state"] == "local"
    assert "\xff\xd8" not in d.local.calls[0] and pic not in d.local.calls[0]


def test_read_json_is_tolerant(server):
    rj = server.director.read_json
    assert rj('ok {"a": [1, {"b": 2}]} bye') == {"a": [1, {"b": 2}]}
    assert rj("[1, 2]") == [1, 2] and rj("no json {here") is None and rj(None) is None


# ---------- the picture ----------
JPEG = b"\xff\xd8\xff\xe0" + b"\x00" * 200


@pytest.mark.parametrize("mode,sent", [("dream", True), ("img", False), ("vid", False), ("cam", False), ("flow", False)])
def test_the_picture_goes_only_to_claude_and_never_with_the_camera(d, server, mode, sent):
    server.hub.state["mode"] = mode
    asyncio.run(d.mod.plan(d.mod.context(ctx(picture="data:image/jpeg;base64," + base64.b64encode(JPEG).decode()))))
    kinds = [p["type"] for p in d.fake.calls[0]["messages"][0]["content"]]
    assert kinds == (["image", "text"] if sent else ["text"])


def test_only_a_small_jpeg_is_a_picture(server):
    ctx_of = server.director.context
    assert ctx_of({"picture": base64.b64encode(JPEG).decode()})["picture"] == JPEG
    assert ctx_of({"picture": base64.b64encode(b"\x89PNG" + b"0" * 50).decode()})["picture"] is None
    big = b"\xff\xd8\xff" + b"0" * (server.director.PICTURE_MAX + 10)
    assert ctx_of({"picture": base64.b64encode(big).decode()})["picture"] is None


# ---------- /ctl: rights and the throttle ----------
def test_one_request_at_a_time_and_a_gap(d, server, monkeypatch):
    posted = []
    monkeypatch.setattr(d.mod.outbox, "post", lambda sock, text: posted.append(json.loads(text)) or True)

    async def run():
        sock = object()
        d.mod.request(sock, {**ctx(), "id": 7})
        d.mod.request(sock, ctx())                    # under way: refused at once
        await d.mod.gate["task"]
        d.mod.request(sock, ctx())                    # answered, but too soon
    asyncio.run(run())
    states = [p["director"]["state"] for p in posted]
    assert states == ["busy", "ready", "wait"]
    assert posted[1]["director"]["id"] == 7 and posted[1]["director"]["by"] == "claude"
    assert 0 < posted[2]["director"]["retry"] <= d.mod.GAP and len(d.fake.calls) == 1
    d.mod.gate["t"] -= d.mod.GAP                       # 20 s later: may ask again
    assert d.mod.busy() == ""


def test_the_request_never_waits_in_the_ctl_loop(d, server, monkeypatch):
    slow = asyncio.Event()

    async def plan(c):
        await slow.wait()
        return {"plan": [], "by": "", "state": "ready"}
    monkeypatch.setattr(d.mod, "plan", plan)
    monkeypatch.setattr(d.mod.outbox, "post", lambda sock, text: True)

    async def run():
        t = time.monotonic()
        d.mod.request(object(), ctx())                # returns at once; the plan runs beside
        assert time.monotonic() - t < 0.1 and not d.mod.gate["task"].done()
        slow.set()
        await d.mod.gate["task"]
    asyncio.run(run())


@pytest.mark.parametrize("role,asked", [("guest", False), ("eyes", False), ("control", True), ("local", True)])
def test_only_this_mac_and_dream_control_may_ask(d, server, monkeypatch, role, asked):
    got = []
    monkeypatch.setattr(d.mod, "request", lambda sock, raw: got.append(raw))
    ctl_session(server, role, [{"director": {"ask": ctx()}}, {"set": {"zoom": 0.01}}],
                lambda: bool(got) if asked else True)
    time.sleep(0.2)
    assert bool(got) is asked


def test_the_answer_goes_to_the_one_who_asked(d, server):
    with server_ws(server, "local") as ws:
        ws.send_text(json.dumps({"director": {"ask": {**ctx(), "id": "a1"}}}))
        m = until(ws, "director")
    assert m["director"]["id"] == "a1" and m["director"]["by"] == "claude" and m["director"]["plan"][0]["v"] == 1


def server_ws(server, role):
    from test_rights import client, ws_url
    return client(server, role).websocket_connect(ws_url(server, "/ctl", role))


def until(ws, key, n=200):
    for _ in range(n):
        m = ws.receive_json()
        if key in m:
            return m
    raise AssertionError(f"no {key} message")


def test_an_endless_length_and_a_bare_chapter_are_repaired(d, server):
    ch = {"title": "A", "why": "b", "motif": "a wide quiet sea under a pale morning sky", "move": "drift", "colour": "calm",
          "arc": "wave", "secs": float("inf"), "variations": [{"vary": "colour", "to": "vivid", "say": "c"}]}
    out = d.mod.normalise(ch)
    assert len(out) == 1 and out[0]["secs"] == 180


# ---------- #371: the director explains how it does it ----------
def test_an_explanation_passes_only_known_keys_and_few_steps(server):
    d = server.director
    out = d.explain_gate_of({"say": "x" * 500, "steps": [{"keys": ["zoom", "rm -rf", "zoom", "rot", "hue", "mix"], "say": "the camera travels"},
                                                         {"keys": ["nonsense"], "say": "dropped"}, {"keys": ["hue"], "say": ""}, "junk",
                                                         *[{"keys": ["hue"], "say": f"s{i}"} for i in range(9)]]})
    assert len(out["say"]) <= 200
    assert out["steps"][0] == {"keys": ["zoom", "rot"], "say": "the camera travels"}
    assert len(out["steps"]) == d.EXPLAIN_STEPS and all(set(s["keys"]) <= set(d.EXPLAIN_KEYS) for s in out["steps"])
    assert d.explain_gate_of("nonsense") == {"say": "", "steps": []}


def test_without_a_model_the_rule_explains_what_is_led_and_acts_now(server, monkeypatch):
    d = server.director
    for k, v in {"zoom": 0.02, "rot": 0.0, "strength": 0.5, "depth_light": 0.0}.items():
        monkeypatch.setitem(server.hub.state, k, v)          # (the server is shared: the values go back after the test)
    ctx = d.explain_context({"title": "A lighthouse", "leads": ["zoom", "rot", "strength", "depth_light", "bogus"], "lang": "en", "q": "how?", "id": 7})
    assert ctx["leads"] == ["zoom", "rot", "strength", "depth_light"] and ctx["id"] == 7
    out = d.explain_by_rule(ctx)
    assert [s["keys"] for s in out["steps"]] == [["strength"], ["zoom"]]        # what is at zero does nothing now
    assert out["say"] == "A lighthouse"


def test_words_only_on_this_mac_never_asks_claude_to_explain(server, monkeypatch):
    d = server.director
    monkeypatch.setitem(server.hub.state, "words_local", True)
    monkeypatch.setattr(d.claude, "ask", lambda *a, **k: (_ for _ in ()).throw(AssertionError("asked")))
    assert d.explain_sync(d.explain_context({"leads": ["strength"]}))["by"] == "rules"


def test_claude_explains_with_the_stronger_tier_and_no_picture(server, monkeypatch):
    d = server.director
    seen = {}
    def ask(what, tier, system, content, **kw):
        seen.update(tier=tier, content=content)
        return {"data": {"say": "A slow fall", "steps": [{"keys": ["zoom"], "say": "the pull inwards"}]}}
    monkeypatch.setitem(server.hub.state, "words_local", False)
    monkeypatch.setattr(d.claude, "ask", ask)
    out = d.explain_sync(d.explain_context({"leads": ["zoom"], "title": "T"}))
    assert out["by"] == "claude" and out["steps"][0]["keys"] == ["zoom"]
    assert seen["tier"] == "plan" and isinstance(seen["content"], str)


def test_a_window_that_comes_later_hears_the_autopilot_at_once(server, monkeypatch):
    from test_rights import client, ws_url
    import json as _json
    monkeypatch.setattr(server.hub, "live", dict(server.hub.live))
    st = {"on": True, "level": 0.5, "leads": ["zoom"], "held": {}, "title": "A lighthouse", "part": 1, "parts": 3}
    with client(server, "local").websocket_connect(ws_url(server, "/ctl", "local") + "?role=stage") as stage:
        stage.receive_json()
        stage.send_text(_json.dumps({"cmd": "autostate", "arg": st}))
        for _ in range(100):
            if server.hub.live.get("autostate") == st:
                break
            time.sleep(0.02)
        with client(server, "control").websocket_connect(ws_url(server, "/ctl", "control")) as ctl:
            m = until(ctl, "cmd")
            while m.get("cmd") != "autostate":
                m = until(ctl, "cmd")
            assert m["arg"] == st
    for _ in range(100):
        if "autostate" not in server.hub.live:
            break
        time.sleep(0.02)
    assert "autostate" not in server.hub.live                      # the stage is gone: so is what it led
