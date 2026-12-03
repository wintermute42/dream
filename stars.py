"""Star projectors dream along (#271): aurora/star projectors of Smart Life (Tuya, e.g. SK20-like galaxy projectors) take
the dream's colour as their nebula's – roomlight.colour() (what the audience sees, smoothed and calm: no beat, no flash),
as bright as the picture, a strength of their own and the master fader with its blackout say – along a perceptual
curve (GAMMA: 30 % strength looks like 30 %, not like 70 %). Their laser (the stars) is on or off by the setting
star_laser (a playlist scene can switch it: laser=on|off); it shines at most LASER_CAP of what the device can, along the
same curve, and breathes with the picture's brightness (BREATH_LOW … 100 % of that); too low a level switches it off
rather than leaving it at the device's lowest (still bright) value. A drop, a trance or a new scene (roomlight.turned)
turns the nebula's colour by a third of the colour wheel at once; it glides back to the dream's colour within
ACCENT_SECS.

Locally only, with tinytuya (tuya.py): no cloud while Dream runs. The devices and their Local Keys are the device file
the one-time setup wrote (`tuya.json` in Dream's config folder, mode 0600); a page learns their names, addresses and
how they answer – never a key. Dream talks only to addresses in the home network.

The devices react within half a second to a second, so this is mood, not beat: a projector changes at most once a
second (EVERY) – the laser and a turn of the mood after TURN_GAP, a blackout at once. When a projector joins, what it
shows (the DPs Dream changes) is read and kept; when it leaves – unchosen, switched off, the stage silent, its mapping
changed, Dream stops – it gets that back. Every request runs beside the event loop with short timeouts, one at a time
per device; a device that does not answer is asked again later (ever more rarely) and slows nothing down."""
import asyncio
import colorsys
import concurrent.futures
import contextlib
import time

import hub
import net
import roomlight
import tuya

TICK = 0.2                       # the sender looks five times a second …
EVERY = 1.0                      # … a projector changes at most once a second
TURN_GAP = 0.5                   # … the laser and a turn of the mood come sooner, never sooner than this after the last
#                                  change; only on and off (a blackout) at once
ACCENT_TURN, ACCENT_SECS = 120.0, 8.0   # degrees the nebula turns on a drop or a new scene, seconds it takes back
ACCENT_SAT = 700                 # the turn shows even on a grey picture: at least this colourful (of 1000) at first
MIN_V = 10                       # Tuya's lowest value: a dark picture dims the nebula; only the master or 0 % darken it
GAMMA = 2.2                      # strength × master → brightness: perceptual (linear made 30 % look nearly full)
LASER_CAP = 600.0                # the laser at full strength, master and picture: 60 % of what the device can (10–1000)
LASER_MIN = 10.0                 # the device's lowest laser value …
LASER_OFF = 20.0                 # … the laser is switched off when the level would give less than this at full breath
BREATH_LOW = 0.4                 # the laser breathes with the picture: a black picture at 40 %, a bright one at 100 %
RETRY, RETRY_MAX = 2.0, 30.0     # seconds before a device that did not answer is asked again (doubling)
DOWN_AFTER = 2                   # failures in a row before the panel shows a device as not answering
HEARD_FOR = 30.0                 # seconds the panel shows what the last "Find" heard

pool = concurrent.futures.ThreadPoolExecutor(max_workers=4, thread_name_prefix="stars")   # never the loop's own


def perceived(level: float) -> float:
    """How bright a level (strength × master, 0–1) is sent (0–1): the perceptual curve, 0.3 → about 0.07."""
    return max(0.0, min(1.0, float(level))) ** GAMMA


def _hsv(rgb) -> tuple:
    return colorsys.rgb_to_hsv(*(max(0.0, min(255.0, float(c))) / 255 for c in rgb))


def hsv_of(rgb, level: float, turned: float) -> tuple:
    """The nebula's colour (hue 0–360, saturation and value 0–1000) for the dream's colour (r, g, b 0–255) at a level
    (strength × master), turned by a drop or a new scene turned seconds ago."""
    h, s, v = _hsv(rgb)
    k = max(0.0, 1 - turned / ACCENT_SECS) if turned >= 0 else 0.0
    return ((h * 360 + ACCENT_TURN * k) % 360, max(s * 1000, ACCENT_SAT * k),
            max(MIN_V, min(1000.0, 1000 * perceived(level) * v)))


def laser_of(rgb, level: float) -> float:
    """The laser's brightness (the device's 10–1000) at a level, breathing with the picture's brightness (the nebula's
    v); 0: too low a level – the laser is switched off rather than left at the device's lowest, still bright value."""
    full = LASER_CAP * perceived(level)
    if full < LASER_OFF:
        return 0.0
    return max(LASER_MIN, full * (BREATH_LOW + (1 - BREATH_LOW) * _hsv(rgb)[2]))


