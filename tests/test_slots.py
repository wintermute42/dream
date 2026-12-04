"""#265: the movement sets of Dream Dance – what a set of sentences may say (three strengths, an accent's tolerance,
moves of one's own), how it becomes the rows of the dance table, the built-in sets that are never changed (a change is
a draft, saved as a new set – not through /ctl either), renaming, deleting and its undo, choosing a set (panel, MIDI,
scene), and the one-time migration of the tables and sets of earlier versions."""
import asyncio
import json
import os

import pytest

import dance
import playlists
import settings
from test_rights import client, no_ghost_sockets, saved_state, wait_until, ws_url  # noqa: F401  (the roles' devices; nothing left behind)

GOOD_ROW = {"id": "a1", "on": True, "src": "l.palm", "dst": "fx.kaleido", "curve": "soft", "in": [0.2, 0.9], "out": [0.0, 0.8],
            "smooth": 0.3, "origin": "own"}


@pytest.fixture
def slots(monkeypatch):
    """The tables and slots Dream holds come back afterwards (the file is the sandbox's: conftest)."""
    monkeypatch.setattr(dance, "tables", dance.default_tables())
    monkeypatch.setattr(dance, "slot_sets", {})
    monkeypatch.setattr(dance, "slot_use", "standard")
    monkeypatch.setattr(dance, "slot_drafts", {})
    yield dance
    if os.path.exists(dance.MAP_FILE):
        os.remove(dance.MAP_FILE)


def test_the_groups_are_the_engines_and_cover_every_effect():
    js = open(os.path.join(os.path.dirname(dance.__file__), "static", "dancemap.js")).read()
    for group, effects in dance.GROUPS.items():
        assert f"{group}: [{', '.join(repr(e) for e in effects)}]" in js, group     # the same groups in the engine
    assert sorted(dance.GROUP_OF) == sorted(playlists.FX)                        # every effect has its group, once


def test_the_built_in_sets_keep_the_rules():
    for name, s in dance.SLOT_SETS.items():
        assert dance.clean_slots(s) == s, name                                     # nothing to drop: every slot fits
        assert all(s["base"]) and all(s["accents"]) and len(s["hands"]) <= dance.MAX_HANDS
        base = {dance.GROUP_OF[x["fx"]] for x in s["base"]}
        assert len(base) == 2 and not base & {dance.GROUP_OF[x["fx"]] for x in s["accents"]}, name
    assert list(dance.SLOT_SETS) == ["standard", "waves", "fire"] == list(dance.SET_LABELS)   # the keys of earlier versions' sets
    js = open(os.path.join(os.path.dirname(dance.__file__), "static", "movecard.js")).read()
    for key, label in dance.SET_LABELS.items():
        assert f"['{key}', () => T('{label}')]" in js, key                         # the pages show them by the same names


def test_what_a_set_of_slots_may_say():
    clean = dance.clean_slots
    assert clean(None) is None and clean([]) is None
    # an empty set does not exist: nothing occupied is Standard's occupation
    assert clean({}) == dance.SLOT_SETS["standard"] and clean({"base": [None, None], "hands": []}) == dance.SLOT_SETS["standard"]
    got = clean({"base": [{"src": "energy", "fx": "waves", "amt": 7}, {"src": "open", "fx": "tunnel"}, {"src": "turn", "fx": "rgb"}],
                 "accents": [{"src": "g.wave", "fx": "waves"}, {"src": "g.nope", "fx": "rgb"}, {"src": "g.push", "fx": "nowhere"},
                             {"src": "g.push", "fx": "kaleido", "amt": "x"}, {"src": "g.circle", "fx": "hue", "amt": 0.2}],
                 "hands": ["light", "paint", "warp", "fly"]})
    assert got["base"] == [{"src": "energy", "fx": "waves", "amt": 1.0}, None]                  # same group as base 1: dropped; a third base: none
    assert got["accents"] == [None, None, None, None]                                            # taken, unknown gesture, unknown effect, odd strength
    assert got["hands"] == ["paint", "warp"]                                                     # known ones, at most two, in their order
    assert dance.slot_conflict({"base": [{"src": "energy", "fx": "trails", "amt": 1}, None], "accents": []}, "accents", 0, "feedback") == "base"
    assert dance.slot_conflict({"base": [{"src": "energy", "fx": "trails", "amt": 1}, None], "accents": []}, "base", 1, "feedback") == "group"
    assert dance.slot_conflict({"base": [{"src": "energy", "fx": "trails", "amt": 1}, None], "accents": []}, "base", 0, "feedback") is None   # its own place


