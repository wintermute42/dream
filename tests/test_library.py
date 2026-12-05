"""#316: the clip library (library.py) – the clips the subconscious made (#326): listed, played into the dream (input
"Video"), shown in the Finder, deleted. Clips are never made from a page: there is no queue and no route that makes one.
Guests reach none of it (tests/test_rights.py has the routes). No model, no GPU."""
import io
import json
import os
import shutil
import subprocess

import pytest
from PIL import Image

from test_rights import client, key_of

FFMPEG = shutil.which("ffmpeg") is not None


@pytest.fixture
def lib(server, monkeypatch):
    """What Dream tells the pages, recorded; without ffmpeg the video is a stand-in file."""
    told = []

    async def broadcast(msg, exclude=None, only=None):
        told.append(json.loads(json.dumps(msg)))
    monkeypatch.setattr(server.hub, "broadcast", broadcast)
    if not FFMPEG:
        def encode(frames, fps, out, loop="pingpong", smooth=1):
            with open(out, "wb") as f:
                f.write(b"fake mp4 " + str(len(frames)).encode())
        monkeypatch.setattr(server.media, "encode_clip", encode)
    return type("Lib", (), {"told": told, "lib": server.library, "server": server})


def post(server, path, body=None, role="local"):
    return client(server, role).post(path, json=body or {}, params=key_of(server, role))


def get(server, path, role="local"):
    return client(server, role).get(path, params=key_of(server, role))


def _jpeg(colour) -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", (64, 48), colour).save(buf, "JPEG")
    return buf.getvalue()


def made(lib, prompt="a mushroom cathedral", frames=24):
    """A dream scene as the subconscious hands it over (#326: plays once, forward, its start picture as the tile)."""
    cid = lib.lib.new_id(prompt, "")
    lib.lib.add(cid, [_jpeg((i * 9 % 256, 40, 90)) for i in range(frames)],
                {"prompt": prompt, "method": "scene", "loop": "plain", "secs": frames / 24}, 24, thumb=_jpeg((200, 0, 0)))
    return next(c for c in lib.lib.clips() if c["id"] == cid)


def test_the_library_lists_plays_and_deletes(lib, server):
    c = made(lib)
    r = get(server, "/library", "control").json()
    assert [x["id"] for x in r["clips"]] == [c["id"]]
    tile = r["clips"][0]
    assert tile["url"] == f"/library/file/{c['id']}.mp4" and tile["thumb"] == f"/library/file/{c['id']}.jpg"
    assert tile["method"] == "scene"
    assert r["folder"].endswith("Library")
    assert get(server, tile["thumb"], "control").headers["content-type"] == "image/jpeg"
    assert get(server, tile["url"], "control").headers["content-type"] == "video/mp4"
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


@pytest.mark.parametrize("path", ["/library/jobs", "/library/hold", "/library/20261204-010203-sea-ab12/replace",
                                  "/library/20261204-010203-sea-ab12/sharpen"])
def test_no_page_makes_a_clip(lib, server, path):
    """The concept of 2026-12-04: clips are made in the background by the subconscious only (dream-subconscious)."""
    assert post(server, path, {"method": "camera", "prompt": "a fish city"}).status_code in (404, 405)
    assert not hasattr(server, "clipqueue")


@pytest.mark.skipif(not FFMPEG, reason="needs ffmpeg")
def test_a_scene_is_a_real_video_that_plays_once(lib, server):
    c = made(lib, frames=48)
    path = os.path.join(lib.lib.folder(), c["id"] + ".mp4")
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries",
                            "stream=nb_read_frames,codec_name,pix_fmt", "-of", "json", path],
                           capture_output=True, text=True, check=True)
    s = json.loads(probe.stdout)["streams"][0]
    assert int(s["nb_read_frames"]) == 48                    # forward only, no way back
    assert s["codec_name"] == "h264" and s["pix_fmt"] == "yuv420p"   # what every browser plays


def test_the_stage_plays_a_library_clip_as_video():
    """The stage's side of a tap: the message "media" with kind "vid" loads the URL into the video input."""
    page = open(os.path.join(os.path.dirname(__file__), "..", "static", "index.html"), encoding="utf-8").read()
    assert "if (c === 'media' && arg)" in page and "v.src = arg.url; v.play();" in page
