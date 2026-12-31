"""The music video (musicvideo.py, musicvideo_cloud.py): the song read with a look ahead (tempo, bars, breaks, drops),
the storyboard's gate, the rule that plans without Claude and Claude as the director, the timeline and the jobs, the
reel (the owner's pictures as they are, a dream growing out of them with the faces kept at first, clips slowed down,
the ways in, the accents), the key pictures of a dream, the batch on the pod and the run with a fake pod: nothing but
the jobs travels, the pod always goes. No model, no GPU, no money; an invented song and invented pictures only."""
import json
import os
import shutil
import wave

import numpy as np
import pytest
from PIL import Image, ImageDraw

import musicvideo as mv
import musicvideo_cloud as mc
from test_claude import answer, claude  # noqa: F401
from test_rights import saved_state  # noqa: F401
from test_subconscious_cloud import Clock, FakePod

pytestmark = pytest.mark.usefixtures("server")

BPM = 124.0
PARTS = (("off", 8), ("on", 16), ("off", 8), ("on", 16), ("off", 1), ("on", 7), ("off", 4))   # bars with and without the kick


def song(parts=PARTS, bpm=BPM, lead=0.0, sr=mv.SR) -> np.ndarray:
    """An invented track: a pad all through, a kick on every beat of the "on" bars, a clap on every second beat."""
    beat = 60.0 / bpm
    bars = sum(n for _, n in parts)
    n = int((lead + bars * 4 * beat + 0.5) * sr)
    t = np.arange(n) / sr
    rnd = np.random.default_rng(3)
    x = 0.04 * np.sin(2 * np.pi * 220 * t) + 0.03 * np.sin(2 * np.pi * 331 * t) + 0.004 * rnd.standard_normal(n)
    k = np.arange(int(0.18 * sr)) / sr
    kick = np.sin(2 * np.pi * (48 + 60 * np.exp(-k * 40)) * k) * np.exp(-k * 22)
    clap = rnd.standard_normal(int(0.05 * sr)) * np.exp(-np.arange(int(0.05 * sr)) / sr * 70) * 0.25
    b = 0
    for kind, count in parts:
        for i in range(count * 4):
            at = int((lead + (b + i) * beat) * sr)
            if kind == "on":
                x[at:at + len(kick)] += 0.8 * kick[:n - at]
                if i % 2:
                    x[at:at + len(clap)] += clap[:n - at]
        b += count * 4
    return x.astype(np.float32)


@pytest.fixture(scope="module")
def an():
    return mv.analyse(song(), marks=mv.parse_marks("0:20, 0:31-0:35"))


def pictures() -> list:
    return [{"file": "harbour.jpg", "w": 1600, "h": 900, "faces": [], "what": "a harbour at dusk"},
            {"file": "two-friends.jpg", "w": 1600, "h": 900, "faces": [[0.3, 0.3, 0.4, 0.5], [0.6, 0.3, 0.7, 0.5]],
             "what": "two people laughing at a table"},
            {"file": "tower.jpg", "w": 900, "h": 1600, "faces": [], "what": "a tower of lanterns"}]


