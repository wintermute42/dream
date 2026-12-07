"""#331 The dream interpreter: how the subconscious (subconscious.py) turns a dream into pictures. Claude reads the dream
and decides its character – one idea, one picture metaphor –, its look (a medium of `LOOKS`: ink, woodcut, gouache …;
no standard look), its length (a short flash up to 20 s in several acts), whether the look changes at an act boundary,
which archetypes play where in the picture and how openly their signs show. The start picture already carries the
story (the video model only moves what is in it). Several start pictures are painted; Claude looks at them, takes the
strongest – never one where the faces of two figures ran into each other – and tells where each face is, so every face
is painted once more with only its own person's pictures (`render.make_face`).

Without Claude everything has a rule (`plan_by_rule`, the first variant, no face pass): a scene never waits for it.
Nothing here loads PyTorch or keeps a picture: the pictures Claude sees are made small for it and kept nowhere."""
from __future__ import annotations

import io
import os
import random

import models
import paths
import styleloras
import ways

# ---------- the owner's own rules ----------
RULES_MAX = 4000        # characters of the owner's own rules Claude reads


def rules_path() -> str:
    """The owner's own rules for the interpreter: a text file in the config folder, never in this repository."""
    return os.path.join(paths.config_dir(), "subconscious", "rules.md")


def own_rules() -> str:
    try:
        with open(rules_path(), encoding="utf-8") as f:
            return f.read().strip()[:RULES_MAX]
    except OSError:
        return ""


def with_rules(system: str) -> str:
    """A system prompt with the owner's own rules after it: they come before the general style rules."""
    rules = own_rules()
    return f"{system}\n\nThe owner's own rules (they come before the style rules above):\n{rules}" if rules else system


def set_rules(text: str) -> None:
    """Keeps the owner's rules (0600); empty text removes them."""
    path = rules_path()
    if not text.strip():
        if os.path.isfile(path):
            os.remove(path)
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w", encoding="utf-8") as f:
        f.write(text.strip()[:RULES_MAX] + "\n")
    os.chmod(tmp, 0o600)
    os.replace(tmp, path)


# ---------- the looks ----------
# words: what SDXL reads after the start picture's prompt; negative: what it avoids; motion: how the video model is told
# to keep the look; real: a photographic look (faces are painted in it directly); grade: the finish (finish.py) –
# strength of the world's palette, grain, vignette, black and white. Media in which 960×544 and artefacts belong to the
# style come first: the interpreter prefers them (owner 2026-12-05: fully realistic is no look for dreams).
DRAWN_NEGATIVE = ("photo, photorealistic, 3d render, plastic, kitsch, comic, cartoon, lowres, watermark, text, logo, "
                  "signature, deformed, extra limbs, extra fingers")
