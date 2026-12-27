"""The control line /ctl: the stage and every remote, Dreamy Eyes included, talk to Dream over it. What a device may
say is decided here by its role (rights.py) – never only in the page. Also the live feeds a device lends: its camera
and its motion sensors (#146)."""
import asyncio
import contextlib
import json
import math
import os
import time

from fastapi import WebSocket, WebSocketDisconnect

import claude
import cloud
import config
import dance
import danceprofiles
import depthfeed
import director
import eyes
import hub
import hue
import i18n
import inputs
import knobs
import looks
import measure
import media
import midi
import movement
import outbox
import recording
import rights
import roomlight
import scenes
import settings
import stars
import windows
import wish
import words
import wled
from web import app


async def wled_find(sock) -> None:
    """#212: the WLED devices in the network, to the page that asked."""
    found = await wled.find()
    outbox.post(sock, json.dumps({"wled": {**wled.status, "found": found}}))


async def hue_find(sock) -> None:
    """#272: the Hue Bridges in the network, to the page that asked."""
    found = await hue.find()
    outbox.post(sock, json.dumps({"hue": {**hue.status, "found": found}}, ensure_ascii=False))


@app.websocket("/ctl")
async def ctl(sock: WebSocket):
    if not rights.ws_can(sock, "ctl"):             # #201: a dream window only looks (/view)
        await sock.close(code=4403)
        return
    await sock.accept()
    outbox.box(sock)
    if not hub.live.get("loop"):                       # the background loops start with the first client
        hub.live["loop"] = asyncio.create_task(scenes.scene_loop())
        hub.live["midi"] = asyncio.create_task(inputs.midi_loop())
        hub.live["sensors"] = asyncio.create_task(inputs.sensor_loop())
        hub.live["aimask"] = asyncio.create_task(eyes.aimask_loop())   # #160
        hub.live["worlds"] = asyncio.create_task(eyes.world_loop())    # #224
    key_role = rights.ws_role(sock)
    role = key_role
    if role == "control" and "control" in hub.roles.values():
        role = "guest"                             # #148: one Dream Control at a time; this one may take over
    kind = "stage" if sock.query_params.get("role") == "stage" and rights.can(key_role, "stage") else "remote"
    bucket = [20.0, time.monotonic()]              # #175: a guest's message allowance
    try:                                           # #193: from the registration on – a device that leaves while it is
        hub.clients[sock] = kind                   # greeted, or a greeting that fails, leaves nothing behind
        hub.roles[sock], hub.key_roles[sock] = role, key_role
        if sock.query_params.get("as") == "eyes" and rights.can(key_role, "eyes"):   # by its key, not its turn
            eyes.eyes_pages.add(sock)                       # #166: a Dreamy Eyes page, whatever key it came with
        lang = i18n.from_cookie(sock.cookies.get("dream-lang"))
        i18n.current.set(lang)
        if kind == "stage" and lang:                   # #132: what all see (MIDI, cloud) speaks the stage's language
            i18n.fallback["lang"] = lang
        outbox.post(sock, json.dumps(role_msg(sock)))
        outbox.post(sock, json.dumps(feeds_msg(sock) if not rights.can(role, "eyes_only") else {"feeds_mine": [], **eyes.aimask_msg()}))
        if sock in eyes.eyes_pages and not rights.can(role, "eyes_only"):   # #166: a Dreamy Eyes page on a Control device gets the faces too
            outbox.post(sock, json.dumps(eyes.aimask_msg()))
        if sock in eyes.eyes_pages or rights.can(role, "eyes_only"):   # #230: where the painted faces have their eyes, brows, mouth
            windows.marks_greet(sock)
        if sock in eyes.eyes_pages or rights.can(role, "eyes"):   # #172: how often the trance may come
            outbox.post(sock, json.dumps({"eyes_cfg": eyes.eyes_cfg, **eyes.world_msg()}))   # … and the style world (#221)
        if rights.can(role, "control") and cloud.cloud_cache["st"]:   # #176: the cloud's latest status
            outbox.post(sock, json.dumps({"cloud": cloud.cloud_cache["st"]}))
        if not rights.can(role, "eyes_only"):
            outbox.post(sock, json.dumps(inputs.midi_msg()))      # #336: with the knob box
            outbox.post(sock, json.dumps({"sensors": {"map": inputs.sens.mapping}}))
            # #235: the dance mapping table; #243: whether the dance lab is open, records or plays
            # #266: the sets and the dancers' measures with it – their names only for this Mac and Dream Control (rights.scrub)
            outbox.post(sock, json.dumps(rights.scrub(role, {"dance": {**dance.msg()["dance"], **danceprofiles.msg()["dance"],
                                                                       "lab": hub.live.get("dance_lab") or {}}}), ensure_ascii=False))
            outbox.post(sock, json.dumps(movement.msg(hub.state)))   # #249: the register of movement sources
            if kind == "stage" and movement.presence.calm:   # nobody in front of Dreamy Eyes: a stage that comes now is calm too
                outbox.post(sock, json.dumps({"cmd": "calm"}))
            outbox.post(sock, json.dumps(rights.scrub(role, {"state": hub.state, "playlists": scenes.playlist_names(), "gallery": media.gallery_list(), "stack": media.stack_list(), "media": media.current["media"], "stagesays": hub.live.get("stagesays", {}),
                                             "cams": hub.live.get("cams", []), "lan": config.LAN,
                                             "schema": settings.page_schema(), "homes": settings.page_homes(), "worlds": list(settings.WORLDS),   # #224: the band of worlds
                                             **eyes.drift_msg(time.monotonic()), **hub.status_msg()}), ensure_ascii=False))
        if rights.can(role, "control"):                # #212: the room light's status (after the state: the page knows the switch)
            outbox.post(sock, json.dumps(wled.msg()))
            outbox.post(sock, json.dumps(hue.msg(), ensure_ascii=False))   # #272: the Hue lamps' (never the bridge's key)
            outbox.post(sock, json.dumps(stars.msg(), ensure_ascii=False))   # #271: the star projectors' (never a Local Key)
            if kind != "stage" and isinstance(hub.live.get("autostate"), dict):   # #371: the autopilot as the stage last told it
                outbox.post(sock, json.dumps({"cmd": "autostate", "arg": hub.live["autostate"]}, ensure_ascii=False))
            outbox.post(sock, json.dumps(depthfeed.msg()))        # #344: whether the depth of pictures is there
            recording.greet(sock)                      # #276: whether the output is recorded, the room left
            outbox.post(sock, json.dumps(inputs.wear_msg()))   # #277: the worn devices (never a token)
            outbox.post(sock, json.dumps(looks.msg(), ensure_ascii=False))   # #291: the looks of the new panel
            outbox.post(sock, json.dumps(claude.msg(), ensure_ascii=False))   # #294: Claude's state and what it cost
            outbox.post(sock, json.dumps(wish.msg(), ensure_ascii=False))         # #296, #307: the Claude field's last answer
            outbox.post(sock, json.dumps(words.msg(), ensure_ascii=False))        # #207: which way writes the words
        await hub.broadcast(hub.status_msg())
        while True:
            raw = await sock.receive()
            if raw.get("type") == "websocket.disconnect":
                break
            if raw.get("bytes") is not None:      # #146: a picture of the live camera (only its device's)
                await feed_frame(sock, raw["bytes"])
                continue
            try:
                msg = json.loads(raw.get("text") or "null")
            except (ValueError, RecursionError):   # #208: not JSON, or nested too deep – not taken, the line stays
                continue
            if not isinstance(msg, dict):
                continue
            if sock in eyes.eyes_pages or rights.can(hub.roles.get(sock), "eyes_only"):   # #166: also eyes on a Control device
                eyes.eyes_note(msg)
                eyes_energy(sock, msg.get("move"))     # #249: the energy in front of the eyes – a number, never a picture
                if msg.get("eyes_mood") in windows.WINDOW_MOODS:  # #201: the dream windows feel with the eyes
                    await windows.windows_mood(msg["eyes_mood"])
                if msg.get("eyes_mood") == "trance":       # #212: … and the room light flashes
                    roomlight.flash()
            mr = msg.get("measure_report")             # #180: a device's frames during a measurement run
            if measure.measure["run"] and isinstance(mr, dict) and len(measure.measure["reports"]) < 50:
                kind = mr.get("kind") if mr.get("kind") in ("stage", "eyes", "remote", "output") else "other"
                with contextlib.suppress(TypeError, ValueError, OverflowError):
                    measure.measure["reports"][(kind, id(sock))] = {
                        **{k: float(min(max(float(mr.get(k) or 0), 0), 10000)) for k in ("fps", "ms_avg", "ms_p95", "slow_pct")},
                        "render": mr.get("render") if mr.get("render") in ("webgl2", "canvas") else "",
                        # #205: the stage's share of pictures that came with a flow field, and what a field cost
                        **{k: float(min(max(float(mr[k]), 0), 10000)) for k in ("flow_pct", "flow_ms", "light_ms") if k in mr}}
            if rights.can(hub.roles.get(sock), "eyes_only"):  # #156: Dreamy Eyes only lends (or stops) its front camera
                f = msg.get("feed")
                msg = {"feed": {"cam": bool(f.get("cam")), "facing": "user"}} if isinstance(f, dict) and "cam" in f else {}
            if msg.get("feed_end") in ("cam", "motion") and rights.can(hub.roles.get(sock), "control"):
                await feed_end_other(sock, msg["feed_end"])
            if "feed" in msg and isinstance(msg["feed"], dict):
                await feed_set(sock, msg["feed"])
            if "motion_in" in msg and isinstance(msg["motion_in"], dict) and motion_of(sock):
                feed_motion(msg["motion_in"], motion_of(sock))
                if len(msg) == 1:                      # motion alone, ~30 times a second: nothing else to read in it,
                    continue                           # and none of a guest's allowance spent (#237: the second phone)
            if "led" in msg and kind == "stage":       # #212: the colour of what the audience sees, a beat, a flash
                roomlight.take(msg["led"])
                if len(msg) == 1:                      # about a dozen times a second: nothing else to read in it
                    continue
            if msg.get("wled_find") is True and rights.can(hub.roles.get(sock), "control") and (   # #212: WLED devices
                    not hub.live.get("wled_find") or hub.live["wled_find"].done()):                  # over mDNS, one search at a time
                hub.live["wled_find"] = asyncio.create_task(wled_find(sock))
            # #272: the Hue Bridge – find it, pair with it (that writes the key into the config folder), forget the key
            if rights.can(hub.roles.get(sock), "control"):
                if msg.get("hue_find") is True and (not hub.live.get("hue_find") or hub.live["hue_find"].done()):
                    hub.live["hue_find"] = asyncio.create_task(hue_find(sock))
                if msg.get("hue_pair") is True:
                    hub.live["hue_pair"] = asyncio.create_task(hue.pair())
                if msg.get("hue_unpair") is True:
                    hue.unpair()
                if msg.get("stars_find") is True:      # #271: listen for the star projectors' addresses (writes the device file)
                    hub.live["stars_find"] = asyncio.create_task(stars.find())
                if "wear" in msg:                      # #277: allow a StickS3's button to move the clutch, or not
                    inputs.wear_op(msg["wear"])
                if "looks" in msg and await looks.op(msg["looks"]):   # #291: play, keep or delete a look
                    looks_tell()
                if isinstance(msg.get("wish"), str) and (not hub.live.get("wish") or hub.live["wish"].done()):
                    hub.live["wish"] = asyncio.create_task(wish.wish(msg["wish"]))   # #296, #307: costs (Haiku)
                if isinstance(msg.get("director"), dict) and "ask" in msg["director"]:   # #368: the next chapters (costs: Haiku)
                    director.request(sock, msg["director"]["ask"])
                if isinstance(msg.get("director"), dict) and "explain" in msg["director"]:   # #371: how it does it (the stronger tier)
                    director.explain_request(sock, msg["director"]["explain"])
                if msg.get("wish_undo") is True:
                    await wish.undo()
                if msg.get("wish_do") is True:          # #308: "Do it" under an answer from the manual
                    await wish.do_offer()
                if msg.get("claude_check") is True and (not hub.live.get("claude_check") or hub.live["claude_check"].done()):
                    hub.live["claude_check"] = asyncio.create_task(claude.check_async())   # #294: free, no tokens
            if "glow" in msg:                          # #237: the phone that lends its motion glows as a light marker
                await glow_set(sock, msg["glow"])
            if rights.can(hub.roles.get(sock), "control"):    # #172: Dream Control sends the eyes into trance / sets how often
                if msg.get("eyes_trance") is True:
                    await eyes.eyes_send({"trance": True})
                ec = msg.get("eyes_cfg")
                if isinstance(ec, dict) and ec.get("trance_every") in eyes.TRANCE_CHOICES:
                    eyes.eyes_cfg["trance_every"] = ec["trance_every"]
                    with contextlib.suppress(OSError):
                        os.makedirs(hub.STATE_DIR, exist_ok=True)
                        with open(eyes.EYES_CFG_FILE, "w") as f:
                            json.dump(eyes.eyes_cfg, f)
                    await eyes.eyes_send({"eyes_cfg": eyes.eyes_cfg}, also_control=True)
            if msg.get("take_control") and rights.can(hub.key_roles.get(sock), "take_over"):
                await take_control(sock)
            if msg.get("renew_guest") and rights.can(key_role, "stage"):
                await renew_guest()
            if rights.can(hub.roles.get(sock), "set:guest"):  # #148: a guest steers only the safe settings
                now_m = time.monotonic()           # #175: and not faster than about 20 messages a second
                bucket[0] = min(20.0, bucket[0] + (now_m - bucket[1]) * 20); bucket[1] = now_m
                if bucket[0] < 1:
                    continue
                bucket[0] -= 1
                msg = {k: v for k, v in msg.items() if k in ("set", "cmd", "auto")}
                if isinstance(msg.get("set"), dict):
                    msg["set"] = settings.guest_changes(msg["set"])
                if not is_name(msg.get("cmd")) or msg["cmd"] not in rights.GUEST_CMDS:
                    msg.pop("cmd", None)
            if msg.get("reset") in (True, "undo") and rights.can(hub.roles.get(sock), "set:all"):   # #216: never a guest
                await (hub.reset_undo() if msg["reset"] == "undo" else hub.reset())
            if "set" in msg and isinstance(msg["set"], dict):
                # #370: the drift waits for the autopilot as for a hand – and says which (never a guest's word for it)
                eyes.drift["by_auto"] = bool(msg.get("auto")) and rights.can(hub.roles.get(sock), "set:all")
                try:
                    await hub.apply(msg["set"], exclude=sock, by=None if msg.get("auto") else kind)
                finally:
                    eyes.drift["by_auto"] = False
            if is_name(msg.get("cmd")):            # one-off actions, handled by the stage
                if msg["cmd"] == "next":
                    await scenes.next_scene(force=True)
                elif msg["cmd"] == "blackout":         # #241: the server keeps what the master was before
                    await hub.blackout(by=kind)
                elif msg["cmd"] == "rec":              # #276: recording the output – never a guest (GUEST_CMDS)
                    await recording.command(msg.get("arg"), by=kind)
                elif msg["cmd"] == "stagesays":        # #372: the stage's hint lines, kept for a page that comes later
                    said = stage_says(msg.get("arg")) if kind == "stage" else {}
                    if said:
                        hub.live.setdefault("stagesays", {}).update(said)
                        await hub.broadcast({"cmd": "stagesays", "arg": said}, exclude=sock)
                else:
                    if msg["cmd"] == "autostate" and isinstance(msg.get("arg"), dict) and not msg["arg"].get("on"):
                        eyes.drift["auto"] = False         # #370: the autopilot is off – it leads no world
                    if msg["cmd"] == "autostate" and kind == "stage" and isinstance(msg.get("arg"), dict):
                        hub.live["autostate"] = msg["arg"]   # a panel or window that comes later knows at once what it leads
                    await hub.broadcast({"cmd": msg["cmd"], "arg": msg.get("arg")}, exclude=sock)
            if "midi_learn" in msg:                # the next touched MIDI control gets this target
                t = msg["midi_learn"]
                inputs.midi_learn.clear()
                if is_name(t) and (t in midi.TARGETS or t in midi.ACTIONS):
                    inputs.midi_learn["target"] = t
            if is_name(msg.get("sensor_learn")) and msg["sensor_learn"] in midi.TARGETS:
                inputs.sens.start_learning(msg["sensor_learn"])
            if "sensor_forget" in msg or "sensor_invert" in msg or "sensor_impulse" in msg or "sensor_sens" in msg:
                inputs.sensor_setting(msg)
                await hub.broadcast({"sensors": {"map": inputs.sens.mapping}})
            if "rec_error" in msg and kind == "stage":   # #276: the stage could not record – the pages say why
                recording.stage_error(msg["rec_error"])
            if isinstance(msg.get("dance_lab"), dict) and kind == "stage":   # #243: the lab's state, for Dream Control's card
                lab = {k: bool(msg["dance_lab"].get(k)) for k in ("open", "rec", "play")}
                hub.live["dance_lab"] = lab
                await hub.broadcast({"dance": {"lab": lab}}, exclude=sock)
            # #235: never a guest; #249: the mode whose table it is – #265: the mood's or flowtrack's, never the dance's
            if "dance_map" in msg and rights.can(hub.roles.get(sock), "control") and is_name(msg.get("mode")) and msg["mode"] in dance.TABLE_MODES:
                await hub.broadcast(inputs.dance_map(msg["dance_map"], msg["mode"]))
            if "dance_slots" in msg and rights.can(hub.roles.get(sock), "control"):   # #265: the movement sets of Dream Dance
                await hub.broadcast(inputs.dance_slots(msg["dance_slots"]))
            if "dance_profiles" in msg and rights.can(hub.roles.get(sock), "control"):   # #266: the dancers' measures
                await hub.broadcast(inputs.dance_profiles(msg["dance_profiles"]))
            if "midi_forget" in msg:
                key = str(msg["midi_forget"])
                if knobs.is_box(key):                 # #336: a knob with a default stays unassigned
                    knobs.forget(inputs.midi_map, key)
                else:
                    inputs.midi_map.pop(key, None)
                midi.save_map(inputs.midi_map)
                await hub.broadcast(inputs.midi_msg())
            if "cams" in msg and kind == "stage" and isinstance(msg["cams"], list):   # the Mac's cameras, by name
                hub.live["cams"] = [str(c)[:200] for c in msg["cams"][:12]]
                await hub.broadcast({"cams": hub.live["cams"]}, exclude=sock)
            if "rule" in msg and kind == "stage" and movement.camera_on(hub.state):
                for name in msg["rule"] if isinstance(msg["rule"], list) else [msg["rule"]]:
                    await inputs.on_rule(str(name)[:60])
            if isinstance(msg.get("live"), dict) and kind == "stage":   # the stage reports fps
                lv = msg["live"]
                hub.live["fps"] = rate(lv.get("fps"), hub.live["fps"])
                hub.live["flow_rate"] = rate(lv.get("flow_rate"), 0.0)
                hub.live["gpu_ms"] = round(min(rate(lv.get("gpu_ms"), 0.0), 600000.0))   # #305: for "it stutters"
                hub.live["way_ms"] = round(min(rate(lv.get("way_ms"), 0.0), 600000.0))
                await hub.broadcast(hub.status_msg())
    except (WebSocketDisconnect, RuntimeError, ValueError):
        pass
    finally:
        hub.clients.pop(sock, None)
        if kind == "stage":
            hub.live.pop("autostate", None)      # #371: what the autopilot leads went with the stage
        if kind == "stage" and hub.live.pop("dance_lab", None):   # #243: the lab is the stage's – gone with it
            await hub.broadcast({"dance": {"lab": {}}})
        if kind == "stage" and "stage" not in hub.clients.values() and hub.live.pop("stagesays", None):   # #372: no stage, no lines
            await hub.broadcast({"cmd": "stagesays", "arg": {k: {"t": "", "warn": False} for k in STAGE_SAYS}})
        hub.roles.pop(sock, None)
        hub.key_roles.pop(sock, None)
        eyes.eyes_pages.discard(sock)
        movement.sources.drop(eyes_ids.pop(sock, ["", 0])[0])
        outbox.drop(sock)
        await feeds_end(sock)
        await hub.broadcast(hub.status_msg())