def folder(tmp_path, pics=None) -> dict:
    """A video's folder with invented pictures: flat colours, a light disc where a face is said to be."""
    P = mv.project(str(tmp_path))
    for d in ("music", "pictures", "work", "out"):
        os.makedirs(P[d], exist_ok=True)
    for k, p in enumerate(pics or pictures()):
        img = Image.new("RGB", (p["w"] // 4, p["h"] // 4), (40 + 60 * k, 90, 160 - 50 * k))
        draw = ImageDraw.Draw(img)
        for x0, y0, x1, y1 in p["faces"]:
            draw.ellipse([x0 * img.width, y0 * img.height, x1 * img.width, y1 * img.height], fill=(250, 220, 190))
        img.save(os.path.join(P["pictures"], p["file"]), quality=95)
    return P


def shot(sid, bar, kind, **kw):
    words = "a lighthouse of paper on a cliff of glass, seen from the sea at night"
    more = {"photo": {"photo": "harbour.jpg"}, "clip": {"prompt": words, "action": "the light turns slowly"}}.get(kind, {"prompt": words})
    return {"id": sid, "bar": bar, "kind": kind, **more, **kw}


def story(*shots, **kw):
    return {"title": "Paper light", "idea": "a light is carried home", "look": "ink and gold leaf", "chapters": [],
            "shots": list(shots), "accents": [], **kw}


# ---------- the song ----------
def test_the_song_is_read_with_a_look_ahead(an):
    assert abs(an["bpm"] - BPM) < 0.5 and an["bars"] == 60 and abs(an["origin"]) < 0.06
    kinds = [(s["kind"], s["bar"], s["bars"]) for s in an["sections"]]
    assert kinds == [("intro", 0, 8), ("groove", 8, 8), ("groove", 16, 8), ("break", 24, 8), ("groove", 32, 8),
                     ("groove", 40, 8), ("gap", 48, 1), ("groove", 49, 7), ("outro", 56, 4)]
    assert an["drops"] == [{"bar": 8, "after": 8, "big": True}, {"bar": 32, "after": 8, "big": True}]   # a gap is no drop
    assert [b["kick"] for b in an["bar"][22:26]] == [True, True, False, False]
    assert an["marks"] == [{"beat": 41.5}, {"beat": 64.0, "to": 72.5}]
    text = mv.tell_song(an)
    assert "DROP (big) after 8 bars" in text and "gap" in text and "Moments the owner named" in text


def test_a_pickup_before_the_first_bar_and_a_given_tempo():
    a = mv.analyse(song(lead=0.25), bpm=BPM)
    assert abs(a["origin"] - 0.25) < 0.06 and a["drops"][0]["bar"] == 8


def test_one_bar_of_kick_alone_is_no_groove():
    a = mv.analyse(song((("off", 4), ("on", 1), ("off", 4), ("on", 12), ("off", 4))))
    assert [d["bar"] for d in a["drops"]] == [9] and a["sections"][0] == {**a["sections"][0], "kind": "intro", "bars": 9}


def test_moments_are_read_from_plain_times():
    assert mv.parse_marks("2:04, 3:36-3:45; 12.5\nnonsense, 4:00-3:00") == [(12.5, None), (124.0, None), (216.0, 225.0), (240.0, None)]


# ---------- the gate ----------
def test_the_gate_lets_only_shots_the_cut_can_make_through(an):
    raw = story(shot("B2", 7.9, "clip", **{"in": "flash"}), shot("a1", 0, "photo", move="spin", **{"in": "fade", "fade": 99}),
                shot("a2", 2, "dream", depth=7, to="next"), shot("x", 4, "hologram"), shot("y", 4, "photo", photo="nobody.jpg"),
                shot("b3", 12, "still", model="dall-e", prompt="too short"), shot("b4", 14, "clip", action="", **{"in": "flash"}),
                shot("b5", 19.75, "still"), shot("b6", 500, "still"), shot("b7", 20, "photo", photo="tower.jpg", fit="sideways"),
                shot("b8", 22, "dream", **{"in": "fade"}), shot("b9", 30, "still", same="b4"), shot("c1", 32, "still", **{"in": "flash"}))
    raw["accents"] = [{"bar": 9.07, "kind": "pulse", "use": ""}, {"bar": 10, "kind": "glimpse", "use": "a2"},
                      {"bar": 11, "kind": "glimpse", "use": "b2"}, {"bar": 12, "kind": "strobe"}, {"bar": 900, "kind": "pulse"}]
    raw["chapters"] = [{"title": "Home", "bar": 32, "why": "the drop"}, {"title": "", "bar": 3}, {"title": "Out", "bar": 0, "why": ""}]
    out, notes = mv.normalise(raw, an, pictures())
    got = {s["id"]: s for s in out["shots"]}
    assert [s["id"] for s in out["shots"]] == ["a1", "a2", "b2", "b4", "b7", "b8", "b9", "c1"]      # sorted, the rest dropped
    assert got["a1"] == {"id": "a1", "bar": 0.0, "kind": "photo", "photo": "harbour.jpg", "move": "push", "in": "fade", "fade": 8.0}
    assert got["a2"]["depth"] == 1.0 and got["a2"]["to"] == "next" and got["a2"]["in"] == "cut"
    assert got["b2"]["bar"] == 8.0 and got["b2"]["in"] == "flash" and got["b2"]["model"] == "klein"   # on the big drop
    assert got["b4"]["kind"] == "still" and got["b4"]["in"] == "cut" and "action" not in got["b4"]      # no action: a still
    assert got["b7"]["fit"] == "wings" and got["b8"]["in"] == "cut" and "fade" not in got["b8"]
    assert got["b9"]["same"] == "b4" and got["c1"]["in"] == "cut"                                      # one flash only
    assert out["accents"] == [{"bar": 9.125, "kind": "pulse"}, {"bar": 11.0, "kind": "glimpse", "use": "b2"}]
    assert [c["title"] for c in out["chapters"]] == ["Out", "Home"]
    assert "not shown: two-friends.jpg" in notes and any("b5" in n and "short" in n for n in notes)
    assert mv.normalise(out, an, pictures())[0] == out                                               # the gate is stable


def test_the_gate_survives_anything(an):
    for junk in (None, [], "story", {"shots": "none"}, {"shots": [1, None, {"kind": "still"}, {"bar": "x", "kind": "still"}]}):
        out, _ = mv.normalise(junk, an, [])
        assert out["shots"] == [] and out["v"] == mv.V
    out, notes = mv.normalise(story(shot("d", 0, "dream"), shot("e", 2, "dream")), an, [])
    assert [s["kind"] for s in out["shots"]] == ["still", "dream"]                                # a dream needs a picture before


def test_no_more_clips_and_new_pictures_than_the_limits(an, monkeypatch):
    monkeypatch.setitem(mv.LIMITS, "clips", 2)
    monkeypatch.setitem(mv.LIMITS, "stills", 4)
    out, notes = mv.normalise(story(*(shot(f"s{k}", k * 2, "clip" if k < 4 else "still") for k in range(8))), an, [])
    assert [s["kind"] for s in out["shots"]].count("clip") == 2
    assert sum(mv.paints(s) for s in out["shots"]) == 4 and all(s.get("same") == "s0" for s in out["shots"][4:])


# ---------- planning ----------
def test_the_rule_plans_the_whole_song_with_every_picture(an):
    out, notes, who, usd = mv.plan(an, pictures(), "a harbour of paper boats, lanterns on the water, a heron", rule=True)
    assert who == "rule" and usd == 0.0 and out["shots"][0]["bar"] == 0
    assert {s.get("photo") for s in out["shots"]} >= {"harbour.jpg", "two-friends.jpg", "tower.jpg"} and not notes
    for a, b in zip(out["shots"], out["shots"][1:]):
        assert (b["bar"] - a["bar"]) * 4 >= mv.MIN_BEATS[a["kind"]]
        if a["kind"] == "photo":
            assert b["kind"] == "dream"                                # a picture of the owner's is dreamed on
    calm = [s for s in out["shots"] if s["bar"] < 8]
    lively = [s for s in out["shots"] if 8 <= s["bar"] < 24]
    assert len(lively) > len(calm)                                     # the groove is cut faster than the intro
    assert "heron" in " ".join(s.get("prompt", "") for s in out["shots"])


def test_claude_directs_and_the_gate_checks(an, claude):  # noqa: F811
    raw = story(shot("a1", 0, "photo"), shot("a2", 2, "dream"), shot("b1", 8, "clip", **{"in": "flash"}), shot("b2", 12, "still"),
                shot("zz", 13, "teleport"))
    claude.fake.reply = answer(json.dumps(raw), usage={"input_tokens": 3000, "output_tokens": 900})
    out, notes, who, usd = mv.plan(an, pictures(), "a harbour of paper boats")
    assert who == "claude" and usd > 0 and [s["id"] for s in out["shots"]] == ["a1", "a2", "b1", "b2"]
    asked = claude.fake.calls[0]
    assert asked["model"] == claude.mod.TIERS["plan"][0] and asked["output_config"]["format"]["schema"] == mv.schema()
    text = asked["messages"][0]["content"][0]["text"]
    assert "a harbour of paper boats" in text and "two-friends.jpg (wide, faces: 2)" in text and "tower.jpg (upright)" in text
    assert "DROP (big)" in text and all(k in asked["system"][0]["text"] for k in mv.KINDS)


def test_without_claude_or_with_nothing_usable_the_rule_plans(an, claude, monkeypatch):  # noqa: F811
    claude.fake.reply = answer(json.dumps({"shots": [{"kind": "still", "bar": 0, "prompt": "x"}]}))
    assert mv.plan(an, pictures(), "lanterns")[2] == "rule"
    monkeypatch.setitem(claude.mod.hub.state, "claude", False)
    out, _, who, usd = mv.plan(an, pictures(), "lanterns")
    assert who == "rule" and usd == 0.0 and len(out["shots"]) > 10


# ---------- the timeline, the jobs ----------
def test_shots_fall_on_the_bars_frames_and_clip_starts_are_painted_first(an):
    st, _ = mv.normalise(story(shot("a1", 0, "photo"), shot("a2", 2, "dream"), shot("b1", 8, "still"), shot("b2", 10, "clip"),
                               shot("b3", 12, "still", same="b1"), shot("b4", 14, "clip", same="b1")), an, pictures())
    sp = mv.spans(st, an)
    bar = 4 * 60 / an["bpm"]
    assert sp[0]["f0"] == 0 and sp[2]["f0"] == round((an["origin"] + 8 * bar) * mv.FPS)
    assert sum(s["n"] for s in sp) == round(an["duration"] * mv.FPS)
    todo = mv.jobs(st, an)
    assert [(j["id"], j["variants"]) for j in todo["stills"]] == [("b2", 3), ("b1", 2)]
    assert todo["stills"][0]["prompt"].endswith(", ink and gold leaf") and todo["stills"][0]["seed"] != todo["stills"][1]["seed"]
    assert [(c["id"], c["start"]) for c in todo["clips"]] == [("b2", "b2"), ("b4", "b1")]
    assert mv.jobs(st, an) == todo                                    # the same storyboard, the same seeds


# ---------- the reel ----------
def near(a, b, tol=6) -> bool:
    return all(abs(x - y) <= tol for x, y in zip(a, b))


def reel_of(tmp_path, an, *shots, size=(320, 180), **kw):
    P = folder(tmp_path)
    st, notes = mv.normalise(story(*shots, **kw), an, pictures())
    return mv.Reel(P, st, an, pictures(), size=size), P


def test_a_picture_of_the_owners_starts_as_it_is_and_the_camera_moves_slowly(tmp_path, an):
    reel, P = reel_of(tmp_path, an, shot("a1", 0, "photo", photo="two-friends.jpg", move="push"), shot("a2", 4, "still"))
    src = mv.open_picture(os.path.join(P["pictures"], "two-friends.jpg")).resize((320, 180), Image.LANCZOS)
    first = reel.frame(0)
    assert first.size == (320, 180)
    for xy in ((20, 20), (112, 72), (208, 72), (300, 160)):           # the whole picture, the faces where they are
        assert near(first.getpixel(xy), src.getpixel(xy))
    assert reel.camera(0, 0) == (1.0, 0.5, 0.5) and 1.02 < reel.camera(0, 48)[0] < 1.03
    assert mv.camera_at("pull", 0.0, 10.0)[0] > mv.camera_at("pull", 9.0, 10.0)[0] >= 1.0
    assert mv.camera_at("left", 0.0, 8.0)[1] > 0.5 > mv.camera_at("left", 8.0, 8.0)[1]


def test_an_upright_picture_stands_whole_between_its_wings_or_the_camera_travels_along_it(tmp_path, an):
    reel, P = reel_of(tmp_path, an, shot("a1", 0, "photo", photo="tower.jpg", fit="wings", move="hold"),
                      shot("a2", 4, "photo", photo="tower.jpg", fit="tilt", move="up"), shot("a3", 8, "still"))
    f = reel.frame(0)
    assert near(f.getpixel((160, 90)), (160, 90, 60)) and not near(f.getpixel((10, 90)), (160, 90, 60), 30)   # the sides are darker
    top, bottom = reel.camera(1, reel.shots[1]["n"] - 1)[2], reel.camera(1, 0)[2]
    assert bottom > 0.7 and top < 0.3                                 # from the foot of the picture up to its top
    img = Image.new("RGB", (90, 160), (200, 0, 0))
    canvas, box = mv.wide_base(img, (640, 360), painted=Image.new("RGB", (64, 36), (0, 0, 200)))
    assert canvas.getpixel((320, 180)) == (200, 0, 0) and canvas.getpixel((20, 180)) == (0, 0, 200) and 0.3 < box[0] < 0.4


def paint_keys(reel, k, colour=(0, 200, 0)):
    """A dream's key pictures as the dream command leaves them: flat colour here."""
    s = reel.shots[k]
    os.makedirs(mv.work(reel.P, "dreams", s["id"]), exist_ok=True)
    for j in range(1, mv.key_count(s["n"], reel.key_step) + 1):
        Image.new("RGB", (160, 90), colour).save(mv.work(reel.P, "dreams", s["id"], f"k{j:03d}.jpg"), quality=95)
    with open(mv.work(reel.P, "dreams", s["id"], "sig"), "w") as f:
        f.write(mv.dream_sig(reel, k))
    reel._keys.clear()


def test_a_dream_grows_out_of_the_picture_and_the_faces_stay_at_first(tmp_path, an):
    reel, P = reel_of(tmp_path, an, shot("a1", 0, "photo", photo="two-friends.jpg", move="hold"), shot("a2", 2, "dream"),
                      shot("a3", 8, "still"))
    d = reel.shots[1]
    paint_keys(reel, 1)
    face, wall = (112, 72), (20, 150)
    photo = reel.frame(0)
    start = reel.frame(d["f0"])
    assert near(start.getpixel(face), photo.getpixel(face)) and near(start.getpixel(wall), photo.getpixel(wall))   # no jump
    mid = reel.frame(d["f0"] + d["n"] // 3)
    assert near(mid.getpixel(wall), (0, 200, 0), 12) and near(mid.getpixel(face), photo.getpixel(face), 12)        # dreamed, the face kept
    late = reel.frame(d["f0"] + d["n"] - 2)
    assert near(late.getpixel(face), (0, 200, 0), 12)                 # then the dream may have it
    m0, f0 = reel.dream_amounts(1, 0)
    m1, f1 = reel.dream_amounts(1, d["n"] - 1)
    assert m0 == 0 and f0 == 1 and m1 == 1 and f1 < 0.05
    other = mv.Reel(P, mv.normalise(story(shot("a1", 0, "photo", photo="two-friends.jpg", move="hold"),
                                          shot("a2", 2, "dream", prompt="a forest of glass bells ringing in the wind at dawn"),
                                          shot("a3", 8, "still")), an, pictures())[0], an, pictures(), size=(320, 180))
    assert other.keys(1) == [] and reel.keys(1)                       # keys of another storyboard's dream are never shown
    blurred = other.frame(d["f0"] + d["n"] // 3)                      # not painted yet: the preview shows a dream there all the same
    assert blurred.size == (320, 180) and not near(blurred.getpixel(wall), (0, 200, 0), 40)


def test_a_chain_of_dreams_goes_on_from_the_same_picture(tmp_path, an):
    reel, P = reel_of(tmp_path, an, shot("a1", 0, "photo"), shot("a2", 2, "dream", depth=0.2), shot("a3", 4, "dream", depth=1),
                      shot("a4", 8, "still"))
    a2, a3 = reel.shots[1], reel.shots[2]
    assert (a2["origin"], a2["lead"], a3["origin"], a3["lead"]) == (0, 0, 0, a2["n"]) and reel.shots[0]["tail"] == a2["n"] + a3["n"]
    paint_keys(reel, 1, (200, 0, 0))
    paint_keys(reel, 2, (0, 0, 200))
    assert near(reel.frame(a3["f0"]).getpixel((10, 10)), (200, 0, 0), 12)        # the second begins on the first's last key
    assert near(reel.frame(a3["f0"] + a3["n"] - 1).getpixel((10, 10)), (0, 0, 200), 16)


def test_a_clip_fills_its_shot_slowed_down_or_forth_and_back(tmp_path, an):
    assert mv.clip_pos(0, 100, 61) == 0 and mv.clip_pos(99, 100, 61) == 60 and mv.clip_pos(50, 100, 61) == pytest.approx(30.3, abs=0.1)
    long = [mv.clip_pos(i, 400, 61) for i in range(400)]             # 400 frames from 61: slower than SLOW – forth, back, forth
    assert long[133] > 59 and long[266] < 1 and long[-1] == 60 and max(abs(b - a) for a, b in zip(long, long[1:])) < 0.5
    reel, P = reel_of(tmp_path, an, shot("a1", 0, "clip"), shot("a2", 4, "dream"), shot("a3", 8, "still"))
    assert reel.clip(0) == [] and reel.frame(10).size == (320, 180)   # not made yet: its start picture (here a card)
    os.makedirs(mv.work(P, "clips", "a1"))
    for i in range(5):
        Image.new("RGB", (96, 54), (50 * i, 0, 0)).save(mv.work(P, "clips", "a1", f"f{i:04d}.jpg"), quality=95)
    reel = mv.Reel(P, mv.normalise(story(shot("a1", 0, "clip"), shot("a2", 4, "dream"), shot("a3", 8, "still")), an, pictures())[0],
                   an, pictures(), size=(320, 180))
    assert reel.clip(0) == []                                         # a clip half fetched is not shown
    open(mv.work(P, "clips", "a1", "done"), "w").close()
    reel._clips.clear()
    n = reel.shots[0]["n"]
    assert near(reel.frame(0).getpixel((5, 5)), (0, 0, 0)) and near(reel.frame(n - 1).getpixel((5, 5)), (200, 0, 0), 10)
    assert near(reel.frame(n // 2).getpixel((5, 5)), (100, 0, 0), 12)                 # between two frames: blended
    assert near(reel.frame(n + 2).getpixel((160, 90)), (200, 0, 0), 12)               # the dream after it starts on its last frame


def test_the_ways_in_and_the_accents(tmp_path, an):
    P = folder(tmp_path)
    for sid, colour in (("a1", (200, 0, 0)), ("a2", (0, 0, 200)), ("a3", (0, 200, 0)), ("a4", (90, 90, 90))):
        os.makedirs(mv.work(P, "stills"), exist_ok=True)
        Image.new("RGB", (320, 180), colour).save(mv.work(P, "stills", sid + ".jpg"), quality=95)
    st, _ = mv.normalise(story(shot("a1", 0, "still", move="hold", **{"in": "black", "fade": 2}),
                               shot("a2", 2, "still", move="hold", **{"in": "fade", "fade": 2}),
                               shot("a3", 4, "still", move="hold", **{"in": "black", "fade": 1}),
                               shot("a4", 8, "still", move="hold", hits=True, **{"in": "flash"}),
                               accents=[{"bar": 5, "kind": "pulse"}, {"bar": 6, "kind": "glimpse", "use": "a1"}]), an, pictures())
    reel = mv.Reel(P, st, an, pictures(), size=(320, 180))
    s = reel.shots
    px = (160, 90)
    assert reel.frame(0).getpixel(px)[0] < 10 and reel.frame(s[0]["n"] // 2).getpixel(px)[0] > 190      # out of the dark
    half = reel.frame(s[1]["f0"] + round(an["beat"] * mv.FPS))                                        # half-way through the fade
    assert 60 < half.getpixel(px)[0] < 140 and 60 < half.getpixel(px)[2] < 140
    assert reel.frame(s[2]["f0"] - 1).getpixel(px)[2] < 60 and reel.frame(s[2]["f0"]).getpixel(px)[1] < 10   # through black
    assert reel.frame(s[3]["f0"]).getpixel(px)[0] > 200 and near(reel.frame(s[3]["f0"] + 30).getpixel(px), (90, 90, 90), 12)   # the flash
    at = mv.frame_of(an, 5)
    assert reel.frame(at).getpixel(px)[1] > reel.frame(at - 1).getpixel(px)[1] and reel.frame(at + 12).getpixel(px)[1] == reel.frame(at - 1).getpixel(px)[1]
    at = mv.frame_of(an, 6)
    assert reel.frame(at).getpixel(px)[0] > 60 and reel.frame(at - 6).getpixel(px)[0] < 10             # the other picture shines through
    assert any(m[2]["kind"] == "pulse" and m[0] >= s[3]["f0"] and m[1] < 1 for m in reel.marks)       # the drums' hits, weaker
    assert reel.frame(reel.total - 1).getpixel(px)[0] < 5 and reel.frame(reel.total - 40).getpixel(px)[0] < 80   # … and into the dark
    assert near(reel.frame(reel.total - 1 - round(mv.END_BEATS * an["beat"] * mv.FPS)).getpixel(px), (90, 90, 90), 12)
    labelled = mv.Reel(P, st, an, pictures(), size=(320, 180), labels=True).frame(100)
    assert labelled.getpixel((14, 14)) != reel.frame(100).getpixel((14, 14))


# ---------- a dream's key pictures ----------
class Paint:
    def __init__(self):
        self.calls = []

    def __call__(self, img, prompt, prompt2, u, seed, seed2, strength):
        self.calls.append({"size": img.size, "prompt": prompt, "prompt2": prompt2, "u": u, "seed": seed, "strength": strength,
                           "px": img.getpixel((5, 5))})
        return Image.new("RGB", img.size, (0, 100 + len(self.calls), 0))


def test_a_dreams_keys_are_painted_from_its_picture_deeper_and_deeper(tmp_path, an):
    reel, P = reel_of(tmp_path, an, shot("a1", 0, "photo"), shot("a2", 2, "dream", depth=1.0), shot("a3", 8, "still"), size=mv.KEY_SIZE)
    paint = Paint()
    n = mv.dream_keys(reel, 1, paint)
    assert n == len(paint.calls) == mv.key_count(reel.shots[1]["n"], reel.key_step) == 24      # one per beat
    strengths = [c["strength"] for c in paint.calls]
    assert strengths == sorted(strengths) and strengths[0] < 0.25 and strengths[-1] == pytest.approx(0.8)
    assert all(c["size"] == mv.KEY_SIZE and near(c["px"], (40, 90, 160), 10) for c in paint.calls)   # always from the picture itself
    assert paint.calls[0]["prompt"] == "a harbour at dusk" and paint.calls[0]["prompt2"].endswith(", ink and gold leaf")
    assert len({c["seed"] for c in paint.calls}) == 1 and paint.calls[-1]["u"] == 1
    assert mv.dream_keys(reel, 1, paint) == 0                                                 # kept: nothing is painted twice
    reel.shots[1]["prompt"] = "a forest of glass bells ringing in the wind at dawn"
    assert mv.dream_keys(reel, 1, paint) == 24                                                # another dream now: painted anew


def test_a_dream_that_arrives_ends_on_the_next_shots_picture(tmp_path, an):
    reel, P = reel_of(tmp_path, an, shot("a1", 0, "photo"), shot("a2", 2, "dream", depth=0.6, to="next"), shot("a3", 4, "still"),
                      size=mv.KEY_SIZE)
    os.makedirs(mv.work(P, "stills"))
    Image.new("RGB", (640, 360), (250, 250, 0)).save(mv.work(P, "stills", "a3.jpg"), quality=95)
    paint = Paint()
    n = mv.dream_keys(reel, 1, paint)
    assert len(paint.calls) == n - 1                                   # the last key is the goal itself, not painted
    last = Image.open(mv.work(P, "dreams", "a2", f"k{n:03d}.jpg"))
    assert near(last.getpixel((500, 300)), (250, 250, 0), 8)
    peak = max(c["strength"] for c in paint.calls)
    assert peak > paint.calls[0]["strength"] and paint.calls[-1]["strength"] < peak and paint.calls[-1]["px"][0] > 150   # near the goal


def test_drafts_and_wings_are_painted_once(tmp_path, an):
    P = folder(tmp_path)
    st, _ = mv.normalise(story(shot("a1", 0, "photo", photo="tower.jpg"), shot("a2", 2, "dream"), shot("a3", 8, "still"),
                               shot("a4", 10, "clip")), an, pictures())
    seen = []
    quick = lambda model, prompt, w, h, seed: seen.append((model, w, h)) or Image.new("RGB", (w, h), (9, 9, 9))  # noqa: E731
    assert mv.paint_drafts(P, mv.jobs(st, an), quick) == 2 and seen[0] == ("sd-turbo", 768, 432)
    assert mv.paint_drafts(P, mv.jobs(st, an), quick) == 0 and os.path.isfile(mv.work(P, "draft", "a4.jpg"))
    todo = mv.jobs(st, an)
    todo["stills"][0]["prompt"] = "a forest of glass bells ringing in the wind at dawn"
    assert mv.paint_drafts(P, todo, quick) == 1                       # a changed prompt: its draft anew
    paint = Paint()
    assert mv.paint_wings(P, st, pictures(), paint) == 1 and mv.paint_wings(P, st, pictures(), paint) == 0
    assert paint.calls[0]["strength"] == mv.WINGS["strength"] and "a tower of lanterns" in paint.calls[0]["prompt"]
    reel = mv.Reel(P, st, an, pictures(), size=(320, 180))
    assert near(reel.frame(0).getpixel((10, 90)), (0, 101, 0), 10) and near(reel.frame(0).getpixel((160, 90)), (160, 90, 60))


def test_the_pictures_are_listed_with_their_faces_and_what_is_told(tmp_path):
    P = folder(tmp_path)
    open(os.path.join(P["pictures"], "notes.txt"), "w").close()
    got = mv.read_pictures(P, [{"file": "tower.jpg", "what": "a tower of lanterns", "crop": [0, 0, 1, 0.5]}],
                           finder=lambda part: [[0.5, 0.5, 0.1, 0.1]] if part.width > part.height else [])
    by = {p["file"]: p for p in got}
    assert sorted(by) == ["harbour.jpg", "tower.jpg", "two-friends.jpg"]
    assert (by["tower.jpg"]["w"], by["tower.jpg"]["h"]) == (225, 200) and by["tower.jpg"]["what"] == "a tower of lanterns"
    assert by["harbour.jpg"]["faces"][0] == [0.4, 0.4, 0.6, 0.6] and len(by["harbour.jpg"]["faces"]) == 5   # whole and in parts
    found = iter([[[0.5, 0.5, 0.2, 0.2]], [[0.8, 0.8, 0.1, 0.1]], [], [], [[0.9, 0.9, 0.05, 0.05]]])
    assert mv.find_faces(Image.new("RGB", (64, 36)), finder=lambda part: next(found)) \
        == [[0.3, 0.3, 0.7, 0.7], [0.91, 0.91, 0.97, 0.97]]            # the same face found again in a part counts once


# ---------- the batch on the pod ----------
def fake_render(monkeypatch, server, fail=None, clock=None, clip_s=0):
    made = {"klein": [], "sdxl": [], "motion": []}

    def painter(name, colour):
        def paint(todo, emit=None, size=None, look=None):
            if fail == name:
                raise RuntimeError("no such pipeline")
            for i, (prompt, seed) in enumerate(todo):
                made[name].append((prompt, seed, size))
                emit(i, Image.new("RGB", (64, 36), colour))
            return []
        return paint

    def motion(start, prompt, seed, frames=None, checkpoint=None, **kw):
        made["motion"].append((start.getpixel((1, 1)), prompt, frames))
        if clock:
            clock.sleep(clip_s * (2.1 if frames > 61 else 1))
        return [Image.new("RGB", (96, 54), (i, 0, 0)) for i in range(4)]
    import render
    monkeypatch.setattr(render, "make_klein", painter("klein", (0, 0, 200)), raising=False)
    monkeypatch.setattr(render, "make_stills", painter("sdxl", (200, 0, 0)), raising=False)
    monkeypatch.setattr(render, "make_motion", motion)
    return made


def pod_folder(tmp_path, an, *shots):
    st, _ = mv.normalise(story(*shots), an, pictures())
    todo = mv.jobs(st, an)
    mv._save(str(tmp_path / "pod" / "jobs.json"), todo)
    return str(tmp_path / "pod"), todo, st


SHOTS = (("a1", 0, "still", {"model": "klein"}), ("a2", 2, "still", {"model": "sdxl"}), ("a3", 6, "clip", {"model": "sdxl"}),
         ("a4", 8, "clip", {"model": "klein", "same": "a1"}), ("a5", 16, "clip", {"model": "klein"}))


def test_the_pod_paints_every_variant_then_moves_the_picked_ones(tmp_path, an, server, monkeypatch):
    made = fake_render(monkeypatch, server)
    root, todo, _ = pod_folder(tmp_path, an, *(shot(i, b, k, **kw) for i, b, k, kw in SHOTS))
    mv._save(os.path.join(root, "picks.json"), {"a3": 2})
    st = mv.pod_batch(root, sleep=lambda s: None)
    assert st["state"] == "done" and st["stills"] == st["of"] == 3 + 3 + 2 + 2 and st["clips"] == 3 and not st["skipped"]
    assert sorted(os.listdir(os.path.join(root, "stills")))[:3] == ["a1-0.jpg", "a1-1.jpg", "a2-0.jpg"]
    assert all(size == mv.POD["klein"] for _, _, size in made["klein"]) and all(size == mv.POD["sdxl"] for _, _, size in made["sdxl"])
    assert len({seed for _, seed, _ in made["sdxl"]}) == 5                       # every variant its own seed
    assert [m[2] for m in made["motion"]] == [61, 121, 121] and made["motion"][1][0][2] > 150   # a long shot: more frames; a4 from a1
    assert sorted(os.listdir(os.path.join(root, "clips", "a3"))) == ["done", "f0000.jpg", "f0001.jpg", "f0002.jpg", "f0003.jpg"]
    assert json.load(open(os.path.join(root, "progress.json")))["state"] == "done"
    assert mv.pod_batch(root, sleep=lambda s: None)["clips"] == 3 and len(made["motion"]) == 3   # run again: nothing twice


def test_the_pod_goes_on_when_a_model_fails_and_begins_no_clip_it_cannot_finish(tmp_path, an, server, monkeypatch):
    clock = Clock()
    made = fake_render(monkeypatch, server, fail="klein", clock=clock, clip_s=300)
    root, todo, _ = pod_folder(tmp_path, an, *(shot(i, b, k, **kw) for i, b, k, kw in SHOTS))
    waited = []
    st = mv.pod_batch(root, until=clock.t + mv.POD["wait_picks_s"] + 500, clock=clock,
                      sleep=lambda s: (waited.append(s), clock.sleep(s)))
    assert "klein" in st["error"] and st["state"] == "done" and st["stills"] == st["of"] == 10
    assert len(made["sdxl"]) == 10 and all(size == mv.POD["sdxl"] for _, _, size in made["sdxl"])   # SDXL painted klein's too
    assert sum(waited) >= mv.POD["wait_picks_s"]                                 # no picks came: the first variants
    assert st["skipped"] == ["a4", "a5"] and len(made["motion"]) == 1 and st["clips"] == 1   # the long ones would not fit
    made = fake_render(monkeypatch, server, fail="sdxl")
    root, todo, _ = pod_folder(tmp_path / "b", an, *(shot(i, b, k, **kw) for i, b, k, kw in SHOTS))
    mv._save(os.path.join(root, "picks.json"), {})
    st = mv.pod_batch(root, sleep=lambda s: None)
    assert "sdxl" in st["error"] and st["stills"] == 5 and st["skipped"] == ["a3"] and len(made["motion"]) == 2


def test_the_picked_variants_become_the_cuts_pictures(tmp_path, an):
    P = folder(tmp_path)
    os.makedirs(mv.work(P, "stills"))
    for sid in ("a1", "a2"):
        for v in range(2):
            Image.new("RGB", (64, 36), (100 * v, 0, 0)).save(mv.work(P, "stills", f"{sid}-{v}.jpg"), quality=95)
    assert mv.choose(P, {"a2": 1, "a9": 4}) == 2
    assert Image.open(mv.work(P, "stills", "a1.jpg")).getpixel((5, 5))[0] < 10 and Image.open(mv.work(P, "stills", "a2.jpg")).getpixel((5, 5))[0] > 90
    assert mv.sheet(P, ["a1", "a2"], 2, cell=(64, 36)).size == (128, 72)


# ---------- the cut ----------
@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg is not installed")
def test_the_cut_puts_the_frames_on_the_songs_own_track(tmp_path, an):
    P = folder(tmp_path)
    x = (song((("off", 1), ("on", 2))) * 20000).astype(np.int16)
    with wave.open(os.path.join(P["music"], "track.wav"), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(mv.SR)
        f.writeframes(x.tobytes())
    assert mv.song_of(P).endswith("track.wav") and abs(len(mv.decode(mv.song_of(P))) - len(x)) < 50
    st, _ = mv.normalise(story(shot("a1", 0, "photo"), shot("a2", 2, "dream"), shot("a3", 8, "still")), an, pictures())
    out = mv.cut(mv.Reel(P, st, an, pictures(), size=(160, 90), labels=True), mv.song_of(P), os.path.join(P["out"], "preview.mp4"), 12, 36)
    import subprocess
    probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,nb_frames,width", "-of", "json", out],
                           capture_output=True, text=True).stdout
    streams = {s["codec_type"]: s for s in json.loads(probe)["streams"]}
    assert streams["video"]["width"] == 160 and int(streams["video"]["nb_frames"]) == 24 and "audio" in streams


def test_the_commands_from_the_song_to_the_storyboard(tmp_path, monkeypatch, capsys):
    P = folder(tmp_path)
    with open(os.path.join(str(tmp_path), "video.json"), "w") as f:
        json.dump({"brief": "a harbour of paper boats, lanterns on the water", "marks": "0:20"}, f)
    monkeypatch.setattr(mv, "decode", lambda path, sr=mv.SR: song())
    open(os.path.join(P["music"], "track.mp3"), "w").close()
    monkeypatch.setattr(mv, "find_faces", lambda img, finder=None: [])
    assert mv.main(["analyse", "--dir", str(tmp_path)]) == 0 and "DROP (big)" in capsys.readouterr().out
    assert mv._load(mv.work(P, "analysis.json"))["marks"] == [{"beat": 41.5}]
    assert mv.main(["pictures", "--dir", str(tmp_path)]) == 0 and "3 pictures" in capsys.readouterr().out
    assert mv.main(["plan", "--dir", str(tmp_path), "--rule"]) == 0
    said = capsys.readouterr().out
    assert "Planned by rule" in said and "new pictures" in said and "paper boats" in said
    st = mv._load(mv.work(P, "story.json"))
    assert mv._load(mv.work(P, "jobs.json")) == mv.jobs(st, mv._load(mv.work(P, "analysis.json")))
    st["shots"].append({"id": "zz", "bar": 3, "kind": "warp"})
    mv._save(mv.work(P, "story.json"), st)
    assert mv.main(["check", "--dir", str(tmp_path)]) == 0 and all(s["id"] != "zz" for s in mv._load(mv.work(P, "story.json"))["shots"])
    with pytest.raises(SystemExit):
        mv.main(["plan", "--dir", str(tmp_path / "nowhere")])


# ---------- the run with a rented GPU ----------
class FakeVideoRemote:
    """The pod's side: `steps` are what progress.json says at each poll; a fetch brings what the step names."""
    def __init__(self, steps, work, lines=(100.0,), fail_at=None, dies=False):
        self.steps, self.work, self.lines, self.fail_at, self.dies = list(steps), work, list(lines), fail_at, dies
        self.calls, self.uploaded, self.now = [], {}, {}

    def __call__(self, pid, host, port):
        self.calls.append(("connect", pid))
        return self

    def reachable(self):
        return True

    def prepare(self, deadline_s):
        self.calls.append(("prepare", deadline_s))

    def line_mb_s(self):
        return self.lines.pop(0) if len(self.lines) > 1 else self.lines[0]

    def setup(self, model, use_volume=False):
        self.calls.append(("setup", model))
        if self.fail_at == "setup":
            raise RuntimeError("uv sync failed")

    def upload(self, root):
        for base, _, files in os.walk(root):
            for f in files:
                self.uploaded[os.path.relpath(os.path.join(base, f), root)] = open(os.path.join(base, f), "rb").read()

    def start_video(self, until):
        self.calls.append(("start", until))

    def video_progress(self):
        self.now = self.steps.pop(0) if len(self.steps) > 1 else self.steps[0]
        return {k: v for k, v in self.now.items() if k != "files"}

    def fetch_video(self, dest):
        for name in self.now.get("files", []):
            os.makedirs(os.path.dirname(os.path.join(dest, name)), exist_ok=True)
            Image.new("RGB", (64, 36), (5, 5, 5)).save(os.path.join(dest, name))

    def send_picks(self, path):
        self.calls.append(("picks", json.load(open(path))))

    def alive(self):
        return not self.dies

    def last_words(self):
        return "Killed"


def cloud_run(tmp_path, an, steps, cap=3.0, picks=None, stop=lambda: False, **kw):
    P = folder(tmp_path)
    st, _ = mv.normalise(story(shot("a1", 0, "photo", photo="two-friends.jpg"), shot("a2", 2, "dream"), shot("a3", 8, "clip"),
                               shot("a4", 12, "still")), an, pictures())
    mv._save(mv.work(P, "story.json"), st)
    mv._save(mv.work(P, "jobs.json"), mv.jobs(st, an))
    if picks is not None:
        mv._save(mv.work(P, "picks.json"), picks)
    clock, pod = Clock(), FakePod()
    remote = FakeVideoRemote(steps, P["work"], **kw)
    run = mc.Run(P, cap, pod=pod, remote=remote, clock=clock, sleep=clock.sleep)
    return run.go(stop=stop), pod, remote, P


STARTS = [f"stills/a3-{v}.jpg" for v in range(3)]


def test_only_the_jobs_travel_and_the_pod_goes_when_the_batch_is_done(tmp_path, an, server):
    steps = [{"state": "stills", "stills": 1, "files": STARTS[:1]}, {"state": "stills", "stills": 3, "files": STARTS},
             {"state": "clips", "stills": 5, "clips": 0}, {"state": "done", "stills": 5, "clips": 1, "files": ["clips/a3/f0000.jpg"]}]
    st, pod, remote, P = cloud_run(tmp_path, an, steps, picks={"a3": 1})
    assert st["state"] == "done" and st["reason"] == "done" and st["pod"] is None and not st["pod_left"]
    assert pod.calls[0][0] == "create" and pod.calls[-1] == ("delete", "p1") and not pod.pods
    assert list(remote.uploaded) == [os.path.join("video", "jobs.json")]          # prompts and numbers – no picture, no song
    sent = json.loads(remote.uploaded[os.path.join("video", "jobs.json")])
    assert [j["id"] for j in sent["stills"]] == ["a3", "a4"] and "two-friends" not in json.dumps(sent)
    assert ("picks", {"a3": 1}) in remote.calls and os.path.isfile(mv.work(P, "sheets", "clips-01.jpg"))
    assert os.path.isfile(mv.work(P, "clips", "a3", "f0000.jpg")) and 0 < st["spent"] < 0.2
    assert remote.calls[1][0] == "prepare" and 60 < remote.calls[1][1] <= 3.0 / 0.49 * 3600    # the pod removes itself at the cap
    import subconscious_cloud
    assert subconscious_cloud.month_spent() >= st["spent"]                         # booked with the other pods


def test_the_pod_goes_at_the_cap_on_stop_and_on_errors(tmp_path, an, server):
    working = [{"state": "stills", "stills": 1}]
    st, pod, remote, _ = cloud_run(tmp_path / "a", an, working, cap=0.3)
    assert st["reason"] == "cap" and st["spent"] <= 0.3 and not pod.pods and not st["pod_left"]
    st, pod, remote, _ = cloud_run(tmp_path / "b", an, working, stop=lambda: True)
    assert st["reason"] == "stopped" and not pod.pods
    st, pod, remote, _ = cloud_run(tmp_path / "c", an, working, fail_at="setup")
    assert st["reason"].startswith("error: RuntimeError: uv sync failed") and not pod.pods
    st, pod, remote, _ = cloud_run(tmp_path / "d", an, working, dies=True)
    assert "the batch stopped: Killed" in st["reason"] and not pod.pods
    st, pod, remote, _ = cloud_run(tmp_path / "e", an, working, lines=(3.0, 2.0))
    assert st["reason"].startswith("slow") and [c[0] for c in pod.calls] == ["create", "delete", "create", "delete"]
    assert ("setup", "ti2v-5b") not in remote.calls                                # nothing was downloaded on a slow line


def test_no_pod_without_a_cap_and_the_owners_word(tmp_path, an, server, monkeypatch, capsys):
    P = folder(tmp_path)
    st, _ = mv.normalise(story(shot("a1", 0, "still"), shot("a2", 4, "clip"), shot("a3", 20, "clip")), an, pictures())
    mv._save(mv.work(P, "jobs.json"), mv.jobs(st, an))
    started = []
    monkeypatch.setattr(mc, "detach", lambda argv, log: started.append(argv) or 4242)
    monkeypatch.setattr(mc, "Run", lambda *a, **k: started.append("run"))
    assert mc.main(["plan", "--dir", str(tmp_path), "--cap", "2"]) == 0
    said = capsys.readouterr().out
    assert "8 pictures and 2 clips" in said and "estimated" in said and "121 minutes" in said
    for argv in (["run", "--dir", str(tmp_path)], ["run", "--dir", str(tmp_path), "--cap", "2"],
                 ["run", "--dir", str(tmp_path), "--ok"], ["run", "--dir", str(tmp_path), "--cap", "0", "--ok"]):
        assert mc.main(argv) == 1 and not started
    assert mc.main(["run", "--dir", str(tmp_path), "--cap", "2", "--ok"]) == 0 and started == [["run", "--dir", str(tmp_path), "--cap", "2", "--ok"]]
    assert mc.main(["stop", "--dir", str(tmp_path)]) == 0 and os.path.isfile(mv.work(P, "cloud.stop"))
    est = mc.estimate(mv.jobs(st, an))
    assert est["stills"] == 8 and est["clips"] == 2 and est["usd"] == pytest.approx(est["minutes"] / 60 * est["price_h"], abs=0.01)


def test_a_klein_worker_paints_the_stages_pictures_with_klein(monkeypatch):
    """DREAM_KLEIN: every picture the stage asks for goes to klein_dream, with the drift it came with and nothing of
    the controls klein does not read."""
    import render
    seen = {}
    monkeypatch.setattr(render, "KLEIN_LIVE", "noise")
    monkeypatch.setattr(render, "klein_dream", lambda img, prompt, strength, steps, seed, **more: seen.update(more, prompt=prompt, strength=strength) or "picture")
    out, key = render.dream("sdxl-turbo", "before", "a beach", 0.4, 2, 7, edges=0.5, seed2=9, st=0.25, prompt2="a palm", pt=0.5)
    assert (out, key) == ("picture", "sdxl-turbo")
    assert seen == {"prompt": "a beach", "strength": 0.4, "seed2": 9, "st": 0.25, "prompt2": "a palm", "pt": 0.5}


def test_a_klein_worker_paints_the_stills_with_klein_too(monkeypatch):
    """DREAM_KLEIN: /make's picture comes from klein_still – larger where make_picture would refine, in klein's grid,
    never above about 2.4 megapixels – and the stage's model is not asked."""
    import render
    asked = []

    class Pipe:
        def __call__(self, **kw):
            asked.append(kw)
            return type("Out", (), {"images": [Image.new("RGB", (kw["width"], kw["height"]))]})()
    import contextlib
    monkeypatch.setattr(render, "KLEIN_LIVE", "noise")
    monkeypatch.setattr(render.torch, "no_grad", contextlib.nullcontext, raising=False)
    monkeypatch.setattr(render.torch, "Generator", lambda device=None: type("G", (), {"manual_seed": lambda self, n: n})(), raising=False)
    monkeypatch.setattr(render, "_klein_pipe", lambda: Pipe())
    monkeypatch.setattr(render, "_klein_words", lambda p, prompt: "words of " + prompt)
    monkeypatch.setattr(render, "_maker", lambda key: pytest.fail("the stage's model was asked"))
    rested = []
    pic = render.make_picture("sdxl-turbo", "a palm", 1024, 576, 5, rest=rested.append)
    assert pic.size == (1536, 864) and asked[0]["prompt_embeds"] == "words of a palm" and len(rested) == 1
    assert asked[0]["num_inference_steps"] == render.models.KLEIN["steps"] and asked[0]["guidance_scale"] == render.models.KLEIN["guidance"]
    assert render.make_picture("sdxl-turbo", "a palm", 1024, 576, 5, refine=False).size == (1024, 576)
    big = render.make_picture("sdxl-turbo", "a palm", 1792, 1024, 5)
    assert big.size[0] % 16 == 0 and big.size[1] % 16 == 0 and 1792 * 1024 <= big.size[0] * big.size[1] <= 2.4e6


def test_kept_faces_lie_over_the_painted_picture_and_nothing_else_changes(tmp_path, monkeypatch):
    """facekeep: where the given picture has a face it stays, softly; the rest is the painted picture; the file's
    amount decides, and without a file nothing is kept."""
    import facekeep
    given, painted = Image.new("RGB", (160, 96), (200, 30, 30)), Image.new("RGB", (160, 96), (10, 10, 120))
    out = facekeep.keep(given, painted, [(0.4, 0.3, 0.6, 0.7)], 1.0)
    assert out.getpixel((80, 48))[0] > 180 and out.getpixel((4, 4)) == (10, 10, 120)
    half = facekeep.keep(given, painted, [(0.4, 0.3, 0.6, 0.7)], 0.5)
    assert 80 < half.getpixel((80, 48))[0] < 130
    assert facekeep.keep(given, painted, [], 1.0) is painted
    file = tmp_path / "faces.json"
    monkeypatch.setattr(facekeep, "FILE", str(file))
    assert facekeep.amount() == 0.0
    file.write_text('{"amt": 0.8}')
    assert facekeep.amount() == 0.8
    monkeypatch.setattr(facekeep, "find", lambda img: [(0.4, 0.3, 0.6, 0.7)])
    assert facekeep.apply(given, painted).getpixel((80, 48))[0] > 140
    file.write_text("broken")
    assert facekeep.apply(given, painted) is painted


def test_kept_persons_stay_as_given_and_only_what_lies_around_them_is_painted(tmp_path, monkeypatch):
    """facekeep: with "people" in the file the whole persons of the given picture stay (a little wider than their
    outline, softly), the rest is the painted picture; where nobody is outlined the faces are kept that strongly
    instead, and with neither amount nothing is asked of Vision."""
    import facekeep
    given, painted = Image.new("RGB", (200, 120), (200, 30, 30)), Image.new("RGB", (200, 120), (10, 10, 120))
    who = Image.new("L", (100, 60), 0)
    who.paste(255, (40, 10, 60, 60))                           # a figure in the middle, as a smaller mask
    out = facekeep.keep_people(given, painted, who, 1.0)
    assert out.getpixel((100, 70)) == (200, 30, 30) and out.getpixel((10, 60)) == (10, 10, 120)
    assert out.getpixel((79, 70))[0] > 100                     # just outside the outline: still mostly the person
    assert out.getpixel((70, 70)) == (10, 10, 120)             # a little further out: the dream
    assert 80 < facekeep.keep_people(given, painted, who, 0.5).getpixel((100, 70))[0] < 130
    assert facekeep.keep_people(given, painted, None, 1.0) is painted
    file = tmp_path / "faces.json"
    monkeypatch.setattr(facekeep, "FILE", str(file))
    file.write_text('{"amt": 0, "people": 1}')
    assert facekeep.amount() == 0.0 and facekeep.amount("people") == 1.0
    asked = []
    monkeypatch.setattr(facekeep, "people", lambda img: asked.append("people") or who.resize(img.size))
    monkeypatch.setattr(facekeep, "find", lambda img: asked.append("faces") or [])
    out = facekeep.apply(given, painted)
    assert out.getpixel((100, 70)) == (200, 30, 30) and out.getpixel((10, 60)) == (10, 10, 120) and asked == ["people"]
    monkeypatch.setattr(facekeep, "people", lambda img: None)  # nobody outlined: the faces, as strongly
    monkeypatch.setattr(facekeep, "find", lambda img: [(0.4, 0.3, 0.6, 0.7)])
    assert facekeep.apply(given, painted).getpixel((100, 60))[0] > 180
    file.write_text('{"amt": 0, "people": 0}')
    monkeypatch.setattr(facekeep, "people", lambda img: 1 / 0)
    assert facekeep.apply(given, painted) is painted
