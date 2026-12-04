"""#316: the clip library and its queue (library.py, clipqueue.py) – no model, no GPU: the pictures come from stand-ins for
render.py's functions. What is checked: a batch is motif × styles × count; a job starts only while the live dream rests
(paused or no stage, no live picture for a few seconds) and stops at once when the dream paints on this Mac again – it goes
back to the queue and the models the dream does not use are released; too little memory makes it wait and say why;
"Hold" and ✕; the library's files (video, picture, description), playing, deleting, rolling anew, sharpening; guests reach
none of it (tests/test_rights.py has the routes)."""
import asyncio
import json
import os
import shutil
import threading
import time

import pytest
from PIL import Image

from test_rights import client, key_of, ws_url

FFMPEG = shutil.which("ffmpeg") is not None


@pytest.fixture
def lib(server, monkeypatch, tmp_path):
    """The queue empty and kept in this test's folder; stand-ins for the painter; what Dream tells the pages, recorded."""
    cq, r = server.clipqueue, server.render
    monkeypatch.setattr(cq, "FILE", str(tmp_path / "clipqueue.json"))
    monkeypatch.setattr(cq, "q", {"jobs": [], "hold": False, "why": ""})
    monkeypatch.setattr(cq, "now", {"stop": None, "job": None, "preview": None, "used": False, "told": 0.0})
    monkeypatch.setattr(cq, "seen", {"frame": -1e9})
    monkeypatch.setattr(cq, "free_gb", lambda: 64.0)
    monkeypatch.setitem(server.hub.state, "running", True)
    monkeypatch.setattr(server.hub, "clients", {})
    told = []

    async def broadcast(msg, exclude=None, only=None):
        told.append(json.loads(json.dumps(msg)))
    monkeypatch.setattr(server.hub, "broadcast", broadcast)
    calls = {"pipeline": [], "picture": [], "frames": 0, "released": 0, "gate": None}
    monkeypatch.setattr(r, "pipeline", lambda key: calls["pipeline"].append(key))
    monkeypatch.setattr(r, "style_ready", lambda key, stop=None, wait=0: True)

    def picture(key, prompt, w, h, seed, refine=True, steps=4, look=None):
        calls["picture"].append({"key": key, "prompt": prompt, "w": w, "h": h, "look": look})
        return Image.new("RGB", (w, h), (seed % 255, 40, 90))

    def clip(key, start, prompt, frames, zoom, rot, strength, seed, emit, look=None):
        for i in range(frames):
            if calls["gate"] is not None:
                calls["gate"].wait(2)
            calls["frames"] += 1
            emit(i, start)

    def released():
        calls["released"] += 1
    monkeypatch.setattr(r, "make_picture", picture)
    monkeypatch.setattr(r, "make_clip", clip)
    monkeypatch.setattr(r, "release_unused", released)
    if not FFMPEG:                                  # without ffmpeg the video is a stand-in file (the real one: below)
        def encode(frames, fps, out, loop="pingpong", smooth=1):
            with open(out, "wb") as f:
                f.write(b"fake mp4 " + str(len(frames)).encode())
        monkeypatch.setattr(server.media, "encode_clip", encode)
    monkeypatch.setattr(cq.shutil, "which", lambda name: "/usr/bin/" + name)
    return type("Lib", (), {"cq": cq, "told": told, "calls": calls, "lib": server.library, "server": server})


def post(server, path, body=None, role="local"):
    return client(server, role).post(path, json=body or {}, params=key_of(server, role))


def get(server, path, role="local"):
    return client(server, role).get(path, params=key_of(server, role))


def step(cq):
    asyncio.run(cq.step())


