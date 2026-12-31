"""#381: the stage plan of a music video (stageplan.py) – pure, from an invented song, storyboard and brief.
Every rule that was measured on the stage is held here one by one; nothing of a real video is in these tests."""
import json

import pytest

import stageplan as sp

BAR = 2.0


def song(**kw) -> dict:
    """An invented song: 120 BPM, 72 bars; a long break before bar 8, a short one before bar 40."""
    return {"v": 1, "bpm": 120, "beat": 0.5, "origin": 0.0, "bars": 72, "duration": 144.0,
            "drops": [{"bar": 8, "after": 8, "big": True}, {"bar": 40, "after": 4, "big": False}],
            "hits": [[b * 4 + 1.5, 0.95] for b in range(72)], "marks": [{"beat": 77}, {"beat": 130}, {"beat": 190, "to": 198}, {"beat": 232}],
            **kw}


def motif(bar, words, **kw):
    return {"id": f"m{bar}", "bar": bar, "kind": "still", "prompt": words, **kw}


def photo(bar, name):
    return {"id": f"p{bar}", "bar": bar, "kind": "photo", "photo": name}


def board(*extra) -> dict:
    return {"v": 1, "title": "Paper harbour", "idea": "boats of paper sail home", "look": "ink and gold leaf",
            "chapters": [{"title": "Fog", "bar": 0, "why": "the harbour waits"}, {"title": "Sails", "bar": 8, "why": "the boats leave"},
                         {"title": "Lanterns", "bar": 40, "why": "the night comes"}],
            "shots": [motif(0, "A harbour of paper boats in thick fog, a lighthouse of glass far out"),
                      motif(4, "Gulls of folded paper circling a mast"),
                      motif(8, "A fleet of paper boats setting sail on a sea of ink, gold leaf on the waves"),
                      photo(12, "quay.jpg"),
                      motif(16, "Kites shaped like fish above the roofs of a harbour town"),
                      photo(22, "crew.jpg"),
                      motif(26, "A whale of blue paper rising beside a small boat"),
                      photo(32, "tower.jpg"),
                      motif(36, "Ropes and anchors drawn in chalk on a dark wall"),
                      motif(40, "A thousand lanterns drifting on black water, their light in long streaks"),
                      photo(46, "deck.jpg"),
                      motif(52, "A lighthouse beam sweeping over waves of glass"),
                      motif(60, "The paper boats asleep at the quay under a sky of stars"), *extra],
            "accents": []}


FACTS = {"quay.jpg": {"faces": False, "upright": False}, "crew.jpg": {"faces": True, "upright": False},
         "tower.jpg": {"faces": False, "upright": True}, "deck.jpg": {"faces": False, "upright": False}}
TOLD = {"quay.jpg": "an empty quay with coiled ropes at noon", "crew.jpg": "three sailors at a table on deck",
        "tower.jpg": "a white lighthouse against a blue sky", "deck.jpg": "a wooden deck with a brass bell"}


def build(brief=None, an=None, story=None, facts=FACTS):
    return sp.build(an or song(), story or board(), brief, facts, TOLD)


def cues_at(made, t, key=None):
    return [c for c in made["plan"]["cues"] if abs(c["at"] - t) < 1e-6 and (key is None or key in c)]


def part_of(made, name):
    return next(p for p in made["parts"] if p["shot"].get("photo") == name)


def pins(made, name):
    return sorted((c["at"], v) for c in made["plan"]["cues"] for k, v in (c.get("pin") or {}).items() if k == name)


# ---------- the layout ----------
def test_motifs_and_photos_take_turns_on_the_bar_grid_and_a_drop_brings_a_motif():
    made = build()
    parts = made["parts"]
    assert [p["bar"] for p in parts] == sorted(p["bar"] for p in parts) and parts[0]["bar"] == 0
    assert sum(p["bars"] for p in parts) == 72 and all(p["bars"] == int(p["bars"]) for p in parts)
    assert all(p["bars"] == sp.BARS["photo"] for p in parts if p["shot"]["kind"] == "photo")
    assert not any(a["shot"]["kind"] == "photo" and b["shot"]["kind"] == "photo" for a, b in zip(parts, parts[1:]))
    for bar in (0, 8, 40):                                    # the beginning and each drop
        assert next(p for p in parts if p["bar"] == bar)["shot"]["kind"] != "photo"
    assert sp.check(made) == [] and made["notes"] == []
    assert json.loads(json.dumps(made["plan"])) == made["plan"]   # (what the harness reads)