def test_slots_become_rows_of_the_dance_table():
    s = dance.SLOT_SETS["fire"]
    rows = dance.compile_slots(s)
    assert dance.clean_rows(rows) == rows                                        # valid rows of the one table
    by = {r["id"]: r for r in rows}
    assert by["base0"]["src"] == "energy" and by["base0"]["dst"] == "fx.feedback" and by["base0"]["curve"] == "soft"
    assert by["base1"]["src"] == "height" and by["base1"]["in"] == [0.55, 1.0]  # Dream picks range and curve per movement
    assert [by[f"accent{i}"]["src"] for i in range(4)] == ["g.throw", "g.push", "g.circle", "g.wave"]
    # one strength per slot – and even the lowest acts visibly (the engine's minimum)
    low = dance.compile_slots(dance.clean_slots({"accents": [{"src": "g.throw", "fx": "tunnel", "amt": 0}]}))
    assert [r for r in low if r["id"] == "accent0"][0]["out"] == [0.0, dance.SLOT_MIN]
    assert by["accent0"]["out"][1] == 1.0
    # the hands in the picture are switches: only the chosen ones are on
    assert {r["id"]: r["on"] for r in rows if r["dst"].startswith("touch.") and r["id"] in dance.HANDS} == {
        "paint": False, "warp": True, "impulse": True, "light": False}
    assert all(r["origin"] == "slot" for r in rows)
    # turning as a base movement: both ways alike (the curve "v"), and no second row turns the effects
    turned = dance.compile_slots(dance.clean_slots({"base": [{"src": "turn", "fx": "mirror", "amt": 1}]}))
    assert [r["curve"] for r in turned if r["id"] == "base0"] == ["v"] and not any(r["dst"] == "fx.spin" for r in turned)


def test_a_strength_is_one_of_three_steps_each_clearly_seen():
    got = dance.clean_slots({"base": [{"src": "energy", "fx": "waves", "amt": 0.2}, {"src": "open", "fx": "kaleido", "amt": 0.3}],
                             "accents": [{"src": "g.throw", "fx": "trails", "amt": 0.8}]})
    assert [s["amt"] for s in got["base"]] + [got["accents"][0]["amt"]] == [0.0, 0.5, 1.0]     # light, medium, strong
    peaks = [dance.peak(a) for a in dance.STEPS]
    assert peaks == [dance.SLOT_MIN, 0.675, 1.0] and all(b - a > 0.3 for a, b in zip(peaks, peaks[1:]))   # light is seen, each step is another
    rows = {r["id"]: r for r in dance.compile_slots(got)}
    assert [rows["base0"]["out"][1], rows["base1"]["out"][1], rows["accent0"]["out"][1]] == peaks
    for s in dance.SLOT_SETS.values():                                           # the built-in sets use the steps
        assert {x["amt"] for w in ("base", "accents") for x in s[w]} <= set(dance.STEPS)


def test_an_accent_has_its_tolerance_and_may_be_a_move_of_ones_own():
    got = dance.clean_slots({"accents": [{"src": "g.throw", "fx": "tunnel"}, {"src": "g.m0a1b2c3d", "fx": "rgb", "tol": "loose"},
                                         {"src": "g.push", "fx": "hue", "tol": "sloppy"}, {"src": "g.mNOPE", "fx": "glitch"}]})
    assert got["accents"] == [{"src": "g.throw", "fx": "tunnel", "amt": 1.0, "tol": "normal"}, {"src": "g.m0a1b2c3d", "fx": "rgb", "amt": 1.0, "tol": "loose"}, None, None]
    assert dance.tolerance_of(got) == {"throw": "normal", "m0a1b2c3d": "loose"}  # what the stage's detector is told
    assert "tol" not in dance.clean_slots({"base": [{"src": "energy", "fx": "waves", "tol": "tight"}]})["base"][0]   # base movements have none
    js = open(os.path.join(os.path.dirname(dance.__file__), "static", "dance.js")).read()
    assert "const TOL = { tight: 0.75, normal: ON, loose: 0.45 };" in js and list(dance.TOLERANCES) == ["tight", "normal", "loose"]


