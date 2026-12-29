"""#296, #307: the Claude field – one line in words, typed or spoken, for everything Claude does live in Dream.

- A wish ("slower and bluer, more ink"): Claude (the words tier, Haiku) sets the settings that do it – the settings it
  may touch are one tool whose fields are those settings, each with its range or its choices and what it does; Dream
  checks every value against the settings table (`settings.coerce`) before it is taken. A wish that names a new subject
  or look also paints a fresh picture of the new prompt (the stage makes it as with "✨ Picture"; it becomes the input
  "Picture"), so the new motif is really seen. One sentence comes back, a chip per change, and "Undo" brings the values
  – and the input – from before.
- A problem ("it stutters", "no picture"): Claude reads Dream's own numbers (diagnose.py) and answers with a lamp, what
  is wrong and what to do.
- A question ("how do I get the output onto the projector?", #308): a second request reads the README in the stage's
  language (cached: prompt caching) and answers in one or two sentences with the section's name; when Dream can do it
  itself – settings a wish may change, or a page of this Mac – the answer offers one "Do it" (`do_offer`), with "Undo"
  as for a wish. Nothing that costs money or changes the owner's files is ever offered: those settings are not among
  the ones a wish may change, and the pages offered only show.
Only this Mac and Dream Control may use it (the `/ctl` filter, ctl.py); a guest never. Never a camera's picture: Claude
gets the words, the current settings and the numbers.

Without Claude (off, not signed in, offline, budget spent, #207: "Words only on this Mac"): words of a problem get the plain rules (diagnose.rules);
a question gets the README's sections whose words match best (`hint`); any other words become the prompt, rewritten into English by the small local model (voice.to_english_prompt)."""
import asyncio
import functools
import json
import os
import re
import time

import claude
import diagnose
import hub
import i18n
import outbox
import playlists
import rights
import settings
import voice

MAX_TEXT = 500

