"""#318: real motion – Dream paints a start picture from motif and style, a video model (Wan 2.2 TI2V-5B) moves it.
No model, no GPU, no download: render.make_motion runs with a stand-in for the video model (it calls the step callback
like diffusers does and returns frames), the queue's job with stand-ins for the download and the model. What is checked:
the video's size, the text encoder gone before the model comes, a live picture stops the job after the step under way
(the GPU is free again), the first job downloads the model and says how far, the clip is a 5 s loop with both
licences, and rolling anew keeps the method."""
import asyncio
import contextlib
import json
import os
import shutil
import subprocess
import threading
import types

import pytest
from PIL import Image

from test_library import lib, post, step  # noqa: F401  (the queue's sandbox)

FFMPEG = shutil.which("ffmpeg") is not None


class FakeVideo:
    """Stands in for WanImageToVideoPipeline: as many steps as asked, the callback after each, then the frames."""
    def __init__(self, log):
        self.log = log

    def __call__(self, image, prompt_embeds, negative_prompt_embeds, height, width, num_frames, num_inference_steps,
                 guidance_scale, generator, output_type, callback_on_step_end):
        self.log.append({"size": (width, height), "image": image.size, "frames": num_frames, "steps": num_inference_steps,
                         "embeds": prompt_embeds, "negative": negative_prompt_embeds})
        for i in range(num_inference_steps):
            callback_on_step_end(self, i, 1000 - i, {})
        frames = [Image.new("RGB", (width, height), (i * 4 % 256, 80, 160)) for i in range(num_frames)]
        return types.SimpleNamespace(frames=[frames])


@pytest.fixture
def video(server, monkeypatch):
    r, log = server.render, []
    monkeypatch.setattr(r, "_motion_embeds", lambda prompt: log.append({"prompt": prompt}) or ("pe", "ne"))
    monkeypatch.setattr(r, "_motion_pipe", lambda: FakeVideo(log))
    monkeypatch.setattr(r.torch, "Generator", lambda device: types.SimpleNamespace(manual_seed=lambda s: s), raising=False)
    monkeypatch.setattr(r.torch, "no_grad", contextlib.nullcontext)
    return log


def test_the_videos_size_keeps_the_pictures_shape(server):
    size = server.render.motion_size
    assert size(1344, 768) == (960, 544)                    # 16:9 – a third of Wan's native 1280 × 704
    assert size(768, 768) == (736, 736)
    w, h = size(1000, 700)
    assert w % 32 == 0 and h % 32 == 0 and abs(w / h - 1000 / 700) < 0.05
    assert size(1280, 704, area=1280 * 704) == (1280, 704)


def test_make_motion_moves_the_picture(server, video):
    start = Image.new("RGB", (1344, 768), (200, 30, 30))
    steps, times = [], {}
    frames = server.render.make_motion(start, "a whale of glass", 7, lambda i, n: steps.append((i, n)), times=times)
    assert len(frames) == 61 and frames[0].size == (960, 544)
    assert video[0]["prompt"].startswith("a whale of glass, ") and "motion" in video[0]["prompt"]
    assert video[1]["image"] == (960, 544) and video[1]["embeds"] == "pe" and video[1]["negative"] == "ne"
    assert steps == [(i, 30) for i in range(30)]
    assert times["size"] == [960, 544] and times["steps"] == 30 and times["total_s"] >= 0
    assert not server.render.gpu_lock._is_owned()


def test_a_step_that_stops_ends_it_and_frees_the_gpu(server, video):
    class Stop(Exception):
        pass

    def step_(i, n):
        if i == 3:
            raise Stop
    with pytest.raises(Stop):
        server.render.make_motion(Image.new("RGB", (64, 64)), "x", 1, step_)
    got = []

    def live():
        if server.render.gpu_lock.acquire(timeout=1):
            got.append(True)
            server.render.gpu_lock.release()
    t = threading.Thread(target=live)
    t.start(), t.join()
    assert got == [True]                                    # the live dream gets the GPU at once


