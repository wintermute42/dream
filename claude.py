"""#294: Claude in Dream – the one way to Anthropic's API for every part that asks Claude (#307: the one Claude
field – a wish, a new picture, a problem; later perhaps more).

- Sign-in: the `ant` CLI's (`ant auth login` – the SDK reads it itself) or a key in DREAM_ANTHROPIC_API_KEY (the
  environment or dream.env). The key is never shown, logged, written or sent to a page.
- Money: every call is written to the ledger (state folder, claude/ledger.jsonl) as soon as it is answered. A call goes
  out only while what this month and today cost, what other calls under way may still cost, and this call's worst case
  stay inside the budgets (the settings `claude_month` and `claude_day`, in US dollars).
- Without Claude (switched off, the SDK not installed, not signed in, no network, the budget spent, a refusal): `ask`
  answers None and `status` says why; every caller has its way without (Ollama, rules) – the show
  goes on.
- Pictures: only Dream's own output pictures are ever sent, never a camera's picture (the callers; `ask` takes images
  only as `Picture`, which a caller makes from what the stage shows).

Nothing here loads PyTorch; the SDK is imported at the first call (the tests hand in a client of their own:
`use_client`)."""
import asyncio
import base64
import contextlib
import json
import os
import threading
import time
from dataclasses import dataclass

import hub
import outbox
import paths
import rights

# USD per million tokens, Claude API (platform.claude.com/docs/en/about-claude/pricing, checked 2026-12-02).
# cache_read: Opus 5.5 / Sonnet 5.5 0.05x, Haiku 5.5 0.1x; cache write (5 minutes) 1.25x. A model not in the table is
# priced like the dearest one: the budget can only be underspent by a mistake here, never overspent.
PRICES = {
    "claude-haiku-5-5": {"in": 0.10, "out": 0.50, "cache_read": 0.01, "cache_write": 0.125},
    "claude-sonnet-5-5": {"in": 2.00, "out": 10.00, "cache_read": 0.10, "cache_write": 2.50},
    "claude-opus-5-5": {"in": 4.00, "out": 20.00, "cache_read": 0.20, "cache_write": 5.00},
}
DEAREST = max(PRICES.values(), key=lambda p: p["out"])
BATCH_DISCOUNT = 0.5           # the Message Batches API costs half (#298: new style worlds, never live)
IMAGE_TOKENS = 1600            # a picture's worst case in input tokens (a 1092 px square is about 1600)

# What each kind of request is asked with: (model, effort). The live ones answer within a musical phrase and cost
# little; the slower tiers are for work done once, never live. The environment can choose others (README "Claude").
TIERS = {
    "live": (os.environ.get("DREAM_CLAUDE_LIVE") or "claude-haiku-5-5", "low"),       # quick checks (the sign-in)
    "words": (os.environ.get("DREAM_CLAUDE_WORDS") or "claude-haiku-5-5", "low"),     # the Claude field (#307)
    "plan": (os.environ.get("DREAM_CLAUDE_PLAN") or "claude-opus-5-5", "medium"),     # planning ahead (not used yet)
    "write": (os.environ.get("DREAM_CLAUDE_WRITE") or "claude-opus-5-5", "medium"),   # writing (not used yet)
}

# what `status["st"]` can be – the panel shows a lamp and a sentence for each (static/claudecard.js)
STATES = ("off", "ready", "nolib", "noauth", "offline", "budget", "busy", "refused", "error", "unknown")


class Unavailable(Exception):
    """Claude cannot be asked now; the argument is the state (STATES)."""


@dataclass(frozen=True)
class Picture:
    """A JPEG for Claude: one of Dream's own output pictures, or (#327) a photo the owner gave the subconscious as a
    memory (copied without EXIF, made small, `subconscious.memory_picture`) – never a camera frame."""
    jpeg: bytes

    def block(self) -> dict:
        return {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg",
                                            "data": base64.standard_b64encode(self.jpeg).decode("ascii")}}


