"""Tuya devices in the home network, spoken to locally with tinytuya (#271: the star projectors of stars.py). Nothing of
Dream's state is read here, so the one-time setup runs on its own: `uv run python tuya.py`.

- The device file `tuya.json` in Dream's config folder, mode 0600: the devices of the owner's Smart Life account with
  their Local Keys (the setup fetches them once from the Tuya cloud), their address and protocol version in the home
  network (found by find()), and optionally a DP mapping of the owner's own. A Local Key is never written anywhere else,
  never logged and never sent to a page; it never travels at all – the device and Dream encrypt with it.
- find(): Tuya devices announce themselves about every five seconds by UDP broadcast (ports 6666 and 6667, the payload
  encrypted with Tuya's well-known key); Dream listens a few seconds and sends nothing.
- query()/send(): one request to one device over TCP (port 6668) with short timeouts – blocking, the caller runs it
  beside its event loop. Every failure is Unreachable; its text is a code, never an answer of the device.
- The DP mapping: which data point switches the projector, shows the nebula's colour, the laser … differs per model.
  PROFILES holds the known families (see the README "Star projectors"); a device's own status picks one, the owner's
  "dps" in the device file wins over it.

tinytuya's own log is silenced: at DEBUG it would print a Local Key."""
import contextlib
import getpass
import ipaddress
import json
import logging
import os
import re
import select
import socket
import sys
import time

import tinytuya

import i18n
import paths
import settings

logging.getLogger("tinytuya").setLevel(logging.CRITICAL + 10)   # never a line of tinytuya, whatever the root logger says

PORT = 6668                      # the devices' local TCP port
FIND_PORTS = (6666, 6667)        # their broadcasts: plain (3.1) and encrypted (3.3 and later)
FIND_SECS = 7.0                  # a device announces itself about every five seconds
LISTEN = ""                      # the address find() listens on (all interfaces; the tests use 127.0.0.1)
TIMEOUT = 1.5                    # seconds for one request (connect, and every answer)
VERSIONS = ("3.1", "3.2", "3.3", "3.4", "3.5")
DEVICE_ID = settings.STAR_ID      # a device id, as the setting stars_sel keeps them
DP = re.compile(r"\d{1,3}")
REGIONS = ("eu", "eu-w", "us", "us-e", "in", "sg", "cn")   # the Tuya cloud's data centres (tinytuya takes any other as "cn")

# The DP families of aurora/star projectors (Smart Life). Roles: power (the whole device), colour_on (the nebula),
# colour (the nebula's colour, "hhhhssssvvvv": hue 0–360, saturation and value 0–1000), mode (the mode the colour shows
# in, with that value), laser (the stars), laser_bri (their brightness 10–1000). A role a device does not report is
# left out, so one family fits its relatives.
PROFILES = {
    # SK17/SK20-like galaxy projectors (tuya-local: galaxy_projector_light, vjulesv_sk17_galaxyprojector)
    "galaxy": {"power": "20", "colour_on": "52", "colour": "24", "laser": "53", "laser_bri": "54"},
    # Moes-like star projectors: the nebula is "background" 103, the laser 102 with its brightness on 22
    "moes": {"power": "20", "colour_on": "103", "mode": ["21", "colour"], "colour": "24", "laser": "102", "laser_bri": "22"},
    # the fallback: a Tuya colour light (switch_led 20, work_mode 21, colour_data 24) – colour and brightness, no laser
    "light": {"power": "20", "mode": ["21", "colour"], "colour": "24"},
}
ROLES = ("power", "colour_on", "mode", "colour", "laser", "laser_bri")


class Unreachable(Exception):
    """The device does not answer, not in time, or not with what was asked (wrong key or version)."""


# ---------- the device file: only in Dream's config folder, mode 0600 ----------
def device_file() -> str:
    return os.path.join(paths.config_dir(), "tuya.json")


def _mapping(m) -> dict:
    """The owner's own DP mapping of a device, cleaned: roles to DP numbers ("mode": [dp, value])."""
    out = {}
    if not isinstance(m, dict):
        return out
    for role in ROLES:
        v = m.get(role)
        if role == "mode" and isinstance(v, list) and len(v) == 2 and DP.fullmatch(str(v[0])) and isinstance(v[1], str):
            out[role] = [str(v[0]), v[1][:20]]
        elif role != "mode" and v is not None and DP.fullmatch(str(v)):
            out[role] = str(v)
    return out