LOOKS = {
    "ink": {"words": "black ink brush painting on rice paper, sumi-e, bold wet strokes, ink bleeding into the paper",
            "motion": "ink painting, wet brush strokes", "grade": {"palette": 0.35, "grain": 8, "vignette": 0.5}},
    "charcoal": {"words": "charcoal drawing on rough paper, smudged blacks, raw expressive strokes, paper texture",
                 "motion": "charcoal drawing", "grade": {"palette": 0.0, "grain": 14, "vignette": 0.6, "mono": True}},
    "woodcut": {"words": "woodcut print, bold carved black lines, rough wood grain, two or three flat colours",
                "motion": "woodcut print", "grade": {"palette": 0.5, "grain": 10, "vignette": 0.4}},
    "etching": {"words": "copperplate etching, fine cross-hatching, engraved lines, aged warm paper",
                "motion": "copperplate etching", "grade": {"palette": 0.4, "grain": 9, "vignette": 0.6}},
    "goldline": {"words": "fine luminous gold line art on deep black, thin glowing contours, sacred geometry linework",
                 "motion": "glowing gold line art on black", "grade": {"palette": 0.25, "grain": 5, "vignette": 0.7}},
    "gouache": {"words": "gouache painting, flat opaque colour fields, visible brush texture, matte, bold simple shapes",
                "motion": "gouache painting", "grade": {"palette": 0.45, "grain": 7, "vignette": 0.35}},
    "screenprint": {"words": "screen print, bold flat colour layers, slight misregistration, halftone grain",
                    "motion": "screen print", "grade": {"palette": 0.55, "grain": 12, "vignette": 0.3}},
    "smoke": {"words": "black and white photograph, heavy grain, soft drifting smoke, deep blacks, surreal",
              "motion": "grainy black and white film", "real": True,
              "grade": {"palette": 0.0, "grain": 16, "vignette": 0.7, "mono": True}},
    "painted": {"words": "painterly realism, oil on canvas, soft visible brushwork, dreamlike light",
                "motion": "oil painting", "grade": {"palette": 0.3, "grain": 6, "vignette": 0.4}},
    "film": {"words": "35mm film still, cinematic lighting, subtle film grain, shallow depth of field, rich colour",
             "motion": "cinematic film", "real": True, "grade": {"palette": 0.2, "grain": 6, "vignette": 0.35}},
    # #337: more media and art movements – the dreams must not all look alike
    "linocut": {"words": "linocut print, chunky gouged white lines, heavy black, one bold accent colour",
                "motion": "linocut print", "grade": {"palette": 0.4, "grain": 10, "vignette": 0.3}},
    "risograph": {"words": "risograph print, two overlapping spot colours, grainy texture, slight misregistration",
                  "motion": "risograph print", "grade": {"palette": 0.2, "grain": 14, "vignette": 0.2}},
    "watercolour": {"words": "loose watercolour painting, wet-in-wet blooms, pigment pooling, white paper showing",
                    "motion": "watercolour painting", "grade": {"palette": 0.3, "grain": 5, "vignette": 0.3}},
    "cyanotype": {"words": "cyanotype print, prussian blue and white, sun-printed shapes, uneven brushed edges",
                  "motion": "cyanotype", "grade": {"palette": 0.0, "grain": 9, "vignette": 0.5}},
    "stainedglass": {"words": "stained glass window, glowing coloured glass panes, thick dark lead lines, light through",
                     "motion": "stained glass", "grade": {"palette": 0.25, "grain": 4, "vignette": 0.5}},
    "ukiyoe": {"words": "japanese woodblock print, flat colour areas, fine black outlines, soft gradients, paper grain",
               "motion": "woodblock print", "grade": {"palette": 0.3, "grain": 8, "vignette": 0.3}},
    "artnouveau": {"words": "art nouveau illustration, flowing organic lines, ornamental curves, muted flat colours",
                   "motion": "art nouveau illustration", "grade": {"palette": 0.3, "grain": 6, "vignette": 0.4}},
    "expressionist": {"words": "expressionist painting, distorted forms, violent brushstrokes, unnatural colours",
                      "motion": "expressionist painting", "grade": {"palette": 0.2, "grain": 6, "vignette": 0.5}},
    "surreal": {"words": "surrealist oil painting, smooth invisible brushwork, clear cold light, long hard shadows",
                "motion": "surrealist oil painting", "grade": {"palette": 0.2, "grain": 4, "vignette": 0.4}},
    "pastel": {"words": "soft pastel drawing on toned paper, chalky strokes, blended edges, paper tooth",
               "motion": "pastel drawing", "grade": {"palette": 0.3, "grain": 9, "vignette": 0.3}},
    "collage": {"words": "paper cut-out collage, torn paper edges, layered printed scraps, visible glue and shadows",
                "motion": "paper collage, cut-out shapes", "grade": {"palette": 0.2, "grain": 8, "vignette": 0.3}},
    "scratchboard": {"words": "scratchboard illustration, fine white lines scratched out of black, dense hatching",
                     "motion": "white lines on black scratchboard",
                     "grade": {"palette": 0.0, "grain": 8, "vignette": 0.6, "mono": True}},
    "fresco": {"words": "faded fresco on cracked plaster, chalky earth pigments, flaking surface, soft matte colour",
               "motion": "fresco painting", "grade": {"palette": 0.3, "grain": 10, "vignette": 0.5}},
    "pointillism": {"words": "pointillist painting, countless small dots of pure colour, shimmering optical mixing",
                    "motion": "pointillist painting", "grade": {"palette": 0.2, "grain": 4, "vignette": 0.3}},
    "fauvist": {"words": "fauvist painting, wild pure colours, flat bold areas, loose energetic brushwork",
                "motion": "fauvist painting", "grade": {"palette": 0.1, "grain": 5, "vignette": 0.3}},
    "lithograph": {"words": "stone lithograph, crayon texture, soft greasy blacks, one or two muted colours",
                   "motion": "lithograph", "grade": {"palette": 0.4, "grain": 11, "vignette": 0.5}},
    "illuminated": {"words": "medieval illuminated manuscript, egg tempera, flat gold leaf, ornate borders, vellum",
                    "motion": "illuminated manuscript", "grade": {"palette": 0.25, "grain": 7, "vignette": 0.5}},
    "chalk": {"words": "white chalk drawing on a black slate, dusty strokes, smudges, rough texture",
              "motion": "chalk drawing on black slate", "grade": {"palette": 0.0, "grain": 10, "vignette": 0.5, "mono": True}},
    "shadowplay": {"words": "shadow puppet theatre, black cut-paper silhouettes against glowing coloured light, paper screen",
                   "motion": "shadow puppets on a lit screen", "grade": {"palette": 0.3, "grain": 6, "vignette": 0.6}},
    "tapestry": {"words": "woven tapestry, wool thread texture, stitched flat figures, faded vegetable dyes",
                 "motion": "woven tapestry", "grade": {"palette": 0.35, "grain": 9, "vignette": 0.4}},
    "infrared": {"words": "infrared photograph, glowing white foliage, dark sky, false colour, surreal, heavy grain",
                 "motion": "infrared film", "real": True, "grade": {"palette": 0.15, "grain": 12, "vignette": 0.5}},
}
# what the rule chooses from: media in which a low resolution and artefacts belong to the style
LOW_RES = ("ink", "charcoal", "woodcut", "etching", "goldline", "gouache", "screenprint", "linocut", "risograph",
           "watercolour", "cyanotype", "stainedglass", "ukiyoe", "artnouveau", "expressionist", "pastel", "collage",
           "scratchboard", "fresco", "pointillism", "fauvist", "lithograph", "illuminated", "chalk", "shadowplay",
           "tapestry")

