"""#305: "Why is it stuttering?" – one button, and Claude (the words tier, Haiku) reads Dream's own numbers and says in
two sentences what is wrong and what to do, with a lamp (ok, tight, bad). The numbers: pictures per second, GPU time
and the way of a picture (the stage reports them), this Mac's load, memory and swap (render_api.stats), the model, size,
quality and format, local or cloud and the cloud's state, whether a model loads or compiles, and the troubles of the last
half hour from the show log (showlog.py). Numbers and setting names only – never a picture, an address or a name.

Without Claude: rules on the same numbers give a plainer answer. Only this Mac and Dream Control ask (`diagnose` in the
`/ctl` filter, ctl.py); the answer goes to them alone."""
import asyncio
import contextlib
import json
import os
import time

import claude
import cloud
import hub
import i18n
import outbox
import render_api
import rights
import showlog

TROUBLE_SECS = 1800.0
SCHEMA = {
    "type": "object",
    "properties": {"level": {"type": "string", "enum": ["ok", "tight", "bad"]}, "what": {"type": "string"},
                   "do": {"type": "string"}},
    "required": ["level", "what", "do"], "additionalProperties": False,
}
SYSTEM = """You help a VJ during a live show with Dream, a live AI dream machine: an SD-Turbo / SDXL-Turbo
image-to-image loop that paints on this Mac (Apple Silicon, MPS) or on a rented cloud GPU, and a stage page that shows
the pictures with effects. You get Dream's own numbers now. Smooth is about 2 or more AI pictures a second locally and
6 or more in the cloud; the stage morphs between pictures, so fewer still look alive but stutter below about 1.
Typical causes: a large size or high quality for this Mac; SDXL-Turbo or a style model (slower); memory running out
(swap) because other programs are open; the model still loading, downloading or compiling; the cloud not answering
while the Mac bridges; a slow network to the cloud (a long way per picture); the stage gone. Answer: level (ok, tight
or bad), what (one short sentence: the most likely cause, with the number that shows it) and do (one short sentence:
the one concrete step the VJ can take now in Dream's panel or on the Mac – name the setting as the panel names it).
Write both sentences in the language named as language."""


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
    """The troubles of the last half hour from tonight's show log: [{"event", "ago_min", "secs"?}]."""
    now = time.time() if now is None else now
    out = []
    with contextlib.suppress(OSError, ValueError):
        with open(os.path.join(showlog.folder(showlog.night_of(now)), "log.jsonl"), encoding="utf-8") as f:
            for line in f:
                with contextlib.suppress(ValueError):
                    r = json.loads(line)
                    if "event" in r and now - r.get("t", 0) <= TROUBLE_SECS:
                        out.append({"event": r["event"], "ago_min": round((now - r["t"]) / 60), **(
                            {"ended_after_s": r.get("secs")} if r.get("end") else {})})
    return out[-20:]


def rules(n: dict) -> dict:
    """Without Claude: the plainest reading of the same numbers (in the stage's language)."""
    fps, mac = n.get("pictures_per_s") or 0, n.get("mac") or {}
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


now: dict = {"st": "idle", "level": "", "what": "", "do": "", "by": "", "t": 0.0, "error": ""}


def msg() -> dict:
    return {"diagnose": dict(now)}


def tell() -> None:
    text = json.dumps(msg(), ensure_ascii=False)
    for c in list(hub.clients):
        if rights.can(hub.roles.get(c), "control") and not rights.can(hub.roles.get(c), "eyes_only"):
            outbox.post(c, text)


async def run() -> None:
    """One diagnosis: Claude reads the numbers; without it, the rules."""
    if now["st"] == "asking":
        return
    now.update(st="asking", error="")
    tell()
    try:
        n = await asyncio.get_running_loop().run_in_executor(None, numbers)
        lang = "German" if i18n.fallback["lang"] == "de" else "English"
        text = json.dumps({"language": lang, "numbers": n}, ensure_ascii=False, default=str)
        out = await claude.ask_async("diagnose", "words", SYSTEM, text, schema=SCHEMA, max_tokens=600, timeout=20.0)
        d = out["data"] if out else None
        if d and d.get("level") in ("ok", "tight", "bad") and isinstance(d.get("what"), str) and isinstance(d.get("do"), str):
            now.update(level=d["level"], what=d["what"][:240], do=d["do"][:240], by="claude")
        else:
            r = rules(n)
            now.update(level=r["level"], what=r["what"], do=r["do"], by="rules",
                       error=claude.status["st"] if out is None else "error")
        now["t"] = round(time.time(), 1)
    finally:
        now["st"] = "idle"
        tell()
