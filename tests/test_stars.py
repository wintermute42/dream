"""Star projectors dream along (#271, stars.py and tuya.py): the device file (only in the config folder, mode 0600), the DP
mapping of the projector families, the colour, the light under the devices' pace (at most one change a second), master
and blackout, the laser by the setting and by a scene, a drop or a new scene turning the colour, the previous state back,
a device that is slow, gone or has another key, finding the devices by their broadcasts, the Local Keys never in a log,
a test's output or a message to a page, and that guests change nothing.

The devices are fake ones: Tuya's local protocol 3.3 on a TCP port of 127.0.0.1, spoken by tinytuya's own message
functions and encrypted with each device's Local Key – the real tinytuya talks to them. Their broadcasts go to
127.0.0.1 only. No network, no real device."""
import asyncio
import json
import logging
import os
import socket
import socketserver
import stat
import struct
import threading
import time

import pytest
from tinytuya.core import header as H
from tinytuya.core import message_helper as M
from tinytuya.core.crypto_helper import AESCipher
from tinytuya.core.udp_helper import udpkey

from test_rights import ctl_session, saved_state  # noqa: F401

GALAXY, MOES, PLAIN = "bf00000000000000gal1", "bf00000000000000moe2", "bf00000000000000pln3"
KEYS = {GALAXY: "k3y-galaxy-0001!", MOES: "k3y-moes-0002##!", PLAIN: "k3y-plain-0003$!"}
STATES = {   # what each shows before Dream: the galaxy one with its nebula blue, the Moes one off, a plain plug
    GALAXY: {"20": True, "24": "00f003e803e8", "52": True, "53": False, "54": 300, "62": 40},
    MOES: {"20": False, "21": "scene", "22": 800, "24": "0000000003e8", "101": 300, "102": True, "103": True},
    PLAIN: {"1": True},
}


class FakeTuya:
    """Tuya devices as far as Dream uses them, protocol 3.3 on one TCP port: DP_QUERY (10) and CONTROL (7), each message
    encrypted with the device's Local Key – one that no key here opens is not answered (the connection closes, as a real
    device does). Every request is kept: (time, device id, cmd, dps). slow[id]: seconds that device waits first; a device
    in garbled answers in a key Dream does not have (tinytuya cannot read it: its "is the local key right?" path)."""

    def __init__(self):
        self.dps = {k: dict(v) for k, v in STATES.items()}
        self.requests, self.slow, self.garbled, self.refused, self.lock = [], {}, set(), 0, threading.Lock()
        fake = self

        class Handler(socketserver.BaseRequestHandler):
            def _read(self, n):
                data = b""
                while len(data) < n:
                    got = self.request.recv(n - len(data))
                    if not got:
                        raise ConnectionError
                    data += got
                return data

            def handle(self):
                try:
                    while True:
                        head = self._read(16)
                        frame = head + self._read(M.parse_header(head).total_length - 16)
                        msg = M.unpack_message(frame, no_retcode=True)
                        reply = fake.answer(msg)
                        if reply is None:
                            return
                        self.request.sendall(reply)
                except Exception:                  # a closed line or a broken frame: as a device, it hangs up
                    return

        self.server = socketserver.ThreadingTCPServer(("127.0.0.1", 0), Handler)
        self.server.daemon_threads = True
        self.port = self.server.server_address[1]
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def answer(self, msg):
        payload = msg.payload[15:] if msg.payload.startswith(b"3.3") else msg.payload
        for dev, key in KEYS.items():
            try:
                body = json.loads(AESCipher(key.encode()).decrypt(payload, False, decode_text=False))
            except Exception:
                continue
            if body.get("devId") != dev:
                continue
            if self.slow.get(dev):
                time.sleep(self.slow[dev])
            with self.lock:
                self.requests.append((time.monotonic(), dev, msg.cmd, body.get("dps")))
                if msg.cmd == 7:
                    self.dps[dev].update(body["dps"])
                    out, cmd, head = {"devId": dev, "dps": body["dps"]}, 8, b"3.3" + b"\0" * 12
                else:
                    out, cmd, head = {"devId": dev, "dps": dict(self.dps[dev])}, msg.cmd, b""
            data = head + AESCipher((b"0th3r-k3y-of-n0ne" if dev in self.garbled else key.encode())[:16]).encrypt(json.dumps(out).encode(), False)
            return M.pack_message(M.TuyaMessage(msg.seqno, cmd, 0, struct.pack(">I", 0) + data, 0, True, H.PREFIX_55AA_VALUE, None))
        self.refused += 1
        return None

    def sets(self, dev):
        with self.lock:
            return [r for r in self.requests if r[1] == dev and r[2] == 7]

    def close(self):
        self.server.shutdown()
        self.server.server_close()