def test_a_batch_is_motif_times_styles_times_count(lib, server):
    r = post(server, "/library/jobs", {"prompt": "a lighthouse made of jellyfish", "method": "camera",
                                       "styles": ["", "watercolour", "stained glass"], "count": 2})
    assert r.status_code == 200 and r.json() == {"added": 6}
    jobs = lib.cq.q["jobs"]
    assert [j["style"] for j in jobs] == ["", "", "watercolour", "watercolour", "stained glass", "stained glass"]
    assert {j["model"] for j in jobs if j["style"] == "watercolour"} == {"sdxl-turbo"}     # a style model needs SDXL-Turbo
    assert all(j["state"] == "waiting" and j["method"] == "camera" for j in jobs)
    assert len({j["seed"] for j in jobs}) == 6                                              # every clip its own
    assert lib.told[-1]["clipq"]["jobs"][0]["prompt"] == "a lighthouse made of jellyfish"
    with open(lib.cq.FILE) as f:                                                            # kept for a restart
        assert len(json.load(f)["jobs"]) == 6


def test_an_empty_motif_is_the_dreams_prompt(lib, server, monkeypatch):
    monkeypatch.setitem(server.hub.state, "prompt", "an orchestra of empty chairs")
    assert post(server, "/library/jobs", {"method": "camera"}).json() == {"added": 1}
    assert lib.cq.q["jobs"][0]["prompt"] == "an orchestra of empty chairs"


@pytest.mark.parametrize("body, code", [
    ({"method": "flight", "prompt": "x"}, "method"),                 # no such method
    ({"method": "journey", "prompt": "x"}, "stations"),              # #317: a journey needs 2 to 4 motifs
    ({"method": "journey", "prompt": "x", "stations": ["a", "b", "c", "d"]}, "stations"),
    ({"method": "journey", "prompt": "x", "stations": "a"}, "stations"),
    ({"method": "camera", "prompt": "x", "styles": ["no such style"]}, "style"),
    ({"method": "camera", "prompt": "x", "styles": "watercolour"}, "style"),
    ({"method": "camera", "prompt": "x", "count": 0}, "count"),
    ({"method": "camera", "prompt": "x", "count": 11}, "count"),
    ({"method": "camera", "prompt": "x", "count": "many"}, "count"),
    ({"method": "camera", "prompt": "x", "styles": ["", "watercolour", "crayon", "pixel"], "count": 8}, "batch"),
])
def test_what_is_refused(lib, server, body, code):
    r = post(server, "/library/jobs", body)
    assert r.status_code == 400 and r.json() == {"error": code}
    assert lib.cq.q["jobs"] == []


def test_guests_make_no_batches(lib, server):
    """A guest makes single clips as before (the gallery) – the library and its queue are Dream Control's."""
    for path in ("/library/jobs", "/library/hold"):
        assert post(server, path, {"method": "camera", "prompt": "x"}, role="guest").status_code == 403
    assert lib.cq.q["jobs"] == [] and lib.cq.q["hold"] is False


def test_nothing_starts_while_the_dream_runs(lib, server, monkeypatch):
    """The live dream always comes first: a stage that dreams, or a live picture a moment ago, keeps the queue waiting."""
    post(server, "/library/jobs", {"method": "camera", "prompt": "a whale under ice"})
    monkeypatch.setattr(server.hub, "clients", {object(): "stage"})          # a stage is open and dreams
    for _ in range(3):
        step(lib.cq)
    assert lib.calls["pipeline"] == [] and lib.calls["frames"] == 0      # nothing of the GPU was touched
    assert lib.cq.q["why"] == "dream" and lib.told[-1]["clipq"]["why"] == "dream"
    monkeypatch.setattr(server.hub, "clients", {})                          # the stage is closed …
    lib.cq.live_frame()                                                     # … but a picture was painted just now
    step(lib.cq)
    assert lib.calls["frames"] == 0 and lib.cq.q["why"] == "dream"


