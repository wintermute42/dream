"""#344, #347: the depth of pictures (depth.py: maps, files, what is made ahead) and its part in the app (depthfeed.py).
The model is a stand-in everywhere: how bright a place is counts as how near it is."""
import asyncio
import io
import json
import os
import shutil
import subprocess
import time

import numpy as np
import pytest
from PIL import Image

import depth
import paths


def bright(rgb):
    return rgb.mean(axis=2).astype(np.float32) / 255.0


bright.faces = lambda rgb: [(0.1, 0.5, 0.2, 0.3)] if (rgb > 243).mean() > 0.03 else []      # (a very bright picture has one)


def disc(w=320, h=180, x=0.5, y=0.5, r=0.2, fore=230, back=20):
    yy, xx = np.mgrid[0:h, 0:w]
    inside = (xx / w - x) ** 2 * (w / h) ** 2 + (yy / h - y) ** 2 < r * r
    return Image.fromarray(np.where(inside, fore, back).astype(np.uint8)).convert("RGB")


def jpeg(img) -> bytes:
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=95)
    return buf.getvalue()


def opened(data):
    return np.asarray(Image.open(io.BytesIO(data)).convert("RGB"), np.float32) / 255.0


def old(path):
    """As if written a while ago (a file still being written is left alone)."""
    t = time.time() - 60
    os.utime(path, (t, t))


