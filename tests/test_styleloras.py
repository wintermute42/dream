"""#338 style LoRAs for the subconscious's SDXL pictures (styleloras.py): the curated list, the owner's own ones in the
config folder, the interpreter's choice (at most one per dream, never one of the last dreams'), what the painter gets
for every picture (weaker for a face's own pass, none for the realistic first picture), the archetype's own LoRA beside
it in render.py, and what goes to a pod. No model, no GPU, no download: stand-ins; invented names only."""
import json
import os

import pytest

import diary
import interpreter as it
import styleloras as sl
import subconscious as ws
from test_claude import answer, claude  # noqa: F401
from test_interpreter import KNOWN, two_people
from test_rights import saved_state  # noqa: F401
from test_subconscious import Painter, invented, made, scene  # noqa: F401

pytestmark = pytest.mark.usefixtures("server")


def own_lora(name="velvetfog", about=None):
    os.makedirs(sl.own_dir(), exist_ok=True)
    path = os.path.join(sl.own_dir(), name + ".safetensors")
    with open(path, "wb") as f:
        f.write(b"invented weights")
    if about is not None:
        with open(os.path.join(sl.own_dir(), name + ".json"), "w") as f:
            json.dump(about, f)
    return path


# ---------- the list ----------
def test_the_curated_list_is_small_named_and_licensed():
    assert 6 <= len(sl.STYLE_LORAS) <= 10
    for k, v in sl.STYLE_LORAS.items():
        assert v["repo"].count("/") == 1 and v["file"].endswith(".safetensors"), k
        assert v["licence"] in ("CreativeML OpenRAIL-M", "Apache 2.0", "MIT", "CreativeML Open RAIL++-M"), k
        assert v["looks"] and sl.STRENGTH[0] <= v["strength"] <= sl.STRENGTH[1], k
        assert not k.startswith("own-")
    assert len({v["repo"] for v in sl.STYLE_LORAS.values()}) == len(sl.STYLE_LORAS)


def test_the_owners_own_loras_come_from_the_config_folder_only():
    assert sl.own() == {}
    path = own_lora("velvetfog", {"trigger": "vlvtfg", "strength": 3, "looks": "soft velvet fog"})
    own_lora("plain")
    with open(os.path.join(sl.own_dir(), "not a lora.txt"), "w") as f:
        f.write("x")
    own = sl.own()
    assert set(own) == {"own-velvetfog", "own-plain"}
    assert own["own-velvetfog"] == {"path": path, "trigger": "vlvtfg", "strength": sl.STRENGTH[1], "licence": "own",
                                    "looks": "soft velvet fog"}
    assert own["own-plain"]["strength"] == sl.OWN_STRENGTH and own["own-plain"]["trigger"] == ""
    assert set(sl.available()) == set(sl.STYLE_LORAS) | set(own)
    assert sl.own_dir().startswith(os.environ["DREAM_CONFIG_DIR"])
    assert sl.fetch("own-velvetfog") == path and sl.fetch("unknown") == ""


def test_a_curated_one_is_downloaded_once_into_the_hugging_face_cache(monkeypatch):
    import sys
    import types
    asked = []                                          # a stand-in: the CI has no huggingface_hub
    hub = types.SimpleNamespace(hf_hub_download=lambda repo, file: asked.append((repo, file)) or "/cache/x")
    monkeypatch.setitem(sys.modules, "huggingface_hub", hub)
    assert sl.fetch("woodblock") == "/cache/x"
    assert asked == [(sl.STYLE_LORAS["woodblock"]["repo"], sl.STYLE_LORAS["woodblock"]["file"])]


def test_strength_spec_and_trigger_words():
    assert sl.strength("melt") == sl.STYLE_LORAS["melt"]["strength"]
    assert sl.strength("melt", 0.05) == sl.STRENGTH[0] and sl.strength("melt", 9) == sl.STRENGTH[1]
    assert sl.strength("melt", "x") == sl.STYLE_LORAS["melt"]["strength"]
    assert sl.spec({"lora": ""}) is None and sl.spec({"lora": "gone"}) is None and sl.spec({}) is None
    s = {"lora": "chineseink", "lora_strength": 0.8}
    assert sl.spec(s) == {"key": "chineseink", "strength": 0.8, "trigger": "Chinese Ink"}
    assert sl.spec(s, sl.FACE_SHARE)["strength"] == round(0.8 * sl.FACE_SHARE, 3)
    assert sl.prompt_with("a door in the sea", sl.spec(s)) == "a door in the sea, Chinese Ink"
    assert sl.prompt_with("a door in the sea", None) == "a door in the sea"


