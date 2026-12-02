"""The night's dramaturgy (#295, dramaturgy.py): a plan made by Claude (a fake client) or, without it, by rules from
the lines of the notes; the act that plays by the clock (past midnight, before the first act, after the night); what an
act sets; a hand that wins; the live shading with the room's numbers (sense.py); who hears the plan and who may make or
play it. No network, no money."""
import asyncio
import json
import os
import time
import types

import pytest

from test_claude import Fake, answer
from test_rights import ctl_session, saved_state, wait_until  # noqa: F401

NOTES = "21:00 Ankommen, ruhig\n22:30 dancing starts\n23:30 fire show – peak\n01:00 chill-out to the end"
PLAN = {"title": "A night", "acts": [
    {"at": "21:00", "mins": 90, "name": "Arrival", "mood": "warm", "prompt": "misty lake at dawn, glass lilies",
     "calm": "still water", "wild": "storm waves", "world": "aurora", "fx": "", "colour": "#4a6cff", "energy": 0.2, "peak": False},
    {"at": "23:30", "mins": 60, "name": "Fire", "mood": "hot", "prompt": "molten copper rings spinning in darkness",
     "calm": "embers", "wild": "sparks", "world": "etching", "fx": "tunnel", "colour": "#ff5a1f", "energy": 0.95, "peak": True},
    {"at": "01:00", "mins": 120, "name": "Chill", "mood": "soft", "prompt": "ink clouds blooming in water",
     "calm": "slow ink", "wild": "swirling ink", "world": "ink", "fx": "", "colour": "#203a8f", "energy": 0.15, "peak": False}]}


@pytest.fixture
def night(server, monkeypatch, saved_state):
    d, c = server.dramaturgy, server.claude
    monkeypatch.setitem(server.hub.state, "claude", True)
    monkeypatch.setitem(server.hub.state, "claude_month", 20.0)
    monkeypatch.setitem(server.hub.state, "claude_day", 5.0)
    c.book.update(path=None, pending=0.0)
    fake = Fake(answer(json.dumps(PLAN)))
    c.use_client(fake)

    async def glide(goal):                         # the glide's end at once (no task outlives the test's loop)
        await server.hub.apply(goal, by="glide")
    monkeypatch.setattr(server.hub, "glide_to", glide)
    monkeypatch.setattr(server.hub, "hand_at", {})
    d.night.update(plan=None, idx=-1, st="none", error="", shade=None, shade_at=0.0, clock_idx=None)
    server.sense.room.update(t=0.0, music=None, move=None, history=[])
    yield types.SimpleNamespace(mod=d, fake=fake, hub=server.hub)
    c.use_client(None)
    d.night.update(plan=None, idx=-1, st="none", clock_idx=None)


def test_act_by_the_clock(server):
    d = server.dramaturgy
    acts = [{"at": "21:00"}, {"at": "23:30"}, {"at": ""}, {"at": "01:00", "mins": 120}]
    m = lambda hhmm: d.minutes(hhmm)                                     # noqa: E731
    assert d.act_at(acts, m("20:59")) == -1                              # before the night
    assert d.act_at(acts, m("21:00")) == 0
    assert d.act_at(acts, m("23:45")) == 1                               # an act without a time never comes by the clock
    assert d.act_at(acts, m("00:30")) == 1                               # past midnight: the same night
    assert d.act_at(acts, m("02:30")) == 3
    assert d.act_at(acts, m("04:01")) == -1                              # three hours after the last act: over
    assert d.act_at([{"at": ""}], m("22:00")) == -1


def test_plan_by_rules_from_the_lines(server):
    d = server.dramaturgy
    p = d.plan_by_rules(NOTES)
    assert [a["at"] for a in p["acts"]] == ["21:00", "22:30", "23:30", "01:00"]
    assert [a["energy"] for a in p["acts"]] == [0.2, 0.5, 0.9, 0.2]       # "ruhig" calm, "peak" high, "end" calm
    assert p["acts"][2]["peak"] and p["by"] == "rules" and p["acts"][0]["prompt"] == "Ankommen, ruhig"
    assert d.plan_by_rules("   \n\n") is None