# what a wish may change, and what it means – every setting that is safe to change by words (the owner, 2026-12-03:
# "Claude should steer all uncritical functions"): the picture's numbers and look, the input, pause, music, movement
# mode, autopilot, room light on/off. Never what costs money or strains the Mac (the cloud, the model, the size),
# devices and addresses, files (playlists, references, calibration), names, the movement detection kind (only the
# user's own hand, CLAUDE.md) or Claude's own budget.
WHAT = {
    "mode": "The input the AI paints from: dream (only the dream itself), cam (the Mac's camera), img (the picture "
            "chosen or made last), vid (the video), flow (light trails from the movement).",
    "prompt": "What the AI paints: one short, vivid English image prompt (visual details only). Change it only when the "
              "wish names a new subject, scene or look; keep the rest of the current prompt when only a detail changes.",
    "strength": "Transformation: how far the AI paints away from what it is given (the last picture with the source "
                "mixed in). Low: calm, and the source stays recognisable; high: wild, the source dissolves; 0: the AI is "
                "off and the source shows unchanged.",
    "mix": "How much of the source (camera, picture, clip) is mixed into each picture the AI is given. Higher: more of "
           "the source and less of the old dream; it only shows if transformation is low enough.",
    "zoom": "Flight per picture: positive flies in, negative out, 0 stands still.",
    "rot": "Turning per picture in degrees: positive clockwise, negative the other way, 0 still.",
    "hue": "How fast the colours wander (0: they stay).",
    "drift": "Keeps the dream moving by itself without new input (0: off).",
    "drift_prompt": "The prompt drifts by itself through related motifs.",
    "smooth": "Softens the change between the shown pictures (higher: softer and slower).",
    "morph": "The motion between two AI pictures (0: a cut).",
    "flow": "Shapes travel from one AI picture to the next (0: off).",
    "sens": "How strongly the music drives the picture.",
    "music_pattern": "What the music does to the picture: auto, or one fixed pattern.",
    "motion_sens": "How strongly movement steers the picture.",
    "fx": "The live effects, joined by '+' (e.g. 'tunnel+waves'); empty: none. Known: " + ", ".join(playlists.FX) + ".",
    "fx_amt": "The strength of the effects.",
    "fx_beat": "The effects pulse on the beat.",
    "style": "A painting style for the AI picture (only with the SDXL-Turbo model); empty: none.",
    "style_amt": "The strength of that style.",
    "world": "The style world of the painted eyes and the dream windows (classic, deepsea: bioluminescence, ink: ink and "
             "watercolour, etching: engraving, aurora).",
    "world_to": "The world the crossfade goes to.",
    "world_mix": "How far the crossfade is from 'world' (0) to 'world_to' (1).",
    "master": "Master brightness of the output (0: black).",
    "quality": "Steps per picture: 1 fluid and fast, 4 finest and slowest.",
    "aspect": "Picture format: square or wide (16:9).",
    "music": "Music input: off, mic (the microphone hears the room), file (a music file chosen in the panel).",
    "music_patterns": "With the automatic music pattern: change the pattern every 16–32 bars.",
    "music_drop": "On a drop or break in the music: the next scene of the playlist.",
    "beat_snap": "Changes (scene, drop, new effects) snap to: off (at once), beat, bar or phrase.",
    "interval": "Seconds between the scenes of a playlist.",
    "shuffle": "The playlist's scenes in random order.",
    "move_mode": "What movement does: off, mood (energy of the room calms or wakes the dream), flowtrack (a performer "
                 "with fire, poi or lights), dance (Dream Dance: the dancer's gestures).",
    "clutch": "Dream Dance's clutch: engaged (true) the dance steers, released (false) it does nothing.",
    "touch_amt": "How directly the hands act on the picture.",
    "touch_mirror": "Mirror the movement left and right.",
    "pose": "The body's pose shapes the figure in the picture.",
    "pose_scale": "How big the posed figure is.",
    "edges": "Keep outlines: the body stays recognisable in the picture.",
    "edges_scale": "How strong those outlines are.",
    "depth_shape": "The depth of the input shapes the figure: posture and place stay, the rest is dreamed (needs a high "
                   "transformation, best 1.0).",
    "depth_shape_scale": "How strongly that depth leads.",
    "keep_people": "People in the input (camera, picture, clip) stay as they are, only their surroundings dream (0 off … 1 fully).",
    "style_ref_amt": "Strength of the style reference picture (only when one is chosen).",
    "auto": "The autopilot steers Dream by itself, led by the music.",
    "auto_level": "The autopilot's liveliness (0 calm, 1 wild).",
    "auto_media": "The autopilot also makes pictures and clips and works them in.",
    "auto_cam": "The autopilot may include the camera.",
    "auto_flow": "The autopilot may include light trails.",
    "ap_words": "The autopilot adds words for the music to the prompt.",
    "world_auto": "Seconds per style world when Dream wanders through the worlds by itself (0: it stays).",
    "syphon": "Send the picture to Resolume over Syphon.",
    "wled": "The LED chain (WLED) dreams along in the picture's colour.",
    "wled_amt": "Brightness of the LED chain.",
    "wled_beat": "The LED chain pulses on the beat.",
    "hue_lamps": "The Hue lamps dream along in the picture's colour.",
    "hue_lamps_amt": "Brightness of the Hue lamps.",
}
assert all(k in settings.SETTINGS for k in WHAT)

SYSTEM = """You are the hands of a VJ on Dream, a live AI dream machine (an endless image-to-image loop on a projector).
The VJ says in a few words what they want, or what is wrong. Use exactly one tool.

A wish: change the settings that do it with set_settings – only the settings the wish needs, by a fitting amount within
their ranges (a little: about a fifth of the range; much: half), starting from their current values. If the wish names
a new subject, scene or look, write the new prompt and set picture to true: Dream then paints a fresh picture of it, so
the new motif is really seen (the loop alone keeps the old picture for a long time). A wish for a new picture of the
same motif: picture true and no changes. Otherwise picture stays false. Then say in one short sentence,
in the language of the wish, what you changed – never claim a change you did not make. To see more of the camera (or picture, video): the
input must be that source, mix up and transformation down – both, mix alone hardly shows; less of it: the other way
round. If the wish is unclear or nothing fits, change nothing and say so. If you will not do a wish, change nothing at all and say so in one sentence:
never darken the dream, change its input or anything else instead – the show belongs to the VJ. You never pause the
dream or black it out (master brightness stays at 0.1 or more): that is the VJ's own button.

""" + diagnose.GUIDE + """ Use the tool diagnose for that, in the language of the VJ's words.

A question how something in Dream works, where to find it or how to set it up (not a wish to change the picture now,
not a problem): use the tool question; the answer comes from Dream's manual."""


