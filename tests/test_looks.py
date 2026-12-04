"""#291: the looks of the new panel (looks.py): four fixed looks that set only the sliders and switch the camera on,
own looks that keep the stand of now and can be deleted, the transition – and who may play, keep or delete one."""
import asyncio
import json
import os

import pytest

import settings
from test_rights import client, no_ghost_sockets, saved_state, wait_until, ws_url  # noqa: F401  (the roles' devices; nothing left behind)


@pytest.fixture
def looks(server, sandbox, monkeypatch):
    """looks.py with its file in the test's own config folder, no own looks, and the state as it was afterwards."""
    lk = server.ctl.looks
    monkeypatch.setattr(lk, "LOOKS_FILE", os.path.join(sandbox["DREAM_CONFIG_DIR"], "looks.json"))
    lk.load()
    lk.now.update(id="", me=0.0, aura=0.0)
    before = dict(server.hub.state)
    yield lk
    if server.hub.gliding["task"]:
        server.hub.gliding["task"].cancel()
    server.hub.gliding["keys"] = set()
    server.hub.state.clear()
    server.hub.state.update(before)


def play(server, lk, look_id, secs=0):
    return asyncio.run(lk.play(look_id, secs))


def test_four_fixed_looks_set_only_the_room_slider_and_the_camera(server, looks):
    assert [f["id"] for f in looks.FIXED] == ["mirror", "aura", "dreamme", "costume"]
    st = server.hub.state
    st.update(prompt="a lighthouse at night", inspire="leaves", fx="kaleido+trails", fx_amt=0.4, drift=0.9, zoom=0.03,
              hue=7.0, mode="dream", master=0.6)
    keep = {k: st[k] for k in ("prompt", "inspire", "fx", "fx_amt", "drift", "zoom", "hue", "master")}
    assert play(server, looks, "dreamme")
    assert st["mode"] == "cam" and st["strength"] == pytest.approx(0.9 * 0.95, abs=1e-3)
    assert {k: st[k] for k in keep} == keep, "motif, inspirations, effects and the other sliders stay"
    assert looks.now == {"id": "dreamme", "me": 0.08, "aura": 0.35}
    assert play(server, looks, "mirror") and st["strength"] == 0.0 and looks.now["aura"] == 0.0


def test_a_fixed_look_can_be_neither_kept_over_nor_deleted(server, looks):
    for bad in ("mirror", -1, 8, True, None, "0"):
        assert not looks.keep(bad, "x")
        assert not looks.delete(bad)
    assert not os.path.exists(looks.LOOKS_FILE)
    assert [f["id"] for f in looks.msg()["looks"]["fixed"]] == ["mirror", "aura", "dreamme", "costume"]


def test_an_own_look_keeps_the_stand_of_now_and_brings_it_back(server, looks):
    st = server.hub.state
    st.update(prompt="a forest of glass", inspire="leaves|rainbow", strength=0.7, drift=0.2, zoom=-0.01, hue=4.0, fx="tunnel", fx_amt=0.5, mode="cam",
              seed=4242, master=0.5)
    assert looks.keep(2, "Glass forest")
    saved = json.load(open(looks.LOOKS_FILE))
    assert saved["own"][2]["name"] == "Glass forest" and saved["own"][2]["values"]["prompt"] == "a forest of glass"
    assert "master" not in saved["own"][2]["values"], "the output is never part of a look"
    st.update(prompt="something else", inspire="", strength=0.1, fx="", mode="dream", seed=1, master=0.9)
    looks.load()                                           # as after a restart
    assert play(server, looks, "own:2")
    assert (st["prompt"], st["strength"], st["fx"], st["mode"], st["seed"]) == ("a forest of glass", 0.7, "tunnel", "cam", 4242)
    assert st["master"] == 0.9 and st["inspire"] == "leaves|rainbow", "the inspirations come back with the look"
    assert looks.delete(2) and looks.own[2] is None and not play(server, looks, "own:2")
    assert json.load(open(looks.LOOKS_FILE))["own"][2] is None


@pytest.fixture
def fed(server, looks, monkeypatch):
    """What the looks feed in: every `cmd media` they send, and a picture to feed (a stand-in for an upload)."""
    sent = []

    async def broadcast(m, *a, **k):
        if m.get("cmd") == "media":
            sent.append(m["arg"])
    monkeypatch.setattr(server.hub, "broadcast", broadcast)
    md = server.media
    monkeypatch.setitem(md.current, "media", None)
    made = []

    def picture(name, kind="img"):
        path = os.path.join(md.MEDIA_DIR, name)
        open(path, "wb").write(b"\xff\xd8 " + name.encode())
        made.append(path)
        asyncio.run(md.show(kind, f"/media/{name}"))
        sent.clear()
        return f"/media/{name}"
    yield sent, picture
    for p in made:
        if os.path.exists(p):
            os.remove(p)
    for name in os.listdir(md.MEDIA_DIR):
        if name.startswith("look-"):
            os.remove(os.path.join(md.MEDIA_DIR, name))


