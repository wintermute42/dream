"""Compares Claude models and prompts for live visual directions: for a scene and the music's mood, a language model
answers one JSON object that Dream could apply (image prompt, calm/wild words, style world, effect, a few sliders).

Measures per call: time to the first answer token and to the end (streamed), tokens and cost from the response's
`usage`, whether the answer is valid and in range; afterwards a judge model scores every answer blind (1-5).

  uv run --with anthropic python scripts/llm_bench.py --plan        # the matrix and the worst case, no call
  uv run --with anthropic python scripts/llm_bench.py               # run (asks the API, spends money)
  uv run --with anthropic python scripts/llm_bench.py --report RUN  # the table of a run again

Credentials: the sign-in of the `ant` CLI (`ant auth login`, read by the SDK itself), or a key in
DREAM_ANTHROPIC_API_KEY (environment or dream.env); a key is never printed or written anywhere.
Every call is written to a ledger in the state folder (llm-bench/ledger.jsonl) before the next one starts; a call is
only made while what the ledger says was spent plus the call's worst case stays below --budget (all runs together).
"""
import argparse
import itertools
import json
import os
import random
import re
import statistics
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import paths      # noqa: E402
import playlists  # noqa: E402
import settings   # noqa: E402

# USD per million tokens, Claude API, checked 2026-12-02 (platform.claude.com/docs/en/about-claude/pricing).
# cache_read: Opus 5.5 / Sonnet 5.5 0.05x, Haiku 5.5 0.1x; cache write (5 min) 1.25x. Haiku 5.5: prompts <= 100k tokens.
PRICES = {
    "claude-haiku-5-5": {"in": 0.10, "out": 0.50, "cache_read": 0.01, "cache_write": 0.125},
    "claude-sonnet-5-5": {"in": 2.00, "out": 10.00, "cache_read": 0.10, "cache_write": 2.50},
    "claude-opus-5-5": {"in": 4.00, "out": 20.00, "cache_read": 0.20, "cache_write": 5.00},
}
CONFIGS = [  # (label, model, effort)
    ("haiku-low", "claude-haiku-5-5", "low"),
    ("haiku-medium", "claude-haiku-5-5", "medium"),
    ("sonnet-low", "claude-sonnet-5-5", "low"),
    ("sonnet-medium", "claude-sonnet-5-5", "medium"),
    ("opus-low", "claude-opus-5-5", "low"),
    ("opus-medium", "claude-opus-5-5", "medium"),
]
JUDGE = ("claude-opus-5-5", "high")
MAX_TOKENS = 4000          # thinking counts towards it
JUDGE_MAX_TOKENS = 16000
CALLS_PER_MIN = 4          # live: one direction per musical phrase (8 bars at 128 BPM = 15 s)

# ---------- test cases: a scene of a show and the music's mood at that moment (invented, typical) ----------
SCENES = [
    {"id": "ambient-opening", "scene": "Doors just opened, people arrive and talk; projection on a white wall.",
     "music": {"bpm": 72, "energy": 0.15, "trend": "flat", "section": "intro", "mood": "ambient, warm pads, no drums"},
     "movement": {"mode": "mood", "energy": 0.1},
     "now": {"prompt": "slow drifting nebula of soft pastel light, gentle haze", "world": "classic"}},
    {"id": "techno-peak", "scene": "Peak of the night, a fire performer spins fire staffs in front of the wall.",
     "music": {"bpm": 132, "energy": 0.92, "trend": "flat", "section": "drop", "mood": "driving techno, hard kick"},
     "movement": {"mode": "flowtrack", "energy": 0.85},
     "now": {"prompt": "molten copper rings spinning in darkness, sparks, heat haze", "world": "etching"}},
    {"id": "piano-breakdown", "scene": "Breakdown: a dancer moves slowly, most lights are off.",
     "music": {"bpm": 88, "energy": 0.3, "trend": "falling", "section": "breakdown", "mood": "melancholic piano, minor"},
     "movement": {"mode": "dance", "energy": 0.35},
     "now": {"prompt": "electric jellyfish swarm, neon pulses, glitch", "world": "deepsea"}},
    {"id": "psy-build", "scene": "Build-up before a drop; a poi artist with LED poi in two colours.",
     "music": {"bpm": 145, "energy": 0.7, "trend": "rising", "section": "build", "mood": "psytrance, rolling bass"},
     "movement": {"mode": "flowtrack", "energy": 0.6},
     "now": {"prompt": "fractal mandala of glowing ferns, ultraviolet", "world": "aurora"}},
    {"id": "lounge-late", "scene": "Late, a few people on sofas, a chill-out room with a small projector.",
     "music": {"bpm": 96, "energy": 0.4, "trend": "flat", "section": "verse", "mood": "jazzy downtempo, brushes"},
     "movement": {"mode": "off", "energy": 0.0},
     "now": {"prompt": "ink clouds blooming in water, deep indigo", "world": "ink"}},
]