def _field(k: str) -> dict:
    s = settings.SETTINGS[k]
    if k == "style":
        f = {"type": "string", "enum": ["", *playlists.PICTURE_STYLES]}
    elif s.kind == "bool":
        f = {"type": "boolean"}
    elif s.number:
        f = {"type": "integer" if s.kind == "int" else "number", "minimum": s.lo, "maximum": s.hi}
    elif s.choices:
        f = {"type": "string", "enum": list(s.choices)}
    else:
        f = {"type": "string", "maxLength": 300}
    return {**f, "description": WHAT[k]}


TOOL = {
    "name": "set_settings",
    "description": "Changes Dream's settings. Give only the settings to change, and the sentence for the VJ.",
    "input_schema": {
        "type": "object",
        "properties": {"changes": {"type": "object", "properties": {k: _field(k) for k in WHAT},
                                   "additionalProperties": False},
                       "picture": {"type": "boolean", "description": "True when the wish names a new subject or look, or asks "
                                                                     "for a new picture: Dream paints a fresh picture of "
                                                                     "the (new) prompt. Not a setting."},
                       "said": {"type": "string", "description": "One short sentence, in the language of the wish: "
                                                                 "what was changed (or why nothing)."}},
        "required": ["changes", "said"],
    },
}

DIAGNOSE = {
    "name": "diagnose",
    "description": "Answers a problem the VJ tells of (it stutters, is slow, shows no picture) from Dream's numbers.",
    "input_schema": diagnose.SCHEMA,
}
# the owner, 2026-12-03: Claude never presses pause or blackout – "running" is not among the settings words change,
# and the master brightness never goes below this (a declined wish had paused the dream)
MASTER_MIN = 0.1


def guarded(changes: dict, heard: str = "") -> dict:
    """The changes without a blackout: the master brightness never below MASTER_MIN by words."""
    return {k: v for k, v in changes.items() if not (k == "master" and isinstance(v, (int, float)) and v < MASTER_MIN)}


# words of a problem, for the way without Claude
TROUBLE = re.compile(r"ruckel|stotter|hakt|hängt|langsam|kein bild|schwarz|stutter|jerk|lag|slow|no picture|frozen|freez",   # German and English words
                     re.I)

# ---------- #308: a question, answered from the README ----------
QUESTION = {
    "name": "question",
    "description": "The VJ asks how something in Dream works, where it is or how to set it up. Dream's manual answers.",
    "input_schema": {"type": "object", "properties": {"about": {"type": "string", "maxLength": 200,
                                                                "description": "The question in a few words."}},
                     "required": ["about"]},
}
# pages of this Mac an answer may offer to open – they only show; the panel opens them as its own buttons do
PAGES = {"output": "the output window for a projector or a second screen",
         "dance": "the page of Dream Dance (the dancer's sentences, the dance lab)",
         "flowtrack": "the page of Flowtrack (the automatic, the calibration)"}
