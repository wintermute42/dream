"""#332 the subconscious's dream diary (diary.py): impressions kept as given, read together before the next dream (the
reading beside them, never instead), archetypes recognised or left out, a dream that goes on from an earlier one's last
picture, the memory of every finished dream, the owner's notes on what mattered, recurrence and fading, the diary's
care, and where a dream came from. No model, no GPU, no real Claude: stand-ins; invented archetypes and photos only."""
import datetime
import json
import os

import pytest
from PIL import Image

import diary
import interpreter as it
import subconscious as ws
from test_claude import answer, claude  # noqa: F401
from test_rights import saved_state  # noqa: F401
from test_subconscious import Painter, invented, made, near  # noqa: F401

pytestmark = pytest.mark.usefixtures("server")


def archetypes():
    ws.add_archetype("Lantern keeper", "an old keeper whose coat is sewn from maps", signs="a ring of brass keys")
    ws.add_archetype("Glass gardener", "a gardener with hands of green glass")


def plan(**kw):
    return {"title": "The door", "meaning": "a door opens inward", "look": "ink", "start": "S a door in the fog",
            "acts": [{"prompt": "A it opens slowly", "secs": 5, "look": "ink"}], "figures": [], "sign": "none",
            "style": "", "symbols": ["door", "fog"], "feeling": "hesitant", **kw}


# ---------- impressions ----------
def test_an_impression_is_kept_at_once_as_given_and_a_photo_privately(tmp_path, capsys):
    assert ws.main(["impression", "add", "a heron stood on the tram rails", "--kind", "scene"]) == 0
    assert ws.main(["impression", "add", "that light", "--picture", invented(tmp_path / "p.jpg", (90, 60, 30))]) == 0
    items = diary.pending()
    assert [x["text"] for x in items] == ["a heron stood on the tram rails", "that light"]
    assert items[0]["kind"] == "scene" and not items[0]["picture"] and not items[0]["reading"]
    pic = ws.memory_path(items[1]["picture"])
    img = Image.open(pic)
    assert max(img.size) == 1536 and not img.getexif() and oct(os.stat(pic).st_mode & 0o777) == "0o600"
    raw = open(os.path.join(diary.folder(), "impressions.json")).read()
    assert "p.jpg" not in raw and str(tmp_path) not in raw                     # an id only, never the photo or a path
    assert oct(os.stat(os.path.join(diary.folder(), "impressions.json")).st_mode & 0o777) == "0o600"
    capsys.readouterr()
    assert ws.main(["impression", "list"]) == 0 and "heron" in capsys.readouterr().out
    assert ws.main(["impression", "remove", items[1]["id"]]) == 0 and not os.path.exists(pic)
    assert ws.main(["impression", "add"]) == 2


# ---------- the reading ----------
def test_the_impressions_are_read_together_with_the_dream_work(claude):  # noqa: F811
    archetypes()
    diary.add_impression("my sister laughed at the fern market")
    diary.add_impression("the glass gardener watered the rain", "dynamic")
    first = diary.pending()[0]["id"]
    claude.fake.reply = answer(json.dumps({
        "story": "rain falls upward into a laughing fern", "meaning": "joy hidden in a small thing",
        "carried": [{"impression": first, "motif": "a laughing market stall"}, {"impression": "zzz", "motif": "x"}],
        "motifs": ["rain", "fern"], "archetypes": ["glass-gardener", "nobody"], "continues": "deadbeef", "memory": "x",
        "why": "the market and the staff condensed into one fern"}))
    r = ws.read_impressions()
    assert r["how"] == "claude" and r["archetypes"] == ["glass-gardener"]          # unknown ones dropped
    assert r["continues"] == "" and r["memory"] == ""                          # no such dream, no such photo
    assert r["carried"] == [{"impression": first, "motif": "a laughing market stall"}]   # only its own impressions
    assert r["motifs"] == ["a laughing market stall", "rain", "fern"]          # what they carry comes first
    sent = claude.fake.calls[0]
    system = sent["system"][0]["text"]
    for word in ("condensation", "displacement", "symbolisation", "dramatisation", "No impression appears exactly as it was given",
                 "stays recognisable", "carried"):
        assert word in system
    assert "Most dreams have no archetype" in system and "one dream in four" in system
    assert "heart of the dream" in system and "animals" in system
    assert "never because it appeared" in system and "direct" in system
    text = json.dumps(sent["messages"])
    assert "fern market" in text and "Lantern keeper" in text and "Dream memory" in text
    assert diary.pending() == []                                               # read – but kept as given
    assert [x["text"] for x in diary.impressions()][0] == "my sister laughed at the fern market"
    assert all(x["reading"] == r["id"] for x in diary.impressions())
    assert diary.readings()[-1]["why"].startswith("the market")
    assert ws.read_impressions() is None                                       # nothing new: nothing to read