def test_a_look_with_a_picture_brings_its_own_picture_back(server, looks, fed):
    """The owner's acceptance 2026-12-04: a look of "hippies" showed the manta rays loaded later – the picture fed in
    is part of the look, and it outlives the gallery."""
    sent, picture = fed
    st = server.hub.state
    st.update(prompt="hippies dancing around a fire", mode="img")
    picture("g-0123456789ab.jpg")
    assert looks.keep(0, "hippies")
    kept = looks.own[0]["media"]
    assert kept["kind"] == "img" and kept["url"].startswith("/media/look-"), "a copy of its own, beside the media"
    st.update(prompt="manta rays", mode="img")
    picture("g-ba9876543210.jpg")
    os.remove(os.path.join(server.media.MEDIA_DIR, "g-0123456789ab.jpg"))      # the gallery is cleared (a restart)
    looks.load()
    assert play(server, looks, "own:0")
    assert sent == [kept] and st["prompt"] == "hippies dancing around a fire" and st["mode"] == "img"
    # the panel tells which picture the stage shows; None: a file picked on the stage, which Dream cannot bring back
    st.update(mode="vid")
    clip = picture("g-aaaaaaaaaaaa.mp4", "vid")
    assert looks.keep(1, "clip", {"kind": "vid", "url": clip}) and looks.own[1]["media"]["kind"] == "vid"
    assert looks.keep(2, "file", None) and "media" not in looks.own[2]
    for bad in ({"kind": "img", "url": "/media/../looks.json"}, {"kind": "img", "url": "/etc/passwd"}, {"kind": "x", "url": clip}, "x"):
        assert looks.keep(3, "bad", bad) and "media" not in looks.own[3]
    # deleting or replacing a look takes its copy with it
    copy = os.path.join(server.media.MEDIA_DIR, os.path.basename(looks.own[1]["media"]["url"]))
    assert os.path.exists(copy) and looks.delete(1) and not os.path.exists(copy)


def test_a_look_whose_picture_is_gone_never_shows_another_one(server, looks, fed):
    sent, picture = fed
    st = server.hub.state
    st.update(prompt="hippies", mode="img")
    assert looks.keep(0, "old")                            # nothing fed in: like a look kept before this fix
    st.update(prompt="manta rays", mode="dream")
    assert play(server, looks, "own:0")
    assert sent == [] and st["prompt"] == "hippies" and st["mode"] == "dream", "the input stays as it is"


def test_two_own_looks_never_carry_the_same_name(server, looks):
    assert looks.keep(0, "hippies danci…") and looks.keep(1, "hippies danci…") and looks.keep(2, "Hippies danci…")
    assert [looks.own[i]["name"] for i in range(3)] == ["hippies danci…", "hippies danci… 2", "Hippies danci… 3"]
    assert looks.keep(0, "hippies danci…") and looks.own[0]["name"] == "hippies danci…", "a pad kept again keeps its name"
    assert looks.keep(3, "x" * 24) and looks.keep(4, "x" * 24) and looks.own[4]["name"] == "x" * 22 + " 2"


def test_a_broken_file_or_broken_looks_leave_no_own_looks(server, looks):
    os.makedirs(os.path.dirname(looks.LOOKS_FILE), exist_ok=True)
    for text in ("not json", "[]", json.dumps({"own": "x"}), json.dumps({"own": [{"values": {"strength": "a lot"}}, 5]})):
        open(looks.LOOKS_FILE, "w").write(text)
        looks.load()
        assert looks.own == [None] * looks.OWN_SLOTS and looks.prefs["secs"] == looks.DEFAULT_SECS
    # what is kept is cleaned: unknown keys go, numbers are clamped, the light trails are no input of a look
    open(looks.LOOKS_FILE, "w").write(json.dumps({"secs": 8, "own": [{"name": "<b>x</b>" * 9, "me": 7, "aura": "nan",
                                                                        "values": {"strength": 9, "master": 0, "mode": "flow", "evil": 1}}]}))
    looks.load()
    assert looks.prefs["secs"] == 8
    assert looks.own[0] == {"name": "Look", "values": {"strength": 0.95}, "me": 1.0, "aura": 0.0}


def test_a_transition_glides_the_numbers_and_sets_the_rest_at_once(server, looks):
    st = server.hub.state
    st.update(strength=0.1, mode="dream")

    async def run():
        await looks.play("dreamme", 2)
        await asyncio.sleep(0.05)
        early = st["strength"]
        assert st["mode"] == "cam", "the input comes at once"
        await asyncio.sleep(2.3)
        return early
    early = asyncio.run(run())
    assert 0.1 <= early < 0.3 and st["strength"] == pytest.approx(0.855, abs=1e-3)
    assert not looks.set_secs(3) and not looks.set_secs(True) and looks.set_secs(16) and looks.prefs["secs"] == 16