# #372: the hint lines the stage writes into the old panel, for the new one – only these, only text
STAGE_SAYS = ("srchint", "autohint", "guideline", "lookhint", "fxstate", "flowwhy", "calibstate", "posestate",
              "clutchnote", "outcount", "depthline", "bodyline")


def stage_says(arg) -> dict:
    """What a stage's `stagesays` may carry: the known lines, each a short text and whether it warns."""
    if not isinstance(arg, dict):
        return {}
    return {k: {"t": str(v.get("t") or "")[:300], "warn": bool(v.get("warn"))}
            for k, v in arg.items() if k in STAGE_SAYS and isinstance(v, dict)}


def looks_tell() -> None:
    """#291: the looks to every page with the right "control" (the panels, Dream Control) – queued, never awaited."""
    data = json.dumps(looks.msg(), ensure_ascii=False)
    for c in list(hub.clients):
        if rights.can(hub.roles.get(c), "control") and not rights.can(hub.roles.get(c), "eyes_only"):
            outbox.post(c, data)


eyes_ids: dict = {}         # #249: a Dreamy Eyes page's socket → [its id in the register of movement sources, last value at]
eyes_seq = {"n": 0}


def eyes_energy(sock, m) -> None:
    """#249: Dreamy Eyes report how much moves in front of them – {"e": energy, "c": confidence}, both 0 … 1, worked
    out on the phone. Nothing else of it is taken, and not more often than about twelve times a second."""
    if not isinstance(m, dict):
        return
    now = time.monotonic()
    if sock not in eyes_ids:
        eyes_seq["n"] += 1
        eyes_ids[sock] = [f"eyes:{eyes_seq['n']}", -1e9]
    mine = eyes_ids[sock]
    if now - mine[1] >= 0.08 and movement.sources.report(mine[0], "eyes", f"Dreamy Eyes {mine[0][5:]}", m.get("e"), m.get("c", 1.0), now):
        mine[1] = now