def test_without_claude_the_rule_condenses_and_recognises_named_archetypes(claude):  # noqa: F811
    archetypes()
    claude.fake.error = RuntimeError("offline")
    diary.add_impression("a tram full of moths")
    diary.add_impression("the Lantern Keeper hums in the stairwell")
    r = ws.read_impressions()
    assert r["how"] == "rule" and r["story"] == "a tram full of moths becomes the Lantern Keeper hums in the stairwell"
    assert r["archetypes"] == ["lantern-keeper"]
    diary.add_impression("an empty swimming pool at night")
    assert ws.read_impressions(write=False)["archetypes"] == []                # no archetype out of duty
    assert diary.named("a glass gardener passes", {"glass-gardener": {"name": "Glass gardener"}}) == ["glass-gardener"]
    assert diary.named("glassgardeners", {"glass-gardener": {"name": "Glass gardener"}}) == []


# ---------- a dream from the day ----------
def test_add_write_without_a_story_dreams_the_day_and_the_memory(claude, capsys):  # noqa: F811
    archetypes()
    assert ws.main(["add", "--write"]) == 2                                    # nothing yet
    assert "Nothing to dream from" in capsys.readouterr().out
    diary.add_impression("a lift that only goes sideways")
    lift = diary.pending()[0]["id"]
    claude.fake.reply = answer(json.dumps({"story": "a lift drifts sideways through a forest", "meaning": "stuck",
                                           "carried": [{"impression": lift, "motif": "sideways lift"}],
                                           "motifs": ["lift"], "archetypes": [], "continues": "", "memory": "",
                                           "why": "the lift"}))
    reading = ws.read_impressions()
    claude.fake.reply = answer(json.dumps(plan()))
    s, how = ws.dream_of_the_day(world="ink", variants=1)
    assert how == "claude" and s["reading"] == reading["id"] and s["impressions"] == reading["impressions"]
    assert s["figures"] == [] and s["symbols"] == ["sideways lift", "door", "fog"] and s["feeling"] == "hesitant"
    asked = json.dumps(claude.fake.calls[-1]["messages"])
    assert "every act shows at least one of them" in asked and "sideways lift" in asked
    assert "a lift drifts sideways" in asked and "no archetype" in asked and "Dream memory" in asked
    assert diary.unused() is None                                              # the reading was used
    with pytest.raises(ValueError, match="nothing"):
        ws.dream_of_the_day()                                                  # no impressions, empty memory


def test_a_finished_dream_leaves_an_entry_and_its_last_picture(made, claude):  # noqa: F811
    diary.add_impression("a heron on the rails")
    claude.fake.reply = answer(json.dumps({"story": "a heron of rails", "meaning": "waiting", "motifs": ["heron"],
                                           "archetypes": [], "continues": "", "memory": "", "why": "the heron"}))
    ws.read_impressions()
    claude.fake.reply = answer(json.dumps(plan()))
    s, _ = ws.dream_of_the_day(world="ink", variants=1)
    ws.enqueue(s)
    cid = ws.run_scene(s, Painter())
    e = diary.entry(s["id"])
    assert e["clip"] == cid and e["story"] == "a heron of rails" and e["symbols"] == ["door", "fog"]
    assert e["feeling"] == "hesitant" and e["look"] == "ink" and e["figures"] == [] and e["why"] == "the heron"
    assert e["from"] == [{"id": s["impressions"][0], "text": "a heron on the rails", "photo": False}]
    last = diary.last_frame(s["id"])
    assert near(Image.open(last).getpixel((0, 0)), made["frames"][-1].getpixel((0, 0)), 8)
    assert oct(os.stat(last).st_mode & 0o777) == "0o600"
    assert [x["id"] for x in diary.news()] == [s["id"]] and diary.told() == 1 and diary.news() == []


