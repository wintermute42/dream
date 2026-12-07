"""#326 the subconscious (subconscious.py, render.py's checkpoint and start picture): no model, no GPU, no launchd. The
painter is a stand-in (pictures and frames of plain colours), the Mac's probes (power, idle time, Dream, memory) are
handed in, the worker is a stand-in process or a real one that only sleeps. What is checked: when the service starts,
freezes, thaws and stops the worker (battery, Dream, activity, the night window, memory, a long freeze, pause and stop);
a scene's parts in order and joined forward only (action and climax – #329: no forming and no dissolving, the clip begins
and ends calmly, Dream crossfades into it live) into a clip of the library; a stop in the middle loses no finished part and the video model goes on from its last step with
the solver's state; an archetype's reference picture (painted once when there is none); Claude writes the acts, or the
rule does; the queue, the plan, the menu bar's lines and the launchd agents."""
import datetime
import json
import os
import pickle
import shutil
import signal
import subprocess
import sys
import threading
import time
import types

import pytest
from PIL import Image

import interpreter
import subconscious as ws
from test_claude import answer, claude  # noqa: F401
from test_rights import saved_state  # noqa: F401


# ---------- what to do ----------
def ctx(**kw):
    base = {"mode": "auto", "work": True, "worker": "none", "frozen_s": 0, "mains": True, "dream": False,
            "idle_s": 600.0, "night": False, "free_gb": 25.0, **ws.DEFAULTS}
    base.update(kw)
    return base


@pytest.mark.parametrize("kw, want", [
    ({}, ("start", "working")),
    ({"worker": "running"}, ("none", "working")),
    ({"idle_s": 10.0}, ("none", "busy")),                              # the owner is at the Mac: nothing starts
    ({"idle_s": 10.0, "worker": "running"}, ("freeze", "busy")),       # … and a job under way is frozen at once
    ({"idle_s": 10.0, "worker": "frozen"}, ("none", "busy")),
    ({"idle_s": 10.0, "worker": "frozen", "frozen_s": 601}, ("stop", "long")),
    ({"idle_s": 10.0, "worker": "frozen", "free_gb": 1.0}, ("stop", "memory")),
    ({"idle_s": None}, ("none", "busy")),                              # idle time unknown: the safe side
    ({"idle_s": 10.0, "night": True}, ("start", "working")),           # the night window needs no idleness
    ({"idle_s": 10.0, "mode": "now"}, ("start", "working")),           # "Start" works while the owner is there
    ({"worker": "frozen"}, ("thaw", "working")),
    ({"mains": False}, ("none", "battery")),
    ({"mains": False, "worker": "running"}, ("stop", "battery")),
    ({"mains": None, "worker": "frozen"}, ("stop", "power")),
    ({"dream": True, "worker": "running"}, ("stop", "dream")),
    ({"dream": True, "mode": "now"}, ("none", "dream")),
    ({"mode": "pause", "worker": "running"}, ("freeze", "paused")),
    ({"mode": "pause"}, ("none", "paused")),
    ({"mode": "stop", "worker": "frozen"}, ("stop", "stopped")),
    ({"work": False}, ("none", "empty")),
    ({"free_gb": 10.0}, ("none", "memory")),                           # too little memory to start
    ({"free_gb": None}, ("start", "working")),
    ({"worker": "running", "free_gb": 1.0}, ("stop", "memory")),       # the Mac runs out of memory while it works
])
def test_decide(kw, want):
    assert ws.decide(ctx(**kw)) == want


def test_the_night_window():
    at = lambda h, m=0: datetime.datetime(2026, 12, 4, h, m)   # noqa: E731
    assert ws.parse_window("01:00-07:00") == (60, 420) and ws.parse_window("off") is None
    assert ws.in_window("1-7", at(3)) and not ws.in_window("1-7", at(7)) and not ws.in_window("1-7", at(0, 59))
    assert ws.in_window("23:00-06:00", at(23, 30)) and ws.in_window("23:00-06:00", at(2)) and not ws.in_window("23:00-06:00", at(12))
    assert not ws.in_window("", at(3))
    for bad in ("7", "25:00-01:00", "3-3", "soon"):
        with pytest.raises(ValueError):
            ws.parse_window(bad)


# ---------- the queue ----------
def scene(**kw):
    """A scene as the dream interpreter's rule plans it (#331), with one start picture unless a test wants more."""
    kw.setdefault("variants", 1)
    kw.setdefault("look", "ink")
    kw.setdefault("way", "motion")                  # #335: the rule mixes the ways; these tests are about motion
    kw.setdefault("secs", 5)                        # without a length the rule picks a rhythm by chance
    kw.setdefault("model", "sdxl")                  # #339: the rule picks Z-Image now and then
    s, _ = ws.new_scene(story=kw.pop("story", "a whale of glass swims through a library"), world=kw.pop("world", "smoke"), **kw)
    return s


def legacy(**kw):
    """A scene as #326/#329 kept it in the queue (before #331): start, action, climax – still made as then."""
    s = scene(**kw)
    for k in ("v", "acts", "figures", "sign", "style", "variants", "meaning", "look", "secs"):
        s.pop(k, None)
    return s


def test_a_scene_by_rule_has_its_worlds_element_in_the_air():
    s, how = ws.new_scene("a diver without a face walks through a flooded office", "deepsea")
    assert how == "rule" and s["state"] == "waiting" and len(s["id"]) == 8
    assert "plankton" in s["element"] and "plankton" in s["start"] and "dissolve" not in s and "emerge" not in s
    assert "diver" in s["start"] and "diver" in s["action"] and s["climax"] == ""
    s, how = ws.new_scene("x", "ink", action="a hand writes itself", climax="the ink becomes birds")
    assert how == "given" and s["action"] == "a hand writes itself" and s["climax"] == "the ink becomes birds"
    s, _ = ws.new_scene("a moth reads a map", "ink", action=" ", start="")   # never an empty act
    assert "moth" in s["action"] and "moth" in s["start"]
    for kw, code in (({"world": "nowhere"}, "world"), ({"archetype": "nobody"}, "archetype"), ({"story": ""}, "story")):
        with pytest.raises(ValueError, match=code):
            ws.new_scene(**{"story": "x", "world": "smoke", **kw})


def plan(**kw):
    out = {"title": "Glass whale", "meaning": "a whale of memory reads itself", "look": "woodcut", "start": "S",
           "acts": [{"prompt": "A the whale turns its pages", "secs": 5, "look": "woodcut"},
                    {"prompt": "C the pages fly as birds", "secs": 2.5, "look": "woodcut"}],
           "figures": [], "sign": "hint", "style": ""}
    out.update(kw)
    return json.dumps(out)