FX = ("",) + tuple(playlists.FX)
SCHEMA = {
    "type": "object",
    "properties": {
        "prompt": {"type": "string"},
        "calm": {"type": "string"},
        "wild": {"type": "string"},
        "world": {"type": "string", "enum": list(settings.WORLDS)},
        "fx": {"type": "string", "enum": list(FX)},
        "fx_amt": {"type": "number"},
        "strength": {"type": "number"},
        "zoom": {"type": "number"},
        "rot": {"type": "number"},
        "hue": {"type": "number"},
        "drift": {"type": "number"},
        "beat_snap": {"type": "string", "enum": ["off", "beat", "bar", "phrase"]},
        "hold_bars": {"type": "integer"},
    },
    "required": ["prompt", "calm", "wild", "world", "fx", "fx_amt", "strength", "zoom", "rot", "hue", "drift",
                 "beat_snap", "hold_bars"],
    "additionalProperties": False,
}
RANGES = {"fx_amt": (0, 1), "strength": (0.2, 0.8), "zoom": (-0.04, 0.06), "rot": (-3, 3), "hue": (0, 20),
          "drift": (0, 1), "hold_bars": (4, 64)}

PROMPTS = {
    "short": (
        "You direct the visuals of a live show. Dream paints an endless image-to-image loop with SD-Turbo. "
        "Given the scene and the music, answer one JSON object with the next direction. "
        "prompt: an English image prompt of 8 to 30 words, visual details only. calm/wild: 3 to 6 words each that make "
        "this picture calmer or wilder. Numbers within: " + ", ".join(f"{k} {a}..{b}" for k, (a, b) in RANGES.items())
        + "."),
    "guide": (
        "You are the visual director of Dream, a live AI dream machine for VJ work. Dream paints an endless "
        "image-to-image loop with SD-Turbo (512 px, one step), so a prompt must be short and concrete: subject, "
        "material, light, colour, motion. No names of real people, artists or brands, no text in the picture.\n\n"
        "Every 15 seconds you get the scene, the music (tempo, energy 0..1, its trend, the section) and how much the "
        "performers move, plus what is shown now. Answer one JSON object for the next phrase:\n"
        "- prompt: 8 to 30 English words. Keep a visual thread with what is shown now; change more at a drop or a "
        "new section, less in a steady passage.\n"
        "- calm / wild: 3 to 6 words each, elements of this very picture that make it still or stormy (Dream blends "
        "them with the performers' movement).\n"
        "- world: the style world for the eyes and windows: classic (neon), deepsea (bioluminescence), ink, etching "
        "(copper engraving), aurora, smoke (smoke and lichen), fractal (endless zooms, ferns), yantra (rangoli, lotus, "
        "kolam), geometry (impossible figures, op-art), mushroom (glowing caps, mycelium, neon), organic (ferns, blossoms, cells, leaf veins).\n"
        "- fx: a picture effect or \"\" for none: " + ", ".join(playlists.FX) + "; fx_amt 0..1.\n"
        "- strength 0.2..0.8: how far each new picture departs from the last (low = smooth morph, high = jumps).\n"
        "- zoom -0.04..0.06 per picture (positive flies in), rot -3..3 degrees per picture, hue 0..20 colour drift.\n"
        "- drift 0..1: how much the prompt wanders on its own.\n"
        "- beat_snap: off, beat, bar or phrase - when changes land.\n"
        "- hold_bars 4..64: how long this direction should stay.\n"
        "Low energy: slow, smooth, little effect. High energy and drops: faster zoom and rotation, stronger effects, "
        "snap to the beat. A rising build: increase step by step. Fire on stage: warm colours fit, avoid flashing.\n\n"
        "Example - calm ambient, energy 0.2: {\"prompt\": \"misty lake at dawn, glass lilies glowing softly, pale gold "
        "light, slow ripples\", \"calm\": \"mirror-still water, thin mist\", \"wild\": \"wind-whipped waves, scattering "
        "petals\", \"world\": \"aurora\", \"fx\": \"\", \"fx_amt\": 0.2, \"strength\": 0.3, \"zoom\": 0.004, \"rot\": "
        "0.1, \"hue\": 1.5, \"drift\": 0.3, \"beat_snap\": \"phrase\", \"hold_bars\": 32}"),
}

