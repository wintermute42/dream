"""#342 A style LoRA of one's own: the pictures drawn from a (painted) film, the set, the review page, the captions, the
training on a fake pod (no GPU, no money), the LoRA put among the owner's own, sample pictures with a stand-in painter.
Every picture and film here is painted by the tests – nothing real."""
import json
import os
import shutil
import threading
import urllib.error
import urllib.request

import film_sim
import pytest
from PIL import Image
from test_subconscious_cloud import Clock, FakePod

import filmframes as ff
import lorafit
import loratrain as lt
import styleloras as sl
import subconscious as ws
import subconscious_cloud as sc

ffmpeg = pytest.mark.skipif(not ff.have_ffmpeg(), reason="ffmpeg is not installed")


def crop(im):
    return im.crop((0, film_sim.BAR, im.size[0], im.size[1] - film_sim.BAR))


# ---------- judging pictures ----------
def test_black_fades_and_blur_are_told_apart():
    assert ff.dark_or_flat(ff.luma(Image.new("RGB", (640, 360), (8, 8, 8)))) == "black"
    assert ff.dark_or_flat(ff.luma(Image.new("RGB", (640, 360), (120, 110, 100)))) == "flat"
    shot = crop(film_sim.shot_picture(3, 0))
    assert ff.dark_or_flat(ff.luma(shot)) == ""
    blurred = crop(film_sim.shot_picture(3, 0, blur=12, logo=False))
    assert ff.sharpness(ff.luma(blurred)) < ff.sharpness(ff.luma(shot)) / 2
    assert ff.sharpness(ff.luma(Image.new("RGB", (640, 360), (90, 90, 90)))) < ff.BLUR_MIN


def test_subtitles_are_found_and_plain_shots_are_not():
    assert ff.subtitled(crop(film_sim.shot_picture(6, 0.5, subtitle=True)))
    assert not any(ff.subtitled(crop(film_sim.shot_picture(k, 0.5))) for k in range(20))


def test_the_same_shot_twice_is_a_double_another_shot_is_not():
    a, b, c = (ff.dhash(crop(film_sim.shot_picture(k, t))) for k, t in ((4, 0), (4, 0.25), (9, 0)))
    assert ff.hamming(a, b) <= ff.DOUBLE < ff.hamming(a, c)


def test_black_bars_and_a_logo_are_cut_off_for_all_pictures_alike():
    lums = [ff.luma(film_sim.shot_picture(k, 0)) for k in range(14)]
    top, bottom, left, right = ff.bars(lums)
    assert 0.1 < top < 0.16 and 0.1 < bottom < 0.16 and left == right == 0
    assert ff.bars([ff.luma(Image.new("RGB", (640, 360), (5, 5, 5)))] * 3) == (0, 0, 0, 0)   # a dark film, not bars
    inner = [ff.luma(crop(film_sim.shot_picture(k, 0)), ff.LOGO_WORK) for k in range(14)]
    mark = ff.logo(inner)
    assert mark and mark[0] > 0.8 and mark[3] < 0.2                     # top right
    plain = [ff.luma(crop(film_sim.shot_picture(k, 0, logo=False)), ff.LOGO_WORK) for k in range(14)]
    assert ff.logo(plain) is None and ff.logo(inner[:5]) is None        # too few pictures to tell
    box = ff.crop_box((1920, 1080), (top, bottom, 0, 0), mark)
    assert box[1] >= film_sim.BAR and box[3] <= 1080 - film_sim.BAR
    assert box[2] <= 1920 - 200 and box[0] == 0                         # the logo's side band is cut, not the top
    assert ff.big_enough((box[2] - box[0], box[3] - box[1]))


def test_size_and_spacing():
    assert ff.big_enough((1280, 720)) and not ff.big_enough((1280, 534)) and not ff.big_enough((3000, 500))
    assert ff.every_s(60) == 1.0 and ff.every_s(2 * 3600) == 12.0


