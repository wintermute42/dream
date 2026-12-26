"""#372: nothing of the old panel gets lost. The owner wants to delete it one day (static/index.html stays as the stage), so
every control, command, message, key and display of it has a place in the new panel (/panel) – or is named here with the
reason why not. A new control of the old panel fails here until it has its place."""
import json
import os
import re
import shutil
import subprocess

import pytest

import midi
import sensors
import settings

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def text(*names):
    out = []
    for n in names:
        with open(os.path.join(ROOT, "static", *n.split("/")), encoding="utf-8") as f:
            out.append(f.read())
    return "\n".join(out)


OLD = text("index.html")
BODY = OLD[OLD.index("<body"):OLD.index("<script src")]
PANEL = text("panel.html", "panel/panel.js", "panel/cards.js")
CARDS = text("linkbox.js", "qrbox.js", "huecard.js", "starcard.js", "wearcard.js", "knobbox.js", "dancepanel.js", "clipdeck.js", "common.js")
IDS = set(re.findall(r'\bid="([\w-]+)"', PANEL)) | set(re.findall(r'<\$\{Mic\} id="([\w-]+)"', PANEL)) | set(re.findall(r'of="([\w-]+)"', PANEL))
IDS |= set(re.findall(r"\bid: '([\w-]+)'", PANEL)) | {"clipdeck", "startdlg-alt", "startdlg-only", "startdlg-cancel"}
CMDS = set(re.findall(r"'cmd:(\w+)'", text("panel/levels.js")))

# an old control → what does it in the new panel: another id, a setting (“=key”), a command (“:name”)
MOVED = {
    "run": "=running", "autobtn": "=auto", "recbtn": ":rec", "openout": ":output", "nextscene": ":next", "tapbtn": ":tap",
    "flowautobtn": "=flow_auto", "clutchbtn": "=clutch", "fastbtn": "=fast", "trancego": "trance", "trancefreqm": "trancefreq",
    "imgfile": "ownfile", "imgpick": "ownfile", "srcclear": ":imgclear", "reffile": "refpick", "audiofile": "pickaudio", "plai": "pltopic",
    "modes": "=mode", "backends": "=backend",
    # displays
    "status": ".sp", "makestate": ".sp", "chips": "status", "feedother": "feedend", "feedothertext": "feedend", "heard": ".sp", "tapstate": ":tap", "recstat": "recdone",
    "recdonetext": "recdone", "plbox": "pled", "plaibox": "pled", "moveenergy-word": "moveinfo", "moveinfo-flowtrack": "moveinfo", "moveinfo-dance": "moveinfo",
    "flowprofilenote": "moveinfo", "clutchwear": "moveinfo", "flowstate": "moveinfo", "flowwarn": "moveinfo", "labbtns": "labrec", "wledfound": "wledfind", "cloudbox": "cloudstart",
    "driftbox": "=drift", "fxtiles": "fxsingle", "beatline": "beatdots", "claudelamp": "claudestat", "wordslamp": "wordsway", "wishlamp": "wishsay",
    "wishchanges": "wishsay", "knobrow": "knobstate", "wearrow": "wearlist", "ledrow": "wledstat", "huerow": "huestat", "starrow": "starstat",
    "recrow": "recdone", "outcount": "outcount", "movecard": "moveinfo", "wishcard": "wishsay", "claudecard": "claudestat", "srchint": "hint:srchint",
    "autohint": "hint:autohint", "guideline": "hint:guideline", "lookhint": "hint:lookhint", "fxstate": "fxnow", "depthline": "hint:depthline", "bodyline": "hint:bodyline",
    "flowwhy": "hint:flowwhy", "clutchnote": "hint:clutchnote", "calibstate": "hint:calibstate", "posestate": "hint:posestate",
}
# the same for what the autopilot's branches add to the old panel (#364: its chapter, its wish field, its window)
MOVED_AUTOPILOT = {"ap_wish": "wishtext", "ap_wishvoice": "wishvoice", "ap_window": "part-apdo", "apnow": "autostate", "apparts": "autostate",
                   "apnow_title": "autostate", "apnow_now": "autostate", "apnow_next": "autostate"}
# … and what the new panel leaves out on purpose
LEFT_OUT = {
    "full": "the old panel's picture filled the window; now the output is a window of its own (F there = fullscreen)",
    "consolebtn": "leads to the prototype /console", "uilock": "the new panel's layout is fixed: nothing to lock", "splitter": "fixed layout",
    "keys": "the keys stand in the hints of their buttons", "movesrc-l": "a label", "moveenergy-l": "a label", "secs": "the frame of the old panel's cards", "dockcards": "frame", "dock": "frame", "panel": "frame",
}
# the stage itself: what draws and plays stays in index.html
STAGE = {"stage", "a", "b", "smoothcv", "warpcv", "paintcv", "lightcv", "fxcv", "poitint", "poipaint", "glcv", "calibcover", "qr", "qrimg", "cam", "vid", "player"}


def there(name):
    if name.startswith("="):
        return name[1:] in settings.SETTINGS
    if name.startswith(":"):
        return name[1:] in CMDS
    if name.startswith("hint:"):
        k = name[5:]
        return f"'{k}'" in PANEL or f'"{k}"' in PANEL
    return name in (".sp", "part-apdo") or name in IDS


def test_every_control_of_the_old_panel_has_its_place():
    controls = re.findall(r'<(?:button|input|select|textarea)\b[^>]*?\bid="([\w-]+)"', BODY)
    assert len(controls) > 150
    lost = [i for i in controls if not (i in settings.SETTINGS or i in LEFT_OUT or i in IDS or i in CMDS or there({**MOVED_AUTOPILOT, **MOVED}.get(i, "?")))]
    assert lost == [], "a control of the old panel without a place in /panel"