def want_of(rgb, level: float, laser: bool, turned: float) -> dict:
    """What a projector should show: {"on": False} (the blackout) or {"on": True, "hsv", "laser", "laser_v"}."""
    if level <= 0.005:
        return {"on": False}
    v = laser_of(rgb, level)
    return {"on": True, "hsv": hsv_of(rgb, level, turned), "laser": bool(laser) and v > 0, "laser_v": v or LASER_MIN}


def differs(a: dict | None, b: dict) -> bool:
    """Whether a projector showing a should be told b (small steps are left out: the device has enough to do)."""
    if a is None or a["on"] != b["on"] or (b["on"] and a["laser"] != b["laser"]):
        return True
    if not b["on"]:
        return False
    (h1, s1, v1), (h2, s2, v2) = a["hsv"], b["hsv"]
    return (min(abs(h1 - h2), 360 - abs(h1 - h2)) >= 3 or abs(s1 - s2) >= 20 or abs(v1 - v2) >= 20
            or (b["laser"] and abs(a["laser_v"] - b["laser_v"]) >= 20))


def at_once(a: dict | None, b: dict) -> bool:
    """A change that waits for nothing: the first, on or off (a blackout)."""
    return a is None or a["on"] != b["on"]


def soon(a: dict, b: dict) -> bool:
    """A change that does not wait for the second (only for TURN_GAP): the laser."""
    return a is not None and a["on"] and b["on"] and a["laser"] != b["laser"]


# ---------- one projector ----------
class Projector:
    """A device of the file: its mapping (found when it joins), what it showed before (to give it back), what it was
    told last and when, and how it answers."""

    def __init__(self, d: dict):
        self.d = d
        self.gone = False               # no longer in the device file: it gets its state back, then it is forgotten
        self.mapping: dict = {}
        self.before: dict | None = None    # its DPs before it joined; None: it is not Dream's
        self.told: dict | None = None      # the last want it got
        self.told_at = -1e9
        self.turn_seen = -1e9           # the turn of the mood it showed last
        self.job = None                 # the request on its way (a future of the pool), None: none
        self.fails, self.pause_until = 0, 0.0
        self.unknown = False            # it answered, but Dream knows none of its DPs (README: the mapping)
        self.remap = False              # its mapping changed in the file: it leaves (its state back) and joins anew

    def state(self, target: bool) -> str:
        """For the page: how the projector is."""
        if not self.d["ip"]:
            return "noip"
        if not net.home_address(self.d["ip"]):
            return "public"
        if self.unknown:
            return "nodps"
        if self.fails >= DOWN_AFTER:
            return "down"
        if self.before is not None and self.told is not None:
            return "live"
        return "joining" if target else "off"

    @property
    def busy(self) -> bool:
        return self.job is not None

    def _fire(self, job, on_ok) -> None:
        self.job = pool.submit(job)
        asyncio.wrap_future(self.job).add_done_callback(lambda f: self._done(f, on_ok))

    def _done(self, fut, on_ok) -> None:
        self.job = None
        try:
            got = fut.result()
        except (Exception, asyncio.CancelledError):    # no answer, not in time, wrong key or version: later again
            self.told = None                           # (and told everything anew then)
            self.fails += 1
            self.pause_until = time.monotonic() + min(RETRY * 2 ** (self.fails - 1), RETRY_MAX)
            return
        self.fails = 0
        on_ok(got)

    def step(self, now: float, target: bool, want, turn_at: float) -> None:
        """One look (TICK): at most one request on its way. want() → what it should show (asked only when needed)."""
        if self.busy or now < self.pause_until or not net.home_address(self.d["ip"] or "-"):
            return
        d = dict(self.d)
        if not target or self.remap:
            if self.before is not None:                # it leaves: its own state back
                back = dict(self.before)
                self._fire(lambda: tuya.send(d, back), lambda _: self._left())
            else:
                self.remap = False
            return
        if self.before is None:                        # it joins: what it shows now is kept
            self._fire(lambda: tuya.query(d), self._joined)
            return
        w = want()
        sooner = (turn_at > self.turn_seen or soon(self.told, w)) and now - self.told_at >= TURN_GAP
        if not (at_once(self.told, w) or sooner or (now - self.told_at >= EVERY and differs(self.told, w))):
            return
        dps = tuya.dps_of(self.mapping, w)
        self.told, self.told_at, self.turn_seen = w, now, max(self.turn_seen, turn_at)
        self._fire(lambda: tuya.send(d, dps), lambda _: None)

    def _joined(self, dps: dict) -> None:
        self.mapping = tuya.mapping_of(self.d, dps)
        if not self.mapping:
            self.unknown = True
            self.pause_until = time.monotonic() + RETRY_MAX
            return
        self.unknown = False
        roles = [v[0] if r == "mode" else v for r, v in self.mapping.items()]
        self.before = {dp: dps[dp] for dp in roles if dp in dps}
        self.told = None

    def _left(self) -> None:
        self.before = self.told = None
        self.told_at = -1e9