def test_the_most_different_pictures_are_chosen_first():
    feats = [[0, 0], [0.1, 0], [5, 5], [0, 0.1], [5, 4.9], [-5, 5]]
    import numpy as np
    order = ff.diverse([np.array(f, dtype=float) for f in feats], 3)
    assert order[0] == 0 and set(order) == {0, 2, 5}
    assert ff.diverse([], 3) == []


@ffmpeg
def test_a_film_gives_its_best_pictures_and_leaves_the_rest(tmp_path):
    film = str(tmp_path / "film.mp4")
    info = film_sim.make_film(film, shots=20, secs_per_shot=2.0, fps=3)
    res = ff.from_film(film, str(tmp_path / "out"), target=20)
    good = info["shots"] - len(info["subtitled"] | info["black"] | info["blurred"])
    assert len(res["keep"]) == good                       # one picture of every good shot
    assert res["why"]["subtitles"] >= 3 and res["why"]["black"] >= 1 and res["why"]["double"] > 0
    assert res["logo"] and res["bars"][0] > 0.1 and res["size"][1] < 1080 - 2 * film_sim.BAR + 10
    for f in res["keep"]:
        with Image.open(tmp_path / "out" / "pictures" / f) as im:
            assert list(im.size) == res["size"] and not ff.subtitled(im)
            assert ff.dark_or_flat(ff.luma(im)) == ""
    assert not [f for f in os.listdir(tmp_path) if f.startswith("dream-frames")]   # the candidates are gone


@ffmpeg
def test_one_scene_of_a_film_only(tmp_path):
    film = str(tmp_path / "film.mp4")
    film_sim.make_film(film, shots=8, secs_per_shot=2.0, fps=2)
    cands = ff.extract(film, str(tmp_path / "c"), start=4.0, end=8.0)
    assert 2 <= len(cands) <= 8
    with pytest.raises(ValueError):
        ff.extract(film, str(tmp_path / "d"), start=8.0, end=4.0)


# ---------- the set ----------
def pictures(tmp_path, n, size=(1280, 720)):
    out = []
    for k in range(n):
        p = tmp_path / f"own-{k}.jpg"
        im = film_sim.shot_picture(100 + k, 0, size=size, bars=False, logo=False)
        exif = Image.Exif()
        exif[0x010F] = "a camera maker"
        im.save(p, "JPEG", exif=exif.tobytes())
        out.append(str(p))
    return out


def test_pictures_of_ones_own_go_in_without_exif_too_small_ones_stay_out(tmp_path):
    files = pictures(tmp_path, 3) + pictures(tmp_path / "..", 0)
    small = tmp_path / "small.jpg"
    Image.new("RGB", (640, 480), (90, 30, 30)).save(small)
    (tmp_path / "broken.jpg").write_bytes(b"no picture")
    r = lt.add_pictures("Copper-tide", files + [str(small), str(tmp_path / "broken.jpg")])
    assert r == {"added": 3, "small": 1, "bad": 1}
    s = lt.load("copper-tide")
    assert s["trigger"] == "coppertide_style" and len(lt.chosen(s)) == 3
    for p in s["pictures"]:
        with Image.open(os.path.join(lt.set_dir("copper-tide"), p["file"])) as im:
            assert not im.getexif()
    assert lt.set_dir("x").startswith(os.environ["DREAM_CONFIG_DIR"])
    with pytest.raises(ValueError):
        lt.set_dir("../escape")


def test_the_review_keeps_only_the_sets_own_files():
    s = {"name": "x", "trigger": "x_style", "pictures": [{"file": "pictures/a.jpg", "on": True, "caption": ""},
                                                         {"file": "spare/b.jpg", "on": False, "caption": ""}]}
    s = lt.apply_review(s, {"on": ["spare/b.jpg", "../../etc/passwd"], "captions": {"pictures/a.jpg": " a hill ",
                                                                                     "spare/b.jpg": "a boat"},
                            "looks": "soft copper light"})
    assert [p["on"] for p in s["pictures"]] == [False, True] and s["pictures"][0]["caption"] == "a hill"
    assert lt.train_items(s) == [{"file": "spare/b.jpg", "caption": "x_style, a boat"}] and s["looks"] == "soft copper light"


