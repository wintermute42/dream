"""Emptying the GPU cache after "out of memory" waits for the picture being painted (2026-12-03: emptying the MPS graph
cache beside a running convolution aborted the whole app). No GPU: the stand-in for torch only counts the calls."""
import threading
import time
import types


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