def is_name(v) -> bool:
    """#208: a command, a target, a key is a text. Anything else a device sends in its place (a list, a number) is not
    looked up anywhere – a value that cannot be hashed would end the device's connection."""
    return isinstance(v, str)


def rate(v, default: float) -> float:
    """#208: a rate the stage reports (pictures a second): a finite number that is not negative, else the default."""
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return default
    try:
        v = float(v)
    except OverflowError:
        return default
    return v if math.isfinite(v) and v >= 0 else default


def role_msg(sock) -> dict:
    """#148: what this client may do; a second Dream Control may take over from the first."""
    role = hub.roles.get(sock)
    return {"role": role, "can_take": rights.can(hub.key_roles.get(sock), "take_over") and role != "control",
            "can": sorted(rights.ROLES[role].can) if role in rights.ROLES else []}


async def take_control(sock):
    """#148: this Dream Control takes over; the one before goes on as a guest (and may take it back)."""
    if hub.roles.get(sock) != "control":
        await feeds_end(sock)                      # #237: what it lent as the second phone ends with standing by
    for c, r in list(hub.roles.items()):
        if r == "control" and c is not sock:
            hub.roles[c] = "guest"
            await feeds_end(c)                     # #146: its camera and motion end with its rights
            outbox.post(c, json.dumps({**role_msg(c), "taken": True}))
    hub.roles[sock] = "control"
    outbox.post(sock, json.dumps(role_msg(sock)))
    # #266: standing by it was told no names – now it is Dream Control: the sets and the dancers' measures
    outbox.post(sock, json.dumps({"set": {k: hub.state[k] for k in rights.NAMED_SETTINGS},
                                  "dance": {"slots": dance.slots_msg(), **danceprofiles.msg()["dance"]}}, ensure_ascii=False))