# ---------- the key ----------
def read_key() -> str:
    """DREAM_ANTHROPIC_API_KEY from the environment, else from dream.env (a VAR=value line); "" when there is none
    (then the SDK's own sign-in, `ant auth login`, is used)."""
    key = os.environ.get("DREAM_ANTHROPIC_API_KEY", "").strip()
    if key:
        return key
    env = os.environ.get("DREAM_ENV") or os.path.join(paths.config_dir(), "dream.env")
    with contextlib.suppress(OSError):
        with open(env, encoding="utf-8") as f:
            for line in f:
                name, _, value = line.strip().partition("=")
                if name.strip().removeprefix("export ").strip() == "DREAM_ANTHROPIC_API_KEY":
                    return value.strip().strip("'\"")
    return ""


_client: dict = {"c": None, "given": False}


def use_client(c) -> None:
    """Tests (and nothing else): the client every call goes to; None: the real SDK again."""
    _client.update(c=c, given=c is not None)


def client():
    if _client["c"] is not None:
        return _client["c"]
    try:
        import anthropic
    except ImportError:
        raise Unavailable("nolib") from None
    key = read_key()
    # one retry of its own (a 429 or a 5xx); the callers have their way without, so a call never hangs a phrase
    _client["c"] = anthropic.Anthropic(api_key=key, max_retries=1) if key else anthropic.Anthropic(max_retries=1)
    return _client["c"]


# ---------- money ----------
def price(model: str) -> dict:
    return PRICES.get(model, DEAREST)


def cost(model: str, usage: dict, batch: bool = False) -> float:
    p = price(model)
    usd = (usage.get("input_tokens", 0) * p["in"] + usage.get("output_tokens", 0) * p["out"]
           + usage.get("cache_read_input_tokens", 0) * p["cache_read"]
           + usage.get("cache_creation_input_tokens", 0) * p["cache_write"]) / 1e6
    return usd * (BATCH_DISCOUNT if batch else 1.0)


def worst_case(model: str, chars: int, images: int, max_tokens: int, batch: bool = False) -> float:
    """An upper bound before a call: every input character a token written to the cache, every picture IMAGE_TOKENS,
    the full max_tokens out (thinking counts towards it)."""
    p = price(model)
    usd = ((chars + images * IMAGE_TOKENS) * p["cache_write"] + max_tokens * p["out"]) / 1e6
    return usd * (BATCH_DISCOUNT if batch else 1.0)


def ledger_path() -> str:
    return os.path.join(paths.state_dir(), "claude", "ledger.jsonl")


_lock = threading.Lock()
book = {"path": None, "month": 0.0, "day": 0.0, "calls": 0, "keys": ("", ""), "pending": 0.0}


def _keys(t: float) -> tuple:
    lt = time.localtime(t)
    return time.strftime("%Y-%m", lt), time.strftime("%Y-%m-%d", lt)


def _load() -> None:
    """What this month and today cost so far, from the ledger (read again when the month, the day or the folder
    changed)."""
    path, keys = ledger_path(), _keys(time.time())
    if book["path"] == path and book["keys"] == keys:
        return
    month = day = 0.0
    calls = 0
    with contextlib.suppress(OSError):
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    rec = json.loads(line)
                    m, d = _keys(float(rec["t"]))
                    usd = float(rec["usd"])
                except (ValueError, KeyError, TypeError):
                    continue                       # a broken line costs nothing – but it never ends the reading
                if m == keys[0]:
                    month += usd
                    calls += 1
                if d == keys[1]:
                    day += usd
    book.update(path=path, keys=keys, month=month, day=day, calls=calls)


def spent() -> dict:
    with _lock:
        _load()
        return {"month": round(book["month"], 4), "day": round(book["day"], 4), "calls": book["calls"]}


def budgets() -> tuple:
    return float(hub.state.get("claude_month", 0)), float(hub.state.get("claude_day", 0))


