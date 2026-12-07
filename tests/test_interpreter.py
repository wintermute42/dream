"""#331 the dream interpreter (interpreter.py), the finish (finish.py) and what the subconscious makes of them: a plan
the worker can make (looks, act lengths, at most 20 s, figures in their own parts), several start pictures and the
choice among them, every face once more with only its own person's crops (two people never mixed), a drawn look over a
realistic first picture, the look's change at an act boundary, the colouring and the in-between frames, the menu bar
that says at once what the owner chose. No model, no GPU, no RIFE: stand-ins; invented archetypes and pictures only."""
import re
import io
import json
import os
import zipfile

import pytest
from PIL import Image

import finish
import interpreter as it
import subconscious as ws
from test_claude import answer, claude  # noqa: F401
from test_rights import saved_state  # noqa: F401
from test_subconscious import Painter, invented, made, near  # noqa: F401

pytestmark = pytest.mark.usefixtures("server")      # the app's parts imported once, in the session's sandbox

KNOWN = {"lantern-keeper": {"name": "Lantern keeper", "about": "an old keeper whose coat is sewn from maps",
                        "signs": "a ring of brass keys"},
         "glass-gardener": {"name": "Glass gardener", "about": "a tall gardener with hands of green glass"}}


# ---------- the plan ----------
def test_acts_have_a_rhythm_of_their_own():
    p = it.normalise({"acts": [{"prompt": "a", "secs": 8, "way": "camera", "move": "in", "into": "cut"},
                               {"prompt": "b", "secs": 0.5, "way": "motion", "into": "cut"},
                               {"prompt": "c", "secs": 8, "way": "motion", "into": "fade"},
                               {"prompt": "d", "secs": 1.5, "way": "camera", "move": "left", "into": "jump"}]},
                     "ink", KNOWN)
    assert [a["frames"] for a in p["acts"]] == [121, 13, 121, 37]   # the camera at most a third; motion at most 5 s
    assert [a["way"] for a in p["acts"]] == ["motion", "camera", "motion", "camera"]   # a 0.5 s flash: a camera move
    assert [a["into"] for a in p["acts"]] == ["flow", "cut", "fade", "flow"]    # the first act and unknown: flow
    assert "never all acts the same length" in it.SYSTEM and '"cut"' in it.SYSTEM and '"fade"' in it.SYSTEM
    assert "into" in it.SCHEMA["properties"]["acts"]["items"]["required"]


def test_the_rule_varies_its_rhythm():
    got = {tuple(a["frames"] for a in it.plan_by_rule("a lamp", "fog", [], KNOWN, seed=n)["acts"])
           for n in range(30)}
    assert len(got) > 2                                              # not every rule dream the same lengths


def test_a_plan_is_made_makeable():
    p = it.normalise({"look": "neon-kitsch", "acts": [{"prompt": "a", "secs": 4.2}, {"prompt": "b", "secs": 2},
                                                      {"prompt": "c", "secs": 0.3}, {"prompt": "d", "secs": 9},
                                                      {"prompt": "e"}],
                      "figures": [{"archetype": "lantern-keeper", "part": "left"}, {"archetype": "nobody"},
                                  {"archetype": "glass-gardener", "part": "left"}], "sign": "loud"}, "ink", KNOWN)
    assert p["look"] in it.LOW_RES and p["sign"] == "hint"                   # unknown look and sign: the rule's
    assert [a["frames"] for a in p["acts"]] == [85, 61, 13, 121]             # 3.5, 2.5, 0.5, 5 s – at most four acts
    assert [a["into"] for a in p["acts"]] == ["flow"] * 4                    # no beginning given: on from the frame before
    assert it.secs_of(p["acts"]) <= it.MAX_SECS
    assert p["figures"] == [{"archetype": "lantern-keeper", "part": "left"}, {"archetype": "glass-gardener", "part": "right"}]
    one = it.normalise({"acts": [{"prompt": "x", "secs": 5}] * 4, "figures": ["lantern-keeper"]}, "ink", KNOWN, "woodcut", 6)
    assert [a["look"] for a in one["acts"]] == ["woodcut"] and one["figures"][0]["part"] == "full"   # the owner's 6 s
    turn = it.normalise({"look": "charcoal", "acts": [{"prompt": "x", "secs": 5, "look": "charcoal"},
                                                      {"prompt": "y", "secs": 5, "look": "gouache"}]}, "ink", KNOWN)
    assert [a["look"] for a in turn["acts"]] == ["charcoal", "gouache"]
    again = it.normalise(turn, "ink", KNOWN)                                  # normalised twice: nothing changes
    assert again["acts"] == turn["acts"]