def test_the_interpreter_plans_the_dream(claude):  # noqa: F811
    claude.fake.reply = answer(plan(figures=[{"archetype": "faceless-diver", "part": "full"}]))
    ws.add_archetype("Faceless diver", "a diver in an old brass suit, no face behind the glass", signs="a brass key")
    s, how = ws.new_scene("", "deepsea", archetype="faceless-diver", influence="a long night train", write=True)
    assert how == "claude" and (s["title"], s["start"], s["look"]) == ("Glass whale", "S", "woodcut")
    assert [a["frames"] for a in s["acts"]] == [121, 61] and s["secs"] == 7.5 and s["v"] == 2
    assert (s["action"], s["climax"]) == ("A the whale turns its pages", "C the pages fly as birds")
    assert s["figures"] == [{"archetype": "faceless-diver", "part": "full"}] and s["meaning"].startswith("a whale")
    sent = claude.fake.calls[0]
    text = sent["messages"][0]["content"][0]["text"]
    assert "brass suit" in text and "brass key" in text and "night train" in text and "plankton" in text
    assert "woodcut" in text and "gouache" in text                       # the looks to choose from
    system = sent["system"][0]["text"]
    assert "kitsch" in system and "ONE idea" in system and "never fully photographic" in system
    claude.fake.error = RuntimeError("offline")                 # without Claude: by rule, and the command says so
    s, how = ws.new_scene("a moth reads a map", "smoke", write=True)
    assert how == "rule" and "moth" in s["action"] and s["look"] in interpreter.LOW_RES


def test_queue_order_move_remove_retry():
    a, b, c = scene(), scene(), scene()
    for s in (a, b):
        ws.enqueue(s)
    ws.enqueue(c, first=True)
    assert [s["id"] for s in ws.queue()] == [c["id"], a["id"], b["id"]]
    assert ws.move(b["id"], 1) and [s["id"] for s in ws.queue()] == [b["id"], c["id"], a["id"]]
    assert ws.next_scene()["id"] == b["id"]
    ws.change(b["id"], lambda s: s.update(state="failed", error="x"))
    assert ws.next_scene()["id"] == c["id"] and not ws.move(b["id"], 1)
    assert ws.main(["retry", b["id"]]) == 0 and ws.next_scene()["id"] == b["id"] and "error" not in ws.queue()[0]
    ws.change(c["id"], lambda s: s.update(state="done", clip="x"))
    assert ws.main(["retry", c["id"]]) == 2 and ws.queue()[1]["state"] == "done"    # a done scene is never made twice
    os.makedirs(ws.scene_dir(a["id"]))
    os.makedirs(ws.scene_dir(b["id"]))
    assert ws.remove(a["id"]) and not ws.remove(a["id"])
    ws.tidy(keep=None)
    assert not os.path.exists(ws.scene_dir(a["id"])) and os.path.exists(ws.scene_dir(b["id"]))
    with pytest.raises(ValueError):
        ws.scene_dir("../x")


def test_the_plan_and_its_settings(capsys):
    ws.enqueue(scene())
    ws.enqueue(scene(climax="the whale opens like a book"))
    assert ws.main(["plan", "--night", "01:00-07:00", "--idle", "3"]) == 0
    assert ws.settings()["night"] == "01:00-07:00" and ws.settings()["idle_min"] == 3
    capsys.readouterr()
    assert ws.main(["plan", "--json"]) == 0
    p = json.loads(capsys.readouterr().out)
    a, b = p["scenes"]
    assert 60 <= a["estimate_min"] <= 70 and b["estimate_min"] - a["estimate_min"] >= 25   # the climax: 30 × 55 s
    assert b["total_min"] == a["estimate_min"] + b["estimate_min"] and p["per_night"] == 4
    assert ws.main(["plan", "--night", "soon"]) == 2
    ws.set_settings(night="00:00-24:00")
    assert ws.plan()["per_night"] == 17


# ---------- one scene ----------
def near(a, b, tol=4):
    """Colours through JPEG: within a few steps."""
    return all(abs(x - y) <= tol for x, y in zip(a, b))


class Painter:
    """Pictures and videos of plain colours; `fail` = (part, step) makes it stop there like a kill."""
    def __init__(self, fail=None):
        self.calls, self.fail = [], fail

    def still(self, prompt, seed, refs, weights, init, step, look=None, figures=None, style=None, lora=None):
        self.loras = getattr(self, "loras", []) + [("still", lora)]
        self.calls.append(("still", prompt, [r.size for r in refs] or None, weights, init.getpixel((0, 0)) if init else None))
        self.looks = getattr(self, "looks", []) + [(look, [(len(f["faces"]), f["part"]) for f in figures or []], style)]
        for i in range(35):
            step(i, 35)
        return Image.new("RGB", (1344, 768), (200, 10, 10))

    def restyle(self, img, prompt, seed, look, figures, style, step, over=None, control=None, lora=None):
        self.loras = getattr(self, "loras", []) + [("restyle", lora)]
        self.calls.append(("restyle", prompt, look[0], [f["part"] for f in figures], img.getpixel((0, 0))))
        self.over = getattr(self, "over", []) + [over]
        self.control = getattr(self, "control", []) + [control]
        for i in range(35):
            step(i, 35)
        return Image.new("RGB", img.size, (10, 200, 10 + seed % 7))

    def face(self, img, box, faces, prompt, look, seed, step, lora=None):
        self.loras = getattr(self, "loras", []) + [("face", lora)]
        self.calls.append(("face", box, [f.getpixel((0, 0)) for f in faces], look[0]))
        for i in range(40):
            step(i, 40)
        out = img.copy()
        out.paste((255, 255, 255), (0, 0, 4, 4))
        return out

    def rest(self):
        self.calls.append(("rest",))

    def journey(self, img, prompt, prompt2, u, seed, seed2, strength=None):
        """#335: a key picture whose red tells how far the journey is (u), its green what it was painted from."""
        self.calls.append(("journey", prompt, prompt2, round(u, 3), seed, seed2, img.size, strength))
        if self.fail and self.fail[0] == "journey" and len([c for c in self.calls if c[0] == "journey"]) > self.fail[1]:
            raise KeyboardInterrupt
        return Image.new("RGB", img.size, (round(255 * u), img.getpixel((0, 0))[1], 200))

    def motion(self, start, prompt, seed, frames, step, checkpoint, guidance=None):
        self.calls.append(("motion", prompt, frames, start.getpixel((0, 0)), os.path.basename(checkpoint)))
        self.guidance = getattr(self, "guidance", []) + [guidance]
        self.sizes = getattr(self, "sizes", []) + [start.size]
        first = 0
        if os.path.isfile(checkpoint):
            first = json.load(open(checkpoint))["step"]
        for i in range(first, ws.STEPS):
            if self.fail and prompt.startswith(self.fail[0]) and self.fail[1] == i:
                raise KeyboardInterrupt
            with open(checkpoint, "w") as f:
                json.dump({"step": i + 1}, f)
            step(i, ws.STEPS)
        shade = {"A": 30, "C": 60, "D": 90, "E": 120}.get(prompt[0], 150)
        return [Image.new("RGB", (960, 544), (shade, i, 0)) for i in range(frames)]


@pytest.fixture
def made(monkeypatch):
    out = {}

    def encode(frames, fps, path, loop="pingpong", smooth=1, vf=""):
        out.update(frames=[Image.open(__import__("io").BytesIO(f)).convert("RGB") for f in frames], fps=fps, loop=loop,
                   vf=vf)
        with open(path, "wb") as f:
            f.write(b"mp4")
    import media
    monkeypatch.setattr(media, "encode_clip", encode)
    return out


def acts():
    return {"start": "S the opening", "action": "A whale swims", "climax": "C it opens like a book"}