JUDGE_SYSTEM = (
    "You rate directions that language models wrote for the live visuals of Dream (SD-Turbo image-to-image loop). "
    "For one moment of a show you get the scene and music, then several anonymous answers. Rate each answer on its "
    "own, 1 to 5 per criterion:\n"
    "- fit: does it match the scene, the music's mood, energy, trend and section?\n"
    "- imagery: is the prompt concrete, paintable by a small fast image model, evocative, with calm/wild words that "
    "belong to this picture?\n"
    "- control: are world, effect and numbers sensible for the energy (calm = slow and smooth, drop = more motion), "
    "and does it keep a thread with what is shown now?\n"
    "Scale: 1 unusable, 2 weak, 3 usable, 4 good, 5 excellent. Be strict and consistent across answers; ignore "
    "length beyond the limits.")
JUDGE_SCHEMA = {
    "type": "object",
    "properties": {"ratings": {"type": "array", "items": {
        "type": "object",
        "properties": {"id": {"type": "string"}, "fit": {"type": "integer"}, "imagery": {"type": "integer"},
                       "control": {"type": "integer"}},
        "required": ["id", "fit", "imagery", "control"], "additionalProperties": False}}},
    "required": ["ratings"], "additionalProperties": False,
}


# ---------- money ----------
def cost(model: str, usage: dict) -> float:
    p = PRICES[model]
    return (usage.get("input_tokens", 0) * p["in"] + usage.get("output_tokens", 0) * p["out"]
            + usage.get("cache_read_input_tokens", 0) * p["cache_read"]
            + usage.get("cache_creation_input_tokens", 0) * p["cache_write"]) / 1e6


def worst_case(model: str, prompt_chars: int, max_tokens: int) -> float:
    """An upper bound before a call: every input character a token, written to the cache, the full max_tokens out."""
    p = PRICES[model]
    return (prompt_chars * p["cache_write"] + max_tokens * p["out"]) / 1e6


class Ledger:
    """Every call's cost, appended at once; the sum covers all runs, so a second run cannot go past the budget."""

    def __init__(self, path: str, budget: float):
        self.path, self.budget = path, budget
        self.spent = 0.0
        if os.path.exists(path):
            with open(path) as f:
                self.spent = sum(json.loads(line)["usd"] for line in f if line.strip())

    def allows(self, worst: float) -> bool:
        return self.spent + worst <= self.budget

    def add(self, run: str, label: str, model: str, usage: dict) -> float:
        usd = cost(model, usage)
        self.spent += usd
        with open(self.path, "a") as f:
            f.write(json.dumps({"t": round(time.time(), 1), "run": run, "what": label, "model": model,
                                "usage": usage, "usd": round(usd, 6)}) + "\n")
        return usd