def test_a_base_movement_may_be_one_of_ones_own_and_is_read_as_it_is():
    """#267: a taught base movement ("f.<its id>") is a base sentence like a built-in one – never an accent, and an own
    move never a base movement."""
    got = dance.clean_slots({"base": [{"src": "f.f0a1b2c3d", "fx": "waves", "amt": 1}, {"src": "g.m0a1b2c3d", "fx": "trails"}],
                             "accents": [{"src": "f.f0a1b2c3d", "fx": "rgb"}, {"src": "f.fNOPE", "fx": "hue"}]})
    assert got["base"] == [{"src": "f.f0a1b2c3d", "fx": "waves", "amt": 1.0}, None] and got["accents"] == [None] * 4
    assert dance.clean_slots({"base": [{"src": "f.f0a1b2c3d", "fx": "waves"}, {"src": "f.f0a1b2c3e", "fx": "trails"}]})["base"][1]["src"] == "f.f0a1b2c3e"
    row = next(r for r in dance.compile_slots(got) if r["id"] == "base0")
    # it is 0 … 1 already: Dream takes it straight, a little smoothed, its strength above the engine's minimum
    assert row == {"id": "base0", "on": True, "src": "f.f0a1b2c3d", "dst": "fx.waves", "curve": "lin", "in": [0.0, 1.0], "out": [0.0, 1.0],
                   "smooth": 0.2, "origin": "slot"}
    assert dance.clean_row(row) == row                                           # a row the table may hold
    assert dance.rows_to_slots([{**row, "id": "x"}])["base"][0]["src"] == "f.f0a1b2c3d"   # and the way back


def test_the_arms_own_sensor_has_a_base_movement_and_an_accent():
    """#279: a motion sensor on the arm (a StickS3): its rotation is a base movement – both ways alike, as turning –,
    its jolt an accent with a tolerance; neither the other way round. The stage knows both names (dance.js SOURCES)."""
    got = dance.clean_slots({"base": [{"src": "spin", "fx": "waves", "amt": 1}, {"src": "g.jolt", "fx": "trails"}],
                             "accents": [{"src": "g.jolt", "fx": "rgb", "tol": "loose"}, {"src": "spin", "fx": "hue"}]})
    assert got["base"] == [{"src": "spin", "fx": "waves", "amt": 1.0}, None]
    assert got["accents"] == [{"src": "g.jolt", "fx": "rgb", "amt": 1.0, "tol": "loose"}, None, None, None]
    assert dance.tolerance_of(got) == {"jolt": "loose"}
    rows = {r["id"]: r for r in dance.compile_slots(got)}
    assert rows["base0"]["src"] == "spin" and rows["base0"]["in"] == [-1.0, 1.0] and rows["base0"]["curve"] == "v"
    assert rows["accent0"]["src"] == "g.jolt" and rows["accent0"]["dst"] == "fx.rgb"
    assert dance.clean_row(rows["base0"]) == rows["base0"] and dance.clean_row(rows["accent0"]) == rows["accent0"]
    js = open(os.path.join(os.path.dirname(dance.__file__), "static", "dance.js")).read()
    assert "const ARM_GESTURES = ['jolt'];" in js and "'spin'" in js
    assert "spin" not in dance.BASE_SOURCES       # the measures of a dancer (#266) stay the camera's four