def test_the_rule_dreams_in_a_medium_for_low_resolution():
    p = it.plan_by_rule("a moth reads a map", "ink spreading", ["lantern-keeper"], KNOWN, seed=3)
    assert p["look"] in it.LOW_RES and len(p["acts"]) == 1 and "Lantern keeper" in p["start"]
    assert len(it.plan_by_rule("x", "smoke", [], KNOWN, secs=9, seed=3)["acts"]) == 2
    assert it.sign_words(KNOWN["lantern-keeper"], "open") == "with its signs: a ring of brass keys"
    assert "hinted" in it.sign_words(KNOWN["lantern-keeper"], "hint") and it.sign_words(KNOWN["lantern-keeper"], "none") == ""
    for k, v in it.LOOKS.items():                                             # every look can be painted and graded
        assert v["words"] and v["motion"] and "palette" in v["grade"] or v["grade"].get("mono"), k


def test_a_scene_carries_the_plan_and_says_where_each_figure_stands():
    ws.add_archetype("Lantern keeper", "an old keeper whose coat is sewn from maps", signs="a ring of brass keys")
    ws.add_archetype("Glass gardener", "a tall gardener with hands of green glass")
    s, how = ws.new_scene("they meet on the stairs", "organic", archetype="lantern-keeper", figures=["glass-gardener"],
                          look="gouache", secs=20, variants=3)
    assert how == "rule" and s["v"] == 2 and s["look"] == "gouache" and s["variants"] == 3
    assert [f["part"] for f in s["figures"]] == ["left", "right"]
    p = ws.start_prompt({**s, "sign": "open"})
    assert "Lantern keeper on the left side" in p and "Glass gardener on the right side" in p and "a ring of brass keys" in p
    assert ws.colours_of(s) in p                                              # the dream's colours, also for the signs
    assert "black and white" in ws.start_prompt({**s, "look": "charcoal"})
    for kw, code in (({"look": "vapor"}, "look"), ({"style": "nope"}, "style"), ({"figures": ["x"]}, "archetype")):
        with pytest.raises(ValueError, match=code):
            ws.new_scene("x", "ink", **kw)


def test_the_queue_names_the_computing_time_before(capsys):
    assert ws.main(["add", "a lantern grows roots", "--world", "ink", "--secs", "8", "--look", "etching", "--way", "motion"]) == 0
    out = capsys.readouterr().out
    assert re.search(r"\d(\.\d)? s of video", out) and "etching" in out and "computing time about" in out
    assert ws.main(["list"]) == 0 and "about" in capsys.readouterr().out


# ---------- faces ----------
def test_face_crops_stay_private_and_tight(tmp_path):
    ws.add_archetype("Lantern keeper", "a coat of maps", [invented(tmp_path / "a.jpg", (0, 90, 0), (800, 600))])
    assert ws.add_face("lantern-keeper", invented(tmp_path / "b.jpg", (9, 9, 9), (400, 400))) == 1
    assert ws.add_face("lantern-keeper", invented(tmp_path / "c.jpg", (9, 9, 9), (1000, 800)), [0.4, 0.1, 0.6, 0.4]) == 2
    for p in ws.face_pictures("lantern-keeper"):
        img = Image.open(p)
        assert max(img.size) <= 512 and not img.getexif() and oct(os.stat(p).st_mode & 0o777) == "0o600"
    with pytest.raises(ValueError):
        ws.add_face("lantern-keeper", invented(tmp_path / "d.jpg", (9, 9, 9)), [0.5, 0.5, 0.5, 0.5])
    n = ws.find_faces("lantern-keeper", finder=lambda img: [0.3, 0.2, 0.6, 0.7])  # found in each reference picture
    assert n == 1 and len(ws.face_pictures("lantern-keeper")) == 1
    assert ws.main(["archetype", "faces", "lantern-keeper"]) in (0, 2)
    ws.remove_archetype("lantern-keeper")
    assert not os.path.exists(ws.archetype_folder("lantern-keeper"))
    box = it.crop_face(Image.new("RGB", (1000, 500)), [0.0, 0.0, 0.2, 0.9])  # at the picture's edge: still square
    assert box.size == (512, 512)
    assert it.box_ok([0.1, 0.1, 0.1, 0.5]) is None and it.box_ok(["a"]) is None
    assert it.box_ok([-0.1, 0.2, 0.3, 0.6]) == [0.0, 0.2, 0.3, 0.6]