# ---------- #146: live camera and motion of the Dream Control device ----------
# The one device that sends its live camera, and the phones that lend their motion: Dream Control ("motion") and –
# #237 – a second phone that holds Dream Control's key and stands by ("motion2": its motion and its glow, nothing else).
feeds: dict = {"cam": None, "motion": None, "motion2": None}
feed_info: dict = {}        # kind -> what the stage shows about it ({"facing": "user" | "environment"})
MOTION = dict(zip(("motion", "motion2"), inputs.SENDER_PHONES))   # the slot → the name its values come under


def motion_of(sock) -> str | None:
    """The slot this device lends its motion in, or None."""
    return next((k for k in MOTION if feeds[k] is sock), None)


def second_phone(sock) -> bool:
    """#237: a device that came with Dream Control's key while another one is Dream Control (the one that "may take
    over"): it steers as a guest, and may lend its motion and glow as a light marker – the second hand."""
    return hub.roles.get(sock) != "control" and rights.can(hub.key_roles.get(sock), "take_over")


def slot_for(sock, kind: str) -> str | None:
    """Where this device may lend that kind of feed: Dream Control, this Mac and Dreamy Eyes (its camera only – the
    /ctl filter) as ever; the second phone its motion only. None: it may not."""
    if rights.can(hub.roles.get(sock), "feed"):
        return kind
    return "motion2" if kind == "motion" and second_phone(sock) else None


