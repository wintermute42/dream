"""#274: the room light follows the autopilot's mood (roomlight.py): calm – no flash on a drop, a shallow pulse, slow
colour changes; wild – a deep pulse and bright flashes; without the autopilot everything as before (#212). Through the
one colour source, so every output (wled.py, hue.py) sees it; the room light's own settings are never changed."""
import copy

import pytest

from test_wled import frames, rl, wled  # noqa: F401


@pytest.fixture
def ap(server, monkeypatch):
    """Sets the autopilot in Dream's state for one test: ap(on, level)."""
    def set_(on, level=0.5):
        monkeypatch.setitem(server.hub.state, "auto", on)
        monkeypatch.setitem(server.hub.state, "auto_level", level)
    set_(False)
    return set_


def stage(rl, msg, now):
    """A word of the stage as ctl.py hands it on – the module's take() reads the autopilot's mood – at a given time."""
    rl.light.mood(*rl.mood_of(rl.hub.state))
    rl.light.take(msg, now)


def test_mood_of_reads_the_autopilot_as_the_stage_does(rl):
    assert rl.mood_of({"auto": False, "auto_level": 0.0}) == (0.0, 0.0)          # off: neither
    assert rl.mood_of({"auto_level": 0.0}) == (0.0, 0.0)
    assert rl.mood_of({"auto": True, "auto_level": 0.0}) == (1.0, 0.0)           # the calm end
    assert rl.mood_of({"auto": True, "auto_level": 1.0}) == (0.0, 1.0)           # the wild end
    assert rl.mood_of({"auto": True, "auto_level": 0.5}) == (0.0, 0.0)           # the middle: neither
    calm, power = rl.mood_of({"auto": True, "auto_level": 0.225})
    assert abs(calm - 0.5) < 1e-9 and power == 0.0
    for odd in ("x", None, float("nan"), True):                                  # an odd level: the middle
        assert rl.mood_of({"auto": True, "auto_level": odd}) == (0.0, 0.0)
    assert rl.mood_of(None) == (0.0, 0.0)


def flashed(wled, rl, ap_on, level):
    """The brightest green of the first LED in the second after a drop's flash on a red picture, without a beat."""
    rl.light = rl.Light()
    rl.hub.state["auto"], rl.hub.state["auto_level"] = ap_on, level
    stage(rl, {"rgb": [200, 0, 0]}, 0.0)
    frames(wled, rl, 0.5, beat=False)
    stage(rl, {"flash": 1}, 0.5)
    return max(g for _, g, _ in frames(wled, rl, 1.0, beat=False, t0=0.5))


def test_calm_autopilot_no_flash_on_a_drop_wild_a_brighter_one(wled, rl, ap):
    ap(False)
    before = flashed(wled, rl, False, 0.5)
    assert before > 150                                                          # #212: a flash towards white
    assert flashed(wled, rl, True, 0.5) == before                                # the middle: as without autopilot
    assert flashed(wled, rl, True, 0.0) == 0                                     # calm: no flash at all
    assert 0 < flashed(wled, rl, True, 0.2) < before                             # rather calm: a weaker one
    assert flashed(wled, rl, True, 1.0) > before                                 # wild: brighter
    assert flashed(wled, rl, False, 0.0) == before                               # off: the level means nothing


def test_a_trance_flash_is_no_drop_and_stays_with_a_calm_autopilot(wled, rl, ap):
    ap(True, 0.0)
    stage(rl, {"rgb": [200, 0, 0]}, 0.0)
    rl.light.take({"flash": 1}, 0.5, drop=False)                                 # as roomlight.flash() (ctl.py)
    assert rl.light.flash_of(0.5) == 1.0


def test_a_drop_held_back_by_a_calm_autopilot_does_not_turn_the_star_projectors(rl, ap):
    """#271 with #274: only a flash the light takes turns the mood (roomlight.turned, the star projectors' colour) –
    at the calm end a drop does not; a rather calm one, a trance and a drop without the autopilot do."""
    for on, level, drop, turns in ((True, 0.0, True, False), (True, 0.2, True, True), (True, 0.0, False, True),
                                   (False, 0.0, True, True)):
        rl.light = rl.Light()
        ap(on, level)
        rl.light.mood(*rl.mood_of(rl.hub.state))
        rl.light.take({"flash": 1}, 10.0, drop=drop)
        assert (rl.light.turned(10.0) == 0.0) is turns, (on, level, drop)


