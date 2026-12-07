"""#335 the ways an act of the subconscious is made (ways.py, subconscious.py): the video model (motion), a camera move
over the picture (camera) and Dream's own morph rendered without hurry (journey). Checked: the camera's moves start on
the whole picture and end calmly, in the right direction, at the acts' size; a journey's key pictures wander from the
picture before to the act's motif and are blended between; the rules of what may be made how (faces of archetypes are
never morphed except when the dream dissolves at its end); the interpreter's and the rule's choice; a scene of mixed
ways joined without a jump, its estimate, its stop and resumption, its licence. No model, no GPU: stand-ins."""
import json
import os
import random

import numpy as np
import pytest
from PIL import Image

import interpreter as it
import subconscious as ws
import ways
from test_claude import answer, claude  # noqa: F401
from test_rights import saved_state  # noqa: F401
from test_subconscious import Painter, made, near  # noqa: F401

pytestmark = pytest.mark.usefixtures("server")

KNOWN = {"lantern-keeper": {"name": "Lantern keeper", "about": "an old keeper whose coat is sewn from maps"}}


def ramp(size=(1344, 768)):
    """Dark on the left, bright on the right; red grows downwards – a picture where every move shows."""
    w, h = size
    x = np.linspace(0, 255, w, dtype=np.float32)[None, :].repeat(h, 0)
    y = np.linspace(0, 255, h, dtype=np.float32)[:, None].repeat(w, 1)
    return Image.fromarray(np.dstack([y, x, np.full_like(x, 80)]).astype(np.uint8), "RGB")


def mean(img, ch):
    return float(np.asarray(img, dtype=np.float32)[..., ch].mean())


# ---------- the camera ----------
def test_every_act_has_the_video_models_size(server):
    assert ways.act_size(1344, 768) == (960, 544) == server.render.motion_size(1344, 768)
    assert ways.act_size(960, 544) == (960, 544)


@pytest.mark.parametrize("move", [m for m in ways.MOVES if m not in ways.FIRST_ONLY])
def test_a_camera_move_starts_on_the_whole_picture_and_ends_calmly(move):
    src = ramp()
    f = ways.camera(src, move, 25)
    assert len(f) == 25 and all(x.size == (960, 544) for x in f)
    whole = np.asarray(src.resize((960, 544), Image.BICUBIC), dtype=np.float32)
    assert abs(np.asarray(f[0], dtype=np.float32) - whole).mean() < 2          # no jump from the picture before
    step = [abs(np.asarray(a, dtype=np.float32) - np.asarray(b, dtype=np.float32)).mean() for a, b in zip(f, f[1:])]
    assert step[0] < step[12] / 3 and step[-1] < step[12] / 3                   # calm at both ends
    assert abs(np.asarray(f[-1], dtype=np.float32) - whole).mean() > 3           # and it went somewhere


def test_the_camera_goes_where_it_is_told():
    src = ramp()
    first, = ways.camera(src, "in", 1)
    for move, ch, sign in (("right", 1, 1), ("left", 1, -1), ("down", 0, 1), ("up", 0, -1)):
        last = ways.camera(src, move, 9)[-1]
        assert sign * (mean(last, ch) - mean(first, ch)) > 10, move
    zoom = ways.camera(src, "in", 9)[-1]
    assert abs(mean(zoom, 1) - mean(first, 1)) < 2                               # into the middle
    assert np.asarray(zoom, dtype=np.float32)[..., 1].std() < np.asarray(first, dtype=np.float32)[..., 1].std()


def test_out_starts_inside_the_start_picture_and_ends_on_all_of_it():
    src = ramp()
    f = ways.camera(src, "out", 9)
    whole = np.asarray(src.resize((960, 544), Image.BICUBIC), dtype=np.float32)
    assert abs(np.asarray(f[-1], dtype=np.float32) - whole).mean() < 2
    assert abs(np.asarray(f[0], dtype=np.float32) - whole).mean() > 5


def test_an_acts_last_frame_is_enlarged_less_than_the_start_picture():
    big, small = ways.camera(ramp(), "in", 2)[-1], ways.camera(ramp((960, 544)), "in", 2)[-1]
    spread = lambda im: np.ptp(np.asarray(im, dtype=np.float32)[..., 1])     # noqa: E731
    assert spread(small) > spread(big)                                          # less far in: more of the picture