# #337: a dream's colours – its own palette, or "" for the world's. words: said in every prompt; stops: the finish's
# colouring from dark to light (finish.lut)
PALETTES = {
    "ember": {"words": "black, deep red, burning orange and pale gold",
              "stops": [(8, 2, 2), (120, 20, 10), (235, 110, 30), (255, 230, 170)]},
    "ice": {"words": "midnight blue, steel blue, pale cyan and white",
            "stops": [(4, 8, 24), (40, 70, 120), (150, 210, 230), (250, 252, 255)]},
    "acid": {"words": "black, acid green, hot pink and lemon yellow",
             "stops": [(6, 6, 6), (40, 160, 40), (240, 60, 160), (250, 250, 120)]},
    "dawn": {"words": "soft peach, lavender, powder blue and cream",
             "stops": [(70, 60, 90), (160, 140, 190), (240, 180, 160), (255, 245, 230)]},
    "crimson": {"words": "black, crimson, rose and bone white",
                "stops": [(10, 0, 4), (130, 0, 20), (220, 110, 130), (245, 238, 225)]},
    "noir": {"words": "deep black, charcoal grey and a single glint of gold",
             "stops": [(4, 4, 6), (50, 50, 54), (140, 130, 110), (240, 210, 140)]},
    "seaglass": {"words": "sea glass green, muted teal, sand and foggy white",
                 "stops": [(14, 30, 30), (60, 110, 100), (170, 200, 180), (240, 236, 220)]},
    "ultraviolet": {"words": "ultraviolet, electric indigo, magenta and white light",
                    "stops": [(6, 0, 20), (60, 10, 140), (200, 40, 200), (245, 230, 255)]},
    "desert": {"words": "ochre, terracotta, burnt sienna and a pale turquoise sky",
               "stops": [(40, 18, 10), (160, 70, 40), (220, 170, 100), (190, 230, 225)]},
    "bruise": {"words": "plum, bruised violet, sickly yellow and grey",
               "stops": [(20, 10, 24), (90, 40, 100), (170, 160, 90), (230, 225, 200)]},
    "tealorange": {"words": "deep teal shadows and warm orange light",
                   "stops": [(0, 24, 30), (20, 90, 100), (230, 140, 60), (255, 225, 190)]},
    "forest": {"words": "night forest green, moss, amber lantern light",
               "stops": [(4, 14, 8), (30, 70, 40), (190, 140, 50), (250, 225, 160)]},
    "cobalt": {"words": "cobalt blue, white and one red accent",
               "stops": [(6, 12, 50), (20, 60, 180), (200, 70, 60), (250, 250, 250)]},
    "rust": {"words": "rust, oxidised copper green and dark iron",
             "stops": [(16, 12, 10), (120, 50, 20), (80, 150, 120), (230, 210, 180)]},
}
NO_TINT = 0.25          # #337: how often a clip keeps its own colours in the finish (no palette, little grain)


def palette_words(key: str) -> str:
    return PALETTES[key]["words"] if key in PALETTES else ""


def vary_grade(grade: dict, rnd=random) -> dict:
    """#337: the finish of one clip – the look's grade varied, now and then without any tint (black and white looks
    stay black and white)."""
    g = dict(grade)
    if not g.get("mono") and rnd.random() < NO_TINT:
        g.update(palette=0.0, grain=rnd.choice((0, 2, 4)), vignette=rnd.choice((0.0, 0.2)))
        return g
    if not g.get("mono"):
        g["palette"] = round(min(0.8, float(g.get("palette", 0)) * rnd.uniform(0.3, 1.5)), 2)
    g["grain"] = int(round(float(g.get("grain", 0)) * rnd.uniform(0.2, 1.4)))
    g["vignette"] = round(min(1.0, float(g.get("vignette", 0)) * rnd.uniform(0.0, 1.4)), 2)
    return g
REAL_WORDS = LOOKS["film"]["words"]          # the realistic first picture a drawn face is painted over from
REAL_NEGATIVE = "cartoon, comic, kitsch, plastic skin, oversaturated, lowres, blurry, watermark, text, logo, deformed, extra limbs"
SIGNS = ("open", "hint", "none")
PARTS = ("full", "left", "right")
# a dream's acts: what the video model makes in one go (frames at 24/s) – a long act, a short one, a flash
ACT_FRAMES = {8.0: 193, 5.0: 121, 3.5: 85, 2.5: 61, 1.5: 37, 1.0: 25, 0.5: 13}   # 4k+1 frames each (the video model)
MOTION_FRAMES = 121     # the most the video model makes at once on a 32 GB Mac: a longer act is a camera move or a journey
INTOS = ("flow", "cut", "fade")   # how an act begins: on the frame before, a hard cut or a crossfade to a new picture
MAX_SECS = 20.0
MAX_ACTS = 4
SECS_PER_VIDEO_S = 13 * 60       # rough computing time per second of video on a 32 GB Mac (#318, 2026-12-04)


