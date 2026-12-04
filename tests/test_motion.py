"""#318: real motion – a video model (Wan 2.2 TI2V-5B) moves a picture. No model, no GPU, no download:
render.make_motion runs with a stand-in for the video model (it calls the step callback like diffusers does and returns
frames). What is checked: the video's size, the text encoder gone before the model comes, a step that stops ends it and
frees the GPU, every picture model goes first – and #327: the clip queue beside the live dream takes no real motion
any more (the dream workshop makes it, tests/test_workshop.py)."""
import contextlib
import json
import os
import shutil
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


def test_every_picture_model_goes_before_the_video_model(server, monkeypatch):
    """Even the dream's own: on a 32 GB Mac the video model needs nearly all memory."""
    r, freed = server.render, []
    monkeypatch.setattr(r, "_pipes", {"sd-turbo": object(), "sdxl-turbo": object()})
    monkeypatch.setitem(r.model_state, "active", "sd-turbo")
    monkeypatch.setattr(r, "release", lambda key: (freed.append(key), r._pipes.pop(key)))
    r.release_all()
    assert sorted(freed) == ["sd-turbo", "sdxl-turbo"] and r.model_state["active"] is None


def test_real_motion_is_made_only_in_the_dream_workshop(lib, server, tmp_path):  # noqa: F811
    """#327: the queue beside the live dream takes no real motion any more; a job of an earlier version is dropped, a
    real-motion clip of the library is rolled anew in the workshop."""
    r = post(server, "/library/jobs", {"method": "motion", "prompt": "a choir of moths"})
    assert r.status_code == 400 and r.json()["error"] == "method"
    assert "motion" not in lib.cq.status()["ready"]
    with open(lib.cq.FILE, "w", encoding="utf-8") as f:
        json.dump({"jobs": [{"id": "a", "method": "motion", "state": "waiting"},
                            {"id": "b", "method": "camera", "state": "running"}]}, f)
    lib.cq.load()
    assert [(j["id"], j["state"]) for j in lib.cq.q["jobs"]] == [("b", "waiting")]
    os.makedirs(lib.lib.folder(), exist_ok=True)
    cid = "20261204-010203-sea-ab12"
    Image.new("RGB", (8, 8)).save(os.path.join(lib.lib.folder(), cid + ".jpg"))
    open(os.path.join(lib.lib.folder(), cid + ".mp4"), "wb").close()
    with open(os.path.join(lib.lib.folder(), cid + ".json"), "w", encoding="utf-8") as f:
        json.dump({"method": "motion", "prompt": "sea"}, f)
    r = post(server, f"/library/{cid}/replace")
    assert r.status_code == 400 and r.json()["error"] == "workshop"
