"""#336: the knob box (knobs.py) – an M5Stack Unit 8Encoder on the USB receiver, a controller like a MIDI one: its keys in
the MIDI mapping, the main sliders by default, learning, a press brings the target home, the switch, the acceleration,
the LEDs; and its lines on the receiver's serial line (receiver.py) with a fake receiver (a pty). No device."""
import asyncio
import json

import pytest

import knobs
import midi
import receiver
import settings
from test_receiver import RX, feed, fake, hline, rx, wear  # noqa: F401
from test_rights import saved_state  # noqa: F401


@pytest.fixture(autouse=True)
def fresh_box():
    knobs.box = knobs.Box()
    yield
    knobs.box = knobs.Box()


@pytest.fixture
def thr():
    return midi.Throttle()


def turn(mapping, thr, state, n, detents, now, learn=None):
    knobs.handle(mapping, thr, learn if learn is not None else {}, state, "turn", n, detents, now)


def test_the_knobs_move_the_eight_main_sliders_by_default_and_the_switch_nothing():
    assert set(knobs.DEFAULTS.values()) == {"strength", "mix", "rot", "zoom", "hue", "drift", "fx_amt", "master"}
    assert all(t in midi.TARGETS for t in knobs.DEFAULTS.values())
    eff = knobs.effective({})
    assert [eff[knobs.knob_key(n)]["target"] for n in range(1, 9)] == list(knobs.DEFAULTS.values())
    assert eff[knobs.SWITCH] is None
    assert eff["box:k1"]["colour"].startswith("#") and len(eff["box:k1"]["colour"]) == 7


def test_a_slow_turn_moves_a_fiftieth_of_the_range_per_detent_and_a_fast_one_further(thr):
    state = {"strength": 0.45}
    lo, hi = midi.TARGETS["strength"]
    turn({}, thr, state, 1, 1, now=10.0)
    assert thr.pending["strength"] == round(0.45 + (hi - lo) / 50, 4)
    thr.take()
    knobs.box.aim.clear()
    turn({}, thr, state, 1, -1, now=20.0)                    # slow, the other way
    assert thr.pending["strength"] == round(0.45 - (hi - lo) / 50, 4)
    thr.take()
    knobs.box.aim.clear()
    turn({}, thr, state, 1, 4, now=30.0)
    turn({}, thr, state, 1, 4, now=30.02)                    # 4 detents in 20 ms: fast – five times as far at most
    slow = 0.45 + 8 * (hi - lo) / 50
    assert thr.pending["strength"] > slow
    assert thr.pending["strength"] <= round(0.45 + 4 * (hi - lo) / 50 + 4 * 5 * (hi - lo) / 50, 4)


def test_a_turn_stays_in_the_range_and_goes_on_from_where_the_last_turn_sent_it(thr):
    state = {"master": 0.99}
    turn({}, thr, state, 8, 10, now=1.0)
    assert thr.pending["master"] == 1.0
    thr.take()                                                # the glide has not arrived yet: the state lags …
    turn({}, thr, {"master": 0.5}, 8, -1, now=1.2)
    assert thr.pending["master"] == 0.98                      # … the knob goes on from 1.0, not from the lagging state


def test_pressing_a_knob_brings_its_target_home_and_letting_go_does_nothing(thr):
    knobs.handle({}, thr, {}, {"hue": 15.0}, "press", 5, 1, 1.0)
    assert thr.pending == {"hue": settings.SETTINGS["hue"].default}
    thr.take()
    knobs.handle({}, thr, {}, {"hue": 15.0}, "press", 5, 0, 1.1)
    assert thr.pending == {}


def test_a_knob_is_learned_like_a_midi_control_and_kept(thr, sandbox):
    mapping, learn = {}, {"target": "sens"}
    turn(mapping, thr, {"sens": 1.0}, 3, 1, now=1.0, learn=learn)
    assert mapping["box:k3"] == {"target": "sens"} and learn == {}
    assert thr.learned == {"key": "box:k3", "target": "sens"} and thr.pending == {}   # learning moves nothing
    with open(midi.MAP_FILE) as f:
        assert json.load(f)["box:k3"] == {"target": "sens"}
    turn(mapping, thr, {"sens": 1.0}, 3, 1, now=5.0)
    assert "sens" in thr.pending and "zoom" not in thr.pending


