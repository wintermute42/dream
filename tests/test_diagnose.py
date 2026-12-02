""""Why is it stuttering?" (#305, diagnose.py): Claude (a fake client) gets Dream's own numbers – never a picture, an
address or a name – and answers cause, step and lamp; without Claude rules on the same numbers answer; the stage's GPU
time and way are kept; only this Mac and Dream Control ask and hear. No network, no money."""
import asyncio
import json
import os
import time
import types

import pytest

from test_claude import Fake, answer
from test_rights import ctl_session, saved_state, wait_until  # noqa: F401

ANSWER = {"level": "bad", "what": "Only 0.4 pictures a second at size 1024.", "do": "Choose size 512 in Computing."}


@pytest.fixture
def diag(server, monkeypatch, saved_state):
    c, d = server.claude, server.diagnose
    for k, v in {"claude": True, "claude_month": 20.0, "claude_day": 5.0, "running": True, "backend": "local",
                 "model": "sd-turbo", "size": 1024, "quality": 2, "mode": "dream"}.items():
        monkeypatch.setitem(server.hub.state, k, v)
    stage = object()
    monkeypatch.setitem(server.hub.clients, stage, "stage")
    monkeypatch.setitem(server.hub.live, "fps", 0.4)
    monkeypatch.setitem(server.hub.live, "gpu_ms", 2300)
    monkeypatch.setitem(server.hub.live, "way_ms", 40)
    monkeypatch.setitem(server.cloud.cloud_cache, "st", {"state": "off", "busy": False, "host": "203.0.113.7", "ssh": "x"})
    c.book.update(path=None, pending=0.0)
    fake = Fake(answer(json.dumps(ANSWER)))
    c.use_client(fake)
    d.now.update(st="idle", level="", what="", do="", by="", t=0.0, error="")
    yield types.SimpleNamespace(mod=d, fake=fake, hub=server.hub, stage=stage)
    c.use_client(None)


def test_claude_reads_the_numbers(diag, server):
    asyncio.run(diag.mod.run())
    call = diag.fake.calls[0]
    assert call["model"] == server.claude.TIERS["words"][0] and call["output_config"]["format"]["schema"] == diag.mod.SCHEMA
    parts = call["messages"][0]["content"]
    assert [p["type"] for p in parts] == ["text"]                           # numbers only, no picture
    n = json.loads(parts[0]["text"])["numbers"]
    assert n["pictures_per_s"] == 0.4 and n["gpu_ms"] == 2300 and n["size"] == 1024 and n["stages"] == 1
    assert n["cloud"] == {"state": "off", "busy": False}                    # never the cloud's address
    assert "203.0.113.7" not in parts[0]["text"]
    m = diag.mod.msg()["diagnose"]
    assert m["by"] == "claude" and m["level"] == "bad" and m["do"] == ANSWER["do"] and m["st"] == "idle"


def test_troubles_of_the_last_half_hour(diag, server):
    sl, t = server.showlog, time.time()
    os.makedirs(sl.folder(sl.night_of(t)), exist_ok=True)
    with open(os.path.join(sl.folder(sl.night_of(t)), "log.jsonl"), "a") as f:
        f.write(json.dumps({"t": round(t - 3600), "event": "no_pictures"}) + "\n")
        f.write(json.dumps({"t": round(t - 600), "event": "no_pictures"}) + "\n")
        f.write(json.dumps({"t": round(t - 300), "event": "no_pictures", "end": True, "secs": 300}) + "\n")
        f.write(json.dumps({"t": round(t - 60), "prompt": "x"}) + "\n")
    tr = diag.mod.troubles(t)
    assert tr == [{"event": "no_pictures", "ago_min": 10}, {"event": "no_pictures", "ago_min": 5, "ended_after_s": 300}]


@pytest.mark.parametrize("case,level,word", [
    ("nostage", "bad", "stage"), ("paused", "ok", "paused"), ("swap", "bad", "memory"), ("big", "bad", "size"),
    ("smooth", "ok", "smoothly")])
def test_rules_without_claude(diag, server, monkeypatch, case, level, word):
    server.hub.state["claude"] = False
    if case == "nostage":
        server.hub.clients.pop(diag.stage)
    elif case == "paused":
        server.hub.state["running"] = False
    elif case == "swap":
        monkeypatch.setattr(server.render_api, "stats", lambda: {"mem_warn": True})
    elif case == "smooth":
        server.hub.live["fps"] = 3.0
    try:
        asyncio.run(diag.mod.run())
    finally:
        server.hub.clients[diag.stage] = "stage"
    m = diag.mod.msg()["diagnose"]
    assert diag.fake.calls == [] and m["by"] == "rules" and m["error"] == "off"
    assert m["level"] == level and word in m["what"].lower()


def test_a_bad_answer_falls_back_to_the_rules(diag):
    diag.fake.reply = answer(json.dumps({"level": "panic", "what": "x", "do": "y"}))
    asyncio.run(diag.mod.run())
    assert diag.mod.msg()["diagnose"]["by"] == "rules"


def test_the_stage_reports_gpu_time_and_way(server):
    assert 'live["gpu_ms"]' in open(os.path.join(os.path.dirname(server.__file__), "ctl.py")).read()
    src = open(os.path.join(os.path.dirname(server.__file__), "static", "index.html")).read()
    assert "gpu_ms: Math.round(lastMs || 0), way_ms: Math.round(wayMs || 0)" in src


def test_only_control_asks_and_hears(diag, server, monkeypatch):
    posted = []
    monkeypatch.setattr(diag.mod.outbox, "post", lambda sock, text: posted.append((sock, json.loads(text))) or True)
    socks = {r: object() for r in ("local", "control", "guest")}
    for r, s in socks.items():
        monkeypatch.setitem(server.hub.roles, s, r)
        monkeypatch.setitem(server.hub.clients, s, "remote")
    diag.mod.tell()
    assert {next(r for r, s in socks.items() if s is sock) for sock, m in posted if "diagnose" in m} == {"local", "control"}
    for d in (server.hub.roles, server.hub.clients):
        for s in socks.values():
            d.pop(s, None)
    monkeypatch.undo()
    ctl_session(server, "guest", [{"diagnose": True}], lambda: True)
    time.sleep(0.2)
    assert diag.fake.calls == []
