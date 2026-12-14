"""#338 Style LoRAs for the subconscious's SDXL pictures: a small curated set of image languages that words alone do
not give. The dream interpreter (interpreter.py) chooses at most one per dream and its strength; render.py loads it
onto SDXL for the start picture and every new picture of an act (make_still, make_restyle), weaker for a face's own
pass (make_face), and lets it go with the picture.

Each entry: the Hugging Face repo and weight file, its trigger words (said after the prompt), its strength, its
licence and a few words of what it looks like (for the interpreter). Downloaded once into the Hugging Face cache on
first use – nothing of it is in this repository. Only SDXL 1.0 LoRAs whose licence allows at least free private,
non-commercial use (all checked on the hub 2026-12-07); the CreativeML OpenRAIL-M ones by alvdansen ask to be asked
before any commercial use.

The owner's own LoRAs: `.safetensors` files in the config folder (`~/.config/dream/subconscious/loras/`, private,
never in this repository) are offered too, as `own-<name>`; a `<name>.json` beside one may give its "trigger",
"strength" and "looks". Pure: no PyTorch here (the download is imported only when a picture needs it)."""
from __future__ import annotations

import json
import os
import re

import paths

STYLE_LORAS = {
    "pointillist": {"repo": "alvdansen/the-point", "file": "araminta_k_the_point.safetensors",
                    "trigger": "illustration style", "strength": 0.8, "licence": "CreativeML OpenRAIL-M",
                    "looks": "rich-coloured illustration built of pointillist dots and specks"},
    "haunted": {"repo": "alvdansen/haunted-linework", "file": "araminta_k_haunted_linework.safetensors",
                "trigger": "", "strength": 0.8, "licence": "CreativeML OpenRAIL-M",
                "looks": "clean eerie line work on flat quiet colour, sparse and uncanny"},
    "blockprint": {"repo": "alvdansen/colorized-blockprints", "file": "araminta_k_colorized_blockprint.safetensors",
                   "trigger": "blockprint style, ink illustration", "strength": 0.8, "licence": "CreativeML OpenRAIL-M",
                   "looks": "hand-inked block print with bold black shapes and a few printed colours, good at distance"},
    "woodblock": {"repo": "alvdansen/wood-block-xl", "file": "araminta_k_wood_block_XL.safetensors",
                  "trigger": "", "strength": 0.8, "licence": "CreativeML OpenRAIL-M",
                  "looks": "old Japanese wood block print (trained on public domain prints), soft paper and flat dyes"},
    "melt": {"repo": "alvdansen/m3lt", "file": "m3lt.safetensors",
             "trigger": "style of TOK, surrealist illustration", "strength": 0.75, "licence": "CreativeML OpenRAIL-M",
             "looks": "soft-toned surrealist illustration, forms that melt and drift into each other"},
    "lightwash": {"repo": "alvdansen/paintinglight", "file": "Soft_Illustration.safetensors",
                  "trigger": "daiton", "strength": 0.8, "licence": "CreativeML OpenRAIL-M",
                  "looks": "luminous impressionist watercolour, light dissolving the edges"},
    "paranormal": {"repo": "alvdansen/dimension-w", "file": "araminta_k_dimension_w_XL.safetensors",
                   "trigger": "", "strength": 0.75, "licence": "CreativeML OpenRAIL-M",
                   "looks": "richly coloured uncanny illustration, made for the paranormal"},
    "embroidery": {"repo": "ostris/embroidery_style_lora_sdxl", "file": "embroidered_style_v1_sdxl.safetensors",
                   "trigger": "", "strength": 0.9, "licence": "Apache 2.0",
                   "looks": "everything stitched in thread, an embroidered textile surface"},
    "chineseink": {"repo": "ming-yang/sdxl_chinese_ink_lora", "file": "Chinese_Ink_Painting_Lora_SDXL.safetensors",
                   "trigger": "Chinese Ink", "strength": 0.8, "licence": "CreativeML OpenRAIL-M",
                   "looks": "traditional Chinese ink and wash painting, mist, empty paper, few soft colours"},
}
STRENGTH = (0.3, 1.2)       # what a plan may ask for: below it shows nothing, above it breaks the picture
FACE_SHARE = 0.35           # a face's own pass paints with this share of the strength: the person stays recognisable
RULE_CHANCE = 0.35          # how often a dream planned by rule (without Claude) gets one
OWN_STRENGTH = 0.8
OWN_NAME = re.compile(r"[A-Za-z0-9_-]{1,40}")