def _reserve(worst: float) -> bool:
    """Takes the call's worst case from what is left – or refuses it."""
    month_cap, day_cap = budgets()
    with _lock:
        _load()
        if (book["month"] + book["pending"] + worst > month_cap) or (book["day"] + book["pending"] + worst > day_cap):
            return False
        book["pending"] += worst
        return True


def _book(what: str, model: str, usage: dict, worst: float, batch: bool = False) -> float:
    usd = cost(model, usage, batch)
    rec = {"t": round(time.time(), 1), "what": what, "model": model, "usage": usage, "usd": round(usd, 6),
           **({"batch": True} if batch else {})}
    with _lock:
        _load()
        book["pending"] = max(0.0, book["pending"] - worst)
        book["month"] += usd
        book["day"] += usd
        book["calls"] += 1
        try:
            os.makedirs(os.path.dirname(book["path"]), mode=0o700, exist_ok=True)
            with open(book["path"], "a", encoding="utf-8") as f:
                f.write(json.dumps(rec) + "\n")
        except OSError as e:                       # a full disk must not end the show; the sum in memory still counts
            print("Claude ledger not written:", repr(e)[:200], flush=True)
    return usd


def _release(worst: float) -> None:
    with _lock:
        book["pending"] = max(0.0, book["pending"] - worst)


# ---------- the status the panel shows ----------
status: dict = {"st": "unknown", "what": "", "t": 0.0, "last_usd": 0.0}


def msg() -> dict:
    month_cap, day_cap = budgets()
    on = bool(hub.state.get("claude", True))
    return {"claude": {**{k: status[k] for k in ("what", "t", "last_usd")}, "st": status["st"] if on else "off",
                       **spent(), "month_cap": month_cap, "day_cap": day_cap,
                       "models": {k: m for k, (m, _) in TIERS.items()}}}


def tell() -> None:
    """To every page with the right "control" (the panel, Dream Control) – queued, never awaited."""
    text = json.dumps(msg(), ensure_ascii=False)
    for c in list(hub.clients):
        if rights.can(hub.roles.get(c), "control") and not rights.can(hub.roles.get(c), "eyes_only"):
            outbox.post(c, text)


def _set(st: str, what: str = "", usd: float = 0.0) -> None:
    status.update(st=st, what=what, t=round(time.time(), 1), **({"last_usd": round(usd, 6)} if st == "ready" else {}))
    with contextlib.suppress(RuntimeError):        # outside the server (a script, a test without a loop) nobody listens
        tell()


def _usage(u) -> dict:
    keys = ("input_tokens", "output_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")
    if isinstance(u, dict):
        return {k: int(u.get(k) or 0) for k in keys}
    return {k: int(getattr(u, k, 0) or 0) for k in keys}


def _blocks(content) -> list:
    """The answer's content as plain dicts (text and tool use; thinking is left out)."""
    out = []
    for b in content or ():
        d = b if isinstance(b, dict) else (b.model_dump() if hasattr(b, "model_dump") else vars(b))
        if d.get("type") == "text":
            out.append({"type": "text", "text": d.get("text", "")})
        elif d.get("type") == "tool_use":
            out.append({"type": "tool_use", "id": d.get("id", ""), "name": d.get("name", ""), "input": d.get("input") or {}})
    return out


def _state_of(e: Exception) -> str:
    """The state an error of the SDK (or of a missing sign-in) means – by its class's name, so the SDK is not needed
    to read it."""
    names = {c.__name__ for c in type(e).__mro__}
    if isinstance(e, Unavailable):
        return e.args[0]
    if names & {"AuthenticationError", "PermissionDeniedError", "CredentialsError"} or isinstance(e, TypeError):
        return "noauth"                            # the SDK found no sign-in (TypeError: no way to authenticate)
    if names & {"APIConnectionError", "APITimeoutError"}:
        return "offline"
    if names & {"RateLimitError", "OverloadedError", "ServiceUnavailableError", "InternalServerError"}:
        return "busy"
    if names & {"PaymentRequiredError", "EnforcedSpendLimitReachedError", "ContractSpendLimitReachedError"}:
        return "budget"
    return "error"