@pytest.mark.parametrize("role,may", [("local", True), ("control", True), ("guest", False)])
def test_only_this_mac_and_dream_control_play_keep_or_delete_looks(server, looks, saved_state, role, may):
    server.hub.state.update(strength=0.3, mode="dream", prompt="before")
    seen = []
    with client(server, role).websocket_connect(ws_url(server, "/ctl", role)) as ws:
        assert ws.receive_json()["role"] == role
        ws.send_text(json.dumps({"looks": {"keep": 0, "name": "Mine"}}))
        ws.send_text(json.dumps({"looks": {"play": "costume", "secs": 0}}))
        ws.send_text(json.dumps({"set": {"prompt": "after the looks"}}))   # a marker both a guest and Control may send
        wait_until(lambda: server.hub.state["prompt"] == "after the looks")
        for _ in range(40 if may else 0):                  # the sender hears the looks too; a guest hears nothing to wait for
            m = ws.receive_json()
            seen.append(m)
            if m.get("looks", {}).get("now", {}).get("id") == "costume":
                break
    got = [m["looks"] for m in seen if "looks" in m]
    if may:
        assert server.hub.state["mode"] == "cam" and server.hub.state["strength"] == pytest.approx(0.095)
        assert looks.own[0]["name"] == "Mine" and got, "the panels hear of the looks"
    else:
        assert server.hub.state["mode"] == "dream" and server.hub.state["strength"] == 0.3
        assert looks.own[0] is None and not got, "a guest hears nothing of the looks"


def test_the_console_page_is_this_macs(server):
    assert client(server, "local").get("/console").status_code == 200
    for role in ("control", "guest"):
        assert client(server, role).get("/console").status_code in (403, 404)


def test_every_key_a_look_keeps_is_a_setting():
    import looks as lk
    assert set(lk.LOOK_KEYS) <= set(settings.SETTINGS) and "master" not in lk.LOOK_KEYS
    assert set(lk.MODES) < set(settings.SETTINGS["mode"].choices) and "flow" not in lk.MODES


def test_the_inspirations_are_at_most_two_short_words():
    """#291: "leaves|rainbow" – a third pushes the oldest out; nothing that cuts the prompt they are woven into."""
    import settings
    coerce = settings.coerce
    assert coerce("inspire", "leaves|rainbow|flowers") == "rainbow|flowers"
    assert coerce("inspire", "a, b|<c>|C| |") == "a b|c"
    assert coerce("inspire", "x" * 80) == "x" * 32
    assert "inspire" in settings.GUEST_KEYS, "a guest may inspire (owner's decision 2026-12-01)"


def test_the_inspiration_pads_start_with_six_words_and_each_can_be_changed_or_emptied(server, looks):
    """Owner's decision (2026-11-30): none of the six words is fixed; a place takes another word or stays empty."""
    assert looks.tiles == list(looks.TILES) and len(looks.TILES) == 6
    assert looks.msg()["looks"]["tiles"] == list(looks.TILES)
    assert looks.set_tile(0, "lanterns") and looks.set_tile(5, "")
    assert not looks.set_tile(6, "x") and not looks.set_tile(True, "x") and not looks.set_tile(1, None)
    assert not looks.set_tile(1, "<|>"), "a word with nothing left after cleaning is refused, not an empty place"
    assert looks.set_tile(2, "  golden   koi, fish ")
    looks.load()                                           # as after a restart
    assert looks.tiles == ["lanterns", "flowers", "golden koi fish", "butterflies", "stars", None]
    saved = json.load(open(looks.LOOKS_FILE))
    saved["tiles"] = ["ok", 5, "<b>", None]                  # broken: the wrong length – the start words
    json.dump(saved, open(looks.LOOKS_FILE, "w"))
    looks.load()
    assert looks.tiles == list(looks.TILES)


@pytest.mark.parametrize("role,may", [("local", True), ("control", True), ("guest", False)])
def test_only_this_mac_and_dream_control_change_an_inspiration_pad(server, looks, saved_state, role, may):
    with client(server, role).websocket_connect(ws_url(server, "/ctl", role)) as ws:
        assert ws.receive_json()["role"] == role
        ws.send_text(json.dumps({"looks": {"tile": 3, "word": "moths"}}))
        ws.send_text(json.dumps({"set": {"prompt": "after the pad"}}))     # a marker both a guest and Control may send
        wait_until(lambda: server.hub.state["prompt"] == "after the pad")
    assert (looks.tiles[3] == "moths") == may