def test_a_change_is_a_draft_and_a_built_in_set_is_saved_as_a_new_set(slots):
    before = slots.builtin_slots()
    changed = {**before["waves"], "hands": ["light"]}
    assert slots.use_slots("waves") and slots.draft_slots("waves", changed)
    assert slots.slots_now()["hands"] == ["light"] and slots.slots_msg()["drafts"] == {"waves": slots.clean_slots(changed)}   # played at once
    assert slots.tables["dance"] == slots.compile_slots(slots.slots_now())         # the dance table is the draft
    assert slots.save_slots("waves") is False and slots.builtin_slots() == before and slots.SLOT_SETS == before   # never changed
    assert json.load(open(slots.MAP_FILE))["slots"] == {"use": "waves", "sets": {}}   # a draft is never in the file
    # the name is the dancer's: a valid one nobody has – never a number added silently
    for bad in ("waves", "Standard/2", "", "x" * 33, "Wild", "flowing", "STANDARD", slots.i18n.t("Flowing", "de")):   # nor a built-in's shown name
        assert slots.save_slots_as(bad, changed, "waves") is False, bad
    assert slots.save_slots_as("Waves – mine", changed, "waves")
    assert slots.slot_use == "Waves – mine" and slots.slot_drafts == {} and slots.slot_sets["Waves – mine"] == {"from": "waves", "slots": slots.clean_slots(changed)}
    assert slots.load_slots() == (slots.slot_sets, "Waves – mine")             # kept in the file, read back the same
    # an own set keeps its draft with "save"; "discard" throws a draft away; a draft that is the set is none
    assert slots.draft_slots("Waves – mine", before["fire"]) and slots.save_slots("Waves – mine")
    assert slots.all_slots()["Waves – mine"] == before["fire"] and slots.slot_drafts == {}
    assert slots.draft_slots("Waves – mine", before["standard"]) and slots.discard_slots("Waves – mine")
    assert slots.all_slots()["Waves – mine"] == before["fire"] and not slots.discard_slots("Waves – mine")
    assert slots.draft_slots("Waves – mine", before["fire"]) and slots.slot_drafts == {}
    # switching keeps a draft where it is: coming back brings the changes back
    assert slots.draft_slots("standard", changed) and slots.use_slots("fire") and slots.slots_now() == before["fire"]
    assert slots.use_slots("standard") and slots.slots_now() == slots.clean_slots(changed)


def test_an_own_set_is_renamed_and_deleted_and_the_deletion_undone(slots):
    assert slots.save_slots_as("Mine", slots.SLOT_SETS["fire"], "fire") and slots.save_slots_as("Other", slots.SLOT_SETS["waves"], "waves")
    assert slots.rename_slots("waves", "x") is False and slots.rename_slots("Mine", "Other") is False and slots.rename_slots("Mine", "a/b") is False
    assert slots.rename_slots("Mine", "other") is False and slots.rename_slots("Mine", "Wild") is False and slots.rename_slots("Mine", "mine")   # its own name in another case is its own
    assert slots.rename_slots("mine", "Mine")
    assert slots.draft_slots("Other", slots.SLOT_SETS["standard"]) and slots.rename_slots("Other", "Night – 2")
    assert slots.slot_use == "Night – 2" and "Night – 2" in slots.slot_drafts and "Other" not in slots.all_slots()   # its draft and its use go along
    kept = slots.slot_sets["Night – 2"]
    assert slots.delete_slots("Night – 2") and slots.slot_use == "waves" and slots.slot_drafts == {}   # back to the set it came from
    assert slots.delete_slots("standard") is False and slots.delete_slots("Night – 2") is False
    assert slots.save_slots_as("Night – 2", kept["slots"], kept["from"]) and slots.slot_sets["Night – 2"] == kept   # the undo
    assert slots.delete_slots("Mine") and slots.delete_slots("Night – 2") and slots.use_slots("standard")
    assert not os.path.exists(slots.MAP_FILE)                                    # nothing of the owner's left: no file


def test_a_deleted_move_leaves_the_accents(slots):
    own = {"accents": [{"src": "g.m0a1b2c3d", "fx": "rgb"}, {"src": "g.throw", "fx": "tunnel"}]}
    assert slots.save_slots_as("Mine", own, "standard") and slots.draft_slots("standard", own)
    assert slots.drop_source("g.m0a1b2c3d") is True
    assert slots.all_slots()["Mine"]["accents"][0] is None and slots.slot_drafts["standard"]["accents"][0] is None
    assert slots.all_slots()["Mine"]["accents"][1]["src"] == "g.throw" and slots.drop_source("g.m0a1b2c3d") is False


