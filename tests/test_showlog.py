"""The show log and the review after the gig (#299, showlog.py): a line a minute while Dream plays, the troubles with
their begin and end, a still of the AI's picture every few minutes – only while the AI dreams from itself, never a
camera's picture –, a night from noon to noon, the review by Claude (a fake client) as a safe page, deleting a night;
only this Mac and Dream Control see it. No network, no money."""
import asyncio
import io
import json
import os
import time
import types

import pytest
from PIL import Image

from test_claude import Fake, answer
from test_rights import ctl_session, saved_state, wait_until  # noqa: F401

T0 = time.mktime(time.strptime("2026-12-05 22:00", "%Y-%m-%d %H:%M"))


def jpeg(side=768) -> bytes:
    b = io.BytesIO()
    Image.new("RGB", (side, side), (200, 90, 40)).save(b, "JPEG")
    return b.getvalue()


@pytest.fixture
def log(server, monkeypatch, saved_state):
    s, c = server.showlog, server.claude
    for k, v in {"claude": True, "claude_month": 20.0, "claude_day": 5.0, "showlog": True, "running": True,
                 "mode": "dream", "prompt": "copper rings in darkness", "world": "etching", "backend": "local"}.items():
        monkeypatch.setitem(server.hub.state, k, v)
    stage = object()
    monkeypatch.setitem(server.hub.clients, stage, "stage")
    monkeypatch.setitem(server.hub.live, "fps", 1.4)
    monkeypatch.setitem(server.output.shown, "frame", jpeg())
    monkeypatch.setitem(server.output.shown, "t", T0)
    s.now.update(note_at=0.0, still_at=0.0, wrong={}, zero_fps_since=None, st="idle", night="", error="")
    c.book.update(path=None, pending=0.0)
    fake = Fake(answer("# Nacht vom 05.12.2026\n\n## Was lief wann\n- 22:00 **Kupfer** <script>x</script>\n\nEin Absatz."))
    c.use_client(fake)
    yield types.SimpleNamespace(mod=s, fake=fake, hub=server.hub, stage=stage)
    c.use_client(None)


def lines(mod, night="20261205"):
    with open(os.path.join(mod.folder(night), "log.jsonl"), encoding="utf-8") as f:
        return [json.loads(x) for x in f]


def test_a_night_runs_from_noon_to_noon(server):
    m = server.showlog
    at = lambda s: time.mktime(time.strptime(s, "%Y-%m-%d %H:%M"))     # noqa: E731
    assert m.night_of(at("2026-12-05 21:00")) == m.night_of(at("2026-12-06 03:30")) == "20261205"
    assert m.night_of(at("2026-12-06 12:30")) == "20261206"
    with pytest.raises(ValueError):
        m.folder("../../etc")


def test_a_line_a_minute_and_a_still_every_few_minutes(log, server):
    m = log.mod
    for k in range(7):                                   # seven minutes, a look every 30 s
        for half in (0, 30):
            server.output.shown["t"] = T0 + 60 * k + half
            m.tick(T0 + 60 * k + half)
    notes = [r for r in lines(m) if "prompt" in r]
    assert len(notes) == 7 and notes[0]["prompt"] == "copper rings in darkness" and notes[0]["world"] == "etching"
    stills = os.listdir(os.path.join(m.folder("20261205"), "stills"))
    assert len(stills) == 2                                # at 22:00 and 22:05
    img = Image.open(os.path.join(m.folder("20261205"), "stills", sorted(stills)[0]))
    assert max(img.size) == m.STILL_SIDE
    assert oct(os.stat(os.path.join(m.folder("20261205"), "stills", stills[0])).st_mode & 0o777) == "0o600"
    n = m.nights()[0]
    assert n == {"night": "20261205", "notes": 7, "stills": 2, "review": False}


@pytest.mark.parametrize("mode", ["cam", "img", "vid", "flow"])
def test_no_still_while_an_input_feeds_the_ai(log, mode):
    log.hub.state["mode"] = mode
    log.mod.tick(T0)
    assert [r for r in lines(log.mod) if "prompt" in r][0]["mode"] == mode
    assert not os.listdir(os.path.join(log.mod.folder("20261205"), "stills"))


def test_troubles_begin_and_end(log, server):
    m = log.mod
    m.tick(T0)
    server.hub.live["fps"] = 0
    m.tick(T0 + 10)
    m.tick(T0 + 45)                                       # 35 s without pictures
    server.hub.live["fps"] = 1.2
    m.tick(T0 + 100)
    server.hub.clients.pop(log.stage)                     # the stage closed
    m.tick(T0 + 130)
    ev = [r for r in lines(m) if "event" in r]
    assert ev[0] == {"t": round(T0 + 45), "event": "no_pictures"}
    assert ev[1] == {"t": round(T0 + 100), "event": "no_pictures", "end": True, "secs": 55}
    assert ev[2]["event"] == "stage_gone" and len(ev) == 3


def test_nothing_while_off_or_paused(log, server):
    server.hub.state["showlog"] = False
    log.mod.tick(T0)
    server.hub.state.update(showlog=True, running=False)
    log.mod.tick(T0)
    assert log.mod.nights() == []


def test_the_review(log, server):
    m = log.mod
    for k in range(12):
        server.output.shown["t"] = T0 + 300 * k
        m.tick(T0 + 300 * k)
    asyncio.run(m.review("20261205"))
    call = log.fake.calls[0]
    assert call["model"] == server.claude.TIERS["write"][0]
    parts = call["messages"][0]["content"]
    assert sum(p["type"] == "image" for p in parts) == m.REVIEW_STILLS        # 12 stills, 8 spread over the night
    assert "copper rings in darkness" in parts[0]["text"] and "22:00" in parts[0]["text"]
    assert m.nights()[0]["review"] is True and m.msg()["showlog"]["st"] == "idle"
    page = server.showlog.review_page("20261205")
    body = page.body.decode()
    assert "<h1>Nacht vom 05.12.2026</h1>" in body and "<strong>Kupfer</strong>" in body
    assert "<script>" not in body and "&lt;script&gt;" in body           # Claude's text is escaped
    assert body.count('<img src="/showlog/20261205/still/') == m.REVIEW_STILLS


def test_review_without_claude(log, server):
    log.mod.tick(T0)
    server.hub.state["claude"] = False
    asyncio.run(log.mod.review("20261205"))
    assert log.fake.calls == [] and log.mod.msg()["showlog"]["error"] == "off" and not log.mod.nights()[0]["review"]


def test_pick_stills_spreads(server):
    showlog = server.showlog
    names = [f"{h:02d}0000.jpg" for h in range(20)]
    picked = showlog.pick_stills(names, 4)
    assert picked[0] == names[0] and picked[-1] == names[-1] and len(picked) == 4


def test_control_reviews_and_deletes_a_guest_cannot(log, server):
    log.mod.tick(T0)
    ctl_session(server, "guest", [{"showlog_review": "20261205"}, {"showlog_delete": "20261205"}], lambda: True)
    time.sleep(0.2)
    assert log.fake.calls == [] and log.mod.nights()
    ctl_session(server, "control", [{"showlog_delete": "20261205"}], lambda: not log.mod.nights())
    assert not os.path.exists(log.mod.folder("20261205"))
