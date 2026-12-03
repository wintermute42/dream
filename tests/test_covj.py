"""The co-VJ (#297, covj.py): Claude (a fake client) gets Dream's own AI picture, made small, the settings and the
room's numbers, and its direction glides in – only inside the settings' ranges; never a camera's picture and no
picture at all while an input (camera, picture, clip) feeds the AI; a hand, the clutch, the autopilot or the night's
shading make it wait; without Claude it pauses and says why; only this Mac and Dream Control hear it. No network."""
import asyncio
import io
import json
import time
import types

import pytest
from PIL import Image

from test_claude import Fake, answer, named
from test_rights import saved_state  # noqa: F401


def jpeg(colour=(40, 80, 200), side=768) -> bytes:
    b = io.BytesIO()
    Image.new("RGB", (side, side), colour).save(b, "JPEG")
    return b.getvalue()


DIRECTION = {"prompt": "deep blue jellyfish drifting in ink clouds", "energy": 0.8, "world": "deepsea",
             "why": "the drop came"}


@pytest.fixture
def covj(server, monkeypatch, saved_state):
    c, v = server.claude, server.covj
    for k, val in {"claude": True, "claude_month": 20.0, "claude_day": 5.0, "covj": True, "mode": "dream",
                   "running": True, "clutch": False, "auto": False, "night": False, "world": "classic",
                   "strength": 0.45, "prompt": "glowing fractal flowers"}.items():
        monkeypatch.setitem(server.hub.state, k, val)
    c.book.update(path=None, pending=0.0)
    fake = Fake(answer(json.dumps(DIRECTION)))
    c.use_client(fake)

    async def glide(goal):
        await server.hub.apply(goal, by="glide")
    monkeypatch.setattr(server.hub, "glide_to", glide)
    monkeypatch.setattr(server.hub, "hand_at", {})
    monkeypatch.setitem(server.output.shown, "frame", jpeg())
    monkeypatch.setitem(server.output.shown, "t", time.time())
    v.now.update(st="on", why="", error="", said="", energy=None, picture=False, next=0.0)
    server.sense.room.update(t=time.time(), music={"bpm": 128, "energy": 0.8, "section": "drop", "char": "driving"},
                             move={"energy": 0.6, "conf": 0.9}, history=[])
    yield types.SimpleNamespace(mod=v, fake=fake, hub=server.hub)
    c.use_client(None)


def sent(call) -> tuple:
    parts = call["messages"][0]["content"]
    return [p for p in parts if p["type"] == "image"], json.loads(next(p["text"] for p in parts if p["type"] == "text"))


def test_it_looks_and_steers(covj, server):
    asyncio.run(covj.mod.look())
    call = covj.fake.calls[0]
    images, text = sent(call)
    assert call["model"] == server.claude.TIERS["live"][0] and call["output_config"]["format"]["schema"] == covj.mod.SCHEMA
    assert len(images) == 1 and images[0]["source"]["media_type"] == "image/jpeg"
    small = Image.open(io.BytesIO(__import__("base64").b64decode(images[0]["source"]["data"])))
    assert max(small.size) <= server.output.PREVIEW_SIDE                   # made small
    assert text["room"]["music"]["section"] == "drop" and text["picture"] is True and text["settings"]["world"] == "classic"
    s = covj.hub.state
    assert s["prompt"] == DIRECTION["prompt"] and s["world"] == "deepsea"
    assert s["strength"] == pytest.approx(0.3 + 0.35 * 0.8, abs=1e-3)
    m = covj.mod.msg()["covj"]
    assert m["st"] == "on" and m["said"] == "the drop came" and m["energy"] == 0.8 and m["picture"] is True
    assert not covj.hub.by_hand("prompt", 60)                               # the co-VJ is no hand


@pytest.mark.parametrize("mode", ["cam", "img", "vid", "flow"])
def test_no_picture_while_an_input_feeds_the_ai(covj, mode):
    covj.hub.state["mode"] = mode
    asyncio.run(covj.mod.look())
    images, text = sent(covj.fake.calls[0])
    assert images == [] and text["picture"] is False                         # the numbers alone