@pytest.fixture
def fake():
    f = FakeTuya()
    yield f
    f.close()


@pytest.fixture
def rl(server, monkeypatch):
    monkeypatch.setattr(server.roomlight, "light", server.roomlight.Light())
    return server.roomlight


@pytest.fixture
def stars(server, monkeypatch, fake):
    """stars.py with a fresh state, talking to the fake devices, and every message to a page caught (a page with full
    rights and a guest's page are connected)."""
    s = server.stars
    monkeypatch.setattr(s, "status", {"st": "off"})
    monkeypatch.setattr(s, "projectors", {})
    monkeypatch.setattr(s, "file_stamp", {"at": -1.0})
    monkeypatch.setattr(s, "finding", {"task": None, "heard": None, "at": 0.0})
    monkeypatch.setattr(s, "stopping", {"on": False})
    monkeypatch.setattr(server.tuya, "PORT", fake.port)
    said = []
    monkeypatch.setattr(server.hub.outbox, "post", lambda sock, text: said.append((sock, text)) or True)
    monkeypatch.setitem(server.hub.roles, "panel", "control")
    monkeypatch.setitem(server.hub.roles, "guest-page", "guest")
    s.said = said
    return s


def devices(*ids, **change):
    return [{"id": i, "name": f"Projector {n}", "key": KEYS[i], "ip": "127.0.0.1", "version": "3.3", "product": "Star projector",
             **change.get(i, {})} for n, i in enumerate(ids, 1)]


async def until(cond, secs=4.0):
    end = time.monotonic() + secs
    while not cond():
        assert time.monotonic() < end, "not in time"
        await asyncio.sleep(0.01)


def run(stars, go):
    """go() with stars.keep() running beside it."""
    async def main():
        task = asyncio.create_task(stars.keep())
        try:
            await go()
        finally:
            task.cancel()
            with pytest.raises(asyncio.CancelledError):
                await task
    asyncio.run(main())


def live(server, stars, rl, saved_state, monkeypatch, sel=(GALAXY, MOES), **state):
    server.tuya.save(devices(GALAXY, MOES, PLAIN))
    monkeypatch.setattr(rl, "SILENT_AFTER", 1e9)
    saved_state.update({"stars": True, "stars_amt": 1.0, "master": 1.0, "star_laser": True, "stars_sel": "+".join(sel), **state})
    rl.take({"rgb": [220, 30, 30]})


def hsv(hexed):
    return tuple(int(hexed[i:i + 4], 16) for i in (0, 4, 8))


# ---------- the device file ----------
def test_the_device_file_lives_only_in_the_config_folder_with_mode_0600(server, sandbox):
    t = server.tuya
    t.save(devices(GALAXY) + [{"id": "x", "key": "short"}, {"id": MOES, "key": KEYS[MOES], "ip": "not an address"}])
    path = t.device_file()
    assert os.path.dirname(path) == sandbox["DREAM_CONFIG_DIR"] and stat.S_IMODE(os.stat(path).st_mode) == 0o600
    got = t.load()
    assert [d["id"] for d in got] == [GALAXY, MOES] and got[0]["key"] == KEYS[GALAXY] and got[1]["ip"] == ""
    t.save(got)                                           # written anew: still 0600, nothing left beside it
    assert stat.S_IMODE(os.stat(path).st_mode) == 0o600 and os.listdir(sandbox["DREAM_CONFIG_DIR"]) == ["tuya.json"]
    os.chmod(path, 0o644)                                 # made readable for others by hand: private again when read
    t.load()
    assert stat.S_IMODE(os.stat(path).st_mode) == 0o600
    assert t.placed(got, {MOES: {"ip": "192.0.2.12", "version": "3.4"}})[1] | {"key": ""} == {
        **got[1], "ip": "192.0.2.12", "version": "3.4", "key": ""}


def test_the_device_ids_are_ids_or_nothing(server):
    s = server.settings
    assert s.coerce("stars_sel", f"{GALAXY}+{MOES}+{GALAXY}+../x+<script>") == f"{GALAXY}+{MOES}"
    keys = {"stars", "stars_amt", "stars_sel", "star_laser"}
    assert keys <= set(s.SETTINGS) and not keys & s.GUEST_KEYS and not keys & set(s.RESET)
    assert "stars_amt" in s.TARGETS and s.DEFAULT_STATE["stars"] is False and s.DEFAULT_STATE["star_laser"] is True