def test_a_knob_cannot_be_a_button_learning_waits_for_the_switch(thr, sandbox):
    mapping, learn = {}, {"target": "next"}
    turn(mapping, thr, {}, 2, 1, now=1.0, learn=learn)
    assert learn == {"target": "next"} and "box:k2" not in mapping
    knobs.handle(mapping, thr, learn, {}, "switch", 0, 1, 2.0)
    assert mapping["box:sw"] == {"action": "next"} and learn == {}
    thr.take()
    knobs.handle(mapping, thr, {}, {}, "switch", 0, 0, 3.0)   # every flip: the button once
    knobs.handle(mapping, thr, {}, {}, "switch", 0, 1, 4.0)
    assert thr.take()[1] == ["next", "next"]


def test_a_switch_with_a_target_sets_its_top_or_bottom(thr):
    mapping = {"box:sw": {"target": "fx_amt"}}
    knobs.handle(mapping, thr, {}, {}, "switch", 0, 1, 1.0)
    assert thr.pending["fx_amt"] == 1.0 and knobs.box.switch is True
    knobs.handle(mapping, thr, {}, {}, "switch", 0, 0, 2.0)
    assert thr.pending["fx_amt"] == 0.0 and knobs.box.switch is False


def test_forgetting_a_knob_with_a_default_leaves_it_unassigned(thr):
    mapping = {"box:k3": {"target": "sens"}, "box:sw": {"action": "next"}}
    knobs.forget(mapping, "box:k3")
    knobs.forget(mapping, "box:sw")
    assert mapping == {"box:k3": {"off": True}}
    assert knobs.effective(mapping)["box:k3"] is None
    turn(mapping, thr, {"zoom": 0.0}, 3, 5, now=1.0)
    assert thr.pending == {}


def test_a_broken_or_unknown_mapping_is_nothing():
    assert knobs.entry({"box:k1": {"target": "prompt"}}, "box:k1") is None
    assert knobs.entry({"box:k1": {"action": "explode"}}, "box:k1") is None


def test_the_leds_show_each_knobs_value_in_its_colour_and_unassigned_ones_are_dark():
    state = {t: settings.SETTINGS[t].lo for t in knobs.DEFAULTS.values()}
    state["master"] = 1.0
    rgb = knobs.leds({"box:k2": {"off": True}}, state, False)
    assert len(rgb) == 27
    led = [tuple(rgb[3 * k:3 * k + 3]) for k in range(9)]
    assert led[7] == (knobs.BRIGHT,) * 3                      # master at full: white at the brightest
    assert led[1] == (0, 0, 0)                                # unassigned: dark
    assert led[8] == (0, 0, 0)                                # the switch: nothing mapped
    assert 0 < max(led[0]) < knobs.BRIGHT // 4                # at its lowest: a dim glow, it is assigned
    assert max(rgb) <= knobs.BRIGHT                           # never glaring
    on = knobs.leds({"box:sw": {"action": "next"}}, state, True)
    assert on[24:27] != b"\0\0\0"


# ---------- the receiver's serial line ----------
def test_the_receiver_says_whether_the_box_is_there(rx):
    feed(rx, hline(), "X 1 2 1")
    assert knobs.box.view() == {"there": True, "switch": True, "receiver": RX}
    feed(rx, "X 0")
    assert knobs.box.there is False


def test_its_knobs_buttons_and_switch_go_to_dream(rx, monkeypatch):
    got = []
    monkeypatch.setattr(receiver, "knob_event", lambda *a: got.append(a[:3]))
    feed(rx, hline(), "E 1 1")                                # before the box said it is there: nothing
    feed(rx, "X 1 2 0", "E 1 1", "E 8 -3", "F 4 1", "F 4 0", "S 1")
    assert got == [("turn", 1, 1), ("turn", 8, -3), ("press", 4, 1), ("press", 4, 0), ("switch", 0, 1)]


@pytest.mark.parametrize("line", ["E 0 1", "E 9 1", "E 1 0", "E 1 x", "E 1 1001", "E 1", "F 1 2", "F 9 1", "S 2", "S",
                                  "X 1 a 0", "X 1 2 3", "E 1 1 1"])
def test_an_odd_box_line_is_not_taken(rx, monkeypatch, line):
    got = []
    monkeypatch.setattr(receiver, "knob_event", lambda *a: got.append(a))
    feed(rx, hline(), "X 1 2 0", line)
    assert got == [] and knobs.box.view() == {"there": True, "switch": False, "receiver": RX}