def mine(sock) -> list:
    """Which feeds are this device's own, as it names them itself (it need not know which phone it is)."""
    return [("motion" if k in MOTION else k) for k, c in feeds.items() if c is sock]


def feeds_msg(sock=None) -> dict:
    """What the stage shows (who sends what) and, for one device, which feeds are its own. #237: the colour a phone
    glows in is told only to this Mac (the stage and its panel) – a phone hears of its own glow alone (`glow_of`)."""
    knows = sock is not None and rights.can(hub.roles.get(sock), "stage")
    msg = {"feeds": {k: ({"by": "Dream Control", **feed_info.get(k, {}),
                          **({"glow": movement.glows.by[MOTION[k]]} if knows and movement.glows.by.get(MOTION.get(k)) else {})}
                         if c else None) for k, c in feeds.items()}}
    if sock is not None:
        msg["feeds_mine"] = mine(sock)
    return msg


async def feeds_changed():
    for c in list(hub.clients):
        msg = feeds_msg(c)
        if rights.can(hub.roles.get(c), "eyes_only"):
            msg = {"feeds_mine": mine(c)}
        outbox.post(c, json.dumps(msg))


async def feed_set(sock, want: dict):
    """{"cam": true, "facing": "environment"} / {"cam": false} / {"motion": true|false}: only Dream Control or this
    Mac may send a live feed (#237: the second phone its motion); a newer one takes over (the device before is told)."""
    changed = False
    for kind in ("cam", "motion"):
        slot = slot_for(sock, kind)
        if kind not in want or not slot:
            continue
        if want[kind]:
            old = feeds[slot]
            feeds[slot] = sock
            by = "Dreamy Eyes" if rights.can(hub.roles.get(sock), "eyes_only") else MOTION.get(slot, "Dream Control")
            feed_info[slot] = ({"by": by, "facing": "user" if want.get("facing") == "user" else "environment"}
                               if kind == "cam" else {"by": by})
            if old is not None and old is not sock:
                glow_end(slot)                         # #237: the glow of the device before goes with its motion
                outbox.post(old, json.dumps({"feed_taken": kind}))
            if kind == "cam" and (hub.state["mode"] != "cam" or hub.state["cam_device"] != "device"):
                await hub.apply({"mode": "cam", "cam_device": "device"}, by="remote")
            changed = True
        elif feeds[slot] is sock:
            await feed_stop(slot)
            changed = True
    if changed:
        await feeds_changed()