def test_a_dream_goes_on_from_an_earlier_ones_last_picture(made, claude):  # noqa: F811
    old = {"id": "0badf00d", "title": "The door", "look": "charcoal", "figures": []}
    diary.remember(old, "door", ws._jpeg(Image.new("RGB", (960, 544), (40, 90, 160))))
    diary.add_impression("the door again, now it is warm")
    claude.fake.reply = answer(json.dumps({"story": "behind the door a warm sea", "meaning": "it opens",
                                           "motifs": ["door"], "archetypes": [], "continues": "0badf00d",
                                           "memory": "", "why": "goes on from The door"}))
    ws.read_impressions()
    claude.fake.reply = answer(json.dumps(plan(look="gouache", acts=[{"prompt": "A the sea breathes", "secs": 5,
                                                                      "look": "gouache"}])))
    s, _ = ws.dream_of_the_day(world="ink", variants=4)
    assert s["continues"] == "0badf00d" and s["memory"] == ""
    assert [p for p, _, _ in ws.parts_of(s)][0] == "start" and len(ws.parts_of(s)) == 4   # no variants, no pick
    ws.enqueue(s)
    p = Painter()
    ws.run_scene(s, p)
    assert not [c for c in p.calls if c[0] == "still"]                       # no new start picture painted
    restyle = next(c for c in p.calls if c[0] == "restyle")
    assert near(restyle[4], (40, 90, 160), 8) and restyle[2] == it.LOOKS["gouache"]["words"]
    assert diary.entry(s["id"])["continues"] == "0badf00d"
    assert diary.why(s["id"])["continues"] == "0badf00d"


