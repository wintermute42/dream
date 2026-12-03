"""#317: the dream journey – a clip in which the picture wanders from motif to motif and back, computed in the clip queue
while the live dream rests. No model, no GPU: render.make_journey runs with a stand-in for one picture's painting, the
plan (stations, colour drift, the way back to the start) is checked as numbers, and – with ffmpeg – the clip is a real
5 s loop of 120 frames whose end flows into its start."""
import json
import os
import shutil
import subprocess

import numpy as np
import pytest
from PIL import Image

from test_library import lib, post, step  # noqa: F401  (the queue's sandbox)

FFMPEG = shutil.which("ffmpeg") is not None


def test_the_way_through_the_stations_and_back(server):
    plan = server.render.journey_plan(40, 3)
    assert plan[0] == (0, 1, 0.0)
    assert [p[0] for p in plan] == [0] * 14 + [1] * 13 + [2] * 13      # every station its share of the way
    assert plan[-1][:2] == (2, 0) and plan[-1][2] > 0.95               # the last part goes back to the first
    assert all(0 <= p[2] <= 1 for p in plan)
    assert [p[2] for p in plan[:14]] == sorted(p[2] for p in plan[:14])   # smooth, onwards only


def test_the_colours_drift_and_come_back(server):
    hues = [server.render.journey_hue(i, 40, 10) for i in range(41)]
    assert hues[0] == 0 and hues[40] == 0 and max(hues) == 10 and min(hues) == -10
    assert max(abs(a - b) for a, b in zip(hues, hues[1:])) <= 2       # slowly


def test_the_end_is_drawn_back_to_the_start(server):
    close = [server.render.journey_closing(i, 40, 0.2) for i in range(40)]
    assert close[:33] == [0.0] * 33 and 0 < close[34] < close[39] <= 0.85


def test_make_journey_blends_prompt_and_noise_from_station_to_station(server, monkeypatch):
    r = server.render
    painted = []
    first = Image.new("RGB", (64, 64), (200, 30, 30))
    monkeypatch.setattr(r, "pipeline", lambda key: None)
    monkeypatch.setattr(r, "make_picture", lambda key, prompt, w, h, seed, refine=True, steps=4, look=None: first)

    def render(key, img, prompt, strength, steps, seed, pose=None, pose_scale=0.8, seed2=None, st=0.0, prompt2=None,
               pt=0.0, edges=0.0, look=None):
        painted.append({"prompt": prompt, "prompt2": prompt2, "pt": pt, "seed": seed, "seed2": seed2, "st": st,
                        "steps": steps, "strength": strength, "input": np.asarray(img, dtype=float)})
        return Image.new("RGB", img.size, (30, 30, 200))               # the dream paints something else entirely
    monkeypatch.setattr(r, "_render", render)
    got = []
    r.make_journey("sd-turbo", ["sea", "city", "forest"], 64, 64, 100, lambda i, img: got.append(i))
    assert got == list(range(40))
    assert painted[0]["prompt"] == "sea" and painted[0]["prompt2"] == "city"
    assert {p["prompt"] for p in painted} == {"sea", "city", "forest"}
    assert painted[-1]["prompt2"] == "sea" and painted[-1]["seed2"] == 100      # back to the first motif and its noise
    assert all(p["steps"] * p["strength"] > 1 for p in painted)             # more steps than live (live: about 1)
    red = np.asarray(first, dtype=float)
    far = [abs(p["input"] - red).mean() for p in painted]
    assert far[-1] < 0.3 * far[20]                                          # the end flows back to the start


def test_a_journey_job_is_finer_than_live(lib, server, monkeypatch):  # noqa: F811
    monkeypatch.setitem(server.hub.state, "size", 512)
    monkeypatch.setitem(server.hub.state, "aspect", "wide")
    r = post(server, "/library/jobs", {"method": "journey", "prompt": "a diver breathing light",
                                       "stations": ["jellyfish", "", "a city of jellyfish"], "styles": ["", "glitch art"]})
    assert r.json() == {"added": 2}
    j = lib.cq.q["jobs"][0]
    assert j["stations"] == ["a diver breathing light", "jellyfish", "a city of jellyfish"]
    assert (j["w"], j["h"]) == (1344, 768)
    assert lib.cq.journey_size({"size": 1024, "aspect": "square"}) == (1024, 1024)
    assert lib.cq.need_gb(j) > lib.cq.need_gb({**j, "method": "camera"})


@pytest.mark.skipif(not FFMPEG, reason="needs ffmpeg")
def test_a_real_journey_is_a_seamless_5_s_loop(lib, server, monkeypatch):  # noqa: F811
    """Through the whole queue: 40 key pictures, interpolated to 120 frames at 24 fps; the last frame is close to the first."""
    def journey(key, stations, w, h, seed, emit, look=None, keys=None):
        for i in range(40):                         # a ball once round the picture: where it ends, it began
            a = 2 * np.pi * i / 40
            im = Image.new("RGB", (w, h), (20, 20, 60))
            x, y = int(w / 2 + w / 3 * np.cos(a)), int(h / 2 + h / 3 * np.sin(a))
            im.paste((250, 200, 40), (x - 20, y - 20, x + 20, y + 20))
            emit(i, im)
    monkeypatch.setattr(server.render, "make_journey", journey)
    monkeypatch.setattr(lib.cq, "journey_size", lambda state: (256, 256))   # small: the interpolation is the slow part
    post(server, "/library/jobs", {"method": "journey", "prompt": "sea", "stations": ["city"]})
    step(lib.cq)
    assert lib.cq.q["jobs"] == []
    c = lib.lib.clips()[0]
    assert c["method"] == "journey" and c["stations"] == ["sea", "city"] and c["secs"] == 5
    path = os.path.join(lib.lib.folder(), c["id"] + ".mp4")
    probe = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries",
                                       "stream=nb_read_frames,r_frame_rate,height", "-of", "json", path],
                                      capture_output=True, text=True, check=True).stdout)["streams"][0]
    assert (int(probe["nb_read_frames"]), probe["r_frame_rate"], probe["height"]) == (120, "24/1", 256)
    with open(os.path.join(lib.lib.folder(), c["id"] + ".json")) as f:
        assert json.load(f)["fps"] == 24
    out = os.path.join(os.path.dirname(path), "f%d.png")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", path, "-vf", r"select=eq(n\,0)+eq(n\,60)+eq(n\,119)",
                    "-vsync", "0", out], check=True)
    f0, mid, last = (np.asarray(Image.open(out % k), dtype=float) for k in (1, 2, 3))
    for k in (1, 2, 3):
        os.remove(out % k)
    assert abs(last - f0).mean() < 0.5 * abs(mid - f0).mean()             # the end is next to the start


def test_roll_anew_keeps_the_journeys_way(lib, server, monkeypatch):  # noqa: F811
    monkeypatch.setattr(server.render, "make_journey",
                        lambda key, stations, w, h, seed, emit, look=None, keys=None:
                        [emit(i, Image.new("RGB", (w, h), (i, 0, 0))) for i in range(4)])
    post(server, "/library/jobs", {"method": "journey", "prompt": "sea", "stations": ["city", "forest"]})
    step(lib.cq)
    old = lib.lib.clips()[0]
    post(server, f"/library/{old['id']}/replace")
    job = lib.cq.q["jobs"][0]
    assert job["method"] == "journey" and job["stations"] == ["sea", "city", "forest"] and job["replaces"] == old["id"]