def test_a_paused_dream_lets_the_queue_run(lib, server, monkeypatch):
    post(server, "/library/jobs", {"method": "camera", "prompt": "a whale under ice", "styles": ["watercolour"]})
    monkeypatch.setattr(server.hub, "clients", {object(): "stage"})
    monkeypatch.setitem(server.hub.state, "running", False)                 # ⏸ on the stage
    step(lib.cq)
    assert lib.cq.q["jobs"] == []
    clips = lib.lib.clips()
    assert len(clips) == 1
    c = clips[0]
    assert c["prompt"] == "a whale under ice" and c["style"] == "watercolour" and c["method"] == "camera"
    assert c["model"] == "sdxl-turbo" and "Stability AI" in c["licence"] and c["secs"] == 5
    assert lib.calls["picture"][0]["look"] == {"style": "watercolour", "sa": 1.0}
    assert lib.calls["frames"] == lib.cq.CAMERA["frames"]
    folder = lib.lib.folder()
    assert sorted(os.listdir(folder)) == sorted(c["id"] + e for e in (".mp4", ".jpg", ".json"))
    assert folder.endswith(os.path.join("saved", "Library"))
    assert any("library" in m for m in lib.told)                           # the pages fetch the library anew


def test_the_live_dream_stops_a_job_at_once(lib, server):
    """A live picture arrives while a clip is computed: the job stops after the step under way, goes back to the queue
    from its start, and the models the dream does not use are released."""
    post(server, "/library/jobs", {"method": "camera", "prompt": "smoke rings"})
    gate = threading.Event()
    lib.calls["gate"] = gate

    async def go():
        task = asyncio.create_task(lib.cq.step())
        while lib.calls["frames"] < 1:
            gate.set(); gate.clear()
            await asyncio.sleep(0.01)
        lib.cq.live_frame()                         # render_api: the stage paints on this Mac again
        gate.set()
        await asyncio.wait_for(task, 5)
    asyncio.run(go())
    job = lib.cq.q["jobs"][0]
    assert job["state"] == "waiting" and job["progress"] == 0.0
    assert lib.calls["frames"] < lib.cq.CAMERA["frames"]
    assert lib.calls["released"] >= 1
    assert lib.lib.clips() == []                    # nothing half made in the library
    assert not os.path.isdir(lib.lib.folder()) or not os.listdir(lib.lib.folder())


def test_render_api_tells_every_live_picture(server):
    assert server.clipqueue.live_frame in server.render_api.on_frame


def test_too_little_memory_waits_and_says_why(lib, server, monkeypatch):
    post(server, "/library/jobs", {"method": "camera", "prompt": "x", "styles": ["pixel"]})
    monkeypatch.setattr(lib.cq, "free_gb", lambda: 5.0)                    # SDXL-Turbo not loaded: it needs more
    step(lib.cq)
    assert lib.cq.q["why"] == "memory" and lib.calls["pipeline"] == []
    monkeypatch.setattr(lib.cq, "free_gb", lambda: 20.0)
    step(lib.cq)
    assert lib.cq.q["why"] == "" and lib.cq.q["jobs"] == []


def test_hold_and_remove(lib, server):
    post(server, "/library/jobs", {"method": "camera", "prompt": "x", "count": 2})
    assert post(server, "/library/hold", {"hold": True}).json() == {"hold": True}
    step(lib.cq)
    assert lib.cq.q["why"] == "hold" and lib.calls["frames"] == 0
    jid = lib.cq.q["jobs"][0]["id"]
    assert post(server, f"/library/jobs/{jid}/delete").json() == {"ok": True}
    assert [j["id"] for j in lib.cq.q["jobs"]] != [jid] and len(lib.cq.q["jobs"]) == 1
    assert post(server, f"/library/jobs/{jid}/delete").status_code == 404
    assert post(server, "/library/hold").json() == {"hold": False}          # without a body: toggled
    step(lib.cq)
    assert lib.cq.q["jobs"] == [] and len(lib.lib.clips()) == 1