# ---------- the DP mapping and the colour ----------
def test_the_projector_families_and_the_owners_own_mapping(server):
    t = server.tuya
    d = devices(GALAXY)[0]
    assert t.mapping_of(d, STATES[GALAXY]) == {"power": "20", "colour_on": "52", "colour": "24", "laser": "53", "laser_bri": "54"}
    assert t.mapping_of(d, STATES[MOES]) == {"power": "20", "colour_on": "103", "mode": ["21", "colour"], "colour": "24",
                                             "laser": "102", "laser_bri": "22"}
    assert t.mapping_of(d, {"20": True, "21": "white", "24": "000003e803e8"}) == {"power": "20", "mode": ["21", "colour"], "colour": "24"}
    assert t.mapping_of(d, {"20": True, "24": "000003e803e8", "53": False}) == {"power": "20", "colour": "24", "laser": "53"}
    assert t.mapping_of(d, STATES[PLAIN]) == {}           # a plug: nothing Dream knows – nothing is sent to it
    own = t._clean({**d, "dps": {"colour": "105", "laser": "106", "power": "nonsense", "mode": ["107", "steady"]}})
    assert own["dps"] == {"colour": "105", "laser": "106", "mode": ["107", "steady"]}
    assert t.mapping_of(own, {"20": True, "105": "x"}) == {"colour": "105", "laser": "106", "mode": ["107", "steady"]}
    assert t.mapping_of({**own, "profile": "light"}, {"20": True, "105": "x"})["power"] == "20"   # a family named, and its own DPs
    m = t.PROFILES["moes"]
    assert t.dps_of(m, {"on": True, "hsv": (240, 1000, 500), "laser": True, "laser_v": 700}) == {
        "20": True, "103": True, "21": "colour", "24": "00f003e801f4", "102": True, "22": 700}
    assert t.dps_of(m, {"on": True, "hsv": (0, 0, 10), "laser": False, "laser_v": 700}) == {
        "20": True, "103": True, "21": "colour", "24": "00000000000a", "102": False}
    assert t.dps_of(m, {"on": False}) == {"20": False}   # the blackout


def test_the_nebula_takes_the_colour_the_level_and_a_turn_of_the_mood(server):
    s = server.stars
    h, sat, v = s.hsv_of((255, 0, 0), 1.0, 1e9)
    assert round(h) % 360 == 0 and sat == 1000 and v == 1000
    assert s.hsv_of((0, 0, 255), 0.5, 1e9)[2] == pytest.approx(1000 * 0.5 ** s.GAMMA)   # strength × master, perceptual
    assert s.hsv_of((0, 0, 255), 0.3, 1e9)[2] < 100                   # 30 % looks like 30 %: far below linear (300)
    assert s.hsv_of((1, 1, 1), 1.0, 1e9)[2] == s.MIN_V               # a dark picture dims, never off
    assert round(s.hsv_of((255, 0, 0), 1.0, 0.0)[0]) == 120           # a drop or a new scene: a third of the wheel …
    assert round(s.hsv_of((255, 0, 0), 1.0, s.ACCENT_SECS / 2)[0]) == 60   # … gliding back
    assert s.hsv_of((128, 128, 128), 1.0, 0.0)[1] == s.ACCENT_SAT      # shown even on a grey picture
    assert s.want_of((255, 255, 255), 0.0, True, 1e9) == {"on": False}
    assert s.want_of((255, 255, 255), 0.4, False, 1e9)["laser"] is False
    a = s.want_of((200, 40, 40), 1.0, True, 1e9)
    assert not s.differs(a, s.want_of((201, 40, 40), 1.0, True, 1e9)) and s.differs(a, s.want_of((40, 200, 40), 1.0, True, 1e9))
    assert s.differs(a, s.want_of((200, 40, 40), 1.0, False, 1e9)) and s.at_once(a, {"on": False})


def test_the_laser_is_capped_perceptual_and_off_when_too_low(server):
    s = server.stars
    white, black = (255, 255, 255), (0, 0, 0)
    assert s.laser_of(white, 1.0) == s.LASER_CAP <= 650             # full: clearly below the device's 1000
    levels = [i / 100 for i in range(101)]
    for rgb in (white, (90, 40, 120), black):                      # monotonic in strength × master, whatever the picture
        got = [s.laser_of(rgb, x) for x in levels]
        assert all(a <= b for a, b in zip(got, got[1:]))
    assert 0 < s.laser_of(white, 0.3) < 0.3 * s.LASER_CAP / 3        # 30 %: a third of linear at most (about 42, not 180)
    assert s.laser_of(white, 0.0) == 0 and s.laser_of(white, 0.1) == 0   # too low: off, not the device's bright lowest
    for x in levels:                                               # on, never below the device's lowest value
        assert s.laser_of(black, x) == 0 or s.laser_of(black, x) >= s.LASER_MIN
    assert s.want_of(white, 0.0, True, 1e9) == {"on": False}       # the blackout
    low = s.want_of(white, 0.1, True, 1e9)
    assert low["on"] and low["laser"] is False                     # the nebula still glows, the stars are off
    assert s.want_of(white, 0.6, True, 1e9)["laser"] is True