def two_people(tmp_path):
    """Two invented archetypes, each with face crops of its own colour (red for her, blue for him)."""
    ws.add_archetype("Lantern keeper", "an old keeper whose coat is sewn from maps")
    ws.add_archetype("Glass gardener", "a tall gardener with hands of green glass")
    for i in range(2):
        ws.add_face("lantern-keeper", invented(tmp_path / f"w{i}.jpg", (220, 0, 0), (300, 300)))
    for i in range(3):
        ws.add_face("glass-gardener", invented(tmp_path / f"f{i}.jpg", (0, 0, 220), (300, 300)))
    s, _ = ws.new_scene("they meet on the stairs", "organic", archetype="lantern-keeper", figures=["glass-gardener"],
                        look="gouache", variants=3, action="A they turn slowly")
    ws.enqueue(s)
    return s


def test_a_phone_picture_is_turned_upright_before_the_box_and_old_png_crops_count(tmp_path):
    ws.add_archetype("Paper diver", "sparks", [invented(tmp_path / "a.jpg", (90, 0, 0), (800, 600))])
    faces = os.path.join(ws.archetype_folder("paper-diver"), "faces")
    os.makedirs(faces)
    for i in (1, 2):                                   # crops of an earlier version were kept as PNG
        Image.new("RGB", (512, 512), (i, i, i)).save(os.path.join(faces, f"{i:02d}.png"))
    assert len(ws.face_pictures("paper-diver")) == 2
    raw = Image.new("RGB", (400, 200), (0, 0, 255))    # stored landscape, its left half red ...
    raw.paste((255, 0, 0), (0, 0, 200, 200))
    exif = raw.getexif()
    exif[0x0112] = 8                                   # ... shown portrait: turned 90° counter-clockwise
    raw.save(tmp_path / "selfie.jpg", exif=exif)
    assert ws.add_face("paper-diver", str(tmp_path / "selfie.jpg"), [0.25, 0.6, 0.75, 0.9]) == 3  # in the lower half
    new = [p for p in ws.face_pictures("paper-diver") if p.endswith("03.jpg")]
    px = Image.open(new[0]).convert("RGB").getpixel((256, 256))
    assert px[0] > 200 and px[2] < 60                  # upright, the lower half is the red one


def test_variants_are_chosen_and_each_face_is_painted_with_its_own_person_only(made, tmp_path, monkeypatch):
    s = two_people(tmp_path)
    asked = []

    def pick(meaning, figures, variants, symbols=None):
        asked.append((figures, len(variants)))
        return {"pick": 1, "again": False, "why": "the strongest", "faces": {0: [0.1, 0.1, 0.3, 0.4], 1: [0.6, 0.1, 0.8, 0.4]}}
    monkeypatch.setattr(it, "pick", pick)
    parts = [p for p, _, _ in ws.parts_of(s)]
    assert parts[:3] == ["start", "pick", "faces"] and ws.parts_of(s)[0][1] == 3 * 70
    p = Painter()
    ws.run_scene(s, p)
    stills = [c for c in p.calls if c[0] == "still"]
    restyles = [c for c in p.calls if c[0] == "restyle"]
    assert len(stills) == len(restyles) == 3                                  # realistic first, then the look
    assert all(lk[0] == (it.REAL_WORDS, it.REAL_NEGATIVE) for lk in p.looks)
    assert all(lk[1] == [(2, "left"), (3, "right")] for lk in p.looks)        # each person only in their own part
    assert all(r[2] == it.LOOKS["gouache"]["words"] and r[3] == ["left", "right"] for r in restyles)
    faces = [c for c in p.calls if c[0] == "face"]
    assert [f[1] for f in faces] == [[0.1, 0.1, 0.3, 0.4], [0.6, 0.1, 0.8, 0.4]]
    assert all(near(x, (220, 0, 0)) for x in faces[0][2]) and len(faces[0][2]) == 2   # the first face: only its crops
    assert all(near(x, (0, 0, 220)) for x in faces[1][2]) and len(faces[1][2]) == 3   # the second: only its own
    assert "Lantern keeper" in asked[0][0][0]["who"] and asked[0][0][1]["part"] == "right" and asked[0][1] == 3
    folder = ws.scene_dir(s["id"])
    assert json.load(open(os.path.join(folder, "pick.json")))["pick"] == 1
    start = Image.open(os.path.join(folder, "start.png"))
    assert start.getpixel((0, 0)) == (255, 255, 255)                          # the face pass's mark on the chosen one