def _clean(d) -> dict | None:
    """A device of the file as Dream uses it, or None if it is not one (no id, no 16-character key)."""
    if not isinstance(d, dict) or not DEVICE_ID.fullmatch(str(d.get("id", ""))):
        return None
    key = d.get("key")
    if not isinstance(key, str) or len(key) != 16:
        return None
    try:
        ip = str(ipaddress.IPv4Address(str(d.get("ip") or "")))
    except ValueError:
        ip = ""
    out ={"id": d["id"], "name": str(d.get("name") or d["id"])[:40], "key": key,
           "product": str(d.get("product") or "")[:40], "ip": ip,
           "version": str(d.get("version")) if str(d.get("version")) in VERSIONS else "3.3"}
    if d.get("profile") in PROFILES:
        out["profile"] = d["profile"]
    if _mapping(d.get("dps")):
        out["dps"] = _mapping(d.get("dps"))
    return out


def load() -> list:
    """The devices of the file ([] without one). A file someone made readable for others is made private again."""
    path = device_file()
    try:
        if os.stat(path).st_mode & 0o077:
            os.chmod(path, 0o600)
        with open(path) as f:
            data = json.load(f)
    except (OSError, ValueError):
        return []
    items = data.get("devices") if isinstance(data, dict) else None
    out = [d for d in (_clean(x) for x in items) if d] if isinstance(items, list) else []
    return list({d["id"]: d for d in out}.values())


def stamp() -> float:
    """When the file changed last (0: there is none) – Dream reads it again when it changes."""
    try:
        return os.stat(device_file()).st_mtime
    except OSError:
        return 0.0


def save(devices: list) -> None:
    """Writes the file anew, readable only by the owner – never half (a temporary file, then renamed)."""
    folder = paths.config_dir()
    os.makedirs(folder, exist_ok=True)
    tmp = device_file() + ".tmp"
    with contextlib.suppress(FileNotFoundError):
        os.remove(tmp)
    with open(os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as f:
        json.dump({"devices": [d for d in (_clean(x) for x in devices) if d]}, f, indent=1, ensure_ascii=False)
    os.replace(tmp, device_file())


def placed(devices: list, found: dict) -> list:
    """The devices with the addresses and versions find() heard (the others stay as they are)."""
    return [{**d, **found[d["id"]]} if d["id"] in found else d for d in devices]


# ---------- finding the devices: their broadcasts ----------
def heard(packet: bytes) -> tuple | None:
    """(id, {"ip", "version"}) of a device's broadcast, or None for anything else."""
    try:
        got = json.loads(tinytuya.decrypt_udp(packet))
        ip = str(ipaddress.IPv4Address(got["ip"]))
        dev, version = str(got["gwId"]), str(got.get("version") or "3.3")
    except Exception:                                   # not a Tuya broadcast: whatever it was, it is not taken
        return None
    if not DEVICE_ID.fullmatch(dev):
        return None
    return dev, {"ip": ip, "version": version if version in VERSIONS else "3.3"}


def find() -> dict:
    """Listens FIND_SECS seconds for the devices' broadcasts (blocking): {id: {"ip", "version"}}."""
    socks = []
    try:
        for port in FIND_PORTS:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            with contextlib.suppress(AttributeError, OSError):
                s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEPORT, 1)
            socks.append(s)
            try:
                s.bind((LISTEN, port))
            except OSError:                             # the port is taken (another program listens): the other one
                socks.remove(s)
                s.close()
        found, end = {}, time.monotonic() + FIND_SECS
        while socks and (left := end - time.monotonic()) > 0:
            ready, _, _ = select.select(socks, [], [], left)
            for s in ready:
                with contextlib.suppress(OSError):
                    got = heard(s.recv(4096))
                    if got:
                        found[got[0]] = got[1]
        return found
    finally:
        for s in socks:
            s.close()


# ---------- one request to one device ----------
def _device(d: dict):
    """tinytuya's device: a connection per request, no waiting between tries (a timeout is tried once more at once)."""
    dev = tinytuya.Device(d["id"], address=d["ip"], local_key=d["key"], version=float(d["version"]), port=PORT,
                          connection_timeout=TIMEOUT, connection_retry_limit=1, connection_retry_delay=0)
    dev.set_socketPersistent(False)
    dev.set_socketTimeout(TIMEOUT)
    dev.set_retry(False)
    return dev


def _checked(got) -> dict:
    if isinstance(got, dict) and ("Err" in got or "Error" in got):
        raise Unreachable(str(got.get("Err", "")))      # the code only: an error can carry what the device sent
    return got if isinstance(got, dict) else {}


def query(d: dict) -> dict:
    """What the device shows now: {dp: value} (blocking)."""
    if not d.get("ip"):
        raise Unreachable("noip")
    dps = _checked(_device(d).status()).get("dps")
    if not isinstance(dps, dict) or not dps:
        raise Unreachable("empty")
    return {str(k): v for k, v in dps.items()}