HERE = os.path.dirname(os.path.abspath(__file__))
ANSWER_SYSTEM = """You answer the VJ's question about Dream, a live AI dream machine, from its manual below – nothing
else. Answer with the tool answer: one or two short sentences in the language of the question, plain and concrete
(which card, which button), and the exact title of the manual's section that tells more (as written in the manual,
without the #). If the manual does not say it, say so in one sentence and give no section.

When Dream can do it right now by itself, offer it: either the settings to change (only those, within their ranges),
or one page to open. Offer nothing that costs money (the cloud GPU, Claude's budget) or changes the owner's files
(saving, deleting, recording, installing) – name those only in the sentence. Offer nothing when the question only asks
how something works.

The manual:

"""
ANSWER = {
    "name": "answer",
    "description": "The answer to the VJ's question, the manual's section, and perhaps one offer Dream can do itself.",
    "input_schema": {
        "type": "object",
        "properties": {
            "said": {"type": "string", "description": "One or two short sentences, in the language of the question."},
            "section": {"type": "string", "description": "The exact title of the manual's section; empty if none."},
            "changes": TOOL["input_schema"]["properties"]["changes"],
            "open": {"type": "string", "enum": ["", *PAGES], "description": "A page of this Mac to open: "
                     + "; ".join(f"{k}: {v}" for k, v in PAGES.items()) + ". Empty: none."},
        },
        "required": ["said", "section"],
    },
}
QUESTION_WORDS = re.compile(r"\?\s*$|^\s*(wie|wo|was|wann|warum|wieso|weshalb|welche[rsnm]?|kann|darf|gibt|muss|soll|"
                            r"how|where|what|when|why|which|can|could|is there|are there|does|do i|should)\b", re.I)


def lang() -> str:
    return i18n.current.get() or i18n.fallback["lang"]


@functools.lru_cache(maxsize=4)
def manual(language: str) -> str:
    """The README in the language (README.de.md for German, else README.md); "" when it cannot be read."""
    name = "README.de.md" if language == "de" else "README.md"
    try:
        with open(os.path.join(HERE, name), encoding="utf-8") as f:
            return f.read()
    except OSError:
        return ""


def sections(text: str) -> list:
    """The manual's sections: [title, text] for every heading of level 2 to 4 (code blocks are not headings)."""
    out, code = [], False
    for line in text.splitlines():
        if line.startswith("```"):
            code = not code
        m = None if code else re.match(r"#{2,4} (.+)", line)
        if m:
            out.append([m.group(1).strip(), ""])
        elif out:
            out[-1][1] += line + "\n"
    return out


def _words(text: str) -> set:
    return {w for w in re.findall(r"\w{4,}", text.lower()) if w not in STOP}


STOP = {"what", "where", "when", "which", "there", "does", "with", "that", "this", "have", "from", "your", "into",
        "wie", "kann", "nicht", "eine", "einen", "einem", "einer", "dass", "wenn", "auch", "noch", "dream", "mein",   # German words too
        "meine", "beim", "gibt", "macht", "geht"}


def hint(question: str, language: str, n: int = 2) -> list:
    """Without Claude: the titles of the sections whose words match the question best (a title counts three times)."""
    want = _words(question)
    if not want:
        return []
    scored = []
    for title, body in sections(manual(language)):
        t, b = _words(title), _words(body)
        score = 3 * len(want & t) + len(want & b)
        if score:
            scored.append((-score, len(scored), title))
    return [t for _, _, t in sorted(scored)[:n]]


def _section(title, language: str) -> str:
    """Claude's section, only when the manual has it (compared without case and #)."""
    want = str(title or "").strip().lstrip("#").strip().lower()
    return next((t for t, _ in sections(manual(language)) if t.lower() == want), "") if want else ""


async def ask_manual(heard: str) -> bool:
    """The second request: the question against the manual. False when Claude did not answer (the caller goes on
    without)."""
    language = lang()
    text = manual(language)
    if not text:
        return False
    out = await claude.ask_async("question", "words", ANSWER_SYSTEM + text, "The VJ's question: " + heard
                                 + "\nThe current settings: " + json.dumps({k: hub.state.get(k) for k in WHAT},
                                                                            ensure_ascii=False),
                                 tools=[ANSWER], tool_choice={"type": "tool", "name": "answer"}, max_tokens=700,
                                 timeout=30.0)
    call = next((b for b in (out or {}).get("blocks", ()) if b["type"] == "tool_use" and b["name"] == "answer"), None)
    if call is None or not isinstance(call["input"].get("said"), str) or not call["input"]["said"].strip():
        return False
    inp = call["input"]
    changes = guarded(changes_of(inp), heard)
    page = inp.get("open") if inp.get("open") in PAGES else ""
    offer = {"changes": [[k, hub.state.get(k), v] for k, v in changes.items()], "open": page} if changes or page else {}
    last.update(st="answer", heard=heard, said=inp["said"][:400], section=_section(inp.get("section"), language),
                offer=offer, error="", before={}, changes=[], picture=False, level="", do="", t=time.time())
    tell()
    return True


