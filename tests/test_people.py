"""#380: people stay real – where the persons of the input are (people.py; Vision is a stand-in here), the route the
stage asks (depthfeed.py, this Mac only), and how the Syphon source keeps them (output.py). Invented pictures only."""
import asyncio
import base64
import io
import json

import numpy as np
import pytest
from PIL import Image

import people


def picture(w=320, h=180, x=0.5, r=0.2, fore=230, back=20, mode="RGB"):
    yy, xx = np.mgrid[0:h, 0:w]
    inside = (xx / w - x) ** 2 * (w / h) ** 2 + (yy / h - 0.5) ** 2 < r * r
    return Image.fromarray(np.where(inside, fore, back).astype(np.uint8)).convert(mode)


def jpeg(img) -> bytes:
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=95)
    return buf.getvalue()


# ---------- the mask ----------
def test_the_mask_has_the_pictures_shape_and_is_small(monkeypatch):
    got = {}

    def outline(rgb, quality=people.QUALITY):
        got["size"] = rgb.shape
        return (rgb[..., 0] > 128).astype(np.uint8) * 255
    monkeypatch.setattr(people, "outline", outline)
    data = people.live_mask(jpeg(picture(1280, 720)))
    m = np.asarray(Image.open(io.BytesIO(data)))
    assert m.shape == (180, 320) and max(m.shape) == people.MASK_SIDE
    assert got["size"] == (288, people.SIDE, 3)               # Vision is given the picture small, never larger than it is
    assert m[90, 160] > 200 and m[5, 5] < 30
    assert people.live_mask(jpeg(picture(200, 100))) and got["size"][1] == 200


def test_nobody_and_no_vision_give_no_mask(monkeypatch):
    monkeypatch.setattr(people, "outline", lambda rgb, quality=None: None)
    assert people.live_mask(jpeg(picture())) == b""
    with pytest.raises(ValueError):
        people.live_mask(b"not a picture")
    monkeypatch.setattr(people, "_vision", {"off": True})
    assert people.outline(np.zeros((16, 16, 3), np.uint8)) is None      # (on this system there is no Vision)


def test_only_on_a_mac_and_switched_off_by_its_variable(monkeypatch):
    monkeypatch.setattr(people.sys, "platform", "linux")
    assert not people.available()
    monkeypatch.setattr(people.sys, "platform", "darwin")
    monkeypatch.setenv("DREAM_PEOPLE", "off")
    assert not people.available()


# ---------- the Syphon source: the same numbers as the stage ----------
def test_kept_persons_lie_over_the_dream_a_little_wider_and_soft():
    w, h = 320, 180
    dream = np.full((h, w, 4), 40, np.uint8)
    frame = np.full((h, w, 3), 200, np.uint8)
    mask = picture(w, h, fore=255, back=0, mode="L")
    alpha = people.widen(mask, w, h)
    out = people.lay(dream, frame, alpha)
    assert out[90, 160, 0] == 200 and out[90, 160, 3] == 40          # the person as the input shows them (alpha untouched)
    assert out[5, 5, 0] == 40                                         # far from them: the dream
    edge = 160 + int(0.2 * h) + 1                                    # just beyond the outline: still kept (wider) …
    assert out[90, edge, 0] > 110
    row = out[90, edge:, 0].astype(int)
    assert (np.diff(row) <= 0).all() and row[-1] == 40               # … then running out softly, never a hard rim
    assert people.lay(dream, frame[:10], alpha) is dream              # a pair of another size: the dream alone


def test_a_pair_for_syphon_is_dimmed_like_the_dream_and_as_strong_as_the_slider():
    got = people.pair_for(jpeg(picture(fore=200)), jpeg(picture(fore=255, back=0, mode="L")), 0.5, (160, 90), master=0.5)
    f, a = got
    assert f.shape == (90, 160, 3) and abs(int(f[45, 80, 0]) - 100) < 6
    assert a.shape == (90, 160) and 120 <= a[45, 80] <= 128 and a[2, 2] == 0
    assert people.pair_for(b"x", b"y", 1, (10, 10)) is None


# ---------- the route ----------
@pytest.fixture
def feed(server, monkeypatch):
    d = server.depthfeed
    monkeypatch.setattr(people, "available", lambda: True)
    monkeypatch.setattr(d, "live", dict(d.live))
    return d


def local(server, role="local"):
    from test_rights import client
    return client(server, role)


def test_the_stage_gets_where_the_persons_are_and_nothing_is_kept(server, feed, monkeypatch):
    asked = []

    async def ask(fn, *args, ready="ready", warm=None):
        asked.append((fn, ready, warm))
        if args[0] == b"nobody":
            return b""
        return fn(*args)
    monkeypatch.setattr(people, "outline", lambda rgb, quality=None: (rgb[..., 0] > 128).astype(np.uint8) * 255)
    monkeypatch.setattr(feed, "_ask", ask)
    c = local(server)
    r = c.post("/depth/people", content=jpeg(picture()))
    assert r.status_code == 200 and r.headers["content-type"] == "image/jpeg" and r.headers["cache-control"] == "no-store"
    assert asked[0] == (people.live_mask, "seeing", people.live_ready)    # Vision's own model, never the depth model
    assert c.post("/depth/people", content=b"nobody").status_code == 204
    assert c.post("/depth/people", content=b"no picture").status_code == 415
    feed.live["outlining"] = True
    assert c.post("/depth/people", content=b"x").status_code == 429
    feed.live["outlining"] = False
    monkeypatch.setattr(feed, "MAX_PICTURE", 10)
    assert c.post("/depth/people", content=jpeg(picture())).status_code == 413
    monkeypatch.setattr(people, "available", lambda: False)
    assert c.post("/depth/people", content=b"x").status_code == 503 and feed.state_now()["people"] == "none"


def test_a_failure_rests_and_is_told(server, feed, monkeypatch):
    async def ask(*a, **k):
        raise OSError("the process died")
    monkeypatch.setattr(feed, "_ask", ask)
    c = local(server)
    assert [c.post("/depth/people", content=b"x").status_code for _ in range(2)] == [503, 503]
    assert feed.state_now()["people"] == "failed" and not feed.live["outlining"]


# ---------- the Syphon source ----------
def test_syphon_keeps_the_persons_the_stage_sends(server, monkeypatch):
    out = server.output
    monkeypatch.setitem(out.syph, "cur", np.full((90, 160, 4), 40, np.uint8))
    monkeypatch.setitem(out.syph, "keep", None)
    out.keep_tell(json.dumps({"keep": 0.8}))
    msg = json.dumps({"people": {"f": base64.b64encode(jpeg(picture(fore=200))).decode(),
                                 "m": base64.b64encode(jpeg(picture(fore=255, back=0, mode="L"))).decode(), "n": 3}})
    out.keep_pair(msg, 1.0)
    f, a = out.syph["keep"]
    assert f.shape == (90, 160, 3) and 200 <= a[45, 80] <= 206
    kept = people.lay(out.syph["cur"], f, a)
    assert kept[45, 80, 0] > 150 and kept[2, 2, 0] == 40
    out.keep_pair("{broken", 1.0)
    assert out.syph["keep"][0] is f                                   # a broken message changes nothing
    out.keep_tell(json.dumps({"keep": 0}))
    assert out.syph["keep"] is None and out.syph["keep_k"] == 0
    out.keep_pair(msg, 1.0)
    assert out.syph["keep"] is None                                   # switched off: nothing is made ready