def send(d: dict, dps: dict) -> None:
    """Sets the device's DPs (blocking)."""
    if not d.get("ip"):
        raise Unreachable("noip")
    _checked(_device(d).set_multiple_values(dps))


# ---------- the DP mapping ----------
def mapping_of(d: dict, dps: dict) -> dict:
    """The roles of a device whose status is dps: the owner's mapping, else the family its DPs show, reduced to the DPs
    the device reports – {} when none fits (nothing is sent to it)."""
    own = d.get("dps") or {}
    name = d.get("profile") or ("galaxy" if "53" in dps or "52" in dps else "moes" if "102" in dps or "103" in dps
                                else "light" if "24" in dps else "")
    m = {**PROFILES.get(name, {}), **own}
    m = {r: v for r, v in m.items() if (v[0] if r == "mode" else v) in dps or r in own}
    return m if "colour" in m else {}


def hsv_hex(h: float, s: float, v: float) -> str:
    """Tuya's colour: hue 0–360, saturation and value 0–1000, four hex digits each."""
    return "%04x%04x%04x" % (round(h) % 360, max(0, min(1000, round(s))), max(0, min(1000, round(v))))


def dps_of(m: dict, want: dict) -> dict:
    """The DPs for what the projector should show: want {"on": False} or {"on": True, "hsv": (h, s, v),
    "laser": bool, "laser_v": 10–1000}."""
    out = {}
    if "power" in m:
        out[m["power"]] = bool(want["on"])
    if not want["on"]:
        if "power" not in m:                            # no switch: as dark as Tuya goes, the laser off
            out[m["colour"]] = hsv_hex(0, 0, 10)
            if "laser" in m:
                out[m["laser"]] = False
        return out
    if "colour_on" in m:
        out[m["colour_on"]] = True
    if "mode" in m:
        out[m["mode"][0]] = m["mode"][1]
    out[m["colour"]] = hsv_hex(*want["hsv"])
    if "laser" in m:
        out[m["laser"]] = bool(want["laser"])
    if "laser_bri" in m and want["laser"]:
        out[m["laser_bri"]] = int(max(10, min(1000, want["laser_v"])))
    return out


# ---------- the one-time setup: the Local Keys from the Tuya cloud ----------
def setup() -> int:
    """Asks for the cloud project's Access ID and Secret (the Secret is never shown, kept nowhere), fetches the account's
    devices with their Local Keys, listens for their addresses and writes the device file."""
    print(i18n.t("Star projectors: fetching the Local Keys once (README: Star projectors)."))
    print(i18n.t("You need the Access ID and Access Secret of your Tuya cloud project (iot.tuya.com)."))
    try:
        api_id = input(i18n.t("Access ID: ")).strip()
        secret = getpass.getpass(i18n.t("Access Secret (not shown): ")).strip()
        while (region := input(i18n.t("Data centre [eu]: ")).strip().lower() or "eu") not in REGIONS:
            print(i18n.t("One of: {list}", list=", ".join(REGIONS)))
    except (EOFError, KeyboardInterrupt):
        return 1
    got = None
    try:
        cloud = tinytuya.Cloud(apiRegion=region, apiKey=api_id, apiSecret=secret, configFile=os.devnull)
        got = cloud.getdevices()
        cloud.apiSecret = None
    except Exception:                                   # its text could carry the Secret's signature: not shown
        pass
    if not isinstance(got, list):
        print(i18n.t("The Tuya cloud refused: check Access ID, Access Secret, data centre and the linked app account (README)."))
        return 1
    before = {d["id"]: d for d in load()}
    devices = []
    for x in got:
        d = _clean({"id": x.get("id"), "name": x.get("name"), "key": x.get("key"), "product": x.get("product_name")})
        if d:
            old = before.get(d["id"], {})
            devices.append({**d, **{k: old[k] for k in ("ip", "version", "profile", "dps") if k in old}})
    if not devices:                                     # nothing to keep: the file (and its keys) stays as it is
        print(i18n.t("The cloud project knows no device with a Local Key – is the Smart Life account linked (README, step 6)?"))
        return 1
    print(i18n.t("{n} devices with a Local Key. Listening for them in the Wi-Fi ({s} s) …", n=len(devices), s=round(FIND_SECS)))
    devices = placed(devices, find())
    save(devices)
    for d in devices:
        print(f"  {'✔' if d['ip'] else '…'} {d['name']}" + (f" · {d['ip']}" if d["ip"] else " · " + i18n.t("not heard – is it on and in this Wi-Fi?")))
    print(i18n.t("Kept in {path} (only you can read it). Now in Dream: panel → Output → “Star projectors dream along”.",
                 path=paths.shown(device_file())))
    return 0


if __name__ == "__main__":
    sys.exit(setup())