# ---------- one call ----------
def user_message(case: dict, history: list) -> str:
    return json.dumps({"scene": case["scene"], "music": case["music"], "movement": case["movement"],
                       "now_showing": case["now"], "recent_prompts": history}, ensure_ascii=False)


def usage_dict(u) -> dict:
    keys = ("input_tokens", "output_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")
    return {k: int(getattr(u, k, 0) or 0) for k in keys}


def ask(client, model: str, effort: str, system: str, user: str, schema: dict, max_tokens: int) -> dict:
    """Streams one request; returns the text, usage, stop reason and the two times in seconds."""
    t0 = time.perf_counter()
    first = None
    with client.messages.stream(
            model=model, max_tokens=max_tokens, system=system,
            messages=[{"role": "user", "content": user}],
            output_config={"effort": effort, "format": {"type": "json_schema", "schema": schema}},
            cache_control={"type": "ephemeral"}) as stream:
        for event in stream:
            if first is None and event.type == "content_block_delta" and getattr(event.delta, "type", "") == "text_delta":
                first = time.perf_counter() - t0
        msg = stream.get_final_message()
    total = time.perf_counter() - t0
    text = "".join(b.text for b in msg.content if b.type == "text")
    return {"text": text, "usage": usage_dict(msg.usage), "stop": msg.stop_reason, "ttft": first, "total": total}


# ---------- checks without a model ----------
def check(text: str, case: dict, history: list) -> dict:
    out = {"valid": False, "in_range": False, "prompt_words": 0, "words_ok": False, "new": False, "auto": 0.0}
    try:
        d = json.loads(text)
    except (ValueError, TypeError):
        return out
    if not isinstance(d, dict) or any(k not in d for k in SCHEMA["required"]):
        return out
    out["valid"] = True
    out["in_range"] = all(isinstance(d[k], (int, float)) and a <= d[k] <= b for k, (a, b) in RANGES.items())
    words = len(str(d["prompt"]).split())
    out["prompt_words"] = words
    cw, ww = len(str(d["calm"]).split()), len(str(d["wild"]).split())
    out["words_ok"] = 8 <= words <= 30 and 2 <= cw <= 8 and 2 <= ww <= 8
    seen = [case["now"]["prompt"]] + history
    out["new"] = all(jaccard(d["prompt"], s) < 0.6 for s in seen)
    out["auto"] = round((out["valid"] + out["in_range"] + out["words_ok"] + out["new"]) / 4, 3)
    return out


def words(s: str) -> set:
    return set(re.findall(r"[a-z]+", str(s).lower()))


def jaccard(a: str, b: str) -> float:
    wa, wb = words(a), words(b)
    return len(wa & wb) / len(wa | wb) if wa | wb else 1.0


# ---------- the run ----------
def matrix(runs: int, configs, scenes, prompts):
    """Rounds of the whole matrix, so a stop for the budget leaves every configuration measured equally often."""
    for r in range(runs):
        for (label, model, effort), case, pv in itertools.product(configs, scenes, prompts):
            yield r, label, model, effort, case, pv


def plan(args, configs, scenes, prompts) -> float:
    total = 0.0
    for _, label, model, effort, case, pv in matrix(args.runs, configs, scenes, prompts):
        total += worst_case(model, len(PROMPTS[pv]) + len(user_message(case, [])) + 400, MAX_TOKENS)
    n = args.runs * len(scenes) * len(prompts)
    judge_calls = args.runs * len(scenes)
    jw = judge_calls * worst_case(JUDGE[0], len(JUDGE_SYSTEM) + 600 * len(configs) * len(prompts), JUDGE_MAX_TOKENS)
    return total + jw if n else 0.0