def test_the_interpreter_may_ask_once_for_new_variants(made, tmp_path, monkeypatch):
    s = two_people(tmp_path)
    answers = iter([{"pick": 0, "again": True, "why": "one face has the other's features", "faces": {}},
                    {"pick": 2, "again": True, "why": "still not good", "faces": {}}])
    monkeypatch.setattr(it, "pick", lambda *a: next(answers))
    p = Painter()
    ws.run_scene(s, p)
    folder = ws.scene_dir(s["id"])
    assert sorted(n for n in os.listdir(folder) if n.startswith("variant")) == [
        f"variant-{r}-{i}.png" for r in (0, 1) for i in range(3)]               # two rounds, never a third
    choice = json.load(open(os.path.join(folder, "pick.json")))
    assert choice == {"round": 1, "pick": 2, "again": False, "why": "still not good", "faces": {}}
    assert not [c for c in p.calls if c[0] == "face"]                          # no box: no face pass


def test_claude_sees_the_variants_small_and_gives_the_boxes(claude, made, tmp_path):  # noqa: F811
    s = two_people(tmp_path)
    claude.fake.reply = answer(json.dumps({"pick": 3, "again": False, "why": "clear",
                                           "faces": [{"figure": 2, "box": [0.6, 0.1, 0.8, 0.4]},
                                                     {"figure": 9, "box": [0, 0, 1, 1]}]}))
    got = it.pick("they meet", [{"who": "Lantern keeper", "part": "left"}, {"who": "Glass gardener", "part": "right"}],
                  [Image.new("RGB", (1344, 768), (i * 40, 0, 0)) for i in range(3)])
    assert got == {"pick": 2, "again": False, "why": "clear", "faces": {1: [0.6, 0.1, 0.8, 0.4]}}
    sent = claude.fake.calls[0]
    pics = [b for b in sent["messages"][0]["content"] if b["type"] == "image"]
    assert len(pics) == 3
    import base64
    assert max(Image.open(io.BytesIO(base64.b64decode(pics[0]["source"]["data"]))).size) <= it.PICK_PX
    assert "beard" in sent["system"][0]["text"]                               # mixed faces are rejected
    claude.fake.error = RuntimeError("offline")
    assert it.pick("x", [], [Image.new("RGB", (8, 8))] * 2) is None


def test_the_dreams_symbols_stay_recognisable_in_an_abstract_world(claude, made, tmp_path, monkeypatch):  # noqa: F811
    s, _ = ws.new_scene("a key that would not turn in a clock tower by a river", "fractal", look="woodcut", variants=1)
    s.update(symbols=["key", "clock", "river"])
    ws.enqueue(s)
    p = ws.start_prompt(s)
    assert "key, clock, river clearly visible and recognisable" in p
    assert "fractal patterns only faintly in the background" in p
    assert "faintly" not in ws.start_prompt({**s, "world": "organic", "element": "fern"})   # only abstract worlds
    assert "recognisable as what they are" in it.SYSTEM and "swallow" in it.SYSTEM
    assert "never by duty" in it.SYSTEM and "one dream in four" in it.SYSTEM and "animals" in it.SYSTEM            # not always the same archetypes
    assert "imagery absurd" in it.SYSTEM and "direct" in it.SYSTEM
    assert "pick" in [x for x, _, _ in ws.parts_of(s)]                       # one variant is looked at too
    seen, answers = [], iter([{"pick": 0, "again": True, "why": "a colour swirl, no key", "faces": {}},
                              {"pick": 0, "again": False, "why": "the key is clear", "faces": {}}])

    def pick(meaning, figures, variants, symbols=None):
        seen.append(symbols)
        return next(answers)
    real = it.pick
    monkeypatch.setattr(it, "pick", pick)
    p = Painter()
    ws.run_scene(s, p)
    assert seen == [["key", "clock", "river"]] * 2                            # rejected once, painted anew
    assert len([c for c in p.calls if c[0] == "still"]) == 2
    claude.fake.reply = answer(json.dumps({"pick": 1, "again": False, "why": "ok", "faces": []}))
    real("x", [], [Image.new("RGB", (8, 8))], ["key"])
    sent = claude.fake.calls[-1]
    texts = [b["text"] for b in sent["messages"][0]["content"] if b["type"] == "text"]
    assert any("must be clearly recognisable: key" in t for t in texts) and "swirl of colour" in sent["system"][0]["text"]


