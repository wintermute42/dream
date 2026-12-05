"""Voice and words: a spoken wish is transcribed on this Mac (Whisper on MLX) and rewritten into an English prompt by the
language model – Claude first, the small local model through Ollama after (#207, words.py); the same way finds what
"calm" and "wild" mean for the current prompt."""
import asyncio
import os
import re
import tempfile
from concurrent.futures import ThreadPoolExecutor

from fastapi import File, Form, UploadFile
from fastapi.responses import JSONResponse

import config
import words
from web import app


# #309: what a small model says instead of a prompt when it declines or asks back (English and German) – then the
# speaker's own words stay the prompt; a refusal never becomes what the AI paints
REFUSAL = re.compile(r"^\s*(i\s*(can'?not|can['’]t|won['’]t|am (not able|unable)|['’]m (not able|unable|sorry))|sorry|i apologi[sz]e|"
                     r"as an ai|ich (kann|darf|werde) (das |dir |ihnen )?(nicht|keine)|es tut mir leid|entschuldig)"   # German refusals too
                     r"|can i help you with something else|kann ich (dir|ihnen) (bei etwas anderem|anders) helfen", re.I)


def declined(answer: str) -> bool:
    """Whether the rewriting model declined (or asked back) instead of writing a prompt."""
    return bool(REFUSAL.search(answer or ""))


REWRITE = ("Rewrite the VJ's words as one short, vivid English prompt for an image generator (max 30 words, visual "
           "details only, no quotes, no explanation). Answer with the prompt only.")


def to_english_prompt(text: str, without: str = "") -> str:
    """A short English image prompt for the words – from Claude or the local model (words.py; `without`: Claude has
    just failed for this, only the local model is asked); the words as spoken when neither answers or the model
    declines (#309)."""
    try:
        out = words.ask("voice", REWRITE, text, temperature=0.4, max_tokens=600, timeout=60.0, declined=declined,
                        without=without)
    except Exception as e:  # noqa: BLE001 - whatever went wrong, the words as spoken
        print("Rewriting the words failed:", type(e).__name__, flush=True)
        out = None
    out = (out or "").strip().strip('"')
    return text if not out or declined(out) else out


# MLX binds its GPU stream to the thread that loaded the model, so Whisper always runs on this one thread
# (the default executor picks any thread: "There is no Stream(gpu, 1) in current thread").
_whisper_pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix="whisper")


def transcribe(path: str) -> dict:
    import mlx_whisper
    return mlx_whisper.transcribe(path, path_or_hf_repo=config.WHISPER)


# ---------- energy words: what "calm" and "wild" mean for the current prompt (direct touch, part C) ----------
_energy_cache: dict = {}
ENERGY_FALLBACK = {"calm": "calm, still, soft gentle light", "wild": "wild storm, bursting sparks, explosive motion"}


ENERGY = ("For an image prompt, give two short English additions of 3 to 6 words: one that makes the scene calm and "
          "still, one that makes the same scene wild and energetic, using elements that belong to it (for an ocean: "
          "calm = 'glassy calm sea, soft mist', wild = 'raging storm, crashing waves, foam').\n"
          "Answer exactly in two lines, nothing else:\ncalm: ...\nwild: ...")


def energy_words(prompt: str) -> dict:
    text = words.ask("energy", ENERGY, "Prompt: " + prompt, temperature=0.5, max_tokens=600, timeout=40.0)
    if not text:
        return {**ENERGY_FALLBACK, "source": "fallback"}
    out = {}
    for line in text.splitlines():
        k, _, v = line.partition(":")
        k = k.strip().strip("*").lower()
        if k in ("calm", "wild") and v.strip():
            out[k] = v.strip().strip('"').strip("'")[:80]
    if len(out) < 2:
        return {**ENERGY_FALLBACK, "source": "fallback"}
    return {**out, "source": "model"}


@app.get("/energy_words")
async def energy_words_get(p: str = ""):
    p = p.strip()[:300]
    if not p:
        return ENERGY_FALLBACK
    if p in _energy_cache:
        return _energy_cache[p]
    out = await asyncio.get_running_loop().run_in_executor(None, energy_words, p)
    if out["source"] == "model":                   # #207: general words are asked again (Ollama may be up by then)
        if len(_energy_cache) > 50:
            _energy_cache.pop(next(iter(_energy_cache)))
        _energy_cache[p] = out
    return out


@app.post("/voice")
async def voice(audio: UploadFile = File(...), rewrite: str = Form("1")):
    # Always answer JSON with an "error" code the page can show: an HTML error page makes Safari's
    # response.json() fail with "The string did not match the expected pattern".
    data = await audio.read()
    if len(data) < 1000:
        return JSONResponse({"error": "too_short"}, status_code=422)
    suffix = os.path.splitext(audio.filename or "")[1] or ".webm"
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as f:
        f.write(data)
        path = f.name
    try:
        res = await asyncio.get_running_loop().run_in_executor(_whisper_pool, transcribe, path)
        text = (res.get("text") or "").strip()
    except Exception as e:
        unreadable = "Failed to load audio" in str(e)
        print(f"Voice: {'unreadable audio' if unreadable else 'transcription failed'} "
              f"({audio.content_type}, {len(data)} bytes): {str(e).splitlines()[0][:200]}", flush=True)
        return JSONResponse({"error": "unreadable" if unreadable else "failed"},
                            status_code=422 if unreadable else 500)
    finally:
        os.remove(path)
    prompt, kept = text, False
    if text and rewrite == "1":
        prompt = await asyncio.get_running_loop().run_in_executor(None, to_english_prompt, text)
        kept = prompt == text                       # #309: the model declined or failed – the words as spoken
    return JSONResponse({"text": text, "prompt": prompt, "kept": kept})