def test_dream_lights_the_box_when_its_values_change_and_now_and_then(rx, fake, monkeypatch):
    rgb = [bytes(27)]
    monkeypatch.setattr(receiver, "knob_leds", lambda: rgb[0])
    feed(rx, hline())
    receiver.tick(False, now=100.0)
    assert not [x for x in fake.heard() if x.startswith("V")]          # no box: nothing
    feed(rx, "X 1 2 0", now=100.1)
    receiver.tick(False, now=100.1)
    assert ("V " + "00" * 27) in fake.heard()
    receiver.tick(False, now=100.2)
    assert not [x for x in fake.heard() if x.startswith("V")]          # unchanged: not again at once
    rgb[0] = bytes([48]) + bytes(26)
    receiver.tick(False, now=100.3)
    assert ("V 30" + "00" * 26) in fake.heard()
    receiver.tick(False, now=100.3 + receiver.LEDS_EVERY)
    assert ("V 30" + "00" * 26) in fake.heard()                        # … but now and then all the same


def test_a_receiver_unplugged_takes_its_box_with_it(rx):
    feed(rx, hline(), "X 1 2 0")
    rx.close()
    assert knobs.box.there is False


# ---------- in Dream: the panel's view, forgetting, guests ----------
def test_the_midi_message_carries_the_box_for_the_panel(server):
    msg = server.inputs.midi_msg()["midi"]
    assert msg["box"]["there"] is False and msg["box"]["map"]["box:k8"]["target"] == "master"


def test_forgetting_a_knob_in_the_panel(server, monkeypatch, saved_state):
    from test_rights import ctl_session
    sent = []

    async def broadcast(msg, exclude=None, only=None):
        sent.append(msg)
    monkeypatch.setattr(server.hub, "broadcast", broadcast)
    monkeypatch.setattr(server.inputs, "midi_map", {})
    ctl_session(server, "control", [{"midi_forget": "box:k1"}], done=lambda: any("midi" in m for m in sent))
    assert server.inputs.midi_map == {"box:k1": {"off": True}}
    assert [m for m in sent if "midi" in m][0]["midi"]["box"]["map"]["box:k1"] is None


def test_a_turn_reaches_the_setting_through_the_midi_glide(server, saved_state, monkeypatch):
    monkeypatch.setattr(server.inputs, "midi_map", {})
    saved_state["fx_amt"] = 0.5
    receiver.knob_event("turn", 7, 5, 1.0)                    # inputs hung knobs.handle in

    async def run():
        task = asyncio.create_task(server.real_loops["midi_loop"]())
        for _ in range(100):
            await asyncio.sleep(0.02)
            if abs(server.hub.state["fx_amt"] - 0.6) < 1e-6:
                break
        task.cancel()
    asyncio.run(run())
    assert server.hub.state["fx_amt"] == pytest.approx(0.6)


def test_a_button_for_the_input_changes_it(server, saved_state):
    saved_state["mode"] = "dream"

    async def run(action, want):
        server.inputs.midi_thr.act(action)
        task = asyncio.create_task(server.real_loops["midi_loop"]())
        for _ in range(100):
            await asyncio.sleep(0.02)
            if server.hub.state["mode"] == want:
                break
        task.cancel()
    asyncio.run(run("mode_vid", "vid"))
    assert server.hub.state["mode"] == "vid"
    asyncio.run(run("mode_next", "flow"))
    assert server.hub.state["mode"] == "flow"


def test_with_the_switch_on_a_knob_can_do_something_else(thr, sandbox):
    mapping, state = {}, {"strength": 0.5, "depth_light": 0.0}
    knobs.handle(mapping, thr, {}, state, "switch", 0, 1, 0.5)            # the switch on: the second layer
    turn(mapping, thr, state, 1, 5, 1.0, learn={"target": "depth_light"})   # learned there
    assert mapping == {"box:k1+": {"target": "depth_light"}} and midi.load_map() == mapping
    turn(mapping, thr, state, 1, 5, 2.0)
    assert thr.pending == {"depth_light": pytest.approx(0.1)}             # 5 detents of 1/50
    turn(mapping, thr, state, 2, 5, 3.0)                                  # no second job: what it does anyway
    assert thr.pending["mix"] > 0
    knobs.handle(mapping, thr, {}, state, "switch", 0, 0, 4.0)            # off: the first job again
    thr.take()
    turn(mapping, thr, state, 1, 5, 5.0)
    assert set(thr.pending) == {"strength"}
    knobs.handle(mapping, thr, {}, state, "switch", 0, 1, 6.0)
    thr.take()
    knobs.handle(mapping, thr, {}, state, "press", 1, 1, 7.0)             # a press brings the second job's target home
    assert thr.pending == {"depth_light": 0.0}