async def feed_stop(kind: str):
    feeds[kind] = None
    feed_info.pop(kind, None)
    glow_end(kind)                                 # #237: no glow without the motion it belongs to
    if kind == "cam" and hub.state["cam_device"] == "device":   # never falls back to the Mac's camera by itself
        await hub.apply({"cam_device": "", **({"mode": "dream"} if hub.state["mode"] == "cam" else {})}, by="remote")


async def feed_end_other(sock, kind: str):
    """#156: Dream Control (or this Mac) ends a feed another device sends – e.g. the Dreamy Eyes' camera."""
    owner = feeds[kind]
    if owner is None or owner is sock:
        return
    await feed_stop(kind)
    outbox.post(owner, json.dumps({"feed_taken": kind}))
    await feeds_changed()


async def feeds_end(sock):
    ended = [k for k, c in feeds.items() if c is sock]
    for kind in ended:
        await feed_stop(kind)
    if ended:
        await feeds_changed()


MAX_FRAME = 1024 * 1024


async def feed_frame(sock, data: bytes):
    """A JPEG of the device's camera, passed on to the stage(s) as it is; nothing is kept – #219: no copy for a
    portrait either, whoever lends the camera."""
    if feeds["cam"] is not sock or not data or len(data) > MAX_FRAME or data[:2] != b"\xff\xd8":
        return
    for c, kind in list(hub.clients.items()):
        if kind == "stage" and not outbox.post_frame(c, data):   # #187: the latest picture only, never waited for
            hub.clients.pop(c, None)