def test_a_scene_plays_forward_only_and_begins_and_ends_calmly(made):
    import library
    s = {**scene(**acts()), "palette": "",           # the world's colours and the look's own finish (#337 varies
         "grade": interpreter.look_of("ink")["grade"]}  # both by chance)
    ws.enqueue(s)
    p, told = Painter(), []
    cid = ws.run_scene(s, p, lambda part, i, n, done: told.append((part, i, n)))
    motions = [c for c in p.calls if c[0] == "motion"]
    assert [c[1][0] for c in motions] == ["A", "C"]                                  # action, climax – nothing else
    assert [c[2] for c in motions] == [121, 61]
    assert motions[0][3] == (200, 10, 10)                                            # the action from the start picture,
    assert near(motions[1][3], (30, 120, 0))                                         # the climax from its last frame
    f = made["frames"]
    assert made["loop"] == "plain" and made["fps"] == 24 and len(f) == 121 + 60
    assert near(f[0].getpixel((0, 0)), (30, 0, 0)) and near(f[-1].getpixel((0, 0)), (60, 60, 0))   # no element around it
    assert all("colours: soft greys" in c[1] for c in motions)               # the world's colours in every act
    assert all("ink painting" in c[1] and ("one slow simple movement" in c[1] or "clearly visible movement" in c[1])
               for c in motions)                                         # #331: the look; a short act moves at once
    assert ws.CALM_START in motions[0][1] and ws.CALM_END not in motions[0][1]   # calm at its beginning …
    assert ws.CALM_END not in motions[1][1] and ws.CALM_START not in motions[1][1]   # a short last act moves on
    assert "clearly visible movement" in motions[1][1]
    stills = [x[1] for x in p.calls if x[0] == "still"]
    assert len(stills) == 1 and stills[0].startswith("S the opening") and "colours: soft greys" in stills[0]
    assert p.looks[0][0] == interpreter.still_words("ink")                      # painted in the look, not as a film
    assert p.guidance == [None, None]
    m = library.meta(cid)
    assert m["method"] == "scene" and m["secs"] == 7.5 and m["world"] == "smoke" and m["model"] == "sdxl"
    assert "Wan 2.2" in m["licence"] and "SDXL 1.0" in m["licence"] and m["acts"]["act2"].startswith("C")
    assert m["look"] == "ink" and "vf" not in m and m["tween"] == 2 and m["fps"] == 48   # ffmpeg interpolates (no RIFE)
    assert "lut3d=" in made["vf"] and "noise=" in made["vf"] and "minterpolate=fps=48" in made["vf"]
    tile = Image.open(os.path.join(library.folder(), cid + ".jpg"))
    assert tile.getpixel((5, 5))[0] > 150                                            # the tile is the start picture
    assert ("join", 1, 1) in told and ("act1", 30, 30) in told and ("finish", 1, 1) in told


def test_a_stop_loses_no_finished_part_and_the_video_goes_on(made):
    s = scene(**acts())
    ws.enqueue(s)
    p = Painter(fail=("C it opens like a book", 12))
    with pytest.raises(KeyboardInterrupt):
        ws.run_scene(s, p)
    folder = ws.scene_dir(s["id"])
    assert os.path.isfile(os.path.join(folder, "start.png")) and len(os.listdir(os.path.join(folder, "act1"))) == 121
    assert json.load(open(os.path.join(folder, "act2.ckpt")))["step"] == 12
    again = Painter()
    ws.run_scene(s, again)
    stills = [c[1] for c in again.calls if c[0] == "still"]
    assert stills == []                                                             # the start picture is kept
    assert [c[1][0] for c in again.calls if c[0] == "motion"] == ["C"]               # the action is not made again
    assert not os.path.exists(os.path.join(folder, "act2.ckpt")) and len(made["frames"]) == 181


def test_an_archetype_gets_its_reference_picture_once(made):
    """A scene of #326/#327 still in the queue is made as it was planned."""
    ws.add_archetype("Lantern keeper", "an old keeper whose coat is sewn from maps")
    s = legacy(archetype="lantern-keeper", **acts())
    ws.enqueue(s)
    assert [p for p, _, _ in ws.parts_of(s)][:2] == ["portrait", "start"]
    assert [p for p, _, _ in ws.parts_of(s)][-3:] == ["action", "climax", "join"]
    p = Painter()
    ws.run_scene(s, p)
    assert p.calls[0][0] == "still" and "maps" in p.calls[0][1] and p.calls[0][2] is None   # the portrait first, …
    assert p.calls[1][1].startswith("S") and p.calls[1][2] == [(1024, 585)]                # … then the start with it
    assert len(ws.archetype_pictures("lantern-keeper")) == 1
    p2 = Painter()
    ws.enqueue(s2 := legacy(archetype="lantern-keeper", **acts()))
    ws.run_scene(s2, p2)
    assert [c[0] for c in p2.calls].count("still") == 1 and p2.calls[0][2] == [(1024, 585)]


def test_the_worker_reports_its_pace_and_the_clip(made, monkeypatch):
    s = scene(**acts())
    ws.enqueue(s)
    monkeypatch.setattr(ws, "Painter", Painter)
    assert ws.work(s["id"]) == 0
    prog = json.load(open(os.path.join(ws.scene_dir(s["id"]), "progress.json")))
    assert prog["clip"] and prog["part"] == "join" and "act2" in prog["done"]
    q = next(x for x in ws.queue() if x["id"] == s["id"])
    assert q["state"] == "done" and q["clip"] == prog["clip"]   # also when made by hand, without the service
    ws.enqueue(bad := scene(**acts()))
    monkeypatch.setattr(ws, "Painter", lambda: types.SimpleNamespace(still=lambda *a, **k: 1 / 0))
    assert ws.work(bad["id"]) == 3                             # not the scene's fault: tried again later
    assert "ZeroDivisionError" in json.load(open(os.path.join(ws.scene_dir(bad["id"]), "progress.json")))["error"]
    assert ws.work("00000000") == 2
    ws.enqueue(gone := scene(**acts()))
    monkeypatch.setattr(ws, "Painter", Painter)
    ws.remove(gone["id"])
    assert ws.work(gone["id"]) == 2                            # removed: never a clip in the library


def test_a_scene_removed_while_its_worker_joins_adds_no_clip(made):
    s = scene(**acts())
    ws.enqueue(s)

    class Removing(Painter):
        def motion(self, start, prompt, seed, frames, step, checkpoint, guidance=None):
            if prompt.startswith("C"):
                ws.remove(s["id"])
            return super().motion(start, prompt, seed, frames, step, checkpoint, guidance)
    with pytest.raises(ws.SceneError):
        ws.run_scene(s, Removing())
    assert "frames" not in made


def test_the_speed_is_learned():
    assert ws.speed() == 1.0
    ws.learn_speed(260.0, 130.0)
    assert ws.speed() == pytest.approx(1.3)
    s = scene()
    assert ws.estimate_s(s, 2.0) == pytest.approx(2 * ws.estimate_s(s))
    prog = {"part": "act1", "step": 15, "steps": 30, "done": ["start"], "rate": 100.0}
    left = ws.remaining_s(s, prog, 1.0)
    assert left == pytest.approx(15 * 100 + ws.FINISH_S + ws.JOIN_S)                 # #329: no dissolving, no element
    assert 0.3 < ws.progress_of(s, prog, 1.0) < 0.7


