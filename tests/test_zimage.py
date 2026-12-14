"""#339 Z-Image-Turbo, the second model for a dream's new pictures: the interpreter's choice per dream (taking turns with
SDXL, never with figures or a style picture), the switch, the pictures it paints (start picture variants, a cut's or a
crossfade's picture, a journey's goal), SDXL whenever it cannot paint – logged, never a failed dream –, the clip's
licence and what goes to a RunPod pod. No model, no GPU: stand-ins; invented scenes only."""
import json
import os
import random
import sys
import types

import pytest
from PIL import Image

import interpreter as it
import models
import subconscious as ws
from test_claude import answer, claude  # noqa: F401
from test_rights import saved_state  # noqa: F401
from test_subconscious import Painter, made, scene  # noqa: F401

pytestmark = pytest.mark.usefixtures("server")

KNOWN = {"paper-diver": {"name": "Paper diver", "about": "a diver whose suit is folded from newspaper"}}


class ZPainter(Painter):
    """Also paints with Z-Image: a blue picture, 9 steps; `broken` makes it fail like a missing model."""
    def __init__(self, broken=False, **kw):
        super().__init__(**kw)
        self.broken = broken

    def zimage(self, prompt, seed, step, look=None):
        self.calls.append(("zimage", prompt, look))
        if self.broken:
            raise RuntimeError("no ZImagePipeline in this diffusers")
        for i in range(9):
            step(i, 9)
        return Image.new("RGB", (1344, 768), (10, 10, 200))


def zscene(**kw):
    kw.setdefault("model", "zimage")
    return scene(**kw)


# ---------- the plan ----------
def test_the_plan_names_its_model_and_figures_or_a_style_keep_sdxl():
    assert it.normalise({"model": "zimage"}, "ink", KNOWN)["model"] == "zimage"
    assert it.normalise({"model": "dall-e"}, "ink", KNOWN)["model"] == "sdxl"          # unknown: SDXL
    assert it.normalise({}, "ink", KNOWN)["model"] == "sdxl"                           # an older plan
    assert it.normalise({"model": "zimage", "figures": ["paper-diver"]}, "ink", KNOWN)["model"] == "sdxl"
    assert it.normalise({"model": "zimage", "style": "golden"}, "ink", KNOWN)["model"] == "sdxl"
    assert it.SCHEMA["properties"]["model"]["enum"] == list(models.STILL_MODELS) and "model" in it.SCHEMA["required"]
    assert '"zimage"' in it.SYSTEM and "Alternate" in it.SYSTEM
    assert "Models: sdxl, zimage." in it.ask_text("x", "ink", "fog", "", {}, [], {}, [])
    assert "sdxl only" in it.ask_text("x", "ink", "fog", "", {}, [], {}, [], zimage=False)


def test_the_rule_takes_turns():
    after_sdxl = sum(it.rule_model(["sdxl", "sdxl"], random.Random(n)) == "zimage" for n in range(400))
    after_z = sum(it.rule_model(["zimage", "sdxl"], random.Random(n)) == "zimage" for n in range(400))
    assert 150 < after_sdxl < 250 and after_z < 100                   # now and then – seldom twice in a row
    got = {it.plan_by_rule("a lamp", "fog", [], KNOWN, seed=n)["model"] for n in range(30)}
    assert got == {"sdxl", "zimage"}
    assert {it.plan_by_rule("a lamp", "fog", [], KNOWN, seed=n, models_=None)["model"] for n in range(30)} == {"sdxl"}
    assert {it.plan_by_rule("a lamp", "fog", ["paper-diver"], KNOWN, seed=n)["model"] for n in range(30)} == {"sdxl"}