def test_the_text_encoder_goes_before_the_model_comes(server, monkeypatch):
    """The embeddings are made by a pipeline without the model, which is let go; the model is loaded without the encoder."""
    r, made = server.render, []
    diffusers = types.ModuleType("diffusers")

    class Pipe:
        @classmethod
        def from_pretrained(cls, repo, **kw):
            made.append(kw)
            p = cls()
            p.text_encoder = types.SimpleNamespace(to=lambda d: None)
            p.vae = types.SimpleNamespace(enable_tiling=lambda: None)
            return p

        def encode_prompt(self, **kw):
            return "pe", "ne"

        def to(self, d):
            return self

        def set_progress_bar_config(self, **kw):
            pass
    diffusers.WanImageToVideoPipeline = Pipe
    diffusers.AutoencoderKLWan = types.SimpleNamespace(from_pretrained=lambda repo, **kw: "vae")
    monkeypatch.setitem(__import__("sys").modules, "diffusers", diffusers)
    monkeypatch.setattr(r.torch, "bfloat16", "bfloat16", raising=False)
    monkeypatch.setattr(r.torch, "no_grad", contextlib.nullcontext)
    monkeypatch.setattr(r, "_motion", {})
    freed = []
    monkeypatch.setattr(r, "_free_memory", lambda: freed.append(1))
    assert r._motion_embeds("x") == ("pe", "ne")
    assert made[0]["transformer"] is None and made[0]["vae"] is None and freed
    r._motion_pipe()
    assert made[1]["text_encoder"] is None and made[1]["tokenizer"] is None and made[1]["vae"] == "vae"
    assert all(k["local_files_only"] for k in made)          # the download is the queue's, never a load's
    r.release_unused()
    assert r._motion == {}


def _motion_job(lib, monkeypatch, ready=True, download=None):
    r = lib.server.render
    monkeypatch.setattr(r, "motion_ready", lambda: ready)
    if download:
        monkeypatch.setattr(r, "motion_download", download)

    def motion(start, prompt, seed, step=None, **kw):
        lib.calls["motion"] = {"start": start.size, "prompt": prompt}
        for i in range(4):
            if lib.calls["gate"] is not None:
                lib.calls["gate"].wait(2)
            lib.calls["frames"] += 1
            step(i, 4)
        return [Image.new("RGB", (128, 72), (i * 4, 80, 160)) for i in range(61)]
    monkeypatch.setattr(r, "make_motion", motion)
    monkeypatch.setattr(r, "release_all", lambda: lib.calls.__setitem__("released", lib.calls["released"] + 1))


def test_a_motion_job_paints_the_start_picture_and_moves_it(lib, server, monkeypatch):
    _motion_job(lib, monkeypatch)
    monkeypatch.setitem(server.hub.state, "running", False)
    r = post(server, "/library/jobs", {"method": "motion", "prompt": "a choir of moths", "styles": ["watercolour"]})
    assert r.json() == {"added": 1}
    assert lib.cq.need_gb(lib.cq.q["jobs"][0]) >= 15                   # the video model needs a lot of memory
    step(lib.cq)
    assert lib.cq.q["jobs"] == []
    pic = lib.calls["picture"][0]
    assert pic["look"] == {"style": "watercolour", "sa": 1.0}            # motif and style as for every clip
    assert lib.calls["motion"]["prompt"] == "a choir of moths"
    assert lib.calls["released"] >= 1                                   # the picture models go before the video model
    c = lib.lib.clips()[0]
    assert c["method"] == "motion" and c["secs"] == 5
    assert "Stability AI" in c["licence"] and "Apache 2.0" in c["licence"]


