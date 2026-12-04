"""#320: start clips from the owner's private scene book and the autopilot's clips of the style world (startclips.py).
No model, no GPU: the queue's sandbox of test_library and a stand-in for the journey. The scene books here are invented
(the owner's own stays private). What is checked: a book is checked and kept only in the config folder (0600); "Make the
missing" queues every scene without a clip once, with its world and scene, real motion as a journey while Dream cannot
make it; a start clip is a clip like any other (rolled anew it keeps its scene, deleted it is missing again, an own clip
can take its place); the autopilot plays only clips of the world the band shows, not the same one again; guests reach
none of it."""
import json
import os
import stat

import pytest
from PIL import Image

from test_library import get, lib, post, step  # noqa: F401  (the queue's sandbox)

BOOK = {"suffix": "dreamlike, surreal", "scenes": [
    {"id": "ink-1", "world": "ink", "method": "camera", "prompt": "a paper boat sailing up a waterfall"},
    {"id": "ink-2", "world": "ink", "method": "journey", "prompt": "a spiral staircase of chalk", "stations": ["a kite", "a lantern"]},
    {"id": "aurora-1", "world": "aurora", "method": "motion", "prompt": "a lamp post in the snow breathing light"},
    {"id": "later-1", "world": "someday", "method": "camera", "prompt": "a world still to come, dreamlike, surreal"},
]}


@pytest.fixture
def sc(lib, server, monkeypatch, tmp_path):
    monkeypatch.setenv("DREAM_CONFIG_DIR", str(tmp_path / "config"))
    monkeypatch.setenv("DREAM_SAVE_DIR", str(tmp_path / "saved"))
    monkeypatch.setattr(server.startclips, "recent", [])
    monkeypatch.setitem(server.hub.state, "running", False)        # ⏸: the queue may run
    monkeypatch.setitem(server.hub.state, "world", "ink")
    monkeypatch.setitem(server.hub.state, "world_to", "aurora")
    monkeypatch.setitem(server.hub.state, "world_mix", 0.0)

    def journey(key, stations, w, h, seed, emit, look=None, keys=None):
        lib.calls["picture"].append({"key": key, "prompt": stations[0], "stations": stations})
        for i in range(4):
            emit(i, Image.new("RGB", (w, h), (i * 40, 20, 60)))
    monkeypatch.setattr(server.render, "make_journey", journey)
    monkeypatch.setitem(server.render.JOURNEY, "keys", 4)
    lib.sc = server.startclips
    return lib


def run_all(sc):
    for _ in range(len(sc.cq.q["jobs"]) + 1):
        step(sc.cq)


def test_import_keeps_the_book_private_in_the_config_folder(sc, server):
    r = post(server, "/library/scenes/import", BOOK)
    assert r.status_code == 200 and r.json() == {"scenes": 4}
    path = sc.sc.file()
    assert path.startswith(os.environ["DREAM_CONFIG_DIR"]) and stat.S_IMODE(os.stat(path).st_mode) == 0o600
    got = get(server, "/library/scenes").json()
    assert got["book"] is True and [s["id"] for s in got["scenes"]] == ["ink-1", "ink-2", "aurora-1", "later-1"]
    assert all(s["clip"] is None and not s["queued"] for s in got["scenes"])
    assert got["scenes"][2]["made_as"] == "journey"               # real motion (#318) is not there yet


def test_without_a_book(sc, server):
    assert get(server, "/library/scenes").json()["book"] is False
    assert post(server, "/library/scenes/make").json() == {"error": "nobook"}
    os.makedirs(os.path.dirname(sc.sc.file()))
    with open(sc.sc.file(), "w") as f:
        f.write("{not json")
    assert get(server, "/library/scenes").json()["broken"] is True


@pytest.mark.parametrize("book, code", [
    ([], "book"), ({"scenes": []}, "scenes"), ({"scenes": ["x"]}, "scene"),
    ({"scenes": [{"id": "A b", "world": "ink", "method": "camera", "prompt": "x"}]}, "id"),
    ({"scenes": [{"id": "a", "world": "ink", "method": "camera", "prompt": "x"}] * 2}, "id"),
    ({"scenes": [{"id": "a", "world": "", "method": "camera", "prompt": "x"}]}, "world"),
    ({"scenes": [{"id": "a", "world": "ink", "method": "sing", "prompt": "x"}]}, "smethod"),
    ({"scenes": [{"id": "a", "world": "ink", "method": "camera", "prompt": " "}]}, "sprompt"),
    ({"scenes": [{"id": "a", "world": "ink", "method": "journey", "prompt": "x", "stations": ["1", "2", "3", "4"]}]}, "sstations"),
    ({"scenes": [{"id": "a", "world": "ink", "method": "camera", "prompt": "x", "style": "no such"}]}, "sstyle"),
])
def test_a_broken_book_is_refused_and_changes_nothing(sc, server, book, code):
    r = post(server, "/library/scenes/import", book)
    assert r.status_code == 400 and r.json() == {"error": code}
    assert not os.path.exists(sc.sc.file())