def run(args, client, ledger: Ledger, out_dir: str, configs, scenes, prompts) -> str:
    run_id = os.path.basename(out_dir)
    calls_path = os.path.join(out_dir, "calls.jsonl")
    histories: dict = {}
    stopped = False
    for r, label, model, effort, case, pv in matrix(args.runs, configs, scenes, prompts):
        key = (label, case["id"], pv)
        history = histories.setdefault(key, [])
        user = user_message(case, history[-2:])
        worst = worst_case(model, len(PROMPTS[pv]) + len(user) + 400, MAX_TOKENS)
        if not ledger.allows(worst):
            print(f"Budget stop: spent {ledger.spent:.4f} $ + worst case {worst:.4f} $ > {ledger.budget} $")
            stopped = True
            break
        rec = {"run": r, "config": label, "model": model, "effort": effort, "case": case["id"], "prompt": pv}
        try:
            res = ask(client, model, effort, PROMPTS[pv], user, SCHEMA, MAX_TOKENS)
        except Exception as e:  # noqa: BLE001 - one failed call is a result too, the run goes on
            rec.update({"error": type(e).__name__, "detail": str(e)[:200]})
            print(f"  {label:14} {case['id']:16} {pv:5} error {type(e).__name__}")
        else:
            usd = ledger.add(run_id, label, model, res["usage"])
            rec.update(res, usd=round(usd, 6), **check(res["text"], case, history[-2:]))
            if rec["valid"]:
                history.append(json.loads(res["text"])["prompt"])
            ttft = f"{res['ttft']:.2f}" if res["ttft"] is not None else "-"
            print(f"  {label:14} {case['id']:16} {pv:5} ttft {ttft:>5}s total {res['total']:5.2f}s "
                  f"{usd*100:6.3f} ct  stop {res['stop']}  spent {ledger.spent:.3f} $")
        with open(calls_path, "a") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    if not stopped and not args.no_judge:
        judge_all(client, ledger, out_dir, scenes)
    return run_id


def judge_all(client, ledger: Ledger, out_dir: str, scenes) -> None:
    """Per scene and round one call: all answers shuffled under anonymous ids, so the judge cannot tell the models."""
    calls = load(os.path.join(out_dir, "calls.jsonl"))
    rng = random.Random(7)
    by = {}
    for i, c in enumerate(calls):
        if c.get("valid"):
            by.setdefault((c["case"], c["run"]), []).append((i, c))
    path = os.path.join(out_dir, "judge.jsonl")
    for (case_id, r), items in sorted(by.items()):
        case = next(s for s in scenes if s["id"] == case_id)
        rng.shuffle(items)
        ids = {f"a{n}": i for n, (i, _) in enumerate(items)}
        body = {"moment": {k: case[k] for k in ("scene", "music", "movement", "now")},
                "answers": [{"id": f"a{n}", "answer": json.loads(c["text"])} for n, (_, c) in enumerate(items)]}
        user = json.dumps(body, ensure_ascii=False)
        worst = worst_case(JUDGE[0], len(JUDGE_SYSTEM) + len(user), JUDGE_MAX_TOKENS)
        if not ledger.allows(worst):
            print(f"Budget stop before judging: spent {ledger.spent:.4f} $")
            return
        try:
            res = ask(client, JUDGE[0], JUDGE[1], JUDGE_SYSTEM, user, JUDGE_SCHEMA, JUDGE_MAX_TOKENS)
        except Exception as e:  # noqa: BLE001
            print(f"  judge {case_id} round {r}: error {type(e).__name__}")
            continue
        ledger.add(os.path.basename(out_dir), "judge", JUDGE[0], res["usage"])
        try:
            ratings = json.loads(res["text"])["ratings"]
        except (ValueError, KeyError, TypeError):
            print(f"  judge {case_id} round {r}: unreadable answer")
            continue
        with open(path, "a") as f:
            for rt in ratings:
                if rt.get("id") in ids:
                    f.write(json.dumps({"call": ids[rt["id"]], **{k: rt[k] for k in ("fit", "imagery", "control")}})
                            + "\n")
        print(f"  judge {case_id:16} round {r}: {len(ratings)} ratings, spent {ledger.spent:.3f} $")


