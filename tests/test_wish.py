"""The Claude field (#296, #307, wish.py): Claude (a fake client) gets the settings a wish may change as one tool and
sets them – only those settings, only inside their ranges; one sentence and a chip per change come back, "Undo" brings
the values from before; a new motif paints a fresh picture; a problem is answered from Dream's own numbers (never a
picture, an address or a name); without Claude the words become the prompt (the local model, here a stand-in) or, for a
problem, the rules answer; only this Mac and Dream Control may use it, a guest never. No network, no money."""
import asyncio
import json
import time
import types

import pytest

from test_claude import Fake, answer
from test_rights import ctl_session, saved_state, wait_until  # noqa: F401


def called(changes, said="Slower and bluer, with ink.", **more):
    return answer(blocks=[{"type": "tool_use", "id": "t1", "name": "set_settings",
                           "input": {"changes": changes, "said": said, **more}}], stop="tool_use")


DIAG = {"level": "bad", "what": "Only 0.4 pictures a second at size 1024.", "do": "Choose size 512 in Computing."}


def diagnosed(d=DIAG):
    return answer(blocks=[{"type": "tool_use", "id": "t1", "name": "diagnose", "input": d}], stop="tool_use")


@pytest.fixture
def wish(server, monkeypatch, saved_state):
    c, w = server.claude, server.wish
    monkeypatch.setitem(server.hub.state, "claude", True)
    monkeypatch.setitem(server.hub.state, "claude_month", 20.0)
    monkeypatch.setitem(server.hub.state, "claude_day", 5.0)
    for k, v in {"zoom": 0.008, "rot": 0.2, "hue": 2.0, "world": "classic", "backend": "local", "fx": "",
                 "prompt": "glowing fractal flowers", "master": 1.0, "mode": "dream", "running": True,
                 "model": "sd-turbo", "size": 1024, "quality": 2}.items():
        monkeypatch.setitem(server.hub.state, k, v)
    c.book.update(path=None, pending=0.0)
    fake = Fake(called({"zoom": 0.002, "hue": 6.0, "world": "ink"}))
    c.use_client(fake)
    monkeypatch.setattr(server.voice, "to_english_prompt", lambda text, local=False: "a calm blue lake, ink")
    stage = object()
    monkeypatch.setitem(server.hub.clients, stage, "stage")
    monkeypatch.setitem(server.hub.live, "fps", 0.4)
    monkeypatch.setitem(server.hub.live, "gpu_ms", 2300)
    monkeypatch.setitem(server.cloud.cloud_cache, "st", {"state": "off", "busy": False, "host": "203.0.113.7"})
    told = []

    async def broadcast(m, exclude=None):
        if "cmd" in m:                                   # what the stage is told to do (settings go their own way)
            told.append(m)
    monkeypatch.setattr(server.hub, "broadcast", broadcast)
    w.last.update(st="none", heard="", said="", changes=[], error="", before={})
    yield types.SimpleNamespace(mod=w, fake=fake, hub=server.hub, told=told, stage=stage)
    c.use_client(None)
    w.last.update(st="none", before={})


def test_claude_sets_the_settings_of_a_wish(wish, server):
    asyncio.run(wish.mod.wish("  langsamer und blauer,   mehr Tusche "))
    s = wish.hub.state
    assert s["zoom"] == 0.002 and s["hue"] == 6.0 and s["world"] == "ink"
    m = wish.mod.msg()["wish"]
    assert m["st"] == "done" and m["said"] == "Slower and bluer, with ink." and m["undo"] is True
    assert m["heard"] == "langsamer und blauer, mehr Tusche"
    assert ["zoom", 0.008, 0.002] in m["changes"] and ["world", "classic", "ink"] in m["changes"]
    call = wish.fake.calls[0]
    assert call["model"] == server.claude.TIERS["words"][0]
    assert call["tool_choice"] == {"type": "any"} and [t["name"] for t in call["tools"]] == ["set_settings", "diagnose", "question"]
    tool = call["tools"][0]
    fields = tool["input_schema"]["properties"]["changes"]["properties"]
    assert fields["zoom"]["minimum"] == -0.04 and fields["zoom"]["maximum"] == 0.06 and fields["world"]["enum"][0] == "classic"
    assert "backend" not in fields and "claude_month" not in fields and "size" not in fields and "mode" in fields
    text = call["messages"][0]["content"][0]["text"]
    assert "mehr Tusche" in text and '"zoom": 0.008' in text                # the wish and the current values
    assert '"pictures_per_s": 0.4' in text and "203.0.113.7" not in text    # Dream's numbers, never the cloud's address
    assert [p["type"] for p in call["messages"][0]["content"]] == ["text"]  # never a picture
    assert wish.told == [] and m["picture"] is False                       # no new motif: no picture