def test_a_failed_job_stays_with_its_reason_and_the_queue_goes_on(lib, server, monkeypatch):
    post(server, "/library/jobs", {"method": "camera", "prompt": "x", "count": 2})

    def broken(*a, **k):
        raise RuntimeError("out of memory")
    monkeypatch.setattr(server.render, "make_picture", broken)
    step(lib.cq)
    assert lib.cq.q["jobs"][0]["state"] == "failed" and "out of memory" in lib.cq.q["jobs"][0]["error"]
    step(lib.cq)                                                            # the next one is tried
    assert [j["state"] for j in lib.cq.q["jobs"]] == ["failed", "failed"]


def test_a_restart_starts_a_job_under_way_again(lib, server):
    with open(lib.cq.FILE, "w") as f:
        json.dump({"hold": True, "jobs": [{"id": "a1", "method": "camera", "prompt": "x", "style": "", "state": "running",
                                           "progress": 0.4}, {"id": "b2", "method": "no such", "state": "waiting"}]}, f)
    lib.cq.load()
    assert lib.cq.q["hold"] is True
    assert [(j["id"], j["state"], j["progress"]) for j in lib.cq.q["jobs"]] == [("a1", "waiting", 0)]


def made(lib, server, prompt="a mushroom cathedral"):
    post(server, "/library/jobs", {"method": "camera", "prompt": prompt})
    step(lib.cq)
    return lib.lib.clips()[0]


def test_the_library_lists_plays_and_deletes(lib, server):
    c = made(lib, server)
    r = get(server, "/library", "control").json()
    assert [x["id"] for x in r["clips"]] == [c["id"]]
    tile = r["clips"][0]
    assert tile["url"] == f"/library/file/{c['id']}.mp4" and tile["thumb"] == f"/library/file/{c['id']}.jpg"
    assert r["folder"].endswith("Library")
    assert get(server, tile["thumb"], "control").headers["content-type"] == "image/jpeg"
    assert get(server, tile["thumb"], "guest").status_code == 403
    assert post(server, f"/library/{c['id']}/use", role="control").json() == {"ok": True}
    assert lib.told[-1] == {"cmd": "media", "arg": {"kind": "vid", "url": tile["url"]}}
    assert post(server, f"/library/{c['id']}/delete", role="control").json() == {"ok": True}
    assert {"cmd": "gallery_removed", "arg": {"urls": [tile["url"]]}} in lib.told    # was it the input: the stage dreams on
    assert lib.lib.clips() == [] and os.listdir(lib.lib.folder()) == []
    assert post(server, f"/library/{c['id']}/use").status_code == 404


@pytest.mark.parametrize("name", ["../state.json", "x.mp4", "20261203-120000-ab12.json", "20261203-120000-ab12.mp4.jpg"])
def test_only_the_librarys_own_files(lib, server, name):
    assert client(server, "local").get(f"/library/file/{name}").status_code == 404


def test_roll_anew_replaces_the_clip_when_the_new_one_is_done(lib, server):
    old = made(lib, server, "a fish city at night")
    assert post(server, f"/library/{old['id']}/replace").json() == {"ok": True}
    job = lib.cq.q["jobs"][0]
    assert job["replaces"] == old["id"] and job["prompt"] == "a fish city at night" and job["seed"] != old["seed"]
    time.sleep(1.05)                                          # a new id (they carry the second)
    step(lib.cq)
    clips = lib.lib.clips()
    assert len(clips) == 1 and clips[0]["id"] != old["id"] and clips[0]["prompt"] == "a fish city at night"


def test_the_queue_rests_and_gives_the_memory_back(lib, server):
    made(lib, server)
    before = lib.calls["released"]
    step(lib.cq)                                              # nothing left to do
    assert lib.calls["released"] == before + 1
    step(lib.cq)
    assert lib.calls["released"] == before + 1               # once