def test_a_plan_is_cleaned(server):
    d = server.dramaturgy
    p = d.clean_plan({"acts": [{"at": "25:99", "name": "x", "prompt": "p" * 900, "world": "mars", "fx": "tunnel+strobe",
                                "colour": "red", "energy": 7, "mins": -3}, {"name": "", "prompt": ""}, "nonsense"]})
    a = p["acts"][0]
    assert len(p["acts"]) == 1 and a["at"] == "" and len(a["prompt"]) == 300 and a["world"] == ""
    assert a["fx"] == "tunnel" and a["colour"] == "#8866ff" and a["energy"] == 1.0 and a["mins"] == 0
    assert d.clean_plan({"acts": []}) is None and d.clean_plan("x") is None


def test_what_an_act_sets(server):
    d = server.dramaturgy
    calm, peak = d.act_settings(PLAN["acts"][0]), d.act_settings(PLAN["acts"][1])
    assert calm["prompt"] == PLAN["acts"][0]["prompt"] and calm["world"] == "aurora" and calm["fx"] == ""
    assert peak["strength"] > calm["strength"] and peak["zoom"] > calm["zoom"] and peak["fx"] == "tunnel" and "fx_amt" in peak
    settings = server.settings
    for k, v in peak.items():
        assert settings.coerce(k, v) == v, k                               # every value inside its setting's range
    assert d.shaded(PLAN["acts"][0], 1.0)["strength"] == d.act_settings({**PLAN["acts"][0], "energy": 0.5})["strength"]


def test_claude_plans_the_night(night, server):
    asyncio.run(night.mod.make(NOTES))
    p = night.mod.night["plan"]
    assert p["by"] == "claude" and [a["name"] for a in p["acts"]] == ["Arrival", "Fire", "Chill"] and p["notes"] == NOTES
    call = night.fake.calls[0]
    assert call["model"] == server.claude.TIERS["plan"][0] and NOTES in call["messages"][0]["content"][0]["text"]
    assert call["output_config"]["format"]["schema"] == night.mod.PLAN_SCHEMA
    with open(night.mod.plan_path()) as f:
        assert json.load(f)["acts"][1]["name"] == "Fire"
    assert oct(os.stat(night.mod.plan_path()).st_mode & 0o777) == "0o600"


def test_without_claude_the_lines_make_the_plan(night, server):
    server.hub.state["claude"] = False
    asyncio.run(night.mod.make(NOTES))
    p = night.mod.night["plan"]
    assert p["by"] == "rules" and len(p["acts"]) == 4 and night.mod.night["error"] == "off"
    assert night.fake.calls == []


def test_the_clock_brings_the_act_and_a_hand_wins(night, server):
    hub = night.hub
    night.mod.night["plan"] = night.mod.clean_plan(PLAN)
    hub.state.update(night=True, night_follow="clock", night_live=False)
    asyncio.run(hub.apply({"prompt": "my own prompt"}, by="remote"))       # a hand just now
    at = time.mktime(time.strptime("2026-12-05 23:40", "%Y-%m-%d %H:%M"))
    asyncio.run(night.mod.tick(at))
    assert night.mod.night["idx"] == 1
    assert hub.state["prompt"] == "my own prompt"                           # the hand's prompt stays
    assert hub.state["world"] == "etching" and hub.state["fx"] == "tunnel"
    asyncio.run(night.mod.tick(at))                                         # the same act: nothing again
    asyncio.run(night.mod.go("prev", by="remote"))                          # a hand goes back: everything of the act
    assert night.mod.night["idx"] == 0 and hub.state["prompt"] == PLAN["acts"][0]["prompt"]
    asyncio.run(night.mod.tick(at))                                         # … and the clock does not undo it
    assert night.mod.night["idx"] == 0