def test_a_deleted_base_movement_leaves_the_base_sentences(slots):
    """#267: deleting a taught base movement empties the sentences that had it – in every own set and every draft."""
    own = {"base": [{"src": "f.f0a1b2c3d", "fx": "waves"}, {"src": "energy", "fx": "trails"}], "accents": [{"src": "g.throw", "fx": "rgb"}]}
    assert slots.save_slots_as("Mine", own, "standard") and slots.draft_slots("fire", own)
    assert any(r["src"] == "f.f0a1b2c3d" for r in slots.tables["dance"])
    assert slots.drop_source("f.f0a1b2c3d") is True
    for s in (slots.all_slots()["Mine"], slots.load_slots()[0]["Mine"]["slots"], slots.slot_drafts["fire"]):
        assert s["base"][0] is None and s["base"][1]["src"] == "energy" and s["accents"][0]["src"] == "g.throw"
    assert not any(r["src"] == "f.f0a1b2c3d" for r in slots.tables["dance"]) and slots.drop_source("f.f0a1b2c3d") is False


def test_slots_in_a_broken_file_are_no_slots(slots):
    os.makedirs(os.path.dirname(slots.MAP_FILE), exist_ok=True)
    for broken in ('{"slots": 7}', '{"slots": {"sets": {"waves": {"slots": {}}}, "use": "waves"}}', '{"slots": {"sets": [], "use": "gone"}}',
                   '{"slots": {"sets": {"a/b": {"slots": {}}, "ok": 7}}}'):
        with open(slots.MAP_FILE, "w") as f:
            f.write(broken)
        own, use = slots.load_slots()
        assert own == {} and use in ("standard", "waves"), broken


def _talk(server, role, *msgs):
    with client(server, role).websocket_connect(ws_url(server, "/ctl", role)) as ws:
        assert ws.receive_json()["role"] == role
        for m in msgs:
            ws.send_text(json.dumps(m))
        ws.send_text(json.dumps({"set": {"prompt": "after the slots"}}))
        if role != "eyes":
            wait_until(lambda: server.hub.state["prompt"] == "after the slots")
        else:
            ws.send_text(json.dumps({"feed": {"cam": False}}))


@pytest.mark.parametrize("role", ["local", "control", "guest", "eyes"])
def test_no_device_overwrites_a_built_in_set_through_ctl(server, slots, saved_state, role):
    before = slots.builtin_slots()
    _talk(server, role, {"dance_slots": {"op": "draft", "name": "standard", "slots": {"base": [{"src": "energy", "fx": "glitch"}]}}},
          {"dance_slots": {"op": "save", "name": "standard"}}, {"dance_slots": {"op": "delete", "name": "waves"}},
          {"dance_slots": {"op": "rename", "name": "fire", "as": "Mine"}}, {"dance_slots": {"op": "save_as", "name": "standard", "slots": {}, "from": "fire"}})
    assert server.dance.builtin_slots() == before and server.dance.slot_sets == {}
    assert ("standard" in server.dance.slot_drafts) is (role in ("local", "control"))   # a draft is a hand's change, played – never kept


@pytest.mark.parametrize("role,may", [("local", True), ("control", True), ("guest", False), ("eyes", False)])
def test_only_control_and_this_mac_change_and_save_slots(server, slots, saved_state, role, may):
    _talk(server, role, {"set": {"dance_set": "fire"}},
          {"dance_slots": {"op": "draft", "name": "fire", "slots": {"accents": [{"src": "g.wave", "fx": "pixel", "amt": 0.5, "tol": "tight"}]}}},
          {"dance_slots": {"op": "save_as", "name": "Fire – mine", "slots": {"accents": [{"src": "g.wave", "fx": "pixel", "amt": 0.5, "tol": "tight"}]}, "from": "fire"}})
    if may:
        assert server.dance.all_slots()["Fire – mine"]["accents"][0] == {"src": "g.wave", "fx": "pixel", "amt": 0.5, "tol": "tight"}
        assert server.dance.slot_use == "Fire – mine" and server.hub.state["dance_set"] == "Fire – mine"   # in use, and the setting says so
        assert server.dance.tables["dance"] == dance.compile_slots(server.dance.all_slots()["Fire – mine"]) and server.dance.slot_drafts == {}
    else:
        assert server.dance.slot_sets == {} and server.dance.slot_drafts == {}