def test_the_songs_own_beginning_moves_every_time():
    late = build(an=song(origin=0.25))
    plain = build()
    assert [c["shows"] for c in late["plan"]["chapters"]] == [round(c["shows"] + 0.25, 3) for c in plain["plan"]["chapters"]]
    assert late["breaks"][0] == {"from": 2.25, "to": 16.25}   # (a break at the very beginning starts a bar in)
    for odd in (0.016, 0.25, 0.3337):                         # the rules count on the bar grid: every choice stays the same
        late = build({"shadows": [{"at": 6.0 + odd, "look": "ripples", "secs": 4}]}, an=song(origin=odd))
        plain = build({"shadows": [{"at": 6.0, "look": "ripples", "secs": 4}]})
        assert len(late["plan"]["cues"]) == len(plain["plan"]["cues"])
        for c, d in zip(late["plan"]["cues"], plain["plan"]["cues"]):
            assert {k: v for k, v in c.items() if k != "at"} == {k: v for k, v in d.items() if k != "at"}
            assert abs(c["at"] - (d["at"] + odd if d["at"] else 0)) < 2e-3
        assert late["plan"]["chapters"][0]["at"] == 0 and abs(late["end"] - plain["end"]) < 1e-9   # (the song is as long as it is)


# ---------- a photo ----------
def test_a_photo_is_chosen_ahead_and_stays_the_input_until_its_part_ends():
    made = build()
    for name in FACTS:
        p = part_of(made, name)
        S, E = p["at"], p["at"] + p["s"]
        first = cues_at(made, S - sp.LEAD_S, "picture")[0]
        assert first["picture"] == "photos/" + name and first["pin"]["mix"] == 0.2
        assert first["pin"]["strength"] == ("=0.15" if FACTS[name]["faces"] else "=0.3")
        over = [c for c in made["plan"]["cues"] if c.get("input") == "dream" and S - 3 <= c["at"] <= E]
        assert len(over) == 1 and over[0]["at"] >= E - 2.5 and over[0]["set"] == {"edges": "0"}
        # never without a ground: the words of the motif that follows are wished before the dream takes over
        nxt = next(c for c in made["plan"]["chapters"] if c["shows"] == E)
        assert nxt["at"] == E - sp.AFTER_S < over[0]["at"]
        chapter = next(c for c in made["plan"]["chapters"] if c.get("photo") == name)
        assert chapter["move"] == "still" and chapter["at"] == S - sp.LEAD_S


def test_a_photo_with_people_is_handed_over_in_one_stroke():
    made = build()
    p = part_of(made, "crew.jpg")
    H = p["at"] + p["s"] - 0.8
    assert cues_at(made, H, "input")[0]["pin"]["strength"] == "<=0.35"
    strength = [x for x in pins(made, "strength") if H <= x[0] <= H + 4]
    assert strength == [(H, "<=0.35"), (round(H + 0.05, 3), "=1"), (round(H + 3.2, 3), "<=0.35"), (round(H + 3.5, 3), None)]
    # the kept persons fade while the stroke paints (let go at once, a picture painted from the photo was still on its way)
    gone = [(round(c["at"] - H, 2), c["write"]["faces.json"]) for c in made["plan"]["cues"] if "write" in c and H <= c["at"] <= H + 2]
    assert gone == [(0.45, {"amt": 0.66, "people": 0.66}), (0.75, {"amt": 0.33, "people": 0.33}), (1.05, {"amt": 0})]
    plain = part_of(made, "quay.jpg")
    H = plain["at"] + plain["s"] - 2.5
    assert [x for x in pins(made, "strength") if H <= x[0] <= H + 4] == [(H, "<=0.35"), (H + 3.5, None)]