# ---------- what mattered, recurrence and fading ----------
def test_what_mattered_returns_and_the_rest_fades():
    def at(days):
        return (datetime.datetime.now() - datetime.timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%S")
    for did, title in (("00000001", "Heron"), ("00000002", "Tram"), ("00000003", "Moth")):
        diary.remember({"id": did, "title": title, "look": "ink", "figures": []}, title.lower())
    all_ = diary.entries()
    for e, days in zip(all_, (30, 30, 1)):
        e["at"] = at(days)
    diary._write("entries.json", all_)
    assert diary.note("00000001", "the heron is the patience she lacks", "heron")["notes"][0]["matters"]
    diary.note("00000003", "moths were only noise", matters=False)
    lines = diary.digest()
    assert lines[0].startswith("- 00000001") and "the heron is the patience" in lines[0]   # mattered, spoken of today
    assert not any(x.startswith("- 00000002") for x in lines)                   # nobody spoke of it: faded
    assert diary.entry("00000002")                                              # faded, not deleted
    assert diary.weight(diary.entry("00000003")) < diary.weight({"at": at(1), "notes": []})
    sig = diary.significant()
    assert [(x["dream"], x["motif"]) for x in sig] == [("00000001", "heron")]
    later = datetime.datetime.now() + datetime.timedelta(days=60)
    assert diary.significant(later) == [] and diary.digest(later) == []         # in time even that fades
    with pytest.raises(ValueError):
        diary.note("00000001", " ")
    assert diary.note("ffffffff", "x") is None


def test_the_diary_is_read_cared_for_and_never_holds_a_photo(tmp_path, capsys, claude):  # noqa: F811
    claude.fake.error = RuntimeError("offline")
    ws.add_impression("that summer", invented(tmp_path / "s.jpg", (200, 150, 90)))
    r = ws.read_impressions()
    assert r["memory"] == diary.impressions()[0]["id"]                          # the rule dreams from the photo
    s = {"id": "0000beef", "title": "Summer", "look": "ink", "figures": [], "reading": r["id"]}
    diary.remember(s, "summer", ws._jpeg(Image.new("RGB", (64, 64))))
    raw = open(os.path.join(diary.folder(), "entries.json")).read()
    pid = diary.impressions()[0]["picture"]
    assert pid not in raw and ".jpg" not in raw and '"photo": true' in raw     # a photo is a mark, never the picture
    capsys.readouterr()
    assert ws.main(["diary", "why", "0000beef"]) == 0
    out = capsys.readouterr().out
    assert "Summer" in out and "that summer" in out
    assert ws.main(["diary", "list"]) == 0 and "0000beef" in capsys.readouterr().out
    assert ws.main(["diary", "note", "0000beef", "the warmth before leaving", "--motif", "summer"]) == 0
    assert ws.main(["diary", "significant", "--json"]) == 0
    assert json.loads(capsys.readouterr().out.split("\n", 1)[1])[0]["motif"] == "summer"
    assert ws.main(["diary", "clear"]) == 2 and diary.entries()                 # not without --yes
    assert ws.main(["diary", "forget", "0000beef"]) == 0 and not os.path.exists(diary.last_frame("0000beef"))
    diary.remember({**s, "id": "0000cafe"}, "x")
    assert ws.main(["diary", "clear", "--yes"]) == 0 and diary.entries() == []
    assert diary.impressions()                                                  # the day stays the owner's
    assert ws.main(["diary", "why", "0000beef"]) == 2


def test_the_interpret_command_shows_the_reading(capsys, claude):  # noqa: F811
    claude.fake.error = RuntimeError("offline")
    assert ws.main(["interpret"]) == 0 and "No impressions" in capsys.readouterr().out
    diary.add_impression("a lighthouse full of bees")
    assert ws.main(["interpret", "--json", "--rule"]) == 0
    assert json.loads(capsys.readouterr().out)["story"] == "a lighthouse full of bees"


def test_the_pod_gets_the_picture_a_dream_goes_on_from(tmp_path):
    import subconscious_cloud as sc
    diary.remember({"id": "0badf00d", "title": "Door", "figures": []}, "door", ws._jpeg(Image.new("RGB", (32, 32))))
    sc.Run("ti2v-5b", 1, pod=object(), remote=object()).private_files([{"id": "12345678", "continues": "0badf00d"}], str(tmp_path / "pack"))
    assert os.path.isfile(tmp_path / "pack" / "config" / "subconscious" / "diary" / "last" / "0badf00d.jpg")
    assert not os.path.exists(tmp_path / "pack" / "config" / "subconscious" / "diary" / "entries.json")


# ---------- the worlds take turns, symbols do not come back by habit ----------
def test_the_service_picks_a_world_the_last_dreams_did_not_have():
    recent = [{"world": "ink", "symbols": []}, {"world": "smoke", "symbols": []}]
    import random as rnd
    for seed in range(30):
        assert ws.fresh_world(["ink", "smoke", "aurora", "etching"], recent, rnd.Random(seed)) in ("aurora", "etching")
    assert ws.fresh_world(["ink", "smoke"], recent) in ("ink", "smoke")             # all used: any of them


def test_recent_dreams_come_from_the_memory_and_the_queue(claude):  # noqa: F811
    diary.remember({"id": "0badf00d", "title": "The clock", "world": "ink", "symbols": ["clock", "kite"]}, "c")
    ws.enqueue({**ws.new_scene("a river of keys", world="smoke", variants=1)[0], "symbols": ["key"],
                "added": "2999-01-01T00:00:00"})
    recent = ws.recent_dreams()
    assert [d["world"] for d in recent] == ["smoke", "ink"] and recent[1]["symbols"] == ["clock", "kite"]
    note = ws.recent_note(recent)
    assert "key, clock, kite" in note and "unless the impressions" in note
    assert ws.recent_note([{"world": "ink", "symbols": []}]) == ""
    claude.fake.reply = answer(json.dumps(plan()))
    s, how = ws.new_scene("a lamp in the snow", write=True, variants=1)
    assert how == "claude" and s["world"] not in ("smoke", "ink")
    assert "already showed: key, clock, kite" in json.dumps(claude.fake.calls[-1]["messages"])