def test_the_dance_table_is_never_set_by_hand(server, slots, saved_state):
    """#265: the dance's table is its set's – a page that sends rows for it (or for no mode) changes nothing."""
    before = dict(server.dance.tables)
    _talk(server, "control", {"dance_map": [GOOD_ROW], "mode": "dance"}, {"dance_map": [GOOD_ROW]}, {"dance_map": "reset", "mode": "dance"})
    assert server.dance.tables == before and not os.path.exists(slots.MAP_FILE)
    assert slots.set_rows([GOOD_ROW], "dance") == before["dance"] and slots.tables == before
    _talk(server, "control", {"dance_map": [GOOD_ROW], "mode": "mood"})        # the mood's table is changed row by row
    assert server.dance.tables["mood"] == [GOOD_ROW] and server.dance.tables["dance"] == before["dance"]


def test_every_device_is_told_the_slots(server, slots):
    with client(server, "control").websocket_connect(ws_url(server, "/ctl", "control")) as ws:
        got = [ws.receive_json() for _ in range(7)]
    (told,) = [m["dance"]["slots"] for m in got if "slots" in m.get("dance", {})]
    assert told["use"] == "standard" and told["sets"] == ["standard", "waves", "fire"] and told["own"] == []
    assert set(told["data"]) == set(told["sets"]) and told["tol"] == dance.tolerance_of(dance.SLOT_SETS["standard"])
    (table,) = [m["dance"]["map"] for m in got if "map" in m.get("dance", {})]
    assert table == dance.compile_slots(dance.SLOT_SETS["standard"])


def test_the_scene_and_midi_choose_sets(server, slots, saved_state):
    asyncio.run(server.hub.apply({"dance_set": "fire"}))
    assert server.dance.slot_use == "fire" and server.dance.tables["dance"] == dance.compile_slots(dance.SLOT_SETS["fire"])
    assert server.inputs.next_set("") == "standard"                              # after fire: round again
    asyncio.run(server.hub.apply({"dance_set": "no such set"}))
    assert server.dance.slot_use == "fire"
    assert slots.save_slots_as("Mine", dance.SLOT_SETS["waves"], "waves") and server.inputs.next_set("fire") == "standard"   # from the one in use
    asyncio.run(server.hub.apply({"dance_set": "standard"}))
    assert server.inputs.next_set("standard") == "waves"


def test_an_accent_of_a_move_of_ones_own_brings_its_prompt_piece():
    rows = dance.compile_slots(dance.clean_slots({"accents": [{"src": "g.m0a1b2c3d", "fx": "rgb", "amt": 0.5}, {"src": "g.throw", "fx": "tunnel"}]}))
    pieces = [r for r in rows if r["dst"] == "ai.piece"]
    assert [(r["src"], r["out"][1]) for r in pieces] == [("g.m0a1b2c3d", dance.peak(0.5))]   # only the own move's, as strong as its sentence


# ---------- #265: the tables and sets of earlier versions become sets, once ----------
OWN_TABLE = [
    {"id": "e", "src": "energy", "dst": "fx.waves", "in": [0.1, 0.8], "out": [0.0, 0.9]},            # strong → strong
    {"id": "o", "src": "open", "dst": "fx.tunnel", "out": [0.0, 0.6]},                                # the same group as e: dropped
    {"id": "k", "src": "g.circle", "dst": "fx.mirror", "out": [0.0, 1.0]},                            # the group of a base movement: dropped
    {"id": "h", "src": "height", "dst": "fx.kaleido", "out": [0.0, 0.5]},                             # weak → light
    {"id": "t", "src": "g.throw", "dst": "fx.feedback", "out": [0.0, 1.0]},
    {"id": "w", "src": "g.wave", "dst": "fx.trails", "out": [0.0, 0.7]},                              # 0.7 → medium
    {"id": "m", "src": "g.m0a1b2c3d", "dst": "fx.glitch", "out": [0.0, 0.7]},                         # a move of one's own → medium
    {"id": "x", "src": "g.throw", "dst": "fx.hue", "out": [0.0, 0.4]},                                # throw has its sentence
    {"id": "f", "src": "l.palm", "dst": "fx.rgb"},                                                    # a finger value: no sentence
    {"id": "s", "src": "energy", "dst": "ai.strength"},                                               # an AI slider: no sentence
    {"id": "off", "on": False, "src": "g.push", "dst": "fx.pixel"},                                   # switched off: none
    {"id": "p", "src": "present", "dst": "touch.light", "out": [0.0, 1.0]},
    {"id": "q", "src": "present", "dst": "touch.impulse", "out": [0.0, 0.5]},
    {"id": "r", "src": "present", "dst": "touch.paint", "out": [0.0, 0.8]},                           # a third hand: the weakest goes
]