def test_the_laser_breathes_with_the_picture(server):
    s = server.stars
    for level in (1.0, 0.6):
        top = s.laser_of((255, 255, 255), level)
        assert s.laser_of((0, 0, 0), level) == pytest.approx(s.BREATH_LOW * top)      # a black picture: 40 %
        assert s.laser_of((128, 20, 20), level) == pytest.approx((s.BREATH_LOW + (1 - s.BREATH_LOW) * 128 / 255) * top)
    a = s.want_of((250, 40, 40), 1.0, True, 1e9)
    assert s.differs(a, s.want_of((60, 10, 10), 1.0, True, 1e9))  # the picture darkens: the stars dim
    assert not s.differs(s.want_of((250, 40, 40), 1.0, False, 1e9), s.want_of((250, 40, 40), 1.0, False, 1e9))


# ---------- the light ----------
def test_the_projectors_take_the_dream_colour_at_most_once_a_second(server, stars, fake, rl, saved_state, monkeypatch):
    live(server, stars, rl, saved_state, monkeypatch)

    async def go():
        await until(lambda: stars.status.get("st") == "live" and stars.status.get("n") == 2)
        for i in range(30):                                # the picture keeps changing, 3 s long
            rl.take({"rgb": [220 - i * 6, 30 + i * 6, 30]})
            await asyncio.sleep(0.1)
        for _ in range(15):                                # then stays green 1.5 s: one more change lands for sure
            rl.take({"rgb": [46, 204, 30]})                # (on a slow runner the last change came while the
            await asyncio.sleep(0.1)                       # smoothed colour was still yellow)
    run(stars, go)
    first = fake.sets(GALAXY)[0][3]
    assert first["20"] is True and first["52"] is True and first["53"] is True and first["54"] <= stars.LASER_CAP
    h, sat, v = hsv(first["24"])
    assert (h < 15 or h > 345) and sat > 800 and v > 800  # red
    assert fake.sets(MOES)[0][3]["21"] == "colour" and fake.sets(MOES)[0][3]["103"] is True
    for dev in (GALAXY, MOES):
        t = [r[0] for r in fake.sets(dev)]
        assert len(t) >= 3 and all(b - a >= 0.95 for a, b in zip(t, t[1:])), t   # at most one change a second
    assert 60 < hsv(fake.dps[GALAXY]["24"])[0] < 180      # it went on towards green
    assert fake.sets(PLAIN) == []                          # a device not chosen is never touched
    rows = {d["id"]: d for d in stars.status["devices"]}
    assert rows[GALAXY]["state"] == "live" and rows[PLAIN]["state"] == "off" and rows[GALAXY]["ip"] == "127.0.0.1"


def test_blackout_at_once_master_dims_and_the_laser_follows(server, stars, fake, rl, saved_state, monkeypatch):
    live(server, stars, rl, saved_state, monkeypatch, sel=(GALAXY,))

    async def go():
        await until(lambda: len(fake.sets(GALAXY)) >= 1)
        await asyncio.sleep(1.1)
        server.hub.state["master"] = 0.5
        await until(lambda: hsv(fake.dps[GALAXY]["24"])[2] < 600 and fake.dps[GALAXY]["54"] < 200)
        t0 = time.monotonic()
        server.hub.state["star_laser"] = False             # a scene switched the laser off: soon (TURN_GAP)
        await until(lambda: fake.dps[GALAXY]["53"] is False, secs=1.5)
        assert time.monotonic() - t0 < stars.TURN_GAP + 0.5
        t0 = time.monotonic()
        server.hub.state["master"] = 0.0                   # blackout: at once
        await until(lambda: fake.dps[GALAXY]["20"] is False, secs=3.0)
        assert time.monotonic() - t0 < stars.EVERY - 0.1   # it did not wait for the second (the laser's change was just sent)
        n = len(fake.sets(GALAXY))
        await asyncio.sleep(1.3)
        assert len(fake.sets(GALAXY)) == n                 # dark is dark: nothing more to say
        server.hub.state["master"] = 1.0                   # and back
        await until(lambda: fake.dps[GALAXY]["20"] is True, secs=1.0)
    run(stars, go)
    assert fake.sets(GALAXY)[-1][3]["53"] is False         # the laser stays off as the setting says