def test_no_stale_picture_and_never_anything_but_a_picture_of_dream(covj, server):
    server.output.shown["t"] = time.time() - 60
    asyncio.run(covj.mod.look())
    assert sent(covj.fake.calls[0])[0] == []
    with pytest.raises(TypeError):
        server.claude.ask("covj", "live", "x", [b"\xff\xd8 a camera frame"])


def test_out_of_range_answers_stay_inside(covj):
    covj.fake.reply = answer(json.dumps({"prompt": "", "energy": 7, "world": "mars", "why": "x" * 300}))
    asyncio.run(covj.mod.look())
    s = covj.hub.state
    assert s["prompt"] == "glowing fractal flowers" and s["world"] == "classic" and s["strength"] == pytest.approx(0.65)
    assert len(covj.mod.msg()["covj"]["said"]) == 80


@pytest.mark.parametrize("why", ["hand", "clutch", "auto", "night", "still"])
def test_it_waits(covj, server, why):
    if why == "hand":
        asyncio.run(covj.hub.apply({"zoom": 0.02}, by="midi"))
    elif why == "clutch":
        covj.hub.state["clutch"] = True
    elif why == "auto":
        covj.hub.state["auto"] = True
    elif why == "night":
        covj.hub.state.update(night=True, night_live=True)
        server.dramaturgy.night["idx"] = 0
    else:
        covj.hub.state["running"] = False
    try:
        asyncio.run(covj.mod.tick())
    finally:
        server.dramaturgy.night["idx"] = -1
    m = covj.mod.msg()["covj"]
    assert m["st"] == "waits" and m["why"] == why and covj.fake.calls == []


def test_a_hand_during_the_look_wins(covj):
    async def go():
        task = asyncio.create_task(covj.mod.look())
        await covj.hub.apply({"prompt": "my own"}, by="remote")
        await task
    covj.fake.reply = answer(json.dumps(DIRECTION))
    asyncio.run(go())
    assert covj.hub.state["prompt"] == "my own"


def test_without_claude_it_pauses(covj, server):
    covj.fake.error = named("APIConnectionError")
    asyncio.run(covj.mod.look())
    m = covj.mod.msg()["covj"]
    assert m["st"] == "paused" and m["error"] == "offline" and covj.mod.now["next"] > time.monotonic() + 60
    server.hub.state["claude"] = False
    covj.fake.error = None
    covj.mod.now["next"] = 0.0
    asyncio.run(covj.mod.look())
    assert covj.mod.msg()["covj"]["error"] == "off"


def test_the_tick_paces_the_looks(covj):
    async def go():
        loop = asyncio.get_running_loop().create_future()
        covj.hub.live["covj"] = loop                     # the co-VJ's own loop, as the server keeps it: never done
        try:
            await covj.mod.tick()
            await covj.hub.live["covj_look"]
            await covj.mod.tick()                                           # too soon: no second look
        finally:
            covj.hub.live.pop("covj", None)
    asyncio.run(go())
    assert len(covj.fake.calls) == 1
    covj.hub.state["covj"] = False
    asyncio.run(covj.mod.tick())
    assert covj.mod.msg()["covj"]["st"] == "off"


def test_only_control_hears_the_co_vj(covj, server, monkeypatch):
    posted = []
    monkeypatch.setattr(covj.mod.outbox, "post", lambda sock, text: posted.append((sock, json.loads(text))) or True)
    socks = {r: object() for r in ("local", "control", "guest")}
    for r, s in socks.items():
        monkeypatch.setitem(server.hub.roles, s, r)
        monkeypatch.setitem(server.hub.clients, s, "remote")
    covj.mod.tell()
    assert {next(r for r, s in socks.items() if s is sock) for sock, m in posted if "covj" in m} == {"local", "control"}
    assert "covj" not in server.settings.GUEST_KEYS and "covj_every" not in server.settings.GUEST_KEYS