def _hint(heard: str, error: str) -> None:
    found = hint(heard, lang())
    last.update(st="hint", heard=heard, said="", section=" · ".join(found), offer={}, error=error, before={},
                changes=[], picture=False, level="", do="", t=time.time())
    tell()


async def do_offer() -> None:
    """ "Do it" under an answer: the settings it offered (as a wish, with "Undo"); a page is opened by the panel."""
    offer = last.get("offer") or {}
    changes = changes_of({"changes": {k: v for k, _, v in offer.get("changes") or ()}})
    if last["st"] != "answer" or not changes:
        return
    heard, said, section = last["heard"], last["said"], last["section"]
    await _take(changes, heard, said, "done")
    last.update(section=section)
    tell()


# the last wish: what it heard, what it changed ([key, before, after]), the sentence, and what "Undo" brings back
last: dict = {"st": "none", "heard": "", "said": "", "changes": [], "error": "", "before": {}, "t": 0.0,
              "picture": False, "level": "", "do": "", "section": "", "offer": {}, "refused": [], "held": []}


def msg() -> dict:
    return {"wish": {k: last[k] for k in ("st", "heard", "said", "changes", "error", "picture", "level", "do",
                                       "section", "offer", "refused", "held")}
            | {"undo": bool(last["before"])}}


def tell() -> None:
    """To this Mac and Dream Control only (a guest never wishes)."""
    text = json.dumps(msg(), ensure_ascii=False)
    for c in list(hub.clients):
        if rights.can(hub.roles.get(c), "control") and not rights.can(hub.roles.get(c), "eyes_only"):
            outbox.post(c, text)


def changes_of(tool_input) -> dict:
    """The changes of Claude's tool call that are allowed, inside their ranges, and really change something."""
    raw = tool_input.get("changes") if isinstance(tool_input, dict) else None
    out = {}
    for k, v in (raw.items() if isinstance(raw, dict) else ()):
        if k not in WHAT:
            continue
        try:
            v = settings.coerce(k, v)
        except (ValueError, TypeError, OverflowError):
            continue
        if v != hub.state.get(k):
            out[k] = v
    return out


def wants_picture(tool_input) -> bool:
    """A fresh picture: a new motif, or the same one painted anew ("paint a new picture"). Claude sometimes puts the
    flag among the changes (test on the Mac, 2026-12-03: "not possible by words: picture") – it counts there too."""
    if not isinstance(tool_input, dict):
        return False
    raw = tool_input.get("changes")
    return tool_input.get("picture") is True or (isinstance(raw, dict) and raw.get("picture") is True)


def refused_of(tool_input) -> list:
    """What Claude asked to change that Dream does not let words change (or not to that value) – shown, so the
    sentence never claims more than was done."""
    raw = tool_input.get("changes") if isinstance(tool_input, dict) else None
    out = []
    for k, v in (raw.items() if isinstance(raw, dict) else ()):
        if k == "picture":                                  # the painting, not a setting (wants_picture)
            continue
        try:
            ok = k in WHAT and settings.coerce(k, v) is not None
        except (ValueError, TypeError, OverflowError):
            ok = False
        if not ok:
            out.append(str(k)[:40])
    return out[:6]


async def _take(changes: dict, heard: str, said: str, st: str, error: str = "", picture: bool = False) -> None:
    before = {k: hub.state.get(k) for k in changes}
    picture = picture and bool(str(changes.get("prompt", hub.state.get("prompt", ""))).strip())
    if picture:
        before.setdefault("mode", hub.state.get("mode"))   # the picture becomes the input: "Undo" brings the old one back
    last.update(st=st, heard=heard, said=said[:400], error=error, before=before, t=time.time(), picture=picture,
                level="", do="", section="", offer={}, refused=[], held=[], changes=[[k, before[k], v] for k, v in changes.items()])
    if changes:
        await hub.apply(changes, by="wish")
    if picture:   # the stage paints it, as with "✨ Picture", and feeds it in
        await hub.broadcast({"cmd": "make", "arg": {"kind": "img", "prompt": changes.get("prompt") or hub.state["prompt"]}})
    tell()