def test_a_scene_carries_its_model_and_the_switch_turns_it_off(capsys):
    assert zscene()["model"] == "zimage" and scene()["model"] == "sdxl"
    with pytest.raises(ValueError):
        ws.new_scene("a lamp", "smoke", model="dall-e")
    assert ws.main(["plan", "--zimage", "off"]) == 0 and ws.settings()["zimage"] is False
    assert "Only SDXL" in capsys.readouterr().out
    assert zscene()["model"] == "sdxl"                                 # switched off: SDXL, whatever was asked
    assert {ws.new_scene("a lamp", "smoke", variants=1)[0]["model"] for _ in range(20)} == {"sdxl"}
    assert ws.main(["plan", "--zimage", "on"]) == 0 and ws.settings()["zimage"] is True
    assert "Z-Image-Turbo paints" in capsys.readouterr().out


def test_claude_is_told_the_models_of_the_last_dreams(claude):  # noqa: F811
    import diary
    diary.remember({"id": "0badf00d", "title": "A lamp", "world": "ink", "model": "zimage"}, "c")
    assert ws.recent_dreams()[0]["model"] == "zimage"
    assert "painted with: zimage" in ws.recent_note(ws.recent_dreams())
    plan = {"title": "The door", "meaning": "a door opens inward", "look": "ink", "start": "S a door in the fog",
            "acts": [{"prompt": "A it opens slowly", "secs": 5, "look": "ink"}], "figures": [], "sign": "none",
            "style": "", "symbols": ["door"], "feeling": "hesitant", "model": "zimage", "palette": ""}
    claude.fake.reply = answer(json.dumps(plan))
    s, how = ws.new_scene("a door in the fog", world="smoke", write=True, variants=1)
    assert how == "claude" and s["model"] == "zimage"
    sent = json.dumps(claude.fake.calls[-1]["messages"])
    assert "Models: sdxl, zimage." in sent and "painted with: zimage" in sent


# ---------- painting ----------
def test_z_image_paints_the_start_and_the_new_act_pictures(made):  # noqa: F811
    import library
    s = zscene(variants=2, action="A a lamp floats", climax="C it bursts into moths")
    s["acts"][1]["into"] = "cut"
    ws.enqueue(s)
    p, told = ZPainter(), []
    cid = ws.run_scene(s, p, lambda part, i, n, done: told.append((part, i, n)))
    z = [c for c in p.calls if c[0] == "zimage"]
    assert len(z) == 3 and not [c for c in p.calls if c[0] == "still"]          # two variants and the cut's picture
    assert z[0][2] == it.still_words(s["look"])                                   # the look's words, as for SDXL
    assert ("start", 18, 18) in told and ("shot-act2", 9, 9) in told              # its few steps in the progress
    assert dict((q, n) for q, n, _ in ws.parts_of(s))["start"] == 18
    m = library.meta(cid)
    assert m["model"] == "zimage" and "Z-Image-Turbo" in m["licence"] and "SDXL 1.0" not in m["licence"]


def test_figures_a_style_or_a_memory_are_painted_by_sdxl(made):  # noqa: F811
    s = zscene()
    p = ZPainter()
    ws.paint_new(s, p, "x", 1, lambda i, n: None, ("w", "n"), figures=[{"faces": [], "part": "full"}])
    ws.paint_new(s, p, "x", 1, lambda i, n: None, ("w", "n"), style=Image.new("RGB", (8, 8)))
    ws.paint_new(s, p, "x", 1, lambda i, n: None, ("w", "n"), init=Image.new("RGB", (8, 8)))
    ws.paint_new(scene(), p, "x", 1, lambda i, n: None, ("w", "n"))               # a dream of SDXL
    assert [c[0] for c in p.calls] == ["still"] * 4
    ws.paint_new(s, Painter(), "x", 1, lambda i, n: None, ("w", "n"))             # a painter without Z-Image
    ws.set_settings(zimage=False)
    ws.paint_new(s, p, "x", 1, lambda i, n: None, ("w", "n"))                     # switched off after planning
    assert [c[0] for c in p.calls] == ["still"] * 5