# ---------- render.py: the video goes on where it stopped ----------
class Solver:
    """A multistep solver like diffusers': it remembers the last output and counts its steps itself."""
    def __init__(self):
        self.timesteps, self._step_index, self.last = [], None, 0.0

    def set_timesteps(self, n, device=None):
        self.timesteps, self._step_index, self.last = list(range(n * 10, 0, -10)), None, 0.0

    def step(self, out, t, x, return_dict=False):
        self._step_index = 0 if self._step_index is None else self._step_index
        x = x * 0.9 + out + 0.5 * self.last + self._step_index * 0.01 + len(self.timesteps) * 0.001
        self.last, self._step_index = out, self._step_index + 1
        return (x,)


class Video:
    """Walks the scheduler like WanImageToVideoPipeline.__call__: set_timesteps, then every timestep, the callback."""
    def __init__(self):
        self.scheduler, self.walked = Solver(), []

    def __call__(self, image, prompt_embeds, negative_prompt_embeds, height, width, num_frames, num_inference_steps,
                 guidance_scale, generator, output_type, callback_on_step_end, latents=None):
        self.scheduler.set_timesteps(num_inference_steps)
        x = 1.0 if latents is None else latents
        for i, t in enumerate(self.scheduler.timesteps):
            self.walked.append(t)
            x = self.scheduler.step(t / 1000.0, t, x)[0]
            x = callback_on_step_end(self, i, t, {"latents": x}).get("latents", x)
        self.result = x
        return types.SimpleNamespace(frames=[[Image.new("RGB", (width, height))] * num_frames])


@pytest.fixture
def video(server, monkeypatch):
    r, made = server.render, {"encoded": 0}

    def embeds(prompt):
        made["encoded"] += 1
        return ("pe", "ne")
    monkeypatch.setattr(r, "_motion_embeds", embeds)
    monkeypatch.setattr(r, "_ckpt_save", lambda path, data: pickle.dump(data, open(path, "wb")))
    monkeypatch.setattr(r, "_ckpt_load", lambda path: pickle.load(open(path, "rb")))
    monkeypatch.setattr(r.torch, "Generator", lambda device: types.SimpleNamespace(manual_seed=lambda s: s), raising=False)
    monkeypatch.setattr(r.torch, "no_grad", __import__("contextlib").nullcontext)
    return made


def test_the_video_goes_on_from_its_last_step(server, video, monkeypatch, tmp_path):
    r = server.render
    whole = Video()
    monkeypatch.setattr(r, "_motion_pipe", lambda: whole)
    r.make_motion(Image.new("RGB", (64, 64)), "x", 1, frames=25, steps=8)
    cut, ckpt = Video(), str(tmp_path / "act.ckpt")
    monkeypatch.setattr(r, "_motion_pipe", lambda: cut)

    def kill(i, n):
        if i == 4:
            raise KeyboardInterrupt
    with pytest.raises(KeyboardInterrupt):
        r.make_motion(Image.new("RGB", (64, 64)), "x", 1, kill, frames=25, steps=8, checkpoint=ckpt)
    assert pickle.load(open(ckpt, "rb"))["step"] == 5 and video["encoded"] == 2
    on, seen, times = Video(), [], {}
    monkeypatch.setattr(r, "_motion_pipe", lambda: on)
    r.make_motion(Image.new("RGB", (64, 64)), "x", 1, lambda i, n: seen.append(i), frames=25, steps=8, checkpoint=ckpt,
                  times=times)
    assert on.walked == whole.walked[5:] and seen == [5, 6, 7] and times["resumed_at"] == 5
    assert on.result == pytest.approx(whole.result)                 # the same video as without the stop
    assert isinstance(on.scheduler, Solver) and video["encoded"] == 2   # the prompt's embeddings were kept
    other = Video()                                                 # a checkpoint of another video is not taken
    monkeypatch.setattr(r, "_motion_pipe", lambda: other)
    r.make_motion(Image.new("RGB", (64, 64)), "x", 1, frames=25, steps=6, checkpoint=ckpt)
    assert len(other.walked) == 6


# ---------- the service ----------
class Mac(ws.Probes):
    def __init__(self):
        self.mains, self.idle, self.dream, self.free, self.when = True, 900.0, False, 30.0, datetime.datetime(2026, 12, 4, 15)

    def on_mains(self):
        return self.mains

    def idle_s(self):
        return self.idle

    def dream_runs(self):
        return self.dream

    def free_gb(self):
        return self.free

    def now(self):
        return self.when


class Proc:
    def __init__(self, sid):
        self.sid, self.pid, self.returncode = sid, 4242, None

    def poll(self):
        return self.returncode

    def wait(self, timeout=None):
        return self.returncode


@pytest.fixture
def service():
    mac, procs, sent = Mac(), [], []

    def spawn(sid):
        procs.append(Proc(sid))
        return procs[-1]

    def kill(pid, sig):
        sent.append(sig)
        if sig == signal.SIGKILL:
            procs[-1].returncode = -signal.SIGKILL
    svc = ws.Service(mac, spawn, kill)
    return types.SimpleNamespace(svc=svc, mac=mac, procs=procs, sent=sent)


def test_the_service_freezes_thaws_and_stops(service):
    sv, mac = service.svc, service.mac
    s = scene()
    ws.enqueue(s)
    assert sv.tick() == ("start", "working") and service.procs[-1].sid == s["id"]
    assert ws.status()["worker"] == "running" and ws.status()["scene"]["title"] == s["title"]
    mac.idle = 3.0                                              # the owner comes back
    assert sv.tick() == ("freeze", "busy") and service.sent == [signal.SIGSTOP]
    assert ws.menu(ws.status())["title"].startswith("✺ ❄")
    mac.idle = 900.0
    assert sv.tick() == ("thaw", "working") and service.sent[-1] == signal.SIGCONT
    mac.idle = 3.0
    sv.tick()
    sv.frozen_at -= 11 * 60                                    # frozen too long: the memory is given back
    assert sv.tick() == ("stop", "long") and service.sent[-1] == signal.SIGKILL and sv.proc is None
    assert ws.queue()[0]["state"] == "waiting" and sv.scene == s["id"]   # it goes on later from its last step
    mac.idle, mac.mains = 900.0, False
    assert sv.tick() == ("none", "battery")
    mac.mains, mac.dream = True, True
    assert sv.tick() == ("none", "dream")
    mac.dream = False
    assert sv.tick() == ("start", "working") and len(service.procs) == 2


def test_the_ledger_counts_what_was_computed_while_nobody_looked(service, monkeypatch):
    sv = service.svc
    a = scene()
    ws.enqueue(a)
    clock = [1_000_000.0]
    monkeypatch.setattr(ws.time, "time", lambda: clock[0])
    sv.tick()                                                   # started
    for step in (3, 7):                                         # two looks later: 7 steps, 4 s computed
        clock[0] += 2
        ws._write(os.path.join(ws.scene_dir(a["id"]), "progress.json"), {"part": "start", "step": step, "steps": 30})
        sv.tick()
    led = ws.ledger()
    assert led["steps"] == 7 and led["run_s"] == 4.0 and led["step_at"] == clock[0]
    service.mac.idle = 3.0                                      # frozen: no time counted
    clock[0] += 2
    sv.tick()
    clock[0] += 2
    sv.tick()
    assert ws.ledger()["run_s"] == 4.0
    ws._write(os.path.join(ws.scene_dir(a["id"]), "progress.json"), {"clip": "20261204-010203-x-abcd"})
    service.procs[-1].returncode = 0
    sv.tick()
    assert ws.ledger()["clips"] == 1 and ws.ledger()["clip"]["title"] == a["title"]
    assert ws.clip_news(0, ws.ledger()) == f"New clip in the library: “{a['title']}”"
    assert ws.clip_news(1, ws.ledger()) is None