def test_only_allowed_settings_inside_their_ranges(wish):
    wish.fake.reply = called({"zoom": 9, "rot": "fast", "backend": "cloud", "claude_month": 100, "fx": "tunnel+laser",
                              "master": 1.0, "world": "mars"})
    asyncio.run(wish.mod.wish("fly in as fast as you can, use the cloud"))
    s = wish.hub.state
    assert s["zoom"] == 0.06 and s["rot"] == 0.2 and s["fx"] == "tunnel"   # clamped, refused, only known effects
    assert s["backend"] == "local" and s["claude_month"] == 20.0 and s["world"] == "classic"
    assert sorted(c[0] for c in wish.mod.msg()["wish"]["changes"]) == ["fx", "zoom"]   # master did not change
    assert sorted(wish.mod.msg()["wish"]["refused"]) == ["backend", "claude_month", "rot", "world"]   # shown, not claimed


def test_undo_brings_the_values_back(wish):
    asyncio.run(wish.mod.wish("slower"))
    asyncio.run(wish.mod.undo())
    s = wish.hub.state
    assert s["zoom"] == 0.008 and s["hue"] == 2.0 and s["world"] == "classic"
    m = wish.mod.msg()["wish"]
    assert m["st"] == "undone" and m["undo"] is False and ["zoom", 0.002, 0.008] in m["changes"]
    asyncio.run(wish.mod.undo())                                            # once only
    assert s["zoom"] == 0.008


def test_nothing_fits(wish):
    wish.fake.reply = called({}, said="No setting makes cakes.")
    asyncio.run(wish.mod.wish("bake me a cake"))
    m = wish.mod.msg()["wish"]
    assert m["st"] == "nothing" and m["said"] == "No setting makes cakes." and m["undo"] is False


@pytest.mark.parametrize("off", ["switch", "error", "text"])
def test_without_claude_the_words_become_the_prompt(wish, server, off):
    from test_claude import named
    if off == "switch":
        server.hub.state["claude"] = False
    elif off == "error":
        wish.fake.error = named("APIConnectionError")
    else:
        wish.fake.reply = answer("I would make it calmer.")                 # no tool call
    asyncio.run(wish.mod.wish("ein ruhiger blauer See"))
    m = wish.mod.msg()["wish"]
    assert wish.hub.state["prompt"] == "a calm blue lake, ink" and m["st"] == "fallback" and m["undo"] is True
    assert m["error"] == {"switch": "off", "error": "offline", "text": "error"}[off]
    if off == "switch":
        assert wish.fake.calls == []


def test_control_wishes_a_guest_neither_hears_nor_wishes(wish, server, monkeypatch):
    posted = []
    monkeypatch.setattr(wish.mod.outbox, "post", lambda sock, text: posted.append((sock, json.loads(text))) or True)
    socks = {r: object() for r in ("local", "control", "guest")}
    for r, s in socks.items():
        monkeypatch.setitem(server.hub.roles, s, r)
        monkeypatch.setitem(server.hub.clients, s, "remote")
    wish.mod.tell()
    assert {next(r for r, s in socks.items() if s is sock) for sock, m in posted if "wish" in m} == {"local", "control"}
    for d in (server.hub.roles, server.hub.clients):
        for s in socks.values():
            d.pop(s, None)
    monkeypatch.undo()
    ctl_session(server, "guest", [{"wish": "make it wild"}, {"wish_undo": True}], lambda: True)
    time.sleep(0.2)
    assert wish.fake.calls == [] and server.hub.state["zoom"] == 0.008
    ctl_session(server, "control", [{"wish": "slower"}], lambda: server.hub.state["zoom"] == 0.002)
    assert wish.mod.msg()["wish"]["st"] == "done"