def test_when_z_image_cannot_paint_sdxl_does_and_says_so(made, capsys):  # noqa: F811
    import library
    s = zscene(variants=2)
    ws.enqueue(s)
    p = ZPainter(broken=True)
    cid = ws.run_scene(s, p)
    assert [c[0] for c in p.calls if c[0] in ("zimage", "still")] == ["zimage", "still", "still"]   # tried once only
    assert "Z-Image-Turbo cannot paint" in capsys.readouterr().out
    m = library.meta(cid)
    assert m["model"] == "sdxl" and "SDXL 1.0" in m["licence"] and "Z-Image" not in m["licence"]


def test_the_real_painter_lets_the_video_model_go_first(server, monkeypatch):
    r = server.render
    r._motion["pipe"] = object()
    painted = []
    monkeypatch.setattr(r, "make_zimage", lambda *a, **k: painted.append(dict(r._motion)) or "picture")
    assert ws.Painter().zimage("p", 1, None) == "picture" and painted == [{}]


def test_z_image_refuses_before_loading_anything(server, monkeypatch):
    r = server.render
    monkeypatch.setitem(sys.modules, "diffusers", types.SimpleNamespace())          # an old diffusers
    with pytest.raises(r.ZImageUnavailable, match="ZImagePipeline"):
        r.make_zimage("p", 1)
    loaded = []
    fake = types.SimpleNamespace(ZImagePipeline=types.SimpleNamespace(from_pretrained=lambda *a, **k: loaded.append(a)))
    monkeypatch.setitem(sys.modules, "diffusers", fake)
    monkeypatch.setattr(r, "zimage_free_gb", lambda: 6.0)                          # the Mac is busy
    with pytest.raises(r.ZImageUnavailable, match="too little free memory"):
        r.make_zimage("p", 1)
    monkeypatch.setattr(r, "zimage_free_gb", lambda: 64.0)
    monkeypatch.setenv("DREAM_ZIMAGE", "off")                                      # the pod
    with pytest.raises(r.ZImageUnavailable, match="switched off"):
        r.make_zimage("p", 1)
    assert loaded == []


# ---------- RunPod ----------
def test_the_mac_paints_a_z_image_dreams_pictures_before_the_pod(made, tmp_path):  # noqa: F811
    import subconscious_cloud as sc
    s = zscene(action="A a lamp floats", climax="C it bursts into moths", where="runpod")
    s["acts"][1]["into"] = "fade"
    ws.enqueue(s)
    parts = [q for q, _, _ in ws.parts_of(s)]
    assert "shot-act2" in parts and "act1" not in parts                            # the Mac: pictures only
    assert sc.pod_estimate_s(s) == sum(n * t for q, n, t in ws.parts_of({**s, "still": True})
                                       if q.startswith("act") or q in ("finish", "join"))
    p = ZPainter()
    assert ws.run_scene(s, p, until="start") == ""
    assert [c[0] for c in p.calls] == ["zimage", "zimage"] and not [c for c in p.calls if c[0] == "motion"]
    sc.start_pictures([s], str(tmp_path / "pack"))
    sent = sorted(os.listdir(tmp_path / "pack" / "state" / "subconscious" / "scenes" / s["id"]))
    assert sent == ["shot-act2.png", "start.png", "zimage.used"]
    sdxl = scene(action="A a lamp floats", climax="C it bursts", where="runpod")
    sdxl["acts"][1]["into"] = "cut"
    assert "shot-act2" not in [q for q, _, _ in ws.parts_of(sdxl)]                 # SDXL's cut: painted on the pod


def test_the_pod_never_loads_z_image():
    import subconscious_cloud as sc
    calls = []
    remote = sc.Remote("pod1", "pod.invalid", 22, key="")
    remote._ssh = lambda script, timeout=None: calls.append(script) or ""
    remote.start("ti2v-5b")
    assert "DREAM_ZIMAGE=off" in calls[0]