# ---------- the table ----------
def load(path: str) -> list:
    if not os.path.exists(path):
        return []
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def pct(xs, q):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(round(q * (len(xs) - 1))))] if xs else None


def report(out_dir: str, calls_per_min: int = CALLS_PER_MIN) -> str:
    calls = load(os.path.join(out_dir, "calls.jsonl"))
    judged = {j["call"]: j for j in load(os.path.join(out_dir, "judge.jsonl"))}
    rows = []
    groups = {}
    for i, c in enumerate(calls):
        groups.setdefault((c["config"], c["prompt"]), []).append((i, c))
    order = [c[0] for c in CONFIGS]
    for (label, pv), items in sorted(groups.items(), key=lambda kv: (order.index(kv[0][0]) if kv[0][0] in order
                                                                      else 99, kv[0][1])):
        ok = [c for _, c in items if "error" not in c]
        ttft = [c["ttft"] for c in ok if c.get("ttft") is not None]
        tot = [c["total"] for c in ok]
        usd = [c["usd"] for c in ok]
        q = [statistics.mean([judged[i]["fit"], judged[i]["imagery"], judged[i]["control"]])
             for i, _ in items if i in judged]
        variety = []
        for case in {c["case"] for c in ok}:
            ps = [json.loads(c["text"])["prompt"] for c in ok if c["case"] == case and c.get("valid")]
            pairs = list(itertools.combinations(ps, 2))
            if pairs:
                variety.append(1 - statistics.mean(jaccard(a, b) for a, b in pairs))
        rows.append({
            "config": label, "prompt": pv, "n": len(items), "errors": len(items) - len(ok),
            "valid": sum(bool(c.get("valid")) for c in ok) / max(1, len(ok)),
            "auto": statistics.mean([c.get("auto", 0) for c in ok]) if ok else 0,
            "ttft_med": pct(ttft, 0.5), "ttft_p90": pct(ttft, 0.9),
            "total_med": pct(tot, 0.5), "total_p90": pct(tot, 0.9),
            "usd_call": statistics.mean(usd) if usd else 0,
            "quality": statistics.mean(q) if q else None, "judged": len(q),
            "variety": statistics.mean(variety) if variety else None,
            "out_tokens": statistics.mean([c["usage"]["output_tokens"] for c in ok]) if ok else 0,
        })

    def f(x, d=2):
        return "–" if x is None else f"{x:.{d}f}"
    lines = [
        f"| Model · effort | Prompt | n | Valid | Checks | Quality 1–5 | Variety | TTFT median / p90 (s) | "
        f"Total median / p90 (s) | Output tokens | $ per call | $ per live minute ({calls_per_min} calls) | "
        f"$ per live hour |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        per_min = r["usd_call"] * calls_per_min
        lines.append(
            f"| {r['config']} | {r['prompt']} | {r['n']} | {r['valid']:.0%} | {r['auto']:.0%} | {f(r['quality'])} | "
            f"{f(r['variety'])} | {f(r['ttft_med'])} / {f(r['ttft_p90'])} | {f(r['total_med'])} / {f(r['total_p90'])} | "
            f"{r['out_tokens']:.0f} | {r['usd_call']:.5f} | {per_min:.4f} | {per_min*60:.2f} |")
    spent = sum(c.get("usd", 0) for c in calls)
    lines.append("")
    lines.append(f"Calls: {len(calls)}, errors: {sum(r['errors'] for r in rows)}, answers judged: {len(judged)}; "
                 f"spent on answers {spent:.3f} $ (judge not included).")
    text = "\n".join(lines)
    with open(os.path.join(out_dir, "report.md"), "w") as fh:
        fh.write(text + "\n")
    with open(os.path.join(out_dir, "summary.json"), "w") as fh:
        json.dump(rows, fh, indent=1)
    return text


# ---------- the key ----------
def read_key() -> str:
    """DREAM_ANTHROPIC_API_KEY from the environment, else from dream.env (a VAR=value line); never shown."""
    key = os.environ.get("DREAM_ANTHROPIC_API_KEY", "").strip()
    if key:
        return key
    env = os.environ.get("DREAM_ENV") or os.path.join(paths.config_dir(), "dream.env")
    if os.path.exists(env):
        with open(env) as f:
            for line in f:
                k, _, v = line.strip().partition("=")
                if k.strip().removeprefix("export ").strip() == "DREAM_ANTHROPIC_API_KEY":
                    return v.strip().strip('"').strip("'")
    return ""


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--runs", type=int, default=3, help="rounds of the whole matrix (default 3)")
    ap.add_argument("--budget", type=float, default=30.0, help="USD for all runs together, from the ledger (30)")
    ap.add_argument("--configs", default="", help="comma-separated labels, e.g. haiku-low,sonnet-low")
    ap.add_argument("--scenes", default="", help="comma-separated scene ids")
    ap.add_argument("--prompts", default="short,guide")
    ap.add_argument("--no-judge", action="store_true")
    ap.add_argument("--plan", action="store_true", help="show the matrix and the worst case, call nothing")
    ap.add_argument("--report", metavar="RUN", help="print the table of an earlier run")
    ap.add_argument("--per-min", type=int, default=CALLS_PER_MIN, help="live calls per minute for the cost column")
    args = ap.parse_args(argv)

    base = os.path.join(paths.state_dir(), "llm-bench")
    os.makedirs(base, exist_ok=True)
    if args.report:
        print(report(os.path.join(base, args.report), args.per_min))
        return 0
    pick = set(filter(None, args.configs.split(",")))
    configs = [c for c in CONFIGS if not pick or c[0] in pick]
    pick = set(filter(None, args.scenes.split(",")))
    scenes = [s for s in SCENES if not pick or s["id"] in pick]
    prompts = [p for p in args.prompts.split(",") if p in PROMPTS]
    ledger = Ledger(os.path.join(base, "ledger.jsonl"), args.budget)
    n = args.runs * len(configs) * len(scenes) * len(prompts)
    worst = plan(args, configs, scenes, prompts)
    print(f"{n} calls ({len(configs)} configurations × {len(scenes)} scenes × {len(prompts)} prompts × {args.runs} "
          f"rounds) + {args.runs * len(scenes)} judge calls; worst case {worst:.2f} $, spent so far "
          f"{ledger.spent:.3f} $ of {args.budget:.2f} $")
    if args.plan:
        return 0
    import anthropic
    key = read_key()
    try:  # without a key the SDK finds the sign-in of `ant auth login` by itself
        client = anthropic.Anthropic(max_retries=4, timeout=120, **({"api_key": key} if key else {}))
    except Exception:  # noqa: BLE001 - neither a key nor a sign-in
        print("No credentials: run `ant auth login`, or set DREAM_ANTHROPIC_API_KEY (environment or dream.env).")
        return 2
    out_dir = os.path.join(base, time.strftime("%Y%m%d-%H%M%S"))
    os.makedirs(out_dir)
    run_id = run(args, client, ledger, out_dir, configs, scenes, prompts)
    print()
    print(report(out_dir, args.per_min))
    print(f"\nRun {run_id}: {out_dir}; spent in total {ledger.spent:.3f} $ of {args.budget:.2f} $")
    return 0


if __name__ == "__main__":
    sys.exit(main())