def test_every_wishable_setting_is_described(server):
    w = server.wish
    assert all(w.WHAT[k] for k in w.WHAT) and "prompt" in w.WHAT
    assert not set(w.WHAT) & {"backend", "cloud_bridge", "model", "size", "cam_device", "flow_device", "flow_kind",
                              "dance_kind", "claude", "claude_month", "claude_day", "words_local", "wled_host", "hue_bridge", "playlist",
                              "style_ref", "calib", "dance_set", "dance_profile", "flow_profile", "seed"}
    assert {"mode", "move_mode", "auto", "music", "wled", "hue_lamps"} <= set(w.WHAT)   # all uncritical ones
    assert "running" not in w.WHAT                                          # never pause (the owner, 2026-12-03)


def test_a_new_motif_paints_a_picture_and_undo_brings_the_input_back(wish):
    wish.fake.reply = called({"prompt": "black and white film noir, a detective in the rain"}, "Film noir.", picture=True)
    asyncio.run(wish.mod.wish("schwarz-weiß, Film noir"))   # a German wish
    m = wish.mod.msg()["wish"]
    assert m["picture"] is True and m["st"] == "done"
    assert wish.told == [{"cmd": "make", "arg": {"kind": "img", "prompt": "black and white film noir, a detective in the rain"}}]
    wish.hub.state["mode"] = "img"                                          # the stage fed the picture in
    asyncio.run(wish.mod.undo())
    assert wish.hub.state["mode"] == "dream" and wish.hub.state["prompt"] == "glowing fractal flowers"


def test_a_new_picture_of_the_same_motif(wish):
    """Test on the Mac, 2026-12-03: "paint a new picture" – Claude put the flag among the changes, Dream refused it."""
    for reply in (called({}, "A new picture.", picture=True), called({"picture": True}, "A new picture.")):
        wish.told.clear()
        wish.fake.reply = reply
        asyncio.run(wish.mod.wish("mal ein neues Bild"))
        m = wish.mod.msg()["wish"]
        assert m["picture"] is True and m["st"] == "done" and m["refused"] == []
        assert wish.told == [{"cmd": "make", "arg": {"kind": "img", "prompt": "glowing fractal flowers"}}]


def test_no_picture_unless_asked(wish):
    wish.fake.reply = called({"zoom": 0.002}, "Slower.")
    asyncio.run(wish.mod.wish("langsamer"))
    assert wish.told == [] and wish.mod.msg()["wish"]["picture"] is False


def test_a_problem_is_answered_from_the_numbers(wish):
    wish.fake.reply = diagnosed()
    asyncio.run(wish.mod.wish("es ruckelt"))
    m = wish.mod.msg()["wish"]
    assert m["st"] == "diagnose" and m["level"] == "bad" and m["said"] == DIAG["what"] and m["do"] == DIAG["do"]
    assert m["changes"] == [] and m["undo"] is False and wish.hub.state["zoom"] == 0.008


def test_a_bad_diagnosis_is_not_taken(wish):
    wish.fake.reply = diagnosed({"level": "panic", "what": "x", "do": "y"})
    wish.hub.state["claude"] = True
    asyncio.run(wish.mod.wish("es ruckelt"))
    m = wish.mod.msg()["wish"]
    assert m["st"] == "rules" and m["error"] == "error"