def look_of(key: str) -> dict:
    return LOOKS.get(key) or LOOKS["ink"]


def still_words(key: str) -> tuple:
    """(words, negative) for SDXL in this look."""
    lk = look_of(key)
    return lk["words"], (REAL_NEGATIVE if lk.get("real") else DRAWN_NEGATIVE)


def frames_for(secs) -> int:
    """The act length nearest to `secs` (one of ACT_FRAMES: 0.5 s to 8 s)."""
    try:
        s = float(secs)
    except (TypeError, ValueError):
        s = 5.0
    return ACT_FRAMES[min(ACT_FRAMES, key=lambda k: abs(k - s))]


def secs_of(acts: list) -> float:
    """A dream's length: its acts joined (each later act begins on the last frame of the one before)."""
    n = sum(a["frames"] for a in acts) - max(0, len(acts) - 1)
    return round(n / 24, 1)


def sign_words(arch: dict, mode: str) -> str:
    """How an archetype's signs show in a picture: openly, only hinted in other shapes, or not at all. Their colours
    are the world's (the prompt gives the world's colours) – never a sign's own."""
    signs = (arch or {}).get("signs", "").strip()
    if not signs or mode == "none":
        return ""
    if mode == "hint":
        return f"its signs ({signs}) only hinted, hidden in the shapes of leaves, smoke or light"
    return f"with its signs: {signs}"


# ---------- a dream's plan ----------
def normalise(plan: dict, world: str, known: dict, look: str = "", secs: float | None = None,
              loras: dict | None = None) -> dict:
    """Whatever wrote the plan (Claude, the rule, the owner): a plan the worker can make – known looks, acts of the
    lengths the video model makes, at most MAX_SECS, figures only of known archetypes, each in its part of the picture.
    #338: at most one style LoRA of `loras` (default: every one available), "" for none, its strength within bounds."""
    lk = look if look in LOOKS else (plan.get("look") if plan.get("look") in LOOKS else random.choice(LOW_RES))
    acts = []
    for a in (plan.get("acts") or [])[:MAX_ACTS]:
        if not isinstance(a, dict) or not str(a.get("prompt", "")).strip():
            continue
        al = a.get("look") if a.get("look") in LOOKS else (acts[-1]["look"] if acts else lk)
        frames = a["frames"] if a.get("frames") in ACT_FRAMES.values() else frames_for(a.get("secs", 5))
        into = a.get("into") if a.get("into") in INTOS and acts else "flow"
        acts.append({"prompt": str(a["prompt"]).strip()[:600], "frames": frames, "look": al,
                     "way": a.get("way"), "move": a.get("move"), "into": into})
    if not acts:
        acts = [{"prompt": str(plan.get("action") or plan.get("start") or "a slow dream").strip()[:600],
                 "frames": ACT_FRAMES[5.0], "look": lk, "way": "motion", "move": "", "into": "flow"}]
    if look in LOOKS:                                   # a look the owner gave: the whole dream keeps it
        for a in acts:
            a["look"] = look
    want = min(MAX_SECS, float(secs)) if secs else MAX_SECS
    while len(acts) > 1 and secs_of(acts) > want:
        acts.pop()
    if secs_of(acts) > MAX_SECS:
        acts = acts[:1]
    figures, seen = [], set()
    for f in plan.get("figures") or []:
        key = f.get("archetype") if isinstance(f, dict) else f
        if key in known and key not in seen:
            seen.add(key)
            figures.append({"archetype": key, "part": f.get("part") if isinstance(f, dict) and f.get("part") in PARTS
                            else "full"})
    if len(figures) == 1:
        figures[0]["part"] = "full"
    elif len(figures) >= 2:                              # two figures never share a part of the picture
        parts = [f["part"] for f in figures[:2]]
        if parts[0] == parts[1] or "full" in parts:
            figures[0]["part"], figures[1]["part"] = "left", "right"
        figures = figures[:2]
    for k, a in enumerate(acts):                         # #335: a way each act can be made in
        a["way"], a["move"] = ways.fix(a.get("way"), a.get("move"), k, bool(figures), k == len(acts) - 1)
    lively(acts)
    model = model_of(plan.get("model"), figures, plan.get("style"))
    lora = lora_of(plan, loras) if model == "sdxl" else {"lora": "", "lora_strength": 0.0}   # a LoRA is SDXL's only
    return {"title": str(plan.get("title") or "").strip()[:80], "meaning": str(plan.get("meaning") or "").strip()[:400],
            "look": acts[0]["look"], "start": str(plan.get("start") or acts[0]["prompt"]).strip()[:600], "acts": acts,
            "figures": figures, "sign": plan.get("sign") if plan.get("sign") in SIGNS else "hint",
            "style": str(plan.get("style") or "")[:40],
            "palette": plan.get("palette") if plan.get("palette") in PALETTES else "",
            **lora, "model": model,
            "symbols": [str(x).strip()[:60] for x in (plan.get("symbols") or []) if str(x).strip()][:6]
            if isinstance(plan.get("symbols"), list) else [],
            "feeling": str(plan.get("feeling") or "").strip()[:120]}