def test_people_are_kept_and_the_ai_takes_more_around_them_than_of_a_plain_photo():
    made = build()
    p = part_of(made, "crew.jpg")
    S = p["at"]
    held = [(round(at - S, 2), v) for at, v in pins(made, "strength") if S - 4 < at < S + 5]
    assert held == [(-3.0, "=0.15"), (0.4, "=0.42"), (0.45, "=0.5"), (2.0, "=0.5"), (2.05, "=0.68"), (4.0, "=0.76")]
    # kept from the moment the photo is set, and the AI takes little until it stands: nobody is painted anew while it comes
    writes = [(round(c["at"] - S, 2), c["write"]["faces.json"]) for c in made["plan"]["cues"] if "write" in c and S - 4 <= c["at"] <= S + 1]
    assert writes == [(-2.95, {"amt": 1.0, "people": 1.0})]
    q = part_of(made, "quay.jpg")["at"]
    assert [(round(at - q, 2), v) for at, v in pins(made, "strength") if q - 4 < at < q + 5][-2:] == [(2.05, "=0.6"), (3.5, "=0.72")]
    assert not any("people" in c["write"]["faces.json"] for c in made["plan"]["cues"] if "write" in c and q - 1 <= c["at"] <= q + 1)
    far = build({"photos": {"quay": {"far": True}}})         # people too far away to be found: said by the brief
    assert (round(q + 4.0, 3), "=0.76") in pins(far, "strength")
    # people the keeper does not all find (blurred, cut by the frame): said by the brief, the dream stays gentle on them
    soft = build({"photos": {"crew": {"gentle": True}}})
    assert [(round(at - S, 2), v) for at, v in pins(soft, "strength") if S - 4 < at < S + 5][-3:] == [(0.45, "=0.5"), (2.0, "=0.5"), (2.05, "=0.34")]
    assert cues_at(soft, round(S + 2.05, 3), "pin")[0]["set"] == {"edges_scale": 0.7}


def test_the_camera_only_moves_in_slowly_and_an_upright_photo_gets_painted_sides_without_figures():
    made = build({"photos": {"tower": {"bold_sides": True}}})
    zoom = lambda name: cues_at(made, part_of(made, name)["at"] - sp.LEAD_S, "picture")[0]["pin"]["zoom"]
    assert (zoom("tower.jpg"), zoom("crew.jpg"), zoom("quay.jpg")) == ("=0.004", "=0.006", "=0.008")
    assert made["sides"] == [{"file": "tower.jpg", "words": "the same place continued beside it, plants, lights and sky, nobody there", "strength": 0.93}]
    own = build({"look": "ink and gold leaf", "photos": {"tower": {"sides": "cliffs and sea birds, nobody there"}}})
    assert own["sides"] == [{"file": "tower.jpg", "words": "cliffs and sea birds, nobody there, ink and gold leaf"}]
    assert next(c for c in made["plan"]["chapters"] if c.get("photo") == "tower.jpg")["upright"] is True


def test_what_the_brief_says_of_a_photo():
    made = build({"photos": {"quay": {"more": "the ropes uncoil into sea snakes of ink"}, "deck": {"gentle": True},
                             "crew": {"around": "sails and gulls behind a table on deck"}}})
    q = part_of(made, "quay.jpg")["at"]
    assert next(c for c in made["plan"]["chapters"] if c.get("photo") == "quay.jpg")["motif"].startswith("the ropes uncoil")
    assert [(round(at - q, 2), v) for at, v in pins(made, "strength") if q < at < q + 5] == [(0.4, "=0.42"), (2.0, "=0.5"), (3.5, "=0.62")]
    d = part_of(made, "deck.jpg")["at"]
    assert [v for at, v in pins(made, "strength") if d < at < d + 5] == ["=0.42", "=0.5"]      # (it stays nearly as it is)
    assert next(c for c in made["plan"]["chapters"] if c.get("photo") == "crew.jpg")["motif"].startswith("sails and gulls")
    assert next(c for c in build()["plan"]["chapters"] if c.get("photo") == "crew.jpg")["motif"].startswith("three sailors")