# ---------- the journey ----------
def test_a_journeys_key_pictures_and_the_frames_between():
    assert [ways.journey_keys(n) for n in (121, 61, 25)] == [40, 20, 8]
    u = [ways.journey_u(i, 40) for i in range(41)]
    assert u[0] == 0 and u[-1] == 1 and u == sorted(u)
    assert u[1] < 0.01 and 1 - u[39] < 0.01                                      # calm at both ends
    keys = [Image.new("RGB", (8, 8), (v, 0, 0)) for v in (0, 90, 180)]
    f = ways.journey_frames(keys, 7)
    assert len(f) == 7 and f[0] is keys[0] and f[-1] is keys[-1] and f[3] is keys[1]
    assert near(f[1].getpixel((0, 0)), (30, 0, 0)) and near(f[5].getpixel((0, 0)), (150, 0, 0))


def test_every_key_is_painted_from_the_start_and_the_goal_never_from_the_key_before():
    src, goal = Image.new("RGB", (960, 544), (0, 0, 200)), Image.new("RGB", (960, 544), (200, 0, 0))
    goal.paste((255, 255, 255), (430, 222, 530, 322))                          # a white square in the middle
    first, half, last = (ways.key_base(src, goal, i, 40) for i in (1, 20, 40))
    assert first.getpixel((480, 100))[2] > 190 and last.getpixel((480, 100))[0] > 190    # from the start to the goal
    assert 60 < half.getpixel((480, 100))[0] < 140                                       # blended on the way
    assert sum(1 for x in range(0, 960, 4) if last.getpixel((x, 272))[1] > 128) > 100 / 4 * 1.2  # seen closer


def test_a_dream_never_ends_in_a_journey(claude):  # noqa: F811
    plan = {"title": "t", "meaning": "m", "look": "ink", "start": "a bell in fog", "figures": [], "sign": "none",
            "style": "", "symbols": ["bell"], "feeling": "still",
            "acts": [{"prompt": "the bell rings", "secs": 5, "look": "ink", "way": "motion", "move": ""},
                     {"prompt": "the bell melts into a river", "secs": 2.5, "look": "ink", "way": "journey", "move": ""},
                     {"prompt": "the river carries the bell", "secs": 2.5, "look": "ink", "way": "journey", "move": ""}]}
    claude.fake.reply = answer(json.dumps(plan))
    a, _ = ws.new_scene("a bell", "smoke", write=True, variants=1)
    assert [x["way"] for x in ws.acts_of(a)] == ["motion", "journey", "motion"]   # a passage, never the end
    assert "never the last act" in it.SYSTEM and "most dreams do not end in a journey" not in it.SYSTEM


def test_a_journey_ends_on_the_dreams_symbols():
    s, _ = ws.new_scene("a lantern in a well", "fractal", look="ink", variants=1)
    s.update(symbols=["lantern", "well"])
    p = ws.journey_prompt(s, 0)
    assert "one clear picture, lantern, well clearly recognisable" in p and "only faintly in the background" in p
    assert "never in a pattern or abstraction" in it.SYSTEM and "dissolving at the end" not in it.SYSTEM
    assert "never the last act" in it.SYSTEM
    s["acts"] = [{"prompt": "the lantern sinks", "frames": 61, "look": "ink", "way": "motion", "move": ""}]
    assert ws.act_prompt(s, "act1").startswith("the lantern sinks, well clearly visible")   # named once, the rest added
    assert "names its main symbol" in it.SYSTEM


def test_the_next_view_of_a_journey_is_a_little_closer():
    src = ramp((960, 544))
    nxt = ways.step_view(src, 0.05, 0.0)
    assert nxt.size == src.size and abs(mean(nxt, 1) - mean(src, 1)) < 2
    assert np.ptp(np.asarray(nxt, dtype=np.float32)[..., 1]) < np.ptp(np.asarray(src, dtype=np.float32)[..., 1])