def test_the_stars_breathe_with_the_picture_at_most_once_a_second(server, stars, fake, rl, saved_state, monkeypatch):
    live(server, stars, rl, saved_state, monkeypatch, sel=(GALAXY,))
    monkeypatch.setattr(rl, "COLOUR_TAU", 0.05)            # the smoothed colour follows quickly here

    async def go():
        await until(lambda: len(fake.sets(GALAXY)) >= 1)
        for i in range(40):                                # a bright picture, then a dark one, 2 s each; quick little
            rl.take({"rgb": [250 - i % 3, 250, 250] if i < 20 else [12 + i % 3, 4, 4]})   # changes all the time
            await asyncio.sleep(0.1)
    run(stars, go)
    sent = [(r[0], r[3]["54"]) for r in fake.sets(GALAXY) if "54" in r[3]]
    bris = [b for _, b in sent]
    assert max(bris) - min(bris) > 150, bris               # it breathes …
    assert all(stars.BREATH_LOW * stars.LASER_CAP - 1 <= b <= stars.LASER_CAP for b in bris), bris   # … within its range
    t = [r[0] for r in fake.sets(GALAXY)]
    assert all(b - a >= 0.95 for a, b in zip(t, t[1:])), t # and at most once a second: no flicker


def test_a_drop_or_a_new_scene_turns_the_colour_at_once(server, stars, fake, rl, saved_state, monkeypatch):
    live(server, stars, rl, saved_state, monkeypatch, sel=(GALAXY,))

    async def go():
        await until(lambda: len(fake.sets(GALAXY)) >= 1)
        await asyncio.sleep(0.6)
        n = len(fake.sets(GALAXY))
        rl.turn()                                          # a new scene (scenes.py) – a drop is the stage's flash
        await until(lambda: len(fake.sets(GALAXY)) > n, secs=0.5)
        assert 100 < hsv(fake.sets(GALAXY)[-1][3]["24"])[0] < 140   # red turned by a third of the wheel
        await asyncio.sleep(1.1)
        rl.take({"flash": 1.0})
        assert rl.light.turned(time.monotonic()) < 0.1
    run(stars, go)


def test_a_scene_switches_the_laser(server, saved_state, monkeypatch):
    import playlists as p
    assert p.scene({"prompt": "night", "laser": "off"})["settings"] == {"star_laser": False}
    assert p.scene({"prompt": "night", "laser": True})["settings"] == {"star_laser": True}
    assert p.scene({"prompt": "night", "laser": "maybe"})["settings"] == {}
    items = p.from_text("stars | laser=off strength=0.5\nsky | laser=on")
    assert items == [{"prompt": "stars", "strength": 0.5, "laser": False}, {"prompt": "sky", "laser": True}]
    assert p.to_text(items) == "stars | strength=0.5 laser=off\nsky | laser=on"
    monkeypatch.setattr(server.scenes, "load_playlists", lambda: {"Night": items})
    saved_state.update(playlist="Night", star_laser=True)
    server.hub.live.update(index=0, scene_at=0)
    turned = server.roomlight.light.turn_at
    asyncio.run(server.scenes.next_scene(force=True))
    assert server.hub.state["star_laser"] is True and server.hub.state["prompt"] == "sky"
    asyncio.run(server.scenes.next_scene(force=True))
    assert server.hub.state["star_laser"] is False
    assert server.roomlight.light.turn_at > turned         # a new scene turns the mood


@pytest.mark.parametrize("end", ["switch", "silent", "unchosen", "stop", "file"])
def test_after_the_end_the_projectors_get_their_previous_state_back(server, stars, fake, rl, saved_state, monkeypatch, end):
    live(server, stars, rl, saved_state, monkeypatch)

    async def go():
        await until(lambda: len(fake.sets(GALAXY)) >= 1 and len(fake.sets(MOES)) >= 1)
        assert fake.dps[MOES]["20"] is True                # the projector that was off dreams along too
        if end == "switch":
            server.hub.state["stars"] = False
        elif end == "silent":
            monkeypatch.setattr(rl, "SILENT_AFTER", 0.0)
        elif end == "unchosen":
            server.hub.state["stars_sel"] = ""
        elif end == "file":                                # the setup ran again without them
            await asyncio.sleep(0.05)
            server.tuya.save(devices(PLAIN))
            os.utime(server.tuya.device_file(), (time.time() + 5, time.time() + 5))
        else:
            stars.stop()                                   # Dream stops: at once, before the loop ends
        await until(lambda: all(p.before is None for p in stars.projectors.values()) and (end == "stop" or stars.status["st"] != "live"))
    run(stars, go)
    for dev in (GALAXY, MOES):
        got = {k: fake.dps[dev][k] for k in STATES[dev]}
        assert got == STATES[dev], dev                     # every DP Dream changed is as it was
    if end == "stop":
        assert stars.stopping["on"] and all(p.job is None for p in stars.projectors.values())   # nothing more sent
    else:
        assert stars.status["st"] == ("ready" if end != "silent" else "wait")