def test_the_menu_says_what_was_computed_since_the_last_look(monkeypatch):
    now = time.mktime((2026, 12, 5, 13, 0, 0, 0, 0, -1))
    led = {"since": now - 7200, "run_s": 3000.0, "steps": 40, "clips": 2, "step_at": now - 60,
           "clip": {"title": "Glass whale", "at": now - 600}}
    seen = {"t": now - 3600, "run_s": 1920.0, "steps": 38, "clips": 1}
    assert ws.summary(led, seen, now) == "Since 12:00: 18 min computed, +2 steps · 1 clip done · last 12:59"
    assert ws.summary(led, {}, now) == "Since 11:00: 50 min computed, +40 steps · 2 clips done · last 12:59"
    assert ws.summary(led, {**led, "t": now - 30}, now) == "Since 12:59: nothing computed"
    assert ws.summary({}, seen, now) is None
    assert ws.i18n.t("Since {t}: {run} computed, +{n} steps", "de", t="12:00", run="18 min", n=2) == \
        "Seit 12:00: 18 min gerechnet, +2 Schritte"
    monkeypatch.setattr(ws.time, "time", lambda: now)
    st = {"service": 1, "mode": "auto", "why": "busy", "worker": "frozen", "waiting": 1, "scene": None,
          "ledger": led, "seen": seen}
    assert ws.menu(st)["lines"][:2] == ["Since 12:00: 18 min computed, +2 steps · 1 clip done · last 12:59",
                                        "Frozen – you are at the Mac"]
    os.makedirs(ws.state_dir(), exist_ok=True)
    ws._write(ws._file("ledger.json"), led)
    ws.saw(now)                                                 # the menu closed
    assert ws.status()["seen"] == {"t": now, "run_s": 3000.0, "steps": 40, "clips": 2}
    assert ws.status()["ledger"] == led


def test_steps_between_two_looks():
    assert ws.steps_between(None, ("a", "start", 4)) == 4
    assert ws.steps_between(("a", "start", 4), ("a", "start", 9)) == 5
    assert ws.steps_between(("a", "start", 28), ("a", "action", 2)) == 2
    assert ws.steps_between(("a", "start", 9), ("a", "start", 9)) == 0
    assert ws.steps_between(("a", "start", 9), None) == 0


def test_dream_starting_stops_the_worker_at_once(service):
    sv = service.svc
    ws.enqueue(scene())
    sv.tick()
    os.makedirs(ws.state_dir(), exist_ok=True)
    open(ws._file("yield"), "w").close()                      # dream.sh: `dream-subconscious yield`
    assert sv.tick() == ("stop", "dream") and sv.proc is None
    assert sv.tick() == ("none", "dream")


def test_a_finished_failed_or_crashed_worker(service):
    sv = service.svc
    a, b = scene(), scene()
    ws.enqueue(a)
    ws.enqueue(b)
    sv.tick()
    ws._write(os.path.join(ws.scene_dir(a["id"]), "progress.json"), {"clip": "20261204-010203-x-abcd"})
    service.procs[-1].returncode = 0
    sv.tick()
    assert ws.queue()[0]["state"] == "done" and ws.queue()[0]["clip"].endswith("abcd")
    assert not os.path.exists(ws.scene_dir(a["id"])) and service.procs[-1].sid == b["id"]
    for n in range(ws.CRASHES):                                # died by itself: again after a rest, then set aside
        service.procs[-1].returncode = -6 if n else -signal.SIGKILL   # the system's kill (memory) counts too
        sv.tick()
        assert ws.queue()[1]["state"] == ("failed" if n == ws.CRASHES - 1 else "waiting")
        sv.rest_until = 0
        sv.tick()
    assert "ended 3 times" in ws.queue()[1]["error"]
    assert ws.retry(b["id"]) and "crashes" not in ws.queue()[1]          # a retry counts afresh


def test_start_works_now_until_the_queue_is_empty(service):
    sv, mac = service.svc, service.mac
    mac.idle = 1.0
    ws.enqueue(s := scene())
    assert sv.tick() == ("none", "busy")
    ws.set_mode("now")
    assert sv.tick() == ("start", "working")
    ws.remove(s["id"])                                         # removed while under way: the worker ends
    sv.tick()
    assert sv.proc is None and ws.mode() == "auto"


def test_the_night_window_works_while_the_owner_is_there(service):
    sv, mac = service.svc, service.mac
    ws.set_settings(night="01:00-07:00")
    mac.idle, mac.when = 1.0, datetime.datetime(2026, 12, 5, 2, 30)
    ws.enqueue(scene())
    assert sv.tick() == ("start", "working")


@pytest.mark.skipif(sys.platform == "win32", reason="signals")
def test_freezing_and_stopping_a_real_process():
    """The real signals on a real process: frozen it does not run, stopped it is gone at once."""
    p = subprocess.Popen([sys.executable, "-c", "import time\nwhile True: time.sleep(0.05)"])
    sv = ws.Service(Mac(), spawn=lambda sid: p)
    sv.proc, sv.scene = p, "0000aaaa"
    sv.freeze()
    if os.path.exists(f"/proc/{p.pid}/stat"):
        time.sleep(0.2)
        assert open(f"/proc/{p.pid}/stat").read().split(")")[1].split()[0] == "T"
    sv.thaw()
    sv.stop()
    assert p.poll() == -signal.SIGKILL and sv.proc is None


def test_yield_ends_the_worker_named_in_the_status(monkeypatch):
    p = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
    monkeypatch.setattr(ws, "is_worker", lambda pid: False)     # a pid of an old status: never killed blindly
    ws._write(ws._file("status.json"), {"pid": p.pid, "updated": time.time()})
    assert ws.give_way(wait=1) and p.poll() is None
    monkeypatch.setattr(ws, "is_worker", lambda pid: pid == p.pid)
    threading.Thread(target=p.wait, daemon=True).start()       # the service reaps its worker
    ws._write(ws._file("status.json"), {"pid": p.pid, "updated": time.time()})
    assert ws.give_way(wait=5) and p.returncode == -signal.SIGKILL and ws.yielded()
    os.remove(ws._file("status.json"))
    assert ws.give_way()


# ---------- the menu bar, the command, launchd ----------
def test_the_menu_bar():
    m = ws.menu({})
    assert m["title"] == "✺ –" and "off" in m["lines"][0]
    st = {"service": 1, "updated": time.time(), "mode": "auto", "why": "working", "worker": "running", "waiting": 2,
          "scene": {"title": "Glass whale", "part": "climax", "nr": 4, "parts": 7, "step": 12, "steps": 30,
                    "progress": 0.62, "left_s": 3900}}
    m = ws.menu(st)
    assert m["title"] == "✺ 62%" and m["tone"] == "work"
    assert m["lines"] == ["Dreaming", "“Glass whale”", "Climax (4/7) · step 12/30", "62 % · about 1 h 5 min left",
                          "Queue: 2 scenes"]
    assert [(k, on) for k, _, on in m["actions"]] == [("now", True), ("pause", True), ("stop", True), ("auto", False),
                                                      ("library", True), ("book", True)]
    assert ws.i18n.t("{pct} % · about {left} left", "de", pct=5, left="3 min") == "5 % · noch etwa 3 min"