MOTION_ADDR = {"acc": "accelerometer", "lin": "linear_acceleration", "gyro": "gyroscope", "ori": "orientation"}
MOTION_ROOT = {"motion": "/device/", "motion2": "/device2/"}   # #237: the second phone has channels of its own


def feed_motion(m: dict, slot: str = "motion"):
    """The device's motion sensors become sensor channels like OSC (#105): learning and strikes work the same."""
    for k, addr in MOTION_ADDR.items():
        v = m.get(k)
        if isinstance(v, list) and 0 < len(v) <= 4:
            # a browser's rotation rate is in degrees a second
            inputs.sens.on_osc(MOTION_ROOT[slot] + addr, v, MOTION[slot], gyro_unit=math.radians(1) if k == "gyro" else 1.0)


# ---------- #237: a phone glows as a light marker while it lends its motion ----------
glow_told: dict = {}        # device → what it was last told about its glow


def glow_of(sock) -> dict | None:
    """What a phone learns about its glow, and nothing else: its colour, the hand Dream follows that colour for, and
    whether the Mac's camera looks for markers at all right now."""
    sender = MOTION.get(motion_of(sock))
    if sender not in movement.glows.by:
        return None
    return {"colour": movement.glows.by[sender], "hand": movement.glows.hand(hub.state, sender),
            "tracked": movement.markers_followed(hub.state)}