def test_a_device_that_is_slow_or_gone_slows_nothing(server, stars, fake, rl, saved_state, monkeypatch):
    live(server, stars, rl, saved_state, monkeypatch)
    monkeypatch.setattr(server.tuya, "TIMEOUT", 0.3)
    monkeypatch.setattr(stars, "RETRY", 0.3)
    monkeypatch.setattr(stars, "RETRY_MAX", 1.5)

    async def go():
        await until(lambda: len(fake.sets(GALAXY)) >= 1 and len(fake.sets(MOES)) >= 1)
        fake.slow[MOES] = 2.0                              # one projector hangs
        lags, t = [], time.monotonic()
        n = len(fake.sets(GALAXY))
        while time.monotonic() - t < 3.5:                  # the event loop stays free all the while
            a = time.monotonic()
            await asyncio.sleep(0.01)
            lags.append(time.monotonic() - a - 0.01)
            rl.take({"rgb": [30, 30, 220 - int((time.monotonic() - t) * 50)]})
        assert max(lags) < server.tuya.TIMEOUT * 0.8       # a call that waited for the device would hold the loop for TIMEOUT
        assert len(fake.sets(GALAXY)) - n >= 2             # the other one goes on
        await until(lambda: {d["id"]: d["state"] for d in stars.status["devices"]}[MOES] == "down", secs=3.0)
        fake.slow[MOES] = 0.0                              # back
        await until(lambda: {d["id"]: d["state"] for d in stars.status["devices"]}[MOES] == "live", secs=stars.RETRY_MAX + 3)
    run(stars, go)


def test_a_projector_with_another_key_gets_nothing_and_no_key_is_ever_told(server, stars, fake, rl, saved_state, monkeypatch,
                                                                         capsys, caplog):
    caplog.set_level(logging.DEBUG)                        # even with every logger at DEBUG: tinytuya says nothing
    live(server, stars, rl, saved_state, monkeypatch, sel=(GALAXY, MOES, PLAIN))
    server.tuya.save(devices(GALAXY, MOES, PLAIN, **{MOES: {"key": "an-0ld-l0cal-k3y"}}))   # set up anew in the app
    fake.garbled.add(PLAIN)                                # answers, but not readably: tinytuya would log the key here
    monkeypatch.setattr(stars, "RETRY_MAX", 1.0)

    async def go():
        await until(lambda: len(fake.sets(GALAXY)) >= 1)
        states = lambda: {d["id"]: d["state"] for d in stars.status["devices"]}   # noqa: E731
        await until(lambda: states()[MOES] == "down" and states()[PLAIN] == "down", secs=6.0)
    run(stars, go)
    assert fake.refused >= 2 and fake.sets(MOES) == [] and fake.sets(PLAIN) == []
    assert [r for r in fake.requests if r[1] == PLAIN]     # it was asked (and its answer could not be read)
    out = capsys.readouterr()
    for key in [*KEYS.values(), "an-0ld-l0cal-k3y"]:
        assert key not in out.out + out.err and key not in caplog.text      # never in a log or a test's output
        assert all(key not in t for _, t in stars.said)                      # never in a message to a page
    assert {s for s, _ in stars.said} == {"panel"}         # and only pages that may change it hear of the projectors


def test_nothing_goes_to_an_address_outside_the_home_network(server, stars, fake, rl, saved_state, monkeypatch):
    live(server, stars, rl, saved_state, monkeypatch, sel=(GALAXY,))
    server.tuya.save(devices(GALAXY, **{GALAXY: {"ip": "8.8.8.8"}}))

    async def go():
        await until(lambda: stars.status.get("devices") and stars.status["devices"][0]["state"] == "public")
        await asyncio.sleep(0.5)
    run(stars, go)
    assert fake.requests == []