def test_the_review_page_is_this_macs_with_a_key_and_saves_the_choice(tmp_path):
    lt.add_pictures("glass", pictures(tmp_path, 2))
    httpd, url, done = lt.server("glass")
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    try:
        assert url.startswith("http://127.0.0.1:")
        base, key = url.split("/?k=")
        page = urllib.request.urlopen(url).read().decode()
        assert "pictures/p0001.jpg" in page and "glass" in page
        assert urllib.request.urlopen(f"{base}/pic/pictures/p0001.jpg?k={key}").read()[:2] == b"\xff\xd8"
        for bad in (f"{base}/?k=wrong", f"{base}/pic/..%2Fset.json?k={key}", f"{base}/pic/pictures/p0009.jpg?k={key}"):
            with pytest.raises(urllib.error.HTTPError):
                urllib.request.urlopen(bad)
        body = json.dumps({"on": ["pictures/p0002.jpg"], "captions": {"pictures/p0002.jpg": "a bridge"}}).encode()
        with pytest.raises(urllib.error.HTTPError):
            urllib.request.urlopen(urllib.request.Request(f"{base}/save?k=wrong", data=body, method="POST"))
        assert not done.is_set()
        urllib.request.urlopen(urllib.request.Request(f"{base}/save?k={key}", data=body, method="POST"))
        assert done.wait(2)
    finally:
        httpd.shutdown()
        httpd.server_close()
    s = lt.load("glass")
    assert [p["on"] for p in s["pictures"]] == [False, True] and s["pictures"][1]["caption"] == "a bridge"


def test_claude_writes_what_the_pictures_show_in_small_pictures(tmp_path):
    lt.add_pictures("glass", pictures(tmp_path, 8))
    asked, local = [], []

    def ask(what, tier, system, content, **kw):
        pics = [c for c in content if isinstance(c, bytes)]
        asked.append(pics)
        for b in pics:
            import io
            assert max(Image.open(io.BytesIO(b)).size) <= 512
        return {"data": {"captions": [f"a hill number {i}" for i in range(len(pics))], "looks": "glassy soft light"}}
    r = lt.caption("glass", ask=ask, local=lambda b: local.append(b) or "")
    assert r == {"captions": 8, "of": 8, "local": 0} and [len(a) for a in asked] == [6, 2] and not local
    s = lt.load("glass")
    assert s["looks"] == "glassy soft light" and lt.train_items(s)[0]["caption"] == "glass_style, a hill number 0"
    assert lt.caption("glass", ask=ask)["of"] == 0                        # nothing left without one
    r = lt.caption("glass", ask=lambda *a, **k: None, local=lambda b: "", again=True)   # neither: they stay as they were
    assert r == {"captions": 0, "of": 8, "local": 0} and lt.load("glass")["pictures"][0]["caption"] == "a hill number 0"


def test_where_claude_gives_none_or_declines_the_picture_model_on_this_mac_describes(tmp_path):
    lt.add_pictures("glass", pictures(tmp_path, 3))
    local = []

    def ask(*a, **k):                                   # one refused in words, one empty, one fine
        return {"data": {"captions": ["I'm sorry, I can't describe this picture.", "", "a tower in fog"], "looks": ""}}
    r = lt.caption("glass", ask=ask, local=lambda b: local.append(b) or "a quiet harbour at dawn")
    assert r == {"captions": 3, "of": 3, "local": 2} and len(local) == 2
    assert [p["caption"] for p in lt.load("glass")["pictures"]] == ["a quiet harbour at dawn", "a quiet harbour at dawn",
                                                                     "a tower in fog"]
    r = lt.caption("glass", ask=lambda *a, **k: None, local=lambda b: "a pier at night", again=True)   # Claude refused
    assert r["local"] == 3

    def never(*a, **k):
        raise AssertionError("with --local nothing goes to Claude")
    r = lt.caption("glass", ask=never, local=lambda b: "a field", again=True, only_local=True)
    assert r == {"captions": 3, "of": 3, "local": 3}
    assert lt.clean_caption("  a cat\n on a wall ") == "a cat on a wall" and lt.clean_caption("Sorry, no.") == ""