def test_without_claude_the_first_variant_and_no_face_pass(claude, made, tmp_path):  # noqa: F811
    s = two_people(tmp_path)
    claude.fake.error = RuntimeError("offline")
    p = Painter()
    ws.run_scene(s, p)
    assert json.load(open(os.path.join(ws.scene_dir(s["id"]), "pick.json")))["pick"] == 0
    assert not [c for c in p.calls if c[0] == "face"]


def test_a_style_picture_gives_the_look(made, tmp_path):
    assert ws.main(["style", "add", "Copper tide", "--picture", invented(tmp_path / "g.jpg", (200, 160, 0))]) == 0
    assert ws.styles() == ["copper-tide"]
    s, _ = ws.new_scene("a temple breathes", "yantra", look="goldline", style="copper-tide", variants=1)
    ws.enqueue(s)
    p = Painter()
    ws.run_scene(s, p)
    assert p.looks[0][2] is not None and near(p.looks[0][2].getpixel((0, 0)), (200, 160, 0), 8)
    assert ws.remove_style("copper-tide") and ws.styles() == []


# ---------- the rhythm: cuts and crossfades ----------
def test_an_act_may_begin_with_a_hard_cut_or_a_crossfade(made, claude):  # noqa: F811
    claude.fake.reply = answer(json.dumps({
        "title": "Three views", "meaning": "a door seen three ways", "look": "ink", "start": "S a closed door",
        "acts": [{"prompt": "A the door slowly opens", "secs": 2.5, "look": "ink", "way": "motion", "into": "flow"},
                 {"prompt": "C a key close up", "secs": 1, "look": "gouache", "way": "motion", "into": "cut"},
                 {"prompt": "D a garden behind it", "secs": 2.5, "look": "gouache", "way": "motion", "into": "fade"}],
        "figures": [], "sign": "none", "style": "", "symbols": ["door"]}))
    s, how = ws.new_scene("a door", "ink", write=True, variants=1)
    ws.enqueue(s)
    assert ws.shots(s) == ["act2", "act3"] and ws.turns(s) == []          # a new picture needs no change of look
    assert [p for p, _, _ in ws.parts_of(s)][-7:] == ["act1", "shot-act2", "act2", "shot-act3", "act3", "finish", "join"]
    assert "hard cut" in ws.ways_line(s) and "crossfade" in ws.ways_line(s)
    p = Painter()
    ws.run_scene(s, p)
    stills = [c for c in p.calls if c[0] == "still"][-2:]
    assert stills[0][1].startswith("C a key close up") and "door clearly visible" in stills[0][1]
    motions = [c for c in p.calls if c[0] == "motion"]
    assert [m[3] for m in motions[1:]] == [(200, 10, 10)]                   # act 3 begins on its new picture
    assert ws.acts_of(s)[1]["way"] == "camera"                               # a 1 s flash: a camera move, not video
    f = made["frames"]
    assert len(f) == 61 + 25 + 61 - ws.FADE                                  # a cut adds all, a crossfade overlaps
    cut = 61
    assert near(f[cut - 1].getpixel((0, 0)), (30, 60, 0), 12) and near(f[cut].getpixel((0, 0)), (200, 10, 10), 12)


