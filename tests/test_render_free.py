"""Emptying the GPU cache after "out of memory" waits for the picture being painted (2026-12-03: emptying the MPS graph
cache beside a running convolution aborted the whole app). No GPU: the stand-in for torch only counts the calls."""
import threading
import time
import types

import numpy as np
import pytest


def test_free_after_error_waits_for_the_gpu(server, monkeypatch):
    r = server.render
    emptied = []
    monkeypatch.setattr(r, "device", "mps")
    monkeypatch.setattr(r.torch, "mps", types.SimpleNamespace(empty_cache=lambda: emptied.append(time.monotonic())),
                        raising=False)
    with r.gpu_lock:                                  # a picture is being painted
        t = threading.Thread(target=r.free_after_error)
        t.start()
        time.sleep(0.2)
        assert emptied == []                          # … so nothing is emptied beside it
    t.join(2)
    assert len(emptied) == 1


def test_the_transformation_acts_evenly_up_to_one(server):
    """One step of a turbo model: 0.5 to 0.99 all started at the same noise, then it jumped."""
    r = server.render
    kept = np.cumprod(1 - np.linspace(0.00085 ** 0.5, 0.012 ** 0.5, 1000) ** 2)       # as Stable Diffusion was trained
    runs = [r._noise_steps(kept, r.noise_start(s), 1) for s in (0.3, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95, 1.0)]
    starts, sigmas = [at[0] for at, _ in runs], [s[0] for _, s in runs]
    assert all(b - a > 20 for a, b in zip(starts, starts[1:])), starts
    assert sigmas == sorted(sigmas) and starts[-1] == 999 and abs(starts[1] - 499.5) < 1
    assert max(b - a for a, b in zip(starts[2:], starts[3:])) < 130, starts           # no jump on the way
    at, sigmas = r._noise_steps(kept, 0.8, 2)
    assert [round(t) for t in at] == [799, 400] and len(sigmas) == 3 and sigmas[0] > sigmas[1] > sigmas[2] == 0


def test_the_scheduler_is_its_old_self_after_a_picture(server):
    r, calls = server.render, []

    class Scheduler:
        alphas_cumprod = None

        def set_timesteps(self, n, device=None):
            calls.append(n)

    pipe = types.SimpleNamespace(scheduler=Scheduler())
    with pytest.raises(ValueError), r._started_at(pipe, 0.8):
        assert "set_timesteps" in vars(pipe.scheduler)
        raise ValueError                              # a picture that fails
    pipe.scheduler.set_timesteps(3)
    assert calls == [3] and not vars(pipe.scheduler)


def test_every_emptying_waits_for_the_gpu(server, monkeypatch):
    """#310: diffusers and accelerate empty the cache themselves while a model loads beside the one that paints."""
    r = server.render
    emptied = []
    monkeypatch.setattr(r.torch, "mps", types.SimpleNamespace(empty_cache=lambda: emptied.append(time.monotonic())),
                        raising=False)
    r._guard_emptying()
    r._guard_emptying()                               # once only
    with r.gpu_lock:                                  # a picture is being painted
        t = threading.Thread(target=r.torch.mps.empty_cache)   # a library loading weights
        t.start()
        time.sleep(0.2)
        assert emptied == []
    t.join(2)
    assert len(emptied) == 1
    with r.gpu_lock:                                  # inside a step that holds the GPU itself: no deadlock
        r.torch.mps.empty_cache()
    assert len(emptied) == 2


def test_the_video_model_goes_before_a_picture(server, monkeypatch):
    """#333: a memory (video model) and then the start picture (SDXL) in one process – the video model is let go first."""
    import subconscious
    r = server.render
    r._motion["pipe"] = object()
    painted = []
    monkeypatch.setattr(r, "make_still", lambda *a, **k: painted.append(dict(r._motion)) or "picture")
    assert subconscious.Painter().still("p", 1, [], [], None, None) == "picture"
    assert painted == [{}]
    r.release_motion()                                # nothing held: nothing to do


def test_made_by_itself_leaves_the_live_dream_most_of_the_card(server):
    """#352: a picture or clip made in the background waits after each pass so long that it holds the graphics card
    at most render.GENTLE_SHARE of the time (the live pictures are painted meanwhile); never longer than GENTLE_MAX_S."""
    r, slept = server.render, []
    assert r.gentle(0.5, sleep=slept.append) == pytest.approx(0.5 * (1 / r.GENTLE_SHARE - 1))
    assert 0.5 / (0.5 + slept[0]) == pytest.approx(r.GENTLE_SHARE)
    assert r.gentle(60, sleep=slept.append) == r.GENTLE_MAX_S
    assert r.gentle(0, sleep=slept.append) == 0 and len(slept) == 2


def test_a_clip_made_by_itself_rests_after_every_frame(server, monkeypatch):
    r, rests, frames = server.render, [], []
    monkeypatch.setattr(r, "pipeline", lambda key: None)
    monkeypatch.setattr(r, "_ready", lambda key: True)
    monkeypatch.setattr(r, "_render", lambda key, img, *a, **k: img)
    from PIL import Image
    r.make_clip("sd-turbo", Image.new("RGB", (64, 64)), "a quiet lake", 5, 0.01, 0.1, 0.25, 1,
                lambda i, img: frames.append(i), rest=rests.append)
    assert frames == [0, 1, 2, 3, 4] and len(rests) == 5 and all(t >= 0 for t in rests)