def test_the_picture_model_on_this_mac_is_asked_over_ollamas_api(monkeypatch):
    import config
    sent = {}

    class Answer:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def read(self, *a):
            return json.dumps({"message": {"content": "A lighthouse above a dark sea.\n"}}).encode()

    def urlopen(req, timeout=0):
        sent.update(url=req.full_url, body=json.loads(req.data))
        return Answer()
    monkeypatch.setattr("urllib.request.urlopen", urlopen)
    assert lt.ollama_caption(b"jpeg") == "A lighthouse above a dark sea."
    assert sent["url"] == config.OLLAMA + "/api/chat" and sent["body"]["model"] == lt.LOCAL_MODEL
    assert sent["body"]["messages"][1]["images"] == ["anBlZw=="]
    monkeypatch.setattr("urllib.request.urlopen", lambda *a, **k: (_ for _ in ()).throw(OSError("no ollama")))
    assert lt.ollama_caption(b"jpeg") == ""


def test_the_plan_names_steps_minutes_dollars_and_a_cap(tmp_path):
    lt.add_pictures("glass", pictures(tmp_path, 12))
    p = lt.plan("glass")
    assert p["pictures"] == 12 and p["steps"] == lorafit.steps_for(12) == 1000 and p["enough"]
    assert p["gpu"] == sc.ranked("ti2v-5b")[0] and 0.2 < p["cost"] < 1.0 and p["cap"] >= p["cost"]
    assert lorafit.steps_for(40) == 2500 - 2500 + 2500 and lorafit.steps_for(25) == 2000


# ---------- the training on a fake pod ----------
class FakeRemote:
    def __init__(self, steps, line=100.0):
        self.steps, self.calls, self.uploaded, self.line = list(steps), [], {}, line

    def __call__(self, pid, host, port):
        self.calls.append(("connect", pid))
        return self

    def reachable(self):
        return True

    def prepare(self, deadline_s):
        self.calls.append(("prepare", deadline_s))

    def line_mb_s(self):
        return self.line

    def setup(self, model, use_volume=False):
        self.calls.append(("setup",))

    def upload_set(self, root):
        for base, _, files in os.walk(root):
            for f in files:
                p = os.path.join(base, f)
                self.uploaded[os.path.relpath(p, root)] = open(p, "rb").read()

    def start_train(self, steps):
        self.calls.append(("train", steps))

    def train_progress(self):
        return self.steps.pop(0) if len(self.steps) > 1 else self.steps[0]

    def stop_train(self):
        self.calls.append(("stop",))
        self.steps = [{"state": "done", "step": 400, "steps": 1000, "stopped": True}]

    def fetch_lora(self, dest):
        self.calls.append(("fetch",))
        with open(dest, "wb") as f:
            f.write(b"a lora")


def a_set(tmp_path, n=12):
    lt.add_pictures("glass", pictures(tmp_path, n))
    s = lt.load("glass")
    s["pictures"][0]["on"] = False                     # one taken out on the review page
    s["looks"] = "glassy soft light"
    lt.save("glass", s)