def test_the_dream_as_material_lies_on_a_photo_that_stands_as_it_is():
    made = build({"photos": {"deck": {"material": "a night sky of drifting embers"}}})
    p = part_of(made, "deck.jpg")
    S, E = p["at"], p["at"] + p["s"]
    assert not [x for x in pins(made, "strength") if S < x[0] < E - 2]
    assert cues_at(made, S - 0.5, "set")[0] == {"at": S - 0.5, "set": {"body_look": "dream"}, "pin": {"body_amt": 0.85, "body_grow": 0.3}}
    assert (E - 4.5, 0) in pins(made, "body_amt") and cues_at(made, E - 1.5, "input")
    assert next(c for c in made["plan"]["chapters"] if c.get("photo") == "deck.jpg")["faces"] is False


def test_pictures_that_take_a_photos_place_while_it_stands():
    made = build({"photos": {"quay": {"steps": [[0.5, "quay-b.jpg"], [2.5, "quay-c.jpg"]]}}})
    S = part_of(made, "quay.jpg")["at"]
    assert [c["picture"] for c in made["plan"]["cues"] if "picture" in c and S <= c["at"] <= S + 3] == ["photos/quay-b.jpg", "photos/quay-c.jpg"]


# ---------- a motif ----------
def test_a_motif_names_its_medium_first_and_its_marks_last_and_no_style_of_the_model_lies_on_it():
    made = build({"media": [["Woodcut", "bold carved lines"], ["Gouache on black paper", "chalky strokes"]]})
    motifs = [c for c in made["plan"]["chapters"] if not c.get("photo")]
    assert motifs[0]["motif"] == "Woodcut, A harbour of paper boats in thick fog, a lighthouse of glass far out, bold carved lines"
    bare = lambda m: next((m[len(v):] for v in sp.VIEWS if m.startswith(v)), m)
    assert {bare(c["motif"]).split(",")[0] for c in motifs} == {"Woodcut", "Gouache on black paper"}
    assert all(c["style"] == "" and c["body"] == "" and c["inspire"] == [] and len(c["motif"].split()) <= sp.WORDS for c in motifs)
    plain = build({"media": [], "look": "ink and gold leaf"})
    assert plain["plan"]["chapters"][0]["motif"].endswith("far out, ink and gold leaf")
    per = build({"media": {"Fog": [["Etching", "fine lines"]]}, "look": "ink"})
    assert per["plan"]["chapters"][0]["motif"].startswith("Etching, ") and "Etching" not in per["plan"]["chapters"][-1]["motif"]
    assert build()["plan"]["chapters"][0]["motif"].startswith(sp.MEDIA[0][0] + ", ")           # (the proven media by default)


def test_a_motif_that_stands_long_is_seen_anew_at_its_middle():
    made = build()
    again = [c for c in made["plan"]["chapters"] if c["title"].endswith("· again")]
    assert again and all(any(v in c["motif"] for v in sp.VIEWS) for c in again)
    for c in again:
        p = next(p for p in made["parts"] if p["at"] < c["shows"] < p["at"] + p["s"])
        assert p["s"] >= sp.GROW_S and c["shows"] == p["at"] + BAR * round(p["bars"] / 2) and c["at"] == c["shows"] - sp.WISH_S
        first = next(x for x in made["plan"]["chapters"] if x["shows"] == p["at"])
        assert first["move"] != c["move"] and p["bar"] not in (0, 8, 40) and p["bar"] + p["bars"] not in (8, 40)
    assert [c["motif"][:9] for c in again[:2]] == ["Close-up:", "Seen from"]


def test_a_brief_writes_a_motif_anew_and_gives_it_a_medium_of_its_own():
    made = build({"motifs": {"26": {"words": "A whale of folded maps breaching", "medium": ["Etching", "fine lines"]}, "52": "A beam of light over glass waves"}})
    assert any(c["motif"] == "Etching, A whale of folded maps breaching, fine lines" for c in made["plan"]["chapters"])
    assert any("A beam of light over glass waves" in c["motif"] for c in made["plan"]["chapters"])
    assert sp.check(build({"motifs": {"27": "nothing is there"}})) == ["stage.json: motifs: no motif at bar 27"]