# ---------- finding the devices ----------
def broadcast(dev, ip, version="3.3", encrypted=True) -> bytes:
    """A device's announcement as it sends it every few seconds (3.3: encrypted with Tuya's well-known key)."""
    body = json.dumps({"ip": ip, "gwId": dev, "active": 2, "ability": 0, "mode": 0, "encrypt": True,
                       "productKey": "invented00000000", "version": version}).encode()
    if encrypted:
        body = AESCipher(udpkey).encrypt(body, False)
    return M.pack_message(M.TuyaMessage(0, 0x13, 0, struct.pack(">I", 0) + body, 0, True, H.PREFIX_55AA_VALUE, None))


def free_udp_ports(n):
    socks = [socket.socket(socket.AF_INET, socket.SOCK_DGRAM) for _ in range(n)]
    for s in socks:
        s.bind(("127.0.0.1", 0))
    ports = [s.getsockname()[1] for s in socks]
    for s in socks:
        s.close()
    return ports


def test_find_hears_the_devices_and_keeps_their_addresses(server, stars, saved_state, monkeypatch):
    t = server.tuya
    assert t.heard(broadcast(GALAXY, "192.0.2.11")) == (GALAXY, {"ip": "192.0.2.11", "version": "3.3"})
    assert t.heard(broadcast(MOES, "192.0.2.12", "3.1", encrypted=False)) == (MOES, {"ip": "192.0.2.12", "version": "3.1"})
    assert t.heard(b"\x00\x00\x55\xaa nonsense") is None and t.heard(broadcast("../x", "192.0.2.13")) is None
    ports = free_udp_ports(2)
    monkeypatch.setattr(t, "LISTEN", "127.0.0.1")
    monkeypatch.setattr(t, "FIND_PORTS", tuple(ports))
    monkeypatch.setattr(t, "FIND_SECS", 1.0)
    t.save(devices(GALAXY, MOES, **{GALAXY: {"ip": ""}, MOES: {"ip": ""}}))

    def announce():
        time.sleep(0.3)
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.sendto(broadcast(GALAXY, "192.0.2.11", "3.4"), ("127.0.0.1", ports[1]))
            s.sendto(broadcast("bf00000000000000othr", "192.0.2.99"), ("127.0.0.1", ports[1]))   # not one of ours
            s.sendto(b"junk", ("127.0.0.1", ports[0]))

    async def go():
        threading.Thread(target=announce, daemon=True).start()
        await stars.find()
    asyncio.run(go())
    got = {d["id"]: d for d in t.load()}
    assert (got[GALAXY]["ip"], got[GALAXY]["version"]) == ("192.0.2.11", "3.4") and got[MOES]["ip"] == ""
    assert set(got) == {GALAXY, MOES} and stars.finding["heard"] == 1
    assert stat.S_IMODE(os.stat(t.device_file()).st_mode) == 0o600


# ---------- rights ----------
def test_guests_change_nothing_of_the_projectors(server, saved_state, monkeypatch):
    asked = []

    async def find():
        asked.append("find")
    monkeypatch.setattr(server.stars, "find", find)
    saved_state.update(stars=False, stars_amt=1.0, stars_sel="", star_laser=True, prompt="before")
    ctl_session(server, "guest", [{"set": {"stars": True, "stars_amt": 0.1, "stars_sel": GALAXY, "star_laser": False}},
                                  {"stars_find": True}, {"set": {"prompt": "after"}}],
                done=lambda: server.hub.state["prompt"] == "after")
    s = server.hub.state
    assert (s["stars"], s["stars_amt"], s["stars_sel"], s["star_laser"]) == (False, 1.0, "", True)
    assert asked == []
    ctl_session(server, "control", [{"stars_find": True}], done=lambda: asked == ["find"])


def test_a_guest_page_hears_nothing_of_the_projectors(server, saved_state):
    first = []

    def collect(role):
        from test_rights import client, ws_url
        with client(server, role).websocket_connect(ws_url(server, "/ctl", role)) as ws:
            for _ in range(12):
                m = ws.receive_json()
                first.append((role, m))
                if "state" in m:
                    break
            if role != "guest":
                for _ in range(5):
                    m = ws.receive_json()
                    first.append((role, m))
                    if "stars" in m:
                        break
    collect("guest")
    collect("control")
    assert not any("stars" in m for r, m in first if r == "guest")
    assert any("stars" in m for r, m in first if r == "control")


def test_the_status_says_when_no_chosen_projector_answers(server, stars, fake, rl, saved_state, monkeypatch):
    live(server, stars, rl, saved_state, monkeypatch, sel=(MOES,))
    server.tuya.save(devices(GALAXY, MOES, **{MOES: {"key": "an-0ld-l0cal-k3y"}}))
    monkeypatch.setattr(stars, "RETRY", 0.2)

    async def go():
        await until(lambda: stars.status.get("st") == "trouble", secs=6.0)   # never "connecting …" for ever
    run(stars, go)


