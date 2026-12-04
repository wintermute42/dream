"""What went wrong lately (#307, troubles.py): a trouble begins and ends, only the last half hour counts, nothing is
written anywhere; the stage reports its GPU time and way for "it stutters". No network."""
import os

import pytest


@pytest.fixture
def tr(server, monkeypatch):
    t = server.troubles
    t.events.clear()
    t.now.update(zero_fps_since=None, wrong={})
    monkeypatch.setitem(server.hub.state, "running", True)
    monkeypatch.setitem(server.hub.state, "claude", False)
    monkeypatch.setitem(server.hub.state, "backend", "local")
    stage = object()
    monkeypatch.setitem(server.hub.clients, stage, "stage")
    yield t
    t.events.clear()


def test_no_pictures_begins_and_ends(tr, server, monkeypatch):
    monkeypatch.setitem(server.hub.live, "fps", 0.0)
    t0 = 1_000_000.0
    tr.tick(t0)
    tr.tick(t0 + 10)
    assert list(tr.events) == []                                            # not yet 30 s
    tr.tick(t0 + 31)
    server.hub.live["fps"] = 3.0
    tr.tick(t0 + 331)
    assert tr.recent(t0 + 331) == [{"event": "no_pictures", "ago_min": 5},
                                   {"event": "no_pictures", "ago_min": 0, "ended_after_s": 300}]
    assert tr.recent(t0 + 31 + 1801) == [{"event": "no_pictures", "ago_min": 25, "ended_after_s": 300}]


def test_the_stage_gone(tr, server):
    server.hub.clients.clear()
    tr.tick(5.0)
    assert [e["event"] for e in tr.events] == ["stage_gone"]


def test_paused_looks_at_nothing(tr, server):
    server.hub.state["running"] = False
    server.hub.clients.clear()
    tr.tick(5.0)
    assert list(tr.events) == []


def test_the_stage_reports_gpu_time_and_way(server):
    assert 'live["gpu_ms"]' in open(os.path.join(os.path.dirname(server.__file__), "ctl.py")).read()
    src = open(os.path.join(os.path.dirname(server.__file__), "static", "index.html")).read()
    assert "gpu_ms: Math.round(lastMs || 0), way_ms: Math.round(wayMs || 0)" in src