@pytest.mark.skipif(not FFMPEG, reason="needs ffmpeg")
def test_a_real_clip_and_sharpening(lib, server, monkeypatch):
    """With ffmpeg: the clip is a real 5 s video (forth and back), and "Sharpen" makes its 1080p version beside it."""
    import subprocess
    c = made(lib, server)
    path = os.path.join(lib.lib.folder(), c["id"] + ".mp4")
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries",
                            "stream=nb_read_frames,width,height,r_frame_rate", "-of", "json", path],
                           capture_output=True, text=True, check=True)
    s = json.loads(probe.stdout)["streams"][0]
    assert int(s["nb_read_frames"]) == 60 and s["r_frame_rate"] == "12/1"          # 5 s at 12 frames a second
    seen = []

    def upscale(img, height):
        seen.append(img.size)
        return img.resize((round(img.width * height / img.height / 2) * 2, height))
    monkeypatch.setattr(server.render, "upscale", upscale)
    assert post(server, f"/library/{c['id']}/sharpen").json() == {"ok": True}
    assert post(server, f"/library/{c['id']}/sharpen").json() == {"ok": True}       # once in the queue
    assert len(lib.cq.q["jobs"]) == 1
    step(lib.cq)
    assert lib.cq.q["jobs"] == [] and len(seen) == int(s["nb_read_frames"])
    sharp = os.path.join(lib.lib.folder(), c["id"] + "-1080p.mp4")
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=height",
                            "-of", "json", sharp], capture_output=True, text=True, check=True)
    assert json.loads(probe.stdout)["streams"][0]["height"] == 1080
    assert lib.lib.clips()[0]["sharp"] is True
    post(server, f"/library/{c['id']}/delete")
    assert os.listdir(lib.lib.folder()) == []                # the sharpened one goes with it


def test_the_size_is_the_dreams(server):
    assert server.clipqueue.size_of({"size": 512, "aspect": "square"}) == (512, 512)
    assert server.clipqueue.size_of({"size": 512, "aspect": "wide"}) == (896, 512)
    assert server.clipqueue.size_of({"size": 700, "aspect": "wide"}) == (1344, 768)


def test_control_hears_the_queue_when_it_connects(server):
    with client(server, "control").websocket_connect(ws_url(server, "/ctl", "control")) as ws:
        for _ in range(60):
            m = ws.receive_json()
            if "clipq" in m:
                assert set(m["clipq"]) >= {"hold", "why", "jobs", "ready", "styles"}
                assert m["clipq"]["ready"] == ["camera", "journey", "motion"]
                break
        else:
            pytest.fail("no clip queue in the greeting")


def test_a_style_that_cannot_be_loaded_fails_the_job(lib, server, monkeypatch):
    """Never a clip without the style it was asked for."""
    monkeypatch.setattr(server.render, "style_ready", lambda key, stop=None, wait=0: False)
    post(server, "/library/jobs", {"method": "camera", "prompt": "x", "styles": ["crayon"]})
    step(lib.cq)
    job = lib.cq.q["jobs"][0]
    assert job["state"] == "failed" and "crayon" in job["error"] and lib.lib.clips() == []


def test_a_picture_on_request_waits_for_its_style_model(server, monkeypatch):
    st = server.render.styles
    monkeypatch.setattr(st, "_paths", {})
    monkeypatch.setitem(st.state, "loading", None)

    def download(key):                               # arrives a moment later, as from the hub
        st.state["loading"] = key

        def done():
            time.sleep(0.3)
            st._paths[key] = "/nowhere/" + key
            st.state["loading"] = None
        threading.Thread(target=done, daemon=True).start()
    monkeypatch.setattr(st, "_download", download)
    assert server.render.style_ready("crayon") is True
    assert server.render.style_ready("") is True and server.render.style_ready("no such") is True
    stop = threading.Event()
    stop.set()
    monkeypatch.setattr(st, "_paths", {})
    assert server.render.style_ready("pixel", stop) is False   # the live dream came back meanwhile