def test_the_menu_bar_title_tells_the_state_at_a_glance():
    base = {"service": 1, "mode": "auto", "worker": "none", "waiting": 3, "scene": None}
    title = lambda **kw: (lambda m: (m["title"], m["tone"]))(ws.menu({**base, **kw}))
    assert title(why="memory") == ("✺ ⏳ memory", "wait")
    assert title(why="dream") == ("✺ ⏳ Dream", "wait")
    assert title(why="battery") == ("✺ ⏳ battery", "wait")
    assert title(why="busy") == ("✺ ⏳ user active", "wait")
    assert title(why="rest") == ("✺ ⏳ retry", "wait")
    assert title(why="memory", scene={"progress": 0.4}) == ("✺ ⏳ memory 40%", "wait")
    assert title(why="busy", worker="frozen", scene={"progress": 0.4}) == ("✺ ❄ 40%", "wait")
    assert title(why="working", worker="running", scene={"progress": 0.37}) == ("✺ 37%", "work")
    assert title(why="working", worker="running") == ("✺ 0%", "work")
    assert title(why="empty", waiting=0) == ("✺", "idle")
    assert title(why="busy", waiting=0) == ("✺", "idle")             # nothing to do: grey, no number
    assert title(mode="pause", why="paused") == ("✺ ⏸", "idle")
    assert title(mode="stop", why="stopped") == ("✺ ■", "idle")
    assert ws.menu({})["tone"] == "idle"
    assert ws.i18n.t("memory", "de") == "Speicher" and ws.i18n.t("user active", "de") == "Nutzer aktiv"


def test_the_command(capsys):
    assert ws.main(["add", "a lighthouse breathes slowly", "--world", "aurora", "--climax", "the light turns to moths"]) == 0
    assert "is in the queue" in capsys.readouterr().out
    assert ws.main(["add", "x", "--world", "nowhere"]) == 2
    capsys.readouterr()
    assert ws.main(["list", "--json"]) == 0
    q = json.loads(capsys.readouterr().out)
    assert q[0]["world"] == "aurora" and "northern lights" in q[0]["start"]
    assert ws.main(["pause"]) == 0 and ws.mode() == "pause"
    assert ws.main(["start"]) == 0 and ws.mode() == "now"
    assert ws.main(["resume"]) == 0 and ws.mode() == "auto"
    capsys.readouterr()
    assert ws.main(["status", "--json"]) == 0 and json.loads(capsys.readouterr().out)["service"] is None
    assert ws.main(["influence", "add", "a long night train"]) == 0
    assert ws.influences() == [{"text": "a long night train", "kind": "", "picture": ""}]
    assert ws.main(["add", "y", "--world", "ink", "--influence", "1"]) == 0 and "night train" in ws.queue()[-1]["start"]
    assert ws.main(["add", "y", "--world", "ink", "--influence", "7"]) == 2
    assert ws.main(["archetype", "add", "Office stallion", "--about", "a clerk with a horse's head"]) == 0
    assert "office-stallion" in ws.archetypes() and ws.main(["archetype", "remove", "Office stallion"]) == 0
    assert ws.main(["remove", "nothing0"]) == 2


def test_an_archetype_with_its_own_picture(tmp_path):
    pic = tmp_path / "ref.png"
    Image.new("RGB", (2000, 1000), (0, 120, 0)).save(pic)
    assert ws.main(["archetype", "add", "Lantern keeper", "--about", "a coat of maps", "--picture", str(pic)]) == 0
    assert Image.open(ws.archetype_pictures("lantern-keeper")[0]).size == (1024, 512)
    assert ws.parts_of(scene(archetype="lantern-keeper"))[0][0] == "start"     # no portrait to paint


def test_the_launchd_agents(monkeypatch):
    import plistlib
    calls = []
    for old in ws.OLD_AGENTS:                    # the "dream workshop"'s agents of an earlier version
        os.makedirs(ws.agents_dir(), exist_ok=True)
        open(os.path.join(ws.agents_dir(), old + ".plist"), "w").write("old")
    paths_ = ws.install(run=lambda cmd, **kw: calls.append(cmd))
    agents = {os.path.basename(p): plistlib.load(open(p, "rb")) for p in paths_}
    svc, menu = agents[ws.SERVICE + ".plist"], agents[ws.MENU + ".plist"]
    assert svc["ProgramArguments"][1:] == ["serve"] and svc["KeepAlive"] is True and svc["RunAtLoad"]
    assert menu["ProgramArguments"][1:] == ["menubar"] and menu["KeepAlive"] == {"SuccessfulExit": False}
    assert svc["ProgramArguments"][0].endswith("dream-subconscious") and os.environ["DREAM_STATE_DIR"] == svc["EnvironmentVariables"]["DREAM_STATE_DIR"]
    assert [c[1] for c in calls] == ["bootout", "bootout", "bootout", "bootstrap", "bootout", "bootstrap"]
    assert [c[2].rsplit("/", 1)[1] for c in calls[:2]] == list(ws.OLD_AGENTS)
    assert sorted(os.listdir(ws.agents_dir())) == sorted([ws.SERVICE + ".plist", ws.MENU + ".plist"])
    ws.uninstall(run=lambda cmd, **kw: calls.append(cmd))
    assert not os.listdir(ws.agents_dir())


# ---------- #327 dream memories: photos and archetypes as inspiration (invented pictures only) ----------
def invented(path, colour, size=(2400, 1600)):
    """A made-up 'photo' with EXIF (camera, a place) – what must never travel on."""
    exif = Image.Exif()
    exif[0x010F] = "InventedCam"                 # Make
    exif[0x8825] = {2: (1.0, 2.0, 3.0)}          # GPS
    Image.new("RGB", size, colour).save(path, "JPEG", exif=exif)
    return str(path)


def test_an_archetype_keeps_several_reference_pictures_privately(tmp_path):
    ws.add_archetype("Lantern keeper", "an old keeper whose coat is sewn from maps",
                     [invented(tmp_path / f"{i}.jpg", (0, 40 * i, 0)) for i in range(3)])
    pics = ws.archetype_pictures("lantern-keeper")
    assert [os.path.basename(p) for p in pics] == ["01.jpg", "02.jpg", "03.jpg"]
    for p in pics:
        img = Image.open(p)
        assert max(img.size) == 1024 and not img.getexif() and oct(os.stat(p).st_mode & 0o777) == "0o600"
    assert ws.add_archetype_picture("lantern-keeper", Image.new("RGB", (64, 64))) == 4
    ws.clear_archetype_pictures("lantern-keeper")
    assert ws.archetype_pictures("lantern-keeper") == []
    with pytest.raises(OSError):                 # a picture that does not open: a new archetype is not kept half
        ws.add_archetype("Moth clerk", "a clerk with moth wings", [str(tmp_path / "missing.jpg")])
    assert "moth-clerk" not in ws.archetypes() and ws.archetype_pictures("moth-clerk") == []
    old = os.path.join(ws.config_dir(), "archetypes", "lantern-keeper.jpg")   # #326 kept one picture beside the folder
    Image.new("RGB", (32, 32)).save(old)
    assert [os.path.basename(p) for p in ws.archetype_pictures("lantern-keeper")] == ["01.jpg"] and not os.path.exists(old)
    assert ws.remove_archetype("lantern-keeper") and not os.path.exists(ws.archetype_folder("lantern-keeper"))