def test_every_display_of_the_old_panel_has_its_place():
    shown = [i for i in re.findall(r'<(?:div|span|p|canvas|img|progress|small)\b[^>]*?\bid="([\w-]+)"', BODY)
             if not i.startswith("v-")]                 # a slider's value stands at its slider
    lost = [i for i in shown if not (i in STAGE or i in LEFT_OUT or i in IDS or i in settings.SETTINGS or there({**MOVED_AUTOPILOT, **MOVED}.get(i, "?")))]
    assert lost == [], "a display of the old panel without a place in /panel"


def test_the_lists_above_name_nothing_that_is_gone():
    ids = set(re.findall(r'\bid="([\w-]+)"', BODY))
    assert sorted((set(MOVED) | set(LEFT_OUT)) - ids) == []


# what the old panel's page tells Dream: only the stage's own reports are missing in the new panel
STAGE_SENDS = {"cams", "dance_lab", "dance_profiles", "dance_slots", "director", "live", "rec_error", "rule"}   # (the dance: from its own page)
STAGE_CMDS = {"autostate", "clipdeck", "makestate", "now", "relievestate", "stagesays", "tapstate"}


def sent(src):
    keys = set(re.findall(r"\b(?:sendCtl|send|tell)\(\{ ?'?([a-z_]+)", src))
    cmds = set(re.findall(r"\bcmd: ?'([a-z_]+)'", src))
    return keys, cmds


def test_every_message_and_command_of_the_old_panel_can_be_sent():
    old_keys, old_cmds = sent(OLD)
    new_keys, new_cmds = sent(PANEL + CARDS)
    assert len(old_cmds) > 8
    assert sorted(old_keys - new_keys - STAGE_SENDS) == []
    assert sorted(old_cmds - new_cmds - STAGE_CMDS) == []


def test_every_address_the_old_panel_asks_is_asked_by_the_new_one():
    stage = {"/dance/faders", "/dance/moves", "/energy_words", "/stats"}      # the stage's own; the numbers come over its line
    urls = {re.split(r"[?]", u)[0].rstrip("/") for u in re.findall(r"fetch\('(/[^']+)'", OLD)}
    missing = [u for u in urls if u not in stage and u not in PANEL and u not in CARDS]
    assert missing == []


def options(name):
    m = re.search(r'<select id="%s"[^>]*>(.*?)</select>' % name, BODY, re.S)
    return re.findall(r'<option value="([^"]*)"[^>]*>([^<]*)</option>', m.group(1))


def test_the_targets_of_midi_and_sensors_are_the_old_ones_and_the_servers():
    ask = "globalThis.I18N = { t: t => t }; const L = await import('./static/panel/targets.js'); console.log(JSON.stringify(L));"
    if not shutil.which("node"):
        pytest.skip("needs node")
    out = subprocess.run(["node", "--input-type=module", "-e", ask], cwd=ROOT, capture_output=True, text=True, timeout=60)
    assert out.returncode == 0, out.stderr
    lists = json.loads(out.stdout)
    for name, old in (("MIDI", "miditarget"), ("SENSOR", "senstarget"), ("IMPULSE", "sensimpulse")):
        assert [tuple(x) for x in lists[name]] == options(old), name
    assert {x[0] for x in lists["MIDI"]} <= set(midi.TARGETS) | set(midi.ACTIONS)
    assert {x[0] for x in lists["SENSOR"]} <= set(midi.TARGETS)
    assert {x[0] for x in lists["IMPULSE"] if x[0]} <= set(sensors.IMPULSE_ACTIONS)


# ---------- the line to the stage (static/stagelink.js) ----------
def link():
    i = OLD.index("DreamStageLink.stage({")
    return OLD[i:OLD.index("})();", i)]


def test_the_stage_tells_every_word_the_panel_shows_and_does_what_it_asks():
    block = link()
    needs = set(re.findall(r"'(\w+)'", re.search(r"const NEEDS = \{(.*?)\};", PANEL, re.S).group(1)))
    needs |= set(re.findall(r"'(\w+)'", re.search(r"const FROM_STAGE = \[(.*?)\]", PANEL).group(1)))
    assert len(needs) > 12
    for n in needs:
        assert re.search(r"[\s{,]%s: " % n, block), f"the stage has no word “{n}”"
    for a in set(re.findall(r"link\.act\('(\w+)'", PANEL)):
        assert re.search(r"[\s{,]%s: " % a, block[block.index("acts: {"):]), f"the stage does not know “{a}”"


def test_every_key_of_the_old_panel_works_in_the_new_one():
    line = re.search(r'id="keys">([^<]*)<', BODY).group(1)
    old = {k.lower() for k in re.findall(r"(?:Keys: |· (?:hold )?)([A-Z])\b", line)} | {"e", "l", "k"}
    assert {"v", "s", "q", "d", "t"} <= old
    keys = re.search(r"const KEYS = \{(.*?)\n\};", PANEL, re.S).group(1)
    new = set(re.findall(r"[\s{,]([a-z]): \(\)", keys))
    assert sorted(old - new - {"h", "f"}) == []                       # H folded the old panel away, F: the output window's
    assert "' ': ()" in keys


def test_the_new_panel_holds_the_stage_itself():
    assert 'src="/?embed=1"' in PANEL                                  # no second window needed
    assert "params.get('embed') === '1'" in OLD