@pytest.mark.parametrize("case,level,word", [
    ("two", "bad", "more than one stage"), ("nostage", "bad", "no stage"), ("paused", "ok", "paused"),
    ("swap", "bad", "memory"), ("big", "bad", "size"), ("smooth", "ok", "smoothly")])
def test_without_claude_the_rules_answer_a_problem(wish, server, monkeypatch, case, level, word):
    server.hub.state["claude"] = False
    if case == "two":
        monkeypatch.setitem(server.hub.clients, object(), "stage")
    elif case == "nostage":
        server.hub.clients.pop(wish.stage)
    elif case == "paused":
        server.hub.state["running"] = False
    elif case == "swap":
        monkeypatch.setattr(server.render_api, "stats", lambda: {"mem_warn": True})
    elif case == "smooth":
        server.hub.live["fps"] = 3.0
    asyncio.run(wish.mod.wish("warum ruckelt es?"))
    m = wish.mod.msg()["wish"]
    assert wish.fake.calls == [] and m["st"] == "rules" and m["error"] == "off"
    assert m["level"] == level and word in m["said"].lower()


# ---------- #308: a question, answered from the README ----------
class Seq(Fake):
    """Answers one reply after the other (the wish's request, then the manual's)."""
    def _create(self, **kw):
        self.calls.append(kw)
        if self.error:
            raise self.error
        return self.reply.pop(0) if isinstance(self.reply, list) else self.reply


def asked(about="output on the projector"):
    return answer(blocks=[{"type": "tool_use", "id": "t1", "name": "question", "input": {"about": about}}], stop="tool_use")


def answered(**inp):
    return answer(blocks=[{"type": "tool_use", "id": "t2", "name": "answer", "input": inp}], stop="tool_use")


@pytest.fixture
def ask(wish, server, monkeypatch):
    fake = Seq()
    server.claude.use_client(fake)
    monkeypatch.setitem(server.wish.i18n.fallback, "lang", "en")
    wish.fake = fake
    wish.mod.last.update(section="", offer={})
    yield wish


def test_a_question_is_answered_from_the_readme(ask, server):
    ask.fake.reply = [asked(), answered(said="Open the output window and drag it onto the projector.",
                                       section="Output on a projector or second monitor (16:9)", open="output",
                                       changes={"master": 0.8, "backend": "cloud"})]
    asyncio.run(ask.mod.wish("How do I get the picture onto the projector?"))
    m = ask.mod.msg()["wish"]
    assert m["st"] == "answer" and m["said"].startswith("Open the output window")
    assert m["section"] == "Output on a projector or second monitor (16:9)"
    assert m["offer"] == {"changes": [["master", 1.0, 0.8]], "open": "output"}      # never the cloud
    first, second = ask.fake.calls
    assert [t["name"] for t in first["tools"]] == ["set_settings", "diagnose", "question"]
    system = second["system"][0]
    assert "## Output on a projector or second monitor (16:9)" in system["text"]    # the whole manual …
    assert system["cache_control"] == {"type": "ephemeral"}                         # … cached
    assert second["tool_choice"] == {"type": "tool", "name": "answer"}
    assert second["model"] == server.claude.TIERS["words"][0]
    assert server.hub.state["master"] == 1.0 and ask.told == []                     # nothing done before "Do it"
    asyncio.run(ask.mod.do_offer())
    m = ask.mod.msg()["wish"]
    assert server.hub.state["master"] == 0.8 and m["st"] == "done" and m["undo"] is True
    assert m["section"] == "Output on a projector or second monitor (16:9)"
    asyncio.run(ask.mod.undo())
    assert server.hub.state["master"] == 1.0


def test_the_stage_language_chooses_the_manual_and_a_wrong_section_is_dropped(ask, server, monkeypatch):
    monkeypatch.setitem(server.wish.i18n.fallback, "lang", "de")
    ask.fake.reply = [asked(), answered(said="Gibt es nicht.", section="Kaffee kochen")]
    asyncio.run(ask.mod.wish("Kann Dream Kaffee kochen?"))
    m = ask.mod.msg()["wish"]
    assert "## Ausgabe auf Beamer oder zweitem Monitor (16:9)" in ask.fake.calls[1]["system"][0]["text"]   # the German manual
    assert m["st"] == "answer" and m["section"] == "" and m["offer"] == {}
    asyncio.run(ask.mod.do_offer())                                                 # nothing to do
    assert ask.mod.msg()["wish"]["st"] == "answer"