def _answer(heard: str, d: dict, by: str, error: str = "") -> None:
    last.update(st="diagnose" if by == "claude" else "rules", heard=heard, said=str(d["what"])[:240],
                do=str(d["do"])[:240], level=d["level"], error=error, section="", offer={}, before={}, changes=[], picture=False, t=time.time())
    tell()


def _diagnosis(d) -> dict | None:
    if isinstance(d, dict) and d.get("level") in ("ok", "tight", "bad") and isinstance(d.get("what"), str) \
            and isinstance(d.get("do"), str):
        return d
    return None


async def wish(text: str) -> None:
    """One line of the VJ: Claude sets the settings (and perhaps paints a picture) or answers a problem – without
    Claude, the rules answer a problem and other words become the prompt."""
    heard = " ".join(str(text or "").split())[:MAX_TEXT]
    if not heard:
        return
    last.update(st="working", heard=heard, said="", changes=[], error="", before={}, picture=False, level="", do="",
                section="", offer={}, refused=[], held=[])
    tell()
    n = await asyncio.get_running_loop().run_in_executor(None, diagnose.numbers)
    current = {k: hub.state.get(k) for k in WHAT}
    ask = ("The VJ's words: " + heard + "\nThe current settings: " + json.dumps(current, ensure_ascii=False)
           + "\nDream's numbers now: " + json.dumps(n, ensure_ascii=False, default=str))
    # #207: "Words only on this Mac" – what the VJ said or typed never goes to Claude; the ways without it answer
    out = None if hub.state.get("words_local", False) else await claude.ask_async(
        "wish", "words", SYSTEM, ask, tools=[TOOL, DIAGNOSE, QUESTION], tool_choice={"type": "any"}, max_tokens=800,
        timeout=20.0)
    if out is not None:
        call = next((b for b in out["blocks"] if b["type"] == "tool_use"
                     and b["name"] in ("set_settings", "diagnose", "question")), None)
        if call is not None and call["name"] == "question":
            if await ask_manual(heard):
                return
            _hint(heard, claude.status["st"] if claude.status["st"] != "ready" else "error")
            return
        if call is not None and call["name"] == "diagnose" and _diagnosis(call["input"]):
            _answer(heard, call["input"], "claude")
            return
        if call is not None and call["name"] == "set_settings":
            said = call["input"].get("said") if isinstance(call["input"].get("said"), str) else ""
            asked = changes_of(call["input"])
            changes = guarded(asked, heard)
            held = [k for k in asked if k not in changes]      # a blackout: never by words
            picture = wants_picture(call["input"])
            await _take(changes, heard, "" if held else said or "", "done" if changes or picture else "nothing",
                        picture=picture)
            if refused_of(call["input"]) or held:
                last.update(refused=refused_of(call["input"]), held=held)
                tell()
            return
    error = "local" if hub.state.get("words_local", False) else claude.status["st"] if out is None else "error"
    if TROUBLE.search(heard):   # without Claude: the rules on the same numbers
        _answer(heard, diagnose.rules(n), "rules", error)
        return
    if QUESTION_WORDS.search(heard):   # without Claude: where the manual may say it
        _hint(heard, error)
        return
    # without Claude: today's way – the words become the prompt (rewritten into English by the local model, #207)
    prompt = await asyncio.get_running_loop().run_in_executor(None, functools.partial(voice.to_english_prompt, heard, without=error))
    changes = changes_of({"changes": {"prompt": prompt}})
    await _take(changes, heard, "", "fallback", error)


async def undo() -> None:
    """Brings the values from before the last wish back (once) – with a new picture, also the input before it."""
    if not last["before"]:
        return
    before, last["before"] = last["before"], {}
    await hub.apply(before, by="wish")
    last.update(st="undone", picture=False, changes=[[k, after, was] for k, was, after in last["changes"]])
    tell()