# ---------- the interpreter ----------
def test_a_plan_has_at_most_one_known_lora():
    p = it.normalise({"acts": [{"prompt": "a"}], "lora": "pointillist", "lora_strength": 0.6}, "ink", KNOWN)
    assert p["lora"] == "pointillist" and p["lora_strength"] == 0.6
    p = it.normalise({"acts": [{"prompt": "a"}], "lora": "pointillist"}, "ink", KNOWN)
    assert p["lora_strength"] == sl.STYLE_LORAS["pointillist"]["strength"]
    for bad in ("nonesuch", ["melt", "embroidery"], None):
        p = it.normalise({"acts": [{"prompt": "a"}], "lora": bad, "lora_strength": 1}, "ink", KNOWN)
        assert p["lora"] == "" and p["lora_strength"] == 0.0
    assert {"lora", "lora_strength"} <= set(it.SCHEMA["required"]) and "lora" in it.SCHEMA["properties"]
    assert '"lora"' in it.SYSTEM and "At most one per dream" in it.SYSTEM
    own_lora("velvetfog")
    assert it.normalise({"acts": [{"prompt": "a"}], "lora": "own-velvetfog"}, "ink", KNOWN)["lora"] == "own-velvetfog"


def test_the_rule_picks_one_now_and_then_never_the_last_dreams():
    avoid = set(list(sl.STYLE_LORAS)[:-1])
    got = [it.plan_by_rule("a lamp in the snow", "smoke", [], KNOWN, seed=s, avoid=avoid, models_=None)["lora"]
           for s in range(200)]
    assert set(got) == {"", list(sl.STYLE_LORAS)[-1]}                       # only the one not used lately
    share = sum(1 for g in got if g) / len(got)
    assert 0.2 < share < 0.5                                                # now and then, not always


def test_the_interpreter_is_told_the_loras_and_the_last_dreams(claude):  # noqa: F811
    own_lora("velvetfog", {"looks": "soft velvet fog"})
    text = it.ask_text("a lamp in the snow", "smoke", "smoke", "", KNOWN, [], {}, [])
    assert "Style LoRAs" in text and "woodblock = " in text and "own-velvetfog = soft velvet fog" in text
    recent = [{"world": "ink", "symbols": [], "lora": "melt"}, {"world": "smoke", "symbols": [], "lora": ""}]
    assert "style LoRAs melt: choose another one or none" in ws.recent_note(recent)
    diary.remember({"id": "0badf00d", "title": "The kite", "world": "ink", "lora": "embroidery"}, "c")
    assert diary.entry("0badf00d")["lora"] == "embroidery"
    assert ws.recent_dreams()[0]["lora"] == "embroidery"
    claude.fake.reply = answer(json.dumps({"title": "Lamp", "meaning": "m", "look": "woodcut", "palette": "",
                                           "lora": "embroidery", "lora_strength": 0.7, "start": "a lamp",
                                           "acts": [{"prompt": "a lamp glows", "secs": 5, "look": "woodcut",
                                                     "way": "motion", "move": "", "into": "flow"}],
                                           "figures": [], "sign": "none", "style": "", "symbols": ["lamp"],
                                           "feeling": "calm"}))
    s, how = ws.new_scene("a lamp in the snow", write=True, variants=1)
    assert how == "claude" and s["lora"] == "embroidery" and s["lora_strength"] == 0.7
    sent = json.dumps(claude.fake.calls[-1]["messages"])
    assert "style LoRAs embroidery" in sent and "Style LoRAs (key" in sent


def test_the_owner_may_name_a_lora_or_none():
    s = scene(lora="haunted")
    assert s["lora"] == "haunted" and s["lora_strength"] == sl.STYLE_LORAS["haunted"]["strength"]
    assert scene(lora="none")["lora"] == ""
    with pytest.raises(ValueError, match="lora"):
        scene(lora="nonesuch")