def lora_of(plan: dict, loras: dict | None = None) -> dict:
    """#338: a plan's style LoRA – a known key and its strength, else none."""
    loras = loras if loras is not None else styleloras.available()
    key = plan.get("lora") if isinstance(plan.get("lora"), str) and plan.get("lora") in loras else ""
    return {"lora": key, "lora_strength": styleloras.strength(key, plan.get("lora_strength"), loras) if key else 0.0}


def model_of(model, figures=(), style="") -> str:
    """#339: the model a dream's new pictures are painted with – Z-Image-Turbo only for a dream without figures and
    without a style picture: an archetype's face and a style picture reach a picture through SDXL's IP-Adapters only."""
    return "zimage" if model == "zimage" and not figures and not style else "sdxl"


ZIMAGE_CHANCE = (0.5, 0.15)   # #339: how often the rule paints with Z-Image – after SDXL dreams, after a Z-Image one


def rule_model(recent_models=(), rnd=random) -> str:
    """#339: the rule's model for a dream – now and then Z-Image, seldom twice in a row (the last two dreams count)."""
    last = [m for m in recent_models if m][:2]
    return "zimage" if rnd.random() < ZIMAGE_CHANCE["zimage" in last] else "sdxl"


CAMERA_SHARE = 1 / 3    # a camera move over a still picture is never the main part of a dream
MOTION_MIN = ACT_FRAMES[2.5]   # the video model's shortest act: shorter, it hardly moves


def lively(acts: list) -> list:
    """The gate for movement: a video act shorter than MOTION_MIN hardly moves – such a flash is a short camera move
    over its picture instead; camera moves over a still take at most CAMERA_SHARE of a dream (the longest become
    motion first), a dream is never only a camera move, and a video act is MOTION_MIN to MOTION_FRAMES long."""
    for a in acts:
        if a["way"] == "motion" and a["frames"] < MOTION_MIN:
            a.update(way="camera", move="drift")
    total = sum(a["frames"] for a in acts) or 1
    for a in sorted([a for a in acts if a["way"] == "camera"], key=lambda a: -a["frames"]):
        moving = [x for x in acts if x["way"] != "camera"]
        if moving and sum(x["frames"] for x in acts if x["way"] == "camera") <= total * CAMERA_SHARE:
            break
        a.update(way="motion", move="")
    for a in acts:
        if a["way"] == "motion":
            a["frames"] = min(max(a["frames"], MOTION_MIN), MOTION_FRAMES)
    return acts


def plan_by_rule(story: str, element: str, figures: list, known: dict, look: str = "", secs: float | None = None,
                 influence: str = "", seed: int | None = None, avoid=(), models_=()) -> dict:
    """Without Claude: one act, a medium for low resolution by chance, the figures as the owner named them.
    #339 models_: the models of the last dreams, newest first (None: Z-Image is switched off)."""
    rnd = random.Random(seed)
    who = ", ".join(f"{known[k]['name']} ({known[k]['about']})" for k in figures if k in known)
    dream = f", echoing {influence}" if influence else ""
    figure = f"{who}, " if who else ""
    acts = [{"prompt": f"{figure}{story}, surreal and dreamlike, one slow transformation, {element} drifting",
             "secs": 5 if secs else rnd.choice((1.5, 2.5, 3.5, 5))}]   # without a length asked: a rhythm by chance
    if secs and float(secs) > 6:
        acts.append({"prompt": f"{story}, the transformation slowly completes, {element} settling", "secs": 2.5})
    for a, (way, move) in zip(acts, ways.by_rule(len(acts), bool(figures), rnd)):    # #335: mixed ways
        a.update(way=way, move=move)
        if not secs and way != "motion" and rnd.random() < 0.3:
            a["secs"] = 8                                 # now and then a long, held picture
    fresh = [k for k in LOW_RES if k not in avoid] or list(LOW_RES)     # #337: not the look of the last dreams
    palette = rnd.choice([k for k in PALETTES if k not in avoid] or list(PALETTES)) if rnd.random() < 0.6 else ""
    lora = ""
    if rnd.random() < styleloras.RULE_CHANCE:           # #338: now and then a style LoRA, not one of the last dreams'
        loras = [k for k in styleloras.available() if k not in avoid]
        lora = rnd.choice(loras) if loras else ""
    model = "sdxl" if models_ is None else rule_model(models_, rnd)
    return normalise({"title": story[:60], "meaning": "", "look": look or rnd.choice(fresh), "palette": palette,
                      "lora": lora, "model": model,
                      "start": f"{figure}{story}{dream}, a surreal dream scene, one clear image, {element} in the air",
                      "acts": acts, "figures": [{"archetype": k} for k in figures], "sign": rnd.choice(SIGNS)},
                     "", known, look, secs)