# ---------- maps ----------
@pytest.mark.parametrize("size", [(896, 512), (512, 512), (360, 640)])
def test_a_map_has_the_shape_of_its_picture_and_near_is_bright(size):
    img = disc(*size)
    data, (x, y), _ = depth.Live(bright).map(jpeg(img))
    m = opened(data)
    assert (m.shape[1], m.shape[0]) == depth.map_size(*size) and max(m.shape) == depth.SIDE
    h, w = m.shape[:2]
    assert m[h // 2, w // 2, 0] > 0.9 and m[4, 4, 0] < 0.1
    assert abs(x - 0.5) < 0.03 and abs(y - 0.5) < 0.03


def test_an_upright_picture_is_not_stretched():
    fitted = depth.fitted(disc(360, 640))
    assert fitted.shape == (depth.H, depth.W, 3) and fitted[:, :100].max() == 0
    raw = depth.unfitted(bright(fitted), 360, 640)
    assert raw.shape == (384, 216) and raw[5, 5] > 0.05                  # the bars are gone, its own edge is there


def test_a_flat_picture_stays_flat():
    """A picture without depth gives nearly nothing, not its noise blown up."""
    raw = 0.9 + 0.02 * np.random.default_rng(1).random((60, 100), np.float32)
    assert depth.near(raw, *depth.reach(raw)).max() < 0.1


def test_the_surface_faces_where_it_slopes_and_the_viewer_at_an_edge():
    ramp = np.tile(np.linspace(0, 1, 384, dtype=np.float32), (216, 1))        # nearer to the right: it faces left
    nx, ny = depth.facing(ramp)
    assert nx[100, 200] < -0.01 and abs(ny[100, 200]) < 0.001
    step = np.zeros((216, 384), np.float32)
    step[:, 192:] = 1
    edge, slope = np.abs(depth.facing(step)[0]).max(), np.abs(depth.facing(np.clip(ramp * 6 - 2, 0, 1))[0]).max()
    assert edge < 0.75 and np.abs(depth.facing(step)[0][:, :180]).max() < 0.01 and slope > 0.05
    still = opened(depth.pack_map(np.full((216, 384), 0.5, np.float32)))
    assert np.abs(still[..., 1:] - 0.5).max() < 0.02


def test_the_light_goes_around_the_figure_not_the_floor():
    z = np.tile(np.linspace(0, 1, 200, dtype=np.float32)[:, None], (1, 300))     # a floor, nearer towards the bottom
    assert depth.centre(z) == (0.5, 0.5)
    z[60:160, 200:240] = 1
    x, y = depth.centre(z)
    assert 0.68 < x < 0.78 and 0.35 < y < 0.6


def test_live_the_range_follows_slowly_but_a_new_scene_takes_its_own():
    live = depth.Live(bright)
    live.map(jpeg(disc(fore=200)))
    live.map(jpeg(disc(fore=240)))
    assert 200 / 255 < live.ends[1] < 0.5 * (200 + 240) / 255
    live.map(jpeg(disc(x=0.15, y=0.2, r=0.5, fore=120, back=250)))
    assert live.ends[1] > 0.95
    with pytest.raises(OSError):
        live.map(b"no picture")


def test_live_the_range_is_followed_alike_at_three_and_at_thirty_pictures_a_second():
    """#343: a camera sends many more pictures than the AI paints: the space must not breathe faster for it."""
    def after(rate):
        live = depth.Live(bright)
        live.map(jpeg(disc(fore=200)), at=10.0)
        for i in range(1, rate + 1):
            live.map(jpeg(disc(fore=240)), at=10.0 + i / rate)
        return live.ends[1]
    assert abs(after(3) - after(30)) < 0.01
    assert 0.8 < after(30) < 0.93


def test_the_maps_of_a_shot_do_not_flicker_but_follow_a_movement():
    rng = np.random.default_rng(3)
    base = np.asarray(disc(96, 54).convert("L"), np.float32) / 255
    raws = [base * (1 + 0.15 * rng.standard_normal()) + 0.04 * rng.standard_normal(base.shape).astype(np.float32) for _ in range(40)]
    still = depth.calm(raws, [base] * 40)
    shake = lambda zs: float(np.mean([np.abs(a - b).mean() for a, b in zip(zs, zs[1:])]))
    alone = [depth.near(r, *depth.reach(r)) for r in raws]
    assert shake(still) < 0.35 * shake(alone)
    moving = [np.asarray(disc(96, 54, x=0.2 + 0.6 * i / 39).convert("L"), np.float32) / 255 for i in range(40)]
    got = depth.calm(moving, moving)
    assert float(np.abs(got[20] - depth.near(moving[20], 0.08, 0.9)).mean()) < 0.05
    assert depth.calm([], []) == [] and len(depth.calm(raws[:1], [base])) == 1


def test_a_cut_is_a_cut_and_a_movement_or_a_flash_is_none():
    g = lambda **k: np.asarray(disc(96, 54, **k).convert("L"), np.float32) / 255
    assert depth.is_cut(g(x=0.2), g(x=0.8, y=0.3, r=0.35))
    assert not depth.is_cut(g(x=0.5), g(x=0.53))
    assert not depth.is_cut(g(), np.clip(g() + 0.1, 0, 1))


def test_faces_are_told_as_places_of_the_picture():
    (x, y, w, h), small = depth.placed([(0.8, 0.8, 0.05, 0.05), (0.1, 0.5, 0.2, 0.3)], 320, 180)
    assert abs(x - 0.2) < 1e-6 and 0.3 < y < 0.36 and w >= 0.1 and h >= 0.15 and small[2] < w          # y from above, the largest first
    tall = depth.placed([(0.45, 0.5, 0.1, 0.2)], 180, 320)[0]
    assert abs(tall[0] - 0.5) < 1e-3 and tall[2] > 0.1                     # without the bars of an upright picture
    assert len(depth.placed([(0.1, 0.1, 0.1, 0.1)] * 9, 320, 180)) == depth.FACES
    a = [[0.5, 0.5, 0.1, 0.1]]
    assert depth.bridged([a, [], [], a, *[[]] * 8]) == [a] * 7 + [[]] * 5  # missed for a moment: still there


# ---------- files made ahead ----------
@pytest.fixture
def places(sandbox):
    os.makedirs(depth.library_dir())
    os.makedirs(depth.media_dir())
    return depth.library_dir(), depth.media_dir()


def test_pictures_get_their_map_and_it_goes_with_them(places):
    path = os.path.join(places[1], "a.jpg")
    disc().save(path)
    assert depth.missing() == []                         # just written: still left alone
    old(path)
    for other in ("g-1-t.jpg", "b.part.mp4", ".hidden.jpg", "notes.txt"):
        with open(os.path.join(places[1], other), "wb") as f:
            f.write(b"x")
        old(os.path.join(places[1], other))
    assert [p for _, p in depth.missing()] == [path]
    assert depth.ahead(bright) == 1 and depth.missing() == [] and depth.ahead(bright) == 0
    key = paths.file_key(path)
    head = depth.read_head(key)
    assert (head["n"], head["fps"], head["w"], head["h"]) == (1, 0, 384, 216)
    assert opened(depth.read_map(key, 0)).shape == (216, 384, 3) and head["faces"] == [[]]
    assert depth.read_map(key, 1) is None and depth.read_map(key, -1) is None
    assert oct(os.stat(depth.ahead_path(key)).st_mode & 0o777) == "0o600"
    os.remove(path)
    assert depth.tidy() == 1 and depth.read_head(key) is None


def test_a_broken_source_is_marked_once_and_holds_nothing_up(places):
    for name in ("broken.png", "fine.png"):
        path = os.path.join(places[1], name)
        disc().save(path) if name == "fine.png" else open(path, "wb").write(b"nothing")
        old(path)
    assert depth.ahead(bright) == 1 and depth.missing() == []
    assert len([n for n in os.listdir(depth.ahead_dir()) if n.endswith(".none")]) == 1


def test_a_failing_model_or_a_missing_ffmpeg_never_gives_a_source_up(places, monkeypatch):
    for name in ("a.png", "b.mp4"):
        path = os.path.join(places[1], name)
        disc().save(path, "PNG")
        old(path)
    monkeypatch.setattr(depth.shutil, "which", lambda name: None)
    assert [os.path.basename(p) for _, p in depth.missing()] == ["a.png"]

    def dead(rgb):
        raise depth.ModelError("no answer")
    with pytest.raises(depth.ModelError):
        depth.ahead(dead)
    assert os.listdir(depth.ahead_dir()) == [] and len(depth.missing()) == 1


def test_nothing_is_thrown_away_while_the_library_s_disk_is_away(places):
    path = os.path.join(places[0], "c.webm")
    key = "0123456789abcdef"
    os.makedirs(depth.ahead_dir())
    open(depth.ahead_path(key), "wb").close()
    assert not os.path.exists(path)
    shutil.rmtree(paths.save_dir())
    assert depth.tidy() == 0 and os.path.exists(depth.ahead_path(key))
    os.makedirs(paths.save_dir())                        # there, but without a clip: now it is clear
    assert depth.tidy() == 1


def test_a_damaged_or_foreign_file_is_none():
    os.makedirs(depth.ahead_dir())
    for data in (b"", b"DRMZ", b"DRMZ\x00\x00\x00\x05{bad}", b"DRMZ\x00\x00\x00\x02[]", b"other data"):
        with open(depth.ahead_path("k"), "wb") as f:
            f.write(data)
        assert depth.read_head("k") is None and depth.read_map("k", 0) is None


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg is missing")
def test_a_clip_gets_twelve_maps_a_second_in_order_also_across_chunks_and_cuts(places, monkeypatch, tmp_path):
    monkeypatch.setattr(depth, "CHUNK", 20)
    monkeypatch.setattr(depth, "LAP", 8)
    n = 60                                               # 5 s: a disc wanders to the right, then a cut to one that stands
    for i in range(n):
        disc(192, 108, x=0.2 + 0.6 * i / 39, r=0.25) .save(tmp_path / f"{i:03d}.png") if i < 40 else \
            disc(192, 108, x=0.2, y=0.4, r=0.45, fore=250, back=90).save(tmp_path / f"{i:03d}.png")
    path = os.path.join(places[0], "clip.mp4")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-framerate", "12", "-i", str(tmp_path / "%03d.png"), "-pix_fmt", "yuv420p", path], check=True)
    old(path)
    assert depth.ahead(bright) == 1
    key = paths.file_key(path)
    head = depth.read_head(key)
    assert head["fps"] == 12 and abs(head["n"] - n) <= 1
    for i in (3, 14, 19, 25, 37):
        assert abs(head["centres"][i][0] - (0.2 + 0.6 * i / 39)) < 0.05, i
    assert abs(head["centres"][50][0] - 0.23) < 0.08
    assert not head["faces"][10] and head["faces"][50][0][0] == 0.2          # the faces belong to their picture
    monkeypatch.setattr(depth, "MAX_S", 2)
    longer = os.path.join(places[0], "long.mp4")
    shutil.copy(path, longer)
    old(longer)
    assert depth.ahead(bright) == 0 and depth.missing() == []          # too long: none, and not tried again


def test_off_means_off(monkeypatch):
    assert os.environ["DREAM_DEPTH"] == "off" and not depth.available()
    assert depth.main(["ahead"]) == 1 and depth.main([]) == 2


def test_the_switch_as_the_subconscious_reads_it(sandbox):
    assert depth.wanted()
    os.makedirs(paths.state_dir(), exist_ok=True)
    for text, want in (('{"depth_ahead": false}', False), ('{"depth_ahead": true}', True), ("{}", True), ("broken", True), ("[]", True)):
        with open(os.path.join(paths.state_dir(), "state.json"), "w") as f:
            f.write(text)
        assert depth.wanted() is want


# ---------- the app ----------
@pytest.fixture
def feed(server, monkeypatch):
    d = server.depthfeed
    monkeypatch.setattr(depth, "available", lambda: True)
    for part in (d.live, d.ahead, d.head):
        monkeypatch.setattr(d, {id(d.live): "live", id(d.ahead): "ahead", id(d.head): "head"}[id(part)], dict(part))
    return d


def local(server):
    from test_rights import client
    return client(server, "local")


def test_the_stage_gets_the_map_of_its_picture(server, feed, monkeypatch):
    rows = []

    async def ask(fn, *args):
        assert fn is depth.live_map
        feed.live["ready"] = True
        rows.append(args[1])
        return depth.Live(bright).map(args[0])
    monkeypatch.setattr(feed, "_ask", ask)
    c = local(server)
    r = c.post("/depth", content=jpeg(disc()))
    assert r.status_code == 200 and opened(r.content).shape == (216, 384, 3) and r.headers["x-near"].startswith("0.")
    assert r.headers["cache-control"] == "no-store" and r.headers["x-faces"] == ""
    assert c.post("/depth", content=jpeg(disc(fore=255))).headers["x-faces"].startswith("0.2,0.3")
    assert c.post("/depth", content=b"nothing").status_code == 415 and feed.state_now()["model"] == "ready"
    monkeypatch.setattr(feed, "MAX_PICTURE", 10)
    assert c.post("/depth", content=jpeg(disc())).status_code == 413
    feed.live["busy"] = True
    assert c.post("/depth", content=b"x").status_code == 429
    # #348: the input's picture has its own turn and its own range, whatever the shown ones do
    monkeypatch.setattr(feed, "MAX_PICTURE", 10 ** 6)
    assert c.post("/depth?of=input", content=jpeg(disc())).status_code == 200
    assert set(rows[:-1]) == {"shown"} and rows[-1] == "input" and feed.live["busy"] and not feed.live["guiding"]
    feed.live["guiding"] = True
    assert c.post("/depth?of=input", content=b"x").status_code == 429


def test_each_row_of_pictures_keeps_its_own_range(monkeypatch):
    monkeypatch.setattr(depth, "_live", {})
    monkeypatch.setattr(depth, "engine", lambda: bright)
    depth.live_map(jpeg(disc()))
    depth.live_map(jpeg(disc(fore=120)), "input")
    assert set(depth._live) == {"shown", "input"} and depth._live["shown"].ends != depth._live["input"].ends


def test_a_process_let_go_for_the_other_picture_is_a_failure_not_a_cancelled_request(feed, monkeypatch):
    import asyncio
    import concurrent.futures

    class Pool(concurrent.futures.Executor):
        def submit(self, fn, *a, **k):
            f = concurrent.futures.Future()
            f.cancel()
            f.set_running_or_notify_cancel()
            return f
    monkeypatch.setitem(feed.live, "pool", Pool())
    monkeypatch.setitem(feed.live, "ready", True)
    with pytest.raises(OSError):
        asyncio.run(feed._ask(depth.live_map, b"x", "input"))


def test_a_dead_model_rests_and_says_so(server, feed, monkeypatch):
    asked = []

    async def ask(fn, *args):
        asked.append(1)
        raise OSError("no network")
    monkeypatch.setattr(feed, "_ask", ask)
    c = local(server)
    assert [c.post("/depth", content=b"x").status_code for _ in range(3)] == [503] * 3 and len(asked) == 1
    assert feed.state_now()["model"] == "failed" and not feed.live["busy"]
    monkeypatch.setattr(depth, "available", lambda: False)
    assert feed.state_now()["model"] == "none" and c.post("/depth", content=b"x").status_code == 503


def test_the_maps_of_a_clip_by_its_address(server, feed, places, monkeypatch):
    path = os.path.join(places[1], "my picture.jpg")
    disc(x=0.7).save(path)
    old(path)
    c = local(server)
    src = "/depth/ahead?src=/media/my%2520picture.jpg"
    assert c.get(src).status_code == 404
    depth.ahead(bright)
    got = c.get(src).json()
    assert got == {"key": paths.file_key(path), "fps": 0, "n": 1}
    r = c.get(f"/depth/ahead/{got['key']}/0")
    assert r.status_code == 200 and r.headers["x-near"].startswith("0.6") or r.headers["x-near"].startswith("0.7")
    assert c.get(f"/depth/ahead/{got['key']}/1").status_code == 404
    assert c.get("/depth/ahead/0123456789abcdef/0").status_code == 404
    for bad in ("", "/media/../state.json", "/media/..%2Fstate.json", "http://elsewhere/media/a.jpg", "/library/file/none.mp4", "/etc/passwd"):
        assert feed.source_path(bad) is None, bad


def test_what_has_no_maps_is_made_by_one_process_unless_switched_off(server, feed, monkeypatch):
    class Proc:
        rc, ended = None, False
        def poll(self): return self.rc
        def terminate(self): self.ended = True
    started, todo = [], [("k", "p")]
    monkeypatch.setattr(depth, "start_ahead", lambda here: started.append(Proc()) or started[-1])
    monkeypatch.setattr(depth, "missing", lambda: todo)
    monkeypatch.setitem(server.hub.state, "depth_ahead", False)
    feed.ahead_step()
    assert not started and feed.state_now() == {"model": "off", "waiting": 1, "ahead": False, "people": feed.state_now()["people"]}
    server.hub.state["depth_ahead"] = True
    feed.ahead_step(); feed.ahead_step()
    assert len(started) == 1 and feed.state_now()["ahead"]
    started[0].rc = 1                                    # it failed: a rest, not a new try at every look
    feed.ahead_step(); feed.ahead_step()
    assert len(started) == 1
    feed.ahead["rest"] = 0
    feed.ahead_step()
    assert len(started) == 2
    server.hub.state["depth_ahead"] = False
    feed._switched()
    assert started[1].ended and feed.ahead["proc"] is None
    server.hub.state["depth_ahead"] = True


def test_the_live_process_goes_when_nobody_asks(server, feed, monkeypatch):
    class Pool:
        gone = False
        def shutdown(self, **k): self.gone = True
    pool = Pool()
    monkeypatch.setattr(depth, "missing", lambda: [])
    monkeypatch.setattr(feed, "TICK_S", 0.01)
    feed.live.update(pool=pool, ready=True, used=time.monotonic())

    async def look(s):
        job = asyncio.create_task(feed.keep())
        await asyncio.sleep(s)
        job.cancel()
    asyncio.run(look(0.1))
    assert not pool.gone
    feed.live["used"] -= feed.IDLE_S + 1
    asyncio.run(look(0.1))
    assert pool.gone and feed.live["pool"] is None and not feed.live["ready"]


def test_output_windows_get_map_and_light_dream_windows_do_not(server, monkeypatch):
    from test_rights import client, ws_url
    told = []
    windows = {"w": {}}
    monkeypatch.setattr(server.hub, "viewers", {"o", "w"})
    monkeypatch.setattr(server.hub, "windows", windows)
    monkeypatch.setattr(server.output.outbox, "post", lambda v, t: told.append((v, t)) or True)
    with client(server, "local").websocket_connect(ws_url(server, "/out", "local")) as ws:
        for m in ({"depth": {"n": 1, "d": "x" * 20000}}, {"light": {"k": 1}}, {"stuff": "x" * 20000}, {"smooth": 1}, {"depth": {"d": "x" * 200000}}):
            ws.send_text(json.dumps(m))
        for _ in range(100):
            if any('"smooth"' in t for _, t in told):
                break
            time.sleep(0.02)
        time.sleep(0.1)
    mine = [(v, next(iter(json.loads(t)))) for v, t in told if v in ("o", "w") and "feeds" not in t and '"stage"' not in t]   # #362: whether a stage is open aside
    assert sorted(mine) == [("o", "depth"), ("o", "light"), ("o", "smooth"), ("o", "stuff"), ("w", "smooth")]   # (#345: stuff)


# ---------- the subconscious ----------
def test_the_subconscious_makes_the_depth_of_new_clips_only_beside_nothing_else(monkeypatch):
    import subconscious
    fine = {"dream": False, "mains": True, "mode": "auto"}
    assert subconscious.depth_due(fine)
    for k, v in (("dream", True), ("mains", False), ("mains", None), ("mode", "stop"), ("mode", "pause")):
        assert not subconscious.depth_due({**fine, k: v})

    class Proc:
        rc, ended = None, False
        def poll(self): return self.rc
        def terminate(self): self.ended = True
    started, todo = [], []
    monkeypatch.setattr(depth, "available", lambda: True)
    monkeypatch.setattr(depth, "missing", lambda: todo)
    s = subconscious.Service(map_=lambda: started.append(Proc()) or started[-1])
    s.depths(fine)
    assert not started
    todo.append(("k", "p"))
    s.depths(fine); s.depths(fine)
    assert len(started) == 1 and not started[0].ended
    s.depths({**fine, "dream": True})                    # Dream starts: it makes them itself
    assert started[0].ended
    started[0].rc = -15
    s.depths({**fine, "dream": True}); s.depths(fine)
    assert len(started) == 1 and s.map_rest > time.time() + 60