ROW = {r["id"]: r for r in OWN_TABLE}


def _old_file(data):
    os.makedirs(os.path.dirname(dance.MAP_FILE), exist_ok=True)
    with open(dance.MAP_FILE, "w") as f:
        f.write(data if isinstance(data, str) else json.dumps(data))


def test_a_table_becomes_a_set_of_sentences():
    got = dance.rows_to_slots(OWN_TABLE)
    assert got["base"] == [{"src": "energy", "fx": "waves", "amt": 1.0}, {"src": "height", "fx": "kaleido", "amt": 0.0}]
    assert got["accents"] == [{"src": "g.throw", "fx": "feedback", "amt": 1.0, "tol": "normal"},
                              {"src": "g.wave", "fx": "trails", "amt": 0.5, "tol": "normal"},
                              {"src": "g.m0a1b2c3d", "fx": "glitch", "amt": 0.5, "tol": "normal"}, None]
    assert got["hands"] == ["paint", "light"] and dance.clean_slots(got) == got   # the two strongest, a valid set
    assert dance.rows_to_slots([]) is None and dance.rows_to_slots([ROW["f"], ROW["s"], ROW["off"]]) is None   # nothing to say
    many = [{"id": f"a{i}", "src": src, "dst": "fx." + fx, "out": [0.0, 0.4 + i / 20]}
            for i, (src, fx) in enumerate([("g.throw", "rgb"), ("g.push", "glitch"), ("g.wave", "pixel"), ("g.circle", "raster"), ("g.accordion", "hue")])]
    over = dance.rows_to_slots(many)                                             # five accents for four places: the strongest four
    assert [a["src"] for a in over["accents"]] == ["g.accordion", "g.circle", "g.wave", "g.push"] and over["base"] == [None, None]


def test_a_typical_file_of_the_version_before_becomes_sets_once(slots):
    _old_file({"version": 2, "tables": {"mood": [GOOD_ROW], "dance": OWN_TABLE},
               "sets": {"Night": OWN_TABLE[:4], "Wild": OWN_TABLE[2:6], "Empty": [ROW["f"]], "_odd": OWN_TABLE[:2]}})
    tables, own, use, old = slots.load()
    assert old and tables["mood"] == [GOOD_ROW]                                  # the mood's table stays as it was
    table = slots.i18n.t("My table")
    assert list(own) == [table, "Night", "Wild 2", "odd"]                       # "Wild" is a built-in set's name; nothing in "Empty"
    assert own[table] == {"from": "standard", "slots": slots.rows_to_slots(OWN_TABLE)} and use == table   # the table in use is the set in use
    assert own["Night"]["slots"] == slots.rows_to_slots(OWN_TABLE[:4])
    # the first start after the update writes the file anew – in today's version, without the old sets and table
    monkey = {k: v for k, v in zip(("tables", "slot_sets", "slot_use", "_migrate_now", "_had_tables"), slots._start())}
    for k, v in monkey.items():
        setattr(slots, k, v)
    slots._act(); slots.keep()
    data = json.load(open(slots.MAP_FILE))
    assert data["version"] == slots.VERSION and set(data) == {"version", "tables", "slots"} and set(data["tables"]) == {"mood", "flowtrack"}
    assert data["slots"] == {"use": table, "sets": own}
    assert slots.load()[1:] == (own, table, False)                              # read again: nothing is migrated twice
    assert slots.tables["dance"] == slots.compile_slots(own[table]["slots"])