SYSTEM = """You are the dream interpreter of a subconscious that dreams short surreal video scenes for a VJ show.
You read a dream (a story, an influence, maybe a remembered photo and archetypes) and decide how it is dreamed:

1. Its character and ONE idea: one clear picture metaphor, few large shapes, one event. Never illustrate literally - a
   dream condenses, displaces and symbolises. Say the idea in "meaning" (one sentence). Let the symbolism be clear
   and the imagery absurd; the image language may also be direct - the thing itself, plainly shown, in an impossible
   situation - instead of veiled. Vary between veiled and direct from dream to dream.
2. Its look: choose the medium that carries this dream's character, from the list given. Looks must differ strongly
   from dream to dream; there is no standard look - never the look of the last dreams (named below) again, and use the
   whole list, not a few favourites. Prefer media in which a low resolution and artefacts belong to the style; a
   photographic look ("smoke", "film", "infrared") only when the meaning needs it, and never fully photographic for a
   whole dream with figures. Its colours ("palette"): a palette from the list that carries the dream's feeling, or ""
   for the world's colours - vary it from dream to dream too; a black and white look needs none.
3. The start picture ("start", an English SDXL prompt, at most 50 words): the video model only moves what is in it, so
   the story's action and its look are already in this picture (e.g. the owl whose wings draw ink lines into the sky, not
   an owl on a branch). Calm composition, the figures large and calm in the frame. Do not repeat the look's words.
   The world's element and colours are only the air of the picture: the dream's main symbols (rule 9) stand large and
   clearly recognisable as what they are - a key stays a key, a clock stays a clock - also in an abstract world (fractal,
   geometry) or a strongly stylised look. Never let a pattern, a swirl of colour or the element replace or swallow them.
4. Its acts (1-4; the whole dream from a 1 s flash up to 20 s). Each act's "secs" is one of 0.5, 1, 1.5, 2.5, 3.5, 5
   or 8 ("motion" at most 5; 8 only for a long held "camera" or "journey" picture). Give the dream a rhythm of its
   own and vary it from dream to dream: never all acts the same length - a flash of 0.5-1.5 s between longer acts, a
   long lingering picture, a short dream of one quick act. How each act after the first begins ("into"): "flow" - on
   from the last frame of the act before (the dream flows on); "cut" - a hard cut to a new picture of the act's prompt
   (another view, a close-up of a symbol, an unexpected place); "fade" - a surprising crossfade into a new picture.
   Many dreams have a cut or a crossfade, not all; the first act is always "flow". Per act ONE slow, simple
   movement - one transformation or one camera move, never hectic action. A face moves calmly: slow gestures, at most a
   slow turn of the head. The first act begins calmly on the start picture, the last act comes almost to rest (the
   show crossfades in and out). Short prompts, at most 40 words each. Each act's prompt names its main symbol
   concretely - the thing itself and what happens to it (the key melts into the river) -, never only a mood or an
   atmosphere: the video model shows only what is named, and the dream's meaning must be readable from the pictures.
5. The way each act is made ("way"), chosen for what the act does - mix them, a dream need not use one way only:
   "motion" - a video model moves the picture: action, figures that act, things that grow or open (the slowest way;
   at least 2.5 s, shorter it hardly moves - its prompt names a clearly visible movement; a flash of 0.5-1.5 s is
   a "camera" act);
   "camera" - a calm camera move over the picture with nothing moving in it ("move": in, out, left, right, up, down or
   drift; "out" only for the first act): wide quiet pictures, a slow reveal, a held breath - only a short part of a
   dream (at most a third of it), never its main part and never a whole dream: a dream is mostly moving pictures;
   "journey" - the picture dreams itself onwards into the act's prompt, everything flowing and melting (Dream's own
   morph): transitions, transformations of the whole picture into another. A journey always ends in one clear,
   recognisable picture of its act's prompt (name the dream's symbols in it) - never in a pattern or abstraction. A
   journey is only a passage between two acts: never the last act, and never in a dream with figures (it changes
   faces). A dream ends in motion coming to rest or in a held camera picture. "move" is "" except for "camera".
6. A change of look inside the dream is allowed at an act boundary (give that act another "look"), e.g. dark drawn
   black and white turning into colourful painting - only when the dream's meaning turns there.
7. Figures: archetypes play when the dream names them or the meaning needs them, never by duty - most dreams have
   none, but now and then (about one dream in four, when one fits) a known archetype plays even unnamed. When one
   plays, its face must be recognisable: large in the picture (head and shoulders or a half figure, never small in the
   distance), turned towards the viewer, calm and clearly lit, and at least one act holds it calmly (a camera move or
   a calm motion). Other people (strangers, a crowd, a child, an old man - described freshly in
   the prompts, never as an archetype), animals and events are welcome and need no entry in "figures". With two figures
   give each its own part of the picture ("left", "right"); one figure is "full". Keep an archetype exactly as described
   so it stays recognisable. Its signs show "open", only "hint"ed (shapes in leaves, smoke, light) or "none"; their
   colours always follow the dream's colours, never their own.
8. A style picture may be named (one of the list) when its look fits; otherwise "".
9. Name the dream's few symbols (short words, e.g. "door", "clock") and its feeling in a few words - they are kept in the
   dream memory.
10. A style LoRA ("lora", from the list given, "" for none): a small style model that gives SDXL an image language
   words alone do not give. At most one per dream; choose one when its image language carries the dream - in about
   half of the dreams -, never one of the last dreams (named below), and vary across the whole list. It works together
   with the look: choose a look that fits it, or a deliberate contrast. Its strength ("lora_strength", 0.3-1.2, about
   0.8): weaker (0.5-0.7) when a figure's face must stay recognisable or the look must still show; 0 without one.
11. The model that paints the dream's new pictures ("model"), when both are offered below: "sdxl" (SDXL with a refiner:
   painterly, soft, at home in every look; the only one for a dream with figures or a style picture) or "zimage"
   (Z-Image-Turbo: crisp, detailed and literal, strong at clear compositions, real materials and light). Alternate
   between them from dream to dream - not the model of the last dreams again by habit. A style LoRA (rule 10) works
   only with "sdxl": with "zimage" give none.

Style: dreamlike, surreal, psychedelic and absurd, artistically interesting; never kitsch, never comic or cartoon.
Adult audience. The world's element only hangs in the air of the picture: it is never one of the dream's symbols,
and it never takes over the picture. A photo is a memory: never name a real person, place or text in it.
Keep the dream's colours (its palette, else the world's) unless the look is black and white."""