def test_a_training_brings_the_lora_among_the_owners_own_and_deletes_the_pod(tmp_path):
    a_set(tmp_path)
    clock, pod = Clock(), FakePod()
    remote = FakeRemote([{"state": "loading"}, {"state": "training", "step": 500, "steps": 1000, "loss": 0.1},
                         {"state": "done", "step": 1000, "steps": 1000}])
    st = lt.Train("glass", 1.0, pod=pod, remote=remote, clock=clock, sleep=clock.sleep).go()
    assert st["reason"] == "done" and st["installed"] == "own-glass" and not st["pod_left"] and not pod.pods
    assert [c[0] for c in pod.calls] == ["create", "delete"] and pod.calls[0][1] == sc.ranked("ti2v-5b")[0]
    items = json.loads(remote.uploaded["train.json"])["pictures"]
    assert len(items) == 11 and all(i["caption"] == "glass_style" for i in items)
    assert set(remote.uploaded) == {"train.json", *(i["file"] for i in items)}    # only the chosen pictures
    assert ("train", 1000) in remote.calls
    own = sl.own()["own-glass"]
    assert own["trigger"] == "glass_style" and own["looks"] == "glassy soft light" and open(own["path"], "rb").read() == b"a lora"
    assert lt.load("glass")["trained"] and 0 < st["spent"] < 1.0 and sc.month_spent() == st["spent"]
    lt.Train("glass", 1.0, pod=FakePod(), remote=FakeRemote([{"state": "done", "step": 1, "steps": 1}]),
             clock=clock, sleep=clock.sleep).go()
    assert os.path.isfile(os.path.join(lt.set_dir("glass"), "previous.safetensors"))   # an earlier one kept


def test_at_the_cap_the_training_stops_keeps_what_it_learnt_and_the_pod_goes(tmp_path):
    a_set(tmp_path)
    clock, pod = Clock(), FakePod()
    remote = FakeRemote([{"state": "training", "step": 10, "steps": 1000}])
    st = lt.Train("glass", 0.2, pod=pod, remote=remote, clock=clock, sleep=clock.sleep).go()
    assert ("stop",) in remote.calls and st["reason"] == "cap" and st["installed"] == "own-glass"
    assert not pod.pods and st["spent"] <= 0.2


def test_a_failing_training_a_slow_line_or_too_few_pictures_cost_nothing_more(tmp_path):
    a_set(tmp_path)
    clock, pod = Clock(), FakePod()
    st = lt.Train("glass", 1.0, pod=pod, remote=FakeRemote([{"state": "failed", "error": "CUDA out of memory"}]),
                  clock=clock, sleep=clock.sleep).go()
    assert st["reason"].startswith("error") and "out of memory" in st["reason"] and not pod.pods and not st["installed"]
    assert "own-glass" not in sl.own()
    pod = FakePod()
    st = lt.Train("glass", 1.0, pod=pod, remote=FakeRemote([{}], line=2.0), clock=clock, sleep=clock.sleep).go()
    assert st["reason"].startswith("slow") and not pod.pods
    shutil.rmtree(lt.set_dir("glass"))
    lt.add_pictures("glass", pictures(tmp_path, 3))
    pod = FakePod()
    st = lt.Train("glass", 1.0, pod=pod, remote=FakeRemote([{}]), clock=clock, sleep=clock.sleep).go()
    assert "at least" in st["reason"] and pod.calls == []


def test_the_training_starts_only_with_a_cap_and_the_owners_word(tmp_path, monkeypatch, capsys):
    a_set(tmp_path)
    started = []
    monkeypatch.setattr(lt, "detach", lambda argv: started.append(argv) or 4242)
    assert lt.main(["train", "glass"]) == 2 and lt.main(["train", "glass", "--cap", "1"]) == 2
    assert lt.main(["train", "glass", "--ok"]) == 2 and not started
    assert "cap" in capsys.readouterr().out
    assert lt.main(["train", "glass", "--cap", "1", "--ok"]) == 0
    assert started == [["train", "glass", "--cap", "1.0", "--ok"]] and lt.status()["pid"] == 4242
    monkeypatch.setattr(sc, "_alive", lambda pid: True)
    assert lt.main(["train", "glass", "--cap", "1", "--ok"]) == 2 and len(started) == 1   # one at a time
    assert lt.main(["stop"]) == 0 and os.path.exists(lt._file("lora-stop"))
    assert lt.main(["train", "../x", "--cap", "1", "--ok"]) == 2 and lt.main(["plan", "nothing"]) == 2


