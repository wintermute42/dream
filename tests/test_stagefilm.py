"""#381: a music video filmed from the stage (stagefilm.py) – the plan's files, the photos for the stage, filming
piece by piece with a stand-in for the Dream and the harness, joining with seams, the title. An invented song and
invented pictures only; no model, no browser."""
import json
import os
import shutil

import numpy as np
import pytest
from PIL import Image, ImageDraw, ImageFilter

import musicvideo as mv
import stagefilm as sf
import stageplan as sp
from test_stageplan import board, song

SMALL = (320, 180)
PICS = [{"file": "quay.jpg", "w": 400, "h": 300, "faces": [], "what": "an empty quay with coiled ropes", "mood": ""},
        {"file": "crew.jpg", "w": 400, "h": 300, "faces": [[0.55, 0.3, 0.65, 0.45], [0.7, 0.32, 0.8, 0.47]], "what": "three sailors at a table", "mood": ""},
        {"file": "tower.jpg", "w": 300, "h": 400, "faces": [], "what": "a white lighthouse", "mood": ""},
        {"file": "deck.jpg", "w": 400, "h": 300, "faces": [], "what": "a wooden deck with a brass bell", "mood": ""}]


def scene(seed: int, size=SMALL, n=40) -> Image.Image:
    """An invented picture with enough in it to tell where it lies: coloured discs on a dark ground."""
    r = np.random.default_rng(seed)
    img = Image.new("RGB", size, (30, 20, 60))
    d = ImageDraw.Draw(img)
    for _ in range(n):
        x, y, s = r.integers(0, size[0]), r.integers(0, size[1]), r.integers(size[1] // 40, size[1] // 6)
        d.ellipse([x - s, y - s, x + s, y + s], fill=tuple(int(v) for v in r.integers(0, 255, 3)))
    return img.filter(ImageFilter.GaussianBlur(1))


@pytest.fixture
def video(tmp_path, monkeypatch):
    """A video's folder with an invented song's analysis, a storyboard and four invented pictures."""
    P = mv.project(str(tmp_path))
    for d in ("music", "pictures", "work", "out"):
        os.makedirs(P[d], exist_ok=True)
    for k, p in enumerate(PICS):
        scene(10 + k, (p["w"], p["h"])).save(os.path.join(P["pictures"], p["file"]), quality=92)
    mv._save(mv.work(P, "analysis.json"), song())
    mv._save(mv.work(P, "pictures.json"), PICS)
    mv._save(mv.work(P, "story.json"), board())
    open(os.path.join(P["music"], "track.mp3"), "w").close()
    monkeypatch.setattr(sf, "SIZE", SMALL)
    return P


def planned(P, brief=None, target=None):
    if brief is not None:
        mv._save(os.path.join(P["root"], "stage.json"), brief)
    made, bad = sf.plan(P, song(), board(), PICS, target)
    assert bad == []
    return made


class FakeDream:
    """The Dream that is filmed, as far as the film needs it: it was started and stopped."""
    log = []

    def __init__(self, P, port):
        self.port = port

    def __enter__(self):
        FakeDream.log.append(("start", self.port))
        return self

    def __exit__(self, *exc):
        FakeDream.log.append(("stop", self.port))


@pytest.fixture
def slow(monkeypatch):
    """Two frames a second: the stand-in writes every frame of a piece."""
    monkeypatch.setattr(sf, "FPS", 2)


def runner(calls, code=0, missing=0, colour=None):
    """The harness's stand-in: it writes the frames its call asks for (a flat colour per run, the frame number in red)."""
    def run(cmd, env, log):
        arg = lambda k: cmd[cmd.index(k) + 1]
        calls.append({"cmd": cmd, "port": env["PORT"], "from": float(arg("--from")), "to": float(arg("--to"))})
        n = round((float(arg("--to")) - float(arg("--from"))) * int(arg("--fps"))) - missing
        tone = colour or (40 * len(calls) % 255, 90, 160)
        for k in range(n):
            Image.new("RGB", SMALL, (k % 256, tone[1], tone[2])).save(os.path.join(arg("--out"), f"f{k:06d}.jpg"), quality=70)
        return code
    return run


OPTS = {"playwright": "/somewhere/playwright", "port": 7999, "busy": []}


# ---------- the plan's files ----------
def test_the_plan_is_written_with_its_pieces_and_only_when_it_passes_the_gate(video):
    made = planned(video, {"look": "ink and gold leaf", "section_s": 30})
    assert sf._load(sf.stage(video, "plan.json")) == made["plan"] and made["pieces"] == sp.sections(made)
    assert [tuple(x) for x in sf._load(sf.stage(video, "pieces.json"))] == made["pieces"]
    assert sf._load(sf.stage(video, "sides.json")) == [{"file": "tower.jpg", "words": "the same place continued beside it, plants, lights and sky, nobody there, ink and gold leaf"}]
    assert "PHOTO crew.jpg (faces)" in open(sf.stage(video, "plan.txt")).read()
    code = sf.plan_code(video)
    mv._save(os.path.join(video["root"], "stage.json"), {"motifs": {"52": "A crowd of sailors cheering"}})
    made, bad = sf.plan(video, song(), board(), PICS)
    assert len(bad) == 2 and "a person in the motif" in bad[0] and sf.plan_code(video) == code      # (the old plan stays)


def test_pieces_chosen_by_hand_stay_while_they_fit_and_must_not_end_in_a_photo(video):
    made = planned(video)
    crew = next(p for p in made["parts"] if p["shot"].get("photo") == "crew.jpg")["at"]
    mv._save(sf.stage(video, "pieces.json"), [[0, 44.0], [44.0, 144.0]])
    assert sf.plan(video, song(), board(), PICS)[0]["pieces"] == [(0, 44.0), (44.0, 144.0)]
    mv._save(sf.stage(video, "pieces.json"), [[0, crew + 2], [crew + 2, 144.0]])
    assert any("ends while a photo is in the picture" in b for b in sf.plan(video, song(), board(), PICS)[1])
    mv._save(sf.stage(video, "pieces.json"), [[0, 44.0], [44.0, 100.0]])                            # (of another song: laid anew)
    assert sf.plan(video, song(), board(), PICS)[0]["pieces"] == sp.sections(made)
    assert sf.plan(video, song(), board(), PICS, 500)[0]["pieces"] == [(0.0, 144.0)]


def test_a_picture_the_brief_names_beside_a_photo_must_be_there(video):
    mv._save(os.path.join(video["root"], "stage.json"), {"photos": {"quay": {"steps": [[0.5, "quay-b.jpg"]]}}})
    assert sf.plan(video, song(), board(), PICS)[1] == ["photos/quay-b.jpg is not in the stage folder (stage.json: steps)"]
    os.makedirs(sf.stage(video, "photos"), exist_ok=True)
    scene(3).save(sf.stage(video, "photos", "quay-b.jpg"))
    assert sf.plan(video, song(), board(), PICS)[1] == []


# ---------- the photos as the stage gets them ----------
def test_an_upright_photo_stands_whole_between_painted_sides_and_a_wide_one_is_framed_around_its_faces(video):
    made = planned(video)
    assert sf.prepare_photos(video, made, PICS, mv.open_picture) == ["tower.jpg"]
    tower = Image.open(sf.stage(video, "photos", "tower.jpg"))
    assert tower.width == tower.height == 300                                   # until its sides are painted: a square of it
    crew = Image.open(sf.stage(video, "photos", "crew.jpg"))
    assert abs(crew.width / crew.height - 16 / 9) < 0.02 and crew.width < 400    # the wide frame around the faces
    assert Image.open(sf.stage(video, "photos", "quay.jpg")).size == (400, 300)
    asked = []

    def paint(img, words, words2, zero, seed, seed2, strength):
        asked.append((img.size, words, strength, seed))
        return Image.new("RGB", img.size, (200, 30, 30))
    assert sf.paint_sides(video, PICS, mv.open_picture, paint) == 1
    assert [a[0] for a in asked] == [sf.PHOTO["side_paint"]] * 2 and asked[0][2] == 0.8 and asked[0][3] + 1 == asked[1][3]
    assert sf.paint_sides(video, PICS, mv.open_picture, paint) == 0 and len(asked) == 2           # painted once
    assert sf.prepare_photos(video, made, PICS, mv.open_picture) == []
    wide = Image.open(sf.stage(video, "photos", "tower.jpg")).convert("RGB")
    assert abs(wide.width / wide.height - 16 / 9) < 0.01
    red = lambda x: wide.getpixel((x, wide.height // 2))
    assert red(10)[0] > 150 and red(wide.width - 10)[0] > 150 and red(wide.width // 2) != red(10)   # sides painted, the photo in the middle
    planned(video, {"photos": {"tower": {"sides": "cliffs and sea birds, nobody there", "bold_sides": True}}})
    assert sf.paint_sides(video, PICS, mv.open_picture, paint) == 1 and asked[-1][1:3] == ("cliffs and sea birds, nobody there", 0.93)
    assert sf.paint_sides(video, PICS, mv.open_picture, paint, again=True) == 1


# ---------- filming ----------
def test_the_dream_that_is_filmed_has_folders_of_its_own_inside_the_videos_folder(video):
    env = sf.sandbox_env(video, 7999)
    for k in ("DREAM_STATE_DIR", "DREAM_CONFIG_DIR", "DREAM_SAVE_DIR", "DREAM_ENV", "DREAM_KEEP_FACES"):
        assert env[k].startswith(video["work"] + os.sep)
    assert (env["PORT"], env["DREAM_HTTPS_PORT"], env["DREAM_SENSOR_PORT"], env["DREAM_AIMASK"], env["DREAM_RECEIVER"]) == ("7999", "7599", "7299", "0", "off")
    assert env["DREAM_KEEP_FACES"] == sf.stage(video, "faces.json")              # beside the plan: the harness writes it there


def test_the_harness_is_called_with_the_plan_and_the_proven_settings(video):
    planned(video)
    cmd = sf.harness(video, "song.mp3", 44.0, 67.5, "/out", {**OPTS, "level": 0.7})
    arg = lambda k: cmd[cmd.index(k) + 1]
    assert cmd[:3] == ["node", os.path.join(os.path.dirname(sf.__file__), "scripts", "slow_stage.cjs"), "/somewhere/playwright"]
    assert (arg("--from"), arg("--to"), arg("--fps"), arg("--plan")) == ("44", "67.5", "30", sf.stage(video, "plan.json"))
    assert "auto_level=0.7" in arg("--set") and "auto=1" in arg("--set") and "inspire=" in arg("--reset") and "depth_light<=0.3" in arg("--pin")
    assert "dreamTrial" in open(arg("--eval")).read() and os.path.dirname(arg("--eval")) == os.path.dirname(arg("--plan"))


def test_the_song_is_filmed_piece_by_piece_and_a_finished_piece_is_skipped(video, slow):
    made = planned(video, {"section_s": 30})
    names = [sp.name_of(k, a, b) for k, (a, b) in enumerate(made["pieces"])]
    calls, said = [], []
    FakeDream.log = []
    done = sf.film(video, "song.mp3", made, OPTS, run=runner(calls), sandbox=FakeDream, say=lambda *a: said.append(a))
    assert done == names and FakeDream.log == [("start", 7999), ("stop", 7999)] and [c["port"] for c in calls] == ["7999"] * len(names)
    assert [(c["from"], c["to"]) for c in calls] == [(a, min(144.0, b + sf.TAIL_S)) for a, b in made["pieces"]]
    take = sf.take_of(sf.stage(video, "takes", names[1]))
    assert take == {"from": 44.0, "to": made["pieces"][1][1] + 1.5, "fps": 2, "frames": round((take["to"] - 44.0) * 2), "plan": sf.plan_code(video)}
    assert sf._load(sf.stage(video, "faces.json")) == {"amt": 0} and said[0] == ("film", names[0])
    assert sf.film(video, "song.mp3", made, OPTS, run=runner(calls), sandbox=FakeDream) == [] and len(FakeDream.log) == 2   # nothing to do: no Dream started
    shutil.rmtree(sf.stage(video, "takes", names[2]))
    assert sf.film(video, "song.mp3", made, OPTS, run=runner(calls), sandbox=FakeDream) == [names[2]]


def test_a_piece_filmed_again_keeps_the_earlier_take_as_a_round(video, slow):
    made = planned(video, {"section_s": 30})
    names = [sp.name_of(k, a, b) for k, (a, b) in enumerate(made["pieces"])]
    calls = []
    sf.film(video, "song.mp3", made, OPTS, run=runner(calls), sandbox=FakeDream)
    assert sf.film(video, "song.mp3", made, OPTS, only=["s01"], again=True, run=runner(calls), sandbox=FakeDream) == [names[1]]
    assert sf.take_of(sf.stage(video, "rounds", "r1", names[1])) and sf.take_of(sf.stage(video, "takes", names[1]))
    sf.film(video, "song.mp3", made, OPTS, only=[names[1], "s02"], again=True, run=runner(calls), sandbox=FakeDream)
    assert sorted(os.listdir(sf.stage(video, "rounds", "r2"))) == names[1:3] and len(calls) == len(names) + 3
    with pytest.raises(RuntimeError, match="no such piece: s09"):
        sf.film(video, "song.mp3", made, OPTS, only=["s09"], run=runner(calls), sandbox=FakeDream)


def test_a_run_that_did_not_end_well_or_lacks_frames_is_no_take(video, slow):
    made = planned(video, {"section_s": 30})
    name = sp.name_of(0, *made["pieces"][0])
    with pytest.raises(RuntimeError, match="the run ended with 3"):          # the harness stopped: no control line
        sf.film(video, "song.mp3", made, OPTS, run=runner([], code=3), sandbox=FakeDream)
    assert sf.take_of(sf.stage(video, "takes", name)) is None and FakeDream.log[-1][0] == "stop"
    with pytest.raises(RuntimeError, match="s00_000_044: the run ended with 0, 86 of 91 frames"):   # (what the broken run left does not count)
        sf.film(video, "song.mp3", made, OPTS, run=runner([], missing=5), sandbox=FakeDream)
    assert sf.film(video, "song.mp3", made, OPTS, only=["s00"], run=runner([]), sandbox=FakeDream) == [name]   # it goes on where it stopped


def test_nothing_is_filmed_while_another_dream_paints_or_the_stop_file_is_there(video, monkeypatch, slow):
    made = planned(video, {"section_s": 500})
    busy, slept, said = [True, True, False], [], []
    monkeypatch.setattr(sf, "listening", lambda port: busy.pop(0) if busy else False)
    sf.film(video, "song.mp3", made, {**OPTS, "busy": [7860]}, run=runner([]), sandbox=FakeDream, sleep=slept.append, say=lambda *a: said.append(a[0]))
    assert slept == [30, 30] and said == ["wait", "wait", "film"]
    open(sf.stage(video, "STOP"), "w").close()

    def wake(s):
        slept.append(s)
        os.remove(sf.stage(video, "STOP"))
    sf.film(video, "song.mp3", made, OPTS, only=["s00"], again=True, run=runner([]), sandbox=FakeDream, sleep=wake)
    assert slept == [30, 30, 30]


def test_playwright_is_found_as_given_or_from_the_environment(monkeypatch):
    monkeypatch.setenv("DREAM_PLAYWRIGHT", "/env/playwright")
    assert sf.playwright_of("/given") == "/given" and sf.playwright_of() == "/env/playwright"
    monkeypatch.delenv("DREAM_PLAYWRIGHT")
    monkeypatch.setattr(sf.subprocess, "run", lambda *a, **k: (_ for _ in ()).throw(OSError()))
    with pytest.raises(RuntimeError, match="Playwright was not found"):
        sf.playwright_of()


# ---------- joining ----------
def take(P, where, a, b, colour=None, pictures=None):
    """A finished take of flat frames (or of the pictures given, one per frame)."""
    folder = sf.stage(P, where)
    os.makedirs(folder, exist_ok=True)
    n = round((b - a) * sf.FPS)
    for k in range(n):
        (pictures(k) if pictures else Image.new("RGB", SMALL, colour)).save(os.path.join(folder, f"f{k:06d}.jpg"), quality=90)
    mv._save(os.path.join(folder, "take.json"), {"from": a, "to": b, "fps": sf.FPS, "frames": n, "plan": "x"})
    return folder


def test_the_video_is_joined_of_its_takes_each_from_its_own_seam(video):
    take(video, "takes/s00_000_002", 0, 3.5, (200, 0, 0))
    take(video, "takes/s01_002_004", 2, 4, (0, 200, 0))
    take(video, "rounds/r1/s01_002_004", 2, 4, (0, 0, 200))
    pieces = sf.pieces_of(video)
    assert [(os.path.basename(p["dir"]), p["seam"]) for p in pieces] == [("s00_000_002", 0), ("s01_002_004", 2)]
    reel = sf.Joined(pieces)
    red = lambda n: reel.frame(n).getpixel((5, 5))
    assert reel.total == 120 and red(30)[0] > 180 and red(59)[0] > 180 and red(100)[1] > 180
    mid = red(75)                                             # half a second into the seam: both
    assert 60 < mid[0] < 140 and 60 < mid[1] < 140
    mixed = sf.pieces_of(video, ["takes/s00_000_002", "rounds/r1/s01_002_004 2", "takes/s01_002_004 3   # the newer take from here", ""])
    reel = sf.Joined(mixed)
    assert reel.frame(85).getpixel((5, 5))[2] > 180 and reel.frame(119).getpixel((5, 5))[1] > 180
    with pytest.raises(RuntimeError, match="nothing is filmed between"):
        sf.pieces_of(video, ["takes/s00_000_002", "takes/s01_002_004 3.8"])
    with pytest.raises(RuntimeError, match="no finished take"):
        sf.pieces_of(video, ["takes/s07_none"])
    os.remove(os.path.join(sf.stage(video, "takes/s01_002_004"), "f000059.jpg"))
    assert [os.path.basename(p["dir"]) for p in sf.pieces_of(video)] == ["s00_000_002"]              # (an incomplete one is none)


def test_two_takes_of_one_photo_are_laid_onto_each_other_at_their_seam(video, monkeypatch):
    size = (640, 360)
    monkeypatch.setattr(sf, "SIZE", size)
    photo = scene(7, size, 60)
    moved = sf.warp(photo, 1.04, 1.5, 22, -9)                # the same picture, framed a little differently by the second take
    fit = sf.similar(photo, moved)
    assert fit and abs(fit[0] - 1 / 1.04) < 0.012 and abs(fit[1] + 1.5) < 0.4
    take(video, "takes/s00_000_002", 0, 3.5, pictures=lambda k: photo)
    take(video, "takes/s01_002_004", 2, 4, pictures=lambda k: moved)
    pieces = sf.pieces_of(video)
    plain, laid = sf.Joined(pieces, size=size), sf.Joined(pieces, guarded=[(1.0, 5.0)], size=size)
    assert plain.fit(1) is None and laid.fit(1) is not None

    def doubled(reel):
        """How far the frame half-way through the seam is from the picture itself half-way between the framings."""
        want = sf.warp(photo, 1.04 ** 0.5, 0.75, 11, -4.5)
        a, b = np.asarray(reel.frame(75), np.float32), np.asarray(want, np.float32)
        return float(np.abs(a - b)[40:-40, 60:-60].mean())
    assert doubled(laid) < doubled(plain) * 0.5
    other = take(video, "takes/s01_002_004", 2, 4, pictures=lambda k: scene(8 + k % 3, size, 60))
    assert sf.Joined(sf.pieces_of(video), guarded=[(1.0, 5.0)], size=size).fit(1) is None and other


def test_the_fit_follows_both_cameras_along_the_seam_and_refuses_looks_that_jump():
    looks = [(u, 0.95 + 0.05 * u, 1.5 - 3 * u, 0.04 + 0.01 * u, -0.02) for u in (0, 0.25, 0.5, 0.75, 1)]
    way = sf.fit_along(looks)
    got = sf.fit_at(way, 0.6)
    assert abs(got[0] - 0.98) < 0.002 and abs(got[1] + 0.3) < 0.05 and abs(got[2] - 0.046) < 0.001 and got[3] == -0.02
    assert sf.fit_along(looks[:2]) is None                                        # too few looks found the photo
    jump = looks[:2] + [(0.5, 1.08, -3.5, -0.2, 0.1)] + looks[3:]
    assert sf.fit_along(jump) is None


def test_the_title_runs_other_pictures_of_the_video_inside_its_letters(video):
    inside = Image.new("RGB", SMALL, (250, 40, 40))
    title = sf.Title({"lines": ["PAPER", "HARBOUR"], "from": 1.0, "to": 5.0, "inside": [60.0, 90.0]}, lambda t: inside, SMALL)
    base = Image.new("RGB", SMALL, (40, 90, 200))
    assert title.frame(0.5, base) is base and title.frame(5.0, base) is base
    box = title.mask.getbbox()
    assert box[2] - box[0] > SMALL[0] * 0.7 and box[3] - box[1] < SMALL[1] * 0.85 and abs((box[0] + box[2]) / 2 - SMALL[0] / 2) < 3
    shown = np.asarray(title.frame(3.0, base), np.int16)
    letters = np.asarray(title.mask) > 250
    far = np.zeros_like(letters)
    far[:6, :] = True
    assert shown[letters][:, 0].mean() > 200 and shown[letters][:, 2].mean() < 90          # the other picture inside the letters
    assert shown[far][:, 2].mean() < 200 * 0.5                                           # the picture around them dimmed
    early = np.asarray(title.frame(1.2, base), np.int16)
    assert early[letters][:, 0].mean() < shown[letters][:, 0].mean() - 60                # they come softly
    assert sf.Title({"lines": ["A"]}, lambda t: None, SMALL).frame(3.0, base).size == SMALL   # (no pictures to run: its own)
    with pytest.raises(ValueError):
        sf.title_mask([" "], SMALL)
    made = planned(video)
    times = sf.title_times(made)
    photos = [(p["at"] - 4, p["at"] + p["s"] + 4) for p in made["parts"] if p["shot"]["kind"] == "photo"]
    assert len(times) == 4 and times == sorted(times) and all(t > 20 for t in times)
    assert all(not c.get("photo") for c in made["plan"]["chapters"] if c["shows"] + 2 in times) and photos


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg is not installed")
def test_the_joined_video_its_phone_copy_and_its_sheet(video):
    import subprocess
    song_file = os.path.join(video["music"], "tone.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=frequency=220:duration=6", song_file], check=True)
    take(video, "takes/s00_000_003", 0, 4.5, pictures=lambda k: scene(k // 30, SMALL))
    take(video, "takes/s01_003_006", 3, 6, pictures=lambda k: scene(9, SMALL))
    made = planned(video, {"title": {"lines": ["PAPER", "HARBOUR"], "from": 0.2, "to": 2.0, "inside": [4.0]}})
    made["end"] = 6.0
    got = sf.join(video, song_file, made, sf.pieces_of(video), "paper", phone_mb=0.2)
    probe = lambda f, what: subprocess.run(["ffprobe", "-v", "error", "-show_entries", what, "-of", "csv=p=0", f], capture_output=True, text=True).stdout
    assert got["seconds"] == 6.0 and abs(float(probe(got["video"], "format=duration")) - 6.0) < 0.2
    assert "h264" in probe(got["video"], "stream=codec_name") and "aac" in probe(got["video"], "stream=codec_name")
    assert os.path.getsize(got["phone"]) <= 0.2 * 1048576 and got["aligned"] == []
    assert Image.open(got["sheet"]).size == (8 * 240, 135)
    plain = sf.join(video, song_file, made, sf.pieces_of(video), "plain", title=False, phone_mb=0, first_s=3.0, last_s=5.0)
    assert plain["phone"] is None and plain["seconds"] == 2.0


# ---------- the commands ----------
def test_a_list_of_pictures_without_faces_gets_those_the_keeper_finds(video):
    bare = [{**p, "faces": []} for p in PICS]
    seen = []

    def find(img):
        seen.append(img.size)
        return [(0.5, 0.25, 0.625, 0.5)] if img.size == (400, 300) and len(seen) == 2 else []
    got = sf.with_faces(video, bare, mv.open_picture, find)
    assert [bool(p["faces"]) for p in got] == [False, True, False, False] and got[1]["faces"] == [[0.5, 0.25, 0.625, 0.5]]
    assert len(seen) == 4 and bare[1]["faces"] == []                                    # (the list given stays as it was)
    assert sf.with_faces(video, PICS[1:2], mv.open_picture, lambda img: 1 / 0)[0] is PICS[1]   # a face listed: nobody looks again
    gone = [{**bare[0], "file": "lost.jpg"}]
    assert sf.with_faces(video, gone, mv.open_picture, find) == gone


def test_a_plan_with_people_in_a_photo_counts_on_the_keeper(video):
    assert sf.keeps(planned(video))
    made, bad = sf.plan(video, song(), board(), [{**p, "faces": []} for p in PICS])
    assert bad == [] and not sf.keeps(made)


def test_the_commands_of_the_stages_way(video, monkeypatch, capsys, slow):
    root = video["root"]
    monkeypatch.setattr(mv.facekeep, "there", lambda: True)
    assert mv.main(["stage-plan", "--dir", root, "--pieces", "30"]) == 0
    said = capsys.readouterr().out
    assert "PHOTO crew.jpg (faces)" in said and "s00_000_044" in said and "1 upright photos have no painted sides yet (stage-sides): tower.jpg" in said
    assert os.path.isfile(sf.stage(video, "photos", "crew.jpg"))
    mv._save(os.path.join(root, "stage.json"), {"motifs": {"52": "A crowd of sailors cheering"}, "zoom": 1})
    assert mv.main(["stage-plan", "--dir", root]) == 1
    said = capsys.readouterr().out
    assert "✗ a person in the motif at 106 s (crowd)" in said and "'zoom' is not known" in said and "Nothing was written" in said
    os.remove(os.path.join(root, "stage.json"))
    calls = []
    monkeypatch.setattr(sf, "_run", runner(calls))
    monkeypatch.setattr(sf, "Sandbox", FakeDream)
    monkeypatch.setattr(sf.film, "__defaults__", (None, False, sf._run, FakeDream, lambda s: None, None))
    monkeypatch.setattr(sf.probe, "__defaults__", (sf._run, FakeDream, None))
    assert mv.main(["stage-film", "--dir", root, "--playwright", "/pw", "--busy", "", "--only", "s00", "--port", "7999"]) == 0
    assert "1 pieces filmed now, 1 of 4 are there." in capsys.readouterr().out and calls[0]["cmd"][2] == "/pw"
    monkeypatch.setattr(sf, "_run", runner(calls, code=3))
    monkeypatch.setattr(sf.film, "__defaults__", (None, False, sf._run, FakeDream, lambda s: None, None))
    assert mv.main(["stage-film", "--dir", root, "--playwright", "/pw", "--busy", ""]) == 1 and "the run ended with 3" in capsys.readouterr().out
    n = len(calls)
    monkeypatch.setattr(mv.facekeep, "there", lambda: False)          # nobody could be kept here: nothing is filmed
    assert mv.main(["stage-probe", "--dir", root, "--playwright", "/pw", "--busy", ""]) == 1
    assert "Apple's Vision is not here" in capsys.readouterr().out and len(calls) == n
    mv._save(mv.work(video, "pictures.json"), [{**p, "faces": []} for p in PICS])
    assert mv.main(["stage-plan", "--dir", root]) == 0 and "! No photo is known to show people" in capsys.readouterr().out
    mv._save(mv.work(video, "pictures.json"), PICS)
    with pytest.raises(SystemExit, match="is no finished take"):
        open(os.path.join(root, "takes.txt"), "w").write("takes/s05_none\n")
        mv.main(["stage-join", "--dir", root, "--takes", os.path.join(root, "takes.txt")])