# ---------- what may be made how ----------
def test_a_journey_is_only_a_passage_and_never_morphs_a_face():
    assert ways.fix("vortex", "", 0, False, True) == ("motion", "")
    assert ways.fix("journey", "in", 0, False, False) == ("journey", "")       # a passage to the next act
    assert ways.fix("journey", "", 1, False, False) == ("journey", "")
    assert ways.fix("journey", "", 2, False, True) == ("motion", "")           # never the end
    assert ways.fix("journey", "", 0, False, True) == ("motion", "")           # a one-act dream
    assert ways.fix("journey", "", 1, True, False) == ("motion", "")           # a figure: never
    assert ways.fix("camera", "spin", 0, True, False) == ("camera", "in")
    assert ways.fix("camera", "out", 0, False, False) == ("camera", "out")
    assert ways.fix("camera", "out", 1, False, False) == ("camera", "in")      # out only on the large start picture


def test_the_rule_mixes_the_ways():
    seen = {w for seed in range(40) for w, _ in ways.by_rule(2, False, random.Random(seed))}
    assert seen == set(ways.WAYS)
    for seed in range(40):
        first, last = ways.by_rule(2, True, random.Random(seed))
        assert first[0] == "motion" and last[0] in ("motion", "journey")


def test_the_plan_keeps_each_acts_way():
    p = it.normalise({"look": "ink", "acts": [{"prompt": "a", "secs": 1.5, "way": "camera", "move": "out"},
                                              {"prompt": "b", "secs": 2.5, "way": "journey", "move": "left"},
                                              {"prompt": "c", "secs": 1, "way": "camera", "move": "out"},
                                              {"prompt": "d", "secs": 5}]}, "ink", KNOWN)
    assert [(a["way"], a["move"]) for a in p["acts"]] == [("camera", "out"), ("journey", ""), ("camera", "in"),
                                                          ("motion", "")]
    assert it.normalise(p, "ink", KNOWN)["acts"] == p["acts"]                    # normalised twice: nothing changes
    fig = it.normalise({**p, "figures": ["lantern-keeper"]}, "ink", KNOWN)
    assert [a["way"] for a in fig["acts"]] == ["camera", "motion", "camera", "motion"]
    enum = it.SCHEMA["properties"]["acts"]["items"]["properties"]
    assert enum["way"]["enum"] == list(ways.WAYS) and "drift" in enum["move"]["enum"]
    assert "journey" in it.SYSTEM and "camera" in it.SYSTEM


def test_claude_chooses_the_way_per_act(claude):  # noqa: F811
    claude.fake.reply = answer(json.dumps({
        "title": "The salt plain", "meaning": "emptiness that begins to breathe", "look": "etching",
        "start": "a plain of salt under a black sun",
        "acts": [{"prompt": "the plain lies still", "secs": 2.5, "look": "etching", "way": "camera", "move": "out"},
                 {"prompt": "everything melts into ink", "secs": 2.5, "look": "ink", "way": "journey", "move": ""},
                 {"prompt": "the ink rises into a flock of moths", "secs": 2.5, "look": "ink", "way": "motion",
                  "move": ""}],
        "figures": [], "sign": "none", "style": "", "symbols": ["salt"], "feeling": "wide"}))
    s, how = ws.new_scene("a salt plain", "ink", write=True, variants=1)
    assert how == "claude"
    assert [(a["way"], a["move"]) for a in ws.acts_of(s)] == [("camera", "out"), ("journey", ""), ("motion", "")]
    assert ws.turns(s) == []                                                    # a journey changes its look itself
    assert ws.ways_line(s) == "2.5 s camera move outwards · 2.5 s dream journey · 2.5 s video motion"
    parts = ws.parts_of(s)
    assert ("act1", 1, ways.CAMERA_S) in parts
    assert ("act2", 21, pytest.approx((20 * ways.JOURNEY_KEY_S + ws.STILL_S) / 21)) in parts   # its keys and its goal
    assert ws.estimate_s(s) < ws.estimate_s({**s, "acts": [{**a, "way": "motion"} for a in s["acts"]]}) - 45 * 60