def test_the_subconscious_command_hands_lora_on(tmp_path, capsys):
    a_set(tmp_path)
    assert ws.main(["lora", "list"]) == 0 and "glass" in capsys.readouterr().out
    assert ws.main(["lora", "plan", "glass", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["pictures"] == 11


def test_sample_pictures_per_look_and_one_without(tmp_path):
    a_set(tmp_path)
    with pytest.raises(KeyError):
        lt.try_looks("glass", painter=lambda *a, **k: None)
    os.makedirs(sl.own_dir(), exist_ok=True)
    lt.install("glass", str(pictures(tmp_path, 1)[0]))
    seen = []

    def painter(prompt, seed, look=None, lora=None):
        seen.append((look, lora))
        return Image.new("RGB", (64, 64))
    made = lt.try_looks("glass", ["ink", "woodcut"], painter=painter)
    assert [os.path.basename(m) for m in made] == ["ink.jpg", "ink-without.jpg", "woodcut.jpg"]
    assert seen[0][1]["key"] == "own-glass" and seen[0][1]["trigger"] == "glass_style" and seen[1][1] is None


def test_times_and_names():
    assert lt.seconds("0:12:30") == 750 and lt.seconds("12:30") == 750 and lt.seconds("90") == 90 and lt.seconds("") is None
    with pytest.raises(ValueError):
        lt.seconds("1:2:3:4")


# ---------- the trainer's own numbers (the training itself needs PyTorch: checked with a tiny model by hand) ----------
def test_pictures_are_trained_at_about_a_megapixel_in_their_own_aspect():
    assert lorafit.train_size(1920, 1080) == (1344, 768)
    assert lorafit.train_size(1024, 1024) == (1024, 1024)
    w, h = lorafit.train_size(4000, 500)                   # at most 2:1
    assert 1.9 < w / h <= 2.1 and w % 64 == 0 and h % 64 == 0
    assert lorafit.train_size(160, 120, size=64) == (72, 56)
    im = lorafit.fit_picture(Image.new("RGB", (1920, 800)), (1344, 768))
    assert im.size == (1344, 768)
    assert lorafit.steps_for(3) == 1000 and lorafit.steps_for(100) == 2500


def test_another_page_of_this_mac_reads_the_set_and_sends_the_choice_as_json(tmp_path, monkeypatch, capsys):
    a_set(tmp_path, n=3)
    assert lt.main(["show", "glass"]) == 0
    shown = json.loads(capsys.readouterr().out)
    assert shown["folder"] == lt.set_dir("glass") and len(shown["pictures"]) == 3
    import io
    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps({"on": ["pictures/p0001.jpg"],
                                                             "captions": {"pictures/p0001.jpg": "a pier"}})))
    assert lt.main(["choose", "glass"]) == 0
    assert lt.train_items(lt.load("glass")) == [{"file": "pictures/p0001.jpg", "caption": "glass_style, a pier"}]
    monkeypatch.setattr("sys.stdin", io.StringIO("[1, 2]"))
    assert lt.main(["choose", "glass"]) == 2
    capsys.readouterr()
    assert lt.main(["list", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)[0] == {"name": "glass", "pictures": 1, "trigger": "glass_style",
                                                       "trained": None, "looks": "glassy soft light", "lora": None}
    assert lt.main(["add", "glass", *pictures(tmp_path, 1), "--json"]) == 0
    assert json.loads(capsys.readouterr().out) == {"added": 1, "small": 0, "bad": 0}