def test_the_second_layer_in_the_lights_the_view_and_forgetting():
    mapping = {"box:k1+": {"target": "depth_light"}, "box:k2": {"off": True}, "box:k3+": {"target": "nonsense"}}
    state = {"strength": 1.0, "depth_light": 1.0}
    off, on = knobs.leds(mapping, state, False), knobs.leds(mapping, state, True)
    assert off[0:3] != on[0:3] and tuple(on[0:3]) == tuple(round(c * knobs.BRIGHT / 255) for c in knobs.colour("depth_light"))
    assert off[3:6] == on[3:6] == b"\0\0\0"                               # unassigned stays unassigned
    assert off[6:9] == on[6:9] != b"\0\0\0"                               # a broken second job: the first one
    assert off[24:27] == b"\0\0\0" and len(set(on[24:27])) == 1 and on[24] > 0   # white beside the switch: the second layer
    assert knobs.leds({"box:sw": {"action": "next"}, **mapping}, state, True)[24:27] != on[24:27]   # the switch's own colour wins
    assert knobs.leds({}, state, True)[24:27] == b"\0\0\0"                # no second layer in use: dark as before
    view = knobs.effective(mapping)
    assert view["box:k1+"]["target"] == "depth_light" and view["box:k1+"]["colour"].startswith("#")
    assert view["box:k2+"] is None and view["box:k3+"] is None and view["box:k1"]["target"] == "strength"
    knobs.forget(mapping, "box:k1+")
    assert "box:k1+" not in mapping and knobs.entry(mapping, "box:k1+") == {"target": "strength"}


# #350: how the depth light moves – a choice, for MIDI buttons, the switch and a knob that steps through it
def test_the_way_of_the_light_has_a_button_for_each_way_and_next_and_back():
    assert settings.SETTINGS["depth_move"].default == "circle" and settings.SETTINGS["depth_move"].choices == settings.LIGHT_WAYS
    assert {"light_" + w for w in (*settings.LIGHT_WAYS, "next", "prev")} <= set(midi.ACTIONS)
    assert midi.light_for("light_sweep", "circle") == "sweep"
    assert midi.light_for("light_next", "sweep") == "beams" and midi.light_for("light_next", "scan") == "circle" and midi.light_for("light_prev", "circle") == "scan"
    assert midi.light_for("light_next", "nonsense") == "rings"
    assert "depth_move" not in midi.TARGETS and "depth_move" not in settings.GUEST_KEYS


def test_a_knob_steps_through_the_ways_one_at_a_time_and_a_press_brings_the_circle(thr, sandbox):
    mapping, learn = {}, {"target": "light_next"}
    turn(mapping, thr, {}, 4, 1, now=1.0, learn=learn)          # a knob may take a choice to step through
    assert mapping["box:k4"] == {"action": "light_next"} and learn == {}
    thr.take()
    turn(mapping, thr, {}, 4, 3, now=2.0)
    turn(mapping, thr, {}, 4, 2, now=2.1)                       # turned fast: still one step
    turn(mapping, thr, {}, 4, -1, now=2.5)
    knobs.handle(mapping, thr, {}, {}, "press", 4, 1, 3.0)
    knobs.handle(mapping, thr, {}, {}, "press", 4, 0, 3.1)
    assert thr.take()[1] == ["light_next", "light_prev", "light_circle"]
    lit = [knobs.leds(mapping, {"depth_move": w}, False)[9:12] for w in settings.LIGHT_WAYS]
    assert all(sum(a) < sum(b) for a, b in zip(lit, lit[1:])), "the further on, the brighter"


def test_a_button_for_the_way_of_the_light_changes_it(server, saved_state):
    saved_state["depth_move"] = "circle"

    async def run(action, want):
        server.inputs.midi_thr.act(action)
        task = asyncio.create_task(server.real_loops["midi_loop"]())
        for _ in range(100):
            await asyncio.sleep(0.02)
            if server.hub.state["depth_move"] == want:
                break
        task.cancel()
    asyncio.run(run("light_rings", "rings"))
    assert server.hub.state["depth_move"] == "rings"
    asyncio.run(run("light_next", "breathe"))
    assert server.hub.state["depth_move"] == "breathe"