def glow_tell() -> None:
    """Each phone that lends its motion hears of its own glow when something about it changed – never of another's."""
    for sock in [feeds[k] for k in MOTION if feeds[k] is not None]:
        now = glow_of(sock)
        if glow_told.get(sock) != now:
            outbox.post(sock, json.dumps({"glow": now}))
        glow_told[sock] = now
    for sock in [c for c in glow_told if motion_of(c) is None]:
        glow_told.pop(sock)


def glow_end(slot: str) -> None:
    if slot in MOTION and movement.glows.drop(MOTION[slot]):
        glow_tell()


for _key in ("marker_l", "marker_r", "move_mode", "move_off", "move_cam", "flow_kind", "dance_kind", "flow_markers"):
    hub.on_change(_key, glow_tell)


async def glow_set(sock, colour):
    """{"glow": "cyan"} / {"glow": ""}: the phone glows in this colour, or stops. Only a phone that lends its motion
    is heard. Dream answers with the colour it glows in (another one when a second phone has that one already). A
    colour that is no hand's marker yet becomes the marker colour of the hand this phone was, else of a free hand:
    the colour is the user's choice on the phone – the kind of detection and the camera stay as they are."""
    slot = motion_of(sock)
    if not slot:
        return
    sender = MOTION[slot]
    if colour == "" or colour is False:
        if not movement.glows.drop(sender):
            return
    else:
        was = movement.glows.hand(hub.state, sender)
        if movement.glows.wish(hub.state, sender, colour) is None:
            return
        hand = movement.glows.hand(hub.state, sender) or was or movement.glows.free_hand(hub.state, sender)
        if hand and hub.state["marker_" + hand] != movement.glows.by[sender]:
            await hub.apply({"marker_" + hand: movement.glows.by[sender]}, by="remote")
    glow_tell()
    await feeds_changed()


async def renew_guest():
    """#148: a new guests' key: everyone in with the old one is out and needs the new QR code."""
    rights.renew_key("guest")
    for c, r in list(hub.key_roles.items()):
        if r == "guest":
            hub.key_roles.pop(c, None)
            with contextlib.suppress(Exception):
                await c.close(code=4403)
    await hub.broadcast({"guest_renewed": True})