def own_dir() -> str:
    """The owner's own LoRAs: in the config folder, never in this repository."""
    return os.path.join(paths.config_dir(), "subconscious", "loras")


def own() -> dict:
    """The owner's own LoRAs (`own-<name>`: the file and what a `<name>.json` beside it says)."""
    try:
        names = sorted(os.listdir(own_dir()))
    except OSError:
        return {}
    out = {}
    for n in names:
        stem, ext = os.path.splitext(n)
        if ext != ".safetensors" or not OWN_NAME.fullmatch(stem):
            continue
        about = {}
        try:
            with open(os.path.join(own_dir(), stem + ".json"), encoding="utf-8") as f:
                about = json.load(f)
        except (OSError, ValueError):
            pass
        about = about if isinstance(about, dict) else {}
        out["own-" + stem.lower()] = {"path": os.path.join(own_dir(), n), "trigger": str(about.get("trigger") or "")[:120],
                                      "strength": _clamp(about.get("strength"), OWN_STRENGTH), "licence": "own",
                                      "looks": str(about.get("looks") or "the owner's own style")[:160]}
    return out


def available() -> dict:
    """Every style LoRA a dream may use: the curated ones and the owner's own."""
    return {**STYLE_LORAS, **own()}


def _clamp(v, default: float) -> float:
    try:
        x = float(v)
    except (TypeError, ValueError):
        return default
    return round(min(STRENGTH[1], max(STRENGTH[0], x)), 2) if x > 0 else default


def strength(key: str, value=None, loras: dict | None = None) -> float:
    """The strength a dream paints with: the one asked for (within STRENGTH), else the LoRA's own."""
    entry = (loras if loras is not None else available()).get(key) or {}
    return _clamp(value, float(entry.get("strength") or OWN_STRENGTH))


def spec(scene: dict, share: float = 1.0) -> dict | None:
    """What the painter gets of a scene's style LoRA (key, strength, trigger words), or None without one (or when it
    is gone – an own one removed since). share: a face's pass paints weaker (FACE_SHARE)."""
    key = scene.get("lora") or ""
    entry = available().get(key) if key else None
    if not entry:
        return None
    return {"key": key, "strength": round(strength(key, scene.get("lora_strength")) * share, 3),
            "trigger": entry.get("trigger", "")}


def fetch(key: str) -> str:
    """The LoRA's file on this machine: an own one where it lies, a curated one downloaded once into the Hugging Face
    cache (hf_hub_download: it resumes, and a second call only finds it). "" when it is unknown."""
    entry = available().get(key)
    if not entry:
        return ""
    if entry.get("path"):
        return entry["path"] if os.path.isfile(entry["path"]) else ""
    from huggingface_hub import hf_hub_download
    return hf_hub_download(entry["repo"], entry["file"])


# Kohya's names with the old diffusers suffix ("…_to_k_lora.down.weight" instead of "…_to_k.lora_down.weight"): some
# LoRAs on the hub are saved so, and diffusers refuses them ("keys have not been correctly renamed").
MIXED = re.compile(r"_lora\.(down|up)\.weight$")


def kohya_names(weights: dict) -> dict | None:
    """The LoRA's weights under kohya's names when some had the mixed ones (see MIXED), else None (load the file as
    it is). Without an alpha such a key is read at full scale, as the old format meant."""
    if not any(MIXED.search(k) for k in weights):
        return None
    return {MIXED.sub(r".lora_\1.weight", k): v for k, v in weights.items()}


def prompt_with(prompt: str, lora: dict | None) -> str:
    """The prompt with the LoRA's trigger words after it (none for a LoRA that could not be loaded)."""
    trigger = "" if (lora or {}).get("failed") else (lora or {}).get("trigger") or ""
    return f"{prompt}, {trigger}" if trigger else prompt


def ask_line(loras: dict | None = None) -> str:
    """What the interpreter is told of them."""
    loras = loras if loras is not None else available()
    return "Style LoRAs (key = its image language; default strength): " + "; ".join(
        f"{k} = {v['looks']} ({v['strength']})" for k, v in loras.items())