def test_every_picture_model_goes_before_the_video_model(server, monkeypatch):
    """Even the dream's own (it rests): on a 32 GB Mac the video model needs nearly all memory. The memory check counts
    what goes with it."""
    r, freed = server.render, []
    monkeypatch.setattr(r, "_pipes", {"sd-turbo": object(), "sdxl-turbo": object()})
    monkeypatch.setitem(r.model_state, "active", "sd-turbo")
    job = {"method": "motion", "model": "sd-turbo"}
    assert server.clipqueue.need_gb(job) == server.clipqueue.MOTION_GB - 4.0 - 9.0
    monkeypatch.setattr(r, "release", lambda key: (freed.append(key), r._pipes.pop(key)))
    r.release_all()
    assert sorted(freed) == ["sd-turbo", "sdxl-turbo"] and r.model_state["active"] is None
    assert server.clipqueue.need_gb(job) == server.clipqueue.MOTION_GB


def test_the_first_motion_job_downloads_the_model(lib, server, monkeypatch):
    notes = []

    def download(stop, report):
        for gb in (0.0, 12.0, 34.2):
            report(gb)
            notes.append(lib.cq.q["jobs"][0].get("note"))
        return True
    _motion_job(lib, monkeypatch, ready=False, download=download)
    monkeypatch.setitem(server.hub.state, "running", False)
    post(server, "/library/jobs", {"method": "motion", "prompt": "x"})
    step(lib.cq)
    assert notes == ["0/34 GB", "12/34 GB", "34/34 GB"]
    assert len(lib.lib.clips()) == 1


def test_a_download_stopped_by_the_dream_puts_the_job_back(lib, server, monkeypatch):
    _motion_job(lib, monkeypatch, ready=False, download=lambda stop, report: False)
    monkeypatch.setitem(server.hub.state, "running", False)
    post(server, "/library/jobs", {"method": "motion", "prompt": "x"})
    step(lib.cq)
    job = lib.cq.q["jobs"][0]
    assert job["state"] == "waiting" and job["progress"] == 0.0 and not job.get("note")
    assert lib.lib.clips() == []


def test_the_live_dream_stops_a_motion_job(lib, server, monkeypatch):
    _motion_job(lib, monkeypatch)
    post(server, "/library/jobs", {"method": "motion", "prompt": "smoke"})
    gate = threading.Event()
    lib.calls["gate"] = gate

    async def go():
        task = asyncio.create_task(lib.cq.step())
        while lib.calls["frames"] < 1:
            gate.set(); gate.clear()
            await asyncio.sleep(0.01)
        lib.cq.live_frame()
        gate.set()
        await asyncio.wait_for(task, 5)
    monkeypatch.setitem(server.hub.state, "running", False)
    asyncio.run(go())
    job = lib.cq.q["jobs"][0]
    assert job["state"] == "waiting" and lib.calls["frames"] < 4 and lib.lib.clips() == []


def test_roll_anew_keeps_real_motion(lib, server, monkeypatch):
    _motion_job(lib, monkeypatch)
    monkeypatch.setitem(server.hub.state, "running", False)
    post(server, "/library/jobs", {"method": "motion", "prompt": "sea"})
    step(lib.cq)
    old = lib.lib.clips()[0]
    post(server, f"/library/{old['id']}/replace")
    assert lib.cq.q["jobs"][0]["method"] == "motion"


@pytest.mark.skipif(not FFMPEG, reason="needs ffmpeg")
def test_a_real_motion_clip_is_a_5_s_loop(lib, server, monkeypatch):
    _motion_job(lib, monkeypatch)
    monkeypatch.setitem(server.hub.state, "running", False)
    post(server, "/library/jobs", {"method": "motion", "prompt": "sea"})
    step(lib.cq)
    c = lib.lib.clips()[0]
    path = os.path.join(lib.lib.folder(), c["id"] + ".mp4")
    probe = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries",
                                       "stream=nb_read_frames,r_frame_rate", "-of", "json", path],
                                      capture_output=True, text=True, check=True).stdout)["streams"][0]
    assert (int(probe["nb_read_frames"]), probe["r_frame_rate"]) == (120, "24/1")     # 61 frames forth and back