# ---------- breaks, drops, accents ----------
def test_only_a_big_drop_is_the_stages_and_a_short_ones_chapter_is_wished_ahead():
    made = build()
    assert made["plan"]["breaks"] == [{"from": 2.0, "to": 16.0}] and made["breaks"][1] == {"from": 72.0, "to": 80.0}
    big = next(c for c in made["plan"]["chapters"] if c["shows"] == 16.0)
    small = next(c for c in made["plan"]["chapters"] if c["shows"] == 80.0)
    assert big["at"] == 16.0 and small["at"] < 80.0 and big["light"] == small["light"] == ""       # (a drop's motif comes plain)
    own = build({"breaks": [{"from": 20, "to": 28}]})
    assert own["plan"]["breaks"] == [{"from": 40.0, "to": 56.0}]


def test_the_dreams_own_share_is_capped_and_lower_in_a_break():
    made = build()
    mix = pins(made, "mix")
    assert mix[0] == (0, sp.MIX_TOP) and (2.0, sp.MIX_BREAK) in mix and (16.0, sp.MIX_TOP) in mix and (80.0, sp.MIX_TOP) in mix
    held = build(story=board(), an=song(drops=[{"bar": 20, "after": 8, "big": True}]))   # the dream takes a photo over inside a break
    p = part_of(held, "quay.jpg")
    H = p["at"] + p["s"] - 2.5
    assert cues_at(held, H, "input")[0]["pin"]["mix"] == sp.MIX_BREAK
    calm = [c for c in cues_at(held, H) if c.get("pin", {}).get("zoom") == "=0.002"]
    assert calm and cues_at(held, H + 5)[0]["pin"] == {"zoom": None, "rot": None, "drift": None}


def test_the_forms_along_the_contours_are_a_short_accent_only():
    made = build()
    assert all(c["body"] == "" for c in made["plan"]["chapters"])
    starts = [c["at"] + 1.5 for c in made["plan"]["cues"] if "body_look" in (c.get("set") or {})]
    assert starts and all(b - a >= sp.FORMS_APART_S for a, b in zip(starts, starts[1:]))
    faces = part_of(made, "crew.jpg")
    for t0 in starts:
        assert not (faces["at"] - sp.LEAD_S <= t0 + 5.3 and t0 - 1.5 <= faces["at"] + faces["s"] + 1)
        assert not any(0 <= t0 - b["to"] < 6 for b in made["breaks"]) and t0 + 5.3 <= 144 - sp.QUIET_END_S
        amt = [v for at, v in pins(made, "body_amt") if t0 - 1.6 <= at <= t0 + 2.6]
        assert amt[:3] == [0.5, 0.6, 0]                        # they come, swell and go within four seconds
    none = build({"chapters": {t: {"body": ""} for t in ("Fog", "Sails", "Lanterns")}})
    assert not any("body_look" in (c.get("set") or {}) for c in none["plan"]["cues"])


def test_calls_and_drums_get_a_glow_a_turn_or_light_through_the_depth():
    made = build()
    cmds = [(c["at"], c["cmd"]) for c in made["plan"]["cues"] if "cmd" in c]
    assert (16.0, {"flash": 0.5}) in cmds and (80.0, {"flash": 0.5}) in cmds          # a drop glows
    assert (95.0, {"flash": 0.15}) in cmds and (95.0, 0.13) in pins(made, "depth_light") and (96.0, 0.4) in pins(made, "depth_light")   # a long call: light for as long as it lasts
    assert sum(1 for at, c in cmds if c == {"flash": 0.05}) >= 4                      # the drums where the beat is held
    assert all(at < 16 or 72 <= at < 80 for at, c in cmds if c == {"flash": 0.05})
    assert any("jolt" in c or c.get("flash") == 0.4 for at, c in cmds)


def test_shadows_come_only_where_nothing_else_leads_the_light_and_no_photo_stands():
    ok = build({"shadows": [{"at": 6.0, "look": "ripples", "secs": 4}]})
    assert sp.check(ok) == [] and cues_at(ok, 6.0)[0]["set"] == {"depth_gobo_look": "ripples"}
    bad = build({"shadows": [{"at": part_of(ok, "quay.jpg")["at"] + 1, "look": "canopy"}]})
    assert any("a photo stands there" in b for b in sp.check(bad))