def test_the_owner_can_name_the_way(capsys):
    assert ws.main(["add", "a lighthouse breathes fog", "--world", "ink", "--secs", "5", "--way", "camera"]) == 0
    out = capsys.readouterr().out
    assert "Acts: 5 s camera move " in out and "computing time about" in out
    s = ws.queue()[-1]
    assert [a["way"] for a in ws.acts_of(s)] == ["camera"]
    ws.add_archetype("Lantern keeper", "an old keeper whose coat is sewn from maps")
    t, _ = ws.new_scene("she listens", "organic", archetype="lantern-keeper", way="journey", secs=8)
    assert [a["way"] for a in ws.acts_of(t)] == ["motion", "motion"]            # an archetype's face is never morphed
    with pytest.raises(ValueError, match="way"):
        ws.new_scene("x", "ink", way="teleport")
    for seed in range(12):                                                      # whatever the rule chose:
        random.seed(seed)
        u, _ = ws.new_scene("she listens", "organic", archetype="lantern-keeper", secs=8, climax="she turns to moss")
        assert "journey" not in [a["way"] for a in ws.acts_of(u)][:-1]                # a climax after a journey
        first, frames = ws.acts_of(u)[0], sum(a["frames"] for a in ws.acts_of(u))
        assert first["way"] == "camera" or first["frames"] > frames * it.CAMERA_SHARE   # a short first act holds the face
        v, _ = ws.new_scene("x", "ink", action="a hand opens slowly")
        assert ws.acts_of(v)[0]["way"] == "motion"                              # the owner's action is acted


# ---------- a scene of mixed ways ----------
def mixed(**kw):
    s, _ = ws.new_scene("a salt plain", "smoke", look="ink", variants=1, **kw)
    s["acts"] = [{"prompt": "P the plain lies still", "frames": 25, "look": "ink", "way": "camera", "move": "in"},
                 {"prompt": "J it melts into gold", "frames": 25, "look": "gouache", "way": "journey", "move": ""},
                 {"prompt": "A moths rise", "frames": 25, "look": "gouache", "way": "motion", "move": ""}]
    s["palette"] = ""                                   # the world's colours
    return s


def test_mixed_ways_join_without_a_jump(made):
    import library
    s = mixed()
    ws.enqueue(s)
    p, told = Painter(), []
    cid = ws.run_scene(s, p, lambda part, i, n, done: told.append((part, i, n)))
    assert not [c for c in p.calls if c[0] == "restyle"]       # the journey dreams into its new look itself
    goal = [c for c in p.calls if c[0] == "still" and c[1].startswith("J it melts into gold")]
    j = [c for c in p.calls if c[0] == "journey"]
    assert len(goal) == 1 and "one clear recognisable picture" in goal[0][1]   # its goal: painted by SDXL, clearly
    assert p.looks[-1][0] == it.still_words("gouache")
    assert p.calls.index(goal[0]) < p.calls.index(j[0])
    assert len(j) == 7 and all(c[6] == (960, 544) for c in j)                 # the last key is the goal itself
    assert j[0][1].startswith("P the plain lies still") and "sumi-e" in j[0][1]
    assert j[0][2].startswith("J it melts into gold") and "gouache" in j[0][2] and "colours: soft greys" in j[0][2]
    assert [c[3] for c in j] == sorted(c[3] for c in j) and j[-1][3] < 1.0
    assert len({(c[4], c[5]) for c in j}) == 1 and j[0][4] != j[0][5]          # one noise wandering to another
    assert p.calls[p.calls.index(j[-1]) + 1] == ("rest",)                      # SDXL-Turbo goes after its journey
    motions = [c for c in p.calls if c[0] == "motion"]
    assert len(motions) == 1 and motions[0][1].startswith("A") and near(motions[0][3], (200, 10, 10), 6)
    f = made["frames"]
    assert len(f) == 25 + 24 + 24 and all(x.size == (960, 544) for x in f)
    assert near(f[24].getpixel((0, 0)), (200, 10, 10), 6)                       # camera → journey: the same picture
    assert near(f[48].getpixel((0, 0)), (200, 10, 10), 6)                       # the journey arrives at its goal
    assert near(f[-1].getpixel((0, 0)), (30, 24, 0), 6)
    m = library.meta(cid)
    assert m["ways"] == ["camera", "journey", "motion"]
    assert "Wan 2.2" in m["licence"] and "SDXL-Turbo" in m["licence"] and "SDXL 1.0" in m["licence"]
    assert ("act1", 1, 1) in told and ("act2", 9, 9) in told
    assert not os.path.exists(os.path.join(ws.scene_dir(s["id"]), "act2.keys"))   # the key pictures went with the act


def test_a_dream_without_motion_names_no_video_model(made):
    import library
    s = mixed()
    s["acts"] = s["acts"][:2]
    ws.enqueue(s)
    cid = ws.run_scene(s, Painter())
    lic = library.meta(cid)["licence"]
    assert "Wan" not in lic and "SDXL-Turbo" in lic