def test_a_mapping_changed_in_the_file_reaches_a_projector_that_dreams_along(server, stars, fake, rl, saved_state, monkeypatch):
    live(server, stars, rl, saved_state, monkeypatch, sel=(GALAXY,))

    async def go():
        await until(lambda: len(fake.sets(GALAXY)) >= 1 and fake.dps[GALAXY]["53"] is True)
        n = len(fake.sets(GALAXY))
        await asyncio.sleep(0.05)
        server.tuya.save(devices(GALAXY, MOES, PLAIN, **{GALAXY: {"dps": {"laser": "62"}}}))   # the owner's own laser DP
        os.utime(server.tuya.device_file(), (time.time() + 5, time.time() + 5))
        await until(lambda: any("62" in (r[3] or {}) for r in fake.sets(GALAXY)[n:]), secs=4.0)
    run(stars, go)
    assert fake.dps[GALAXY]["53"] is False                 # the old laser DP got its state back first
    assert stars.projectors[GALAXY].before["62"] == 40     # and what the new one showed is kept


def test_the_laser_waits_half_a_second_a_blackout_nothing(server, stars, fake, rl, saved_state, monkeypatch):
    live(server, stars, rl, saved_state, monkeypatch, sel=(GALAXY,))

    async def go():
        await until(lambda: len(fake.sets(GALAXY)) >= 1)
        for i in range(12):                                # a laser switched on and off quickly (MIDI, scenes)
            server.hub.state["star_laser"] = bool(i % 2)
            await asyncio.sleep(0.1)
    run(stars, go)
    t = [r[0] for r in fake.sets(GALAXY)]
    assert all(b - a >= stars.TURN_GAP - 0.05 for a, b in zip(t, t[1:])), t


def test_the_setup_keeps_the_keys_only_in_the_file_and_never_the_secret(server, sandbox, monkeypatch, capsys):
    t = server.tuya
    secret = "s3cret-0f-the-cloud-project"
    t.save(devices(GALAXY, **{GALAXY: {"ip": "192.0.2.11", "profile": "moes", "dps": {"laser": "106"}}}))
    answers = iter(["invented-access-id", "europe", "eu"])
    monkeypatch.setattr("builtins.input", lambda prompt="": next(answers))
    monkeypatch.setattr(t.getpass, "getpass", lambda prompt="": secret)
    asked = []

    class Cloud:
        def __init__(self, **kw):
            asked.append(kw)
            self.apiSecret = kw["apiSecret"]

        def getdevices(self):
            return [{"id": GALAXY, "name": "Ceiling", "key": KEYS[GALAXY], "ip": "203.0.113.7", "product_name": "Star projector"},
                    {"id": MOES, "name": "Shelf", "key": KEYS[MOES], "product_name": "Star projector"},
                    {"id": "bf00000000000000nokey", "name": "Hub", "key": ""}]
    monkeypatch.setattr(t.tinytuya, "Cloud", Cloud)
    monkeypatch.setattr(t, "find", lambda: {MOES: {"ip": "192.0.2.12", "version": "3.4"}})
    assert t.setup() == 0
    assert asked[0]["apiRegion"] == "eu" and asked[0]["configFile"] == os.devnull   # "europe" asked again; no tinytuya.json
    got = {d["id"]: d for d in t.load()}
    assert set(got) == {GALAXY, MOES} and got[GALAXY]["ip"] == "192.0.2.11"           # the cloud's public address: never
    assert (got[GALAXY]["profile"], got[GALAXY]["dps"]) == ("moes", {"laser": "106"})   # the owner's mapping stays
    assert (got[MOES]["ip"], got[MOES]["version"]) == ("192.0.2.12", "3.4")
    assert stat.S_IMODE(os.stat(t.device_file()).st_mode) == 0o600
    out = capsys.readouterr()
    for k in [secret, *KEYS.values()]:
        assert k not in out.out + out.err
    for folder, _, files in os.walk(sandbox["HOME"] if sandbox["DREAM_CONFIG_DIR"].startswith(sandbox["HOME"]) else os.path.dirname(sandbox["DREAM_CONFIG_DIR"])):
        for f in files:
            with open(os.path.join(folder, f), "rb") as fh:
                assert secret.encode() not in fh.read(), f                      # the Secret: kept nowhere
    # the cloud knows no device (the app account is not linked): the file and its keys stay
    answers = iter(["invented-access-id", "eu"])
    Cloud.getdevices = lambda self: []
    before = open(t.device_file()).read()
    assert t.setup() == 1 and open(t.device_file()).read() == before