def pulse_range(wled, rl, level, on=True):
    """How far the light sinks between the beats: (brightest, darkest) red of the first LED over two seconds of beats."""
    rl.light = rl.Light()
    rl.hub.state["auto"], rl.hub.state["auto_level"] = on, level
    stage(rl, {"rgb": [200, 0, 0]}, 0.0)
    frames(wled, rl, 0.5)

    def beats(now):
        if abs(now * 2 - round(now * 2)) < 1e-6:                                 # a beat every half second
            stage(rl, {"beat": 1.0, "rgb": [200, 0, 0]}, now)
    got = frames(wled, rl, 2.0, t0=1.0, take=beats)[20:]
    return max(r for r, _, _ in got), min(r for r, _, _ in got)


def test_the_beats_pulse_shallow_when_calm_deep_when_wild_as_before_without(wled, rl, ap):
    hi0, lo0 = pulse_range(wled, rl, 0.5, on=False)
    hi_calm, lo_calm = pulse_range(wled, rl, 0.0)
    hi_wild, lo_wild = pulse_range(wled, rl, 1.0)
    assert (hi0, lo0) == pulse_range(wled, rl, 0.5)                              # the middle: unchanged
    assert (hi0, lo0) == pulse_range(wled, rl, 0.0, on=False)                    # off: unchanged
    assert hi_calm - lo_calm < (hi0 - lo0) / 2                                   # calm: a soft pulse
    assert hi_wild - lo_wild > (hi0 - lo0) * 1.3                                 # wild: a strong one
    assert hi_calm > 190 and hi_wild > 190                                       # full on the beat either way


def blue_after(rl, level, on=True, secs=1.0):
    """How far a slow lamp's colour (colour(), as hue.py reads it) has gone from red to blue after secs."""
    rl.light = rl.Light()
    rl.hub.state["auto"], rl.hub.state["auto_level"] = on, level
    stage(rl, {"rgb": [200, 0, 0]}, 0.0)
    rl.light.colour(0.0)
    stage(rl, {"rgb": [0, 0, 200]}, 0.0)
    return rl.light.smooth[2]


def test_the_colours_pace_follows_the_mood_for_every_output(rl, ap):
    t = 0.5
    def at(level, on=True):
        blue_after(rl, level, on)
        rl.light.colour(t)
        return rl.light.smooth[2]
    before = at(0.5, on=False)
    assert at(0.5) == before and at(0.0, on=False) == before                     # middle or off: as before
    assert at(0.0) < before * 0.5                                                # calm: slower
    assert at(1.0) > before * 1.3                                                # wild: quicker
    lamp = rl.Light()                                                            # a slow lamp asking once sees the same
    lamp.mood(1.0, 0.0)
    lamp.take({"rgb": [200, 0, 0]}, 0.0)
    lamp.colour(0.0)
    lamp.take({"rgb": [0, 0, 200]}, 0.0)
    shared = rl.Light()
    shared.mood(1.0, 0.0)
    shared.take({"rgb": [200, 0, 0]}, 0.0)
    shared.colour(0.0)
    shared.take({"rgb": [0, 0, 200]}, 0.0)
    for i in range(1, 41):
        shared.lit(i / 40)
    assert abs(shared.colour(1.0)[2] - lamp.colour(1.0)[2]) < 0.01


def test_the_autopilot_never_changes_the_room_lights_settings(server, rl, ap):
    """The mood is only read: wled, wled_amt, wled_beat and the Hue lamps stay as the owner set them."""
    keys = [k for k in server.hub.state if k.startswith(("wled", "hue"))]
    before = copy.deepcopy({k: server.hub.state[k] for k in keys})
    for level in (0.0, 0.5, 1.0):
        ap(True, level)
        rl.take({"rgb": [10, 20, 30], "flash": 1, "beat": 1})
        rl.flash()
    assert {k: server.hub.state[k] for k in keys} == before and keys


def test_the_stages_word_carries_the_mood_of_this_moment(rl, ap):
    ap(True, 0.0)
    rl.take({"rgb": [10, 20, 30]})
    assert rl.light.calm == 1.0 and rl.light.power == 0.0
    ap(True, 1.0)
    rl.take({"rgb": [10, 20, 30]})
    assert rl.light.calm == 0.0 and rl.light.power == 1.0
    ap(False, 1.0)
    rl.take({"rgb": [10, 20, 30]})
    assert rl.light.calm == 0.0 and rl.light.power == 0.0