def test_only_by_hand(night, server):
    night.mod.night["plan"] = night.mod.clean_plan(PLAN)
    night.hub.state.update(night=True, night_follow="hand")
    asyncio.run(night.mod.tick(time.mktime(time.strptime("2026-12-05 23:40", "%Y-%m-%d %H:%M"))))
    assert night.mod.night["idx"] == -1
    asyncio.run(night.mod.go("next", by="midi"))
    assert night.mod.night["idx"] == 0
    asyncio.run(night.mod.go("stop"))
    assert night.mod.night["idx"] == -1 and night.hub.state["night"] is False


def test_the_shading_follows_the_room(night, server):
    hub = night.hub
    night.mod.night.update(plan=night.mod.clean_plan(PLAN), idx=0)
    hub.state.update(night=True, night_live=True, prompt="misty lake")
    night.fake.reply = answer(json.dumps({"prompt": "misty lake at dawn, lilies opening, first light", "energy": 0.4,
                                          "why": "music rising"}))
    asyncio.run(night.mod.shade())
    assert night.fake.calls == []                                           # nothing known of the room: nobody asked
    server.sense.take({"music": {"on": True, "bpm": 124, "energy": 0.7, "section": "drop", "char": "driving"},
                       "move": {"e": 0.5, "c": 0.9}})
    asyncio.run(hub.apply({"zoom": 0.03}, by="midi"))                      # a hand on the zoom
    asyncio.run(night.mod.shade())
    call = night.fake.calls[0]
    assert call["model"] == server.claude.TIERS["live"][0] and "Arrival" in call["system"][0]["text"]
    room = json.loads(call["messages"][0]["content"][0]["text"])["room"]
    assert room["music"]["section"] == "drop" and room["movement"]["energy"] == 0.5
    assert hub.state["prompt"].startswith("misty lake at dawn, lilies") and hub.state["zoom"] == 0.03
    assert night.mod.night["shade"]["why"] == "music rising"


def test_sense_takes_numbers_only(server):
    sense = server.sense
    sense.room.update(t=0.0, music=None, move=None, history=[])
    sense.take({"music": {"on": True, "bpm": "NaN", "energy": 9, "section": "<b>", "char": "driving", "extra": "x" * 999},
                "move": {"e": -1, "c": 0.5}})
    n = sense.now()
    assert n["music"] == {"bpm": 0, "energy": 1.0, "section": "", "char": "driving", "trend": "flat"}
    assert n["movement"] == {"energy": 0.0, "conf": 0.5}
    assert sense.trend([(0, 0.2), (1, 0.2), (2, 0.5), (3, 0.7)]) == "rising"
    sense.take({"music": None})
    assert sense.now()["music"] is None
    sense.room["t"] = time.time() - 60
    assert sense.now() == {"music": None, "movement": None}                 # the stage went quiet


def test_control_plans_and_plays_a_guest_neither_hears_nor_steers(night, server, monkeypatch):
    posted = []
    monkeypatch.setattr(night.mod.outbox, "post", lambda sock, text: posted.append((sock, json.loads(text))) or True)
    socks = {r: object() for r in ("local", "control", "guest")}
    for r, s in socks.items():
        monkeypatch.setitem(server.hub.roles, s, r)
        monkeypatch.setitem(server.hub.clients, s, "remote")
    night.mod.tell()
    assert {next(r for r, s in socks.items() if s is sock) for sock, m in posted if "night" in m} == {"local", "control"}
    for d in (server.hub.roles, server.hub.clients):
        for s in socks.values():
            d.pop(s, None)
    monkeypatch.undo()
    ctl_session(server, "guest", [{"night_make": NOTES}, {"night_go": "next"}, {"set": {"night": True}}], lambda: True)
    time.sleep(0.2)
    assert night.fake.calls == [] and night.mod.night["plan"] is None and not server.hub.state["night"]
    ctl_session(server, "control", [{"night_make": NOTES}], lambda: night.mod.night["plan"] is not None)
    assert night.mod.night["plan"]["by"] == "claude"


def test_a_midi_button_for_the_next_act(server):
    assert "act_next" in server.inputs.midi.ACTIONS