def test_the_rule_avoids_the_lora_of_the_last_dream(monkeypatch):
    seen = []
    real = it.plan_by_rule
    monkeypatch.setattr(it, "plan_by_rule", lambda *a, **k: seen.append(k.get("avoid")) or real(*a, **k))
    diary.remember({"id": "0badf00d", "title": "The kite", "world": "ink", "lora": "embroidery"}, "c")
    scene()
    assert "embroidery" in seen[-1]


# ---------- the pictures ----------
def test_every_new_picture_is_painted_with_the_lora_the_face_weaker(made, tmp_path, monkeypatch):
    s = two_people(tmp_path)
    s.update(lora="blockprint", lora_strength=0.8)
    ws._write(os.path.join(ws.state_dir(), "queue.json"), [s])
    monkeypatch.setattr(it, "pick", lambda *a, **k: {"pick": 0, "again": False, "why": "", "faces": {0: [0.1, 0.1, 0.3, 0.4]}})
    p = Painter()
    ws.run_scene(s, p)
    full = {"key": "blockprint", "strength": 0.8, "trigger": sl.STYLE_LORAS["blockprint"]["trigger"]}
    stills = [lo for kind, lo in p.loras if kind == "still"]
    restyles = [lo for kind, lo in p.loras if kind == "restyle"]
    faces = [lo for kind, lo in p.loras if kind == "face"]
    assert stills and all(lo is None for lo in stills)                      # the realistic first picture: without
    assert restyles and all(lo == full for lo in restyles)                  # painted over in the look: with it
    assert faces == [{**full, "strength": round(0.8 * sl.FACE_SHARE, 3)}]   # the face's own pass: weaker


def test_a_dream_without_lora_paints_as_before(made):
    s = scene(lora="none")
    ws.enqueue(s)
    p = Painter()
    ws.run_scene(s, p)
    assert p.loras and all(lo is None for _, lo in p.loras)


def test_the_lora_is_fetched_by_the_painter_and_missing_it_paints_without(server, monkeypatch, capsys):
    r = server.render
    got = []
    monkeypatch.setattr(r, "make_still", lambda *a, **k: got.append(k.get("lora")) or "picture")
    monkeypatch.setattr(sl, "fetch", lambda key: "/cache/" + key)
    spec = {"key": "melt", "strength": 0.75, "trigger": "t"}
    ws.Painter().still("p", 1, [], [], None, None, lora=spec)
    ws.Painter().still("p", 1, [], [], None, None)
    assert got == [{**spec, "path": "/cache/melt"}, None]

    def offline(key):
        raise OSError("no network")
    monkeypatch.setattr(sl, "fetch", offline)
    ws.Painter().still("p", 1, [], [], None, None, lora=spec)
    assert got[-1] is None and "painted without" in capsys.readouterr().out


class Pipe:
    """An SDXL pipeline stand-in that only notes what is done to its LoRAs."""
    def __init__(self):
        self.done = []

    def load_lora_weights(self, path, adapter_name=None):
        self.done.append(("load", path, adapter_name))

    def set_adapters(self, names, adapter_weights=None):
        self.done.append(("set", list(names), list(adapter_weights)))

    def unload_lora_weights(self):
        self.done.append(("unload",))


def test_the_style_lora_sits_beside_the_archetypes_own(server):
    r = server.render
    style = {"path": "/cache/melt.safetensors", "strength": 0.6, "trigger": "t"}
    p = Pipe()
    names = r._loras(p, [{"lora": "/private/figure.safetensors"}], style)
    assert names == ["figure", "style"]
    assert p.done == [("load", "/private/figure.safetensors", "figure"), ("load", style["path"], "style"),
                      ("set", ["figure", "style"], [1.0, 0.6])]
    r._unload_loras(p, names)
    assert p.done[-1] == ("unload",)
    p = Pipe()                                         # two figures: never an archetype's own LoRA
    assert r._loras(p, [{"lora": "/a"}, {"lora": "/b"}], style) == ["style"]
    assert p.done == [("load", style["path"], "style"), ("set", ["style"], [0.6])]
    p = Pipe()                                         # the archetype's alone: as it always was
    assert r._loras(p, [{"lora": "/a"}], None) == ["figure"] and p.done == [("load", "/a", "figure")]
    p = Pipe()
    assert r._loras(p, (), None) == [] and p.done == []
    r._unload_loras(p, [])
    assert p.done == []