def test_the_references_are_mixed_anew_every_scene_and_weaker_than_a_copy(made, tmp_path):
    import render
    assert render.STILL["ref_scale"] <= 0.25        # measured on the Mac: 0.3 and more paint the figure over the scene
    w1, w2 = ws.ref_weights(3, 1), ws.ref_weights(3, 2)
    assert w1 != w2 and w1 == ws.ref_weights(3, 1) and all(0.3 <= w <= 1.3 for w in w1 + w2)
    ws.add_archetype("Lantern keeper", "a coat of maps", [invented(tmp_path / f"{i}.jpg", (0, 9, 0), (800, 600)) for i in range(3)])
    s = legacy(archetype="lantern-keeper", **acts())
    ws.enqueue(s)
    assert [p for p, _, _ in ws.parts_of(s)][0] == "start"
    p = Painter()
    ws.run_scene(s, p)
    still = p.calls[0]
    assert still[2] == [(800, 600)] * 3 and still[3] == ws.ref_weights(3, s["seed"])

    class Fake:                                  # the weighted mean of the IP-Adapter's features
        def prepare_ip_adapter_image_embeds(self, imgs, _, dev, n, cfg):
            return [float(imgs[0].getpixel((0, 0))[0])]
    pics = [Image.new("RGB", (8, 8), (v, 0, 0)) for v in (10, 50)]
    assert render.ref_mix(Fake(), pics, [1.0, 3.0]) == pytest.approx(40.0)


def test_an_influence_with_a_photo_is_kept_privately(tmp_path):
    os.makedirs(ws.config_dir(), exist_ok=True)
    json.dump(["a long night train"], open(os.path.join(ws.config_dir(), "influences.json"), "w"))   # as #326 kept it
    assert ws.influences() == [{"text": "a long night train", "kind": "", "picture": ""}]
    n = ws.add_influence("the sea at my grandmother's", invented(tmp_path / "beach.jpg", (20, 90, 200)), "feeling")
    infl = ws.influences()[n - 1]
    stored = ws.memory_path(infl["picture"])
    img = Image.open(stored)
    assert infl["kind"] == "feeling" and max(img.size) == 1536 and not img.getexif()
    assert oct(os.stat(stored).st_mode & 0o777) == "0o600" and stored.startswith(ws.config_dir())
    with pytest.raises(ValueError):
        ws.add_influence("", None)
    with pytest.raises(ValueError):
        ws.add_influence("x", kind="mood")
    with pytest.raises(ValueError):
        ws.memory_path("../../x")
    assert ws.remove_influence(n) and not os.path.exists(stored)


def test_claude_reads_the_memory_and_writes_from_it(claude, tmp_path):  # noqa: F811
    claude.fake.reply = answer(json.dumps({"title": "Salt hours", "start": "S", "action": "A", "climax": ""}))
    n = ws.add_influence("a summer that never ended", invented(tmp_path / "p.jpg", (200, 180, 40)), "feeling")
    s, how = ws.new_scene("", "deepsea", influence=ws.influences()[n - 1], write=True)
    assert how == "claude" and s["memory"] == ws.influences()[n - 1]["picture"] and s["kind"] == "feeling"
    content = claude.fake.calls[0]["messages"][0]["content"]
    pics = [b for b in content if b["type"] == "image"]
    assert len(pics) == 1
    sent = Image.open(__import__("io").BytesIO(__import__("base64").b64decode(pics[0]["source"]["data"])))
    assert max(sent.size) <= ws.PHOTO_PX and not sent.getexif()
    text = " ".join(b["text"] for b in content if b["type"] == "text")
    assert "Influence (feeling): a summer" in text and "memory" in claude.fake.calls[0]["system"][0]["text"]
    claude.fake.error = RuntimeError("offline")           # without Claude: by rule, the memory stays with the scene
    s, how = ws.new_scene("", "ink", influence=ws.influences()[n - 1], write=True)
    assert how == "rule" and "summer" in s["start"] and s["memory"]


def test_the_memory_becomes_a_dream_and_never_shows_as_it_is(made, tmp_path, monkeypatch):
    monkeypatch.setitem(ws.DEFAULTS, "memory_way", "dream")      # #327's way, chosen with `plan --memory dream`
    n = ws.add_influence("", invented(tmp_path / "p.jpg", (250, 250, 250), (1200, 1600)))
    s = scene(**acts(), influence=ws.influences()[n - 1])
    ws.enqueue(s)
    assert [p for p, _, _ in ws.parts_of(s)][:2] == ["memory", "start"]
    p = Painter(fail=("S the opening", 0))
    p.still = lambda *a, **k: (_ for _ in ()).throw(KeyboardInterrupt)     # stopped right after the memory
    with pytest.raises(KeyboardInterrupt):
        ws.run_scene(s, p)
    first = p.calls[0]
    assert first[0] == "motion" and near(first[3], (250, 250, 250)) and first[2] == ws.MEMORY_FRAMES
    assert first[4] == "memory.ckpt" and "dream" in first[1] and p.sizes[0] == ws.STILL_SIZE   # a portrait is not squeezed
    import render
    assert render.STILL["size"] == ws.STILL_SIZE
    folder = ws.scene_dir(s["id"])
    assert os.path.isfile(os.path.join(folder, "memory.png")) and not os.path.exists(os.path.join(folder, "memory.ckpt"))
    again = Painter()
    ws.run_scene(s, again)
    assert again.calls[0][0] == "still" and again.calls[0][4] == (150, int(ws.MEMORY_FRAMES * ws.MEMORY_AT), 0)
    assert [c[1][0] for c in again.calls if c[0] == "motion"] == ["A", "C"]   # the memory is not made again
    assert not any(near(f.getpixel((0, 0)), (250, 250, 250), 30) for f in made["frames"])
    os.remove(os.path.join(folder, "memory.png"))
    os.remove(ws.memory_path(s["memory"]))
    ws.run_scene(s, Painter())                 # #333: a start picture made already needs no memory any more
    os.remove(os.path.join(folder, "start.png"))
    with pytest.raises(ws.SceneError):
        ws.run_scene(s, Painter())


def test_a_photo_is_painted_over_closely(made, tmp_path, capsys):
    """A start picture from an inspiration photo re-creates it closely – painted anew along its outlines, no memory
    video first; the photo itself never shows."""
    assert ws.settings()["memory_way"] == "close"
    n = ws.add_influence("", invented(tmp_path / "p.jpg", (250, 250, 250), (1200, 1600)))
    s = scene(**acts(), influence=ws.influences()[n - 1], variants=2)
    ws.enqueue(s)
    parts = [p for p, _, _ in ws.parts_of(s)]
    assert "memory" not in parts and parts[0] == "start"
    p = Painter()
    ws.run_scene(s, p)
    assert not [c for c in p.calls if c[0] == "still"]                       # never painted from words alone
    over = [c for c in p.calls if c[0] == "restyle"]
    assert len(over) == 2 and all(near(c[4], (250, 250, 250)) for c in over)  # every variant along the photo's outlines
    assert p.over == [None] * 2 and p.control == [ws.PHOTO_CONTROL] * 2       # painted anew: no pixel of the photo kept
    assert [c[1][0] for c in p.calls if c[0] == "motion"] == ["A", "C"]
    assert not any(near(f.getpixel((0, 0)), (250, 250, 250), 30) for f in made["frames"])
    assert ws.main(["plan", "--memory", "dream"]) == 0 and ws.settings()["memory_way"] == "dream"
    assert "memory" in [p for p, _, _ in ws.parts_of(s)]
    assert ws.main(["plan", "--memory", "close"]) == 0