# ---------- one request ----------
def ask(what: str, tier: str, system: str, content, *, schema: dict | None = None, tools: list | None = None,
        tool_choice: dict | None = None, max_tokens: int = 2000, timeout: float = 30.0, cache: bool = True) -> dict | None:
    """One request to Claude, or None (status says why). `content`: a text, or a list of texts and `Picture`s.

    `schema`: the answer is one JSON object of this schema (structured output) and comes back as `data`. `tools`:
    tools Claude may call; their calls come back in `blocks` (`ask` runs no tool itself); `tool_choice` may make it
    call one. `cache`: the system text is
    cached (it is the same for every request of a kind). Blocking – callers in the event loop use `ask_async`."""
    if not hub.state.get("claude", True):
        _set("off")
        return None
    model, effort = TIERS[tier]
    parts = content if isinstance(content, list) else [content]
    if any(not isinstance(p, (str, Picture)) for p in parts):
        raise TypeError("content: texts and Pictures only")   # never a camera frame or anything else by mistake
    images = sum(isinstance(p, Picture) for p in parts)
    chars = len(system) + sum(len(p) for p in parts if isinstance(p, str)) + len(json.dumps(schema or tools or ""))
    worst = worst_case(model, chars, images, max_tokens)
    if not _reserve(worst):
        _set("budget", what)
        return None
    blocks = [p.block() if isinstance(p, Picture) else {"type": "text", "text": p} for p in parts]
    sys_block = [{"type": "text", "text": system, **({"cache_control": {"type": "ephemeral"}} if cache else {})}]
    output = {"effort": effort, **({"format": {"type": "json_schema", "schema": schema}} if schema else {})}
    try:
        c = client()
        resp = c.with_options(timeout=timeout).messages.create(
            model=model, max_tokens=max_tokens, system=sys_block, messages=[{"role": "user", "content": blocks}],
            output_config=output, **({"tools": tools} if tools else {}),
            **({"tool_choice": tool_choice} if tools and tool_choice else {}))
    except Exception as e:  # noqa: BLE001 - whatever went wrong, the caller has its way without
        _release(worst)
        st = _state_of(e)
        _set(st, what)
        print(f"Claude ({what}): {st} – {type(e).__name__}", flush=True)   # never the message: it may quote a request
        return None
    usd = _book(what, model, _usage(getattr(resp, "usage", None)), worst)
    stop = getattr(resp, "stop_reason", None)
    if stop == "refusal":
        _set("refused", what)
        return None
    out = {"blocks": _blocks(getattr(resp, "content", None)), "usd": usd, "model": model, "stop": stop}
    out["text"] = "".join(b["text"] for b in out["blocks"] if b["type"] == "text")
    if schema:
        try:
            out["data"] = json.loads(out["text"])
        except ValueError:
            _set("error", what)
            return None
        if not isinstance(out["data"], dict):
            _set("error", what)
            return None
    _set("ready", what, usd)
    return out


async def ask_async(*args, **kwargs) -> dict | None:
    return await asyncio.get_running_loop().run_in_executor(None, lambda: ask(*args, **kwargs))


def check() -> str:
    """Whether Claude can be reached and the sign-in works – the free Models API, no tokens. Returns the state."""
    if not hub.state.get("claude", True):
        _set("off")
        return "off"
    try:
        client().models.retrieve(TIERS["live"][0])
    except Exception as e:  # noqa: BLE001
        _set(_state_of(e), "check")
        return status["st"]
    month_cap, day_cap = budgets()
    s = spent()
    _set("budget" if s["month"] >= month_cap or s["day"] >= day_cap else "ready", "check")
    return status["st"]


async def check_async() -> str:
    return await asyncio.get_running_loop().run_in_executor(None, check)


hub.on_change("claude", lambda: tell())
hub.on_change("claude_month", lambda: tell())
hub.on_change("claude_day", lambda: tell())