def test_an_own_lora_goes_to_the_pod_a_curated_one_is_downloaded_there(tmp_path):
    import subconscious_cloud as wc
    own_lora("velvetfog", {"trigger": "vlvtfg"})
    own_lora("unused")
    a, b = scene(lora="own-velvetfog"), scene(lora="woodblock")
    root = tmp_path / "pack"
    wc.Run("ti2v-5b", 1, pod=object(), remote=object()).private_files([a, b], str(root))
    loras = root / "config" / "subconscious" / "loras"
    assert sorted(os.listdir(loras)) == ["velvetfog.json", "velvetfog.safetensors"]   # only what the scenes need


def test_the_command_line_lists_them(capsys):
    own_lora("velvetfog")
    assert ws.main(["loras"]) == 0
    out = capsys.readouterr().out
    assert "woodblock" in out and "Apache 2.0" in out and "own-velvetfog" in out
    assert ws.main(["add", "a lamp in the snow", "--lora", "nonesuch"]) == 2
    assert ws.main(["add", "a lamp in the snow", "--lora", "melt", "--variants", "1"]) == 0
    assert ws.queue()[-1]["lora"] == "melt"


def test_nothing_of_a_lora_is_in_the_repository():
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for root, dirs, files in os.walk(here):
        dirs[:] = [d for d in dirs if d not in (".git", ".venv", "node_modules", "__pycache__")]
        assert not [f for f in files if f.endswith(".safetensors")], root


def test_a_dream_painted_by_z_image_has_no_style_lora():
    plan = {"acts": [{"prompt": "a lamp", "secs": 5}], "lora": list(sl.STYLE_LORAS)[0], "model": "zimage"}
    assert it.normalise(plan, "smoke", KNOWN)["lora"] == ""
    assert it.normalise({**plan, "model": "sdxl"}, "smoke", KNOWN)["lora"] == list(sl.STYLE_LORAS)[0]


def test_a_lora_with_mixed_names_is_renamed_for_diffusers():
    mixed = {"lora_unet_mid_block_attentions_0_transformer_blocks_0_attn1_to_k_lora.down.weight": 1,
             "lora_unet_mid_block_attentions_0_transformer_blocks_0_attn1_to_k_lora.up.weight": 2,
             "lora_te1_text_model_encoder_layers_0_mlp_fc1.lora_down.weight": 3,
             "lora_te1_text_model_encoder_layers_0_mlp_fc1.alpha": 4}
    fixed = sl.kohya_names(mixed)
    assert fixed == {"lora_unet_mid_block_attentions_0_transformer_blocks_0_attn1_to_k.lora_down.weight": 1,
                     "lora_unet_mid_block_attentions_0_transformer_blocks_0_attn1_to_k.lora_up.weight": 2,
                     "lora_te1_text_model_encoder_layers_0_mlp_fc1.lora_down.weight": 3,
                     "lora_te1_text_model_encoder_layers_0_mlp_fc1.alpha": 4}
    assert sl.kohya_names(fixed) is None               # kohya's own names: the file is loaded as it is


def test_a_style_lora_that_cannot_be_loaded_never_costs_the_picture(server, capsys):
    r = server.render

    class Broken(Pipe):
        def load_lora_weights(self, path, adapter_name=None):
            super().load_lora_weights(path, adapter_name)
            if adapter_name == "style":
                raise ValueError("The following keys have not been correctly renamed")

        def delete_adapters(self, name):
            self.done.append(("delete", name))

    style = {"key": "melt", "path": "/cache/melt.safetensors", "strength": 0.6, "trigger": "melt style"}
    p = Broken()
    assert r._loras(p, [{"lora": "/a"}], style) == ["figure"]
    assert ("delete", "style") in p.done and not any(c[0] == "set" for c in p.done)
    assert style["failed"] and "melt: cannot be loaded" in capsys.readouterr().out
    assert sl.prompt_with("a door in the sea", style) == "a door in the sea"     # no trigger words without it