def test_a_photo_is_never_left_photographic(tmp_path):
    n = ws.add_influence("", invented(tmp_path / "p.jpg", (90, 90, 90), (800, 600)))
    s, _ = ws.new_scene("a quiet street", "smoke", influence=ws.influences()[n - 1], look="film", variants=1)
    assert s["look"] == ws.PHOTO_LOOK and all(a["look"] == ws.PHOTO_LOOK for a in ws.acts_of(s))
    t, _ = ws.new_scene("a quiet street", "smoke", look="film", variants=1)
    assert t["look"] == "film"                                                # without a photo the look stays


def test_the_command_for_memories_and_references(tmp_path, capsys):
    pic = invented(tmp_path / "p.jpg", (10, 10, 10))
    assert ws.main(["influence", "add", "--picture", pic, "--kind", "scene"]) == 0
    assert ws.main(["influence", "add"]) == 2
    assert ws.main(["influence", "add", "x", "--picture", str(tmp_path / "none.jpg")]) == 2
    capsys.readouterr()
    assert ws.main(["influence", "list"]) == 0
    out = capsys.readouterr().out
    assert "📷" in out and "scene" in out and str(tmp_path) not in out
    assert ws.main(["add", "", "--world", "ink", "--influence", "1"]) == 0 and ws.queue()[-1]["memory"]
    assert ws.main(["archetype", "add", "Lantern keeper", "--about", "a coat of maps", "--picture", pic, "--picture", pic]) == 0
    assert ws.main(["archetype", "picture", "Lantern keeper", "--picture", pic]) == 0
    assert len(ws.archetype_pictures("lantern-keeper")) == 3
    assert ws.main(["archetype", "clear", "Lantern keeper"]) == 0 and ws.archetype_pictures("lantern-keeper") == []
    assert ws.main(["archetype", "clear", "Nobody"]) == 2


def test_a_long_prompt_is_read_whole(monkeypatch):
    """#327 (first run on the Mac): the start prompt and the film words are longer than CLIP's 77 tokens – SDXL is
    given every piece side by side instead of a cut prompt."""
    import render

    class Tok:
        def __call__(self, text, add_special_tokens=False):
            return types.SimpleNamespace(input_ids=text.split())

        def decode(self, ids):
            return " ".join(ids)

    class Pipe:
        tokenizer, tokenizer_2, seen = Tok(), None, []

        def encode_prompt(self, prompt, device, num_images_per_prompt, do_classifier_free_guidance, negative_prompt):
            self.seen.append((prompt, negative_prompt))
            return [prompt], [negative_prompt], "pool:" + prompt, "npool:" + negative_prompt
    monkeypatch.setattr(render, "torch", types.SimpleNamespace(cat=lambda xs, dim: sum(xs, [])))
    words = " ".join(f"w{i}" for i in range(160))
    assert render.chunks(Tok(), "a b c") == ["a b c"]
    assert [len(c.split()) for c in render.chunks(Tok(), words)] == [75, 75, 10]
    p = Pipe()
    out = render.long_prompt(p, words, "blurry text")
    assert " ".join(out["prompt_embeds"]).split() == words.split()               # nothing cut
    assert out["negative_prompt_embeds"] == ["blurry text", "", ""]              # the same length
    assert out["pooled_prompt_embeds"].startswith("pool:w0 ")


def test_a_figure_with_a_face_moves_calmly_and_the_story_is_in_the_start_picture():
    sc = {"action": "she raises her hands", "climax": "spores rise", "element": "ferns",
          "world": "", "archetype": "lantern-keeper"}
    assert "calmly" in ws.act_prompt(sc, "action") and "calmly" in ws.act_prompt(sc, "climax")
    assert "calmly" not in ws.act_prompt({**sc, "archetype": ""}, "action")
    assert "calm" in ws.acts_by_rule("a witch in a forest", "ferns", who="the witch")["action"]
    assert "calm" not in ws.acts_by_rule("a moth reads a map", "ferns")["action"]
    sys_ = interpreter.SYSTEM
    assert "the story's action and its look are already in this picture" in sys_ and "slow turn of the head" in sys_


def test_the_dream_workshops_folders_move_to_the_subconscious_once(monkeypatch):
    import paths
    old_s, old_c = os.path.join(paths.state_dir(), "dreams"), os.path.join(paths.config_dir(), "dreams")
    shutil.rmtree(ws.state_dir(), ignore_errors=True)
    shutil.rmtree(ws.config_dir(), ignore_errors=True)
    os.makedirs(old_s)
    os.makedirs(os.path.join(old_c, "archetypes", "lantern-keeper"))
    json.dump([{"id": "abc12345", "state": "waiting"}], open(os.path.join(old_s, "queue.json"), "w"))
    json.dump({"pid": 4242}, open(os.path.join(old_s, "status.json"), "w"))
    monkeypatch.setattr(ws, "_old_worker", lambda pid: True)               # a scene of the old version under way
    assert ws.migrate() == [] and os.path.isdir(old_s)
    monkeypatch.setattr(ws, "_old_worker", lambda pid: False)
    json.dump({"pid": 4242, "updated": time.time()}, open(os.path.join(old_s, "status.json"), "w"))
    assert ws.migrate() == []                                              # the old service still runs
    json.dump({"pid": 4242, "updated": time.time() - 3600}, open(os.path.join(old_s, "status.json"), "w"))
    assert ws.main(["list", "--json"]) == 0
    assert not os.path.exists(old_s) and not os.path.exists(old_c)
    assert [s["id"] for s in ws.queue()] == ["abc12345"] and os.path.isdir(os.path.join(ws.config_dir(), "archetypes"))
    os.makedirs(old_s)                                                     # moved once: a later one is left alone
    assert ws.migrate() == [] and os.path.isdir(old_s)


def test_claude_is_asked_to_re_create_a_photo_in_detail(claude, tmp_path):
    claude.fake.reply = {"data": {"title": "t", "meaning": "m", "look": "ink", "start": "s", "acts": [
        {"prompt": "a", "secs": 2.5, "look": "ink", "way": "motion", "move": "", "into": "flow"}], "figures": [],
        "sign": "none", "style": "", "symbols": [], "feeling": ""}}
    n = ws.add_influence("", invented(tmp_path / "p.jpg", (250, 250, 250), (1200, 1600)))
    ws.new_scene("", "ink", influence=ws.influences()[n - 1], write=True, variants=1)
    assert ws.PHOTO_START in json.dumps(claude.fake.calls[-1])
    assert "never describe it as it is" not in json.dumps(claude.fake.calls[-1])