def test_a_stopped_journey_goes_on_from_its_last_key_picture(made):
    s = mixed()
    s["acts"] = [{**s["acts"][1], "frames": 61}, s["acts"][2]]
    ws.enqueue(s)
    p = Painter(fail=("journey", 7))
    with pytest.raises(KeyboardInterrupt):
        ws.run_scene(s, p)
    keys = os.path.join(ws.scene_dir(s["id"]), "act1.keys")
    assert sorted(os.listdir(keys)) == [f"{i:04d}.jpg" for i in range(1, 8)] + ["goal.jpg"]   # nothing half written
    q = Painter()
    ws.run_scene(s, q)
    j = [c for c in q.calls if c[0] == "journey"]
    assert not [c for c in q.calls if c[0] == "still"]                         # the goal is kept, not painted again
    assert len(j) == 19 - 7 and j[0][3] == round(ways.journey_u(8, 20), 3)    # on from key picture 8
    assert len(made["frames"]) == 61 + 24


def test_a_key_picture_is_the_live_morph_with_more_steps(server, monkeypatch):
    r = server.render
    got = {}
    monkeypatch.setattr(r, "pipeline", lambda key: got.setdefault("loaded", key))
    monkeypatch.setattr(r, "_free_memory", lambda: got.setdefault("freed", True))

    def render(key, img, prompt, strength, steps, seed, seed2=None, st=0.0, prompt2=None, pt=0.0, **kw):
        got.update(key=key, prompt=prompt, prompt2=prompt2, st=st, pt=pt, seed=seed, seed2=seed2, denoise=strength * steps)
        return img
    monkeypatch.setattr(r, "_render", render)
    monkeypatch.setitem(r._no_compile, "on", False)                 # restored afterwards: other tests compile
    monkeypatch.setattr(r, "device", "cuda")
    assert r._compile_wanted()
    r._motion["pipe"] = object()                                    # the video model of the act before
    img = Image.new("RGB", (960, 544))
    assert r.journey_key(img, "from", "to", 0.25, 7, 8) is img
    assert r._motion == {} and got["freed"] and got["loaded"] == got["key"] == "sdxl-turbo"
    assert not r._compile_wanted()                                  # compiled for the stage's sizes: waste here
    assert (got["prompt"], got["prompt2"], got["st"], got["pt"], got["seed"], got["seed2"]) == ("from", "to", 0.25, 0.25, 7, 8)
    assert got["denoise"] > 3                                       # live: about 1 step


# ---------- RunPod (#333) ----------
def test_only_the_video_model_is_worth_a_pod(made, monkeypatch):
    import subconscious_cloud as wc
    s = mixed(where="runpod")
    quiet = {**s, "id": "abcd1234", "acts": s["acts"][:2]}
    assert ws.needs_pod(s) and ws.still_first(s) and ws.here(s)                   # here only its start picture …
    assert "act3" not in [p for p, _, _ in ws.parts_of(s)]
    assert not ws.needs_pod(quiet) and not ws.still_first(quiet) and ws.here(quiet)   # … the quiet one whole
    assert [p for p, _, _ in ws.parts_of(quiet)][-4:] == ["act1", "act2", "finish", "join"]
    ws.enqueue(quiet)
    assert ws.change("abcd1234", lambda x: x.update(still=True))
    assert wc.scenes() == [] and wc.pending() == []                            # never sent to a pod
    monkeypatch.setattr(ws, "Painter", Painter)
    assert ws.work("abcd1234") == 0 and next(x for x in ws.queue() if x["id"] == "abcd1234")["state"] == "done"


def test_a_camera_move_is_never_the_main_part_and_short_video_does_not_stand_still():
    p = it.normalise({"acts": [{"prompt": "a", "secs": 3.5, "way": "camera", "move": "out"},
                               {"prompt": "b", "secs": 1.5, "way": "motion", "into": "cut"}]}, "ink", KNOWN)
    assert [(a["way"], a["frames"]) for a in p["acts"]] == [("motion", 85), ("camera", 37)]
    one = it.normalise({"acts": [{"prompt": "a", "secs": 5, "way": "camera", "move": "in"}]}, "ink", KNOWN)
    assert one["acts"][0]["way"] == "motion"                                 # a dream is never only a camera move
    assert "never its main part" in it.SYSTEM and "at least 2.5 s" in it.SYSTEM