# ---------- the look changes inside a dream ----------
def test_the_look_changes_at_an_act_boundary(made, claude):  # noqa: F811
    claude.fake.reply = answer(json.dumps({
        "title": "Ink to colour", "meaning": "grief turns into a garden", "look": "charcoal", "start": "S a closed door",
        "acts": [{"prompt": "A the door slowly opens", "secs": 5, "look": "charcoal"},
                 {"prompt": "C flowers pour out", "secs": 5, "look": "gouache"}],
        "figures": [], "sign": "none", "style": ""}))
    s, how = ws.new_scene("a door", "ink", write=True, variants=1)
    ws.enqueue(s)
    assert how == "claude" and ws.turns(s) == ["act2"]
    assert [p for p, _, _ in ws.parts_of(s)][-5:] == ["act1", "turn-act2", "act2", "finish", "join"]
    p = Painter()
    ws.run_scene(s, p)
    restyle = next(c for c in p.calls if c[0] == "restyle")
    assert restyle[1].startswith("C") and restyle[2] == it.LOOKS["gouache"]["words"]
    assert near(restyle[4], (30, 120, 0))                                    # the last frame of the act before
    motions = [c for c in p.calls if c[0] == "motion"]
    assert near(motions[1][3], (10, 200, 10), 8)                             # act 2 goes on from the new look
    assert "black and white" in motions[0][1] and "colours:" in motions[1][1]
    f = made["frames"]
    assert len(f) == 121 + (ws.TURN - 1) + 121                                # the crossing in between
    mid = f[121 + ws.TURN // 2 - 1].getpixel((0, 0))
    assert 30 < mid[1] < 200                                                  # half old, half new


# ---------- the finish ----------
def test_the_colouring_comes_from_the_worlds_palette():
    cube = finish.lut("yantra", {"palette": 1.0}, size=3).splitlines()
    assert cube[0] == "LUT_3D_SIZE 3" and len(cube) == 1 + 27
    assert [float(v) for v in cube[1].split()] == pytest.approx([14 / 255, 10 / 255, 50 / 255], abs=1e-3)  # black → indigo
    assert [float(v) for v in cube[-1].split()] == pytest.approx([1.0, 230 / 255, 150 / 255], abs=1e-3)    # white → gold
    plain = finish.lut("yantra", {"palette": 0.0}, size=3).splitlines()
    assert [float(v) for v in plain[2].split()] == pytest.approx([0.5, 0, 0], abs=1e-3)                 # untouched
    grey = [float(v) for v in finish.lut("yantra", {"mono": True}, size=3).splitlines()[2].split()]
    assert grey[0] == pytest.approx(grey[1], abs=0.02) and grey[1] == pytest.approx(grey[2], abs=0.03)    # no colour
    c = finish.chain("/x/grade.cube", {"grain": 12, "vignette": 0.5}, tween=3, fps=24, rife=False)
    assert c.startswith("lut3d=file='/x/grade.cube'") and "noise=alls=12" in c and "minterpolate=fps=72" in c
    assert "minterpolate" not in finish.chain("", {}, tween=3, rife=True)


def test_rife_makes_the_in_between_frames(tmp_path, monkeypatch):
    def run(cmd, **kw):
        out, n = cmd[cmd.index("-o") + 1], int(cmd[cmd.index("-n") + 1])
        for i in range(n):
            Image.new("RGB", (8, 8), (i, 0, 0)).save(os.path.join(out, f"{i + 1:08d}.jpg"))
        return type("R", (), {"returncode": 0})()
    frames = [ws._jpeg(Image.new("RGB", (8, 8))) for _ in range(5)]
    got = finish.tween(frames, 3, binary=str(tmp_path / "rife-ncnn-vulkan"), run=run)
    assert len(got) == (5 - 1) * 3 + 1
    assert finish.tween(frames, 1, binary="x", run=run) is None
    assert finish.tween(frames, 2, binary="x", run=lambda *a, **k: type("R", (), {"returncode": 1})()) is None
    monkeypatch.setattr(finish, "tween", lambda f, k: [f[0]] * ((len(f) - 1) * k + 1))
    s = {"v": 2, "look": "ink", "world": "ink"}
    out, fps, info = ws.finished(s, [Image.new("RGB", (8, 8))] * 5, str(tmp_path))
    assert len(out) == 9 and fps == 48 and "minterpolate" not in info["vf"] and "fps_out" not in info
    assert os.path.isfile(tmp_path / "grade.cube")


def test_rife_is_installed_into_the_state_folder_only(tmp_path):
    def fetch(url, path, files=("rife-ncnn-vulkan-20221029-macos/rife-ncnn-vulkan",)):
        with zipfile.ZipFile(path, "w") as z:
            for f in files:
                z.writestr(f, "#!/bin/sh\n")
    found = finish.install_rife(fetch=fetch)
    assert found.startswith(finish.tools_dir()) and finish.rife_binary() == found and os.access(found, os.X_OK)
    with pytest.raises(ValueError):
        finish.install_rife(fetch=lambda u, p: fetch(u, p, ("../evil",)))


# ---------- the menu bar says at once what was chosen ----------
def test_the_menu_bar_shows_stop_pause_and_start_at_once():
    st = {"service": 1, "mode": "stop", "worker": "running", "why": "working", "waiting": 2,
          "scene": {"title": "x", "progress": 0.4, "part": "act2", "nr": 4, "parts": 8}}
    m = ws.menu(st)
    assert m["title"] == "✺ ■" and m["lines"][0] == "■ Stopping …" and "Act 2" in m["lines"][2]
    assert ws.menu({**st, "worker": "none", "scene": None})["lines"][0].startswith("■ Stopped")
    m = ws.menu({**st, "mode": "pause", "worker": "frozen"})
    assert m["title"] == "✺ ⏸ 40%" and m["lines"][0].startswith("⏸ Paused")
    m = ws.menu({**st, "mode": "now", "worker": "running"})
    assert m["title"] == "✺ 40%" and m["lines"][0].startswith("▶ Started")
    assert ws.part_name("turn-act3") == "New look for act 3" and ws.part_name("faces") == "Faces"
    ws._write(ws._file("status.json"), {"service": 1, "updated": __import__("time").time(), "mode": "auto"})
    ws.set_mode("stop")                                                       # the service has not looked yet
    assert ws.status()["mode"] == "stop"


# ---------- the pod gets what the figures need ----------
def test_the_pod_gets_every_figures_faces_and_the_style(tmp_path):
    import subconscious_cloud as wc
    s = two_people(tmp_path)
    ws.add_style("gold", invented(tmp_path / "g.jpg", (200, 160, 0)))
    s["style"] = "gold"
    root = tmp_path / "pack"
    wc.Run("ti2v-5b", 1, pod=object(), remote=object()).private_files([s], str(root))
    cfg = root / "config" / "subconscious"
    assert set(json.load(open(cfg / "archetypes.json"))) == {"lantern-keeper", "glass-gardener"}
    assert len(os.listdir(cfg / "archetypes" / "glass-gardener" / "faces")) == 3
    assert os.path.isfile(cfg / "styles" / "gold.jpg")


# ---------- the owner's own rules ----------
def test_the_owners_own_rules_stay_in_the_config_folder_and_reach_every_reading(claude, tmp_path, capsys):  # noqa: F811
    assert it.own_rules() == "" and it.with_rules("SYS") == "SYS"
    f = tmp_path / "rules.md"
    f.write_text("An invented rule: every dream has a blue door.\n")
    assert ws.main(["rules", "set", "--file", str(f)]) == 0
    path = it.rules_path()
    assert path.startswith(os.environ["DREAM_CONFIG_DIR"]) and oct(os.stat(path).st_mode & 0o777) == "0o600"
    assert ws.main(["rules", "show"]) == 0 and "blue door" in capsys.readouterr().out
    assert it.with_rules("SYS").startswith("SYS") and it.with_rules("SYS").endswith("every dream has a blue door.")
    claude.fake.reply = answer(json.dumps({"title": "t", "meaning": "m", "look": "ink", "start": "s",
                                           "acts": [{"prompt": "a", "secs": 2.5, "look": "ink", "way": "motion",
                                                     "move": "", "into": "flow"}],
                                           "figures": [], "sign": "none", "style": "", "symbols": [], "feeling": ""}))
    ws.new_scene("a door", "ink", write=True, variants=1)
    assert "blue door" in json.dumps(claude.fake.calls[-1])
    assert ws.main(["rules", "clear"]) == 0 and not os.path.exists(path) and it.with_rules("SYS") == "SYS"