@pytest.mark.parametrize("table,use", [(dance.OLD_DANCE_ROWS + dance.TOUCH_ROWS, "standard"),
                                       (dance.OLD_SET_ROWS["fire"] + dance.TOUCH_ROWS, "fire"), (None, "standard")])
def test_a_built_in_table_is_no_set_of_its_own(slots, table, use):
    _old_file({"version": 2, "tables": {"dance": table} if table else {}})
    assert slots.load()[1:] == ({}, use, True)                                   # the set it was is in use – nothing new


def test_the_table_of_an_own_set_chooses_that_set(slots):
    _old_file({"version": 2, "tables": {"dance": OWN_TABLE[:4]}, "sets": {"Night": OWN_TABLE[:4]}})
    assert slots.load()[1:] == ({"Night": {"from": "standard", "slots": slots.rows_to_slots(OWN_TABLE[:4])}}, "Night", True)


def test_the_one_table_of_235_becomes_a_set(slots):
    _old_file({"version": 1, "rows": OWN_TABLE[:4]})
    _, own, use, old = slots.load()
    assert old and list(own) == [use] and own[use]["slots"]["hands"] == ["paint", "warp"]   # the hands of the rows that joined it


def test_names_never_collide_with_the_built_in_sets_or_each_other(slots):
    have = {"My table": {"from": "standard", "slots": slots.SLOT_SETS["waves"]}}
    own, use = slots.migrate({"tables": {"dance": OWN_TABLE}, "sets": {"standard": OWN_TABLE, "FLOWING": OWN_TABLE, slots.i18n.t("Flowing", "de"): OWN_TABLE,
                                                                       "Night": OWN_TABLE, "night": OWN_TABLE}}, have)
    names = list(own)
    assert names[0] == "My table" and own["My table"] == have["My table"]       # what the file had stays as it was
    assert "standard" not in names and "FLOWING" not in names and slots.i18n.t("Flowing", "de") not in names and "Night" in names
    assert len({n.casefold() for n in names}) == len(names) and all(slots.clean_slot_name(n) == n for n in names)
    assert use in own and use != "My table"


def test_an_over_full_file_takes_no_more_sets_than_there_may_be(slots):
    _old_file({"version": 2, "tables": {"dance": OWN_TABLE}, "sets": {f"s{i}": OWN_TABLE[:4] for i in range(40)}})
    own = slots.load()[1]
    assert len(own) == slots.MAX_SETS and slots.i18n.t("My table") in own


@pytest.mark.parametrize("broken", ["{not json", "[1, 2]", '{"version": 99, "tables": {"dance": []}}', '{"version": "2"}',
                                    '{"version": 2, "tables": 7, "sets": 3}', '{"version": 2, "tables": {"dance": 7}, "sets": {"a": 7}}', "[" * 100000, ""])
def test_a_broken_or_unknown_file_is_the_built_in_sets(slots, broken):
    _old_file(broken)
    tables, own, use, _ = slots.load()
    assert own == {} and use == "standard" and tables == {m: dance.default_tables()[m] for m in dance.TABLE_MODES}
    assert open(slots.MAP_FILE).read() == broken                                # never written over by reading it


def test_an_empty_file_of_the_version_before_is_nothing_to_migrate(slots):
    _old_file({"version": 2})
    assert slots.load()[1:] == ({}, "standard", True)


def test_a_set_chosen_among_the_sentences_already_stays_in_use(slots):
    """A file that has sets of sentences beside an own table: the set chosen there stays in use, the table becomes a
    set beside it."""
    own = {"Night": {"from": "fire", "slots": slots.SLOT_SETS["fire"]}}
    _old_file({"version": 2, "tables": {"dance": OWN_TABLE}, "slots": {"use": "Night", "sets": own}})
    _, got, use, old = slots.load()
    assert old and use == "Night" and list(got) == ["Night", slots.i18n.t("My table")] and got["Night"] == own["Night"]