# ---------- what the pages learn (never a key) ----------
status: dict = {"st": "off"}
projectors: dict = {}                   # id → Projector, in the order of the device file
file_stamp = {"at": -1.0}
finding: dict = {"task": None, "heard": None, "at": 0.0}


stopping: dict = {"on": False}          # Dream stops: nothing more is sent but the previous states


def _say(**st) -> None:
    """The status to every page that may change it (the panel, Dream Control) – only when it changed."""
    hub.tell_control("stars", status, st)


def msg() -> dict:
    return {"stars": dict(status)}


def chosen() -> set:
    return {k for k in str(hub.state.get("stars_sel") or "").split("+") if k}


def reload() -> None:
    """The device file changed (the setup ran, find() wrote addresses): the projectors anew – one that left the file
    first gets its state back."""
    file_stamp["at"] = tuya.stamp()
    devices = tuya.load()
    for p in projectors.values():
        p.gone = True
    for d in devices:
        p = projectors.get(d["id"])
        if p is None:
            projectors[d["id"]] = Projector(d)
        else:
            if any(p.d.get(k) != d.get(k) for k in ("ip", "key", "version", "profile", "dps")):
                p.fails, p.pause_until, p.unknown = 0, 0.0, False   # a new address, key or mapping: asked at once
                p.remap = p.remap or (p.before is not None and any(p.d.get(k) != d.get(k) for k in ("profile", "dps")))
            p.d, p.gone = d, False


def step(now: float) -> None:
    """One look: the file, every projector, the status."""
    if stopping["on"]:
        return
    if tuya.stamp() != file_stamp["at"]:
        reload()
    on, fresh, sel = bool(hub.state.get("stars")), roomlight.light.fresh(now), chosen()
    rgb, lv, laser, turned = None, 0.0, bool(hub.state.get("star_laser", True)), roomlight.light.turned(now)

    def want():
        nonlocal rgb, lv
        if rgb is None:
            rgb, lv = roomlight.light.colour(now), hub.light_level(now, "stars_amt")
        return want_of(rgb, lv, laser, turned)
    for pid, p in list(projectors.items()):
        target = on and fresh and pid in sel and not p.gone
        p.step(now, target, want, roomlight.light.turn_at)
        if p.gone and p.before is None and not p.busy:
            projectors.pop(pid)
    rows = [{"id": pid, "name": p.d["name"], "product": p.d["product"], "ip": p.d["ip"],
             "state": p.state(on and fresh and pid in sel)} for pid, p in projectors.items() if not p.gone]
    live = sum(r["state"] == "live" for r in rows)
    picked = [r for r in rows if r["id"] in sel]
    st = ("nokeys" if not rows else "live" if live else "wait" if on and picked and not fresh
          else "trouble" if on and picked and not any(r["state"] == "joining" for r in picked) else "ready")
    extra = {"n": live} if live else {}
    if finding["task"] is not None:
        extra["finding"] = True
    elif finding["heard"] is not None and now - finding["at"] < HEARD_FOR:
        extra["heard"] = finding["heard"]
    _say(st=st, devices=rows, **extra)


async def keep() -> None:
    """Runs as long as Dream does (server.py): looks after the projectors five times a second."""
    while True:
        try:
            step(time.monotonic())
        except Exception as e:                     # never the end of the projectors for the rest of the show
            print("stars:", type(e).__name__, flush=True)   # (never the text: it could carry what a device sent)
        await asyncio.sleep(TICK)


async def find() -> None:
    """The owner pressed "Find": Dream listens for the devices' broadcasts and keeps the addresses of its own ones."""
    if finding["task"] is not None:
        return
    finding["task"], finding["heard"] = asyncio.current_task(), None
    try:
        heard = await asyncio.get_running_loop().run_in_executor(None, tuya.find)
        devices = tuya.load()
        if devices:
            tuya.save(tuya.placed(devices, heard))
        finding["heard"] = sum(d["id"] in heard for d in devices)
    except OSError:
        finding["heard"] = 0
    finally:
        finding["task"], finding["at"] = None, time.monotonic()


def stop() -> None:
    """Dream stops (server.py): nothing more is sent, the requests on their way are waited for, and the projectors that
    dream along get their previous state back at once (blocking, at most a few seconds)."""
    stopping["on"] = True
    concurrent.futures.wait([p.job for p in projectors.values() if p.job], timeout=2 * tuya.TIMEOUT + 0.5)
    back = {p: dict(p.before) for p in projectors.values() if p.before is not None}
    if not back:
        return
    run = concurrent.futures.ThreadPoolExecutor(max_workers=min(8, len(back)), thread_name_prefix="stars-back")
    try:
        futs = {run.submit(tuya.send, dict(p.d), dps): p for p, dps in back.items()}
        done, _ = concurrent.futures.wait(futs, timeout=tuya.TIMEOUT + 1.0)
        for f in done:
            with contextlib.suppress(Exception):
                f.result()
                futs[f]._left()
    finally:
        run.shutdown(wait=False, cancel_futures=True)