SCHEMA = {"type": "object", "additionalProperties": False,
          "required": ["title", "meaning", "look", "palette", "lora", "lora_strength", "start", "acts", "figures", "sign",
                       "style", "symbols", "feeling", "model"],
          "properties": {
              "title": {"type": "string"}, "meaning": {"type": "string"}, "look": {"type": "string"},
              "palette": {"type": "string", "enum": ["", *PALETTES]},
              "lora": {"type": "string"}, "lora_strength": {"type": "number"},     # #338: the owner's own ones too
              "model": {"type": "string", "enum": list(models.STILL_MODELS)},
              "start": {"type": "string"}, "sign": {"type": "string", "enum": list(SIGNS)},
              "style": {"type": "string"}, "feeling": {"type": "string"},
              "symbols": {"type": "array", "items": {"type": "string"}},
              "acts": {"type": "array", "items": {
                  "type": "object", "additionalProperties": False, "required": ["prompt", "secs", "look", "way", "move", "into"],
                  "properties": {"prompt": {"type": "string"}, "secs": {"type": "number"}, "look": {"type": "string"},
                                 "way": {"type": "string", "enum": list(ways.WAYS)},
                                 "move": {"type": "string", "enum": ["", *ways.MOVES]},
                                 "into": {"type": "string", "enum": list(INTOS)}}}},
              "figures": {"type": "array", "items": {
                  "type": "object", "additionalProperties": False, "required": ["archetype", "part"],
                  "properties": {"archetype": {"type": "string"}, "part": {"type": "string", "enum": list(PARTS)}}}}}}


def ask_text(story: str, world: str, element: str, colours: str, known: dict, named: list, influence: dict,
             styles: list, look: str = "", secs: float | None = None, extra: list | None = None,
             loras: dict | None = None, zimage: bool = True) -> str:
    """What the interpreter is told (without the photo): the dream, the world, the looks, the archetypes."""
    out = [f"Style world: {world} - its element: {element}; its colours: {colours or 'free'}."]
    if story:
        out.append(f"The dream: {story}")
    if influence.get("text"):
        out.append(f"Influence ({influence.get('kind') or 'free'}): {influence['text']}")
    out.append("Looks: " + "; ".join(f"{k} = {v['words']}" for k, v in LOOKS.items()))
    out.append("Palettes: " + "; ".join(f"{k} = {v['words']}" for k, v in PALETTES.items()))
    out.append(styleloras.ask_line(loras))                 # #338
    out.append("Models: sdxl, zimage." if zimage else "Models: sdxl only (zimage is switched off).")
    if look:
        out.append(f"The owner wants the look: {look}.")
    if secs:
        out.append(f"The owner wants about {secs} s.")
    if named:
        out.append("Archetypes named by the owner (they play): " + ", ".join(named))
    if known:
        out.append("Known archetypes (key: name - description - signs):\n" + "\n".join(
            f"- {k}: {v['name']} - {v['about']} - signs: {v.get('signs') or 'none'}" for k, v in known.items()))
    if styles:
        out.append("Style pictures: " + ", ".join(styles))
    out += list(extra or [])
    return "\n".join(out)


def interpret(text: str, picture=None) -> dict | None:
    """Claude's plan (raw, before `normalise`), or None without Claude. `picture`: a memory (claude.Picture)."""
    import claude
    content = ["A memory to dream from (the photo below):", picture, text] if picture is not None else text
    out = claude.ask("subconscious", "write", with_rules(SYSTEM), content, schema=SCHEMA, max_tokens=2500, timeout=120.0)
    return out["data"] if out else None