def test_make_the_missing_queues_each_scene_once(sc, server):
    post(server, "/library/scenes/import", BOOK)
    assert post(server, "/library/scenes/make").json() == {"added": 4}
    assert post(server, "/library/scenes/make").json() == {"added": 0}       # queued already
    jobs = {j["scene"]: j for j in sc.cq.q["jobs"]}
    assert jobs["ink-1"]["method"] == "camera" and jobs["ink-1"]["world"] == "ink"
    assert jobs["ink-1"]["prompt"] == "a paper boat sailing up a waterfall, dreamlike, surreal"
    assert jobs["later-1"]["prompt"] == "a world still to come, dreamlike, surreal"    # the suffix only once
    assert jobs["ink-2"]["stations"] == ["a spiral staircase of chalk, dreamlike, surreal", "a kite, dreamlike, surreal",
                                         "a lantern, dreamlike, surreal"]
    assert jobs["aurora-1"]["method"] == "journey" and len(jobs["aurora-1"]["stations"]) == 2   # motion: a journey for now
    assert all(s["queued"] for s in get(server, "/library/scenes").json()["scenes"])


def test_start_clips_carry_world_and_scene_and_are_clips_like_any_other(sc, server):
    post(server, "/library/scenes/import", BOOK)
    post(server, "/library/scenes/make")
    run_all(sc)
    assert sc.cq.q["jobs"] == []
    clips = {c["scene"]: c for c in get(server, "/library").json()["clips"]}
    assert set(clips) == {"ink-1", "ink-2", "aurora-1", "later-1"}
    assert clips["ink-2"]["world"] == "ink" and clips["ink-2"]["method"] == "journey"
    scenes = get(server, "/library/scenes").json()["scenes"]
    assert all(s["clip"] for s in scenes)
    assert post(server, "/library/scenes/make").json() == {"added": 0}
    # rolled anew: the new clip keeps scene and world and takes the old one's place
    old = clips["ink-1"]["id"]
    post(server, f"/library/{old}/replace")
    run_all(sc)
    now = {c["scene"]: c for c in get(server, "/library").json()["clips"]}
    assert now["ink-1"]["id"] != old and now["ink-1"]["world"] == "ink" and not sc.lib.meta(old)
    # deleted: the scene is missing again
    post(server, f"/library/{now['ink-1']['id']}/delete")
    assert post(server, "/library/scenes/make").json() == {"added": 1}


def test_an_own_clip_takes_a_scenes_place(sc, server):
    post(server, "/library/scenes/import", BOOK)
    post(server, "/library/scenes/make")
    run_all(sc)
    start = next(c for c in sc.lib.clips() if c.get("scene") == "aurora-1")
    post(server, "/library/jobs", {"method": "camera", "prompt": "my own northern lights"})
    run_all(sc)
    own = next(c for c in sc.lib.clips() if not c.get("scene"))
    assert "world" not in own
    assert post(server, f"/library/{own['id']}/scene", {"scene": "aurora-1"}).json() == {"ok": True}
    assert sc.lib.meta(own["id"])["scene"] == "aurora-1" and sc.lib.meta(own["id"])["world"] == "aurora"
    before = sc.lib.meta(start["id"])
    assert "scene" not in before and before["world"] == "aurora"              # kept, with its world only
    assert post(server, f"/library/{own['id']}/scene", {"scene": "nope"}).json() == {"error": "scene"}


def test_the_autopilot_plays_clips_of_the_world_shown(sc, server, monkeypatch):
    assert post(server, "/library/autoplay").json() == {"clip": None, "world": "ink"}   # no clip: nothing is played
    assert not any(m.get("cmd") == "media" for m in sc.told)
    post(server, "/library/scenes/import", BOOK)
    post(server, "/library/scenes/make")
    run_all(sc)
    ink = {c["id"] for c in sc.lib.clips() if c.get("world") == "ink"}
    played = [post(server, "/library/autoplay").json()["clip"] for _ in range(4)]
    assert set(played) == ink and played[0] != played[1]                # only the world's, not the same twice
    media = [m for m in sc.told if m.get("cmd") == "media"]
    assert media[-1]["arg"] == {"kind": "vid", "url": f"/library/file/{played[-1]}.mp4"}
    monkeypatch.setitem(server.hub.state, "world_mix", 0.7)               # a crossfade nearer to the next world
    r = post(server, "/library/autoplay").json()
    assert r["world"] == "aurora" and sc.lib.meta(r["clip"])["world"] == "aurora"


def test_pick_never_repeats_the_last_few(server):
    clips = [{"id": str(i), "world": "ink"} for i in range(5)] + [{"id": "x", "world": "aurora"}]
    p = server.startclips.pick
    assert p(clips, "ink", ["0", "1", "2"], rnd=lambda: 0.0)["id"] == "3"
    assert p(clips, "aurora", ["x"])["id"] == "x"                          # the only one: again
    assert p(clips, "smoke", []) is None


def test_guests_reach_none_of_it(sc, server):
    for path in ("/library/scenes/import", "/library/scenes/make", "/library/autoplay"):
        assert post(server, path, BOOK, role="guest").status_code == 403
    assert get(server, "/library/scenes", role="guest").status_code == 403
