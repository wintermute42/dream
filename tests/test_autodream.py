"""#334 the subconscious plans dreams itself: once impressions waited the gathering time, with nothing waiting or under
way, and only while it would also be allowed to compute; one planner at a time, an hour's rest after a failure, a switch,
and the menu bar saying so. No model, no real Claude: stand-ins, invented impressions only."""
import datetime
import json
import time
import types

import pytest

import diary
import subconscious as ws
from test_claude import answer, claude  # noqa: F401
from test_rights import saved_state  # noqa: F401
from test_subconscious import Mac, Proc, scene

pytestmark = pytest.mark.usefixtures("server")


def base(**kw):
    return {"auto_dream": True, "gather_h": 3.0, "work": False, "worker": "none", "dream": False, "mains": True,
            "mode": "auto", "idle_s": 900.0, "idle_min": 5, "night": False, **kw}


def test_a_dream_is_due_only_when_it_could_also_be_made():
    h = 3600
    assert ws.plan_due(base(), 3 * h)
    assert not ws.plan_due(base(), 2.9 * h)                       # still gathering
    assert not ws.plan_due(base(), None)                          # nothing waits
    assert ws.plan_due(base(gather_h=0), 1)                      # gathering off: at once
    for kw in ({"auto_dream": False}, {"work": True}, {"worker": "running"}, {"dream": True}, {"mains": False},
               {"mains": None}, {"mode": "pause"}, {"mode": "stop"}, {"idle_s": 10.0}, {"idle_s": None}):
        assert not ws.plan_due(base(**kw), 4 * h), kw              # no Claude for a dream that is not made
    assert ws.plan_due(base(idle_s=10.0, night=True), 4 * h) and ws.plan_due(base(idle_s=10.0, mode="now"), 4 * h)
    assert not ws.plan_due(base(), 4 * h, resting=True)


def test_the_age_of_the_oldest_waiting_impression():
    assert ws.oldest_waiting_s() is None
    diary.add_impression("a heron on the rails")
    all_ = diary.impressions()
    all_[0]["at"] = (datetime.datetime.now() - datetime.timedelta(hours=4)).strftime("%Y-%m-%dT%H:%M:%S")
    diary._write("impressions.json", all_)
    diary.add_impression("a lift that goes sideways")
    assert 3.9 * 3600 < ws.oldest_waiting_s() < 4.1 * 3600


@pytest.fixture
def svc():
    planned = []

    def plan():
        planned.append(Proc("plan"))
        return planned[-1]
    sv = ws.Service(Mac(), spawn=lambda sid: Proc(sid), kill=lambda *a: None, plan=plan)
    return types.SimpleNamespace(sv=sv, planned=planned)


def aged(hours):
    diary.add_impression("the sea in a teacup")
    all_ = diary.impressions()
    all_[0]["at"] = (datetime.datetime.now() - datetime.timedelta(hours=hours)).strftime("%Y-%m-%dT%H:%M:%S")
    diary._write("impressions.json", all_)


def test_the_service_plans_once_rests_after_a_failure_and_then_makes_the_dream(svc):
    sv = svc.sv
    aged(5)
    assert sv.tick() == ("none", "empty") and svc.planned == []      # gathering
    aged(7)
    assert sv.tick() == ("none", "planning") and len(svc.planned) == 1
    assert ws.status()["why"] == "planning"
    m = ws.menu(ws.status())
    assert "planning" in m["title"] and any("Planning a dream" in x for x in m["lines"])
    assert sv.tick() == ("none", "planning") and len(svc.planned) == 1   # one planner at a time
    svc.planned[0].returncode = 1                                    # Claude or the budget failed
    assert sv.tick() == ("none", "empty") and sv.plan_rest > time.time() + 3500
    assert sv.tick() == ("none", "empty") and len(svc.planned) == 1     # no new try within the hour
    sv.plan_rest = 0
    sv.tick()
    assert len(svc.planned) == 2
    ws.enqueue(scene())                                              # the planner queued its dream
    svc.planned[1].returncode = 0
    assert sv.tick() == ("start", "working")
    ws.set_settings(auto_dream=False)
    assert not ws.settings()["auto_dream"]


def test_the_dream_command_plans_from_the_impressions(claude, capsys):  # noqa: F811
    claude.fake.error = RuntimeError("offline")
    assert ws.main(["dream", "--auto"]) == 0 and ws.queue() == []        # nothing waits: nothing to do
    diary.add_impression("a lighthouse full of bees")
    assert ws.main(["dream", "--auto"]) == 0
    q = ws.queue()
    assert len(q) == 1 and q[0]["auto"] and q[0]["reading"] and diary.pending() == []
    diary.add_impression("a second thing")
    assert ws.main(["dream", "--auto"]) == 0 and len(ws.queue()) == 1    # a scene waits: the service does not add one
    assert ws.main(["dream"]) == 0 and len(ws.queue()) == 2              # by hand: as add --write


def test_a_failing_planner_says_so_with_its_exit_code(monkeypatch):
    diary.add_impression("a clock melting into a pond")

    def boom(*a, **k):
        raise RuntimeError("budget")
    monkeypatch.setattr(ws, "dream_of_the_day", boom)
    assert ws.main(["dream", "--auto"]) == 1 and ws.queue() == []


def test_the_switch_and_the_gathering_time(capsys):
    assert ws.main(["plan", "--auto-dream", "off", "--gather", "5"]) == 0
    assert ws.settings()["auto_dream"] is False and ws.settings()["gather_h"] == 5.0
    assert "Plans no dream itself" in capsys.readouterr().out
    assert ws.main(["plan", "--auto-dream", "on", "--gather", "99"]) == 0
    assert ws.settings()["gather_h"] == 48.0 and "48 h" in capsys.readouterr().out
    json.dumps(ws.settings())