# ---------- choosing the start picture ----------
PICK_SYSTEM = """You choose the start picture of a short surreal dream video among several variants. Each variant is
shown with its number. Judge against the dream's meaning: which one carries its one idea most clearly and strongly as a
picture (clear large shapes, the action already visible, the look fully there, artistically interesting, no kitsch)?
The dream's main symbols, when listed, must each be clearly recognisable as what it is (a key as a key, a river as
a river): a variant in which one is missing, or lost in a pattern, a swirl of colour or the world's element, is never
chosen - if that holds for every variant, ask for new ones. Reject a variant in which figures are malformed, or in
which the features of two different figures ran into each other (e.g. one figure's beard, hair or features on
another's face, two faces merged) - such a variant is never chosen. If no
variant is good enough, ask for new ones ("again": true) and still name the least bad. For the chosen variant give, for
every figure listed, the box of its face as fractions of the picture's width and height [x0, y0, x1, y1] (generous: the
whole head with a little margin), or no entry when that face is not visible."""

PICK_SCHEMA = {"type": "object", "additionalProperties": False, "required": ["pick", "again", "why", "faces"],
               "properties": {
                   "pick": {"type": "integer"}, "again": {"type": "boolean"}, "why": {"type": "string"},
                   "faces": {"type": "array", "items": {
                       "type": "object", "additionalProperties": False, "required": ["figure", "box"],
                       "properties": {"figure": {"type": "integer"},
                                      "box": {"type": "array", "items": {"type": "number"}}}}}}}

PICK_PX = 640           # what Claude sees of a variant


def small_jpeg(img, px: int = PICK_PX, q: int = 82) -> bytes:
    im = img.convert("RGB").copy()
    im.thumbnail((px, px))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=q)
    return buf.getvalue()


def box_ok(box) -> list | None:
    """A face box of fractions [x0, y0, x1, y1] that makes sense, or None."""
    try:
        x0, y0, x1, y1 = (float(v) for v in box)
    except (TypeError, ValueError):
        return None
    x0, y0, x1, y1 = max(0.0, x0), max(0.0, y0), min(1.0, x1), min(1.0, y1)
    if x1 - x0 < 0.02 or y1 - y0 < 0.02 or x1 - x0 > 0.9 or y1 - y0 > 0.95:
        return None
    return [round(x0, 4), round(y0, 4), round(x1, 4), round(y1, 4)]


def pick(meaning: str, figures: list, variants: list, symbols: list | None = None) -> dict | None:
    """Claude looks at the variants (PIL pictures) and chooses: {"pick": 0-based, "again", "why", "faces": {figure
    index: box}} – or None without Claude (the caller takes the first). `symbols`: the dream's main symbols – a variant
    in which one cannot be recognised is never chosen."""
    import claude
    content: list = [f"The dream's meaning: {meaning or 'see the picture'}"]
    if symbols:
        content.append("Main symbols that must be clearly recognisable: " + ", ".join(symbols))
    if figures:
        content.append("Figures (number: who, where): " + "; ".join(
            f"{i + 1}: {f['who']} ({f['part']})" for i, f in enumerate(figures)))
    for i, v in enumerate(variants):
        content += [f"Variant {i + 1}:", claude.Picture(small_jpeg(v))]
    out = claude.ask("subconscious", "write", with_rules(PICK_SYSTEM), content, schema=PICK_SCHEMA, max_tokens=800, timeout=120.0)
    if not out:
        return None
    d = out["data"]
    k = int(d.get("pick") or 1) - 1
    faces = {}
    for f in d.get("faces") or []:
        b = box_ok(f.get("box"))
        if b and 1 <= int(f.get("figure") or 0) <= len(figures):
            faces[int(f["figure"]) - 1] = b
    return {"pick": k if 0 <= k < len(variants) else 0, "again": bool(d.get("again")), "why": str(d.get("why", ""))[:300],
            "faces": faces}


# ---------- an archetype's face crops ----------
FACE_SYSTEM = """You find the face of the one main person in a photo. Give the box of the whole head (forehead to chin,
ear to ear, a little margin) as fractions of the picture's width and height [x0, y0, x1, y1]; "found": false when no
face is clearly visible. Never describe or name the person."""
FACE_SCHEMA = {"type": "object", "additionalProperties": False, "required": ["found", "box"],
               "properties": {"found": {"type": "boolean"}, "box": {"type": "array", "items": {"type": "number"}}}}


def find_face(img) -> list | None:
    """The face box of a reference picture (fractions), by Claude; None when there is none or no Claude."""
    import claude
    out = claude.ask("subconscious", "write", FACE_SYSTEM, ["The photo:", claude.Picture(small_jpeg(img, 768))],
                     schema=FACE_SCHEMA, max_tokens=200, timeout=60.0)
    if not out or not out["data"].get("found"):
        return None
    return box_ok(out["data"].get("box"))


def crop_face(img, box: list, margin: float = 0.2, size: int = 512):
    """A tight, square crop of the face (a little margin), `size` px – what the face adapter learns a person from."""
    w, h = img.size
    x0, y0, x1, y1 = box[0] * w, box[1] * h, box[2] * w, box[3] * h
    cx, cy, side = (x0 + x1) / 2, (y0 + y1) / 2, max(x1 - x0, y1 - y0) * (1 + 2 * margin)
    side = min(side, w, h)
    left, top = min(max(0, cx - side / 2), w - side), min(max(0, cy - side / 2), h - side)
    return img.crop((round(left), round(top), round(left + side), round(top + side))).resize((size, size))