@pytest.mark.parametrize("off", ["switch", "second"])
def test_without_claude_a_question_gets_the_sections(ask, server, monkeypatch, off):
    monkeypatch.setitem(server.wish.i18n.fallback, "lang", "de")
    if off == "switch":
        server.hub.state["claude"] = False
    else:
        ask.fake.reply = [asked(), answer("no tool")]
    asyncio.run(ask.mod.wish("Wie kommt die Ausgabe auf den Beamer?"))   # a German question
    m = ask.mod.msg()["wish"]
    assert m["st"] == "hint" and "Ausgabe auf Beamer oder zweitem Monitor (16:9)" in m["section"].split(" · ")   # the German manual
    assert server.hub.state["prompt"] == "glowing fractal flowers"                  # a question never becomes the prompt


def test_the_sections_of_the_manual(server):
    w = server.wish
    s = w.sections("# Top\n## One\ntext\n```\n## not a heading\n```\n### Two\nmore\n")
    assert [t for t, _ in s] == ["One", "Two"] and "not a heading" in s[0][1]
    assert w.hint("how does the output reach the projector", "en")[0] == "Output on a projector or second monitor (16:9)"
    assert w.hint("", "en") == []


def test_the_offer_is_control_only(ask, server):
    ask.fake.reply = [asked(), answered(said="Dimmer.", section="", changes={"master": 0.5})]
    asyncio.run(ask.mod.wish("how can I dim the output?"))
    ctl_session(server, "guest", [{"wish_do": True}], lambda: True)
    time.sleep(0.2)
    assert server.hub.state["master"] == 1.0
    ctl_session(server, "control", [{"wish_do": True}], lambda: server.hub.state["master"] == 0.5)


def test_words_switch_the_input_and_the_autopilot(wish):
    wish.fake.reply = called({"mode": "cam", "auto": True}, "Camera, autopilot on.")
    asyncio.run(wish.mod.wish("Schalte auf Kamera, Autopilot an"))
    s = wish.hub.state
    assert s["mode"] == "cam" and s["auto"] is True
    assert wish.mod.msg()["wish"]["refused"] == []
    asyncio.run(wish.mod.undo())
    assert s["mode"] == "dream" and s["auto"] is False


def test_claude_never_pauses_or_blacks_out(wish):
    """The owner, 2026-12-03: Claude declined a wish and paused the dream instead – pause and blackout are never
    Claude's (not even when asked)."""
    wish.fake.reply = called({"running": False, "master": 0.0}, "I won't make that, so I paused Dream.")
    asyncio.run(wish.mod.wish("pausiere und mach Blackout"))
    s, m = wish.hub.state, wish.mod.msg()["wish"]
    assert s["running"] is True and s["master"] == 1.0
    assert m["st"] == "nothing" and m["said"] == "" and m["held"] == ["master"] and m["refused"] == ["running"]
    assert "running" not in wish.fake.calls[0]["tools"][0]["input_schema"]["properties"]["changes"]["properties"]
    assert "never pause the" in wish.fake.calls[0]["system"][0]["text"]
    wish.fake.reply = called({"master": 0.4}, "Darker.")
    asyncio.run(wish.mod.wish("dunkler"))
    assert s["master"] == 0.4


def test_claude_is_told_how_to_show_more_of_the_camera():
    """Test on the Mac, 2026-12-03: "more of the camera picture" – Claude did not find the settings for it."""
    import wish as w
    assert "mix up and transformation down" in w.SYSTEM
    assert "source stays recognisable" in w.WHAT["strength"] and "transformation is low" in w.WHAT["mix"]