# ---------- the gate ----------
def test_the_gate_names_a_person_in_a_motif_and_its_place():
    def with_motif(words, brief=None):
        st = board()
        st["shots"] = [s if s["bar"] != 52 else motif(52, words) for s in st["shots"]]
        return sp.check(build(brief, story=st))
    bad = with_motif("A fisherman's friends laughing by the fire")
    assert len(bad) == 2 and bad[0].startswith("a person in the motif at 106 s (friends, laughing): ")   # (the motif and its second view)
    assert with_motif("Shapes of light without faces dancing, nobody there") == []
    assert with_motif("A crowd of friends", {"only_photo_people": False}) == []
    assert sp.check(build()) == []                            # (what a photo shows may name its people: "three sailors")


def test_the_gate_names_what_a_brief_gets_wrong_and_a_chapter_without_a_motif():
    bad = sp.check(build({"photos": {"mast": {"more": "x"}, "quay": {"zoom": 1}}, "colour": "red", "chapters": {"Storm": {}}}))
    assert bad == ["stage.json: 'colour' is not known", "stage.json: photos 'quay': 'zoom' is not known",
                   "stage.json: chapters: 'Storm' is no chapter of the storyboard", "stage.json: photos: 'mast' names no photo that is shown"]
    st = board()
    st["chapters"].append({"title": "Empty", "bar": 70, "why": ""})
    assert "chapter 'Empty' has no motif" in sp.check(build(story=st))
    assert sp.check(build(story={**board(), "shots": []})) [-1] == "the storyboard has no part to show"


def test_the_gate_refuses_a_hand_over_while_another_picture_comes():
    made = build()
    p = part_of(made, "quay.jpg")
    made["plan"]["cues"].append({"at": p["at"] + p["s"] - 2.0, "picture": "photos/other.jpg"})
    assert any("takes a photo over" in b for b in sp.check(made))


# ---------- pieces and probes ----------
def test_the_song_is_cut_into_pieces_where_a_motif_begins_and_never_in_a_photo():
    made = build({"section_s": 30})
    pieces = sp.sections(made)
    assert pieces[0][0] == 0 and pieces[-1][1] == 144.0 and all(a[1] == b[0] for a, b in zip(pieces, pieces[1:])) and len(pieces) >= 4
    shows = {c["shows"] for c in made["plan"]["chapters"] if not c.get("photo")}
    for a, b in pieces[:-1]:
        assert b in shows and not any(x < b < y for x, y in sp.guarded(made["parts"]))
    assert sp.check_sections(made, pieces) == []
    p = part_of(made, "crew.jpg")
    assert sp.check_sections(made, [(0, p["at"] + 2), (p["at"] + 2, 144.0)]) == [f"the piece ending at {p['at'] + 2:g} s ends while a photo is in the picture"]
    assert sp.sections(made, 500) == [(0.0, 144.0)]
    assert sp.name_of(3, 84.0, 116.0) == "s03_084_116"


def test_two_places_tell_whether_the_look_carries():
    made = build()
    spots = sp.probes(made)
    crew = part_of(made, "crew.jpg")
    assert [why for *_, why in spots] == ["photo", "drop"] and all(b - a == 30 for a, b, why in spots)
    assert spots[0][0] < crew["at"] < crew["at"] + crew["s"] < spots[0][1] and spots[1][0] < 16 < spots[1][1]
    assert sp.probes(build(story={**board(), "shots": [s for s in board()["shots"] if s["kind"] != "photo"]}, an=song(drops=[])))[0][2] == "middle"


def test_the_plan_reads_as_a_table():
    lines = sp.table(build()).splitlines()
    assert lines[0].startswith("0:00.0 | Fog | ") and any("PHOTO crew.jpg (faces)" in x for x in lines) and any("(upright)" in x for x in lines)


@pytest.mark.parametrize("raw", [None, [], "x", {"media": "x", "motifs": {"x": 1}, "photos": {"quay": None}}])
def test_a_brief_that_is_no_brief_plans_with_the_rules_alone(raw):
    made = sp.build(song(), board(), raw, FACTS, TOLD)
    assert made["plan"]["chapters"] and made["brief"]["only_photo_people"] is True
