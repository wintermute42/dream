"""#305, #307: Dream's own numbers for "it stutters" in the Claude field (wish.py) – pictures per second, GPU time and
the way of a picture (the stage reports them), this Mac's load, memory and swap (render_api.stats), the model, size,
quality and format, local or cloud and the cloud's state, whether a model loads or compiles, how many stages are open,
and the troubles of the last half hour (troubles.py). Numbers and setting names only – never a picture, an address or
a name.

Without Claude: `rules` on the same numbers give a plainer answer (in the stage's language)."""
import contextlib
import os

import cloud
import hub
import i18n
import render_api
import troubles as troubles_mod

SCHEMA = {
    "type": "object",
    "properties": {"level": {"type": "string", "enum": ["ok", "tight", "bad"]}, "what": {"type": "string"},
                   "do": {"type": "string"}},
    "required": ["level", "what", "do"], "additionalProperties": False,
}
GUIDE = """When the VJ tells of a problem (it stutters, is slow, shows no picture, hangs), read Dream's numbers. Smooth
is about 2 or more AI pictures a second locally and 6 or more in the cloud; the stage morphs between pictures, so fewer
still look alive but stutter below about 1. Typical causes: a large size or high quality for this Mac; SDXL-Turbo or a
style model (slower); memory running out (swap) because other programs are open; the model still loading, downloading
or compiling; the cloud not answering while the Mac bridges; a slow network to the cloud (a long way per picture); the
stage gone, or more than one stage open (two pages of Dream paint against each other – close all but one). Answer with
level (ok, tight or bad), what (one short sentence: the most likely cause, with the number that shows it) and do (one
short sentence: the one concrete step to take now in Dream's panel or on the Mac – name the setting as the panel names
it)."""


def numbers() -> dict:
    """Dream's own numbers now – nothing else."""
    s, lv = hub.state, hub.live
    out = {"pictures_per_s": round(float(lv.get("fps") or 0), 1), "gpu_ms": lv.get("gpu_ms"), "way_ms": lv.get("way_ms"),
           "stages": sum(1 for k in list(hub.clients.values()) if k == "stage"), "running": s.get("running"),
           "backend": s.get("backend"), "cloud_bridge": s.get("cloud_bridge"), "model": s.get("model"),
           "size": s.get("size"), "quality": s.get("quality"), "aspect": s.get("aspect"), "fast": s.get("fast"),
           "style": s.get("style") or None, "input": s.get("mode"), "move_mode": s.get("move_mode"),
           "outputs": len(hub.viewers), "remotes": lv.get("remotes", 0)}
    with contextlib.suppress(Exception):
        st = render_api.stats()
        out["mac"] = {k: st.get(k) for k in ("ai_fps", "ai_busy", "cpu_dream", "cpu_system", "mem_dream_gb", "mem_system",
                                             "swap_gb", "swap_out_mb_s", "mem_warn", "gpu_mem_gb", "loading",
                                             "first_download", "compiling", "model_error") if k in st}
    with contextlib.suppress(OSError):
        out["load_avg_1min"] = round(os.getloadavg()[0], 1)
    c = cloud_state()
    if c:
        out["cloud"] = c
    out["troubles_last_30_min"] = troubles()
    return out


def cloud_state() -> dict:
    """The cloud's state – only its kind of state, never an address."""
    st = cloud.cloud_cache.get("st")
    if not isinstance(st, dict):
        return {}
    return {k: st[k] for k in ("state", "busy") if k in st and isinstance(st[k], (str, bool, int, float, type(None)))}


def troubles(now: float | None = None) -> list:
    """The troubles of the last half hour (troubles.py)."""
    return troubles_mod.recent(now)


def rules(n: dict) -> dict:
    """Without Claude: the plainest reading of the same numbers (in the stage's language)."""
    fps, mac = n.get("pictures_per_s") or 0, n.get("mac") or {}
    if (n.get("stages") or 0) > 1:
        return {"level": "bad", "what": i18n.t("More than one stage is open – they paint against each other."), "do": i18n.t("Close all Dream pages but one.")}
    if not n.get("stages"):
        return {"level": "bad", "what": i18n.t("No stage is open – nothing is painted."), "do": i18n.t("Open the stage (the panel's page) on this Mac.")}
    if not n.get("running"):
        return {"level": "ok", "what": i18n.t("The dream is paused."), "do": i18n.t("Press ▶ to let it run.")}
    if mac.get("loading") or mac.get("compiling") or mac.get("first_download"):
        return {"level": "tight", "what": i18n.t("The model is still loading or being prepared."), "do": i18n.t("Wait a minute – the pictures come by themselves.")}
    if mac.get("mem_warn"):
        return {"level": "bad", "what": i18n.t("This Mac is running out of memory (it swaps)."), "do": i18n.t("Close other programs (browser tabs, music, chat) or choose a smaller size.")}
    if n.get("backend") == "cloud" and (n.get("way_ms") or 0) > 600:
        return {"level": "tight", "what": i18n.t("The way to the cloud is long."), "do": i18n.t("Check the Wi-Fi, or compute locally for now.")}
    limit = 6 if n.get("backend") == "cloud" else 2
    if fps >= limit:
        return {"level": "ok", "what": i18n.t("Dream paints smoothly."), "do": i18n.t("Nothing to do.")}
    if (n.get("size") or 0) > 512 or (n.get("quality") or 0) > 2 or n.get("model") != "sd-turbo":
        return {"level": "bad" if fps < 1 else "tight", "what": i18n.t("Few pictures a second for this size, quality or model."),
                "do": i18n.t("Choose size 512, quality 1–2 and SD-Turbo.")}
    return {"level": "bad" if fps < 1 else "tight", "what": i18n.t("Few pictures a second."), "do": i18n.t("Close other programs, or compute in the cloud.")}
